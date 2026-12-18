"""Populate the reviewed XLSX template with Python's standard library."""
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

from dependent_fields import issues as dependency_issues
from fsm_task_adapter import read_input_bytes, _validate_new_outputs
from intake_workbook import column, _normalize, parse_workbook
from lookup_values import contracts, load_catalog, normalize_status

ROOT = Path(__file__).resolve().parents[1]
URI = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
NS = {'m': URI}


def cell_value(data, address, value):
    """Keep template styles; literal inline strings cannot become formulas."""
    number = int(re.search(r'[0-9]+$', address).group())
    row = next((row for row in data if int(row.get('r')) == number), None)
    if row is None:
        row = ET.SubElement(data, '{%s}row' % URI, r=str(number))
    cell = next((cell for cell in row if cell.get('r') == address), None)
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
        cell.set('t', 'inlineStr')
        text = ET.SubElement(ET.SubElement(cell, '{%s}is' % URI), '{%s}t' % URI)
        text.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
        text.text = str(value)


def prepare_model(model, config, references):
    if (not isinstance(model, dict) or not isinstance(model.get('rows'), list)
            or model.get('issues') or model.get('source_issues') or model.get('status') == 'invalid'):
        raise ValueError('Resolve every input issue before generating a workbook.')
    if len(model['rows']) > 500:
        raise ValueError('At most 500 rules per workbook; split larger input into reviewed batches.')
    fields = config['fields']
    allowed = {field['key'] for field in fields} | {'source_row', 'source_column', 'source_cells'}
    result = []
    seen = set()
    for raw in model['rows']:
        if not isinstance(raw, dict) or set(raw) - allowed:
            raise ValueError('Unsupported model fields; no input is silently dropped.')
        normalized = {}
        issues = []
        for field in fields:
            key = field['key']
            value = raw.get(key)
            if value is None or value == '':
                if field.get('required'):
                    issues.append({'cell': key, 'message': field['label'] + ' is required.'})
                continue
            if type(value) not in (str, int, float):
                raise ValueError('Use literal string or number values.')
            normalized[key] = _normalize(field, str(value), key, issues, references)
            if field['kind'] == 'positive':
                # Excel stores binary floating-point numbers. Preserve the prior
                # generator's refusal of overflow and underflow to zero, even
                # when Decimal can represent the input's mathematical value.
                try:
                    number = float(value)
                    representable = math.isfinite(number) and number > 0
                except (ValueError, OverflowError):
                    representable = False
                if not representable:
                    issues.append({'cell': key, 'message': 'Use a finite positive number representable in a spreadsheet.'})
        if normalized.get('Name') in seen:
            issues.append({'cell': 'Name', 'message': 'Duplicate rule identity.'})
        seen.add(normalized.get('Name'))
        issues.extend(dependency_issues(normalized))
        if issues:
            raise ValueError(json.dumps(issues))
        result.append(normalized)
    return result


def currency_order(row):
    """Sort optional numeric ranks without interpreting absent/opaque values."""
    try:
        rank = Decimal(str(row.get('order_by_flag')))
    except InvalidOperation:
        rank = Decimal(999)
    return (rank if rank.is_finite() else Decimal(999), row['code'])


def create(output, model, references=None, environment=None, offline_starter=False, dry_run=False):
    if not isinstance(model, dict):
        raise ValueError('Workbook model must be a JSON object.')
    template = ROOT / 'assets/expense-report-audit-selection-rules.xlsx'
    _validate_new_outputs([output], [template, *[p for p in (references,) if p]])
    config = json.loads(read_input_bytes(ROOT / 'references/intake-fields.json'))
    refs = load_catalog(references, environment) if references else None
    if not refs and not offline_starter:
        raise ValueError('Use fresh same-environment Currency references or --offline-starter.')
    if offline_starter and (references or model.get('rows')):
        raise ValueError('The offline starter must be blank and cannot contain reference values.')
    if refs and not refs['currencies']:
        raise ValueError('A complete nonempty environment Currency list is required.')
    records = prepare_model(model, config, refs)
    statuses = (refs or {}).get('employment_statuses', contracts()['employment_status']['choices'])
    currencies = sorted((refs or {}).get('currencies', []), key=currency_order)
    status_first, status_last = 8, 7 + len(statuses)
    currency_first = max(16, status_last + 4)
    currency_last = currency_first + len(currencies) - 1
    blank = parse_workbook(template)
    if blank['status'] == 'invalid' or blank['rows']:
        raise ValueError('The shipped template must remain valid and blank.')
    with zipfile.ZipFile(io.BytesIO(read_input_bytes(template))) as source:
        tree = ET.fromstring(source.read('xl/worksheets/sheet1.xml'))
        data = tree.find('m:sheetData', NS)
        # Retain every other template member, note, style, table, validation
        # and conditional-format rule while replacing the dropdown choices.
        for row in data:
            for cell in list(row):
                if re.fullmatch(r'X[0-9]+', cell.get('r', '')) and int(row.get('r')) >= 8:
                    row.remove(cell)
        for index, status in enumerate(statuses, status_first):
            cell_value(data, 'X' + str(index), status['label'])
        for index, currency in enumerate(currencies, currency_first):
            cell_value(data, 'X' + str(index), currency['code'] + ' - ' + currency.get('name', currency.get('label')))
        if statuses:
            validation = next(v for v in tree.findall('m:dataValidations/m:dataValidation', NS) if v.get('sqref') == 'R5:R504')
            validation.find('m:formula1', NS).text = f'IF(Q5="Yes",$X${status_first}:$X${status_last},$X$5)'
        if currencies:
            validation = next(v for v in tree.findall('m:dataValidations/m:dataValidation', NS) if v.get('sqref') == 'J5:J504')
            validation.set('type', 'list')
            validation.find('m:formula1', NS).text = f'IF(H5="Yes",$X${currency_first}:$X${currency_last},$X$5)'
            cell_value(data, 'S1', 'Currency choices: environment list loaded.')
        for index, record in enumerate(records, 5):
            for number, field in enumerate(config['fields'], 1):
                value = record.get(field['key'])
                if value is not None:
                    if field['kind'] == 'choice':
                        value = 'Yes' if value == 'Y' else 'No'
                    elif field['kind'] == 'operation':
                        value = value.capitalize()
                    elif field['kind'] == 'status':
                        code = normalize_status(value, refs)
                        value = next(row['label'] for row in statuses if row['code'] == code)
                    elif field['kind'] == 'currency':
                        row = next(row for row in currencies if row['code'] == value)
                        value = row['code'] + ' - ' + row.get('name', row.get('label'))
                    elif field['kind'] == 'positive':
                        value = Decimal(value)
                cell_value(data, column(number) + str(index), value)
        data[:] = sorted(data, key=lambda row: int(row.get('r')))
        for row in data:
            row[:] = sorted(row, key=lambda cell: (len(re.match('[A-Z]+', cell.get('r')).group()), cell.get('r')))
        dimension = tree.find('m:dimension', NS)
        if dimension is not None:
            dimension.set('ref', 'A1:Z' + str(max(504, currency_last)))
        ET.register_namespace('', URI)
        changed = ET.tostring(tree, encoding='utf-8', xml_declaration=True)
        with tempfile.TemporaryDirectory(prefix='audit-selection-workbook-') as folder:
            candidate = Path(folder) / 'candidate.xlsx'
            with zipfile.ZipFile(candidate, 'w') as target:
                for item in source.infolist():
                    target.writestr(item, changed if item.filename == 'xl/worksheets/sheet1.xml' else source.read(item))
            parsed = parse_workbook(candidate, references, environment)
            if parsed['status'] == 'invalid' or len(parsed['rows']) != len(records):
                raise ValueError('Generated workbook failed independent intake validation: ' + json.dumps(parsed['issues']))
            if not dry_run:
                output.parent.mkdir(parents=True, exist_ok=True)
                _validate_new_outputs([output], [template])
                with output.open('xb') as target:
                    target.write(read_input_bytes(candidate))
    return {'status': 'valid' if dry_run else 'created', 'rows': len(records), 'inputSheets': 1,
            'currencies': len(currencies), 'statuses': len(statuses), 'outputWritten': not dry_run}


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
            raise ValueError('PNG rendering is not part of the portable generator. Review the unchanged XLSX template layout with a spreadsheet viewer.')
        _validate_new_outputs([args.output], [p for p in (args.input, args.references) if p])
        model = json.loads(read_input_bytes(args.input)) if args.input else {'rows': []}
        print(json.dumps(create(args.output, model, args.references, args.environment, args.offline_starter, args.dry_run)))
        return 0
    except (ValueError, OSError, TypeError, KeyError, StopIteration, zipfile.BadZipFile, ET.ParseError) as exc:
        print('Workbook generation failed: ' + str(exc))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
