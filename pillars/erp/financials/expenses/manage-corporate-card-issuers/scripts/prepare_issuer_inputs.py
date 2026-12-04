#!/usr/bin/env python3
"""Prepare reviewed JSON designs from JSON, CSV or explicitly mapped XLSX cells/tables."""
import argparse
import csv
import json
from pathlib import Path
from issuer_validation import FIELDS, KEYS, check_inputs, design_digest


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result: raise ValueError(f'Duplicate JSON key: {key}')
        result[key] = value
    return result


def read_json(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'), object_pairs_hook=unique_object)


def headers_map(headers, mapping):
    if not headers or any(not isinstance(h, str) or not h or h != h.strip() for h in headers):
        raise ValueError('Column headers must be nonblank text without surrounding whitespace.')
    if len(set(headers)) != len(headers): raise ValueError('Duplicate column headers.')
    if not isinstance(mapping, dict) or set(mapping) - set(headers): raise ValueError('Column mapping refers to absent headers.')
    mapped = [mapping.get(h, h) for h in headers]
    if any(not isinstance(h, str) or h not in FIELDS for h in mapped): raise ValueError('Unknown/unmapped issuer columns. Preserve separate setup scope outside this design.')
    if len(set(mapped)) != len(mapped): raise ValueError('Multiple columns map to one field.')
    return mapped


def table_rows(headers, body, mapping):
    names = headers_map(headers, mapping)
    rows = []
    for number, values in body:
        if len(values) != len(names): raise ValueError(f'Row {number}: column count differs from header.')
        if all(v in ('', None) for v in values): continue
        row = {}
        for field, value in zip(names, values):
            if value is None or value == '': continue
            if not isinstance(value, str): raise ValueError(f'Row {number}, {field}: enter text; numeric/date/Boolean coercion would lose original input.')
            row[field] = value
        rows.append(row)
    return rows


def load_input(path, mapping=None, sheet=None, cells=None):
    path = Path(path); mapping = mapping or {}
    if path.suffix.lower() == '.json':
        if mapping or cells or sheet: raise ValueError('JSON designs already use canonical keys; workbook/column options are not applicable.')
        return read_json(path)
    if path.suffix.lower() == '.csv':
        if cells or sheet: raise ValueError('Cell/sheet mappings require XLSX.')
        with path.open(newline='', encoding='utf-8-sig') as stream:
            reader = csv.reader(stream, strict=True)
            headers = next(reader, [])
            return table_rows(headers, enumerate(reader, 2), mapping)
    if path.suffix.lower() != '.xlsx': raise ValueError('Use JSON, CSV or XLSX. Free text requires an explicitly reviewed structured design.')
    if not sheet: raise ValueError('XLSX sheet must be selected explicitly.')
    try: import openpyxl
    except ImportError as exc: raise ValueError('XLSX requires openpyxl from the approved workspace Python runtime.') from exc
    workbook = openpyxl.load_workbook(path, data_only=False, read_only=True, keep_links=False)
    try:
        if sheet not in workbook.sheetnames: raise ValueError('Selected XLSX sheet is missing.')
        ws = workbook[sheet]
        def value(cell):
            if cell.data_type in ('f', 'e'): raise ValueError(f'{sheet}!{cell.coordinate}: formula/error cells are not accepted; enter reviewed text.')
            if cell.value is not None and not isinstance(cell.value, str): raise ValueError(f'{sheet}!{cell.coordinate}: enter text to preserve the original representation.')
            return cell.value
        if cells is not None:
            import re
            if mapping or not isinstance(cells, dict) or not cells or set(cells) - FIELDS: raise ValueError('Use either a canonical field-to-cell map or table headers, not both.')
            if any(not isinstance(c, str) or re.fullmatch(r'[A-Z]+[1-9][0-9]*', c) is None for c in cells.values()) or len(set(cells.values())) != len(cells): raise ValueError('Use unique single-cell A1 coordinates.')
            return [{f: value(ws[c]) for f, c in cells.items() if ws[c].value is not None}]
        all_rows = iter(ws.iter_rows())
        headers = [value(c) for c in next(all_rows, [])]
        return table_rows(headers, ((n, [value(c) for c in row]) for n, row in enumerate(all_rows, 2)), mapping)
    finally: workbook.close()


def prepare(raw, value_map=None):
    if isinstance(raw, list):
        if not all(isinstance(row, dict) for row in raw): raise ValueError('Each row must be an object.')
        design = {'operations': [{'action': 'create', 'entity': 'EXM_CORPORATE_CARD_ISSUER', 'targetKey': {k: v for k, v in row.items() if k in KEYS}, 'values': {k: v for k, v in row.items() if k not in KEYS}} for row in raw]}
    elif isinstance(raw, dict): design = json.loads(json.dumps(raw))
    else: raise ValueError('Expected a JSON design or an array/table of issuer rows.')
    value_map = value_map or {}
    if not isinstance(value_map, dict) or set(value_map) - {'Status', 'Country'} or any(not isinstance(v, dict) or not all(isinstance(a, str) and isinstance(b, str) for a, b in v.items()) for v in value_map.values()): raise ValueError('Reviewed value maps may map only Status/Country labels to explicit codes.')
    changes = []
    for n, op in enumerate(design.get('operations', []), 1):
        if not isinstance(op, dict) or not isinstance(op.get('values'), dict): continue
        for field, choices in value_map.items():
            value = op['values'].get(field)
            if isinstance(value, str) and value in choices:
                op['values'][field] = choices[value]; changes.append({'row': n, 'field': field, 'from': value, 'to': choices[value]})
    result = check_inputs(design)
    result['normalizations'] = changes
    if result['status'] == 'PASS': result['designSha256'] = design_digest(design)
    return design, result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path)
    parser.add_argument('--mapping', type=Path, help='JSON source-column to canonical-field map.')
    parser.add_argument('--value-map', type=Path, help='Explicit reviewed Status/Country label-to-code map.')
    parser.add_argument('--sheet')
    parser.add_argument('--cells', type=Path, help='JSON canonical-field to single-cell A1 map for an existing form.')
    parser.add_argument('--output', type=Path)
    parser.add_argument('--dry-run', action='store_true', help='Validate without writing a design.')
    args = parser.parse_args()
    try:
        design, result = prepare(load_input(args.input, read_json(args.mapping) if args.mapping else None, args.sheet, read_json(args.cells) if args.cells else None), read_json(args.value_map) if args.value_map else None)
        if result['status'] == 'PASS' and not args.dry_run:
            if not args.output: raise ValueError('--output is required unless --dry-run is selected.')
            with args.output.open('x', encoding='utf-8') as stream: stream.write(json.dumps(design, indent=2, ensure_ascii=False) + '\n')
    except (OSError, ValueError, csv.Error) as exc:
        result = {'status': 'FAIL', 'errors': [str(exc)], 'submissionReady': False}
    print(json.dumps(result, indent=2))
    return 0 if result['status'] == 'PASS' else 2


if __name__ == '__main__': raise SystemExit(main())
