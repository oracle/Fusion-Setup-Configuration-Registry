"""SPL interpretation of complete Core data-load status reads; no transport."""
from copy import deepcopy
from datetime import datetime, timezone
import json

from catalog_access import MAX_AGE, binding, fingerprint, validate_envelope
from course_parent_readback import timestamp, validate_load, succeeded as single_succeeded, MONITOR_PROVIDER

PROVIDER = MONITOR_PROVIDER
SOURCE = 'self_paced_load_result.observe'
STATUS = {'ORA_SUCCESS': 'Succeeded', 'ORA_IN_ERROR': 'Failed', 'ORA_IN_PROGRESS': 'In Progress',
          'ORA_WARNING': 'Warning'}
FIELDS = ('SourceType', 'TransferStatus', 'ImportedStatus', 'LoadedStatus', 'PostProcessStatus',
          'DataSetStatus', 'ObjectTotalCount', 'ObjectLoadedCount', 'ObjectErrorCount',
          'FileLineTotalCount', 'FileLineImportSuccessCount', 'FileLineImportErrorCount',
          'LineLoadedCount', 'LineErrorCount', 'LineHeldCount', 'LineUnprocessedCount',
          'UnprocessedCount', 'SkippedCount', 'RollbackErrorCount', 'ImportErrorCount', 'MsgCount')


def server_failures(request, raw):
    """Keep bounded HTTP codes from Core error rows, never remote message bodies."""
    number = request.get('inputs', {}).get('learningItemNumber')
    findings = []
    sections = [('dataSetErrors', raw.get('dataSetErrors', []))]
    logs = raw.get('nonFsmErrorLogs', [])
    for log in logs if isinstance(logs, list) else []:
        if isinstance(log, dict):
            sections.extend((name, log.get(name, [])) for name in ('failedLines', 'dataSetAllObjects'))
    for section, rows in sections:
        for index, row in enumerate(rows if isinstance(rows, list) else [], 1):
            if not isinstance(row, dict):
                continue
            key = row.get('UIUserKey')
            if number is not None and key not in (None, number):
                continue
            for field in ('Message', 'MessageText', 'MsgText'):
                message = row.get(field)
                if not isinstance(message, str) or len(message) > 16384:
                    continue
                text = message.partition('Message details:')[2].lstrip() if 'Message details:' in message else message.lstrip()
                try:
                    detail, _ = json.JSONDecoder().raw_decode(text)
                    code = detail.get('status') if isinstance(detail, dict) else None
                    if type(code) not in (str, int) or str(code) not in {str(i) for i in range(500, 600)}:
                        continue
                except (ValueError, TypeError, RecursionError):
                    continue
                findings.append({'section': section, 'index': index, 'http_status': int(code),
                                 'scope': 'item' if number is not None and key == number else 'batch'})
                break
    return findings


def integer(value):
    if type(value) is int and value >= 0:
        return value
    if isinstance(value, str) and value.isascii() and value.isdecimal() and (value == '0' or not value.startswith('0')):
        return int(value)
    raise ValueError('SPL-COUNTS: nonnegative integral counts required')


def succeeded(load, submission=None):
    """Preserve aggregate counts; never turn a batch count into a single-item count."""
    if not submission or submission.get('batch_context') is None:
        return single_succeeded(load)
    try:
        count = submission['batch_context']['item_count']
        return (type(count) is int and count > 0 and load.get('status') == 'Succeeded'
                and type(load.get('providerExitCode')) is int and load['providerExitCode'] == 0
                and tuple(integer(load.get(k)) for k in ('total','loaded','failed')) == (count,count,0))
    except (KeyError, ValueError, TypeError):
        return False


def reconciliation_candidate(request, receipt, load, accepted_at, now=None, *, submission=None):
    """Read individual outcomes after terminal partial batches; never certify a row."""
    try:
        if submission is None or submission.get('batch_context') is None:
            return warning_candidate(request, receipt, load, accepted_at, now)
        from self_paced_load_session import validate_record
        if validate_record(request, submission) != receipt:
            return False
        batch=submission['batch_context']; proof=validate_observation(request,receipt,load,accepted_at,now)
        row=proof['data_set']; count=batch['item_count']
        return (load.get('status') in ('Warning','Failed')
                and row.get('SourceType')=='ZIP_DAT_FILE'
                and proof.get('diagnostics_complete') is True and row.get('TransferStatus')=='SUCCESS'
                and 0 < integer(load.get('total')) <= count
                and all(integer(load.get(k)) <= count for k in ('loaded','failed')))
    except (ValueError, KeyError, TypeError):
        return False


def postprocess_basis(request, record, evidence):
    """Qualify an optional loader stage from its original preapproval registration."""
    from self_paced_load_session import validate_record
    try:
        validate_record(request, record)
        row = evidence['registration']
        if (not validate_envelope(request, evidence, timestamp(record['validated_at']))
                or evidence.get('provider') != 'core.data-loader'
                or evidence.get('source') != 'load_business_object_schema'
                or fingerprint(evidence) != record.get('loader_registration_fingerprint')
                or not str(evidence.get('business_object_id', '')).isdecimal()
                or str(row.get('BusinessObjectId')) != str(evidence['business_object_id'])
                or any(row.get(k) != 'learningSelfPacedItems' for k in
                       ('BusObjFileDiscriminator', 'BusObjTopDiscriminator', 'RestTopResource'))
                or row.get('ObjectType') != 'ADF_REST'
                or 'PostProcessEnabled' not in row or row['PostProcessEnabled'] not in (None, False, 'N')
                or row.get('PostProcessEnabledMeaning') != 'No'):
            return None
        return {'source': 'self_paced_load_result.postprocess_basis',
                'submission_fingerprint': fingerprint(record),
                'registration_fingerprint': fingerprint(evidence),
                'business_object_id': str(row['BusinessObjectId']),
                'checked_at': evidence['checked_at'], 'postprocess': 'not_applicable'}
    except (ValueError, KeyError, TypeError, AttributeError):
        return None


def observe(request, receipt, raw, observed_at, *, reader_target, submission=None, registration_evidence=None):
    """Call only on get_data_load_info output from the selected Core reader.

    Persist the sanitized observation, not the whole owner response. No success
    is inferred from a missing diagnostics collection or missing count.
    """
    if reader_target != {k: request[k] for k in ('host', 'environment', 'runbook_ref')}:
        raise ValueError('SPL-LOAD: reader target differs from selected request')
    rows = raw.get('dataSets')
    if (str(raw.get('RequestId')) == str(receipt['RequestId']) and rows == []
            and raw.get('dataSetCount') == 0 and raw.get('queriedDataSetIds') == []):
        # A newly accepted request can precede its data-set row. No counts or
        # settlement are inferred; continue bounded, read-only monitoring.
        return {'environment': request['environment'], 'requestId': str(receipt['RequestId']),
                'contentId': receipt['ContentId'], 'dataSetName': receipt['dataSetName'], 'provider': PROVIDER,
                'providerExitCode': 0, 'status': 'Not available yet', 'total': None, 'loaded': None,
                'failed': None, 'observedAt': observed_at}
    if (str(raw.get('RequestId')) != str(receipt['RequestId']) or not isinstance(rows, list)
            or len(rows) != 1 or raw.get('dataSetCount') != 1):
        raise ValueError('SPL-LOAD: exact accepted request must resolve one data set')
    row = rows[0]
    if (str(row.get('DataSetRequestId')) != str(receipt['RequestId'])
            or row.get('UcmContentId') != receipt['ContentId'] or row.get('DataSetName') != receipt['dataSetName']
            or list(map(str, raw.get('queriedDataSetIds', []))) != [str(row.get('DataSetId'))]
            or not str(row.get('DataSetId', '')).isascii() or not str(row.get('DataSetId', '')).isdecimal()):
        raise ValueError('SPL-LOAD: receipt, data set or diagnostic attribution mismatch')
    diagnostics = ('dataSetErrors', 'nonFsmErrorLogs', 'nonFsmErrorLogErrors')
    complete = (all(isinstance(raw.get(k), list) for k in diagnostics)
                and not raw['nonFsmErrorLogErrors'])
    clean = complete and all(not raw[k] for k in diagnostics) and type(raw.get('errorCount')) is int and raw['errorCount'] == 0
    proof = {'source': SOURCE, 'binding': binding(request), 'data_set_id': str(row['DataSetId']),
             'diagnostics_complete': complete, 'diagnostics_clean': clean,
             'missing_fields': [k for k in FIELDS if k not in row],
             'postprocess_basis': postprocess_basis(request, submission, registration_evidence),
             'data_set': {k: deepcopy(row.get(k)) for k in FIELDS}}
    if submission and submission.get('batch_context') is not None:
        from course_load_result import diagnostics
        proof['diagnostics'] = diagnostics(raw)
    failures = server_failures(request, raw)
    if failures:
        proof['server_failures'] = failures
    return {'environment': request['environment'], 'requestId': str(receipt['RequestId']),
            'contentId': receipt['ContentId'], 'dataSetName': receipt['dataSetName'], 'provider': PROVIDER,
            'providerExitCode': 0 if clean else 1, 'status': STATUS.get(row.get('DataSetStatus'), 'Unknown'),
            'raw_status': row.get('DataSetStatus'),
            'total': row.get('ObjectTotalCount'), 'loaded': row.get('ObjectLoadedCount'),
            'failed': row.get('ObjectErrorCount'), 'observedAt': observed_at, 'data_set_evidence': proof}


def validate_observation(request, receipt, load, accepted_at, now=None):
    validate_load(request, receipt, load, accepted_at)
    now = now or datetime.now(timezone.utc)
    proof = load.get('data_set_evidence', {})
    if (proof.get('source') != SOURCE or proof.get('binding') != binding(request)
            or not 0 <= (now - timestamp(load['observedAt'])).total_seconds() <= MAX_AGE.total_seconds()
            or not isinstance(proof.get('data_set'), dict)):
        raise ValueError('SPL-LOAD: fresh receipt-bound Core data-set evidence required')
    row = proof['data_set']
    if any(load.get(a) != row.get(b) for a, b in (('total','ObjectTotalCount'), ('loaded','ObjectLoadedCount'), ('failed','ObjectErrorCount'))):
        raise ValueError('SPL-LOAD: summarized counts differ from owner evidence')
    if load.get('status') != STATUS.get(row.get('DataSetStatus'), 'Unknown'):
        raise ValueError('SPL-LOAD: summarized outcome differs from owner evidence')
    if 'raw_status' in load and load['raw_status'] != row.get('DataSetStatus'):
        raise ValueError('SPL-LOAD: raw outcome differs from owner evidence')
    return proof


def completed(request, receipt, load, accepted_at, now=None, *, submission=None):
    """Qualified successful ZIP/DAT settlement, not catalog-processing proof."""
    try:
        proof = validate_observation(request, receipt, load, accepted_at, now)
        row = proof['data_set']
        expected_lines = 2 if request['operation'] == 'create' else 1
        from self_paced_content_contract import binary_applies
        if request['operation'] == 'create' and binary_applies(request):
            expected_lines = 3
        if request['operation'] == 'create' and 'evaluation' in request.get('inputs', {}):
            from self_paced_evaluation import intent as evaluation_intent
            evaluation_intent(request)
            expected_lines += 1
        if submission and submission.get('batch_context') is not None:
            from self_paced_load_session import validate_record
            if validate_record(request, submission) != receipt:
                return False
            expected_lines = submission['batch_context']['expected_lines']
        basis = proof.get('postprocess_basis') or {}
        optional = (isinstance(submission, dict)
                    and basis.get('source') == 'self_paced_load_result.postprocess_basis'
                    and basis.get('submission_fingerprint') == fingerprint(submission)
                    and basis.get('registration_fingerprint') == submission.get('loader_registration_fingerprint')
                    and isinstance(basis.get('registration_fingerprint'), str)
                    and len(basis['registration_fingerprint']) == 64
                    and basis.get('postprocess') == 'not_applicable'
                    and timestamp(basis['checked_at']) <= timestamp(submission['validated_at']))
        if optional:
            from self_paced_load_session import validate_record
            optional = validate_record(request, submission) == receipt
        return (succeeded(load, submission) and proof.get('diagnostics_complete') is True and proof.get('diagnostics_clean') is True
                and row.get('SourceType') == 'ZIP_DAT_FILE'
                and all(row.get(k) == 'SUCCESS' for k in ('TransferStatus','ImportedStatus','LoadedStatus'))
                and (row.get('PostProcessStatus') == 'SUCCESS' or
                     row.get('PostProcessStatus') is None and optional and proof.get('missing_fields') == [])
                and all(integer(row.get(k)) == expected_lines for k in ('FileLineTotalCount','FileLineImportSuccessCount','LineLoadedCount'))
                and all(integer(row.get(k)) == 0 for k in ('FileLineImportErrorCount','LineErrorCount','LineHeldCount',
                    'LineUnprocessedCount','UnprocessedCount','SkippedCount','RollbackErrorCount','ImportErrorCount','MsgCount')))
    except (ValueError, KeyError, TypeError):
        return False


def warning_candidate(request, receipt, load, accepted_at, now=None):
    """Permit independent file reconciliation, never declare the upload successful.

    Warning counts may be 0/1 even when the exact attachment was transferred.
    Preserve those counts and diagnostics; only the readback owner can qualify
    the upload and subsequent processing. This applies to files of any size.
    """
    from self_paced_content_contract import binary_applies
    try:
        proof = validate_observation(request, receipt, load, accepted_at, now)
        row = proof['data_set']
        return (request.get('operation') == 'create' and binary_applies(request)
                and load.get('status') == 'Warning' and row.get('DataSetStatus') == 'ORA_WARNING'
                and row.get('SourceType') == 'ZIP_DAT_FILE'
                and proof.get('diagnostics_complete') is True
                and row.get('TransferStatus') == 'SUCCESS'
                and integer(load.get('total')) == 1
                and all(integer(load.get(k)) <= 1 for k in ('loaded', 'failed')))
    except (ValueError, KeyError, TypeError):
        return False
