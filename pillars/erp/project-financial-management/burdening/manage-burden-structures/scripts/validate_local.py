#!/usr/bin/env python3
"""Narrow, read-only checks for reached burden-structure rule nodes.

This does not execute the rule graph, validate live authority, or prepare imports.
"""
import argparse
import csv
from decimal import Decimal
import io
import json
import math
from pathlib import Path
import re
import sys
import zipfile

HEADER = {
    'PJF_BURDEN_STRUCTURE.csv': ('IndStructureName', 'Description', 'IndStructureTypeMeaning', 'DefaultOvrSchFlag', 'OverrideSchFlag', 'StartDateActive', 'EndDateActive'),
    'ORA_PROJECT_COST_BASE_ASSIGNMENT.csv': ('PJF_BURDEN_STRUCTURE.IndStructureName', 'CostBase', 'CostBaseType', 'IndStructureName'),
    'PJF_COST_BASE_COST_CODE.csv': ('PJF_BURDEN_STRUCTURE.IndStructureName', 'ORA_PROJECT_COST_BASE_ASSIGNMENT.CostBase', 'CostBase', 'IndCostCode', 'IndStructureName', 'Precedence'),
    'PJF_COST_BASE_EXPENDITURE_TYPE.csv': ('PJF_BURDEN_STRUCTURE.IndStructureName', 'ORA_PROJECT_COST_BASE_ASSIGNMENT.CostBase', 'CostBase', 'IndStructureName', 'ExpenditureTypeName'),
}
META = 'ASM_SETUP_CSV_METADATA.xml'
LIMIT = 20 * 1024 * 1024


def _object(value, keys):
    if not isinstance(value, dict) or set(value) != set(keys):
        raise ValueError('Expected exactly: ' + ', '.join(keys))


def _text(value):
    return isinstance(value, str) and bool(value.strip())


def hierarchy(request):
    """Check completeness only; preserve omitted and duplicate business inputs."""
    if not isinstance(request, dict) or set(request) - {'bases', 'structure_names'}:
        raise ValueError('Only bases and structure_names are supported by this partial check')
    if 'structure_names' in request:
        names = request['structure_names']
        if not isinstance(names, list) or any(not _text(name) for name in names):
            raise ValueError('structure_names must be a list of nonblank names')
        if len(names) != 1:
            return ['Exactly one structure is supported per request; hold the whole request without splitting.']
    bases = request.get('bases', [])
    if not isinstance(bases, list):
        raise ValueError('bases must be a list')
    findings = []
    if not bases:
        findings.append('At least one cost base with code and expenditure type is required.')
    for index, base in enumerate(bases, 1):
        if not isinstance(base, dict) or set(base) - {'name', 'codes', 'expenditure_types'}:
            raise ValueError(f'Base {index}: unsupported fields')
        if not _text(base.get('name')):
            findings.append(f'Base {index}: cost base name is required.')
        for field in ('codes', 'expenditure_types'):
            values = base.get(field, [])
            if not isinstance(values, list):
                raise ValueError(f'Base {index}: {field} must be a list')
            if (field == 'expenditure_types' and not values) or any(not _text(value) for value in values):
                findings.append(f'Base {index}: at least one nonblank {field} value is required.')
    return findings


def hierarchy_design(request):
    """Check associations using caller-verified types, without resolving them."""
    _object(request, ('bases',))
    bases = request['bases']
    if not isinstance(bases, list):
        raise ValueError('bases must be a list')
    findings = []
    if not bases:
        findings.append('At least one cost base is required.')
    for index, base in enumerate(bases, 1):
        _object(base, ('name', 'resolved_type', 'codes', 'expenditure_types'))
        if not _text(base['name']) or not _text(base['resolved_type']):
            raise ValueError(f'Base {index}: name and verified resolved_type must be nonblank')
        for field in ('codes', 'expenditure_types'):
            if not isinstance(base[field], list) or any(not _text(value) for value in base[field]):
                raise ValueError(f'Base {index}: {field} must be a list of nonblank names')
        if not base['expenditure_types']:
            findings.append(f'Base {index}: at least one expenditure type is required.')
        if base['resolved_type'] == 'OTHER':
            if base['codes']:
                findings.append(f'Base {index}: Other does not allow burden cost codes.')
        elif not base['codes']:
            findings.append(f'Base {index}: this resolved type requires at least one burden cost code.')
    return findings


def flags(request):
    """Evaluate flags using caller-supplied, independently verified baseline facts."""
    _object(request, ('override_flag', 'default_override_flag', 'existing_default_names'))
    allow, default = request['override_flag'], request['default_override_flag']
    names = request['existing_default_names']
    if allow not in ('Y', 'N') or default not in ('Y', 'N'):
        raise ValueError('Flags must be explicit Y or N after defaulting')
    if not isinstance(names, list) or any(not _text(name) for name in names):
        raise ValueError('existing_default_names must be a list of nonblank names')
    findings = []
    if default == 'Y' and allow == 'N':
        findings.append('A default override requires schedule overrides to be allowed.')
    if default == 'Y' and names:
        findings.append('Another default override structure already exists.')
    return findings


def associations(request):
    """Check explicitly supplied child parent names without constructing artifacts."""
    _object(request, ('structure_name', 'associations'))
    structure = request['structure_name']
    if not _text(structure) or not isinstance(request['associations'], list):
        raise ValueError('structure_name and an associations list are required')
    findings = []
    for index, association in enumerate(request['associations'], 1):
        if not isinstance(association, dict) or set(association) - {'base_name', 'child_structure_parent', 'child_base_parent'} or 'base_name' not in association:
            raise ValueError(f'Association {index}: unsupported or missing fields')
        if not _text(association['base_name']):
            raise ValueError(f'Association {index}: base_name must be nonblank')
        for field in ('child_structure_parent', 'child_base_parent'):
            if field in association and not _text(association[field]):
                raise ValueError(f'Association {index}: {field} must be nonblank when supplied')
        if 'child_structure_parent' in association and association['child_structure_parent'] != structure:
            findings.append(f'Association {index}: supplied child structure parent conflicts with intended structure.')
        if 'child_base_parent' in association and association['child_base_parent'] != association['base_name']:
            findings.append(f'Association {index}: supplied child base parent conflicts with intended base.')
    return findings


def precedence(request):
    """Check the supplied value without substituting or changing it."""
    _object(request, ('precedence',))
    value = request['precedence']
    message = 'Supply a whole integer precedence; do not round or substitute the supplied value.'
    if isinstance(value, bool) or value is None:
        return [message]
    if isinstance(value, int):
        number = value
    elif isinstance(value, Decimal):
        if not value.is_finite() or value != value.to_integral_value():
            return [message]
        if value.copy_abs() > 999999999999999999:
            return ['Precedence must have at most 18 decimal digits within native long range; supply a valid whole integer.']
        number = int(value)
    elif isinstance(value, float):
        if not math.isfinite(value) or not value.is_integer():
            return [message]
        number = int(value)
    elif isinstance(value, str) and re.fullmatch(r'[+-]?[0-9]+', value):
        digits = value.lstrip('+-')
        if len(digits) > 18:
            return ['Precedence must have at most 18 decimal digits within native long range; supply a valid whole integer.']
        number = int(value)
    else:
        return [message]
    if len(str(abs(number))) > 18 or not -(2 ** 63) <= number <= 2 ** 63 - 1:
        return ['Precedence must have at most 18 decimal digits within native long range; supply a valid whole integer.']
    return []


def native(path, structure_name):
    """Read original native ZIP bytes; reject parent conflicts, never rewrite rows."""
    if not _text(structure_name):
        raise ValueError('structure_name must be nonblank')
    tables = {}
    try:
        with zipfile.ZipFile(path) as archive:
            members = archive.infolist()
            names = [entry.filename for entry in members]
            if len(names) != len(set(names)) or set(names) != set(HEADER) | {META}:
                raise ValueError('Unexpected, missing or duplicate native ZIP members')
            if any(entry.is_dir() or entry.flag_bits & 1 or entry.file_size > LIMIT for entry in members) or sum(entry.file_size for entry in members) > LIMIT:
                raise ValueError('Unsafe or oversized native ZIP')
            for name, columns in HEADER.items():
                text = archive.read(name).decode('utf-8-sig')
                rows = list(csv.reader(io.StringIO(text, newline=''), strict=True))
                if not rows or tuple(rows[0]) != columns or any(len(row) != len(columns) for row in rows[1:]):
                    raise ValueError('Invalid native CSV header or row width: ' + name)
                tables[name] = [dict(zip(columns, row)) for row in rows[1:]]
    except (zipfile.BadZipFile, UnicodeError, csv.Error, OSError, RuntimeError) as exc:
        raise ValueError('Cannot read original native ZIP') from exc
    findings = []
    headers = tables['PJF_BURDEN_STRUCTURE.csv']
    if len(headers) != 1 or headers[0]['IndStructureName'] != structure_name:
        findings.append('Native header does not contain exactly the intended structure.')
    bases = tables['ORA_PROJECT_COST_BASE_ASSIGNMENT.csv']
    base_names = set()
    for row in bases:
        if row['PJF_BURDEN_STRUCTURE.IndStructureName'] != structure_name or row['IndStructureName'] != structure_name or not _text(row['CostBase']):
            findings.append('Base row has a conflicting or missing native parent.')
        else:
            base_names.add(row['CostBase'])
    for name in ('PJF_COST_BASE_COST_CODE.csv', 'PJF_COST_BASE_EXPENDITURE_TYPE.csv'):
        for row in tables[name]:
            if (row['PJF_BURDEN_STRUCTURE.IndStructureName'] != structure_name or row['IndStructureName'] != structure_name or
                    row['ORA_PROJECT_COST_BASE_ASSIGNMENT.CostBase'] != row['CostBase'] or row['CostBase'] not in base_names):
                findings.append(name + ': conflicting or detached native parent.')
    return findings


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', required=True, choices=('input', 'precedence', 'design', 'hierarchy-design', 'association', 'native'))
    parser.add_argument('--input', required=True, type=Path, help='JSON request or native-check descriptor')
    args = parser.parse_args()
    node = {'input': 'PJFBS.INPUT', 'precedence': 'PJFBS.INPUT', 'design': 'PJFBS.DESIGN', 'hierarchy-design': 'PJFBS.DESIGN', 'association': 'PJFBS.DESIGN', 'native': 'PJFBS.DESIGN'}[args.stage]
    try:
        request = json.loads(args.input.read_text(encoding='utf-8'), parse_float=Decimal)
        if args.stage == 'input':
            findings = hierarchy(request)
        elif args.stage == 'precedence':
            findings = precedence(request)
        elif args.stage == 'design':
            findings = flags(request)
        elif args.stage == 'hierarchy-design':
            findings = hierarchy_design(request)
        elif args.stage == 'association':
            findings = associations(request)
        else:
            _object(request, ('structure_name', 'original_native_zip'))
            if not _text(request['original_native_zip']):
                raise ValueError('original_native_zip must be a path')
            findings = native(Path(request['original_native_zip']), request['structure_name'])
        result = {'node': node, 'check': args.stage, 'status': 'blocked' if findings else 'passed',
                  'findings': findings, 'coverage': 'This check is partial; all other graph rules and evidence gates remain required.'}
        print(json.dumps(result, ensure_ascii=False))
        return 1 if findings else 0
    except (OSError, ValueError, TypeError, json.JSONDecodeError) as exc:
        print(json.dumps({'node': node, 'check': args.stage, 'status': 'invalid_input', 'findings': [str(exc)],
                          'coverage': 'No readiness or external authority established.'}))
        return 2


if __name__ == '__main__':
    sys.exit(main())
