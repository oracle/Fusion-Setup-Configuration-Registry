"""Local Service Types native FSM inspection and original-input preparation.

This module does not call Fusion or attest that an import will succeed.
"""
import csv
import datetime as dt
from decimal import Decimal, ROUND_FLOOR
import hashlib
import io
import re
import zipfile
import xml.etree.ElementTree as ET

PARENT = 'FND_APP_STANDARD_LOOKUP.csv'
CHILD = 'ORA_FND_APP_STANDARD_LOOKUP_CODE.csv'
META = 'ASM_SETUP_CSV_METADATA.xml'
MEMBERS = (PARENT, CHILD, META)
PARENT_HEADER = ('LookupType', 'Meaning', 'Description', 'CreatedBy', 'CreationDate', 'LastUpdatedBy', 'LastUpdateDate', 'LastUpdateLogin', 'ModuleId', 'CustomizationLevel', 'RestAccessSecured', 'BossAppPackageName', 'BossAppPackageVersion', 'BossModuleName', 'BossIdentifier')
CHILD_HEADER = ('FND_APP_STANDARD_LOOKUP.LookupType', 'LookupCode', 'Meaning', 'Description', 'EnabledFlag', 'StartDateActive', 'EndDateActive', 'DisplaySequence', 'CreatedBy', 'CreationDate', 'LastUpdatedBy', 'LastUpdateDate', 'LastUpdateLogin', 'Tag')
FIELDS = ('Meaning', 'Description', 'EnabledFlag', 'StartDateActive', 'EndDateActive', 'DisplaySequence', 'Tag')
LIMIT = 20 * 1024 * 1024
MAX_EXPORT_AGE = dt.timedelta(hours=24)
LONG_MIN, LONG_MAX = -(2**63), 2**63 - 1

class ContractError(ValueError):
    pass

def require(condition, message):
    if not condition:
        raise ContractError(message)

def digest(data):
    return hashlib.sha256(data).hexdigest()

def _one(node, path):
    found = node.findall(path)
    require(len(found) == 1 and found[0].text is not None, 'Missing or duplicate XML field: ' + path)
    return found[0].text

def inspect(blob, environment, *, template=False):
    require(isinstance(blob, bytes) and len(blob) <= LIMIT, 'Archive exceeds limit')
    try:
        with zipfile.ZipFile(io.BytesIO(blob)) as archive:
            entries = archive.infolist()
            require(tuple(x.filename for x in entries) == MEMBERS, 'Unexpected, duplicate, reordered or unsafe members')
            require(all(not x.is_dir() and not x.flag_bits & 1 and x.file_size <= LIMIT and (not x.file_size or x.compress_size and x.file_size / x.compress_size <= 1000) for x in entries), 'Unsafe ZIP member')
            require(sum(x.file_size for x in entries) <= LIMIT, 'Expanded archive exceeds limit')
            raw = {x.filename: archive.read(x) for x in entries}
    except (zipfile.BadZipFile, OSError, RuntimeError) as exc:
        raise ContractError('Invalid ZIP') from exc
    require(b'<!DOCTYPE' not in raw[META].upper() and b'<!ENTITY' not in raw[META].upper(), 'Unsafe XML')
    try:
        root = ET.fromstring(raw[META])
    except ET.ParseError as exc:
        raise ContractError('Invalid metadata XML') from exc
    rows = root.findall('./MigrationProcessCSVMetadataVORow')
    require(len(rows) == 1, 'Expected exactly one process metadata row')
    process = rows[0]
    for key, value in (('ObjectShortName','PJF_MANAGE_SERVICE_TYPES'), ('ObjectType','TASK'), ('CreatedByFlow','TASK_CSV_SERVICE'), ('ProcessType','EXPORT'), ('ProcessStatus','COMPLETED'), ('ProcessEnv',environment)):
        require(_one(process, key) == value, 'Incorrect metadata ' + key)
    request = _one(process, 'ESSRequestId')
    require(request.isdecimal() and int(request) > 0, 'Invalid export request ID')
    objects = process.findall('./MigrationProcessBusinessObjectCSVMetadata1/MigrationProcessBusinessObjectCSVMetadataVORow')
    require(len(objects) == 2, 'Expected exactly two metadata business objects')
    types = (('string','string','string','string','dateTime','string','dateTime','string','string','string','string','string','string','string','string'), ('string','string','string','string','date','date','long','string','dateTime','string','dateTime','string','string'))
    paths = ('/StandardLookupType1VO/StandardLookupType1VORow', '/StandardLookupType1VO/StandardLookupType1VORow/Lookup1VO/Lookup1VORow')
    for obj, name, header, type_list, path in zip(objects, (PARENT[:-4], CHILD[:-4]), (PARENT_HEADER, CHILD_HEADER[1:]), types, paths):
        require(_one(obj, 'BusinessObjectShortName') == name and tuple(_one(obj, 'XmlAttributeList').split(',')) == header and tuple(_one(obj, 'XmlAttributeTypeList').split(',')) == type_list and _one(obj, 'XmlNodePath') == path, 'Metadata BO, columns, types or node path mismatch')
    batches = process.findall('./MigrationProcessBatchCSVMetadata/MigrationProcessBatchCSVMetadataVORow')
    require(len(batches) == 1 and _one(batches[0], 'ServiceName') == 'oracle.apps.fnd.applcore.lookups.webservice.LookupWS', 'Unexpected native service')
    migration = process.findall('./MigrationProcessMigrationObjectCSVMetadata/MigrationProcessMigrationObjectCSVMetadataVORow')
    require(len(migration) == 1 and _one(migration[0], 'BusinessObjectShortName') == PARENT[:-4] and _one(migration[0], 'MigrateFlag') == 'Y' and _one(migration[0], 'IncludeExternalDataFlag') == 'Y', 'Unexpected migration flags')
    scopes = process.findall('./MigrationProcessScopeValueCSVMetadata/MigrationProcessScopeValueCSVMetadataVORow')
    pairs = [(_one(x, 'BusinessObjectShortName'), _one(x, 'ScopeValueBoAttributeId'), _one(x, 'ScopeValueBoAttributeValue'), _one(x, 'ScopeValueBoAttributeValueCode')) for x in scopes]
    require(sorted(pairs) == sorted([('FND_APP_STANDARD_LOOKUP','mode','edit','edit'), ('FND_APP_STANDARD_LOOKUP','lookupType','PJF_SERVICE_TYPE','PJF_SERVICE_TYPE')]), 'Incorrect task scope')
    tables = {}
    for name, header in ((PARENT, PARENT_HEADER), (CHILD, CHILD_HEADER)):
        try:
            text = raw[name].decode('utf-8-sig')
            parsed = list(csv.reader(io.StringIO(text, newline=''), strict=True))
        except (UnicodeError, csv.Error) as exc:
            raise ContractError('Invalid CSV') from exc
        require(parsed and tuple(parsed[0]) == header and all(len(row) == len(header) for row in parsed[1:]), 'CSV headers or row widths differ')
        tables[name] = parsed[1:]
    if template:
        require(not tables[PARENT] and not tables[CHILD], 'Template must be empty')
    else:
        require(len(tables[PARENT]) == 1 and tables[PARENT][0][0] == 'PJF_SERVICE_TYPE', 'Expected fixed parent row')
        keys = [row[1] for row in tables[CHILD]]
        require(all(row[0] == 'PJF_SERVICE_TYPE' and row[1] for row in tables[CHILD]) and len(keys) == len(set(keys)), 'Foreign or duplicate child rows')
    try:
        ended = dt.datetime.strptime(_one(process, 'ProcessEndDate'), '%Y-%m-%d %H:%M:%S.%f').replace(tzinfo=dt.timezone.utc)
        export_started = dt.datetime.strptime(_one(process, 'ProcessStartDate'), '%Y-%m-%d %H:%M:%S.%f').replace(tzinfo=dt.timezone.utc)
    except ValueError as exc:
        raise ContractError('Invalid export end timestamp') from exc
    require(export_started <= ended, 'Invalid export timestamp order')
    return {'raw':raw, 'tables':tables, 'request':request, 'release':_one(process, 'ProcessRelease'), 'started':export_started, 'ended':ended, 'sha256':digest(blob)}

def timestamp(value):
    try:
        parsed = dt.datetime.fromisoformat(value.replace('Z', '+00:00'))
        require(parsed.tzinfo is not None, 'Timestamp needs an explicit timezone')
        return parsed.astimezone(dt.timezone.utc)
    except (ValueError, AttributeError) as exc:
        raise ContractError('Invalid timestamp') from exc

def capture_receipt(archive, log, *, environment, project, run, run_started_at, process_id, filename, template, now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    started = timestamp(run_started_at)
    require(all(isinstance(x, str) and x.strip() for x in (environment, project, run)), 'Missing target, project or run')
    require(isinstance(process_id, str) and process_id.isdecimal() and int(process_id) > 0, 'Invalid outer process ID')
    require(re.search(r'_' + re.escape(process_id) + r'\.zip$', filename, re.I) is not None, 'Archive filename does not bind outer process ID')
    package = inspect(archive, environment, template=template)
    verify_log(log, package, environment)
    require(started <= package['started'] <= package['ended'] <= now and now - package['ended'] <= MAX_EXPORT_AGE, 'Export is outside run or 24-hour freshness window')
    return {'schema':'fscr.service-types.export-receipt.v1', 'environment':environment, 'project':project, 'run':run, 'run_started_at':started.isoformat(), 'captured_at':now.isoformat(), 'export_ended_at':package['ended'].isoformat(), 'outer_process_id':process_id, 'ess_request_id':package['request'], 'release':package['release'], 'archive_sha256':digest(archive), 'log_sha256':digest(log), 'kind':'template' if template else 'baseline'}

def verify_receipt(receipt, archive, log, *, environment, project, run, run_started_at, filename, template, now=None):
    require(isinstance(receipt, dict), 'Invalid export receipt')
    now = now or dt.datetime.now(dt.timezone.utc)
    expected = capture_receipt(archive, log, environment=environment, project=project, run=run, run_started_at=run_started_at, process_id=receipt.get('outer_process_id'), filename=filename, template=template, now=now)
    require(set(receipt) == set(expected), 'Invalid receipt fields')
    require(all(receipt[k] == v for k,v in expected.items() if k != 'captured_at'), 'Receipt or original evidence mismatch')
    captured = timestamp(receipt['captured_at'])
    require(timestamp(run_started_at) <= captured <= now and captured >= timestamp(receipt['export_ended_at']), 'Receipt capture time outside run')
    return inspect(archive, environment, template=template)

def verify_log(log, package, environment):
    """Check a real completed export log against metadata; caller supplies original log bytes."""
    text = log.decode('utf-8', errors='strict').replace('\\r\\n', '\n').replace('\\/', '/')
    request = re.escape(package['request'])
    compact = re.sub(r'(?<=\d),(?=\d)', '', text)
    require(re.search(r'Request ID:\s*' + request + r'\.\s*Status:\s*Completed successfully', compact, re.I) is not None, 'Missing matching completed export log')
    require('environment ' + environment in compact and package['release'] in compact and re.search(r'Total Objects Failed:\s*0\b', compact) and re.search(r'Total Objects with Warnings:\s*0\b', compact), 'Log environment, release or outcome mismatch')

def _value(field, value):
    if field == 'DisplaySequence':
        require(type(value) is int and -(2**63) <= value < 2**63, 'DisplaySequence must be a native long integer')
        return str(value)
    require(isinstance(value, str), field + ' must be text')
    require(not any(ord(c) < 32 for c in value), 'Control characters are unsupported')
    require(not value.lstrip().startswith(('=', '+', '-', '@', '\t', '\r')), 'Formula-like values are unsupported')
    limits = {'LookupCode':30, 'Meaning':80, 'Description':240, 'Tag':150}
    if field in limits:
        require(len(value) <= limits[field] and (field not in ('LookupCode','Meaning') or bool(value.strip())), 'Invalid ' + field + ' length or blank value')
    if field == 'LookupCode':
        require(not any(c.isspace() for c in value), 'LookupCode cannot contain whitespace')
    if field == 'EnabledFlag':
        require(value in ('Y','N'), 'EnabledFlag must be Y or N')
    if field in ('StartDateActive','EndDateActive') and value:
        require(re.fullmatch(r'\d{4}-\d{2}-\d{2}', value) is not None, 'Business dates require YYYY-MM-DD')
        try: dt.datetime.strptime(value, '%Y-%m-%d')
        except ValueError as exc: raise ContractError('Invalid calendar date') from exc
        return value.replace('-', '/')
    return value

def unused_whole_numbers(value, occupied):
    """Return two nearby unused native integers; never select one for the user."""
    require(type(value) is float, 'DisplaySequence must be a number for whole-number clarification')
    decimal = Decimal(str(value))
    require(decimal.is_finite() and LONG_MIN <= decimal <= LONG_MAX, 'DisplaySequence outside native long range')
    require(all(type(number) is int and LONG_MIN <= number <= LONG_MAX for number in occupied), 'Invalid occupied sequence state')
    lower = int(decimal.to_integral_value(rounding=ROUND_FLOOR))
    upper = lower + 1
    choices = []
    while len(choices) < 2:
        require(lower >= LONG_MIN or upper <= LONG_MAX, 'No available native whole-number suggestion')
        if upper <= LONG_MAX and (lower < LONG_MIN or Decimal(upper) - decimal <= decimal - Decimal(lower)):
            candidate = upper; upper += 1
        else:
            candidate = lower; lower -= 1
        if candidate not in occupied:
            choices.append(candidate)
    return choices

def suggest_sequences(baseline, request):
    """Clarification only: propose unused integers without preparing or changing data.

    The caller must obtain the user's explicit selection, recheck fresh state,
    and submit a separate integer-valued business request through normal gates.
    A suggestion receipt is neither confirmation nor execution approval.
    """
    require(isinstance(request, dict) and set(request) == {'operation', 'records'}, 'Expected operation and records')
    require(request['operation'] in ('create', 'update'), 'Sequence clarification requires create or update')
    require(isinstance(request['records'], list) and request['records'], 'Records required')
    occupied = set()
    current = {row[1]: row for row in baseline['tables'][CHILD]}
    for row in current.values():
        value = row[CHILD_HEADER.index('DisplaySequence')]
        if value != '':
            require(re.fullmatch(r'[+-]?\d+', value) is not None, 'Cannot establish occupied whole-number sequences')
            number = int(value)
            require(LONG_MIN <= number <= LONG_MAX, 'Existing sequence outside native long range')
            occupied.add(number)
    pending, seen, meanings = [], set(), {code: row[2] for code, row in current.items()}
    for item in request['records']:
        require(isinstance(item, dict) and set(item) <= {'LookupCode', *FIELDS, 'expected_current'}, 'Unknown input field')
        code = _value('LookupCode', item.get('LookupCode'))
        require(code not in seen, 'Duplicate request code'); seen.add(code)
        supplied = {key: _value(key, value) for key, value in item.items() if key in FIELDS and key != 'DisplaySequence'}
        old = current.get(code)
        if request['operation'] == 'create':
            require('Meaning' in supplied and 'expected_current' not in item, 'Create requires Meaning and no guard')
            supplied.setdefault('EnabledFlag', 'Y')
            if old is not None:
                require(all(old[CHILD_HEADER.index(key)] == value for key, value in supplied.items()), 'Existing code conflicts; no upsert')
                if 'DisplaySequence' in item:
                    require(old[7] == _value('DisplaySequence', item['DisplaySequence']), 'Existing code conflicts; no upsert')
        else:
            guards = item.get('expected_current')
            require(old is not None and isinstance(guards, dict) and guards, 'Update requires existing code and guards')
            require(set(guards) <= set(FIELDS) and all(old[CHILD_HEADER.index(key)] == _value(key, value) for key, value in guards.items()), 'Update guard mismatch')
        start = supplied.get('StartDateActive', old[5] if old else '')
        end = supplied.get('EndDateActive', old[6] if old else '')
        require(not start or not end or start <= end, 'End date precedes start date')
        meanings[code] = supplied.get('Meaning', old[2] if old else '')
        if 'DisplaySequence' not in item:
            continue
        value = item['DisplaySequence']
        if type(value) is int:
            occupied.add(int(_value('DisplaySequence', value)))
        else:
            require(type(value) is float, 'DisplaySequence must be a number for whole-number clarification')
            decimal = Decimal(str(value))
            require(decimal.is_finite() and LONG_MIN <= decimal <= LONG_MAX, 'DisplaySequence outside native long range')
            pending.append((code, value))
    for code in seen:
        require(not any(other != code and meaning == meanings[code] for other, meaning in meanings.items()), 'Meaning conflicts with another code')
    suggestions = []
    for code, original in pending:
        choices = unused_whole_numbers(original, occupied)
        occupied.update(choices)  # Alternatives across all rows never overlap.
        suggestions.append({'LookupCode': code, 'requested_value': original, 'suggested_whole_numbers': choices})
    return {'status': 'needs_confirmation' if suggestions else 'not_required',
            'baseline_sha256': baseline['sha256'], 'suggestions': suggestions,
            'message': 'Ask the user to choose or explicitly confirm a whole number for each code. No value has been changed and no ZIP has been prepared.'}

def apply_sequence_choices(baseline, request, choices):
    """Validate explicit business selections against current state, not consent.

    Only call after an actual user confirms the selected values. Generic load
    approval does not supply this mapping. The returned business request still
    needs normal validation, immutable preview and execution approval.
    """
    proposal = suggest_sequences(baseline, request)
    required = {row['LookupCode'] for row in proposal['suggestions']}
    require(required and isinstance(choices, dict) and set(choices) == required, 'Explicit whole-number choices required for every proposed code')
    occupied = {int(row[7]) for row in baseline['tables'][CHILD] if row[7] != ''}
    occupied.update(item['DisplaySequence'] for item in request['records'] if type(item.get('DisplaySequence')) is int)
    corrected = {'operation': request['operation'], 'records': [dict(item) for item in request['records']]}
    for item in corrected['records']:
        code = item['LookupCode']
        if code in required:
            value = choices[code]
            _value('DisplaySequence', value)
            require(value not in occupied, 'Selected sequence is now occupied; obtain a new user-confirmed choice')
            occupied.add(value)
            item['DisplaySequence'] = value
    return corrected

def prepare(template, baseline, request):
    require(isinstance(request, dict) and set(request) == {'operation','records'}, 'Expected operation and records')
    operation = request['operation']
    require(operation in ('create','update','review') and isinstance(request['records'], list) and request['records'], 'Invalid operation or records')
    current = {r[1]:r for r in baseline['tables'][CHILD]}
    selected, seen, outcomes = [], set(), []
    for item in request['records']:
        require(isinstance(item, dict) and set(item) <= {'LookupCode', *FIELDS, 'expected_current'}, 'Unknown input field')
        require('LookupCode' in item, 'LookupCode required')
        code = _value('LookupCode', item['LookupCode'])
        require(code not in seen, 'Duplicate request code'); seen.add(code)
        supplied = {k:_value(k,v) for k,v in item.items() if k in FIELDS}
        mappings = [{'field':k, 'source':'requested', 'business_value':item[k], 'native_value':supplied[k]} for k in ('StartDateActive','EndDateActive') if k in supplied and item[k]]
        old = current.get(code)
        if operation == 'review':
            require(set(item) == {'LookupCode'}, 'Review accepts LookupCode only')
            outcomes.append({'LookupCode':code, 'status':'found' if old else 'absent'}); continue
        if operation == 'create':
            require('Meaning' in supplied and 'expected_current' not in item, 'Create requires Meaning and no guard')
            supplied.setdefault('EnabledFlag','Y')
            if old is not None:
                require(all(old[CHILD_HEADER.index(k)] == v for k,v in supplied.items()), 'Existing code conflicts; no upsert')
                field_mapping = {k:{'source':'supplied' if k in item else ('default' if k == 'EnabledFlag' else 'omitted'), 'business_value':item.get(k), 'native_value':old[CHILD_HEADER.index(k)]} for k in FIELDS}
                outcomes.append({'LookupCode':code, 'status':'no-op', 'date_mappings':mappings, 'field_mapping':field_mapping}); continue
            row = [''] * len(CHILD_HEADER); row[0], row[1] = 'PJF_SERVICE_TYPE', code
        else:
            require(old is not None and supplied and isinstance(item.get('expected_current'), dict) and item['expected_current'], 'Update requires existing code, fields and guards')
            guards = item['expected_current']
            require(set(guards) <= set(FIELDS) and all(old[CHILD_HEADER.index(k)] == _value(k,v) for k,v in guards.items()), 'Update guard mismatch')
            mappings.extend({'field':k, 'source':'expected_current', 'business_value':guards[k], 'native_value':_value(k,guards[k])} for k in ('StartDateActive','EndDateActive') if k in guards and guards[k])
            row = old.copy()
        for field, value in supplied.items(): row[CHILD_HEADER.index(field)] = value
        start, end = row[5], row[6]
        require(not start or not end or start <= end, 'End date precedes start date')
        field_mapping = {k:{'source':'supplied' if k in item else ('default' if operation == 'create' and k == 'EnabledFlag' else ('preserved' if operation == 'update' else 'omitted')), 'business_value':item.get(k), 'native_value':row[CHILD_HEADER.index(k)], **({'before':old[CHILD_HEADER.index(k)]} if operation == 'update' else {})} for k in FIELDS}
        unchanged = operation == 'update' and row == old
        if not unchanged: selected.append(row)
        outcomes.append({'LookupCode':code, 'status':'no-op' if unchanged else 'prepared', 'date_mappings':mappings, 'field_mapping':field_mapping})
    if operation != 'review':
        final_rows = dict(current)
        final_rows.update({row[1]:row for row in selected})
        for code in seen:
            meaning = final_rows[code][CHILD_HEADER.index('Meaning')]
            require(not any(other != code and row[CHILD_HEADER.index('Meaning')] == meaning for other,row in final_rows.items()), 'Meaning conflicts with another code')
    if not selected: return None, outcomes
    def serialize(header, rows, original):
        text = io.StringIO(newline=''); writer = csv.writer(text, quoting=csv.QUOTE_ALL, lineterminator='\n')
        writer.writerow(header); writer.writerows(rows)
        return (b'\xef\xbb\xbf' if original.startswith(b'\xef\xbb\xbf') else b'') + text.getvalue().encode('utf-8')
    out = io.BytesIO()
    with zipfile.ZipFile(out, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr(PARENT, serialize(PARENT_HEADER, baseline['tables'][PARENT], template['raw'][PARENT]))
        archive.writestr(CHILD, serialize(CHILD_HEADER, selected, template['raw'][CHILD]))
        archive.writestr(META, template['raw'][META])
    return out.getvalue(), outcomes
