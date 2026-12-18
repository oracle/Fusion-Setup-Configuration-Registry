"""Populate the task's reviewed XLSX template using only Python's standard library."""
from __future__ import annotations

import argparse
from decimal import Decimal, InvalidOperation
import io
import json
import math
from pathlib import Path
import re
import tempfile
import zipfile
from xml.etree import ElementTree as ET

from intake_workbook import catalog, column, load_references, parse_workbook
from workbook_io import read_input_bytes, validate_new_outputs

ROOT = Path(__file__).resolve().parents[1]
URI = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
NS = {'m': URI}


def cell_value(data, address, value):
    """Replace the value without changing the template cell's formatting."""
    row_number = int(re.search(r'[0-9]+$', address).group())
    row = next((r for r in data if int(r.get('r')) == row_number), None)
    if row is None:
        row = ET.SubElement(data, '{%s}row' % URI, r=str(row_number))
    cell = next((c for c in row if c.get('r') == address), None)
    if cell is None:
        cell = ET.SubElement(row, '{%s}c' % URI, r=address)
    for child in list(cell):
        cell.remove(child)
    if value is None or value == '':
        cell.attrib.pop('t', None)
    elif isinstance(value, Decimal):
        cell.set('t', 'n')
        ET.SubElement(cell, '{%s}v' % URI).text = str(value)
    else:
        # Explicit inline strings cannot turn customer values into formulas.
        cell.set('t', 'inlineStr')
        text = ET.SubElement(ET.SubElement(cell, '{%s}is' % URI), '{%s}t' % URI)
        text.text = str(value)
        text.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')


def prepare_model(model, config, references):
    if (not isinstance(model, dict) or not isinstance(model.get('rows'), list) or model.get('issues')
            or model.get('source_issues') or model.get('status') == 'invalid'):
        raise ValueError('Resolve every input issue before generating a workbook.')
    sheet = config['sheets'][0]
    fields = sheet['fields']
    visible = [f for f in fields if f['key'] in sheet['workbook_fields']]
    allowed = {f['key'] for f in fields} | {'entity', 'source_row', 'source_sheet', 'source_cells'}
    if len(model['rows']) > config['last_data_row'] - config['first_data_row'] + 1:
        raise ValueError('At most 500 records per workbook. Split larger input into reviewed batches.')
    choices = {r['code']: r['code'] + ' - ' + r['name'] for r in (references or {}).get('currencies', [])}
    result = []
    for row in model['rows']:
        if not isinstance(row, dict) or row.get('entity') != sheet['entity'] or set(row) - allowed:
            raise ValueError('Unsupported model fields or entity; no input is silently dropped.')
        edit = str(row.get('operation', '')).lower() in {'edit', 'update'}
        for dep in config['dependencies']:
            supplied = any(row.get(key) not in (None, '') for key in dep['fields'])
            flag = row.get(dep['flag'])
            if flag in {'N', 'No'} and (edit or supplied):
                raise ValueError('This workbook cannot represent disabling a criterion or inactive values.')
            if flag in {'Y', 'Yes'} and not supplied:
                raise ValueError('An enabled criterion needs entered values.')
            if flag not in (None, '', 'Y', 'N', 'Yes', 'No'):
                raise ValueError('Unsupported criterion flag.')
        values = []
        for field in visible:
            value = row.get(field['key'])
            if value is not None:
                if type(value) not in (str, int, float) or str(value) != str(value).strip() or re.search(r'[\x00-\x1f]', str(value)):
                    raise ValueError('Use literal values without whitespace or control characters.')
                if field['kind'] == 'operation':
                    value = {'create': 'Create', 'edit': 'Edit', 'update': 'Edit'}.get(str(value).lower(), value)
                elif field['kind'] == 'positive':
                    try:
                        value = Decimal(str(value))
                    except InvalidOperation as exc:
                        raise ValueError('Positive finite number required.') from exc
                    if not value.is_finite() or value <= 0 or (field.get('workbook_integer') and value != value.to_integral_value()):
                        raise ValueError('Enter a positive amount, or a positive whole number for days/counts.')
                    # Excel numeric cells cannot represent every finite Decimal.
                    # Reject overflow and positive values that underflow to zero.
                    number = float(value)
                    if not math.isfinite(number) or number <= 0:
                        raise ValueError('Use a finite positive number representable in a spreadsheet.')
                elif field['kind'] == 'currency' and value:
                    if value not in choices:
                        raise ValueError('Currency must be a verified exact code.')
                    value = choices[value]
            values.append(value)
        result.append(values)
    return result


def create(output, model, references=None, environment=None, offline_starter=False, dry_run=False):
    if not isinstance(model, dict):
        raise ValueError('Workbook model must be a JSON object.')
    config = catalog()
    template = ROOT / 'assets/expense-audit-list-rules.xlsx'
    validate_new_outputs([output], [template])
    refs = load_references(references, environment) if references else None
    if not refs and not offline_starter:
        raise ValueError('Use fresh same-environment Currency references or --offline-starter.')
    if offline_starter and (references or model.get('rows')):
        raise ValueError('The offline starter must be blank and cannot contain reference values.')
    if model.get('source_kind') == 'ebs-audit-list-csv':
        from ebs_intake import validate_model
        model = validate_model(model, references, environment)
    records = prepare_model(model, config, refs)
    if parse_workbook(template)['status'] != 'empty':
        raise ValueError('The shipped template must be a validated blank workbook.')
    with zipfile.ZipFile(io.BytesIO(read_input_bytes(template))) as original:
        tree = ET.fromstring(original.read('xl/worksheets/sheet1.xml'))
        data = tree.find('m:sheetData', NS)
        for index, record in enumerate(records, config['first_data_row']):
            for c, value in enumerate(record, 1):
                cell_value(data, column(c) + str(index), value)
        if refs:
            for index, currency in enumerate(refs['currencies'], 16):
                cell_value(data, 'X' + str(index), currency['code'] + ' - ' + currency['name'])
                cell_value(data, 'Y' + str(index), currency['code'])
            last = 15 + len(refs['currencies'])
            validation = next(v for v in tree.findall('m:dataValidations/m:dataValidation', NS) if v.get('sqref') == 'F4:F503')
            validation.set('type', 'list')
            validation.set('error', 'Choose a currency from the environment list.')
            validation.find('m:formula1', NS).text = f'$X$16:$X${last}'
            formula = tree.find("m:conditionalFormatting[@sqref='F4:F503']/m:cfRule/m:formula", NS)
            formula.text = f'AND(F4<>"",COUNTIF($X$16:$X${last},F4)+COUNTIF($Y$16:$Y${last},F4)=0)'
            dimension = tree.find('m:dimension', NS)
            if dimension is not None:
                dimension.set('ref', 'A1:Z' + str(max(config['last_data_row'], last)))
        def cell_column(cell):
            letters = re.match(r'[A-Z]+', cell.get('r')).group()
            number = 0
            for letter in letters:
                number = number * 26 + ord(letter) - 64
            return number
        data[:] = sorted(data, key=lambda r: int(r.get('r')))
        for row in data:
            row[:] = sorted(row, key=cell_column)
        ET.register_namespace('', URI)
        changed = ET.tostring(tree, encoding='utf-8', xml_declaration=True)
        with tempfile.TemporaryDirectory(prefix='audit-list-workbook-') as folder:
            candidate = Path(folder) / 'candidate.xlsx'
            with zipfile.ZipFile(candidate, 'w') as target:
                for item in original.infolist():
                    target.writestr(item, changed if item.filename == 'xl/worksheets/sheet1.xml' else original.read(item))
            parsed = parse_workbook(candidate, references, environment)
            if parsed['status'] == 'invalid':
                raise ValueError('Generated workbook failed independent intake validation: ' + json.dumps(parsed['issues']))
            if dry_run:
                return {'status': 'valid', 'rows': len(records), 'currencies': len((refs or {}).get('currencies', [])), 'outputWritten': False}
            output.parent.mkdir(parents=True, exist_ok=True)
            validate_new_outputs([output], [template])
            with output.open('xb') as target:
                target.write(read_input_bytes(candidate))
    return {'status': 'created', 'output': str(output), 'rows': len(records), 'currencies': len((refs or {}).get('currencies', []))}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--input', type=Path)
    parser.add_argument('--references', type=Path)
    parser.add_argument('--environment')
    parser.add_argument('--offline-starter', action='store_true')
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--preview', help=argparse.SUPPRESS)
    args = parser.parse_args()
    try:
        if args.preview:
            raise ValueError('PNG rendering is not part of the portable generator. Open the workbook to review its unchanged template layout.')
        validate_new_outputs([args.output], [p for p in (args.input, args.references) if p])
        model = json.loads(read_input_bytes(args.input)) if args.input else {'rows': []}
        print(json.dumps(create(args.output, model, args.references, args.environment, args.offline_starter, args.dry_run)))
        return 0
    except (ValueError, OSError, TypeError, KeyError, zipfile.BadZipFile) as exc:
        print('Workbook generation failed: ' + str(exc))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
