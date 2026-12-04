"""Read literal workbook intent and validate captured task references locally.

This module makes no network calls and grants no import approval. Reference
evidence must be captured independently by the routed core services.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import zipfile
from xml.etree import ElementTree as ET

TASK = 'EXM_MANAGE_CORPORATE_CARD_EXPENSE_TYPES_MAPPING'
HEADERS = ['Action', 'Business Unit', 'Expense Template', 'Card Expense Type Code',
           'Mapped Expense Type', 'Automatic Itemization', 'Default Itemization Expense Type']
FIELDS = ['EXM_EXPENSE_TEMPLATE.BuName', 'EXM_EXPENSE_TEMPLATE.Name',
          'CardExpenseTypeCode', 'Name', 'AutomaticItemizationFlag', 'Name1']
NS = {'s': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
REL = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'


class InputError(ValueError):
    pass


def require(ok, message):
    if not ok:
        raise InputError(message)


def read_workbook(path, environment, base_url):
    path = Path(path)
    require(path.is_file() and not path.is_symlink(), 'Workbook must be a regular local file.')
    raw = path.read_bytes()
    require(len(raw) <= 20_000_000, 'Workbook exceeds the 20 MB intake limit.')
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        require(len(names) == len(set(names)) and len(names) <= 500, 'Duplicate or excessive ZIP members.')
        require(sum(i.file_size for i in z.infolist()) <= 50_000_000, 'Expanded workbook exceeds 50 MB.')
        for name in names:
            require(not name.startswith('/') and '..' not in PurePosixPath(name).parts, 'Unsafe workbook member.')
            require(not any(k in name.lower() for k in ('vbaproject', 'externallink', 'embeddings/', 'connections.xml', 'querytables/')), 'Executable or external workbook content is not accepted.')
            if name.endswith('.rels'):
                require(not any(r.get('TargetMode') == 'External' for r in ET.fromstring(z.read(name))), 'External relationships are not accepted.')
        wb = ET.fromstring(z.read('xl/workbook.xml'))
        sheets = wb.findall('s:sheets/s:sheet', NS)
        require(len(sheets) == 1 and sheets[0].get('name') == 'Mapping Inputs', 'Expected the single Mapping Inputs worksheet.')
        rels = {r.get('Id'): r.get('Target') for r in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
        target = rels.get(sheets[0].get(REL), '')
        member = target.lstrip('/') if target.startswith('/') else 'xl/' + target
        require(member.startswith('xl/worksheets/') and '..' not in PurePosixPath(member).parts, 'Unsafe worksheet relationship.')
        strings = []
        if 'xl/sharedStrings.xml' in names:
            strings = [''.join(t.text or '' for t in e.findall('.//s:t', NS)) for e in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('s:si', NS)]
        cells = {}
        for c in ET.fromstring(z.read(member)).findall('.//s:sheetData/s:row/s:c', NS):
            address = c.get('r', '')
            require(re.fullmatch('[A-G][1-9][0-9]*', address) is not None, 'Unexpected column or invalid cell: ' + address)
            require(address not in cells, 'Duplicate cell: ' + address)
            require(c.find('s:f', NS) is None, 'Formulas are not accepted: ' + address)
            v = c.find('s:v', NS)
            inline = c.find('s:is', NS)
            value = ''
            if v is not None and v.text:
                require(c.get('t') in ('s', 'str'), 'Enter names and codes as literal text: ' + address)
                if c.get('t') == 's':
                    require(v.text.isdigit() and int(v.text) < len(strings), 'Invalid shared string: ' + address)
                    value = strings[int(v.text)]
                else:
                    value = v.text
            elif inline is not None:
                value = ''.join(t.text or '' for t in inline.findall('.//s:t', NS))
            cells[address] = value
            row = int(address[1:])
            require(not value or row <= 28 or (address[0] == 'A' and 30 <= row <= 38), 'Value outside the input table: ' + address)
        require([cells.get(c+'8', '') for c in 'ABCDEFG'] == HEADERS, 'Workbook headers changed.')
        require(cells.get('B4') == environment and cells.get('B5') == base_url, 'Workbook environment differs from the selected target.')
        operations, provenance, seen = [], [], set()
        for row in range(9, 29):
            values = [cells.get(c+str(row), '') for c in 'ABCDEFG']
            if not any(values):
                continue
            require(values[0] in ('Create', 'Update'), f'A{row}: choose Create or Update.')
            require(all(x and x.strip() for x in values[1:4]), f'Row {row}: business unit, template and card code are required.')
            identity = tuple(values[1:4])
            require(identity not in seen, f'Row {row}: duplicate mapping identity.')
            seen.add(identity)
            require(values[5] in ('', 'Y', 'N'), f'F{row}: use Y or N.')
            require(values[0] != 'Create' or bool(values[4].strip()), f'E{row}: mapped expense type is required for Create.')
            changes = {field: value for field, value in zip(FIELDS[3:], values[4:]) if value != ''}
            require(changes, f'Row {row}: no requested business change.')
            operations.append({'id': f'ROW-{row}', 'action': values[0].lower(), 'entity': 'EXM_CARD_EXP_TYPE_MAP',
                               'targetKey': dict(zip(FIELDS[:3], values[1:4])), 'values': changes,
                               'preserveOtherValues': True, 'preserveUnspecifiedRows': True})
            provenance.append({'operationId': f'ROW-{row}', 'sheet': 'Mapping Inputs', 'cells': {field: col+str(row) for field, col in zip(FIELDS, 'BCDEFG')}})
        require(operations, 'No input mapping rows are populated.')
        return {'task_code': TASK, 'environment': environment, 'base_url': base_url,
                'source_sha256': hashlib.sha256(raw).hexdigest(), 'operations': operations,
                'provenance': provenance, 'candidate_ready': False}


def validate_references(intent, package, evidence, baseline_sha256, now=None):
    """Validate exact contextual references from a complete fresh capture.

    FSM type aliases resolve within the selected template. The mapping EO
    checks the default's itemization association even if the flag is N.
    """
    now = now or datetime.now(timezone.utc)
    require(evidence.get('task_code') == TASK and evidence.get('environment') == intent['environment'] and evidence.get('base_url') == intent['base_url'], 'Reference capture target mismatch.')
    require(evidence.get('baseline_sha256') == baseline_sha256, 'Reference capture does not bind the supplied baseline.')
    try:
        captured = datetime.fromisoformat(evidence['captured_at'])
        age = (now - captured).total_seconds()
    except (KeyError, ValueError, TypeError) as exc:
        raise InputError('Reference capture requires a timezone-aware timestamp.') from exc
    require(0 <= age <= 3600, 'Reference capture is stale or future-dated.')
    require(evidence.get('baseline_complete') is True and evidence.get('baseline_source_ref'), 'Fresh complete same-task export evidence is required.')
    codes = evidence.get('card_codes', {})
    require(codes.get('lookup_type') == 'EXM_CARD_EXPENSE_TYPE' and codes.get('complete') is True and codes.get('source_ref') and codes.get('status') == 'succeeded', 'Complete enabled corporate card expense-type lookup evidence is required.')
    rows = package.rows
    for op in intent['operations']:
        key = op['targetKey']
        bu, template, code = (key[f] for f in FIELDS[:3])
        templates = [r for r in rows['EXM_EXPENSE_TEMPLATE'] if r['BuName'] == bu and r['Name'] == template]
        require(len(templates) == 1, op['id'] + ': template must exist exactly once in the selected business unit.')
        matches = [r for r in rows['EXM_CARD_EXP_TYPE_MAP'] if all(r.get(k) == v for k,v in key.items())]
        require(len(matches) == (0 if op['action'] == 'create' else 1), op['id'] + ': Create requires an absent mapping; Update requires exactly one existing mapping.')
        code_rows = [r for r in codes.get('rows', []) if r.get('LookupCode') == code and r.get('EnabledFlag') == 'Y']
        require(len(code_rows) == 1, op['id'] + ': card expense type code must resolve to exactly one enabled code in EXM_CARD_EXPENSE_TYPE.')
        old = matches[0] if matches else {}
        effective = dict(old, **op['values'])
        mapped, default, flag = (effective.get(k, '') for k in ('Name', 'Name1', 'AutomaticItemizationFlag'))
        require(mapped.strip(), op['id'] + ': mapped expense type is required.')
        if flag == 'Y':
            require(default.strip(), op['id'] + ': automatic itemization requires a default expense type.')
        if 'Name1' in op['values'] and op['values']['Name1'] != old.get('Name1', ''):
            require(flag == 'Y', op['id'] + ': importer resolution for a changed default with automatic itemization disabled is unqualified.')
        for name in [mapped] + ([default] if default else []):
            types = [r for r in rows['EXM_EXPENSE_TYPE'] if r.get('EXM_EXPENSE_TEMPLATE.BuName') == bu and r.get('EXM_EXPENSE_TEMPLATE.Name') == template and r.get('Name') == name]
            require(len(types) == 1, op['id'] + ': expense type ' + repr(name) + ' must exist exactly once within the selected template.')
        if default and default != mapped:
            links = [r for r in rows['EXM_EXPENSE_TYPE_ITEMIZATION'] if r.get('EXM_EXPENSE_TEMPLATE.BuName') == bu and r.get('EXM_EXPENSE_TEMPLATE.Name') == template and r.get('EXM_EXPENSE_TYPE.Name') == mapped and r.get('BuName') == bu and r.get('ExpTemplateName') == template and r.get('Name') == default]
            require(len(links) == 1, op['id'] + ': default expense type is not an unambiguous permitted itemization child.')
    return {'status': 'passed', 'operation_count': len(intent['operations']), 'live_import_qualified': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workbook', type=Path)
    parser.add_argument('--environment', required=True)
    parser.add_argument('--base-url', required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    require(not args.output.exists() and not args.output.is_symlink(), 'Refusing to overwrite intake output.')
    result = read_workbook(args.workbook, args.environment, args.base_url)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x') as stream:
        json.dump(result, stream, indent=2)
    print(json.dumps({'status': 'input_captured', 'operation_count': len(result['operations']), 'candidate_ready': False}))


if __name__ == '__main__':
    try:
        main()
    except (InputError, ValueError, KeyError, zipfile.BadZipFile, ET.ParseError, OSError) as exc:
        raise SystemExit(str(exc))
