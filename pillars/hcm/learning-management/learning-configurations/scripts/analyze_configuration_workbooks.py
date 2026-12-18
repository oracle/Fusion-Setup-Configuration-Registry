#!/usr/bin/env python3
"""Read returned templates and prepare a sparse update; no network or submission.

Supply fresh trusted environment/current/attributes/lookups through stdin JSON.
An optional generation baseline stays in memory. Output is execution input, not
proof of privileges or task-rule validation. No raw baseline is written.
"""
import argparse
import json
import posixpath
import re
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

from prepare_configuration_patch import AREA, TASKS, prepare_combined

NS = {'s': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
REL = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
SHEETS = {'Learning Defaults': 'defaults', 'Background Processing': 'background'}
ALIASES = {'ORA_SKIP_CREATE_ASSIGNMENT': 'SKIP_CREATING_NEW_ASSIGNMENT',
           'ORA_ASSIGN_NEW_AUTO_COMPLETE': 'ASSIGN_NEW_AND_AUTO_COMPLETE'}


def read_sheet(path):
    """Read cell text without converting identifiers through floating point."""
    with zipfile.ZipFile(path) as archive:
        if sum(info.file_size for info in archive.infolist()) > 20_000_000:
            raise ValueError('Workbook exceeds intake size limit')
        workbook = ET.fromstring(archive.read('xl/workbook.xml'))
        sheets = workbook.findall('s:sheets/s:sheet', NS)
        if len(sheets) != 1 or sheets[0].get('name') not in SHEETS:
            raise ValueError('Expected exactly one supported task sheet')
        sheet = sheets[0]
        if sheet.get('state', 'visible') != 'visible':
            raise ValueError('Task sheet must be visible')
        rels = ET.fromstring(archive.read('xl/_rels/workbook.xml.rels'))
        matches = [r for r in rels if r.get('Id') == sheet.get(REL)]
        if len(matches) != 1 or matches[0].get('TargetMode') == 'External':
            raise ValueError('Invalid worksheet relationship')
        target = matches[0].get('Target', '')
        member = posixpath.normpath(target.lstrip('/') if target.startswith('/') else 'xl/' + target)
        if not member.startswith('xl/') or '..' in member.split('/'):
            raise ValueError('Unsafe worksheet path')
        strings = []
        if 'xl/sharedStrings.xml' in archive.namelist():
            strings = [''.join(t.text or '' for t in item.findall('.//s:t', NS))
                       for item in ET.fromstring(archive.read('xl/sharedStrings.xml')).findall('s:si', NS)]
        rows = {}
        for row in ET.fromstring(archive.read(member)).findall('s:sheetData/s:row', NS):
            number = int(row.get('r'))
            if number in rows:
                raise ValueError('Duplicate worksheet row')
            cells = {}
            for cell in row.findall('s:c', NS):
                address = re.fullmatch(r'([A-Z]+)([1-9][0-9]*)', cell.get('r', ''))
                if not address or int(address[2]) != number or address[1] in cells:
                    raise ValueError('Invalid or duplicate cell address')
                if cell.find('s:f', NS) is not None:
                    raise ValueError('Formulas are not supported in returned templates')
                value = cell.find('s:v', NS)
                text = '' if value is None else value.text or ''
                kind = cell.get('t')
                if kind == 's':
                    text = strings[int(text)]
                elif kind == 'inlineStr':
                    text = ''.join(t.text or '' for t in cell.findall('.//s:t', NS))
                elif kind in ('e', 'b', 'd'):
                    raise ValueError('Unsupported cell type; use template text or numbers')
                cells[address[1]] = text
            rows[number] = cells
        return SHEETS[sheet.get('name')], rows


def catalog():
    labels = json.loads((AREA / 'references/workbook-labels.json').read_text())
    for name, override in json.loads((AREA / 'references/ui-labels.json').read_text())['mappings'].items():
        labels[name].update({k: v for k, v in override.items() if k in ('group', 'label', 'valueLabels', 'previousGroups')})
    return {task: [{**f, **labels[f['name']]} for f in json.loads(
        (AREA / folder / 'references/fields.json').read_text())['fields']]
        for task, folder in TASKS.items()}


def options(field, context, reference):
    name = field['name']
    kind = field.get('lookup_type')
    if name == 'catalogManagerCourseCompletionConflictRule':
        kind = 'ORA_AC_COMPL_CONFLICT_RULES'
    elif name == 'catalogManagerPathCompletionConflictRule':
        kind = 'ORA_WLF_CM_PATH_CONF_RULE'
    values = context['lookups'].get(kind, [])
    if field.get('valueLabels'):
        values = [{**v, 'meaning': field['valueLabels'].get(v['code'], v['meaning']),
                   'aliases': [v['meaning']]} for v in values]
    if name.endswith('CourseCompletionExpirationRule'):
        values = [v for v in values if v['code'] in ('ORA_EXEMPT_LEARNING', 'ORA_RETAKE_LEARNING')]
    elif name.endswith('CourseCompletionConflictRule'):
        values = [v for v in values if v['code'] in ('ORA_ALLOW_LEARNER_CLAIM_COMPL', 'ORA_FORCE_RETAKE_EXP_COMPL_DD')]
    elif name.endswith('PathCompletionConflictRule'):
        values = [dict(v, code=ALIASES.get(v['code'], v['code'])
                       if reference.get(name) in ALIASES.values() else v['code'])
                  for v in values if v['code'] in ALIASES]
    return kind, values


def normalize(value, field, context, reference):
    kind, values = options(field, context, reference)
    if kind:
        matches = {v['code'] for v in values if value in (v['code'], v['meaning'], *v.get('aliases', []))
                   or field.get('valueLabels') and value.casefold() == v['meaning'].casefold()}
        if len(matches) > 1:
            raise ValueError(f"{field['name']}: ambiguous lookup name")
        if matches:
            return matches.pop()
        if kind == 'YES_NO' and value.lower() in ('yes', 'no', 'y', 'n'):
            return {'yes': 'Y', 'no': 'N', 'y': 'Y', 'n': 'N'}[value.lower()]
        if value == str(reference.get(field['name'])):
            return reference[field['name']]  # Preserve an unchanged unresolved code.
        raise ValueError(f"{field['name']}: value has no current eligible lookup match")
    if field['type'] == 'number':
        if not re.fullmatch(r'-?[0-9]+(?:\.[0-9]+)?', value):
            raise ValueError(f"{field['name']}: expected a number")
        return int(value) if '.' not in value else float(value)
    return value


def analyze(paths, context):
    current = context['current']
    baseline = context.get('baseline')
    if baseline is not None and str(baseline.get('configKeyId')) != str(current['configKeyId']):
        raise ValueError('Generation baseline identity mismatch')
    reference = baseline if baseline is not None else current
    attrs = {a['name']: a for a in context['attributes']}
    catalogs = catalog()
    requested, differences, conflicts, seen_tasks = {}, [], [], set()
    for path in paths:
        task, rows = read_sheet(path)
        if task in seen_tasks:
            raise ValueError('Duplicate task workbook')
        seen_tasks.add(task)
        expected = f"Environment: {context['environment']} | Configuration: {current['configKeyId']} | Extracted UTC: "
        if not rows.get(5, {}).get('A', '').startswith(expected):
            raise ValueError('Workbook environment/configuration identity mismatch')
        if [rows.get(6, {}).get(c) for c in 'ABCD'] != ['Section', 'Setting', 'Value', 'Input guidance']:
            raise ValueError('Template headers were modified')
        fields = [f for f in catalogs[task] if not f['name'].startswith('evaluation')
                  and f.get('updatable') is not False and f.get('availability', {}).get('status') == 'supported'
                  and f['name'] in attrs and attrs[f['name']].get('updatable') is not False]
        mapping = {}
        for field in fields:
            for group in (field['group'], *field.get('previousGroups', [])):
                key = (group, field['label'])
                if key in mapping and mapping[key]['name'] != field['name']:
                    raise ValueError('Ambiguous trusted label mapping')
                mapping[key] = field
        seen = set()
        for number, row in rows.items():
            if number < 7 or not any(row.values()):
                continue
            if any(v for c, v in row.items() if c not in 'ABCD'):
                raise ValueError('Unexpected template columns')
            field = mapping.get((row.get('A'), row.get('B')))
            if field is None or field['name'] in seen:
                raise ValueError(f'{path.name}, row {number}: unknown, excluded or duplicate setting')
            name = field['name']
            seen.add(name)
            value = row.get('C', '')
            if value == '':
                continue
            if name not in current or name not in reference:
                raise ValueError(f'{name}: missing comparison value')
            desired = normalize(value, field, context, reference)
            if str(desired) == str(reference[name]) or str(desired) == str(current[name]):
                continue
            item = {'task': task, 'file': path.name, 'row': number, 'section': field['group'],
                    'setting': field['label'], 'attribute': name, 'current': current[name], 'desired': desired}
            if baseline is not None and str(current[name]) != str(baseline[name]):
                conflicts.append(item)
            requested[name] = desired
            differences.append(item)
    evidence = {kind: [v['code'] for v in values] for kind, values in context['lookups'].items()}
    for task_fields in catalogs.values():
        for field in task_fields:
            kind, values = options(field, context, reference)
            if kind and field.get('lookup_type'):
                evidence[field['lookup_type']] = list(set(evidence.get(field['lookup_type'], []) + [v['code'] for v in values]))
    prepared = prepare_combined({'configKeyId': current['configKeyId'], 'changes': requested}, current,
                                evidence, context.get('capabilities'))
    return {'status': 'conflict' if conflicts else prepared['status'],
            'comparisonBasis': 'generation-baseline' if baseline is not None else 'fresh-current-desired-state',
            'differences': differences, 'conflicts': conflicts, 'prepared': prepared,
            'nextAction': 'resolve_conflicts' if conflicts else 'validate_task_rules_and_prepare_loader_preview'
            if prepared['changes'] else 'no_load'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workbooks', nargs='+', type=Path)
    parser.add_argument('--dry-run', action='store_true', help='Analyze only (all invocations are read-only)')
    args = parser.parse_args()
    try:
        result = analyze(args.workbooks, json.load(sys.stdin))
        print(json.dumps(result, indent=2, allow_nan=False))
        return 1 if result['conflicts'] else 0
    except (ValueError, KeyError, TypeError, OSError, IndexError, zipfile.BadZipFile, ET.ParseError) as exc:
        print(json.dumps({'status': 'blocked', 'failure_class': 'input validation', 'message': str(exc)}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
