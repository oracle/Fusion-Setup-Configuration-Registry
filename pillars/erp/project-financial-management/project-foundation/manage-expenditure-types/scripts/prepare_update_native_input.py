#!/usr/bin/env python3
"""Prepare or verify one existing expenditure type update from FSM exports."""

import argparse
from collections import Counter
import csv
from datetime import datetime
import hashlib
import io
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
from zipfile import BadZipFile

import prepare_native_input as native


DATE_FIELDS = {'StartDateActive', 'EndDateActive'}
PARENT_FIELDS = DATE_FIELDS | {'Description', 'ProceedsFlag'}
PARENT_NAME = 'ExpenditureTypeName'
CLASS = 'SystemLinkageFunction'
BUSINESS_UNIT = 'Name'
TAX_CODE = 'OutputTaxClassificationCode'
TAX_ID = 'OutputVatTaxId'
SET_CODE = 'SetCode'
HANDOFF_FIELDS = {'target', 'task_code', 'template_sha256', 'baseline_sha256', 'name', 'changes'}


def read_export(path, digest=None):
    content = path.read_bytes()
    if digest is not None and hashlib.sha256(content).hexdigest() != digest:
        native.fail('native export checksum mismatch')
    members, order = native.read_zip(io.BytesIO(content))
    if not members[native.META]:
        native.fail('native export metadata is empty')
    headers, records = {}, {}
    for member in native.REQUIRED:
        rows = native.csv_rows(members[member], member)
        if member in (native.PARENT, native.LINK):
            native.check_baseline_dates(rows, member)
        headers[member] = rows[0]
        records[member] = [dict(zip(rows[0], row)) for row in rows[1:]]
    return headers, records, members[native.META], order


def export_identity(metadata, target, task_code):
    """Check the native export identity and terminal status inside the ZIP."""
    try:
        root = ET.fromstring(metadata)
    except ET.ParseError as exc:
        raise ValueError('invalid native export metadata XML') from exc
    processes = root.findall('MigrationProcessCSVMetadataVORow')
    if len(processes) != 1:
        native.fail('native export metadata must identify exactly one export process')
    process = processes[0]
    if (process.findtext('ProcessEnv', '').casefold() != target.casefold()
            or process.findtext('ObjectShortName') != task_code):
        native.fail('native export metadata does not match the selected target and task')
    if (process.findtext('ProcessType') != 'EXPORT'
            or process.findtext('ProcessStatus') not in ('COMPLETED', 'COMPLETED_WARNINGS')):
        native.fail('native export metadata must show a completed export')
    request_id = process.findtext('ESSRequestId', '')
    if not request_id.isdecimal():
        native.fail('native export metadata is missing its ESS request ID')
    try:
        started = datetime.fromisoformat(process.findtext('ProcessStartDate', ''))
    except ValueError as exc:
        raise ValueError('native export metadata is missing a valid start timestamp') from exc
    return request_id, started


def exact_row(rows, field, value, label):
    matches = [row for row in rows if row[field] == value]
    if len(matches) != 1:
        native.fail(f'{label} must match exactly one exported row')
    return matches[0]


def nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def normalized_values(changes, allowed):
    if (not isinstance(changes, dict) or not changes or not changes.keys() <= allowed
            or any(not nonblank(value) for value in changes.values())):
        native.fail('supply only permitted fields with explicit nonblank values')
    values = changes.copy()
    for field in DATE_FIELDS & changes.keys():
        native.checked_date(values[field], field)
        values[field] = values[field].replace('-', '/')
    if len(values.get('Description', '')) > 2000:
        native.fail('description exceeds supported length')
    if values.get('ProceedsFlag', 'N') not in ('Y', 'N'):
        native.fail('ProceedsFlag must be Y or N')
    return values


def validate_dates(parent, classes):
    def interval(row):
        return (native.checked_date(row['StartDateActive'].replace('/', '-'), 'From Date'),
                native.checked_date(row['EndDateActive'].replace('/', '-'), 'To Date', True))

    start, end = interval(parent)
    if end and start > end:
        native.fail('expenditure type From Date cannot follow its To Date')
    for row in classes:
        class_start, class_end = interval(row)
        if (class_start < start or (class_end and class_start > class_end)
                or (end and (not class_end or class_end > end))):
            native.fail(f'class {row[CLASS]} dates must remain within the expenditure type dates')


def update_rows(records, handoff):
    """Apply only the requested changes to a copy of the exported records."""
    changes, name = handoff['changes'], handoff['name']
    if not isinstance(changes, dict) or not changes or not changes.keys() <= {'parent', 'classes', 'sets', 'taxes'}:
        native.fail('changes must contain parent, classes, sets or taxes')
    parent = exact_row(records[native.PARENT], PARENT_NAME, name, 'expenditure type')
    by_member = {member: [row for row in records[member] if row[native.KEY] == name]
                 for member in (native.LINK, native.SET, native.BU)}
    touched = {member: [] for member in native.REQUIRED}
    if 'parent' in changes:
        values = normalized_values(changes['parent'], PARENT_FIELDS)
        if any(parent[field] != value for field, value in values.items()):
            parent.update(values)
            touched[native.PARENT].append(parent)

    for group, member, key in (('classes', native.LINK, CLASS), ('sets', native.SET, SET_CODE),
                               ('taxes', native.BU, BUSINESS_UNIT)):
        if group not in changes:
            continue
        entries = changes[group]
        if (not isinstance(entries, dict) or not entries or any(not nonblank(value) for value in entries)):
            native.fail(f'{group} must be keyed by exact existing identifiers')
        for identity, edit in entries.items():
            row = exact_row(by_member[member], key, identity, group)
            if group == 'sets':
                if not nonblank(edit):
                    native.fail('supply the exact replacement set code')
                if identity != edit:
                    native.fail('FSM keys the assignment by set and cannot replace an existing set code')
                continue
            if group == 'classes':
                values = normalized_values(edit, DATE_FIELDS)
            else:
                if (not isinstance(edit, dict) or edit.keys() != {'current_code', 'new_code'}
                        or not nonblank(edit['current_code']) or not nonblank(edit['new_code'])
                        or row[TAX_CODE] != edit['current_code']):
                    native.fail('tax update must match the existing code for the exact business unit')
                values = {TAX_CODE: edit['new_code']}
            if any(row[field] != value for field, value in values.items()):
                row.update(values)
                touched[member].append(row)

    if DATE_FIELDS & changes.get('parent', {}).keys() or 'classes' in changes:
        validate_dates(parent, by_member[native.LINK])
    if any(touched.values()):
        # FSM resolves the current type by its name. Include existing sets to
        # satisfy its at-least-one-set check without changing set membership.
        set_codes = [row[SET_CODE] for row in by_member[native.SET]]
        if not set_codes or not all(map(nonblank, set_codes)) or len(set_codes) != len(set(set_codes)):
            native.fail('the existing expenditure type must have distinct nonblank exported set assignments')
        touched[native.PARENT] = [parent]
        touched[native.SET] = [dict(row, EState='') for row in by_member[native.SET]]
    return touched


def verify(headers, expected, actual, touched, handoff):
    actual_headers, actual_rows, _, _ = actual
    if headers != actual_headers:
        native.fail('readback headers differ from the original export')
    changed_tax_units = {row[BUSINESS_UNIT] for row in touched[native.BU]}
    name = handoff['name']
    expected_parent = exact_row(expected[native.PARENT], PARENT_NAME, name, 'expenditure type')
    description_changed = 'Description' in handoff['changes'].get('parent', {})

    def comparable(member, rows):
        result = []
        for source in rows:
            row = source.copy()
            if member == native.SET:
                row.pop('EState')
            if member == native.BU and row[native.KEY] == name and row[BUSINESS_UNIT] in changed_tax_units:
                row.pop(TAX_ID)
            if (member == native.TRANS and description_changed and row[native.KEY] == name
                    and row['Language'] == row['SourceLang']):
                # A source-language description may be synchronized by Fusion.
                if row['Description'] == expected_parent['Description']:
                    original = [r for r in expected[member] if r[native.KEY] == name
                                and r['Language'] == row['Language']]
                    if len(original) == 1:
                        row['Description'] = original[0]['Description']
            result.append(tuple(sorted(row.items())))
        return Counter(result)

    for member in headers:
        if comparable(member, expected[member]) != comparable(member, actual_rows[member]):
            native.fail(f'{member}: native readback differs from the requested and preserved state')


def process(template, baseline, handoff_path, output=None, readback=None):
    handoff = json.loads(handoff_path.read_text(encoding='utf-8'))
    if (not isinstance(handoff, dict) or handoff.keys() != HANDOFF_FIELDS
            or handoff['task_code'] != 'PJF_MANAGE_EXPENDITURE_TYPES'
            or not all(nonblank(handoff[key]) for key in HANDOFF_FIELDS - {'changes'})):
        native.fail('handoff must identify the exact target, task, exports, type and changes')
    headers, template_rows, metadata, order = read_export(template, handoff['template_sha256'])
    before_headers, expected, before_metadata, _ = read_export(baseline, handoff['baseline_sha256'])
    target, task_code = handoff['target'], handoff['task_code']
    template_request, _ = export_identity(metadata, target, task_code)
    baseline_request, baseline_started = export_identity(before_metadata, target, task_code)
    if template_request == baseline_request:
        native.fail('template and baseline must be separate export requests')
    if headers != before_headers or any(template_rows.values()):
        native.fail('header-only template must match the current-state export headers')
    touched = update_rows(expected, handoff)
    if readback is not None:
        actual = read_export(readback)
        readback_request, readback_started = export_identity(actual[2], target, task_code)
        if (readback_request in (template_request, baseline_request)
                or (readback_started.utcoffset() is None) != (baseline_started.utcoffset() is None)
                or readback_started <= baseline_started):
            native.fail('readback must come from a separate export started after the baseline')
        verify(headers, expected, actual, touched, handoff)
        return {'status': 'readback_matches'}
    if not any(touched.values()):
        return {'status': 'no_change'}
    if output is None:
        return {'status': 'dry_run_only'}
    payload = {native.META: metadata}
    for member, header in headers.items():
        stream = io.StringIO(newline='')
        writer = csv.DictWriter(stream, header, lineterminator='\r\n')
        writer.writeheader()
        for row in touched[member]:
            if member == native.BU:
                row = dict(row, OutputVatTaxId='')
            writer.writerow(row)
        payload[member] = stream.getvalue().encode('utf-8')
    return {'status': 'prepared_only', 'sha256': native.write_original_archive(order, payload, output)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for flag in ('project-root', 'template', 'baseline', 'handoff'):
        parser.add_argument(f'--{flag}', required=True, type=Path)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--output', type=Path)
    mode.add_argument('--readback', type=Path)
    mode.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    try:
        root = args.project_root.resolve(strict=True)
        if not (root / 'state/project-state.json').is_file():
            native.fail('project root must be an initialized FSCR project')
        for path, folder in ((args.template, 'exports'), (args.baseline, 'exports'),
                             (args.readback, 'exports'), (args.handoff, 'artifacts'), (args.output, 'artifacts')):
            if path is None:
                continue
            resolved = path.resolve(strict=path != args.output)
            if resolved != path.absolute() or not resolved.is_relative_to(root / folder):
                native.fail(f'input and output paths must be inside the project {folder} directory')
        if args.readback in (args.template, args.baseline):
            native.fail('readback requires a separate post-import export')
        print(json.dumps(process(args.template, args.baseline, args.handoff, args.output, args.readback)))
    except (ValueError, OSError, BadZipFile) as exc:
        print(f'Expenditure type update blocked: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
