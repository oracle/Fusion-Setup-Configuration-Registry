#!/usr/bin/env python3
"""Business workbook intake, before native Core capture. No network or approval.

Returned rows and source references are private in-memory data. The CLI prints
counts and issue codes only. Other readable attachments enter through collect()
as extracted tables; this module does not claim OCR/PDF universal parsing.
"""
from __future__ import annotations

import argparse
from collections import Counter
from copy import deepcopy
import csv
from datetime import date, timedelta
from io import BytesIO, StringIO
import json
from pathlib import Path, PurePosixPath
import posixpath
from xml.etree import ElementTree as ET
from zipfile import ZipFile, BadZipFile
import profile_values as numeric

WORKBOOK_SCHEMA = json.loads((Path(__file__).resolve().parents[1] /
    'references/profile-workbook-schema.json').read_text(encoding='utf-8'))
SHEETS = {name: tuple(headers) for name, headers in WORKBOOK_SCHEMA['sheets'].items()}
REFERENCE_SHEETS = frozenset(WORKBOOK_SCHEMA['reference_sheets'])
DATE_FIELDS = frozenset(WORKBOOK_SCHEMA['date_fields'])
INTEGER_FIELDS = frozenset(WORKBOOK_SCHEMA['integer_fields'])
NS = {'s': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main',
      'r': 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}
MAX_BYTES = 10 * 1024 * 1024
MAX_EXPANDED = 30 * 1024 * 1024
MAX_ROWS = 10000


class IntakeError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)


def _xml(data):
    if b'<!DOCTYPE' in data.upper() or b'<!ENTITY' in data.upper():
        raise IntakeError('UNSUPPORTED_XML_DECLARATION')
    return ET.fromstring(data)


def csv_table(content, *, sheet='Profiles', source='conversation.csv', require_profile_reference=True):
    if (require_profile_reference and sheet not in SHEETS) or not isinstance(content, bytes) or len(content) > MAX_BYTES:
        raise IntakeError('INVALID_CSV_INPUT')
    try:
        rows = list(csv.reader(StringIO(content.decode('utf-8-sig')), strict=True))
    except (UnicodeError, csv.Error):
        raise IntakeError('UNREADABLE_CSV') from None
    return _table(rows, sheet, source, require_profile_reference=require_profile_reference)


def _table(rows, sheet, source, row_numbers=None, *, require_profile_reference=True):
    if not rows or len(rows) > MAX_ROWS:
        raise IntakeError('EMPTY_OR_OVERSIZED_TABLE')
    headers = [str(x).strip() for x in rows[0]]
    if len(set(headers)) != len(headers) or (require_profile_reference and 'Profile Reference' not in headers):
        raise IntakeError('INVALID_HEADERS')
    records = []
    for position, values in enumerate(rows[1:], 2):
        if not any(v is not None and v != '' for v in values):
            continue
        source_row = row_numbers[position-1] if row_numbers else position
        fields = dict(zip(headers, values))
        if len(values) > len(headers):
            fields['_extra_cells'] = values[len(headers):]
        records.append({'fields': fields, 'source': {'file': source, 'sheet': sheet, 'row': source_row}})
    return {'sheet': sheet, 'records': records}


def read_xlsx(content, *, source='upload.xlsx', table_sheets=None, require_profile_reference=True):
    """Read bounded OOXML cell values without executing formulas/external links.

    Formula/error cells produce findings and preserve other cells/sheets. Require
    text for business identifiers and ISO dates; numeric identity cells are flagged
    because a spreadsheet may already have removed their leading zeros.
    """
    if not isinstance(content, bytes) or not content or len(content) > MAX_BYTES:
        raise IntakeError('INVALID_WORKBOOK_SIZE')
    tables, findings = [], []
    try:
        with ZipFile(BytesIO(content)) as z:
            infos = z.infolist()
            if len(infos) > 2000 or sum(i.file_size for i in infos) > MAX_EXPANDED:
                raise IntakeError('WORKBOOK_EXPANSION_LIMIT')
            if len({i.filename for i in infos}) != len(infos):
                raise IntakeError('DUPLICATE_ARCHIVE_ENTRY')
            workbook = _xml(z.read('xl/workbook.xml'))
            use_1904 = workbook.find('s:workbookPr',NS)
            use_1904 = use_1904 is not None and use_1904.get('date1904') in ('1','true')
            rels = _xml(z.read('xl/_rels/workbook.xml.rels'))
            targets = {r.get('Id'): r.get('Target') for r in rels if r.get('TargetMode') != 'External'}
            shared = []
            if 'xl/sharedStrings.xml' in z.namelist():
                shared = [''.join(s.itertext()) for s in _xml(z.read('xl/sharedStrings.xml'))]
            for sheet in workbook.findall('s:sheets/s:sheet', NS):
                name = sheet.get('name')
                # These sheets are presentation only. Even a filled Choices sheet
                # cannot attest a current lookup, identity, privilege or approval.
                if name in REFERENCE_SHEETS: continue
                if name not in (table_sheets if table_sheets is not None else SHEETS):
                    findings.append({'code':'RELATED_MATERIALS_UNSUPPORTED' if name == 'Related Materials' else 'UNRECOGNIZED_SHEET','sheet':name})
                    continue
                target = targets.get(sheet.get('{'+NS['r']+'}id'))
                if not target:
                    findings.append({'code':'UNREADABLE_SHEET','sheet':name}); continue
                path = posixpath.normpath(target.lstrip('/') if target.startswith('/') else 'xl/'+target)
                if not path.startswith('xl/') or '..' in PurePosixPath(path).parts:
                    raise IntakeError('UNSAFE_WORKSHEET_RELATIONSHIP')
                try:
                    root = _xml(z.read(path))
                    rows, numbers, invalid = [], [], []
                    for row in root.findall('s:sheetData/s:row', NS):
                        number = int(row.get('r'))
                        if number < 1 or number > MAX_ROWS: raise IntakeError('WORKBOOK_ROW_LIMIT')
                        if number in numbers: raise ValueError('Duplicate source row')
                        values = []
                        seen_cells = set()
                        for cell in row.findall('s:c', NS):
                            ref = cell.get('r','')
                            if (ref in seen_cells or not ref.rstrip('0123456789')
                                    or ref.lstrip('ABCDEFGHIJKLMNOPQRSTUVWXYZ') != str(number)):
                                raise ValueError('Invalid source cell reference')
                            seen_cells.add(ref)
                            letters = ''.join(c for c in ref if 'A' <= c <= 'Z')
                            col = 0
                            for c in letters: col = col*26+ord(c)-64
                            if not 1 <= col <= 100: raise IntakeError('WORKBOOK_COLUMN_LIMIT')
                            while len(values) < col: values.append('')
                            typ = cell.get('t')
                            raw = cell.findtext('s:v', default='', namespaces=NS)
                            if cell.find('s:f',NS) is not None or typ == 'e':
                                invalid.append({'code':'FORMULA_OR_ERROR_CELL','sheet':name,'row':number,'column':col})
                                value = None
                            elif typ == 's': value = shared[int(raw)]
                            elif typ == 'inlineStr':
                                # Excel writers can represent an empty text cell
                                # without an <is> child. Retain that blank for
                                # row-level validation rather than losing a sheet.
                                inline = cell.find('s:is',NS)
                                value = ''.join(inline.itertext()) if inline is not None else ''
                            else:
                                value = raw
                                if raw and typ not in ('str', 'd') and number != 1:
                                    header = rows[0][col-1] if rows and col <= len(rows[0]) else ''
                                    if header in DATE_FIELDS:
                                        try:
                                            serial = int(raw)
                                            if str(serial) != raw or (not use_1904 and serial==60): raise ValueError
                                            epoch = date(1904,1,1) if use_1904 else date(1899,12,31)
                                            value = (epoch+timedelta(days=serial-(1 if not use_1904 and serial>60 else 0))).isoformat()
                                        except (ValueError,OverflowError):
                                            invalid.append({'code':'INVALID_DATE_CELL','sheet':name,'row':number,'column':col})
                                    elif header not in INTEGER_FIELDS:
                                        invalid.append({'code':'NON_TEXT_INPUT_CELL','sheet':name,'row':number,'column':col})
                            values[col-1] = value
                        rows.append(values); numbers.append(number)
                    tables.append(_table(rows,name,source,numbers,require_profile_reference=require_profile_reference)); findings.extend(invalid)
                except (KeyError, ET.ParseError, ValueError, IndexError, AttributeError) as exc:
                    if isinstance(exc, IntakeError): raise
                    findings.append({'code':'UNREADABLE_SHEET','sheet':name})
    except IntakeError: raise
    except (BadZipFile, KeyError, ET.ParseError, ValueError, RuntimeError, OSError):
        raise IntakeError('UNREADABLE_WORKBOOK') from None
    for finding in findings: finding['file'] = source
    return {'tables':tables,'findings':findings}


def collect(tables, *, extraction_findings=()):
    """Join extracted tables by temporary Profile Reference, preserving raw data.

    Extraction hosts for documents/images/conversation must supply exact sources
    and flag unreadable portions. Never infer a reference for an orphan row.
    Findings are row-specific; valid independent profiles remain usable drafts.
    """
    tables = deepcopy(tables)
    findings = deepcopy(list(extraction_findings))
    records = {name: [] for name in SHEETS}
    for table in tables:
        if table.get('sheet') not in SHEETS: raise IntakeError('UNKNOWN_TABLE')
        records[table['sheet']].extend(table['records'])
    counts = Counter(str(r['fields'].get('Profile Reference','')).strip() for r in records['Profiles'])
    profiles = []
    if not records['Profiles']: findings.append({'code':'NO_PROFILES'})
    for record in records['Profiles']:
        fields = record['fields']; ref = str(fields.get('Profile Reference','')).strip()
        errors = []
        for key in SHEETS['Profiles'][:4]:
            if not isinstance(fields.get(key),str) or not fields[key].strip():
                errors.append({'code':'REQUIRED_BUSINESS_INPUT','field':key,'source':record['source']})
        if counts[ref] > 1: errors.append({'code':'DUPLICATE_PROFILE_REFERENCE','source':record['source']})
        joined = {name:[r for r in records[name] if str(r['fields'].get('Profile Reference','')).strip()==ref]
                  for name in SHEETS if name != 'Profiles'}
        if not joined['Audience']: errors.append({'code':'AUDIENCE_REQUIRED','source':record['source']})
        for name, children in joined.items():
            if name in ('Processing','Renewal','Validity') and len(children)>1:
                errors.append({'code':'CONFLICTING_RULE_ROWS','sheet':name,'source':record['source']})
            for child in children:
                for f in findings:
                    if (f.get('sheet') == name and f.get('row') == child['source'].get('row')
                            and f.get('file',child['source'].get('file')) == child['source'].get('file')):
                        errors.append(deepcopy(f))
                if name=='Audience' and any(not str(child['fields'].get(k,'') or '').strip() for k in ('Selection Method','Reference')):
                    errors.append({'code':'AUDIENCE_REFERENCE_REQUIRED','source':child['source']})
        for f in findings:
            if (f.get('sheet')=='Profiles' and f.get('row')==record['source'].get('row')
                    and f.get('file',record['source'].get('file'))==record['source'].get('file')): errors.append(deepcopy(f))
        errors.extend(_structured_findings(fields, joined))
        profiles.append({'profile_reference':ref,'profile':record,'children':joined,'issues':errors,
                         'state':'Needs input' if errors else 'Draft'})
    for name, rows in records.items():
        if name=='Profiles': continue
        for row in rows:
            ref = str(row['fields'].get('Profile Reference','')).strip()
            if counts[ref] != 1:
                findings.append({'code':'UNLINKED_OR_AMBIGUOUS_ROW','source':row['source']})
    return {'profiles':profiles,'findings':findings,'source_tables':tables}


def _structured_findings(profile, children):
    """Local business conflicts only; current defaults/LOVs remain with owners.

    Do not make all newly added columns required: legacy short headers and
    natural-language rules remain valid drafts, with unresolved choices handled
    by normal connected preparation before approval.
    """
    issues = []
    for area, rows in children.items():
        for row in rows:
            fields = row['fields']
            def fail(code, field):
                issues.append({'code':code,'field':field,'source':deepcopy(row['source'])})
            for field in INTEGER_FIELDS:
                value = fields.get(field)
                if value not in (None, '') and not numeric.whole(value):
                    fail('POSITIVE_WHOLE_NUMBER_REQUIRED', field)
            if area == 'Audience':
                kind = fields.get('Identifier Kind')
                report = fields.get('Selection Method') in ('Analysis report criteria', 'Analysis report', 'Analysis reports')
                if not report and kind in ('Report name', 'Report path'):
                    fail('REPORT_IDENTIFIER_KIND_MISMATCH', 'Identifier Kind')
                if report:
                    from analysis_reports import report_reference
                    try:
                        report_reference(fields.get('Reference'), identifier_kind=kind)
                    except ValueError as exc:
                        if str(exc) == 'REPORT_IDENTIFIER_KIND_MISMATCH':
                            fail('REPORT_IDENTIFIER_KIND_MISMATCH', 'Identifier Kind')
                        else:
                            fail('ANALYSIS_REPORT_REFERENCE_REQUIRED', 'Reference')
                    if any(fields.get(k) not in (None, '') for k in ('Roster Sheet', 'Identifier Column')):
                        fail('REPORT_ROSTER_INPUT_NOT_APPLICABLE', 'Selection Method')
                group = fields.get('Selection Method') == 'User group'
                if (group and kind not in (None, '', 'Group name', 'Group number', 'Name', 'Number')
                        or not group and kind in ('Group name', 'Group number')):
                    fail('GROUP_IDENTIFIER_KIND_MISMATCH', 'Identifier Kind')
                if group and any(fields.get(k) not in (None, '') for k in ('Roster Sheet', 'Identifier Column')):
                    fail('GROUP_ROSTER_INPUT_NOT_APPLICABLE', 'Selection Method')
                inclusion = fields.get('Include Manager')
                if inclusion not in (None, '', 'Reports only', 'Manager and reports'):
                    fail('MANAGER_INCLUSION_CHOICE_REQUIRED','Include Manager')
                if inclusion and fields.get('Selection Method') not in (
                        'Direct reports','Full reporting hierarchy','Directs','Hierarchy manager'):
                    fail('MANAGER_INCLUSION_NOT_APPLICABLE','Include Manager')
            if area == 'Processing':
                if profile.get('Learning Type') == 'Event':
                    if fields.get('Audience Evaluation') == 'Continuous':
                        fail('EVENT_ONCE_REQUIRED', 'Audience Evaluation')
                    if (fields.get('Initial Due Rule') in ('After a set period','Relative date')
                            or fields.get('Initial Due Quantity') or fields.get('Initial Due Unit')):
                        fail('EVENT_SPECIFIC_DUE_REQUIRED', 'Initial Due Rule')
                for prefix, mode_field in [('Initial','Initial Due Rule'),
                                           ('New Assignee','New Assignee Due Rule')]:
                    mode = fields.get(mode_field)
                    due_date = fields.get(prefix+' Due Date')
                    quantity, unit = fields.get(prefix+' Due Quantity'), fields.get(prefix+' Due Unit')
                    if (due_date and (quantity or unit)
                            or mode in ('On a specific date','Specific date') and (quantity or unit)
                            or mode in ('After a set period','Relative date') and due_date):
                        fail('CONFLICTING_DUE_INPUTS', mode_field)
                if fields.get('Audience Evaluation') == 'Once' and any(
                        fields.get(k) not in (None,'') for k in fields if
                        k.startswith('New Assignee') or k in ('Stop Date','Withdraw Active Assignments')):
                    fail('CONTINUOUS_ONLY_INPUT','Audience Evaluation')
                if profile.get('Assignment Type') == 'Voluntary' and any(
                        fields.get(k) not in (None,'') for k in fields if
                        k.startswith(('Initial Due','New Assignee Due'))):
                    fail('VOLUNTARY_DUE_INPUT','Initial Due Rule')
            if area == 'Renewal' and profile.get('Assignment Type') == 'Voluntary' and (
                    fields.get('Renewals Enabled') == 'Yes' or fields.get('Renewal Rule')):
                fail('VOLUNTARY_RENEWAL_INPUT','Renewal Rule')
            if area == 'Renewal' and profile.get('Learning Type') == 'Event' and (
                    fields.get('Renewals Enabled') == 'Yes' or fields.get('Renewal Rule')):
                fail('EVENT_RENEWAL_QUALIFICATION_REQUIRED','Renewal Rule')
            if area == 'Validity':
                expiry = fields.get('Earlier Completion Expires')
                if expiry not in (None, ''):
                    if expiry not in WORKBOOK_SCHEMA['choices']['Earlier Completion Expires']:
                        fail('EXISTING_COMPLETION_RULE_REQUIRED', 'Earlier Completion Expires')
                    if fields.get('Prior Completion Rule') == "Don't reassign":
                        fail('INAPPLICABLE_PRIOR_EXPIRY', 'Earlier Completion Expires')
                    if profile.get('Assignment Type') == 'Voluntary' and expiry == 'On new assignment due date':
                        fail('VOLUNTARY_EXPIRY_DUE', 'Earlier Completion Expires')
                    renewal_rows = children.get('Renewal', [])
                    if (expiry == 'Calculate from renewal values' and any(
                            r['fields'].get('Renewals Enabled') == 'No' for r in renewal_rows)):
                        fail('RENEWAL_EXPIRY_REQUIRED', 'Earlier Completion Expires')
    return issues


def business_requests(collected):
    """Bridge extracted business rows to reference/default/proposal preparation.

    Blank optional workbook cells are omissions, not explicit user null overrides.
    Only unambiguous native text/date fields map here. Learning references and
    current lookup/schedule/renewal choices remain business inputs for their
    declared owner interpreters; no code or identity is invented. All supplied
    advanced/unknown fields stay in pending interpretation with original sources.
    """
    requests=[]
    direct={'Assignment Name':'assignmentProfileTitle','Start Date':'assignmentProfileStartDate',
            'Note to Learners':'assignmentNotes'}
    for row in collected['profiles']:
        fields=row['profile']['fields'];native={};origins={};pending=[]
        for label,attribute in direct.items():
            value=fields.get(label)
            if label=='Assignment Name' or (value is not None and value!=''):
                native[attribute]=value
                origins[attribute]={'origin':'User-provided','source':deepcopy(row['profile']['source']),'label':label}
        for label,value in fields.items():
            if label not in set(direct)|{'Profile Reference','Learning Number or Title','Learning Type'} and value not in (None,''):
                pending.append({'area':'Profiles','label':label,'value':deepcopy(value),'source':deepcopy(row['profile']['source'])})
        for area in ('Processing','Renewal','Validity'):
            for child in row['children'][area]:
                for label,value in child['fields'].items():
                    if label!='Profile Reference' and value not in (None,''):
                        pending.append({'area':area,'label':label,'value':deepcopy(value),'source':deepcopy(child['source'])})
        requests.append({'profile_reference':row['profile_reference'],
            'source':deepcopy(row['profile']['source']),'user':native,'origins':origins,
            'learning_reference':fields.get('Learning Number or Title'),
            'learning_type':fields.get('Learning Type'),
            'audience_rows':deepcopy(row['children']['Audience']),
            'optional_children':{},
            # Structured choices are retained as business labels. The host must
            # resolve current codes and interpret these through the existing
            # defaults/renewal/configuration owners; nothing here is a payload.
            'configuration_inputs':{area:[deepcopy(child) for child in row['children'][area]]
                                    for area in ('Processing','Renewal','Validity')},
            'pending_interpretation':pending,'issues':deepcopy(row['issues']),
            'state':'Needs input' if row['issues'] else 'Draft'})
    return {'requests':requests,'findings':deepcopy(collected['findings'])}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input',type=Path)
    parser.add_argument('--sheet',choices=list(SHEETS),default='Profiles')
    parser.add_argument('--dry-run',action='store_true',help='Parse locally and show sanitized counts; no Fusion operations')
    args=parser.parse_args()
    if not args.input or not args.dry_run: parser.error('--input and --dry-run are required')
    try:
        if args.input.stat().st_size > MAX_BYTES: raise IntakeError('INVALID_INPUT_SIZE')
        data=args.input.read_bytes()
        result=read_xlsx(data,source=args.input.name) if args.input.suffix.lower()=='.xlsx' else {'tables':[csv_table(data,sheet=args.sheet,source=args.input.name)],'findings':[]}
        gathered=collect(result['tables'],extraction_findings=result['findings'])
        errors=[e['code'] for p in gathered['profiles'] for e in p['issues']]+[e['code'] for e in gathered['findings']]
        print(json.dumps({'status':'needs_input' if errors else 'draft','profiles':len(gathered['profiles']),'issue_codes':sorted(set(errors))}))
        return 1 if errors else 0
    except (OSError,IntakeError) as exc:
        print(json.dumps({'status':'blocked','failure_class':'input_validation','code':exc.code if isinstance(exc,IntakeError) else 'SOURCE_UNAVAILABLE'}));return 1


if __name__=='__main__': raise SystemExit(main())
