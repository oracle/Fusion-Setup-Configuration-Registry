"""Validate mapping-rule workbooks against fresh destination lookup evidence.

Offline only. Workbook lookup sheets are presentation, never validation authority.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import zipfile
from datetime import date, datetime, timezone
from pathlib import Path
from xml.etree import ElementTree as ET
from scoped_lookup_read import SCOPED_SCHEMA, verify_scoped

TASK = 'EXM_MANAGE_CORPORATE_CARD_EXPENSE_TYPE_MAPPING_RULES'
TYPE = 'EXM_MAP_TYPE'
CODE = 'ORA_EXM_MAP_CODE'
TARGET = 'EXM_CARD_EXPENSE_TYPE'
HEADERS = {
    'Mapping Rules': ['Name', 'Source Lookup Type', 'Description', 'Description Language', 'Default Card Expense Type'],
    'Code Mappings': ['Name', 'Source Lookup Type', 'Source Lookup Code', 'Card Expense Type'],
}
REFERENCE_SHEETS = {'Lookup Types', 'Source Codes', 'Card Expense Types', 'Description Languages'}


def description_languages(baseline):
    """Existing-rule edit choices; never an installed-language inventory."""
    parents = {(r['FromLookupType'], r['MapTypeCode']) for r in baseline[TYPE]}
    names = {r['MapTypeCode'].casefold() for r in baseline[TYPE]}
    if len(parents) != len(baseline[TYPE]) or len(names) != len(baseline[TYPE]):
        raise ValueError('Ambiguous baseline rule identity')
    seen, result = set(), []
    for row in baseline[TYPE+'_TRANSLATION']:
        parent = (row[TYPE+'.FromLookupType'], row[TYPE+'.MapTypeCode'])
        language = row['Language']
        key = parent + (language,)
        if parent not in parents or key in seen or not isinstance(language, str) or not re.fullmatch(r'[A-Za-z0-9_\-]{1,4}', language):
            raise ValueError('Missing, duplicate or orphan rule language')
        seen.add(key)
        result.append({'Name': parent[1], 'SourceLookupType': parent[0], 'Language': language})
    return sorted(result, key=lambda r: (r['Name'], r['SourceLookupType'], r['Language']))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def canonical_path(value):
    path = Path(value).absolute()
    if (".." in path.parts or any(part.is_symlink() for part in (path, *path.parents))
            or path.resolve() != path):
        raise ValueError("Project paths must be canonical and free of symbolic links")
    return path


def workspace_project(output):
    output = canonical_path(output)
    project = next((path for path in output.parents if (path / "state/project-state.json").is_file()), None)
    if project is None or project.name == "_template":
        raise ValueError("An initialized project is required")
    state_path = canonical_path(project / "state/project-state.json")
    if state_path.stat().st_size > 1024 * 1024:
        raise ValueError("Project state is too large")
    state = json.loads(state_path.read_text(encoding="utf-8"))
    if (not isinstance(state, dict) or state.get("project_id") != project.name
            or state.get("status") not in ("initialized", "in_progress", "blocked", "ready_for_review")):
        raise ValueError("Select an initialized project with an active authoring lifecycle")
    return project


def workspace_path(value, project, roots, *, existing=False):
    path = canonical_path(value)
    if not any(project / root in path.parents for root in roots):
        raise ValueError("Artifact path must remain in the selected project")
    if existing and not path.is_file():
        raise ValueError("The selected project artifact must be an existing file")
    if not existing and path.exists():
        raise ValueError("Choose a new project artifact path")
    return path


def write_json(path, value):
    from artifact_publication import publish_json

    project = workspace_project(path)
    path = workspace_path(path, project, ('artifacts', 'blueprints'))
    publish_json(path, value, ensure_ascii=False)


def read_package(path, environment):
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        expected = {TYPE+'.csv', CODE+'.csv', TYPE+'_TRANSLATION.csv', 'ASM_SETUP_CSV_METADATA.xml'}
        if len(names) != len(set(names)) or set(names) != expected:
            raise ValueError('Unexpected or duplicate FSM members')
        if any(i.file_size > 10_000_000 for i in z.infolist()) or sum(i.file_size for i in z.infolist()) > 30_000_000:
            raise ValueError('Oversize FSM package')
        raw = z.read('ASM_SETUP_CSV_METADATA.xml')
        if b'<!DOCTYPE' in raw.upper() or b'<!ENTITY' in raw.upper():
            raise ValueError('Unsafe FSM metadata')
        metadata = ET.fromstring(raw)
        for key, value in [('ObjectShortName', TASK), ('ObjectType', 'TASK'), ('ProcessStatus', 'COMPLETED'), ('ProcessEnv', environment)]:
            if metadata.findtext('.//'+key) != value:
                raise ValueError('Baseline task, completion or environment mismatch: '+key)
        result = {}
        for name in sorted(expected - {'ASM_SETUP_CSV_METADATA.xml'}):
            rows = list(csv.reader(io.StringIO(z.read(name).decode('utf-8-sig'))))
            if not rows or len(rows[0]) != len(set(rows[0])) or any(len(r) != len(rows[0]) for r in rows[1:]):
                raise ValueError('Malformed baseline CSV: '+name)
            result[name[:-4]] = [dict(zip(rows[0], r)) for r in rows[1:]]
        return result


def source_scope(snapshot):
    return snapshot['sourceLookupType'] if snapshot.get('schemaVersion') == SCOPED_SCHEMA else None


def references(snapshot, environment, baseline_sha256, now=None):
    now = now or datetime.now(timezone.utc)
    if snapshot.get('schemaVersion') not in ('card-mapping-references-v1', SCOPED_SCHEMA) or snapshot.get('taskCode') != TASK:
        raise ValueError('Wrong lookup evidence contract')
    if snapshot.get('environment') != environment or snapshot.get('baselineSha256') != baseline_sha256:
        raise ValueError('Lookup evidence is for a different target or baseline')
    captured = datetime.fromisoformat(snapshot['capturedAt'].replace('Z', '+00:00'))
    if captured.tzinfo is None or not 0 <= (now-captured).total_seconds() <= 86400:
        raise ValueError('Lookup evidence must be complete and no older than 24 hours')
    if snapshot.get('complete') is not True or not isinstance(snapshot.get('types'), list):
        raise ValueError('Lookup collection is incomplete or unavailable')
    types = {}
    for item in snapshot['types']:
        name = item.get('LookupType')
        if not isinstance(name, str) or not name or name in types:
            raise ValueError('Missing or ambiguous lookup type')
        types[name] = item
    if TARGET not in types or not isinstance(snapshot.get('codes'), dict) or set(snapshot['codes']) != set(types):
        raise ValueError('Missing lookup type/code population')
    codes, mapping_targets, dated = {}, {}, {}
    for name, rows in snapshot['codes'].items():
        if not isinstance(rows, list):
            raise ValueError('Malformed lookup population')
        seen, enabled, ambiguous = set(), {}, set()
        for row in rows:
            code = row.get('LookupCode')
            if not isinstance(code, str) or not code or row.get('EnabledFlag') not in {'Y', 'N'}:
                raise ValueError('Missing lookup code or enabled status')
            if code in seen:
                ambiguous.add(code)
            seen.add(code)
            dates = []
            for field in ('StartDateActive', 'EndDateActive'):
                if field not in row:
                    raise ValueError('Missing lookup effective dates')
                value = row[field]
                parsed = date.fromisoformat(value) if value is not None else None
                if parsed is not None and parsed.isoformat() != value:
                    raise ValueError('Lookup effective dates must use YYYY-MM-DD')
                dates.append(parsed)
            start, end = dates
            if start and end and end < start:
                raise ValueError('Invalid lookup date range')
            if row['EnabledFlag'] == 'Y':
                enabled[code] = row
        # A duplicate in another source domain must not block unrelated inputs.
        # Exclude every ambiguous code; never select the first matching row.
        enabled = {code: row for code, row in enabled.items() if code not in ambiguous}
        dated[name] = {code for code, row in enabled.items()
                       if row['StartDateActive'] is not None or row['EndDateActive'] is not None}
        codes[name] = {code: row for code, row in enabled.items() if code not in dated[name]}
        if name == TARGET:
            mapping_targets = enabled
    if snapshot['schemaVersion'] == SCOPED_SCHEMA:
        codes[TARGET] = verify_scoped(snapshot, types, codes, mapping_targets)
        dated[TARGET] = set()
    return types, codes, mapping_targets, dated


def lookup_issue(code, eligible, dated, field, date_context):
    if code in eligible:
        return None
    if code in dated:
        return f'{field} requires verified {date_context} eligibility'
    return f'{field} is missing, ambiguous or disabled'


def read_workbook(path):
    # Reject executable and external features before parsing any cell values.
    with zipfile.ZipFile(path) as z:
        if len(z.namelist()) != len(set(z.namelist())) or sum(i.file_size for i in z.infolist()) > 50_000_000:
            raise ValueError('Invalid or oversize workbook')
        for n in z.namelist():
            if any(x in n.lower() for x in ('vbaproject', 'macrosheets/', 'activex/', 'externallink', 'connections.xml', 'embeddings/')):
                raise ValueError('Macros, external links and embedded objects are unsupported')
            if n.endswith('.rels'):
                raw = z.read(n)
                if b'<!DOCTYPE' in raw.upper() or b'<!ENTITY' in raw.upper():
                    raise ValueError('Unsafe workbook relationship XML')
                relationships = ET.fromstring(raw)
                if any(r.attrib.get('TargetMode', '').casefold() == 'external'
                       for r in relationships.iter()):
                    raise ValueError('External workbook relationships are unsupported')
    from openpyxl import load_workbook
    wb = load_workbook(path, read_only=True, data_only=False, keep_links=False)
    try:
        if set(wb.sheetnames) != set(HEADERS) | REFERENCE_SHEETS:
            raise ValueError('Workbook sheet names do not match the template')
        model = {}
        for name, headers in HEADERS.items():
            ws = wb[name]
            if ws.max_row is None or ws.max_column is None:
                ws.calculate_dimension(force=True)
            if ws.max_row > 100_000 or ws.max_column > 30:
                raise ValueError('Input area exceeds supported workbook limits')
            for row in ws.iter_rows():
                if any(c.data_type == 'f' for c in row):
                    raise ValueError('Formula in input sheet: '+name)
            normalize = lambda v: re.sub(r'[\s*†‡]+$', '', str(v or '')).casefold()
            header_values = [c.value for c in next(ws.iter_rows(min_row=4, max_row=4))]
            actual = [normalize(value) for value in header_values]
            wanted = [normalize(v) for v in headers]
            if actual[:len(headers)] != wanted or any(v is not None and v != '' for v in header_values[len(headers):]):
                raise ValueError('Missing, duplicate, unknown or reordered headers: '+name)
            rows = []
            for number, cells in enumerate(ws.iter_rows(min_row=5), 5):
                values = [c.value for c in cells]
                if any(v is not None and v != '' for v in values[len(headers):]):
                    raise ValueError(f'{name} row {number}: values outside the declared input columns')
                values = values[:len(headers)]
                if all(v is None or v == '' for v in values):
                    continue
                if any(v is not None and not isinstance(v, str) for v in values):
                    raise ValueError(f'{name} row {number}: enter identifiers and values as text')
                row = dict(zip(headers, [v if v is not None else '' for v in values]))
                row['_row'] = number
                rows.append(row)
            model[name] = rows
        # Hidden lookup cells cannot smuggle formulas into a correction workbook.
        for name in REFERENCE_SHEETS:
            ws=wb[name]
            if ws.max_row is None or ws.max_column is None:
                try:
                    ws.calculate_dimension(force=True)
                except UnboundLocalError:
                    # openpyxl cannot infer dimensions for an empty worksheet.
                    # References are authoritative in the separate snapshot.
                    continue
            if ws.max_row>100_000 or ws.max_column>30:
                raise ValueError('Reference sheet dimensions exceed supported limits')
            if any(c.data_type == 'f' for row in ws.iter_rows() for c in row):
                raise ValueError('Formula in lookup data sheet: '+name)
        return model
    finally:
        wb.close()


def _validate_existing_intake(model, baseline, snapshot, environment, baseline_sha256):
    types, codes, mapping_targets, dated = references(snapshot, environment, baseline_sha256)
    scope = source_scope(snapshot)
    issues, operations, description_edits = [], [], []
    languages = {(r['SourceLookupType'], r['Name'], r['Language']) for r in description_languages(baseline)}
    parents, names, children = {}, {}, {}
    for row in baseline[TYPE]:
        key = (row['FromLookupType'], row['MapTypeCode'])
        if key in parents or row['MapTypeCode'].casefold() in names:
            raise ValueError('Ambiguous baseline rule identity')
        parents[key] = row
        names[row['MapTypeCode'].casefold()] = key
    for row in baseline[CODE]:
        key = (row[TYPE+'.FromLookupType'], row[TYPE+'.MapTypeCode'], row['FromLookupCode'])
        if key in children or key[:2] not in parents or (row['FromLookupType'], row['MapTypeCode']) != key[:2]:
            raise ValueError('Duplicate, orphan or inconsistent baseline mapping')
        children[key] = row
    supplied, seen_names = {}, set()
    def problem(sheet, row, message):
        issues.append({'sheet':sheet, 'row':row.get('_row'), 'message':message})
    def bounded(value, maximum, sheet, row, field):
        if len(value) > maximum or (value and value != value.strip()):
            problem(sheet, row, field+': too long or has surrounding whitespace')
    for sheet in HEADERS:
        seen = set()
        for row in model[sheet]:
            name, source = row['Name'], row['Source Lookup Type']
            key = (source, name)
            bounded(name,30,sheet,row,'Name'); bounded(source,30,sheet,row,'Source Lookup Type')
            if not name or not source or source not in types or (scope and source != scope):
                problem(sheet,row,'Name and a valid source lookup type are required')
            if name.casefold() in names and names[name.casefold()] != key:
                problem(sheet,row,'Existing rule name belongs to a different source type; renaming/reparenting is unsupported')
            identity = key if sheet=='Mapping Rules' else key+(row['Source Lookup Code'],)
            if identity in seen:
                problem(sheet,row,'Duplicate identity')
            seen.add(identity)
            if sheet=='Mapping Rules':
                if name.casefold() in seen_names:
                    problem(sheet,row,'Rule names must be unique irrespective of case')
                seen_names.add(name.casefold())
                supplied[key] = row
                bounded(row['Description'],240,sheet,row,'Description')
                language = row['Description Language']
                if row['Description'] and not language:
                    problem(sheet,row,'Description Language is required when Description is supplied')
                elif language and not row['Description']:
                    problem(sheet,row,'Enter Description with its language, or leave both blank to preserve translations')
                elif language and key not in parents:
                    problem(sheet,row,'Description for a new rule awaits installed-language qualification')
                elif language and key+(language,) not in languages:
                    problem(sheet,row,'Description Language is not an existing translation of the selected rule')
                value = row['Default Card Expense Type']
                if value and value != 'Clear':
                    issue = lookup_issue(value, codes[TARGET], dated[TARGET], 'Default card type', 'Fusion application date')
                    if issue:
                        problem(sheet, row, issue)
            else:
                feed, value = row['Source Lookup Code'], row['Card Expense Type']
                bounded(feed,30,sheet,row,'Source Lookup Code')
                issue = lookup_issue(feed, codes.get(source, {}), dated.get(source, ()), 'Source lookup code', 'Fusion database date')
                if issue:
                    problem(sheet, row, issue)
                if value and value != 'Clear' and value not in mapping_targets:
                    problem(sheet,row,'Card expense type is missing, ambiguous or disabled')
                if key not in parents and key not in supplied:
                    problem(sheet,row,'New mapping requires its rule header on Mapping Rules')
                if value == 'Clear' and identity not in children:
                    problem(sheet,row,'Clear applies only to existing mappings')
    for key, row in supplied.items():
        old = parents.get(key)
        values = {}
        if row['Description'] and row['Description Language']:
            description_edits.append({'targetKey':{'FromLookupType':key[0],'MapTypeCode':key[1]},'language':row['Description Language'],'description':'' if row['Description']=='Clear' else row['Description'],'clear':row['Description']=='Clear'})
        for label, field in [('Default Card Expense Type','DefaultLookupCode')]:
            value = row[label]
            if value == 'Clear':
                if old is None: problem('Mapping Rules',row,'Clear applies only to existing rules')
                else: values[field] = ''
            elif value != '': values[field] = value
        if old is None:
            values.update(FromApplicationShortName='EXM',ToApplicationShortName='EXM',ToLookupType=TARGET)
            if 'DefaultLookupCode' not in values:
                if 'MISCELLANEOUS' in dated[TARGET]:
                    problem('Mapping Rules', row, 'Miscellaneous default requires verified Fusion application date eligibility; select a verified default')
                elif 'MISCELLANEOUS' not in codes[TARGET]:
                    problem('Mapping Rules',row,'The source-backed Miscellaneous default is unavailable; select a valid default')
                else: values['DefaultLookupCode']='MISCELLANEOUS'
        else:
            values={k:v for k,v in values.items() if old[k]!=v}
        if values:
            operations.append({'entity':TYPE,'action':'create' if old is None else 'update','targetKey':{'FromLookupType':key[0],'MapTypeCode':key[1]},'values':values})
    for row in model['Code Mappings']:
        key=(row['Source Lookup Type'],row['Name'],row['Source Lookup Code'])
        old=children.get(key)
        value=row['Card Expense Type']
        if old is not None and (value=='' or (value!='Clear' and value==old['ToLookupCode'])):
            continue
        values={'ToLookupCode':'' if value=='Clear' else value}
        if old is None: values.update(MapTypeCode=key[1],FromLookupType=key[0])
        operations.append({'entity':CODE,'action':'create' if old is None else 'update','targetKey':{TYPE+'.FromLookupType':key[0],TYPE+'.MapTypeCode':key[1],'FromLookupCode':key[2]},'values':values})
        # FSM nesting requires a parent row even for a child-only update.
        if not any(o['entity']==TYPE and o['targetKey']=={'FromLookupType':key[0],'MapTypeCode':key[1]} for o in operations) and key[:2] in parents:
            operations.insert(0,{'entity':TYPE,'action':'update','targetKey':{'FromLookupType':key[0],'MapTypeCode':key[1]},'values':{'Description':parents[key[:2]]['Description']}})
    operations.sort(key=lambda o: (o['entity']!=TYPE, str(o['targetKey'])))
    for i, op in enumerate(operations,1): op['id']=f'OP-{i:03d}'
    populated = any(model[s] for s in HEADERS)
    return {'schemaVersion':'card-mapping-intake-v2','taskCode':TASK,'status':'needs_correction' if issues else 'needs_input' if not populated else 'no_change' if not operations and not description_edits else 'validated','issues':issues,'operations':operations if not issues else [],'requestedDescriptionEdits':description_edits if not issues else [],'baselineSha256':baseline_sha256,'lookupCapturedAt':snapshot['capturedAt'],'liveQualified':False}


def validate(model, baseline, snapshot, environment, baseline_sha256, installed_languages=None):
    if installed_languages is None:
        return _validate_existing_intake(model, baseline, snapshot, environment, baseline_sha256)
    from create_grouping import validate as grouped_validate
    return grouped_validate(model,baseline,snapshot,environment,baseline_sha256,installed_languages,_validate_existing_intake)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--workbook',type=Path,required=True)
    p.add_argument('--baseline',type=Path,required=True)
    p.add_argument('--references',type=Path,required=True)
    p.add_argument('--environment',required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--installed-languages',type=Path,help='Separately captured language snapshot; local shape/membership only, no Create execution authority')
    a=p.parse_args()
    project = workspace_project(a.output)
    output = workspace_path(a.output, project, ('artifacts', 'blueprints'))
    workbook = workspace_path(a.workbook, project, ('artifacts',), existing=True)
    baseline = workspace_path(a.baseline, project, ('exports', 'artifacts'), existing=True)
    references_path = workspace_path(a.references, project, ('artifacts',), existing=True)
    languages = None
    if a.installed_languages:
        installed = workspace_path(a.installed_languages, project, ('artifacts',), existing=True)
        languages = json.loads(installed.read_text())
    result = validate(read_workbook(workbook), read_package(baseline, a.environment),
                      json.loads(references_path.read_text()), a.environment, sha(baseline), languages)
    write_json(output, result)
    print(json.dumps({'status':result['status'],'issues':len(result['issues']),'operations':len(result['operations'])}))
    return 2 if result['issues'] else 0


if __name__=='__main__':
    raise SystemExit(main())
