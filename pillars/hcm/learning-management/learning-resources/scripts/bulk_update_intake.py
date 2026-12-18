"""Strict offline bulk-update intent and business workbook; no Fusion calls."""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys

FIELDS = {
    'supplier': ('name', 'description', 'contact', 'status'),
    'classroom': ('title', 'description', 'capacity', 'contact', 'supplier', 'status'),
    'instructor': ('supplier', 'status'),
}
SHEETS = {'supplier': 'Training Supplier Updates', 'classroom': 'Classroom Updates',
          'instructor': 'Instructor Updates'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def headers(resource):
    return ('Row Reference', 'Resource Number', *(cell for field in FIELDS[resource]
            for cell in (field.title() + ' Action', field.title() + ' New Value')))


def normalize(value):
    require(isinstance(value, dict) and set(value) == {'schemaVersion', 'rows'}
            and type(value['schemaVersion']) is int and value['schemaVersion'] == 1, 'Use schemaVersion 1 and rows')
    require(isinstance(value['rows'], list) and value['rows'], 'Supply at least one update row')
    result, identifiers, targets = [], set(), set()
    for row in value['rows']:
        require(isinstance(row, dict) and set(row) == {'rowId', 'resource', 'target', 'changes'},
                'Each row needs rowId, resource, target and changes')
        identifier, resource = row['rowId'], row['resource']
        require(isinstance(identifier, str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,63}', identifier),
                'Row references must be safe unique labels of at most 64 characters')
        require(identifier not in identifiers, 'Duplicate row reference: ' + identifier)
        identifiers.add(identifier)
        require(isinstance(resource, str) and resource in FIELDS, 'Unknown resource type')
        target = row['target']
        require(isinstance(target, dict) and set(target) in ({'number'}, {'number', 'id'}),
                'Identify an existing resource by number and optional verified ID')
        require(all(isinstance(v, str) and re.fullmatch(r'[A-Za-z0-9_-]+', v) for v in target.values()),
                'Resource identifiers must be nonblank safe text')
        require('id' not in target or re.fullmatch(r'[1-9][0-9]*', target['id']), 'Invalid resource ID')
        key = (resource, target['number'])
        require(key not in targets, 'Duplicate resource target; reconcile rows explicitly')
        targets.add(key)
        require(isinstance(row['changes'], dict) and not set(row['changes']) - set(FIELDS[resource]),
                'Unsupported update field for ' + resource)
        changes = {}
        for field, spec in row['changes'].items():
            require(isinstance(spec, dict) and not set(spec) - {'action', 'value'}, 'Use explicit action/value')
            action = spec.get('action', 'keep')
            require(action in {'keep', 'replace'}, 'Only Keep and Replace are supported; clears remain blocked')
            if action == 'keep':
                require('value' not in spec, 'Keep must not contain a new value')
                continue
            replacement = spec.get('value')
            if field == 'capacity':
                require(type(replacement) is int and replacement >= 0, 'Capacity must be a nonnegative integer')
            else:
                require(isinstance(replacement, str) and replacement.strip(), 'Replace requires nonblank text')
                replacement = replacement.strip()
                require(not any(c in replacement for c in ('|', '\r', '\n', '\x00'))
                        and replacement not in {'#NULL', '#RETAIN'}, 'Unsupported loader control or delimiter')
                if field == 'status':
                    require(replacement in {'ORA_ACTIVE', 'ORA_INACTIVE'}, 'Status must be ORA_ACTIVE or ORA_INACTIVE')
            changes[field] = {'action': 'replace', 'value': replacement}
        result.append({'rowId': identifier, 'resource': resource, 'target': dict(target), 'changes': changes})
    return {'schemaVersion': 1, 'rows': result}


def template(output, resources=None):
    import learning_resource_template as templates
    templates._select_bundled_writer_runtime()
    output = Path(output)
    require(not output.exists(), 'Choose a new workbook path')
    resources = list(resources or FIELDS)
    require(resources and len(resources) == len(set(resources)) and set(resources) <= set(FIELDS),
            'Select distinct supported resources')
    w = templates.workbook_io
    sheets = [w._Sheet(SHEETS[r], 'visible', (headers(r),)) for r in resources]
    sheets.append(w._Sheet('Instructions', 'visible', (
        ('Bulk updates to existing resources; one record per row.',),
        ('Use a unique Row Reference and exact existing Resource Number.',),
        ('Blank action means Keep; Replace needs New Value. Keep needs a blank value.',),
        ('Status: ORA_ACTIVE or ORA_INACTIVE; live status, loader, dependency checks and impact approval apply.',),
        ('Contact and supplier values must resolve uniquely through the current workflow.',),
        ('Current values are displayed separately before approval; this workbook never authorizes a load.',),
        ('Each changed record uses an exact approved one-resource Data Loader session.',))))
    w._write_workbook(sheets, output)
    node_root = Path.home() / '.cache/codex-runtimes/codex-primary-runtime/dependencies/node'
    node = Path(os.environ.get('DATA_LOADER_ARTIFACT_NODE', node_root / 'bin' / ('node.exe' if os.name == 'nt' else 'node')))
    styled = output.with_name(output.stem + '.styled.xlsx')
    try:
        result = subprocess.run([str(node), str(Path(__file__).with_name('bulk_update_workbook.cjs')),
            str(output.resolve()), str(styled.resolve())],
            env={**os.environ, 'NODE_PATH': os.environ.get('DATA_LOADER_ARTIFACT_NODE_MODULES', str(node_root / 'node_modules')),
                 'LEARNING_SPREADSHEET_PYTHON': sys.executable}, capture_output=True, check=False)
        require(result.returncode == 0, 'Bulk workbook formatting failed')
        checked = w._read_workbook(styled)
        require(all(tuple(checked.sheet(SHEETS[r]).rows[0]) == headers(r) for r in resources),
                'Formatted workbook changed the update contract')
        styled.replace(output)
    finally:
        styled.unlink(missing_ok=True)
    return str(output.resolve())


def parse(path):
    workbook = require_literal_workbook(path)
    allowed = set(SHEETS.values()) | {'Instructions'}
    require(len(workbook.sheetnames) == len(set(workbook.sheetnames))
            and set(workbook.sheetnames) <= allowed and 'Instructions' in workbook.sheetnames,
            'Unexpected or missing bulk update sheets')
    rows = []
    for resource, sheet in SHEETS.items():
        if sheet not in workbook.sheetnames:
            continue
        source = workbook.sheet(sheet).rows
        expected = headers(resource)
        selected_fields = FIELDS[resource]
        if resource == 'supplier' and source and tuple(source[0]) == expected[:-2]:
            expected = expected[:-2]
            selected_fields = selected_fields[:-1]
        require(source and tuple(source[0]) == expected, 'Bulk workbook headers changed')
        for source_row in source[1:]:
            if not any(v is not None and str(v).strip() for v in source_row):
                continue
            require(len(source_row) <= len(expected), 'Unexpected extra update columns')
            values = list(source_row) + [''] * (len(expected) - len(source_row))
            changes = {}
            for i, field in enumerate(selected_fields):
                action, replacement = values[2 + 2*i:4 + 2*i]
                spec = {'action': str(action or '').strip().lower() or 'keep'}
                if replacement is not None and str(replacement).strip():
                    text = str(replacement).strip()
                    if field == 'capacity':
                        require(bool(re.fullmatch(r'[0-9]+', text)), 'Capacity must be a whole number')
                        spec['value'] = int(text)
                    else:
                        spec['value'] = text
                changes[field] = spec
            rows.append({'rowId': str(values[0] or '').strip(), 'resource': resource,
                         'target': {'number': str(values[1] or '').strip()}, 'changes': changes})
    return normalize({'schemaVersion': 1, 'rows': rows})


def require_literal_workbook(path):
    import learning_resource_workbook as w
    # Capture once; reject formulas inside the same bounded worker that parses
    # those bytes. No preliminary ZIP/XML expansion or second path read.
    try:
        return w.read_literal_workbook(Path(path))
    except w.metadata.DataLoadError as error:
        raise ValueError(f'{error.stage}: {error.message}') from error


def read(path):
    path = Path(path)
    if path.suffix.lower() == '.xlsx':
        return parse(path)
    from foundation_assessment import load_json
    return normalize(load_json(path))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest='command', required=True)
    generate = commands.add_parser('template')
    generate.add_argument('--output', required=True, type=Path)
    generate.add_argument('--resource', action='append', choices=tuple(FIELDS))
    validate = commands.add_parser('validate', help='Offline normalization only; makes no tenant calls')
    validate.add_argument('--input', required=True, type=Path)
    args = p.parse_args()
    try:
        print(json.dumps(template(args.output, args.resource) if args.command == 'template' else read(args.input)))
        return 0
    except (ValueError, OSError):
        p.exit(1, 'Bulk intake invalid or unreadable; correct the input before execution.\n')


if __name__ == '__main__':
    raise SystemExit(main())
