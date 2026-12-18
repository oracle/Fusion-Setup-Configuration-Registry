#!/usr/bin/env python3
"""Prepare native Billing Extensions full rows and compare independent exports.

Local files only. Authentication, reference acquisition, approvals, upload,
initiation and status belong to the declared FSCR owning workflows.
"""
import argparse
from contextlib import contextmanager
import csv
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import zipfile
import xml.etree.ElementTree as ET

TASK = 'PJB_MANAGE_BILLING_EXTENSIONS'
CSV = 'PJB_BILLING_EXTENSIONS.csv'
ASM = 'ASM_SETUP_CSV_METADATA.xml'
HEADERS = ('BillingExtensionName,CallingProcess,ProcedureName,ProcessingOrder,'
           'StartDateActive,EndDateActive,ExtensionDesc,BeforePreProcessFlag,'
           'BeforeDeletionFlag,AfterDraftCreationFlag,TrxIndependentFlag,AmtReqdFlag,'
           'PercentageReqdFlag,DefaultEventDescription,PredefinedFlag,AttributeCategory,'
           'Attribute1,Attribute2,Attribute3,Attribute4,Attribute5,Attribute6,Attribute7,'
           'Attribute8,Attribute9,Attribute10,Attribute11,Attribute12,Attribute13,'
           'Attribute14,Attribute15,EventTypeName,CostPlanTypeName').split(',')
CHANGES = {'ExtensionDesc', 'EventTypeName', 'DefaultEventDescription', 'CostPlanTypeName'}
FLAGS = ['BeforePreProcessFlag', 'BeforeDeletionFlag', 'AfterDraftCreationFlag',
         'TrxIndependentFlag', 'AmtReqdFlag', 'PercentageReqdFlag', 'PredefinedFlag']
INITIAL_FIELDS = {'CallingProcess', 'ProcessingOrder', 'StartDateActive',
                  'EndDateActive', 'ExtensionDesc', 'BeforePreProcessFlag',
                  'BeforeDeletionFlag', 'AfterDraftCreationFlag',
                  'TrxIndependentFlag', 'AmtReqdFlag', 'PercentageReqdFlag',
                  'DefaultEventDescription', 'EventTypeName', 'CostPlanTypeName'}
INITIAL_REQUIRED = {'ProcessingOrder', 'StartDateActive'}
MAX_BYTES = 10 * 1024 * 1024
REPOSITORY_ROOT = next(p for p in Path(__file__).resolve().parents
                       if (p / 'project/_template').is_dir() and (p / 'pillars').is_dir())


class PreparationError(ValueError):
    """A task-owned preparation finding; never a native Fusion error."""

    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def require(condition, message, code='MBE.ARTIFACT_INVALID'):
    if not condition:
        raise PreparationError(code, message)


@contextmanager
def artifact_parent(path):
    """Hold non-following ancestors while opening a Billing artifact."""
    path = Path(path).absolute()
    require('..' not in path.parts, 'Artifact traversal is unsupported')
    require(hasattr(os, 'O_NOFOLLOW') and hasattr(os, 'O_DIRECTORY')
            and os.open in os.supports_dir_fd and os.mkdir in os.supports_dir_fd,
            'Secure artifact I/O is unavailable')
    descriptor = os.open(path.anchor, os.O_RDONLY | os.O_DIRECTORY)
    try:
        for part in path.parent.parts[1:]:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                            dir_fd=descriptor)
            os.close(descriptor)
            descriptor = child
        yield descriptor
    finally:
        os.close(descriptor)


def private_snapshot(path, limit=MAX_BYTES):
    path = Path(path).absolute()
    with artifact_parent(path) as parent:
        descriptor = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW
                             | getattr(os, 'O_NONBLOCK', 0), dir_fd=parent)
        with os.fdopen(descriptor, 'rb') as stream:
            info = os.fstat(stream.fileno())
            require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1
                    and info.st_size <= limit, 'Invalid or oversized Billing artifact')
            data = stream.read(limit + 1)
            require(len(data) <= limit, 'Billing artifact exceeds size bound')
            return data


def artifact_project(path, project=None, *, output=False):
    path = Path(path).absolute()
    try:
        relative = path.relative_to(REPOSITORY_ROOT / 'project')
        identity = relative.parts[0]
        require(re.fullmatch(r'[a-z0-9]+(?:[-_][a-z0-9]+)*', identity),
                'Invalid project identity')
        owner = REPOSITORY_ROOT / 'project' / identity
        require(project is None or owner == project, 'Cross-project Billing artifact')
        require(relative.parts[1] in ({'artifacts'} if output else {'exports', 'artifacts'})
                and '..' not in path.parts, 'Invalid Billing artifact location')
        state = json.loads(private_snapshot(owner / 'state/project-state.json', 1024 * 1024))
        require(isinstance(state, dict) and state.get('project_id') == identity and state.get('status') in
                {'initialized', 'in_progress', 'blocked', 'ready_for_review'},
                'Project state identity/status mismatch')
        return owner
    except (ValueError, IndexError) as error:
        raise PreparationError('MBE.ARTIFACT_INVALID',
                               'Billing artifacts require the same initialized project') from error


def snapshot(path, project):
    artifact_project(path, project)
    return private_snapshot(path)


def write_result(path, result):
    artifact_project(path, output=True)
    path = Path(path).absolute()
    with artifact_parent(path) as parent:
        descriptor = os.open(path.name, os.O_WRONLY | os.O_CREAT | os.O_EXCL
                             | os.O_NOFOLLOW, 0o600, dir_fd=parent)
        with os.fdopen(descriptor, 'wb') as stream:
            info = os.fstat(stream.fileno())
            require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
                    'Output must be a regular single-link Billing artifact')
            stream.write((json.dumps(result, indent=2) + '\n').encode('utf-8'))
            stream.flush()
            os.fsync(stream.fileno())


def digest(path):
    return hashlib.sha256(snapshot(path, artifact_project(path))).hexdigest()


def verification_archive(data):
    """Bound archive expansion even when a sidecar is supplied by the caller."""
    archive = zipfile.ZipFile(io.BytesIO(data))
    try:
        members = archive.infolist()
        require(len(members) == 2 and {m.filename for m in members} == {CSV, ASM},
                'Unexpected verification archive members')
        require(sum(m.file_size for m in members) <= MAX_BYTES
                and not any(stat.S_ISLNK(m.external_attr >> 16) or m.flag_bits & 1 for m in members),
                'Invalid or oversized verification archive')
        return archive
    except BaseException:
        archive.close()
        raise


def read_export(path, receipt_path, environment, max_age_hours=24, *, project=None):
    project = artifact_project(path, project)
    data = snapshot(path, project)
    receipt = json.loads(snapshot(receipt_path, project))
    require(receipt.get('zip_sha256') == hashlib.sha256(data).hexdigest(), 'Export receipt checksum mismatch')
    require(receipt.get('task_code') == TASK, 'Receipt task mismatch')
    require(str(receipt.get('environment', '')).casefold() == environment.casefold(),
            'Receipt environment mismatch')
    captured = receipt.get('recorded_at') or receipt.get('captured_at')
    when = datetime.fromisoformat(captured.replace('Z', '+00:00'))
    require(when.tzinfo is not None, 'Receipt timestamp requires timezone')
    age = (datetime.now(timezone.utc) - when).total_seconds() / 3600
    require(-0.1 <= age <= max_age_hours, 'Export receipt is stale or future-dated')
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        members = archive.infolist()
        require(len(members) == 2 and {m.filename for m in members} == {CSV, ASM},
                'Expected exactly the two native task members, with no duplicate paths')
        require(sum(m.file_size for m in members) <= MAX_BYTES,
                'Expanded ZIP exceeds local size bound')
        require(not any(stat.S_ISLNK(m.external_attr >> 16) for m in members),
                'Symlink archive member is not supported')
        require(archive.testzip() is None, 'ZIP integrity failure')
        asm = archive.read(ASM)
        require(b'<!DOCTYPE' not in asm.upper() and b'<!ENTITY' not in asm.upper(),
                'ASM entities and doctypes are not supported')
        metadata = ET.fromstring(asm)
        require(metadata.findtext('.//ObjectShortName') == TASK, 'ASM task mismatch')
        require((metadata.findtext('.//ProcessEnv') or '').casefold() == environment.casefold(),
                'ASM environment mismatch')
        require(metadata.findtext('.//ProcessStatus') == 'COMPLETED',
                'Export is not completed')
        reader = csv.DictReader(io.StringIO(archive.read(CSV).decode('utf-8-sig')))
        require(reader.fieldnames == HEADERS, 'Native 33-column schema mismatch')
        rows = list(reader)
    require(rows, 'Header-only export cannot supply an existing-state baseline')
    indexed = {}
    for row in rows:
        require(None not in row and all(isinstance(v, str) for v in row.values()),
                'CSV record has extra or missing cells')
        name = row['BillingExtensionName']
        require(name not in indexed, 'Duplicate definition in export: ' + name)
        indexed[name] = row
    return indexed, asm, receipt


def validate_row(row):
    name = row['BillingExtensionName']
    require(bool(name.strip()) and len(name) <= 30, 'Invalid BillingExtensionName')
    require(bool(row['ProcedureName']) and len(row['ProcedureName']) <= 80,
            'Invalid ProcedureName')
    order = row['ProcessingOrder']
    require(order.isascii() and order.isdigit() and 0 < int(order) < 10**18,
            'ProcessingOrder must be a positive integer of at most 18 digits; '
            'supplied value ' + repr(order) + ' is not rounded or replaced',
            'MBE.FIELD_INVALID')
    require(row['CallingProcess'] in {'I', 'R'}, 'Invalid CallingProcess')
    require(all(row[f] in {'Y', 'N'} for f in FLAGS), 'Invalid definition flag')
    require(not (row['CallingProcess'] == 'R' and row['BeforeDeletionFlag'] == 'Y'),
            'Revenue extension cannot run before deletion')
    require(all(len(row[f]) <= 240 for f in ['ExtensionDesc', 'DefaultEventDescription']),
            'Description exceeds 240 characters')
    require(not row['EventTypeName'] or bool(row['DefaultEventDescription'].strip()),
            'Event Type requires final Event Description')
    start = datetime.strptime(row['StartDateActive'], '%Y/%m/%d')
    end = row['EndDateActive']
    require(not end or start <= datetime.strptime(end, '%Y/%m/%d'), 'Invalid date order')


def prepare(baseline, receipt, environment, intent, output_dir):
    project = artifact_project(baseline)
    rows, asm, context = read_export(baseline, receipt, environment, project=project)
    request = json.loads(snapshot(intent, project))
    require(isinstance(request, dict) and set(request) == {'operations'}
            and isinstance(request['operations'], list)
            and request['operations'], 'Provide a nonempty operations array only')
    expected, operations = {}, []
    for op in request['operations']:
        require(isinstance(op, dict), 'Each operation must be an object')
        kind, name = op.get('operation'), op.get('name')
        require(isinstance(kind, str) and kind in {
            'create_copy', 'create_from_installed', 'update', 'restore'},
            'Unsupported operation')
        if kind == 'create_copy':
            allowed = {'operation', 'name', 'source_name'}
        elif kind == 'create_from_installed':
            allowed = {'operation', 'name', 'source_name', 'initial_values'}
        else:
            allowed = {'operation', 'name', 'changes'}
        require(set(op) == allowed, 'Unknown or missing operation fields')
        require(isinstance(name, str) and name not in expected, 'Duplicate/invalid target')
        require(name not in {'Process Configurator Invoice', 'Process Configurator Revenue'},
                'Process Configurator changes are unsupported')
        provenance = {}
        if kind in {'create_copy', 'create_from_installed'}:
            require(name not in rows, 'Target already appears in baseline; do not overwrite')
            require(isinstance(op['source_name'], str) and op['source_name'] in rows,
                    'Source snapshot coverage unresolved')
            source = rows[op['source_name']]
            require(source['BillingExtensionName'] not in {
                'Process Configurator Invoice', 'Process Configurator Revenue'},
                'Process Configurator is not a supported copy source')
            if kind == 'create_copy':
                row = dict(source, BillingExtensionName=name, PredefinedFlag='N')
            else:
                initial = op['initial_values']
                require(isinstance(initial, dict) and set(initial) <= INITIAL_FIELDS,
                        'Only the declared creation fields may be initialized')
                require(INITIAL_REQUIRED <= set(initial),
                        'Creation requires ProcessingOrder and StartDateActive')
                require(all(isinstance(value, str) for value in initial.values()),
                        'Null and non-string initial values are unsupported')
                # New definitions use their own initialization contract. Reuse only
                # the procedure name from the exported configuration row;
                # no procedure implementation is copied.
                row = dict.fromkeys(HEADERS, '')
                row.update({flag: 'N' for flag in FLAGS})
                row.update(CallingProcess='R', BillingExtensionName=name,
                           ProcedureName=source['ProcedureName'])
                row.update(initial)
                provenance = dict(initialization={
                    'procedure_source': op['source_name'],
                    'explicit_fields': sorted(initial),
                    'defaulted_fields': {key: row[key] for key in
                                         sorted(INITIAL_FIELDS - set(initial))},
                    'customer_marker': 'N',
                    'flexfields': 'Initialized blank; source flexfields not copied',
                    'contract': 'create_from_installed.new-definition.v1'})
        else:
            require(kind in {'update', 'restore'}, 'Unsupported operation')
            require(name in rows, 'Existing target snapshot coverage unresolved')
            source = rows[name]
            changes = op['changes']
            require(isinstance(changes, dict) and changes and set(changes) <= CHANGES,
                    'Only the four declared editable columns can change')
            invalid_types = sorted(k for k, v in changes.items() if not isinstance(v, str))
            require(not invalid_types,
                    'Null and non-string changes are invalid for: ' + ', '.join(invalid_types)
                    + '; omit a field to preserve it. Null is not a clear token',
                    'MBE.FIELD_INVALID')
            clears = sorted(k for k, v in changes.items() if not v and source[k])
            require(not clears,
                    'Clearing a nonempty value is unsupported by this route: '
                    + ', '.join(clears) + '. The native clear/restoration contract is '
                    'not qualified; existing values are preserved and no package is created',
                    'MBE.EXECUTION_UNSUPPORTED')
            require(all(source[k] or v == source[k] for k, v in changes.items()),
                    'Updating an originally blank field needs a separately qualified clear-restoration route',
                    'MBE.EXECUTION_UNSUPPORTED')
            if 'EventTypeName' in changes:
                require('DefaultEventDescription' in changes,
                        'Event change requires an explicit final description')
            require(any(v != source[k] for k, v in changes.items()),
                    'Requested update does not change any value')
            row = dict(source, **changes)
        validate_row(row)
        expected[name] = row
        operations.append(dict(op, before=rows.get(name), expected=row, **provenance))
    # Every definition supplying an installed procedure must stay unchanged.
    copied = {op['source_name'] for op in request['operations']
              if op['operation'] in {'create_copy', 'create_from_installed'}}
    require(not copied.intersection(expected), 'A copy source cannot also be changed')
    out = Path(output_dir).absolute()
    artifact_project(out, project, output=True)
    text = io.StringIO(newline='')
    writer = csv.DictWriter(text, fieldnames=HEADERS, lineterminator='\r\n')
    writer.writeheader()
    writer.writerows(expected.values())
    target = out / 'billing-extensions-test.zip'
    prepared_bytes = io.BytesIO()
    with zipfile.ZipFile(prepared_bytes, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(CSV, text.getvalue().encode('utf-8'))
        archive.writestr(ASM, asm)
    manifest = dict(schema='billing-extensions.full-row.v1', task_code=TASK,
                    environment=environment, prepared_at=datetime.now(timezone.utc).isoformat(),
                    baseline_path=str(Path(baseline).absolute()),
                    baseline_sha256=context['zip_sha256'], baseline_receipt=context,
                    archive=target.name, archive_sha256=hashlib.sha256(prepared_bytes.getvalue()).hexdigest(),
                    baseline_rows=rows, operations=operations,
                    limitation='Prepared only; owning workflow must validate references, '
                               'Run Book, native metadata, task rules and exact-artifact approval. '
                               'No import acceptance or saved-state result is certified.')
    # Create the directory and both artifacts through held directory handles.
    # Never reopen the directory by pathname after creation.
    with artifact_parent(out) as parent:
        os.mkdir(out.name, mode=0o700, dir_fd=parent)
        directory = os.open(out.name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                            dir_fd=parent)
        try:
            for name, data in [(target.name, prepared_bytes.getvalue()),
                               ('expected-state.json', (json.dumps(manifest, indent=2) + '\n').encode())]:
                descriptor = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL
                                     | os.O_NOFOLLOW, 0o600, dir_fd=directory)
                with os.fdopen(descriptor, 'wb') as stream:
                    info = os.fstat(stream.fileno())
                    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
                            'Output must be a regular single-link Billing artifact')
                    stream.write(data)
                    stream.flush()
                    os.fsync(stream.fileno())
        finally:
            os.close(directory)
    return target


def verify(manifest_path, after_export, after_receipt):
    project = artifact_project(manifest_path)
    manifest = json.loads(snapshot(manifest_path, project))
    require(manifest.get('schema') == 'billing-extensions.full-row.v1', 'Manifest schema mismatch')
    require(manifest.get('archive') == 'billing-extensions-test.zip',
            'Prepared archive reference must be the task-local package filename')
    archive = Path(manifest_path).parent / manifest['archive']
    archive_data = snapshot(archive, project)
    require(hashlib.sha256(archive_data).hexdigest() == manifest['archive_sha256'], 'Prepared archive changed')
    with verification_archive(archive_data) as native:
        prepared = list(csv.DictReader(io.StringIO(native.read(CSV).decode('utf-8-sig'))))
    require({row['BillingExtensionName']: row for row in prepared} ==
            {op['name']: op['expected'] for op in manifest['operations']},
            'Expected-state sidecar does not match the immutable native package')
    baseline_data = snapshot(manifest['baseline_path'], project)
    require(hashlib.sha256(baseline_data).hexdigest() == manifest['baseline_sha256'],
            'Original baseline changed')
    with verification_archive(baseline_data) as original:
        originals = list(csv.DictReader(io.StringIO(original.read(CSV).decode('utf-8-sig'))))
    require({row['BillingExtensionName']: row for row in originals} == manifest['baseline_rows'],
            'Expected-state sidecar does not match the immutable original baseline')
    rows, _, receipt = read_export(after_export, after_receipt, manifest['environment'], project=project)
    require(receipt['zip_sha256'] != manifest['baseline_sha256'], 'Readback reuses baseline bytes')
    require(receipt.get('process_id') != manifest['baseline_receipt'].get('process_id'),
            'Readback must be a separate completed export process')
    after_time = datetime.fromisoformat((receipt.get('recorded_at') or receipt['captured_at']).replace('Z', '+00:00'))
    require(after_time > datetime.fromisoformat(manifest['prepared_at']),
            'Readback predates package preparation')
    expected = dict(manifest['baseline_rows'])
    expected.update({op['name']: op['expected'] for op in manifest['operations']})
    errors = []
    for name in sorted(set(rows) - set(expected)):
        errors.append(dict(name=name, code='MBE.VERIFICATION_UNAVAILABLE',
                           reason='Unexpected readback definition; reconciliation required'))
    for name, wanted in expected.items():
        if name not in rows:
            errors.append(dict(name=name, code='MBE.VERIFICATION_UNAVAILABLE', reason='Missing readback row'))
            continue
        differences = [k for k in HEADERS if rows[name][k] != wanted[k]]
        if differences:
            errors.append(dict(name=name, code='MBE.VERIFICATION_UNAVAILABLE', fields=differences))
    return dict(status='VERIFIED' if not errors else 'VERIFICATION_FAILED',
                task_code=TASK, requested_records=len(manifest['operations']),
                compared_records=len(expected), compared_columns=len(HEADERS), errors=errors,
                limitation='Saved values compared only; terminal loader status and eligibility '
                           'evidence remain required. No automatic restoration or retry.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command', required=True)
    prep = sub.add_parser('prepare')
    for field in ['baseline', 'receipt', 'environment', 'intent', 'output-dir']:
        prep.add_argument('--' + field, required=True)
    check = sub.add_parser('verify')
    for field in ['manifest', 'after-export', 'after-receipt', 'output']:
        check.add_argument('--' + field, required=True)
    args = parser.parse_args()
    try:
        if args.command == 'prepare':
            result = prepare(args.baseline, args.receipt, args.environment, args.intent, args.output_dir)
            print('Prepared local native package: ' + str(result))
        else:
            result = verify(args.manifest, args.after_export, args.after_receipt)
            project = artifact_project(args.manifest)
            artifact_project(args.output, project, output=True)
            write_result(args.output, result)
            print(result['status'])
            return 0 if result['status'] == 'VERIFIED' else 1
        return 0
    except (ValueError, OSError, KeyError, TypeError, zipfile.BadZipFile, ET.ParseError) as error:
        print(getattr(error, 'code', 'MBE.ARTIFACT_INVALID') + ': ' + str(error))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
