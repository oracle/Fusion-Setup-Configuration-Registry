"""Explicit supplier update intent and business-friendly XLSX intake (offline)."""
import argparse
import json
from pathlib import Path

import learning_resource_template as templates

FIELDS = {'name': 'trainingSupplierTitle', 'description': 'trainingSupplierDescription',
          'contact': 'contactPersonId', 'status': 'trainingSupplierStatus'}
LEGACY_HEADERS = ('Supplier Number', 'Supplier Name', 'Name Action', 'Name Value',
           'Description Action', 'Description Value', 'Contact Action', 'Contact Value')
HEADERS = LEGACY_HEADERS + ('Status Action', 'Status Value')
SHEET = 'Training Supplier Updates'


def require(test, message):
    if not test:
        raise ValueError(message)


def normalize(request):
    require(isinstance(request, dict) and not set(request) - {'operation', 'target', 'changes'},
            'Use operation, target and changes only; Set, DFF and materials are outside update scope')
    require(request.get('operation') == 'update', 'An explicit update operation is required')
    target = request.get('target')
    require(isinstance(target, dict) and target and not set(target) - {'number', 'id', 'name'},
            'Identify an existing supplier by number, ID or name')
    require(all(isinstance(v, str) and v.strip() for v in target.values()), 'Target values must be nonblank text')
    changes = request.get('changes', {})
    require(isinstance(changes, dict) and not set(changes) - set(FIELDS), 'Only name, description, contact and status can change')
    result = {}
    for field, spec in changes.items():
        require(isinstance(spec, dict) and not set(spec) - {'action', 'value'}, 'Use an explicit field action/value')
        action = spec.get('action', 'keep')
        require(action in {'keep', 'replace', 'clear'}, 'Action must be keep, replace or clear')
        if action == 'replace':
            require(isinstance(spec.get('value'), str) and spec['value'].strip(), 'Replacement requires nonblank text')
            value = spec['value'].strip()
            require(not any(c in value for c in ('|', '\n', '\r', '\x00')), 'Unsupported DAT delimiters/control characters')
            require(value not in {'#NULL', '#RETAIN'}, 'Use explicit field actions, not loader control tokens')
            if field == 'status':
                require(value in {'ORA_ACTIVE', 'ORA_INACTIVE'}, 'Status must be ORA_ACTIVE or ORA_INACTIVE')
            result[field] = {'action': action, 'value': value}
        else:
            require('value' not in spec, 'Keep/clear must not contain a value')
            require(not (field in {'name', 'status'} and action == 'clear'), 'Supplier name and status cannot be cleared')
            if action == 'clear':
                result[field] = {'action': action}
    return {'operation': 'update', 'target': {k: v.strip() for k, v in target.items()}, 'changes': result}


def generate(output):
    templates._select_bundled_writer_runtime()
    w = templates.workbook_io
    output = Path(output)
    require(not output.exists(), 'Template already exists; choose a new path')
    output.parent.mkdir(parents=True, exist_ok=True)
    w._write_workbook([
        w._Sheet(SHEET, 'visible', (HEADERS,)),
        w._Sheet('Instructions', 'visible', (
            ('Update one existing supplier; enter Supplier Number or exact Supplier Name.',),
            ('Blank action means Keep. Actions: Keep, Replace, Clear. Replace requires Value.',),
            ('Clear is allowed only for Description and Contact after verified loader support.',),
            ('Keep and Clear require blank Value cells. Omitted fields remain unchanged.',),
            ('Contact accepts name, person number, person ID or email; ambiguous matches require selection.',),
            ('Status: Replace with ORA_ACTIVE or ORA_INACTIVE; live capability, dependency checks and approval apply.',),
            ('Inactivation changes Status only. Unverified dependency impact requires an explicit warning and approval; Fusion validates the update.',),
            ('Do not enter Set, DFF, materials or new supplier identifiers.',)))], output)
    return str(output.resolve())


def parse(path):
    w = templates.workbook_io._read_workbook(Path(path))
    require(set(w.sheetnames) == {SHEET, 'Instructions'}, 'Unexpected update workbook sheets')
    rows = w.sheet(SHEET).rows
    require(rows and tuple(rows[0]) in (HEADERS, LEGACY_HEADERS), 'Update headers must match the delivered template exactly')
    data = [row for row in rows[1:] if any(str(v or '').strip() for v in row)]
    require(len(data) == 1, 'Exactly one supplier update is supported per approved load')
    require(len(data[0]) <= len(rows[0]), 'Unexpected extra update columns')
    values = [str(v or '').strip() for v in data[0]] + [''] * (len(HEADERS) - len(data[0]))
    target = {k: values[i] for i, k in enumerate(('number', 'name')) if values[i]}
    changes = {}
    for i, field in enumerate(FIELDS):
        action, value = values[2 + i * 2:4 + i * 2]
        spec = {'action': action.lower() or 'keep'}
        if value:
            spec['value'] = value
        changes[field] = spec
    return normalize({'operation': 'update', 'target': target, 'changes': changes})


def main():
    p = argparse.ArgumentParser(description=__doc__)
    commands = p.add_subparsers(dest='command', required=True)
    commands.add_parser('template').add_argument('--output', type=Path, required=True)
    commands.add_parser('parse').add_argument('--input', type=Path, required=True)
    a = p.parse_args()
    try:
        print(json.dumps(generate(a.output) if a.command == 'template' else parse(a.input)))
    except (ValueError, OSError) as e:
        p.exit(1, str(e) + '\n')


if __name__ == '__main__':
    main()
