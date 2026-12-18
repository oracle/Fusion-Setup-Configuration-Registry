#!/usr/bin/env python3
"""Read a linked business workbook for local assessment. No target calls or loads."""
import argparse
import copy
from datetime import date, datetime
import hashlib
from io import BytesIO
import json
from pathlib import Path
import re
import zipfile
from xml.etree import ElementTree as ET

import recommendation_intake as I

LAYOUT = json.loads((Path(__file__).resolve().parents[1] / 'schemas/recommendation-workbook-layout.json').read_text())
MAX_BYTES = 20 * 1024 * 1024
MAX_EXPANDED_BYTES = 80 * 1024 * 1024
MAX_ROWS = 10000
MAX_COLUMNS = 100


def populated(value):
    return value is not None and not (isinstance(value, str) and not value.strip())


def source(sheet, row, column=None):
    result = {'sheet': sheet, 'row': row}
    if column is not None:
        result['column'] = column
    return result


def guard_package(blob):
    I.require(len(blob) <= MAX_BYTES, 'Workbook exceeds the supported size')
    try:
        with zipfile.ZipFile(BytesIO(blob)) as archive:
            entries = archive.infolist()
            names = [e.filename for e in entries]
            I.require(len(entries) <= 2000 and len(names) == len(set(names)), 'Ambiguous or excessive package entries')
            I.require(sum(e.file_size for e in entries) <= MAX_EXPANDED_BYTES, 'Expanded workbook is too large')
            I.require(all(not e.flag_bits & 1 for e in entries), 'Encrypted workbook is unsupported')
            for name in names:
                low = name.lower()
                I.require(not any(x in low for x in ('vbaproject', 'macrosheets/', 'externallinks/', 'embeddings/', 'activex/', 'connections.xml', 'querytables/')),
                          'Macros, external data and embedded objects are unsupported')
                if name.endswith(('.xml', '.rels')):
                    raw = archive.read(name)
                    I.require(b'<!DOCTYPE' not in raw.upper() and b'<!ENTITY' not in raw.upper(), 'XML entities are unsupported')
                    root = ET.fromstring(raw)
                    if low.startswith('xl/worksheets/') and low.endswith('.xml'):
                        for row in root.iter('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}row'):
                            I.require(1 <= int(row.get('r', '0')) <= MAX_ROWS, 'Sheet exceeds supported row bounds')
                        for cell in root.iter('{http://schemas.openxmlformats.org/spreadsheetml/2006/main}c'):
                            match = re.fullmatch(r'([A-Z]+)([1-9][0-9]*)', cell.get('r', ''))
                            I.require(match is not None, 'Invalid cell position')
                            column = 0
                            for letter in match[1]: column = column * 26 + ord(letter) - 64
                            I.require(column <= MAX_COLUMNS and int(match[2]) <= MAX_ROWS, 'Cell exceeds supported bounds')
                    if name.endswith('.rels'):
                        I.require(not any(e.get('TargetMode', '').lower() == 'external' for e in root), 'External links are unsupported')
                    if name == '[Content_Types].xml':
                        I.require(not any('macro' in e.get('ContentType', '').lower() for e in root), 'Macro-enabled workbooks are unsupported')
    except (zipfile.BadZipFile, ET.ParseError, RuntimeError) as exc:
        raise I.IntakeError('Invalid workbook package') from exc


def read_tables(blob):
    guard_package(blob)
    from openpyxl import load_workbook
    workbook = load_workbook(BytesIO(blob), read_only=True, data_only=False, keep_links=False)
    try:
        required = set(LAYOUT['sheets']) | set(LAYOUT['guideSheets'])
        I.require(required <= set(workbook.sheetnames), 'Required workbook sheet is missing')
        I.require(set(workbook.sheetnames) == required, 'Unknown sheet; move its meaningful inputs into the defined contract')
        tables = {}
        for name in LAYOUT['sheets']:
            sheet = workbook[name]
            # Declared dimensions may be missing or stale after users append rows.
            # Trust bounded physical cells, not a cached range that could drop input.
            sheet.reset_dimensions()
            sheet.calculate_dimension(force=True)
            I.require(sheet.max_row <= MAX_ROWS and sheet.max_column <= MAX_COLUMNS, 'Sheet exceeds supported row/column bounds')
            # Reading formulas rather than cached values prevents formula identifiers from passing.
            rows = []
            for cells in sheet.iter_rows(min_row=LAYOUT['headerRow']):
                rows.append([{'value': c.value, 'type': c.data_type} for c in cells])
            tables[name] = rows
        return tables
    finally:
        workbook.close()


def parse_tables(tables, context, *, defaults=None, workbook_fingerprint=None):
    """Tables start with header row 5; retain original physical sheet/row positions."""
    records, issues = {}, []
    for sheet, fields in LAYOUT['sheets'].items():
        rows = tables.get(sheet)
        I.require(isinstance(rows, list) and bool(rows), 'Missing headers on ' + sheet)
        headers = []
        for cell in rows[0]:
            value = cell['value']
            I.require(cell.get('type') not in ('f', 'e'), 'Formula/error header on ' + sheet)
            I.require(value is None or isinstance(value, str), 'Headers must be text on ' + sheet)
            header = value.strip() if isinstance(value, str) else ''
            headers.append(LAYOUT.get('headerAliases', {}).get(sheet, {}).get(header, header))
        named = [h for h in headers if h]
        I.require(len(named) == len(set(named)), 'Duplicate header on ' + sheet)
        I.require(set(LAYOUT['requiredHeaders'][sheet]) <= set(named), 'Missing key/inclusion header on ' + sheet)
        records[sheet] = []
        for offset, cells in enumerate(rows[1:], LAYOUT['firstDataRow']):
            I.require(len(cells) <= len(headers), 'Data extends beyond header columns')
            record = {'values': {}, 'source': source(sheet, offset), 'errors': [], 'fields': {}}
            for col, (header, cell) in enumerate(zip(headers, cells), 1):
                value = cell['value']
                if not populated(value):
                    continue
                if header in LAYOUT['explanatoryHeaders']:
                    continue
                ref = source(sheet, offset, col)
                if header not in fields:
                    record['errors'].append({'field': header or 'unnamed column', 'message': 'Populated unrecognized column', 'source': ref})
                    continue
                field = fields[header]
                record['fields'][field] = ref
                if cell.get('type') in ('f', 'e'):
                    record['errors'].append({'field': field, 'message': 'Formula or error cell is not an input value', 'source': ref})
                    continue
                if isinstance(value, datetime):
                    if field not in ('startDate', 'stopDate') or value.time().isoformat() != '00:00:00' or value.tzinfo:
                        record['errors'].append({'field': field, 'message': 'Expected text or a date-only date cell', 'source': ref})
                        continue
                    value = value.date().isoformat()
                elif isinstance(value, date) and field in ('startDate', 'stopDate'):
                    value = value.isoformat()
                if not isinstance(value, str):
                    record['errors'].append({'field': field, 'message': 'Use text for identifiers and choices; numeric coercion is unsafe', 'source': ref})
                    continue
                record['values'][field] = LAYOUT.get('valueAliases', {}).get(sheet, {}).get(field, {}).get(value, value)
            if record['values'] or record['errors']:
                records[sheet].append(record)

    parents = records['Profiles']
    by_key = {}
    for parent in parents:
        key = parent['values'].get('profileKey')
        if key:
            by_key.setdefault(key, []).append(parent)
        parent['children'] = {'Selections': [], 'Audiences': [], 'Matching rules': []}
        parent['warnings'] = []
    for sheet in ('Selections', 'Audiences', 'Matching rules'):
        for child in records[sheet]:
            matches = by_key.get(child['values'].get('profileKey'), [])
            if not matches:
                issues.append({'field': 'profileKey', 'message': 'Orphan child or invalid parent key', 'source': child['source']})
                issues.extend(child['errors'])
            else:
                # A selected duplicate parent key cannot be silently disambiguated by exclusion.
                for parent in matches:
                    if parent['values'].get('include') == 'Yes':
                        parent['children'][sheet].append(child)
                        if len(matches) > 1:
                            parent['errors'].append({'field': 'profileKey', 'message': 'Ambiguous parent key including excluded rows', 'source': parent['source']})

    normalized = []
    for parent in parents:
        p = copy.deepcopy(parent['values'])
        p['selections'] = [{k: v for k, v in c['values'].items() if k != 'profileKey'} for c in parent['children']['Selections']]
        p['audiences'] = [{k: v for k, v in c['values'].items() if k != 'profileKey'} for c in parent['children']['Audiences']]
        matching = {}
        seen_matching = set()
        for row in parent['children']['Matching rules']:
            values = {k: v for k, v in row['values'].items() if k != 'profileKey'}
            token = I.digest(values)
            if token in seen_matching:
                parent['warnings'].append('Identical matching row collapsed; original source retained: Matching rules row ' + str(row['source']['row']))
                continue
            seen_matching.add(token)
            for k, v in values.items():
                if k in matching and matching[k] != v:
                    parent['errors'].append({'field': k, 'message': 'Conflicting matching rows', 'source': row['source']})
                matching[k] = v
        p['matching'] = matching
        normalized.append(p)
    request = {'operation': 'create', 'context': context, 'profiles': normalized, 'defaults': defaults or {}}
    # Validate context even for a withdrawal-only workbook.
    if normalized:
        assessment = I.assess(request)
    else:
        assessment = I.assess({**request, 'profiles': [{'include': 'No'}]})
        assessment.update(units=[], excludedCount=0)
    for unit, parent in zip(assessment['units'], parents):
        unit['source'] = parent['source']
        unit['sourceFields'] = parent['fields']
        unit['childSources'] = {k: [c['source'] for c in children] for k, children in parent['children'].items()}
        unit['warnings'].extend(parent['warnings'])
        if unit['status'] == 'excluded':
            # Inclusion-cell errors must not silently exclude a formula whose cached result was Yes.
            critical = [e for e in parent['errors'] if e['field'] == 'include']
            if not critical:
                continue
            unit['errors'].extend(critical)
        else:
            unit['errors'].extend(parent['errors'])
            for children in parent['children'].values():
                for child in children:
                    unit['errors'].extend(child['errors'])
        if unit['errors']:
            unit['status'] = 'blocked'
        for field, sheet in (('selections', 'Selections'), ('audiences', 'Audiences')):
            for child in unit.get(field, []):
                child['sources'] = [parent['children'][sheet][i - 1]['source'] for i in child['sourceRows']]

    withdrawals = []
    seen = {}
    for row in records['Withdrawals']:
        values = row['values']
        unit = {'request': values, 'source': row['source'], 'sourceFields': row['fields'], 'errors': [], 'status': 'excluded', 'liveReady': False}
        withdrawals.append(unit)
        include = values.get('include', '')
        critical = [e for e in row['errors'] if e['field'] == 'include']
        if include in ('', 'No') and not critical:
            continue
        unit['errors'].extend(row['errors'])
        if include != 'Yes':
            unit['errors'].append({'field': 'include', 'message': 'Use explicit Yes or No'})
        for field in ('requestKey', 'reference', 'reason'):
            if not I.nonblank(values.get(field)):
                unit['errors'].append({'field': field, 'message': 'Required withdrawal input is missing'})
        if values.get('requestKey'):
            seen.setdefault(values['requestKey'], []).append(unit)
        unit['status'] = 'blocked' if unit['errors'] else 'local_ready'
        unit['requiredReferenceChecks'] = ['Resolve exact current recommendation and valid reason', 'Confirm protected New/Read action and exact approval; no status supplied by workbook is authoritative']
    for duplicates in seen.values():
        if len(duplicates) > 1:
            for unit in duplicates:
                unit['status'] = 'blocked'
                unit['errors'].append({'field': 'requestKey', 'message': 'Duplicate selected withdrawal key'})

    units = assessment['units'] + withdrawals
    selected = [u for u in units if u['status'] != 'excluded']
    ready = sum(u['status'] == 'local_ready' for u in selected)
    fingerprint = workbook_fingerprint or I.digest(json.loads(json.dumps(tables, default=lambda value: {'dateCell': value.isoformat()})))
    return {'status': 'local_ready' if selected and ready == len(selected) and not issues else 'needs_correction',
            'liveReady': False, 'workbookFingerprint': fingerprint,
            'proposalFingerprint': I.digest({'workbookFingerprint': fingerprint, 'context': context, 'defaults': defaults or {}}),
            'context': copy.deepcopy(context), 'profiles': assessment['units'], 'withdrawals': withdrawals,
            'issues': issues, 'selectedCount': len(selected), 'locallyReadyCount': ready,
            'blockedCount': len(selected) - ready, 'excludedCount': len(units) - len(selected),
            'scope': 'Local workbook assessment only; no live references, mapping, approval or execution verified'}


def assess_file(path, context, defaults=None):
    path = Path(path)
    I.require(path.is_file() and path.suffix.lower() == '.xlsx', 'Expected an existing XLSX file')
    I.require(path.stat().st_size <= MAX_BYTES, 'Workbook exceeds supported size')
    blob = path.read_bytes()
    return parse_tables(read_tables(blob), context, defaults=defaults,
                        workbook_fingerprint=hashlib.sha256(blob).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True)
    parser.add_argument('--operation-date', required=True)
    parser.add_argument('--time-zone', required=True)
    parser.add_argument('--dry-run', required=True, action='store_true')
    args = parser.parse_args()
    try:
        result = assess_file(args.input, {'operationDate': args.operation_date, 'timeZone': args.time_zone})
        print(json.dumps(result, indent=2))
        return 0 if result['status'] == 'local_ready' else 1
    except (ValueError, TypeError, KeyError, IndexError, OSError, zipfile.BadZipFile):
        print(json.dumps({'status': 'blocked', 'liveReady': False, 'failureClass': 'input validation',
                          'message': 'Workbook structure, package or context is invalid; no execution performed'}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
