#!/usr/bin/env python3
"""Create a single-type native input from an independently validated handoff.

This is local preparation only. It does not establish reference eligibility,
export completeness, approval, or Fusion success. Those are workflow gates.
"""
import argparse
from contextlib import contextmanager
import stat
import csv
import hashlib
import io
import json
import os
from pathlib import Path
import re
import sys
import zipfile
from datetime import date
from decimal import Decimal, InvalidOperation

PARENT = 'PJF_PROJECT_EXPENDITURE_TYPE.csv'
LINK = 'PJF_EXPENDITURE_TYPE_LINKAGE.csv'
SET = 'PJF_PROJECT_EXPENDITURE_TYPE_ST.csv'
BU = 'PJF_EXPENDITURE_TYPE_BU.csv'
TRANS = 'PJF_PROJECT_EXPENDITURE_TYPE_TRANSLATION.csv'
META = 'ASM_SETUP_CSV_METADATA.xml'
MEMBERS = {PARENT, LINK, SET, BU, TRANS, META}
KEY = 'PJF_PROJECT_EXPENDITURE_TYPE.ExpenditureTypeName'
REQUIRED = {
    PARENT: {'ExpenditureTypeName', 'RevenueCategoryCode', 'UnitOfMeasure1',
             'StartDateActive', 'EndDateActive', 'CostRateFlag', 'ProceedsFlag',
             'Description', 'ExpenditureCategoryName', 'PjfUomIndicator'},
    LINK: {KEY, 'SystemLinkageFunction', 'StartDateActive', 'EndDateActive'},
    SET: {KEY, 'SetCode', 'EState'}, BU: {KEY}, TRANS: {KEY},
}
ATTRS = {'AttributeCategory'} | {f'Attribute{i}' for i in range(1, 16)}
EXPECTED = {
    PARENT: REQUIRED[PARENT] | ATTRS,
    LINK: REQUIRED[LINK] | ATTRS,
    SET: REQUIRED[SET],
    BU: {KEY, 'Name', 'OutputVatTaxId', 'OutputTaxClassificationCode'},
    TRANS: {KEY, 'Description', 'ExpenditureTypeName', 'Language', 'SourceLang'},
}
FIELDS = {'name', 'category', 'revenue_code', 'uom_code', 'uom_meaning',
          'start', 'end', 'description', 'cost_rate', 'proceeds', 'class_code',
          'class_start', 'class_end', 'set_code'}


@contextmanager
def original_output(path):
    """Pin every parent of a new task-owned original artifact before writing."""
    path = Path(path).absolute()
    if '..' in path.parts:
        raise ValueError('unsafe original artifact path')
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    descriptors, bindings = [], []
    fd = None
    try:
        parent = os.open(path.anchor, flags)
        descriptors.append(parent)
        for name in path.parts[1:-1]:
            child = os.open(name, flags, dir_fd=parent)
            descriptors.append(child)
            bindings.append((parent, name, child))
            parent = child
        fd = os.open(path.name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                     0o600, dir_fd=parent)
        for ancestor, name, child in bindings:
            linked, pinned = os.stat(name, dir_fd=ancestor, follow_symlinks=False), os.fstat(child)
            if not stat.S_ISDIR(linked.st_mode) or (linked.st_dev, linked.st_ino) != (pinned.st_dev, pinned.st_ino):
                raise ValueError('original artifact directory changed during creation')
        with os.fdopen(fd, 'wb') as stream:
            fd = None
            yield stream
    finally:
        if fd is not None:
            os.close(fd)
        for descriptor in reversed(descriptors):
            os.close(descriptor)


def fail(message):
    raise ValueError(message)


def write_original_archive(order, payload, output):
    """Serialize the exact native members, then publish through pinned parents."""
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, 'w', zipfile.ZIP_DEFLATED) as archive:
        for name in order:
            archive.writestr(name, payload[name])
    data = buffer.getvalue()
    with original_output(output) as stream:
        stream.write(data)
    return hashlib.sha256(data).hexdigest()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_zip(path):
    with zipfile.ZipFile(path) as z:
        infos = z.infolist()
        names = [i.filename for i in infos]
        if len(names) != len(set(names)) or set(names) != MEMBERS:
            fail('native ZIP must contain exactly the six expected flat members')
        if any(i.is_dir() or i.flag_bits & 1 or i.file_size > 64 * 1024 * 1024 for i in infos):
            fail('unsafe, encrypted or oversized ZIP member')
        return {n: z.read(n) for n in names}, names


def csv_rows(data, name):
    try:
        rows = list(csv.reader(io.StringIO(data.decode('utf-8-sig'), newline=''), strict=True))
    except (UnicodeError, csv.Error) as exc:
        fail(f'{name}: invalid CSV: {exc}')
    if not rows or not rows[0] or len(rows[0]) != len(set(rows[0])):
        fail(f'{name}: missing or duplicate header')
    if set(rows[0]) != EXPECTED[name]:
        fail(f'{name}: unexpected or missing native header; review schema drift')
    if any(len(row) != len(rows[0]) for row in rows[1:]):
        fail(f'{name}: row width differs from header')
    return rows


def checked_date(value, field, optional=False):
    if optional and value == '':
        return None
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        fail(f'{field} must be an ISO calendar date')
    try:
        return date.fromisoformat(value)
    except ValueError:
        fail(f'{field} must be a real calendar date')


def check_baseline_dates(rows, member):
    """Require observed, consistent date formats for both date columns."""
    header = rows[0]
    for column in ('StartDateActive', 'EndDateActive'):
        values = [row[header.index(column)] for row in rows[1:] if row[header.index(column)]]
        if not values:
            fail(f'{member}: no baseline values establish {column} format')
        for value in values:
            if not re.fullmatch(r'\d{4}/\d{2}/\d{2}', value):
                fail(f'{member}: inconsistent {column} format')
            try:
                date.fromisoformat(value.replace('/', '-'))
            except ValueError:
                fail(f'{member}: invalid {column} calendar date')


def validate_rate_evidence(evidence, record, target, rate_export):
    keys = {'target', 'schedule_name', 'resource_class', 'set_code', 'rate_export_sha256', 'applicability_basis'}
    job_keys = {'target', 'schedule_name', 'job_code', 'job_set_code', 'set_code', 'rate_export_sha256', 'applicability_basis'}
    if not isinstance(evidence, dict) or set(evidence) not in (keys, job_keys) or any(not isinstance(v, str) or not v.strip() for v in evidence.values()):
        fail('rate evidence requires the documented target, schedule, class or job, set, digest and applicability basis')
    is_job = set(evidence) == job_keys
    if evidence['target'] != target:
        fail('rate evidence target and set must match the requested type: target differs')
    if evidence['set_code'] != record['set_code']:
        fail('rate evidence target and set must match the requested type: set differs')
    if rate_export is None or sha(rate_export) != evidence['rate_export_sha256']:
        fail('rate export missing or checksum mismatch')
    with zipfile.ZipFile(rate_export) as z:
        if len(z.namelist()) != len(set(z.namelist())):
            fail('rate export contains duplicate members')
        try:
            def rate_rows(name, required):
                info = z.getinfo(name)
                if info.is_dir() or info.flag_bits & 1 or info.file_size > 64 * 1024 * 1024:
                    fail(f'{name}: unsafe, encrypted or oversized member')
                rows = list(csv.reader(io.StringIO(z.read(name).decode('utf-8-sig'), newline=''), strict=True))
                if not rows or len(rows[0]) != len(set(rows[0])) or not required.issubset(rows[0]):
                    fail(f'{name}: missing or duplicate required header')
                if any(len(row) != len(rows[0]) for row in rows[1:]):
                    fail(f'{name}: row width differs from header')
                return [dict(zip(rows[0], row)) for row in rows[1:]]
            headers = rate_rows('PJF_RATE_SCHEDULE.csv', {'RateScheduleName', 'ScheduleType', 'SetCode'})
            line_key = {'JobCode1', 'SetCode1'} if is_job else {'Name2'}
            lines = rate_rows('PJF_RATE_SCHEDULE_LINE.csv', {'RateScheduleName', 'RateUnit', 'Rate', 'StartDateActive', 'EndDateActive'} | line_key)
        except (KeyError, UnicodeError, csv.Error) as exc:
            fail(f'rate export missing or invalid required data: {exc}')
    schedules = [row for row in headers if row.get('RateScheduleName') == evidence['schedule_name']
                 and row.get('SetCode') == evidence['set_code'] and row.get('ScheduleType') == ('JOB' if is_job else 'RESOURCE_CLASS')]
    if len(schedules) != 1:
        fail('rate evidence must resolve one matching schedule in the selected set')
    start = checked_date(record['start'], 'start')
    end = checked_date(record['end'], 'end', True)
    candidates = []
    for row in lines:
        line_matches = (row.get('JobCode1') == evidence['job_code'] and row.get('SetCode1') == evidence['job_set_code']) if is_job else row.get('Name2') == evidence['resource_class']
        if (row.get('RateScheduleName') != evidence['schedule_name'] or
                not line_matches or row.get('RateUnit') != record['uom_code'] or
                not row.get('Rate', '').strip()):
            continue
        try:
            rate = Decimal(row['Rate'].strip())
            if not rate.is_finite():
                fail('matching rate line has invalid numeric rate')
        except InvalidOperation:
            fail('matching rate line has invalid numeric rate')
        try:
            line_start = checked_date(row.get('StartDateActive', '').replace('/', '-'), 'rate start')
            line_end = checked_date(row.get('EndDateActive', '').replace('/', '-'), 'rate end', True)
        except ValueError:
            fail('matching rate line has invalid dates')
        if line_start <= start and (not line_end or (end is not None and line_end >= end)):
            candidates.append(row)
    if len(candidates) != 1:
        fail('rate evidence must resolve one effective matching rate line for the requested interval')


def build(template, baseline, handoff, output, dry_run=False, rate_export=None):
    obj = handoff if isinstance(handoff, dict) else json.loads(handoff.read_text(encoding='utf-8'))
    required_keys = {'target', 'task_code', 'template_sha256', 'baseline_sha256', 'record'}
    if not isinstance(obj, dict) or set(obj) not in (required_keys, required_keys | {'rate_evidence'}):
        fail('handoff keys differ from the documented contract')
    if not isinstance(obj['target'], str) or not obj['target'].strip() or obj['task_code'] != 'PJF_MANAGE_EXPENDITURE_TYPES':
        fail('exact target and task code are required')
    if obj['template_sha256'] != sha(template) or obj['baseline_sha256'] != sha(baseline):
        fail('template or baseline checksum mismatch')
    record = obj['record']
    if not isinstance(record, dict) or set(record) != FIELDS or any(not isinstance(v, str) for v in record.values()):
        fail('record must contain exactly the documented string fields')
    for field in ('name', 'category', 'revenue_code', 'uom_code', 'uom_meaning', 'start', 'class_code', 'class_start', 'set_code'):
        if not record[field].strip():
            fail(f'{field} must be nonblank')
    if len(record['name']) > 240 or len(record['description']) > 2000:
        fail('name or description exceeds supported length')
    if record['uom_code'] not in ('HOURS', 'DOLLARS') or record['cost_rate'] not in ('Y', 'N') or record['proceeds'] not in ('Y', 'N'):
        fail('invalid UOM or flags')
    if record['uom_code'] == 'DOLLARS' and record['cost_rate'] == 'Y':
        fail('cost rate cannot be required for DOLLARS')
    if record['cost_rate'] == 'Y' and ('rate_evidence' in obj or rate_export is not None):
        # Optional downstream costing evidence is validated when supplied. A
        # rate-required type has no schedule foreign key or setup prerequisite.
        validate_rate_evidence(obj.get('rate_evidence'), record, obj['target'], rate_export)
    elif 'rate_evidence' in obj or rate_export is not None:
        fail('rate evidence is only accepted when cost rate is required')
    start = checked_date(record['start'], 'start')
    end = checked_date(record['end'], 'end', True)
    child_start = checked_date(record['class_start'], 'class_start')
    child_end = checked_date(record['class_end'], 'class_end', True)
    if end and not child_end:
        fail('class interval must be contained; supply a class end date when the parent has an end date')
    if (end and end < start) or child_start < start or (child_end and child_end < child_start) or (end and (not child_end or child_end > end)):
        fail('class interval must be contained within the parent interval')
    template_data, order = read_zip(template)
    baseline_data, _ = read_zip(baseline)
    if not template_data[META]:
        fail('template metadata is empty')
    headers = {}
    for name in REQUIRED:
        rows = csv_rows(template_data[name], name)
        base = csv_rows(baseline_data[name], name)
        if len(rows) != 1:
            fail(f'{name}: template must be header-only')
        if rows[0] != base[0]:
            fail(f'{name}: template and baseline headers differ')
        if name in (PARENT, LINK):
            check_baseline_dates(base, name)
        headers[name] = rows[0]
    names = [r[headers[PARENT].index('ExpenditureTypeName')] for r in csv_rows(baseline_data[PARENT], PARENT)[1:]]
    if record['name'] in names:
        fail('proposed name already exists in the supplied baseline')
    changes = {
        PARENT: {'ExpenditureTypeName': record['name'], 'RevenueCategoryCode': record['revenue_code'],
                 'UnitOfMeasure1': record['uom_meaning'], 'StartDateActive': record['start'].replace('-', '/'),
                 'EndDateActive': record['end'].replace('-', '/'), 'Description': record['description'],
                 'CostRateFlag': record['cost_rate'], 'ProceedsFlag': record['proceeds'],
                 'ExpenditureCategoryName': record['category'], 'PjfUomIndicator': 'Y'},
        LINK: {KEY: record['name'], 'SystemLinkageFunction': record['class_code'],
               'StartDateActive': record['class_start'].replace('-', '/'), 'EndDateActive': record['class_end'].replace('-', '/')},
        SET: {KEY: record['name'], 'SetCode': record['set_code'], 'EState': ''},
    }
    result = {META: template_data[META]}
    for name in REQUIRED:
        stream = io.StringIO(newline='')
        writer = csv.writer(stream, lineterminator='\r\n')
        writer.writerow(headers[name])
        if name in changes:
            writer.writerow([changes[name].get(column, '') for column in headers[name]])
        result[name] = stream.getvalue().encode('utf-8')
    if dry_run:
        if output.exists() or output.is_symlink():
            fail('output already exists')
        return None
    # Retain failed/incomplete originals for reconciliation; never unlink a
    # pathname after its parent may have changed. Approval remains with Core.
    return write_original_archive(order, result, output)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--project-root', required=True, type=Path)
    p.add_argument('--template', required=True, type=Path)
    p.add_argument('--baseline', required=True, type=Path)
    p.add_argument('--handoff', required=True, type=Path)
    p.add_argument('--rate-export', type=Path, help='Current owning-task export for an independently verified rate-required handoff')
    p.add_argument('--output', required=True, type=Path)
    p.add_argument('--dry-run', action='store_true', help='Check local inputs without writing a ZIP')
    args = p.parse_args()
    try:
        for supplied in (args.project_root, args.template, args.baseline, args.handoff, args.output.parent, *([args.rate_export] if args.rate_export else [])):
            current = supplied.absolute()
            while current != current.parent:
                if current.is_symlink():
                    fail('symlink paths are not supported')
                current = current.parent
        root = args.project_root.resolve(strict=True)
        if not (root / 'state/project-state.json').is_file():
            fail('project root must be an initialized FSCR project')
        paths = [args.template.resolve(strict=True), args.baseline.resolve(strict=True), args.handoff.resolve(strict=True)]
        if not all(p.is_relative_to(root) for p in paths):
            fail('inputs must reside within the selected project')
        if not all(p.is_relative_to(root / 'exports') for p in paths[:2]):
            fail('native exports must reside within the project exports directory')
        rate_export = args.rate_export.resolve(strict=True) if args.rate_export else None
        if rate_export and not rate_export.is_relative_to(root / 'exports'):
            fail('rate export must reside within the project exports directory')
        parent = args.output.parent.resolve(strict=True)
        if not parent.is_relative_to(root / 'artifacts') or args.output.name in ('', '.', '..'):
            fail('output must be a new file under project artifacts')
        digest = build(*paths, parent / args.output.name, dry_run=args.dry_run, rate_export=rate_export)
        print(json.dumps({'status': 'dry_run_only' if args.dry_run else 'prepared_only', 'sha256': digest,
                          'notice': 'Independent export status, coverage, reference evidence, validation and loader approval remain mandatory.'}))
    except (ValueError, OSError, zipfile.BadZipFile, json.JSONDecodeError) as exc:
        print(f'Preparation blocked: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
