"""Durable SPL monitoring and row checkpoints. No submission or write replay.

The Catalog's existing monitor primitives are task-neutral and continue to use
the unchanged core status helper. Persist every transition before external work.
"""
from copy import deepcopy
from datetime import timedelta
from urllib.parse import urlsplit

from catalog_access import binding, fingerprint, MAX_AGE
from course_parent_readback import succeeded, timestamp
from course_run_state import (INTERVAL, DEADLINE, safe_id, persist, start as _start, check_binding,
                              next_step as _next_step, record as _record, stop, resume as _resume)

ESS_PROVIDER = 'core.fusion-api.ess-job-submitter'
ESS_TERMINAL = frozenset({'SUCCEEDED', 'ERROR', 'WARNING', 'CANCELLED', 'CANCELED', 'EXPIRED'})
LOAD_TERMINAL = frozenset({'Succeeded', 'Failed', 'Cancelled', 'Warning', 'Partially Succeeded'})
OPERATOR_INVENTORY = 'operator_inventory_v1'


def request_id(value):
    if type(value) not in (str, int) or not str(value).isascii() or not str(value).isdecimal() or int(value) < 1:
        raise ValueError('SPL-ESS: positive request identity required')
    return str(int(value))


def observe_ess_request(request, selected_id, raw, observed_at, *, reader_target):
    """Sanitize an existing Core --request-id read, never infer child relationships."""
    expected = {k: request[k] for k in ('host', 'environment', 'principal', 'runbook_ref')}
    result, audit = raw.get('execution_result', {}), raw.get('audit_summary', {})
    payload = result.get('status_payload') or result.get('status') or {}
    key = request_id(selected_id)
    if (reader_target != expected or result.get('submitted') is not False or audit.get('submitted') is not False
            or audit.get('environment') != request['environment']
            or audit.get('rest_host') != urlsplit(request['host']).netloc
            or any(request_id(v) != key for v in (result.get('requestId'), audit.get('requestId'), payload.get('requestId')))):
        raise ValueError('SPL-ESS: exact read-only Core request and target required')
    timestamp(observed_at)
    return {'provider': ESS_PROVIDER, 'binding': binding(request), 'request_id': key,
            'observed_at': observed_at, 'state': str(payload.get('state') or '').upper()}


def attested_ids(state, attestation, instant):
    """Validate enumeration before invoking any individual request reader."""
    root = request_id(state['receipt']['RequestId'])
    declared = timestamp(attestation.get('declared_at'))
    if (attestation.get('source') != 'operator' or attestation.get('complete') is not True
            or not isinstance(attestation.get('statement'), str) or not attestation['statement'].strip()
            or not isinstance(attestation.get('source_reference'), str) or not attestation['source_reference'].strip()
            or request_id(attestation.get('root_request_id')) != root
            or not timestamp(state['accepted_at']) <= declared <= instant):
        raise ValueError('SPL-ESS: attributable complete operator inventory for this receipt required')
    ids = attestation.get('request_ids')
    if not isinstance(ids, list) or not ids:
        raise ValueError('SPL-ESS: complete operator IDs required')
    ids = list(map(request_id, ids))
    previous = {request_id(r['request_id']) for r in state.get('ess_execution', {}).get('requests', [])}
    if len(ids) != len(set(ids)) or root not in ids or not previous <= set(ids):
        raise ValueError('SPL-ESS: duplicate, missing root or disappearing known request')
    return ids


def operator_execution(request, state, evidence, observed_at, load_observed_at):
    """Operator enumerates the complete set; Core independently supplies states.

    This contract qualifies settlement, not hierarchy discovery or load success.
    The retained statement is an attestation, never executable instructions.
    """
    instant, earliest = timestamp(observed_at), timestamp(load_observed_at)
    root = request_id(state['receipt']['RequestId'])
    attestation = evidence.get('attestation', {})
    ids = attested_ids(state, attestation, instant)
    declared = timestamp(attestation['declared_at'])
    observations = evidence.get('observations')
    if (evidence.get('binding') != binding(request) or evidence.get('receipt') != state['receipt']
            or request_id(evidence.get('request_id')) != root or not isinstance(observations, list)):
        raise ValueError('SPL-ESS: exact receipt binding and individual Core observations required')
    nodes = {}
    for row in observations:
        key, seen_at = request_id(row.get('request_id')), timestamp(row.get('observed_at'))
        if (key in nodes or key not in ids or row.get('provider') != ESS_PROVIDER
                or row.get('binding') != binding(request)
                or not max(earliest, declared, timestamp(state.get('last_check') or state['accepted_at'])) <= seen_at <= instant
                or instant - seen_at > MAX_AGE):
            raise ValueError('SPL-ESS: missing, stale or misbound individual Core observation')
        nodes[key] = {'request_id': key, 'state': str(row.get('state') or '').upper(), 'observed_at': row['observed_at']}
    if set(nodes) != set(ids):
        raise ValueError('SPL-ESS: every inventoried request needs its own Core read')
    settled = all(row['state'] in ESS_TERMINAL for row in nodes.values())
    return {'kind': OPERATOR_INVENTORY, 'status': 'settled' if settled else 'pending',
            'successful': settled and all(row['state'] == 'SUCCEEDED' for row in nodes.values()),
            'request_id': root, 'observed_at': observed_at, 'requests': list(nodes.values()),
            'attestation': deepcopy(attestation), 'state_provider': ESS_PROVIDER,
            'hierarchy_discovered': False, 'receipt_fingerprint': fingerprint(state['receipt'])}


def collect_operator_execution(request, monitor, attestation, reader, clock, *, reader_target):
    """Read only explicit attested IDs; reader is the existing Core status owner."""
    check_binding(request, monitor)
    if reader_target != {k: request[k] for k in ('host', 'environment', 'principal', 'runbook_ref')}:
        raise ValueError('SPL-ESS: selected reader target differs before inventory reads')
    ids = attested_ids(monitor, attestation, clock())
    observations = [observe_ess_request(request, key, reader(request_id(key)), clock().isoformat(),
                                       reader_target=reader_target) for key in ids]
    return {'kind': OPERATOR_INVENTORY, 'binding': binding(request), 'receipt': deepcopy(monitor['receipt']),
            'request_id': monitor['receipt']['RequestId'], 'attestation': deepcopy(attestation),
            'observations': observations}


def start(request, receipt, accepted_at, *, submission=None, **options):
    if submission is not None:
        from self_paced_load_session import validate_record
        if (validate_record(request, submission) != receipt or submission['accepted_at'] != accepted_at
                or set(options) - {'seconds', 'submit_only'}):
            raise ValueError('SPL-SESSION: monitor must retain the accepted same-session receipt')
        seconds = options.get('seconds', DEADLINE)
        if type(seconds) is not int or not 1 <= seconds <= DEADLINE:
            raise ValueError('SPL-MONITOR: invalid deadline')
        instant = timestamp(accepted_at)
        result = {'binding': binding(request), 'row_id': safe_id(request['row_id']), 'receipt': deepcopy(receipt),
                  'accepted_at': accepted_at, 'window_started_at': accepted_at,
                  'deadline': (instant + timedelta(seconds=seconds)).isoformat(), 'last_check': None,
                  'last_load': None, 'status': 'submit_only' if options.get('submit_only') else 'monitoring',
                  'automaticRetry': False, 'submission': deepcopy(submission)}
    else:
        result = _start(request, receipt, accepted_at, **options)
    result.update(monitor_contract=4, ess_execution={'status': 'unknown', 'successful': False},
                  execution_settlement={'status': 'unknown'}, dataset_outcome=None, terminal_outcome=None)
    return result


def execution_evidence(request, state, evidence, observed_at, load_observed_at):
    """Assess a complete hierarchy from Core reads, not Core's success heuristic.

    The caller follows every returned child request through the declared ESS
    reader and supplies explicit child_request_ids (including empty lists).
    No job submission, cancellation or guessed child discovery occurs here.
    """
    if evidence is None:
        return {**deepcopy(state.get('ess_execution', {})), 'status': 'unknown', 'successful': False}
    if evidence.get('kind') == OPERATOR_INVENTORY:
        return operator_execution(request, state, evidence, observed_at, load_observed_at)
    if evidence.get('kind') not in (None, 'ess_hierarchy'):
        raise ValueError('SPL-ESS: unsupported settlement contract')
    instant = timestamp(observed_at)
    seen_at = timestamp(evidence['observed_at'])
    if (evidence.get('binding') != binding(request)
            or evidence.get('provider') != ESS_PROVIDER
            or str(evidence.get('request_id')) != str(state['receipt']['RequestId'])
            or evidence.get('complete') is not True
            or not timestamp(load_observed_at) <= seen_at <= instant
            or instant - seen_at > MAX_AGE
            or seen_at < timestamp(state.get('last_check') or state['accepted_at'])):
        raise ValueError('SPL-ESS: incomplete, stale or misbound execution evidence')
    records = evidence.get('requests')
    if not isinstance(records, list) or not records:
        raise ValueError('SPL-ESS: complete nonempty request hierarchy required')
    nodes = {}
    for row in records:
        key = str(row.get('request_id', ''))
        children = row.get('child_request_ids')
        if (not key.isascii() or not key.isdecimal() or int(key) < 1 or key in nodes
                or not isinstance(children, list)
                or any(type(v) not in (str, int) or not str(v).isascii()
                       or not str(v).isdecimal() or int(v) < 1 for v in children)
                or len(set(map(str, children))) != len(children)):
            raise ValueError('SPL-ESS: invalid identity or missing child enumeration')
        nodes[key] = {'request_id': key, 'state': str(row.get('state', '')).upper(),
                      'child_request_ids': list(map(str, children))}
    root, visited = str(state['receipt']['RequestId']), set()
    def visit(key):
        if key in visited or key not in nodes:
            raise ValueError('SPL-ESS: missing, repeated or cyclic child request')
        visited.add(key)
        for child in nodes[key]['child_request_ids']:
            visit(child)
    visit(root)
    previous = {r['request_id'] for r in state.get('ess_execution', {}).get('requests', [])}
    if visited != nodes.keys() or not previous <= visited:
        raise ValueError('SPL-ESS: disconnected or previously observed request missing')
    settled = all(row['state'] in ESS_TERMINAL for row in nodes.values())
    return {'status': 'settled' if settled else 'pending', 'successful': settled and
            all(row['state'] == 'SUCCEEDED' for row in nodes.values()),
            'observed_at': seen_at.isoformat(), 'requests': list(nodes.values()),
            'provider': ESS_PROVIDER, 'request_id': root}


def record(request, state, load, checked_at, *, ess=None, dispatched_at=None):
    result = _record(request, state, load, checked_at)
    if 'data_set_evidence' in load:
        result['last_load']['data_set_evidence'] = deepcopy(load['data_set_evidence'])
    if 'raw_status' in load:
        result['last_load']['raw_status'] = load['raw_status']
    execution = execution_evidence(request, state, ess, checked_at, load['observedAt'])
    result.update(monitor_contract=4, ess_execution=execution, dataset_outcome=result['last_load']['status'],
                  terminal_outcome=None)
    from self_paced_load_result import completed
    data_complete = completed(request, state['receipt'], load, state['accepted_at'], timestamp(checked_at), submission=state.get('submission'))
    # Observed pending/cancelled/error workers cannot disappear behind success.
    known_bad_workers = any(r['state'] != 'SUCCEEDED' for r in execution.get('requests', []))
    success = (data_complete and not known_bad_workers) or (
        execution['status'] == 'settled' and execution['successful'] and succeeded(result['last_load'])
        and not state.get('submission') and execution.get('kind') != OPERATOR_INVENTORY)  # historical Core hierarchy
    settled = success or execution['status'] == 'settled' and result['dataset_outcome'] in LOAD_TERMINAL
    result['execution_settlement'] = {'status': 'settled' if settled else 'unknown_or_pending',
                                    'source': 'complete_data_set' if data_complete and not known_bad_workers else execution.get('kind', 'ess_hierarchy'),
                                    'successful': success}
    if state['status'] in ('monitoring', 'terminal'):
        result['status'] = 'terminal' if settled else 'monitoring'
    if settled:
        result['status'] = 'terminal'
        result['terminal_outcome'] = ('succeeded' if success else 'failed'
            if result['dataset_outcome'] != 'Succeeded' or not execution['successful'] else 'unverified')
    if dispatched_at is not None:
        dispatch = timestamp(dispatched_at)
        if not timestamp(state['last_check'] or state['accepted_at']) <= dispatch <= timestamp(load['observedAt']):
            raise ValueError('SPL-POLL: request dispatch is outside the observation interval')
        result['last_dispatch'] = dispatch.isoformat()
    return result


def resume(request, state, now, *, seconds=DEADLINE):
    # A legacy data-set-only terminal checkpoint does not establish ESS settlement.
    if is_settled(state):
        raise ValueError('SPL execution is already settled; use retained readback, never replay')
    retained = deepcopy(state)
    if retained['status'] == 'terminal':
        retained['status'] = 'interrupted'
    return _resume(request, retained, now, seconds=seconds)


def is_settled(monitor):
    return (monitor.get('execution_settlement', {}).get('status') == 'settled'
            or monitor.get('ess_execution', {}).get('status') == 'settled') and monitor.get('dataset_outcome') in LOAD_TERMINAL


def next_step(request, state, now):
    """Prioritize due status reads; expose lateness without fabricating poll times."""
    scheduling = deepcopy(state)
    # Schedule from actual dispatch, not completion: slow reads must not add
    # another 30 seconds. The attached loop performs one synchronous poll only.
    scheduling['last_check'] = state.get('last_dispatch') or state.get('last_check')
    result = _next_step(request, scheduling, now)
    if result['action'] == 'status':
        due = timestamp(scheduling['last_check'] or state['window_started_at']) + timedelta(seconds=INTERVAL)
        result.update(due_at=due.isoformat(), dispatched_at=None,
                      overdue_seconds=max(0, (now - due).total_seconds()),
                      priority='before_reports_or_preparation')
    return result


def batch(requests, *, failure_policy='stop_on_uncertainty'):
    if failure_policy not in ('stop_on_uncertainty', 'continue_independent'):
        raise ValueError('SPL batch requires a supported failure policy')
    rows, identities = {}, set()
    for request in requests:
        if request.get('task') != 'manage-self-paced-learning':
            raise ValueError('SPL batch requires SPL requests only')
        row = safe_id(request.get('row_id'))
        from self_paced_create_linkage import attempt_identity
        identity = (request['environment'], request['host'], attempt_identity(request))
        if row in rows or identity in identities or not identity[-1]:
            raise ValueError('SPL batch requires unique row IDs and item identities')
        identities.add(identity)
        rows[row] = {'binding': binding(request), 'status': 'prepared', 'monitor': None, 'verification': None,
                     'automaticRetry': False, 'item_identity': list(identity)}
    if not rows:
        raise ValueError('SPL batch requires selected rows')
    return {'source': 'self_paced_run_state.batch', 'requests_fingerprint': fingerprint(requests),
            'rows': rows, 'automaticRetry': False, 'failure_policy': failure_policy}


def selected(checkpoint, request):
    row = checkpoint['rows'][safe_id(request['row_id'])]
    if row['binding'] != binding(request):
        raise ValueError('SPL checkpoint request, artifact or target changed')
    return row


def before_submission(checkpoint, request, *, project_rows):
    """Persist uncertainty BEFORE invoking the separately approved core executor."""
    result = deepcopy(checkpoint)
    row = selected(result, request)
    if not isinstance(project_rows, list):
        raise ValueError('SPL requires the reconciled project-wide row inventory before submission')
    from self_paced_create_linkage import attempt_identity
    identity = (request['environment'], request['host'], attempt_identity(request))
    for prior in project_rows:
        # project_rows contains every current attempted row, including other batches.
        if not isinstance(prior, dict) or not all(k in prior for k in ('environment', 'host', 'status', 'monitor')):
            raise ValueError('SPL project-wide row inventory is incomplete')
        prior_key = prior.get('attempt_identity') or ('number:' + prior['object_key'] if prior.get('object_key') else None)
        if (any(not isinstance(prior[k], str) or not prior[k].strip()
                for k in ('environment', 'host', 'status'))
                or not isinstance(prior_key, str) or not prior_key.strip()):
            raise ValueError('SPL project-wide row inventory has an unresolved target or item identity')
        stop_all = result.get('failure_policy', 'continue_independent') == 'stop_on_uncertainty'
        if ((prior['environment'], prior['host'], prior_key) != identity
                and not (stop_all and prior['status'] == 'submission_uncertain')):
            continue
        monitor = prior['monitor'] or {}
        if (prior['status'] == 'submission_uncertain' or
                not is_settled(monitor)):
            raise ValueError('SPL item has an outstanding or uncertain execution; resume its receipt before another write')
    for value in result['rows'].values():
        if value['status'] == 'submission_uncertain' and (
                result.get('failure_policy', 'continue_independent') == 'stop_on_uncertainty'
                or not value.get('item_identity') or tuple(value['item_identity']) == identity):
            raise ValueError('SPL item has an uncertain submission; recover its receipt before further writes')
    if row['status'] != 'prepared':
        raise ValueError('SPL row already attempted; retrieve its receipt, never replay automatically')
    row['status'] = 'submission_uncertain'
    return result


def accepted(checkpoint, request, receipt, accepted_at, *, submit_only=False, submission=None):
    result = deepcopy(checkpoint)
    row = selected(result, request)
    if row['status'] != 'submission_uncertain':
        raise ValueError('SPL acceptance must follow the retained submission attempt')
    row['monitor'] = start(request, receipt, accepted_at, submit_only=submit_only, submission=submission)
    row['status'] = row['monitor']['status']
    return result


def progress(checkpoint, request, monitor, verification=None):
    result = deepcopy(checkpoint)
    row = selected(result, request)
    if row['monitor'] is None or row['status'] == 'verified':
        raise ValueError('SPL progress requires the existing uncompleted receipt')
    check_binding(request, monitor)
    if monitor['receipt'] != row['monitor']['receipt'] or monitor['accepted_at'] != row['monitor']['accepted_at']:
        raise ValueError('SPL progress cannot replace the accepted receipt')
    row.update(monitor=deepcopy(monitor), status=monitor['status'])
    if verification is not None:
        # The result must come from self_paced_readback.assess in the workflow.
        if (verification.get('binding') != binding(request)
                or verification.get('receipt_fingerprint') != fingerprint(monitor['receipt'])
                or verification.get('load_fingerprint') != fingerprint(monitor['last_load'])):
            raise ValueError('SPL verification differs from this row, receipt or latest load')
        if verification.get('outcome') == 'VERIFIED' and monitor.get('terminal_outcome') != 'succeeded':
            raise ValueError('SPL verification cannot pass an unsettled or unsuccessful ESS execution')
        row['verification'] = deepcopy(verification)
        if (verification.get('outcome') == 'VERIFIED' and monitor['status'] == 'terminal'
                and monitor.get('terminal_outcome') == 'succeeded' and succeeded(monitor['last_load'])):
            row['status'] = 'verified'
    return result


def summary(checkpoint):
    return {'rows': [{'row_id': k, 'status': v['status'], 'receipt': deepcopy((v.get('monitor') or {}).get('receipt')),
                      'verification': deepcopy(v.get('verification'))} for k, v in checkpoint['rows'].items()],
            'automaticRetry': False, 'resumable': True,
            'next_action': 'Retain verified rows; resume status/readback by receipt; resolve uncertain submissions with the core owner'}
