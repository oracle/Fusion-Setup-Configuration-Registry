#!/usr/bin/env python3
"""Prepare original create-only Source Applications FSM input; never call Fusion.

The invoking workflow supplies genuine exports and a complete, fresh business
snapshot. This offline check cannot authenticate their origin or grant approval.
"""
import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

TASK = 'PJF_MANAGE_SOURCE_PRODUCTS'
LOOKUP = 'PJF_PM_PRODUCT_CODE'
PARENT = 'FND_APP_STANDARD_LOOKUP.csv'
CHILD = 'ORA_FND_APP_STANDARD_LOOKUP_CODE.csv'
META = 'ASM_SETUP_CSV_METADATA.xml'
MEMBERS = (PARENT, CHILD, META)
PARENT_HEADER = ('LookupType', 'Meaning', 'Description', 'CreatedBy', 'CreationDate', 'LastUpdatedBy', 'LastUpdateDate', 'LastUpdateLogin', 'ModuleId', 'CustomizationLevel', 'RestAccessSecured', 'BossAppPackageName', 'BossAppPackageVersion', 'BossModuleName', 'BossIdentifier')
CHILD_HEADER = ('FND_APP_STANDARD_LOOKUP.LookupType', 'LookupCode', 'Meaning', 'Description', 'EnabledFlag', 'StartDateActive', 'EndDateActive', 'DisplaySequence', 'CreatedBy', 'CreationDate', 'LastUpdatedBy', 'LastUpdateDate', 'LastUpdateLogin', 'Tag')
FIELDS = ('Meaning', 'Description', 'EnabledFlag', 'StartDateActive', 'EndDateActive', 'DisplaySequence', 'Tag')
REQUEST_FIELDS = {'operation', 'records', 'integration_usage', 'approved_spaced_codes'}
MAX_SIZE = 20 * 1024 * 1024


class ContractError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise ContractError(message)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def one(node, path):
    found = node.findall(path)
    require(len(found) == 1 and found[0].text is not None, 'Missing or duplicate metadata: ' + path)
    return found[0].text


def inspect(blob, environment, template=False):
    require(len(blob) <= MAX_SIZE, 'Archive exceeds size limit')
    try:
        with zipfile.ZipFile(io.BytesIO(blob)) as z:
            entries = z.infolist()
            require(tuple(x.filename for x in entries) == MEMBERS, 'Wrong, duplicate, missing, reordered or unsafe ZIP members')
            require(sum(x.file_size for x in entries) <= MAX_SIZE, 'Expanded archive exceeds size limit')
            require(all(not x.flag_bits & 1 and not x.is_dir() and (x.external_attr >> 16) & 0o170000 != 0o120000 for x in entries), 'Encrypted/directory/symlink ZIP member')
            raw = {x.filename: z.read(x) for x in entries}
    except (zipfile.BadZipFile, RuntimeError) as exc:
        raise ContractError('Invalid ZIP') from exc
    require(b'<!DOCTYPE' not in raw[META].upper() and b'<!ENTITY' not in raw[META].upper(), 'Unsafe XML')
    root = ET.fromstring(raw[META])
    require(root.tag == 'MigrationProcessCSVMetadataVO', 'Wrong metadata root')
    processes = root.findall('./MigrationProcessCSVMetadataVORow')
    require(len(processes) == 1, 'Expected one process metadata row')
    p = processes[0]
    for key, value in [('ObjectShortName', TASK), ('ObjectType', 'TASK'), ('ProcessType', 'EXPORT'), ('ProcessStatus', 'COMPLETED'), ('CreatedByFlow', 'TASK_CSV_SERVICE')]:
        require(one(p, key) == value, 'Incorrect metadata ' + key)
    require(one(p, 'ProcessEnv').casefold() == environment.casefold(), 'Wrong export environment')
    scopes = p.findall('./MigrationProcessScopeValueCSVMetadata/MigrationProcessScopeValueCSVMetadataVORow')
    for key, value in [('lookupType', LOOKUP), ('mode', 'edit')]:
        matches = [x for x in scopes if one(x, 'ScopeValueBoAttributeId') == key]
        require(len(matches) == 1 and one(matches[0], 'BusinessObjectShortName') == PARENT[:-4] and one(matches[0], 'ScopeValueBoAttributeValue') == value and one(matches[0], 'ScopeValueBoAttributeValueCode') == value, 'Incorrect task scope ' + key)
    objects = p.findall('./MigrationProcessBusinessObjectCSVMetadata1/MigrationProcessBusinessObjectCSVMetadataVORow')
    require(len(objects) == 2, 'Expected parent and child business objects')
    for obj, name, columns in zip(objects, (PARENT[:-4], CHILD[:-4]), (PARENT_HEADER, CHILD_HEADER[1:])):
        require(one(obj, 'BusinessObjectShortName') == name and tuple(one(obj, 'XmlAttributeList').split(',')) == columns, 'Metadata business-object/header mismatch')
    tables = {}
    for name, header in [(PARENT, PARENT_HEADER), (CHILD, CHILD_HEADER)]:
        require(len(raw[name]) <= 10 * 1024 * 1024, 'CSV exceeds native 10MB limit')
        rows = list(csv.reader(io.StringIO(raw[name].decode('utf-8-sig'), newline=''), strict=True))
        require(bool(rows) and tuple(rows[0]) == header, 'Unexpected native CSV header')
        require(all(len(r) == len(header) for r in rows[1:]), 'Malformed native CSV row')
        require(not template or len(rows) == 1, 'Template contains business data')
        tables[name] = [dict(zip(header, r)) for r in rows[1:]]
    return {'raw': raw, 'tables': tables, 'release': one(p, 'ProcessRelease'), 'sha256': sha(blob)}


def date(value):
    require(isinstance(value, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', value), 'Date must be YYYY-MM-DD')
    dt.date.fromisoformat(value)
    return value


def normalize(request, *, default_enabled=True):
    require(isinstance(request, dict) and set(request) <= REQUEST_FIELDS, 'Unsupported request properties')
    require(request.get('operation') in ('create', 'validate'), 'Only create or validate is supported')
    records = request.get('records')
    require(isinstance(records, list) and bool(records), 'A nonempty records list is required')
    approvals = request.get('approved_spaced_codes', [])
    require(isinstance(approvals, list) and all(isinstance(code, str) for code in approvals), 'approved_spaced_codes must list exact user-approved codes')
    require(len(set(approvals)) == len(approvals), 'Duplicate spaced-code approval')
    requested_codes = {row['LookupCode'] for row in records if isinstance(row, dict) and isinstance(row.get('LookupCode'), str)}
    require(all(code in requested_codes and any(c.isspace() for c in code) for code in approvals), 'Spaced-code approval must match an exact spaced code in this request')
    if 'integration_usage' in request:
        usage = request['integration_usage']
        require(isinstance(usage, dict) and set(usage) == {'system', 'owner_agreement'} and all(isinstance(x, str) and x.strip() for x in usage.values()), 'Integration use requires system and exact code owner agreement')
    result, codes, meanings = [], set(), set()
    for row in records:
        require(isinstance(row, dict) and set(row) <= {'LookupCode', *FIELDS}, 'Unsupported record properties')
        code = row.get('LookupCode')
        require(isinstance(code, str) and bool(code.strip()) and len(code) <= 30, 'LookupCode must be nonblank text of at most 30 characters')
        require(not any(ord(c) < 32 or ord(c) == 127 for c in code), 'Control characters are unsupported in LookupCode')
        require(not any(c.isspace() for c in code) or code in approvals,
                'LookupCode ' + repr(code) + ' contains spaces. Strongly recommended: use underscores instead of spaces. '
                'Spaces may cause API access or update problems. DFF and Context Segment updates on spaced codes are unsupported by this skill. '
                'Ask the user to confirm an underscore-separated replacement; do not offer keeping spaces in the initial nudge. '
                'If the user explicitly insists on this exact spaced code, record that decision for supported operations; never change it silently.')
        require(code not in codes, 'Duplicate request LookupCode: ' + code)
        codes.add(code)
        for key, limit in [('Meaning', 80), ('Description', 240), ('Tag', 150)]:
            if key in row or key == 'Meaning':
                value = row.get(key)
                require(isinstance(value, str) and bool(value.strip()) and len(value) <= limit, key + ' must be nonblank text of at most ' + str(limit) + ' characters')
        require(row['Meaning'] not in meanings, 'Duplicate request Meaning')
        meanings.add(row['Meaning'])
        for value in row.values():
            require(not isinstance(value, str) or not any(ord(c) < 32 for c in value), 'Control characters are unsupported')
        normalized = dict(row)
        if default_enabled:
            normalized.setdefault('EnabledFlag', 'Y')
        if 'EnabledFlag' in normalized:
            require(normalized['EnabledFlag'] in ('Y', 'N'), 'EnabledFlag must be Y or N')
        for key in ('StartDateActive', 'EndDateActive'):
            if key in row:
                date(row[key])
        if 'StartDateActive' in row and 'EndDateActive' in row:
            require(row['EndDateActive'] >= row['StartDateActive'], 'EndDateActive precedes StartDateActive')
        if 'DisplaySequence' in row:
            require(type(row['DisplaySequence']) is int and 0 <= row['DisplaySequence'] <= 999999999999999999,
                    'Please provide a positive whole number for DisplaySequence, for example 10 or 20 (at most 18 digits). '
                    'Do not round a fraction or replace a negative value automatically. '
                    'Positive values are the skill recommendation; Oracle does not document a nonnegative-only rule.')
        result.append(normalized)
    return result


def subset_request(request, records):
    """Carry exact spaced-code decisions only for records retained in this phase."""
    result = dict(request, records=records)
    if 'approved_spaced_codes' in request:
        codes = {row['LookupCode'] for row in records}
        result['approved_spaced_codes'] = [code for code in request['approved_spaced_codes'] if code in codes]
    return result


def observed_value(field, value):
    if field in ('StartDateActive', 'EndDateActive') and value:
        text = str(value).replace('/', '-')
        return text[:10]
    if field == 'DisplaySequence' and value not in (None, ''):
        require(re.fullmatch(r'-?\d+', str(value)), 'Invalid observed DisplaySequence')
        return int(value)
    return value


def prepare(template_bytes, baseline_bytes, snapshot, request, environment):
    template = inspect(template_bytes, environment, template=True)
    baseline = inspect(baseline_bytes, environment)
    require(template['release'] == baseline['release'], 'Template/baseline release mismatch')
    require(isinstance(snapshot, dict) and snapshot.get('environment') == environment and snapshot.get('hasMore') is False, 'Complete target-bound business snapshot required')
    require(isinstance(snapshot.get('captured_at'), str) and isinstance(snapshot.get('items'), list), 'Snapshot needs capture time and items')
    captured = dt.datetime.fromisoformat(snapshot['captured_at'].replace('Z', '+00:00'))
    require(captured.tzinfo is not None and captured <= dt.datetime.now(dt.timezone.utc), 'Invalid snapshot capture time')
    parent = snapshot.get('parent')
    require(isinstance(parent, dict) and parent.get('LookupType') == LOOKUP and parent.get('CustomizationLevel') == 'E', 'Existing extensible parent required')
    parents = baseline['tables'][PARENT]
    require(len(parents) == 1 and parents[0]['LookupType'] == LOOKUP and parents[0]['CustomizationLevel'] == 'E', 'Baseline must contain exactly one existing extensible parent; do not manufacture it')
    for key in ('Meaning', 'Description', 'ModuleId', 'RestAccessSecured'):
        if key in parent:
            require((parent[key] or '') == parents[0][key], 'Parent baseline differs from business snapshot: ' + key)
    current, labels = {}, {}
    for row in snapshot['items']:
        require(isinstance(row, dict) and isinstance(row.get('LookupCode'), str) and isinstance(row.get('Meaning'), str), 'Malformed current code')
        require(row['LookupCode'] not in current, 'Duplicate current identity')
        current[row['LookupCode']] = row
        labels.setdefault(row['Meaning'], set()).add(row['LookupCode'])
    seen = set()
    for row in baseline['tables'][CHILD]:
        code = row['LookupCode']
        require(row[CHILD_HEADER[0]] == LOOKUP and code not in seen and code in current, 'Baseline child identity mismatch')
        seen.add(code)
        require(all(observed_value(f, row[f]) == observed_value(f, current[code].get(f)) or row[f] == '' and current[code].get(f) is None for f in FIELDS), 'Native baseline differs from complete business snapshot')
    records = normalize(request, default_enabled=False)
    changes, outcomes = [], []
    for row in records:
        code = row['LookupCode']
        require(not labels.get(row['Meaning'], set()) - {code}, 'Meaning belongs to another current code')
        if code in current:
            require(all(f in current[code] and observed_value(f, current[code][f]) == v for f, v in row.items()), 'Existing code conflicts; create cannot update: ' + code)
            outcomes.append({'LookupCode': code, 'status': 'ALREADY_CONFIGURED'})
            continue
        row.setdefault('EnabledFlag', 'Y')
        changes.append(row)
        outcomes.append({'LookupCode': code, 'status': 'PROPOSED_CREATE', 'defaulted': ['EnabledFlag'] if 'EnabledFlag' not in request['records'][len(outcomes)] else [], 'omitted': [f for f in FIELDS if f not in row]})
    summary = {'task_code': TASK, 'environment': environment, 'operation': request['operation'], 'status': 'ALREADY_CONFIGURED' if not changes else 'VALIDATED_FOR_PREVIEW' if request['operation'] == 'validate' else 'PREPARED_FOR_LOADER', 'outcomes': outcomes, 'template_sha256': sha(template_bytes), 'baseline_sha256': sha(baseline_bytes), 'business_snapshot_sha256': sha(json.dumps(snapshot, sort_keys=True).encode()), 'release': template['release'], 'import_verified': False}
    if not changes or request['operation'] == 'validate':
        return None, summary
    text = io.StringIO(newline='')
    writer = csv.writer(text, lineterminator='\r\n')
    writer.writerow(CHILD_HEADER)
    for row in changes:
        cells = {k: '' for k in CHILD_HEADER}
        cells.update(row)
        cells[CHILD_HEADER[0]] = LOOKUP
        for key in ('StartDateActive', 'EndDateActive'):
            cells[key] = cells[key].replace('-', '/')
        writer.writerow([cells[k] for k in CHILD_HEADER])
    raw = {PARENT: baseline['raw'][PARENT], CHILD: text.getvalue().encode('utf-8'), META: template['raw'][META]}
    require(len(raw[CHILD]) <= 10 * 1024 * 1024, 'Prepared CSV exceeds native 10MB limit')
    output = io.BytesIO()
    with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as z:
        for name in MEMBERS:
            z.writestr(name, raw[name])
    summary['original_input_sha256'] = sha(output.getvalue())
    return output.getvalue(), summary


def project_path(value, project, areas, new=False):
    root = Path(__file__).resolve().parents[6]
    require(project not in ('_template', '.', '..') and re.fullmatch(r'[a-z0-9][a-z0-9_-]*', project), 'Unsafe project ID')
    base = root / 'project' / project
    path = Path(value).absolute()
    require(not any(p.is_symlink() for p in (path, *path.parents)), 'Symlink paths are unsupported')
    path = path.resolve()
    require(any(path.is_relative_to(base / area) for area in areas) if hasattr(path, 'is_relative_to') else any(base / area in path.parents for area in areas), 'Path must be in the selected project area')
    require(not new or not path.exists(), 'Refuse to overwrite existing output')
    return path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for key in ('template', 'baseline', 'snapshot', 'request', 'environment', 'project-id', 'output', 'receipt'):
        parser.add_argument('--' + key, required=True)
    parser.add_argument('--dry-run', action='store_true', help='Validate and report proposed rows; write no files')
    args = parser.parse_args()
    try:
        inputs = {k: project_path(getattr(args, k), args.project_id, {'exports'} if k in ('template', 'baseline') else {'artifacts', 'baselines'}) for k in ('template', 'baseline', 'snapshot', 'request')}
        output = project_path(args.output, args.project_id, {'artifacts'}, new=True)
        receipt = project_path(args.receipt, args.project_id, {'artifacts'}, new=True)
        require(output != receipt, 'Output and receipt must differ')
        blob, summary = prepare(inputs['template'].read_bytes(), inputs['baseline'].read_bytes(), json.loads(inputs['snapshot'].read_text()), json.loads(inputs['request'].read_text()), args.environment)
        if args.dry_run:
            print(json.dumps(dict(summary, dry_run=True, files_written=0), indent=2))
            return 0
        output.parent.mkdir(parents=True, exist_ok=True)
        receipt.parent.mkdir(parents=True, exist_ok=True)
        if blob is not None:
            with output.open('xb') as stream:
                stream.write(blob)
        try:
            with receipt.open('x') as stream:
                json.dump(summary, stream, indent=2)
                stream.write('\n')
        except OSError as exc:
            raise ContractError('artifact_persistence: original input may exist; reconcile it without resubmitting') from exc
        print(json.dumps({'status': summary['status'], 'output': str(output) if blob is not None else None, 'receipt': str(receipt)}))
        return 0
    except (ValueError, OSError, UnicodeError, csv.Error, ET.ParseError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
