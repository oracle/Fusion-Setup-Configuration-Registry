"""Executable profile-index qualification using selected Core read-only services.

Never accepts workbook readiness flags. Role assessment is not an effective
grant audit; Fusion remains authoritative when the approved POST is performed.
"""
from datetime import datetime, timezone
from copy import deepcopy

import profile_indexing as P
from profile_ess_history import history as read_history
from worker_filtered_lists import _assigned_roles

ROLE = 'ORA_FND_APPLICATION_ADMINISTRATOR_JOB'
SECURITY_SOURCE = 'https://docs.oracle.com/en/cloud/saas/applications-common/26d/oacsm/Application_Administrator_job_roles.html'
PRIVILEGE_SOURCE = 'https://docs.oracle.com/en/cloud/saas/talent-management/faidy/enable-oracle-search-for-exploring-careers.html'
WARNING = ('Submission access is assessed from the current Application Administrator role '
           'and Oracle security documentation. Effective deployed grants are not independently '
           'verified; Fusion enforces submission and denial stops this operation.')


def collect(client, context, receipt, creation, *, evidence_ref):
    """Use complete live account/history reads, binding every result to this run."""
    P._binding(context, receipt, creation)
    if client.context != context or not evidence_ref:
        raise ValueError('LAP-PROFILE-INDEX: selected Core client and evidence path required')
    # session verifies target, active Run Book, cached-token subject on token changes.
    roles = _assigned_roles(client.current_account(), context['principal'])
    if ROLE not in roles:
        raise ValueError('LAP-PROFILE-INDEX: documented ESS role not found; obtain security-owner assessment')
    history = read_history(client, 'FscmEss', P.JOB)
    if (history.get('complete') is not True or history.get('read_only') is not True
            or history.get('application') != 'FscmEss' or history.get('job_definition') != P.JOB
            or not isinstance(history.get('items'), list)):
        raise ValueError('LAP-PROFILE-INDEX: complete scoped Core history required')
    # Historical execution corroborates deployed job/application and parameter
    # shape. It proves neither this user's access nor that this new load is indexed.
    contracts = []
    for row in history['items']:
        parameters = row.get('requestParameters')
        if not isinstance(parameters, list): continue
        parameter = [p for p in parameters if isinstance(p, dict) and p.get('name') == 'submit.argument1']
        if (row.get('jobDefinitionId') == P.JOB and row.get('application') == 'FscmEss'
                and len(parameter) == 1 and isinstance(parameter[0].get('value'), str)
                and parameter[0].get('paramType') == 'STRING'
                and client.core.summarize_status(row).get('terminal') is True
                and P.F.ESS_STATUS.is_success_status(client.core, row)):
            contracts.append(P.F._id(row['requestId']))
    now = datetime.now(timezone.utc).isoformat()
    qualification = {'context_sha256': P.F.COMMON.digest(context), 'payload': P.payload(),
        'job_ready': True, 'observed_at': now,
        'definition_evidence_ref': evidence_ref, 'privilege_evidence_ref': evidence_ref,
        'definition_basis': 'observed_successful_job_contract' if contracts else 'declared_core_job_contract',
        'definition_request_id': contracts[-1] if contracts else None, 'access_basis': 'documented_current_role_assessment',
        'matched_role': ROLE, 'effective_grants_verified': False,
        'sources': [SECURITY_SOURCE, PRIVILEGE_SOURCE], 'warnings': [WARNING] + ([] if contracts else [{
            'code': 'PROFILE_INDEX_FIRST_EXECUTION',
            'message': 'No prior successful job was observed. Use the declared Core job contract; Fusion validates the approved submission.'}])}
    lookup = {'context_sha256': P.F.COMMON.digest(context),
        'creation_sha256': P.F.COMMON.digest(creation), 'complete': True,
        'active_complete': True, 'since': creation['accepted_at'], 'observed_at': now,
        'items': history['items'], 'evidence_ref': evidence_ref,
        'query_path': history['query_path'], 'pages': history['pages']}
    return {'qualification': qualification, 'lookup': lookup}


def continue_indexing(client, context, receipt, creation, *, evidence_ref, approval=None,
                      submission=None, stopped=lambda: False, setup_only=False, submit_only=False):
    """Collect and choose a handoff; caller displays approval_required before POST.

    Retained submissions resume without requiring another readiness query. Every
    new submit decision collects fresh live evidence, including after approval.
    """
    if submission is not None or stopped() or setup_only or submit_only:
        return {'decision': P.next_step(context, receipt, creation, {}, {}, approval=approval,
            submission=submission, stopped=stopped(), setup_only=setup_only, submit_only=submit_only)}
    evidence = collect(client, context, receipt, creation, evidence_ref=evidence_ref)
    decision = P.next_step(context, receipt, creation, evidence['qualification'], evidence['lookup'],
                           approval=approval, stopped=stopped())
    return {**evidence, 'decision': decision}


def observe(client, context, creation, request_id):
    """Read exact status and, only if sparse, corroborate immutable identity fields."""
    if client.context != context:
        raise ValueError('LAP-PROFILE-INDEX: status target differs')
    result = deepcopy(client.read_once(P.F._id(request_id)))
    raw = result['execution_result'].get('status_payload')
    if not isinstance(raw, dict):
        raise ValueError('LAP-PROFILE-INDEX: exact Core status required')
    keys = ('jobDefinitionId', 'application', 'requestParameters', 'submissionTime')
    if any(raw.get(k) is None for k in keys):
        history = read_history(client, 'FscmEss', P.JOB)
        if (history.get('complete') is not True or history.get('read_only') is not True
                or history.get('job_definition') != P.JOB or history.get('application') != 'FscmEss'):
            raise ValueError('LAP-PROFILE-INDEX: complete exact history needed for sparse status')
        matches = [r for r in history['items'] if str(r.get('requestId')) == str(request_id)]
        if (len(matches) != 1 or matches[0].get('jobDefinitionId') != P.JOB
                or (raw.get('jobDefinitionId') is not None and raw['jobDefinitionId'] != P.JOB)):
            raise ValueError('LAP-PROFILE-INDEX: sparse status identity not corroborated')
        for key in keys:
            if raw.get(key) is not None and raw[key] != matches[0].get(key):
                raise ValueError('LAP-PROFILE-INDEX: status identity conflicts with history')
            if raw.get(key) is None: raw[key] = deepcopy(matches[0].get(key))
        # Never replace the status, errors, cause or completion time with history.
    return P.ingestion_observation(context, P.preview(context), creation, request_id, result)


def reconcile_uncertain(client, context, receipt, creation, submission, *, evidence_ref):
    """Read-only adoption after interrupted POST; never frees a reservation/retries.

    A unique exact job after the retained reservation may cover this request,
    without proving this host submitted it. No candidate or ambiguity stays blocked.
    """
    if (submission.get('request_id') or submission.get('status') not in
            {'submission_reserved', 'submission_uncertain'} or not submission.get('reserved_at')):
        raise ValueError('LAP-PROFILE-INDEX: unresolved reservation and actual time required')
    # Validate the original binding before collecting any new observations.
    P.next_step(context, receipt, creation, {}, {}, submission=submission)
    evidence = collect(client, context, receipt, creation, evidence_ref=evidence_ref)
    decision = P.next_step(context, receipt, creation, evidence['qualification'], evidence['lookup'])
    if decision.get('action') != 'track_ingestion':
        return {'action': 'blocked', 'reason': 'No unique applicable request; retain reservation without replay'}
    row = next(r for r in evidence['lookup']['items'] if str(r['requestId']) == decision['request_id'])
    if P.F.timestamp(row['submissionTime']) < P.F.timestamp(submission['reserved_at']):
        return {'action': 'blocked', 'reason': 'Matching request predates this reservation'}
    return {**decision, 'reconciled_submission': {**submission, 'status': 'tracking_existing',
            'request_id': decision['request_id'], 'submitted_by_run': False,
            'reconciliation_evidence_ref': evidence_ref}}
