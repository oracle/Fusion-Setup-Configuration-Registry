"""Assignment-owned incremental ingestion orchestration; all I/O stays with Core.

The trusted active-turn host supplies independently collected observations, not
user-authored attestations. No function discovers credentials or infers consent.
See references/processing-and-ingestion.md for the host call sequence.
"""
from copy import deepcopy
from datetime import datetime
import importlib.util
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[5]
BULK_JOB = 'JobDefinition://oracle/apps/ess/fnd/applcore/FndOSCSBulkIngestJob'
PROCESS_JOB = 'JobDefinition://oracle/apps/ess/hcm/engagement/videoshare/ProcessLearningRecordsJob'
INDEX = 'fa-hcm-learningrecord'


def _module(name, path):
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


COMMON = _module('assignment_learning_ess_followup',
                 'pillars/hcm/learning-management/learning-management-common/scripts/learning_ess_followup.py')
ESS_STATUS = _module('assignment_learning_ess_status',
                    'pillars/hcm/learning-management/learning-management-common/scripts/learning_ess_status.py')


def _id(value):
    if not re.fullmatch(r'[1-9][0-9]*', str(value)):
        raise ValueError('LAP-CORRELATION: positive request/item identity required')
    return str(value)


def timestamp(value):
    result = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if result.tzinfo is None:
        raise ValueError('LAP-CORRELATION: timezone required')
    return result.timestamp()


def _receipt(value):
    # Only correlation metadata enters Common's durable ESS authorization.
    if (not isinstance(value, dict) or 'RequestId' not in value
            or set(value) - {'RequestId', 'ContentId'}):
        raise ValueError('LAP-CORRELATION: sanitized RequestId/optional ContentId receipt required')
    _id(value['RequestId'])
    if 'ContentId' in value and not re.fullmatch(r'[A-Za-z0-9_-]+', str(value['ContentId'])):
        raise ValueError('LAP-CORRELATION: invalid content identity')


def bind_processing(context, setup_receipt, *, request_id, profile_id, learning_item_id,
                    accepted_at, evidence_ref):
    """Bind the actual process-action/attributable application receipt; never submit."""
    timestamp(accepted_at)
    _receipt(setup_receipt)
    if not setup_receipt or not evidence_ref:
        raise ValueError('LAP-CORRELATION: receipt and authoritative correlation evidence required')
    return {'context_sha256': COMMON.digest(context),
            'setup_receipt_sha256': COMMON.digest(setup_receipt),
            'request_id': _id(request_id), 'profile_id': _id(profile_id),
            'learning_item_id': _id(learning_item_id), 'accepted_at': accepted_at,
            'job_definition': PROCESS_JOB, 'evidence_ref': evidence_ref}


def validate_binding(context, setup_receipt, processing):
    _receipt(setup_receipt)
    if processing.get('mode') == 'record_readback':
        raise ValueError('LAP-CORRELATION: business readback is not a processing-job receipt or ingestion authorization')
    if (processing['context_sha256'] != COMMON.digest(context)
            or processing['setup_receipt_sha256'] != COMMON.digest(setup_receipt)
            or processing['job_definition'] != PROCESS_JOB):
        raise ValueError('LAP-CORRELATION: target, operation, setup or processing receipt changed')
    for key in ('request_id', 'profile_id', 'learning_item_id'):
        _id(processing[key])
    timestamp(processing['accepted_at'])


def bind_readback_completion(context, setup_receipt, *, profile_id, learning_item_id,
                             load_accepted_at, load_completed_at, load_status, observed_at,
                             profile_last_processed_at, profile_status, readback, evidence_ref):
    """Record terminal business outcomes without inventing a missing ESS job ID.

    Inputs come from the trusted host's current, complete, captured-baseline
    readback after a terminal successful load. This never qualifies ingestion or
    asserts synchronous processing, job success, or search visibility.
    """
    _receipt(setup_receipt)
    if (not evidence_ref or load_status != 'SUCCEEDED' or profile_status != 'ORA_ASSIGN_ACTIVE'
            or readback.get('verification_status') != 'verified'
            or readback.get('complete') is not True
            or readback.get('status') not in {'VERIFIED', 'PARTIAL_SUCCESS', 'FAILED'}):
        raise ValueError('LAP-CORRELATION: complete terminal assignment readback and current active profile required')
    times = (load_accepted_at, load_completed_at, profile_last_processed_at, observed_at)
    if any(not isinstance(value, str) or not value for value in times):
        raise ValueError('LAP-CORRELATION: dated load, profile and readback evidence is required')
    accepted, loaded, processed, observed = map(timestamp, times)
    if not (accepted <= loaded <= observed and accepted <= processed <= observed):
        raise ValueError('LAP-CORRELATION: processing/readback evidence must be current to this successful load')
    expected = readback.get('expected_people')
    succeeded, failed = readback.get('verified_assignment_count'), readback.get('assignment_error_count')
    if (any(type(value) is not int or value < 0 for value in (expected, succeeded, failed))
            or expected < 1 or succeeded + failed != expected
            or readback.get('pending_records') != 0
            or any(readback.get(key) != 0 for key in ('missing_people', 'unexpected_records', 'duplicate_records', 'invalid_records'))):
        raise ValueError('LAP-CORRELATION: account for every expected learner with no pending or mismatched records')
    expected_status = 'PARTIAL_SUCCESS' if succeeded and failed else 'FAILED' if failed else 'VERIFIED'
    expected_business = {'PARTIAL_SUCCESS':'partial_success','FAILED':'failed','VERIFIED':'succeeded'}[expected_status]
    if (readback['status'] != expected_status or readback.get('business_status') != expected_business
            or readback.get('observed_records') != expected):
        raise ValueError('LAP-CORRELATION: business outcome conflicts with learner counts')
    return {'mode': 'record_readback', 'context_sha256': COMMON.digest(context),
            'setup_receipt_sha256': COMMON.digest(setup_receipt),
            'profile_id': _id(profile_id), 'learning_item_id': _id(learning_item_id),
            'observed_at': observed_at, 'evidence_ref': evidence_ref,
            'business_status': readback['business_status'],
            'verified_assignment_count': succeeded, 'assignment_error_count': failed,
            'processing_job_status': 'unverified', 'ingestion_eligible': False,
            'search_visibility': 'unverified'}


def preview(context, setup_receipt, processing, qualification):
    """Build the exact common approval plan from target-qualified batch evidence.

    Application is deliberately not guessed from another OSCS job. Qualification
    must include deployed definition/privilege evidence and the actual program
    name from logs or an attributable application's request parameters.
    """
    validate_binding(context, setup_receipt, processing)
    if (qualification.get('processing_sha256') != COMMON.digest(processing)
            or qualification.get('index') != INDEX
            or qualification.get('job_definition') != BULK_JOB
            or qualification.get('parameter_name') != 'submit.argument1'
            or qualification.get('parameter_type') != 'STRING'
            or not all(qualification.get(k) for k in
                       ('definition_evidence_ref', 'batch_evidence_ref', 'privilege_evidence_ref'))
            or not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', qualification.get('application', ''))
            or not re.fullmatch(r'[A-Za-z0-9_.:-]+AR_BULK_INGEST', qualification.get('program_name', ''))):
        raise ValueError('LAP-INGEST-CONTRACT: exact deployed job and attributable batch evidence required')
    payload = {'jobDefinitionId': BULK_JOB, 'application': qualification['application'],
               'requestParameters': [{'name': 'submit.argument1', 'paramType': 'STRING',
                                      'value': qualification['program_name']}]}
    jobs = [{'id': 'assignment_ingest', 'purpose': 'Ingest processed assignment records',
             'scope': 'Processing request ' + processing['request_id'] + '; incremental batch '
                      + qualification['program_name'] + '; intended index ' + INDEX
                      + '; may include other documents queued by the same batch',
             'trigger': 'Verified processing and assignment readback; no applicable ingestion request',
             'after': [], 'payload': payload}]
    return COMMON.prepare(context, jobs)


def ess_observation(core_result, *, context, request_id, job_definition):
    """Interpret an exact Core read, retaining raw state and classification conflicts."""
    result = core_result['execution_result']
    audit = core_result['audit_summary']
    from urllib.parse import urlsplit
    if (audit.get('environment') != context['environment']
            or audit.get('rest_host') != urlsplit(context['host']).netloc
            or _id(result['requestId']) != _id(request_id)):
        raise ValueError('LAP-STATUS: Core result does not match target/request')
    raw = result.get('status_payload') or result.get('status') or {}
    if raw.get('jobDefinitionId') != job_definition or _id(raw.get('requestId')) != _id(request_id):
        raise ValueError('LAP-STATUS: complete exact job status required')
    state = str(raw.get('state') or '').upper()
    cause = str(raw.get('cause') or '').upper()
    outcome = 'pending'
    if result.get('terminal') is True:
        if state in {'ERROR', 'FAILED', 'CANCELLED', 'CANCELED', 'EXPIRED'}:
            outcome = 'failed'
        elif state in {'WARNING', 'SUCCEEDED_WITH_WARNINGS'} or cause.endswith('_WARNING'):
            outcome = 'warning' if result.get('success') is True else 'unverified'
        elif state in {'SUCCEEDED', 'SUCCESS'} or cause == 'PROCESS_SUCCESS':
            outcome = 'succeeded' if ESS_STATUS.successful_result(core_result) else 'unverified'
        elif cause in {'PROCESS_ERROR', 'PROCESS_FAILED', 'PROCESS_CANCELLED', 'PROCESS_CANCELED',
                       'PROCESS_EXPIRED', 'PROCESS_TERMINATED', 'PROCESS_SYSTEM_ERROR'}:
            outcome = 'failed'
    return {'request_id': str(request_id), 'outcome': outcome, 'raw_state': state,
            'core_terminal': result.get('terminal'), 'core_success': result.get('success'),
            'completed_at': raw.get('completedTime')}


def processing_ready(processing, observation, readback):
    """Allow partial business success only with complete, independent readback."""
    if (str(observation.get('request_id')) != processing['request_id']
            or observation.get('outcome') not in {'succeeded', 'warning'}
            or readback.get('processing_sha256') != COMMON.digest(processing)
            or readback.get('setup_outcome') not in {'verified', 'server_verified_warning'}
            or readback.get('complete') is not True or not readback.get('evidence_ref')
            or not observation.get('completed_at')
            or timestamp(readback['observed_at']) < timestamp(observation['completed_at'])):
        return False
    count = readback.get('verified_assignment_count')
    records = readback.get('assignment_ids')
    return (type(count) is int and count > 0 and isinstance(records, list)
            and all(isinstance(item, str) and re.fullmatch(r'[1-9][0-9]*', item) for item in records)
            and len(set(records)) == len(records) == count)


def ingestion_observation(context, plan, processing, request_id, core_result):
    """Verify reused or submitted request parameters before accepting its status."""
    payload = COMMON.validate(plan)['jobs'][0]['payload']
    if plan['plan']['context'] != context or processing['context_sha256'] != COMMON.digest(context):
        raise ValueError('LAP-INGEST: target/operation differs')
    raw = core_result['execution_result'].get('status_payload') or {}
    params = raw.get('requestParameters')
    if (raw.get('application') != payload['application'] or not isinstance(params, list)
            or [p.get('value') for p in params if p.get('name') == 'submit.argument1']
            != [payload['requestParameters'][0]['value']]
            or timestamp(raw['submissionTime']) < timestamp(processing['accepted_at'])):
        raise ValueError('LAP-INGEST: request batch/application/occurrence differs')
    return {**ess_observation(core_result, context=context, request_id=request_id, job_definition=BULK_JOB),
            'processing_sha256': COMMON.digest(processing)}


def match_existing(plan, processing, lookup, completed_at):
    """Read-only duplicate interpretation. Incomplete/ambiguous evidence blocks.

    lookup is the host's target-bound complete Core recent-request result, with
    full requestParameters and timestamps. It must cover this processing run.
    """
    context = COMMON.validate(plan)['context']
    payload = plan['plan']['jobs'][0]['payload']
    if (lookup.get('context_sha256') != COMMON.digest(context)
            or lookup.get('processing_sha256') != COMMON.digest(processing)
            or lookup.get('complete') is not True
            or timestamp(lookup['since']) > timestamp(processing['accepted_at'])
            or timestamp(lookup['observed_at']) < timestamp(completed_at)
            or not lookup.get('evidence_ref') or not isinstance(lookup.get('items'), list)):
        raise ValueError('LAP-INGEST-DUPLICATE: complete current processing-window lookup required')
    matches = []
    for row in lookup['items']:
        if row.get('jobDefinitionId') != BULK_JOB:
            raise ValueError('LAP-INGEST-DUPLICATE: unexpected job in exact-definition lookup')
        submitted = timestamp(row['submissionTime'])
        if submitted < timestamp(processing['accepted_at']):
            continue
        params = row.get('requestParameters')
        if not isinstance(params, list) or any(not isinstance(p, dict) for p in params):
            raise ValueError('LAP-INGEST-DUPLICATE: unknown parameters require reconciliation')
        batch = [p.get('value') for p in params if p.get('name') == 'submit.argument1']
        if len(batch) != 1 or not isinstance(batch[0], str):
            raise ValueError('LAP-INGEST-DUPLICATE: missing/ambiguous batch parameter')
        if batch[0] == payload['requestParameters'][0]['value']:
            if row.get('application') != payload['application']:
                raise ValueError('LAP-INGEST-DUPLICATE: application is unknown or different')
            matches.append(_id(row['requestId']))
    if len(matches) > 1:
        raise ValueError('LAP-INGEST-DUPLICATE: multiple matching requests require reconciliation')
    return matches[0] if matches else None


def next_step(context, setup_receipt, processing, qualification, observation, readback,
              lookup, *, approval=None, submission=None, stopped=False, setup_only=False,
              submit_only=False):
    """Return one concrete host action. This function cannot submit a job."""
    validate_binding(context, setup_receipt, processing)
    if stopped or setup_only or submit_only:
        return {'action': 'deferred'}
    if not processing_ready(processing, observation, readback):
        return {'action': 'blocked', 'reason': 'LAP-PROCESSING: verify processing and assignment records'}
    plan = preview(context, setup_receipt, processing, qualification)
    # A deferred consent remains an opt-out, including application-created jobs.
    if approval is not None and approval.get('decision') == 'defer':
        return {'action': 'deferred'}
    if submission is not None:
        if (submission.get('plan_sha256') != plan['plan_sha256']
                or submission.get('processing_sha256') != COMMON.digest(processing)):
            raise ValueError('LAP-INGEST: retained submission binding changed')
        if submission.get('request_id'):
            return {'action': 'track_ingestion', 'request_id': _id(submission['request_id'])}
        return {'action': 'blocked', 'reason': 'LAP-INGEST: reconcile reserved/uncertain submission'}
    existing = match_existing(plan, processing, lookup, observation['completed_at'])
    if existing:
        return {'action': 'track_ingestion', 'request_id': existing, 'submitted_by_run': False}
    if lookup.get('fallback_status') != 'not_observed' or not lookup.get('fallback_evidence_ref'):
        return {'action': 'blocked', 'reason': 'LAP-INGEST: reconcile possible direct-API fallback before submission'}
    if approval is None:
        return {'action': 'approval_required', 'preview': plan}
    handoff = COMMON.handoff(approval, context, setup_receipt, plan['plan']['jobs'], 'assignment_ingest',
                            {'setup_outcome': readback['setup_outcome'], 'job_ready': True,
                             'evidence_ref': readback['evidence_ref'], 'duplicate_check': 'clear'})
    return {'action': 'submit_ingestion' if handoff['status'] == 'ready_for_core_submission'
            else 'blocked', **handoff, 'plan_sha256': plan['plan_sha256'],
            'processing_sha256': COMMON.digest(processing)}


def submit_once(decision, *, project, journal_directory, core_submit, save, stopped=lambda: False):
    """Reserve durably, call the host's Core submit-only adapter once, save receipt.

    Host must compute decision from fresh prerequisites/duplicate lookup and
    retained consent immediately before this call. core_submit validates target
    identity and invokes Core with submit-only, never a long blocking wait.
    """
    if stopped():
        return {'status': 'deferred'}
    if decision.get('action') != 'submit_ingestion':
        raise ValueError('LAP-INGEST: ready approved handoff required')
    envelope = decision['ess_delegation_contract']
    import jsonschema
    jsonschema.validate(envelope, json.loads((ROOT / 'schemas/ess-delegation-contract.schema.json').read_text()))
    if (COMMON.digest(envelope['request_payload']) != envelope['approval']['approved_payload_sha256']
            or envelope['request_payload']['jobDefinitionId'] != BULK_JOB):
        raise ValueError('LAP-INGEST: approved payload changed')
    project, directory = Path(project).resolve(strict=True), Path(journal_directory).resolve(strict=True)
    if (project.parent != (ROOT / 'project').resolve()
            or project.name != envelope['audit_context']['context']['project_id']
            or not directory.is_relative_to(project)):
        raise ValueError('LAP-PERSISTENCE: selected project journal required')
    journal = COMMON.reserve(directory, envelope)
    record = {'status': 'submission_reserved', 'request_id': None, 'journal_ref': str(journal),
              'plan_sha256': decision['plan_sha256'], 'processing_sha256': decision['processing_sha256']}
    save(deepcopy(record))  # Failure here leaves the reservation intact and prevents POST.
    if stopped():
        return record
    try:
        result = core_submit(envelope)
        audit = result['audit_summary']
        from urllib.parse import urlsplit
        ctx = envelope['audit_context']['context']
        if (audit.get('environment') != ctx['environment']
                or audit.get('rest_host') != urlsplit(ctx['host']).netloc
                or result['execution_result'].get('submitted') is not True):
            raise ValueError('Core receipt mismatch')
        record.update(status='submitted', request_id=_id(result['execution_result']['requestId']))
    except Exception:
        record['status'] = 'submission_uncertain'
        save(deepcopy(record))
        return record
    save(deepcopy(record))  # Receipt persistence errors never authorize a second POST.
    return record


def visibility(processing, readback, ingestion, search):
    """Compare in-memory IDs; durable result contains counts/errors, never a roster."""
    expected = set(readback.get('assignment_ids', []))
    codes = readback.get('error_codes', [])
    if not isinstance(codes, list) or any(not re.fullmatch(r'[A-Z][A-Z0-9_-]{0,79}', c) for c in codes):
        raise ValueError('LAP-READBACK: sanitized error codes required, not learner messages')
    result = {'assignment_count': len(expected), 'ingestion': ingestion.get('outcome', 'unverified'),
              'search_visibility': 'unverified', 'missing_count': None,
              'assignment_error_count': readback.get('assignment_error_count', 0), 'errors': codes}
    if (ingestion.get('outcome') != 'succeeded' or not ingestion.get('completed_at')
            or ingestion.get('processing_sha256') != COMMON.digest(processing)
            or not expected or readback.get('processing_sha256') != COMMON.digest(processing)
            or readback.get('complete') is not True
            or len(expected) != readback.get('verified_assignment_count')
            or search is None or search.get('processing_sha256') != COMMON.digest(processing)
            or search.get('complete') is not True or not search.get('evidence_ref')
            or search.get('learning_item_id') != processing['learning_item_id']
            or timestamp(search['observed_at']) < timestamp(ingestion['completed_at'])):
        result['exit_code'] = 2
        return result
    result['missing_count'] = len(expected - set(search.get('assignment_ids', [])))
    result['search_visibility'] = 'verified' if result['missing_count'] == 0 else 'mismatch'
    result['exit_code'] = 0 if result['search_visibility'] == 'verified' and not result['assignment_error_count'] else 2
    return result
