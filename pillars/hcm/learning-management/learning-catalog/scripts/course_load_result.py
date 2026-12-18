"""Receipt-bound interpretation of complete Core status reads; no transport."""
from copy import deepcopy
from datetime import datetime, timezone
import re

from catalog_access import binding, fingerprint, validate_envelope, MAX_AGE
from course_parent_readback import timestamp, validate_load, MONITOR_PROVIDER
import course_submission as submission

SOURCE = 'course_load_result.observe'
STATUS = {'ORA_SUCCESS': 'Succeeded', 'ORA_IN_ERROR': 'Failed', 'ORA_IN_PROGRESS': 'In Progress',
          'ORA_WARNING': 'Warning'}
COUNTS = ('ObjectTotalCount', 'ObjectLoadedCount', 'ObjectErrorCount', 'FileLineTotalCount',
          'FileLineImportSuccessCount', 'FileLineImportErrorCount', 'LineLoadedCount', 'LineErrorCount',
          'LineHeldCount', 'LineUnprocessedCount', 'UnprocessedCount', 'SkippedCount', 'RollbackErrorCount',
          'ImportErrorCount', 'MsgCount')
STAGES = ('TransferStatus', 'ImportedStatus', 'LoadedStatus', 'PostProcessStatus')


def diagnostics(raw):
    """Preserve failure location/codes, never raw messages, keys or FileLine payloads."""
    details = []
    def add(source, rows):
        if not isinstance(rows, list):
            details.append({'section': source, 'status': 'unavailable'}); return
        for index, row in enumerate(rows):
            entry = {'section': source, 'index': index + 1, 'status': 'reported_error'}
            if isinstance(row, dict):
                text = ' '.join(str(row.get(k, '')) for k in ('Message', 'MessageText', 'MsgText', 'ErrorCode'))
                entry['codes'] = sorted(set(re.findall(r'\b(?:ORA-[0-9]{5}|(?:WLF|HRC|FND)-[0-9]{3,12})\b', text)))
                for key in ('LineNumber', 'FileLineNumber'):
                    try: entry[key] = integer(row[key])
                    except (ValueError, KeyError, TypeError): pass
            details.append(entry)
    add('dataSetErrors', raw.get('dataSetErrors'))
    add('nonFsmErrorLogErrors', raw.get('nonFsmErrorLogErrors'))
    logs = raw.get('nonFsmErrorLogs')
    if not isinstance(logs, list):
        details.append({'section': 'nonFsmErrorLogs', 'status': 'unavailable'})
    else:
        for log in logs:
            if not isinstance(log, dict):
                details.append({'section': 'nonFsmErrorLogs', 'status': 'unavailable'}); continue
            for name in ('failedLines', 'dataSetAllObjects'):
                add(name, log.get(name))
            for error in log.get('sectionErrors', []):
                name = error.get('section') if isinstance(error, dict) else None
                details.append({'section': name if name in ('failedLines', 'dataSetAllObjects') else 'diagnostic_read',
                                'status': 'unavailable'})
    return details


def integer(value):
    if type(value) is int and value >= 0:
        return value
    if isinstance(value, str) and value.isascii() and value.isdecimal() and (value == '0' or not value.startswith('0')):
        return int(value)
    raise ValueError('CRS-COUNTS: nonnegative integral counts required')


def postprocess_basis(request, record, evidence):
    """Use the original preapproval registration only; never renew its envelope.

    This is a verification dependency, not a mutation authorization. An absent
    status can be qualified only when that exact Course registration explicitly
    said post processing was disabled. Null alone is never a disabled flag.
    """
    if not isinstance(evidence, dict):
        return None
    row = evidence.get('registration', {})
    if (not validate_envelope(request, evidence, timestamp(record['validated_at']))
            or evidence.get('provider') != 'core.data-loader'
            or evidence.get('source') != 'load_business_object_schema'
            or not evidence.get('business_object_id')
            or str(row.get('BusinessObjectId')) != str(evidence['business_object_id'])
            or row.get('BusObjTopDiscriminator') != 'learningCourses'
            or row.get('RestTopResource') != 'learningCourses' or row.get('ObjectType') != 'ADF_REST'
            or 'PostProcessEnabled' not in row or row['PostProcessEnabled'] not in (None, False, 'N')
            or row.get('PostProcessEnabledMeaning') != 'No'):
        return None
    return {'source': 'course_load_result.postprocess_basis', 'submission_fingerprint': fingerprint(record),
            'registration_fingerprint': fingerprint(evidence), 'business_object_id': str(row['BusinessObjectId']),
            'checked_at': evidence['checked_at'], 'postprocess': 'not_applicable'}


def observe(request, record, raw, observed_at, *, reader_target, registration_evidence=None):
    receipt = submission.validate(request, record)
    if reader_target != {k: request[k] for k in ('host', 'environment', 'runbook_ref')}:
        raise ValueError('CRS-LOAD: status reader target differs')
    timestamp(observed_at)
    base = {'environment': request['environment'], 'requestId': receipt['RequestId'], 'contentId': receipt['ContentId'],
            'dataSetName': receipt['dataSetName'], 'provider': MONITOR_PROVIDER, 'observedAt': observed_at}
    if str(raw.get('RequestId')) != receipt['RequestId']:
        raise ValueError('CRS-LOAD: wrong request')
    rows = raw.get('dataSets')
    if rows == [] and raw.get('dataSetCount') == 0 and raw.get('queriedDataSetIds') == []:
        return {**base, 'providerExitCode': 0, 'status': 'Not available yet', 'total': None, 'loaded': None, 'failed': None}
    if not isinstance(rows, list) or len(rows) != 1 or raw.get('dataSetCount') != 1:
        raise ValueError('CRS-LOAD: one exact data set required')
    row = rows[0]
    if (str(row.get('DataSetRequestId')) != receipt['RequestId'] or row.get('UcmContentId') != receipt['ContentId']
            or row.get('DataSetName') != receipt['dataSetName']
            or list(map(str, raw.get('queriedDataSetIds', []))) != [str(row.get('DataSetId'))]):
        raise ValueError('CRS-LOAD: data set or diagnostics belongs to another receipt')
    if integer(row.get('DataSetId')) < 1:
        raise ValueError('CRS-LOAD: positive data set identifier required')
    names = ('dataSetErrors', 'nonFsmErrorLogs', 'nonFsmErrorLogErrors')
    complete = all(isinstance(raw.get(k), list) for k in names) and type(raw.get('errorCount')) is int
    clean = complete and all(not raw[k] for k in names) and type(raw.get('errorCount')) is int and raw['errorCount'] == 0
    proof = {'source': SOURCE, 'binding': binding(request), 'receipt': receipt,
             'data_set_id': str(row['DataSetId']),
             'diagnostics': diagnostics(raw),
             'diagnostics_complete': complete, 'diagnostics_clean': clean,
             'missing_fields': [k for k in (*COUNTS, *STAGES, 'SourceType', 'DataSetStatus') if k not in row],
             'postprocess_basis': postprocess_basis(request, record, registration_evidence),
             'data_set': {k: deepcopy(row.get(k)) for k in (*COUNTS, *STAGES, 'SourceType', 'DataSetStatus')}}
    return {**base, 'providerExitCode': 0 if clean else 1, 'status': STATUS.get(row.get('DataSetStatus'), 'Unknown'),
            'total': row.get('ObjectTotalCount'), 'loaded': row.get('ObjectLoadedCount'), 'failed': row.get('ObjectErrorCount'),
            'data_set_evidence': proof}


def validate(request, record, load, now=None):
    receipt = submission.validate(request, record)
    validate_load(request, receipt, load, record['accepted_at'])
    now = now or datetime.now(timezone.utc)
    if not 0 <= (now - timestamp(load['observedAt'])).total_seconds() <= MAX_AGE.total_seconds():
        raise ValueError('CRS-LOAD: stale observation')
    proof = load.get('data_set_evidence', {})
    if proof.get('source') != SOURCE or proof.get('binding') != binding(request) or proof.get('receipt') != receipt:
        raise ValueError('CRS-LOAD: complete attributed status evidence required')
    row = proof['data_set']
    if (any(load.get(k) != row.get(v) for k, v in (('total', 'ObjectTotalCount'), ('loaded', 'ObjectLoadedCount'), ('failed', 'ObjectErrorCount')))
            or load.get('status') != STATUS.get(row.get('DataSetStatus'), 'Unknown')):
        raise ValueError('CRS-LOAD: status summary differs from owner evidence')
    return proof


def completed(request, record, load, now=None):
    try:
        proof = validate(request, record, load, now)
        row = proof['data_set']
        count = record['expected_lines']
        objects = count if record['mode'] == 'association' else 1
        if record.get('batch_context'):
            count = record['batch_context']['expected_lines']
            objects = record['batch_context']['item_count']
        basis = proof.get('postprocess_basis') or {}
        optional = (basis.get('source') == 'course_load_result.postprocess_basis'
                    and basis.get('submission_fingerprint') == fingerprint(record)
                    and basis.get('postprocess') == 'not_applicable'
                    and re.fullmatch(r'[0-9a-f]{64}', str(basis.get('registration_fingerprint')))
                    and isinstance(basis.get('business_object_id'), str) and basis['business_object_id'].isdigit()
                    and timestamp(basis['checked_at']) <= timestamp(record['validated_at']))
        return (load['status'] == 'Succeeded' and proof['diagnostics_complete'] is True and proof['diagnostics_clean'] is True
                and not proof.get('missing_fields')
                and row['SourceType'] == 'ZIP_DAT_FILE' and all(row[k] == 'SUCCESS' for k in STAGES[:3])
                and (row['PostProcessStatus'] == 'SUCCESS' or row['PostProcessStatus'] is None and optional)
                and integer(row['ObjectTotalCount']) == integer(row['ObjectLoadedCount']) == objects
                and all(integer(row[k]) == count for k in ('FileLineTotalCount', 'FileLineImportSuccessCount', 'LineLoadedCount'))
                and all(integer(row[k]) == 0 for k in COUNTS if k not in ('ObjectTotalCount', 'ObjectLoadedCount',
                    'FileLineTotalCount', 'FileLineImportSuccessCount', 'LineLoadedCount')))
    except (ValueError, KeyError, TypeError):
        return False


def reconciliation_candidate(request, record, load, now=None):
    """A diagnosed partial create permits independent readback, never success/replay."""
    if not record.get('batch_context'):
        return False
    try:
        proof = validate(request, record, load, now)
        row = proof['data_set']
        return (load['status'] in ('Failed', 'Warning', 'Partially Succeeded')
                and proof['diagnostics_complete'] is True and not proof.get('missing_fields')
                and not any(d.get('status') == 'unavailable' for d in proof['diagnostics'])
                and all(integer(row[k]) >= 0 for k in COUNTS)
                and row['SourceType'] == 'ZIP_DAT_FILE' and row['TransferStatus'] == 'SUCCESS'
                and integer(row['ObjectTotalCount']) == record['batch_context']['item_count']
                and all(integer(row[k]) <= record['batch_context']['item_count'] for k in ('ObjectLoadedCount','ObjectErrorCount'))
                and integer(row['FileLineTotalCount']) == record['batch_context']['expected_lines'])
    except (ValueError, KeyError, TypeError):
        return False


def readable(request, record, load, now=None):
    return completed(request, record, load, now) or reconciliation_candidate(request, record, load, now)
