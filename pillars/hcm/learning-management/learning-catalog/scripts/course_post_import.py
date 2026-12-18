"""Conditional Course search ingest using shared Learning consent and Core ESS."""
from copy import deepcopy
import json
from pathlib import Path
import time

from catalog_access import binding, fingerprint, validate_envelope
from community_create_handoff import shared, REPO, inside
import course_search as search
import course_submission as submission
from self_paced_post_import import ingest_payload as payload

ESS_STATUS = shared('course_learning_ess_status',
    'pillars/hcm/learning-management/learning-management-common/scripts/learning_ess_status.py')


def duplicate_check(raw, accepted_at, classify):
    """Interpret complete Core recent reads; unknown active parameters block overlap."""
    from course_parent_readback import timestamp
    since = timestamp(accepted_at)
    execution = raw.get('execution_result', {})
    rows = execution.get('recent_requests')
    if execution.get('submitted') is not False or not isinstance(rows, list):
        return {'status': 'blocked', 'reason': 'Complete recent ESS read required'}
    matches = []
    try:
        for row in rows:
            state = classify(row)
            if state.get('terminal') is True and ESS_STATUS.compact_success(row):
                state = {**state, 'success': True}
            params = row.get('requestParameters')
            if not isinstance(params, list):
                if not state.get('terminal'):
                    raise ValueError('Unknown active index parameters')
                continue
            indexes = [p.get('value') for p in params if isinstance(p, dict) and p.get('name') == 'submit.argument1']
            if len(indexes) != 1:
                if not state.get('terminal'):
                    raise ValueError('Unknown active index parameters')
                continue
            if indexes[0] != 'fa-hcm-learningitem':
                continue
            if row.get('jobDefinitionId') != payload()['jobDefinitionId']:
                raise ValueError('Unknown job definition')
            request_id = str(row.get('requestId', ''))
            if not request_id.isdecimal() or int(request_id) <= 0:
                raise ValueError('Unknown request ID')
            # Never overlap an older active job; it may not include this load.
            if timestamp(row['submissionTime']) < since:
                if not state.get('terminal'):
                    raise ValueError('Older active ingest requires reconciliation')
                continue
            if state.get('terminal') and state.get('success') is not True:
                raise ValueError('Existing ingest failed; do not automatically resubmit')
            matches.append(request_id)
        if len(set(matches)) > 1:
            raise ValueError('Multiple applicable ingests require reconciliation')
        if matches:
            return {'status': 'resume_tracking', 'request_id': matches[0]}
        return {'status': 'clear'}
    except (ValueError, KeyError, TypeError, AttributeError):
        return {'status': 'blocked', 'reason': 'Reconcile active, failed or ambiguous Learning index jobs; never overlap or replay'}


def owner():
    return shared('course_learning_ess_followup',
        'pillars/hcm/learning-management/learning-management-common/scripts/learning_ess_followup.py')


def prepare(requests, capture_fingerprint, project_id):
    if not requests or any(r.get('task') != 'manage-courses' or r.get('operation') != 'create' for r in requests):
        return None
    first = requests[0]
    keys = ('principal', 'runbook_ref', 'environment', 'host')
    if (len({r['row_id'] for r in requests}) != len(requests)
            or any(any(r[k] != first[k] for k in keys) for r in requests)):
        raise ValueError('CRS-ESS: one target, principal and unique Course rows required')
    context = {'skill_id': 'hcm.learning-management.learning-catalog.manage-courses',
        'task_name': 'Manage Courses', 'task_code': 'CUSTOM_COURSES', 'project_id': project_id,
        'operation_ref': fingerprint([binding(r) for r in requests]), 'setup_fingerprint': capture_fingerprint,
        **{k: first[k] for k in keys}}
    return owner().prepare(context, [{'id': 'oscs', 'purpose': 'Make newly created Courses searchable when needed',
        'scope': 'Global fa-hcm-learningitem index; one conditional ingest for this load, not per Course',
        'trigger': 'Successful load and verified Courses; complete specialist search still pending; '
                   'qualified target job/access and duplicate checks. Skip if already searchable. '
                   'Unavailable search or unresolved permissions/configuration blocks submission.',
        'after': [], 'payload': payload()}])


def handoff(requests, records, project_id, verifications, searches, prerequisites, *,
            now=None, stopped=False, existing_request_id=None, submission_state=None):
    if not requests or not (len(requests) == len(records) == len(verifications) == len(searches)):
        raise ValueError('CRS-ESS: retain every requested Course and its independent results')
    for request, record in zip(requests, records):
        submission.validate(request, record)
    if any(r.get('operation') != 'create' for r in requests):
        return {'status': 'not_applicable'}
    first = records[0]
    capture = first.get('captured_artifact_fingerprint')
    consent = first.get('ess_followup_authorization')
    if consent is None:
        return {'status': 'approval_required'}  # An old load receipt cannot authorize ESS.
    plan = prepare(requests, capture, project_id)
    if plan is None:
        return {'status': 'not_applicable'}
    if any(r.get('captured_artifact_fingerprint') != capture
           or r.get('ess_followup_authorization') != consent or r['receipt'] != first['receipt'] for r in records):
        raise ValueError('CRS-ESS: shared capture, consent and receipt required')
    # Validate the immutable consent even for skipped/deferred/resumed outcomes.
    common = owner().handoff(consent, plan['plan']['context'], first['receipt'], plan['plan']['jobs'],
        'oscs', prerequisites, stopped=stopped, existing_request_id=existing_request_id,
        submission_state=submission_state)
    if stopped or consent['decision'] == 'defer' or existing_request_id is not None:
        return common
    for request, record, verification, observed in zip(requests, records, verifications, searches):
        expected = search.identity(verification)
        if (not validate_envelope(request, observed, now) or observed.get('source') != 'course_search.collect'
                or observed.get('submission_fingerprint') != fingerprint(record)
                or observed.get('verification_fingerprint') != fingerprint(verification)
                or observed.get('identity') != expected or observed.get('complete') is not True
                or observed.get('errors') or observed.get('status') not in ('searchable', 'search_pending')):
            return {'status': 'blocked', 'reason': 'CRS-SEARCH: fresh exact Course search and independent verification required'}
    if all(s['status'] == 'searchable' for s in searches):
        return {'status': 'already_searchable', 'submitted': False}
    return {**common, 'search_checked': True}


def continue_indexing(requests, records, project, verifications, searches, prerequisites, client, *,
                      now=None, stopped=lambda: False, notify=lambda status: None):
    """Host continuation after independent load/readback/search; never creates Courses.

    client is Common learning_ess_execution.CoreEss. Job readiness must come from
    current owner findings; this adapter does not infer privileges from GET success.
    """
    from course_run_state import persist
    project = Path(project).resolve(strict=True)
    decision = handoff(requests, records, project.name, verifications, searches, prerequisites,
                       now=now, stopped=stopped())
    if (not decision.get('search_checked') or stopped()
            or prerequisites.get('setup_outcome') != 'verified'
            or prerequisites.get('job_ready') is not True or not prerequisites.get('evidence_ref')):
        return decision
    context = records[0]['ess_followup_authorization']['preview']['plan']['context']
    if client.context != context or Path(client.project).resolve() != project:
        raise ValueError('CRS-ESS: Common client differs from the approved target/project')
    duplicate = duplicate_check(client.recent(payload()['jobDefinitionId']),
        max(r['accepted_at'] for r in records), client.core.summarize_status)
    if duplicate['status'] == 'blocked' or stopped():
        return duplicate if not stopped() else {'status': 'deferred'}
    current = {**prerequisites, 'duplicate_check': duplicate['status']}
    existing = duplicate.get('request_id')
    ready = handoff(requests, records, project.name, verifications, searches, current,
        now=now, stopped=stopped(), existing_request_id=existing,
        submission_state='submitted' if existing else None)
    if ready['status'] not in ('ready_for_core_submission', 'resume_tracking') or stopped():
        return ready if not stopped() else {'status': 'deferred'}
    if existing:
        consent = records[0]['ess_followup_authorization']
        audit = {'plan': consent['preview']['plan_sha256'], 'receipt': records[0]['receipt'], 'job': 'oscs'}
        directory = project/'state/manage-courses/ess-followups'
        if directory.is_symlink() or not inside(directory, project):
            raise ValueError('CRS-ESS: unsafe journal directory')
        directory.mkdir(parents=True, exist_ok=True)
        path = directory/(owner().digest(audit)+'.json')
        if path.exists():
            prior = json.loads(path.read_text())
            if prior.get('request_id') != existing:
                return {'status': 'blocked', 'reason': 'Reconcile retained or uncertain reservation without replacing it'}
        else:
            with path.open('x', encoding='utf-8') as stream:
                json.dump({'status': 'tracking_existing', 'request_id': existing,
                           'context': consent['preview']['plan']['context'],
                           'setup_receipt': records[0]['receipt'], 'submitted_by_this_run': False}, stream)
        receipt = {'request_id': existing, 'journal': str(path), 'submitted_by_this_run': False}
    else:
        receipt = dispatch(ready, project, client.submit_once, stopped=stopped)
        if receipt.get('status') == 'deferred':
            return receipt
        receipt['submitted_by_this_run'] = True
    path = Path(receipt['journal'])
    def save(value):
        journal = json.loads(path.read_text())
        journal['monitor'] = value
        persist(path, journal, project)
    result = monitor(receipt['request_id'], client.read_once, save, stopped=stopped, notify=notify)
    return {**result, 'journal': str(path), 'submitted_by_this_run': receipt['submitted_by_this_run']}


def dispatch(ready, project, submit_core, *, stopped=lambda: False):
    """Reserve once before Core submit-only; never retry an uncertain write."""
    if ready.get('status') != 'ready_for_core_submission':
        raise ValueError('CRS-ESS: qualified approved handoff required')
    if stopped():
        return {'status': 'deferred'}
    envelope = ready['ess_delegation_contract']
    import jsonschema
    jsonschema.validate(envelope, json.loads((REPO/'schemas/ess-delegation-contract.schema.json').read_text()))
    project = Path(project).resolve(strict=True)
    context = envelope['audit_context']['context']
    if (not inside(project, REPO/'project') or context['project_id'] != project.name
            or context['task_code'] != 'CUSTOM_COURSES' or envelope['request_payload'] != payload()):
        raise ValueError('CRS-ESS: exact Course project and index payload required')
    directory = project/'state/manage-courses/ess-followups'
    if directory.is_symlink() or not inside(directory, project):
        raise ValueError('CRS-ESS: unsafe journal directory')
    directory.mkdir(parents=True, exist_ok=True)
    path = owner().reserve(directory, envelope)
    if stopped():
        return {'status': 'deferred', 'journal': str(path), 'message': 'Stopped before dispatch; retained reservation requires reconciliation'}
    result = submit_core(deepcopy(envelope))
    execution = result.get('execution_result', {})
    request_id = str(execution.get('requestId', ''))
    if execution.get('submitted') is not True or not request_id.isdecimal() or int(request_id) <= 0:
        raise ValueError('CRS-ESS: uncertain submission; reconcile reserved journal without replay')
    record = json.loads(path.read_text())
    record.update(status='submitted', request_id=request_id)
    from course_run_state import persist
    persist(path, record, project)
    return {'status': 'submitted', 'request_id': request_id, 'journal': str(path),
            'poll_interval_seconds': 30, 'wait_seconds': 1800, 'search_status': 'unverified'}


def monitor(request_id, read_core, save, *, stopped=lambda: False, notify=lambda status: None,
            clock=time.monotonic, sleep=time.sleep):
    """One Core status read per 30s; interruptible 30-minute active-turn window."""
    if not str(request_id).isdecimal() or int(request_id) <= 0:
        raise ValueError('CRS-ESS: retained positive request ID required')
    started = clock()
    value = {'status': 'monitoring', 'request_id': str(request_id), 'elapsed_seconds': 0,
             'last_status': None, 'automaticRetry': False, 'search_status': 'unverified'}
    try:
        while True:
            if stopped():
                value['status'] = 'interrupted'; break
            if clock() - started >= 1800:
                value['status'] = 'timed_out'; break
            raw = read_core(str(request_id))  # Core wait_seconds=0; never a nested poll loop.
            if stopped():
                value['status'] = 'interrupted'; break
            execution = raw['execution_result']
            if str(execution.get('requestId')) != str(request_id):
                raise ValueError('CRS-ESS: status belongs to another request')
            value.update(last_status=deepcopy(execution.get('status')), elapsed_seconds=clock()-started)
            # Error fields override a sparse/optimistic success label.
            status = execution.get('status') or {}
            failed = any(status.get(k) for k in ('errorType', 'errorWarningMessage', 'errorWarningDetail'))
            if execution.get('terminal') is True:
                value['status'] = 'succeeded' if ESS_STATUS.successful_result(raw) and not failed else 'failed'
                save(value); notify(value); return value
            save(value); notify(value)
            due = min(clock() + 30, started + 1800)
            while clock() < due and not stopped():
                sleep(min(1, due-clock()))
    except KeyboardInterrupt:
        value['status'] = 'interrupted'
    except Exception:
        value.update(status='blocked', failure_class='transport/environment',
                     errors=['Core ESS status or journal persistence failed; resume the retained request, never resubmit'])
    value['elapsed_seconds'] = clock()-started
    save(value)
    return value
