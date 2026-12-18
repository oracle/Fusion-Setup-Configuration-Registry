"""Sanitized Course diagnostics and resumable monitoring decisions; no network."""
from copy import deepcopy
from datetime import timedelta
from pathlib import Path
import re
import tempfile

from community_create_handoff import shared, inside, REPO
from catalog_access import binding
from course_parent_readback import timestamp, validate_load

INTERVAL = 30
DEADLINE = 1800
SAFE_ID = re.compile(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,127}\Z')
RULES = {
    'CRS-PRIVATE-CAP-ONLY': ('input_validation', 'Private Course updates accept CAP replacement only; remove other change intent.'),
    'CRS-PRIVATE-CAP-QUALIFICATION': ('catalog_mismatch', 'Maintainers must qualify source behavior and controlled target audience preservation; routine users need not provide audience evidence.'),
    'private_cap_preservation': ('catalog_mismatch', 'Keep Private CAP mutation disabled until retained source and target qualification applies.'),
    'CRS-CAP': ('input_validation', 'Resolve exact current/destination profile selection and usable owner state before preview.'),
    'CRS-CAP-ACCESS': ('auth/authz', 'Resolve current Course authority and destination CAP eligibility through their declared owners.'),
    'CRS-SESSION-INPUT': ('input_validation', 'Resolve the captured-input mismatch against independent Course intent; start a fresh session.'),
    'CRS-SESSION': ('approval_blocker', 'Resolve Course business/rule readiness, expiry or connection state; never replay approval.'),
    'CRS-NO-REPLAY': ('approval_blocker', 'Reconcile the retained attempt before authoring new work.'),
    'CRS-TARGET': ('input_validation', 'Select matching project, target, Run Book and exact Course task sequence.'),
    'CRS-RECEIPT': ('catalog_mismatch', 'Reconcile accepted identifiers from Core; report structure cannot establish a receipt.'),
    'CRS-LOAD': ('catalog_mismatch', 'Resolve complete Core status and diagnostic attribution for the same receipt.'),
    'field_update_snapshot': ('input_validation', 'Resolve the affected field, reference, baseline or impact finding before preview.'),
    'parent_identity_recovery': ('input_validation', 'Resolve current title and custom-number collision evidence before creation.'),
    'required_dff': ('catalog_mismatch', 'Resolve the deployed DFF context, segment and loader mapping findings.'),
    'association_execution': ('catalog_mismatch', 'Resolve activity eligibility, current membership, impact and child mappings.'),
    'course_write_artifact': ('catalog_mismatch', 'Resolve exact-byte Course artifact validation findings before approval.'),
    'CRS-NUMBER-COLLISION': ('input_validation', 'Choose a distinct custom number; retain create intent.'),
    'CRS-CLEAR': ('input_validation', 'Retain the value or qualify the loader clear encoding before a new preview.'),
    'CRS-DFF-MAPPING': ('catalog_mismatch', 'Ask the loader owner to supply the missing deployed DFF section and segment mappings.'),
    'CRS-DFF-ENCODING': ('catalog_mismatch', 'Qualify child keys, effective dates and parent linking with the loader owner.'),
    'CRS-FIELD_REFERENCES': ('input_validation', 'Collect exact, active, compatible reference findings through the declared owner route.'),
    'CRS-FIELD_SEMANTICS': ('input_validation', 'Obtain source-backed compatibility findings for the resulting settings.'),
    'CRS-FIELD_IMPACT': ('input_validation', 'Obtain field-specific history and no-reconciliation findings for the current baseline.'),
    'CRS-IMPACT': ('input_validation', 'Refresh complete Course metrics and membership; unknown counts cannot pass.'),
    'LC-RECONCILE': ('approval_blocker', 'Keep this mutation blocked; reconciliation execution is outside the Course route.'),
}


def safe_id(value):
    if not isinstance(value, str) or not SAFE_ID.fullmatch(value) or value in ('.', '..'):
        raise ValueError('Stable path-safe row ID required')
    return value


def diagnostic(request, stage, exc, rule=None):
    """Whitelist codes and messages. Never retain exception bodies or values."""
    prefix = getattr(exc, 'course_rule', None) or str(exc).split(':', 1)[0]
    code = rule if rule in RULES else prefix if prefix in RULES else 'CRS-WORKFLOW'
    failure, action = RULES.get(code, ('input_validation', 'Inspect retained rule findings and core diagnostics; do not replay the load.'))
    declared = getattr(exc, 'failure_class', None)
    if declared in {'input_validation', 'catalog_mismatch', 'auth/authz', 'transport/environment', 'Fusion API',
                    'process timeout', 'process failed', 'artifact_persistence', 'approval_blocker'}:
        failure = declared
    status = getattr(exc, 'http_status', None)
    if status in (401, 403):
        failure, action = 'auth/authz', 'Resolve the recorded authorization failure through the existing authentication owner.'
    elif type(status) is int and status >= 400:
        failure = 'Fusion API'
    elif isinstance(exc, TimeoutError):
        failure, action = 'transport/environment', 'Status or preparation timed out; retain the last observation and resume the same request.'
    elif isinstance(exc, OSError):
        failure, action = 'artifact_persistence', 'Resolve the workspace path or storage failure; preserve existing artifacts.'
    return {'status': 'blocked', 'row_id': safe_id(request['row_id']), 'rule': code,
            'stage': stage if stage in ('prepare', 'preview', 'submit', 'monitor', 'verify') else 'prepare',
            'failure_class': failure, 'environment': request.get('environment', 'unresolved'),
            'operation': request.get('operation', 'unresolved'), 'message': action, 'recommended_action': action,
            'automaticRetry': False, 'write_eligible': False}


def persist(path, value, project):
    """Reuse the project persistence service unchanged; validate scope first."""
    project, path = Path(project).resolve(strict=True), Path(path).resolve()
    if not inside(project, REPO / 'project') or not inside(path, project) or path == project:
        raise ValueError('Course checkpoint must stay in the selected project')
    writer = shared('course_project_writer', 'core/project-mgmt/project-workspace-initializer/scripts/initialize_project_workspace.py')
    path.parent.mkdir(parents=True, exist_ok=True)
    # The unchanged core writer prepares the JSON; atomic promotion preserves
    # the prior checkpoint if a later write is interrupted.
    with tempfile.TemporaryDirectory(prefix='.course-checkpoint-', dir=path.parent) as folder:
        temporary = Path(folder) / 'checkpoint.json'
        writer.write_json(temporary, value)
        temporary.chmod(0o600)
        temporary.replace(path)


def start(request, receipt, accepted_at, *, submit_only=False, seconds=DEADLINE, submission=None):
    if type(seconds) is not int or not 1 <= seconds <= DEADLINE:
        raise ValueError('Use a positive monitoring deadline at most 30 minutes')
    if submission is not None:
        from course_submission import validate
        if validate(request, submission) != receipt or submission['accepted_at'] != accepted_at:
            raise ValueError('Monitoring requires the accepted same-session receipt')
        instant = timestamp(accepted_at)
        return {'binding': binding(request), 'row_id': safe_id(request['row_id']), 'receipt': deepcopy(receipt),
                'submission': deepcopy(submission), 'accepted_at': instant.isoformat(),
                'window_started_at': instant.isoformat(), 'deadline': (instant + timedelta(seconds=seconds)).isoformat(),
                'last_check': None, 'last_load': None, 'status': 'submit_only' if submit_only else 'monitoring',
                'automaticRetry': False}
    if (not isinstance(receipt, dict) or not str(receipt.get('RequestId', '')).isascii()
            or not str(receipt.get('RequestId', '')).isdecimal() or int(receipt['RequestId']) < 1
            or not isinstance(request.get('artifact_sha256'), str) or not re.fullmatch(r'[0-9a-f]{64}', request['artifact_sha256'])
            or receipt.get('archiveSha256') != request.get('artifact_sha256')
            or any(not isinstance(receipt.get(k), str) or not receipt[k].strip() for k in ('ContentId', 'dataSetName'))):
        raise ValueError('Accepted receipt for the exact immutable archive is required')
    instant = timestamp(accepted_at)
    return {'binding': binding(request), 'row_id': safe_id(request['row_id']), 'receipt': deepcopy(receipt),
            'accepted_at': instant.isoformat(), 'window_started_at': instant.isoformat(),
            'deadline': (instant + timedelta(seconds=seconds)).isoformat(), 'last_check': None,
            'last_load': None, 'status': 'submit_only' if submit_only else 'monitoring', 'automaticRetry': False}


def check_binding(request, state):
    if state.get('binding') != binding(request) or state.get('row_id') != request.get('row_id'):
        raise ValueError('Monitoring target, row or immutable archive changed')


def next_step(request, state, now):
    check_binding(request, state)
    if state['status'] != 'monitoring':
        return {'action': 'stop', 'reason': state['status'], 'automaticRetry': False}
    if now >= timestamp(state['deadline']):
        return {'action': 'stop', 'reason': 'timed_out', 'automaticRetry': False}
    anchor = timestamp(state['last_check'] or state['window_started_at'])
    wait = INTERVAL - (now - anchor).total_seconds()
    if wait > 0:
        return {'action': 'wait', 'seconds': min(wait, (timestamp(state['deadline']) - now).total_seconds())}
    return {'action': 'status', 'requestId': str(state['receipt']['RequestId']),
            'helper': 'core/data-loader/scripts/get_data_load_info.py', 'args': ['--status-only'], 'automaticRetry': False}


def record(request, state, load, checked_at):
    check_binding(request, state)
    result = deepcopy(state)
    if request.get('task') == 'manage-courses' and state.get('submission') is not None and load.get('status') != 'Not available yet':
        from course_load_result import validate
        validate(request, state['submission'], load, timestamp(checked_at))
    validate_load(request, state['receipt'], load, state['accepted_at'])
    instant = timestamp(checked_at)
    if timestamp(load['observedAt']) > instant or instant < timestamp(state['last_check'] or state['accepted_at']):
        raise ValueError('Out-of-order monitoring observation')
    result['last_check'] = instant.isoformat()
    # Retain the provider's correlation and count facts, never arbitrary responses.
    keys = ('environment', 'requestId', 'contentId', 'dataSetName', 'provider', 'providerExitCode', 'status', 'total', 'loaded', 'failed', 'observedAt')
    result['last_load'] = {k: deepcopy(load[k]) for k in keys if k in load}
    if request.get('task') == 'manage-courses' and state.get('submission') is not None and 'data_set_evidence' in load:
        result['last_load']['data_set_evidence'] = deepcopy(load['data_set_evidence'])
    for key in ('total', 'loaded', 'failed', 'providerExitCode'):
        value = result['last_load'].get(key)
        if not (type(value) is int or isinstance(value, str) and value.isascii() and value.isdecimal()):
            result['last_load'][key] = None
    statuses = ('Succeeded', 'Failed', 'Cancelled', 'Warning', 'Partially Succeeded', 'Accepted', 'In Progress', 'Unknown', 'Not available yet')
    if result['last_load'].get('status') not in statuses:
        result['last_load']['status'] = 'Unknown'
    terminal = load.get('status') in ('Succeeded', 'Failed', 'Cancelled', 'Warning', 'Partially Succeeded')
    if request.get('task') == 'manage-courses' and state.get('submission') is not None and load.get('status') == 'Succeeded':
        from course_load_result import completed
        terminal = completed(request, state['submission'], load, timestamp(checked_at))
    if state['status'] == 'monitoring' and terminal:
        result['status'] = 'terminal'
    return result


def stop(request, state, reason='stopped'):
    check_binding(request, state)
    if reason not in ('stopped', 'interrupted', 'timed_out'):
        raise ValueError('Invalid monitoring stop reason')
    return {**deepcopy(state), 'status': reason, 'fusion_cancelled': False, 'automaticRetry': False}


def resume(request, state, now, *, seconds=DEADLINE):
    check_binding(request, state)
    if type(seconds) is not int or not 1 <= seconds <= DEADLINE or state['status'] == 'terminal':
        raise ValueError('Resume requires a pending retained load and bounded window')
    return {**deepcopy(state), 'status': 'monitoring', 'window_started_at': now.isoformat(),
            'last_check': None, 'deadline': (now + timedelta(seconds=seconds)).isoformat(), 'automaticRetry': False}
