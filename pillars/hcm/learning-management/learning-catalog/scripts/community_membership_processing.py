"""Community post-load ESS orchestration. Core owns all external transport.

The workflow presents preview() beside Core's unchanged load preview and retains
its explicit approval. continue_processing() automatically delegates the approved
envelope, tracks its receipt and rereads roles. Callbacks are the owning skill's
Core ESS and Community readback adapters, never arbitrary REST fallbacks.
"""
from copy import deepcopy
import json
import catalog_platform as platform_support
from pathlib import Path
import re
from community_parent_proposal import fingerprint, require
import community_execution_review as execution_review

JOB = 'JobDefinition://oracle/apps/ess/hcm/engagement/videoshare/ProcessUserAccessJob'
PAYLOAD = {'jobDefinitionId': JOB, 'application': 'EarHcmEss', 'product': 'PER',
           'description': 'Expansion execution type funnel job', 'requestParameters': [
               {'name': 'submit.argument3', 'paramType': 'STRING', 'value': 'ORA_WLF_ASSIGN_TYPE_EXPANSION'}]}
TASKS = {'manage-official-communities': ('Manage Official Communities', 'CUSTOM_OFFICIAL_COMMUNITIES'),
         'manage-topics': ('Manage Topics', 'CUSTOM_TOPICS'),
         'manage-categories': ('Manage Categories', 'CUSTOM_CATEGORIES')}
ROLES = {'required': 'ORA_CMNTY_REQUIRED_MEMBER', 'voluntary': 'ORA_CMNTY_REGULAR_MEMBER',
         'manager': 'ORA_CMNTY_MANAGER'}


def preview(target, task, operation, operation_ref, source_sha256):
    require(isinstance(target, dict) and set(target) == {'environment', 'origin'}
            and all(isinstance(v, str) and v.strip() for v in target.values()), 'Exact ESS target required.')
    require(task in TASKS and operation in ('add_member', 'add_manager'), 'ESS applies only to access additions.')
    require(isinstance(operation_ref, str) and operation_ref.strip(), 'Stable load operation reference required.')
    require(isinstance(source_sha256, str) and re.fullmatch('[a-f0-9]{64}', source_sha256), 'Captured source fingerprint required.')
    proposal = {'target': deepcopy(target), 'task': task, 'operation': operation,
                'operation_ref': operation_ref, 'source_sha256': source_sha256,
                'request_payload': deepcopy(PAYLOAD),
                'scope': 'Eligible pending Learning assignments across the environment; no community/person filter.',
                'trigger': 'successful_addition_with_pending_roles_and_no_existing_request',
                'execution_options': {'wait_seconds': 60, 'poll_interval_seconds': 10}}
    return {'proposal': proposal, 'proposal_sha256': fingerprint(proposal)}


def role_outcome(expected, roles, *, complete):
    """Exact requested parent/person/type matches; a successful ESS is insufficient."""
    require(complete is True and isinstance(roles, list), 'Complete role readback required.')
    require(isinstance(expected, list) and expected, 'Requested roles required.')
    keys = []
    for row in expected:
        require(isinstance(row, dict) and all(row.get(k) is not None for k in
                ('community_number', 'person_id', 'role')), 'Incomplete requested role.')
        key = tuple(str(row.get(k, '')) for k in ('community_number', 'person_id', 'role'))
        require(all(key) and key[2] in ROLES.values(), 'Exact parent, person and supported role required.')
        keys.append(key)
    require(len(set(keys)) == len(keys), 'Duplicate requested roles.')
    pending = []
    for key in keys:
        matches = [r for r in roles if tuple(str(r.get(k, '')) for k in
                   ('community_number', 'userAccessPersonId', 'userAccessType')) == key
                   and r.get('userAccessStatus') == 'ORA_ASSN_REC_ACTIVE']
        require(len(matches) <= 1, 'Ambiguous active role readback.')
        if not matches: pending.append(key)
    return {'status': 'verified' if not pending else 'pending', 'expected_count': len(keys),
            'active_count': len(keys)-len(pending)}


def handoff(saved, approval=None, checkpoint=None):
    """Prepare the same versioned Core envelope used by Learning Audience."""
    result = {'status': 'blocked', 'processing_status': 'not_run',
              'next_skill': 'core.fusion-api.ess-job-submitter'}
    require(saved.get('operation') in ('add_member', 'add_manager'), 'No ESS for removal/type change.')
    if saved.get('load_status') != 'succeeded' or saved.get('failed_rows') != 0:
        return {**result, 'reason': 'Load must finish successfully without failed rows.'}
    plan = preview(saved['target'], saved['task'], saved['operation'], saved['operation_ref'], saved['source_sha256'])
    review = execution_review.validate(saved, plan)
    state = checkpoint or {}
    if state and state.get('proposal_sha256') != plan['proposal_sha256']:
        return {**result, 'reason': 'Checkpoint belongs to another target or load.'}
    if saved.get('role_outcome', {}).get('status') == 'verified':
        return {**result, 'status': 'complete', 'processing_status': 'not_needed'}
    if state.get('request_id'):
        require(str(state['request_id']).isascii() and str(state['request_id']).isdecimal(), 'Invalid retained ESS request ID.')
        return {**result, 'status': 'resume_tracking', 'request_id': state['request_id']}
    if state:
        return {**result, 'reason': 'Submission intent exists without receipt; reconcile, never replay.'}
    if review and review['status'] == 'denied':
        return {**result, **execution_review.blocked(saved, plan, approval)}
    if saved.get('awaiting_profile') is True:
        return {**result, 'status': 'pending', 'processing_status': 'awaiting_profile',
                'reason': 'Saved criterion is visible; wait for its exact profile within the monitor deadline. '
                          'No reload or new ESS submission is authorized.'}
    if saved.get('pending_assignment_verified') is not True:
        return {**result, 'reason': 'Resolve missing, rejected or ambiguous assignment before ESS.'}
    if approval == {'decision': 'decline'}:
        return {**result, 'status': 'deferred'}
    lookup = saved.get('request_lookup', {})
    # Lookup failure is unknown, never an empty result or permission to submit.
    if (lookup.get('status') != 'complete' or lookup.get('target') != saved['target']
            or lookup.get('operation_ref') != saved['operation_ref'] or lookup.get('job_definition_id') != JOB):
        details = {key: lookup[key] for key in ('status', 'stage', 'http_status', 'error_category',
                   'exception_type', 'server_code', 'pages_read', 'requests_read', 'query_variant',
                   'elapsed_seconds', 'reason', 'validation_detail') if key in lookup}
        return {**result, 'reason': 'ESS lookup unavailable or incomplete; reconcile a known request.',
                'failure_class': lookup.get('failure_class', 'transport/environment'),
                'lookup_diagnostics': details}
    ids = lookup.get('active_request_ids')
    if (not isinstance(ids, list) or not all(isinstance(rid, str) for rid in ids)
            or len(set(ids)) != len(ids)):
        return {**result, 'reason': 'Malformed automatic ESS request inventory; reconcile before submission.'}
    if ids:
        require(all(isinstance(rid, str) and rid.isascii() and rid.isdecimal() for rid in ids),
                'Invalid automatic ESS request ID.')
        # Every returned ID has the same confirmed job/application/Expansion
        # identity. Observe an existing request and final roles; never add another.
        return {**result, 'status': 'resume_tracking', 'request_id': sorted(ids, key=int)[0],
                'existing_request_ids': ids}
    if lookup.get('submission_absence_confirmed') is not True:
        return {**result, 'reason': 'No active search results do not prove absence of an automatic submission.'}
    if approval != {'decision': 'approve', 'proposal_sha256': plan['proposal_sha256']}:
        return {**result, **plan, 'status': 'approval_required',
                'reason': 'Approve this follow-up with the load preview, or now if omitted; no duplicate approval.'}
    p = plan['proposal']; payload = p['request_payload']
    envelope = {'contract_version': '1.0', 'stage': 'approved_submission',
                'task': dict(zip(('task_name', 'task_code'), TASKS[p['task']])),
                'fusion_environment_context': p['target'], 'execution_options': p['execution_options'],
                'approval': {'explicit_submission_approval': True, 'approved_payload_sha256': fingerprint(payload)},
                'job_contract': {'job_definition_id': JOB, 'application': 'EarHcmEss'},
                'request_payload': payload,
                'audit_context': {k: p[k] for k in ('operation_ref', 'source_sha256', 'scope')}}
    validate_envelope(envelope, plan)
    return {**result, 'status': 'ready_for_core_submission', 'ess_delegation_contract': envelope}


def runtime_preflight():
    """Check the optional validator before any membership load side effects."""
    try:
        import jsonschema
    except ImportError as exc:
        raise RuntimeError('Community ESS requires jsonschema in the runner Python. '
                           'Install learning-catalog/requirements.txt in that environment '
                           'before starting or resuming the membership workflow.') from exc
    schema = Path(__file__).resolve().parents[5] / 'schemas/ess-delegation-contract.schema.json'
    jsonschema.validators.validator_for(json.loads(schema.read_text())).check_schema(json.loads(schema.read_text()))
    return jsonschema


def validate_envelope(envelope, plan):
    jsonschema = runtime_preflight()
    schema = Path(__file__).resolve().parents[5] / 'schemas/ess-delegation-contract.schema.json'
    jsonschema.validate(envelope, json.loads(schema.read_text()))
    p = plan['proposal']
    require(fingerprint(p) == plan['proposal_sha256'] and p['request_payload'] == PAYLOAD,
            'ESS proposal or payload changed.')
    require(envelope['request_payload'] == p['request_payload']
            and envelope['approval']['approved_payload_sha256'] == fingerprint(p['request_payload'])
            and envelope['fusion_environment_context'] == p['target']
            and envelope['job_contract'] == {'job_definition_id': JOB, 'application': 'EarHcmEss'}
            and envelope['execution_options'] == p['execution_options']
            and envelope['task'] == dict(zip(('task_name', 'task_code'), TASKS[p['task']]))
            and envelope['audit_context'] == {k: p[k] for k in ('operation_ref', 'source_sha256', 'scope')},
            'ESS envelope binding changed.')


def _checkpoint(path):
    require(path.parent.is_dir() and not path.is_symlink(), 'Existing private checkpoint directory required.')
    if not path.exists():
        return None
    value = json.loads(path.read_text())
    require(isinstance(value, dict), 'Malformed processing checkpoint.')
    return value


def _write_checkpoint(path, state):
    """Atomically retain a small redacted receipt with restrictive permissions."""
    import os
    import tempfile
    _checkpoint(path)
    fd, temporary = tempfile.mkstemp(prefix=path.name+'.', suffix='.tmp', dir=str(path.parent))
    try:
        with os.fdopen(fd, 'w') as handle:
            platform_support.protect_new_file(temporary)
            json.dump(state, handle); handle.flush(); os.fsync(handle.fileno())
        platform_support.replace(temporary, path)
        platform_support.sync_directory(path.parent)
    finally:
        if os.path.exists(temporary): os.unlink(temporary)


class _Lock:
    """Nonblocking local coordination; never hold a model turn waiting for a lock."""
    def __init__(self, path): self.path = Path(str(path)+'.lock')
    def __enter__(self):
        import os
        require(not self.path.is_symlink(), 'Unsafe processing lock path.')
        self.fd = platform_support.open_file(self.path, os.O_RDWR | os.O_CREAT, private=True)
        try: platform_support.lock_descriptor(self.fd)
        except BaseException:
            os.close(self.fd); raise
        return self
    def __exit__(self, *args):
        import os
        try: platform_support.lock_descriptor(self.fd, unlock=True)
        finally: os.close(self.fd)


def _processing_result(outcome, processing, request_id, diagnostics=None):
    result = {'request_id': request_id, 'role_outcome': outcome, 'processing': processing}
    if diagnostics: result['diagnostics'] = diagnostics
    if outcome['status'] == 'verified':
        return {**result, 'status': 'complete'}
    if processing.get('terminal') is True and processing.get('success') is False:
        return {**result, 'status': 'processing_failed', 'failure_class': 'process failed',
                'reason': 'ESS finished unsuccessfully; requested roles remain incomplete. Do not reload automatically.'}
    return {**result, 'status': 'pending',
            'reason': 'Requested roles are not all active; resume readback or the retained request, never resubmit automatically.'}


def continue_processing(saved, *, approval, checkpoint_path, submit, track, readback,
                        lookup=None, coordinator_path=None, outcome_evaluator=None):
    """Continue a verified load, reusing one broad request across local communities.

    The caller validates the accepted Core load receipt before calling. lookup is
    the complete Core-backed inventory adapter. coordinator_path must be shared by
    all local Community sessions for this environment/job/mode. Both state files
    contain only hashes and receipts, never rosters, tokens or approval material.
    """
    from community_membership_ess_lookup import diagnostic
    path = Path(checkpoint_path)
    try:
        _checkpoint(path)
        with _Lock(path):
            return _continue_locked(saved, approval=approval, path=path, submit=submit,
                track=track, readback=readback, lookup=lookup,
                coordinator_path=Path(coordinator_path) if coordinator_path else None,
                outcome_evaluator=outcome_evaluator)
    except BlockingIOError:
        return {'status': 'continuation_in_progress', 'reason': 'Another local continuation owns this processing operation; resume it.'}
    except (OSError, json.JSONDecodeError) as exc:
        return {'status': 'reconciliation_required', **diagnostic(exc, 'checkpoint'),
                'failure_class': 'artifact persistence', 'reason': 'Processing state could not be safely retained; no submission authorized.'}


def _continue_locked(saved, *, approval, path, submit, track, readback, lookup, coordinator_path,
                     observed_retries=0, outcome_evaluator=None):
    from contextlib import nullcontext
    from community_membership_ess_lookup import diagnostic
    state = _checkpoint(path)
    plan = preview(saved['target'], saved['task'], saved['operation'], saved['operation_ref'], saved['source_sha256'])
    scope = fingerprint({'target': saved['target'], 'job': JOB, 'mode': PAYLOAD['requestParameters'][0]['value']})
    if state and state.get('status') == 'existing_processing_finished':
        require(state.get('proposal_sha256') == plan['proposal_sha256']
                and state.get('submission_owner') == 'existing_request',
                'Finished processing checkpoint belongs to another operation.')
        # This operation has never submitted. A previously observed broad run
        # may have begun before this load; fresh discovery can authorize the
        # original approved continuation after that observed run has finished.
        state = None
    if state and not state.get('request_id') and coordinator_path:
        with _Lock(coordinator_path):
            shared = _checkpoint(coordinator_path)
            if (shared and shared.get('scope_sha256') == scope and shared.get('request_id')
                    and shared.get('owner_proposal_sha256') == plan['proposal_sha256']
                    and state.get('proposal_sha256') == plan['proposal_sha256']):
                state = {**state, 'status': 'tracking', 'request_id': shared['request_id'],
                         'submission_owner': 'this_operation'}
                _write_checkpoint(path, state)
    def observe():
        result = readback()
        require(result.get('target') == saved['target'] and result.get('operation_ref') == saved['operation_ref'],
                'Role readback belongs to another environment or operation.')
        return result
    def current_state():
        observed = observe()
        return {**saved, 'role_outcome': evaluate(observed),
                'pending_assignment_verified': observed.get('pending_assignment_verified', False),
                'awaiting_profile': observed.get('awaiting_profile', False),
                'readback_details': {key: observed[key] for key in ('row_outcomes', 'diagnostics') if key in observed}}
    def evaluate(observed):
        if outcome_evaluator is None:
            return role_outcome(saved['expected_roles'], observed['roles'], complete=observed['complete'])
        # A separately qualified native hierarchy adapter verifies its server
        # audience and active roles. Existing individual/list/group paths keep
        # the exact captured-person outcome above.
        result = outcome_evaluator(observed)
        require(isinstance(result, dict) and result.get('status') in ('verified', 'pending')
                and all(type(result.get(k)) is int and result[k] >= 0 for k in ('expected_count', 'active_count'))
                and result['active_count'] <= result['expected_count']
                and (result['status'] != 'verified' or result['active_count'] == result['expected_count']),
                'Invalid native audience verification outcome.')
        return result
    def with_readback(result):
        return {**result, 'role_outcome': current['role_outcome'], **current.get('readback_details', {})}
    try:
        current = current_state()
    except Exception as exc:
        return {'status': 'reconciliation_required', **diagnostic(exc, 'role_readback'),
                'reason': 'Membership readback failed; no new ESS submission authorized.'}
    # Already-active roles are sufficient even if process metadata is unavailable.
    # A retained receipt still belongs to its original proposal and cannot migrate.
    decision = handoff(current, approval, state)
    if decision['status'] in ('deferred', 'execution_review_blocked'): return with_readback(decision)
    if current['role_outcome']['status'] == 'verified' or state:
        if decision['status'] != 'resume_tracking': return with_readback(decision)
    elif current['pending_assignment_verified'] is not True or saved.get('load_status') != 'succeeded' or saved.get('failed_rows') != 0:
        return with_readback(decision)
    with (_Lock(coordinator_path) if coordinator_path else nullcontext()):
        shared = _checkpoint(coordinator_path) if coordinator_path else None
        adopted_own_receipt = False
        if shared:
            require(shared.get('scope_sha256') == scope, 'Shared ESS checkpoint belongs to a different environment/job/mode.')
        if (not state and shared and (shared.get('status') != 'terminal'
                or shared.get('owner_proposal_sha256') == plan['proposal_sha256'])):
            if not shared.get('request_id'):
                return {'status': 'reconciliation_required', 'reason': 'A local ESS submission has no retained receipt; reconcile it before any new dispatch.'}
            decision = {'status': 'resume_tracking', 'request_id': shared['request_id']}
            adopted_own_receipt = shared.get('owner_proposal_sha256') == plan['proposal_sha256']
        elif not state:
            # Refresh inside the local dispatch lock: another Community may have
            # submitted while this operation was waiting for its load/readback.
            try:
                if coordinator_path:
                    current = current_state()
                if current['role_outcome']['status'] != 'verified' and lookup is not None:
                    current['request_lookup'] = lookup()
                decision = handoff(current, approval)
            except Exception as exc:
                return {'status': 'reconciliation_required', **diagnostic(exc, 'ess_lookup'),
                        'reason': 'Processing lookup failed; no new ESS submission authorized.'}
        if decision['status'] not in ('ready_for_core_submission', 'resume_tracking'):
            return with_readback(decision)
        retained_request = (state or {}).get('request_id')
        if decision['status'] == 'ready_for_core_submission':
            state = {'proposal_sha256': plan['proposal_sha256'], 'status': 'submission_intent',
                     'submission_owner': 'this_operation'}
            # Write both intents before crossing the mutation boundary. If the
            # second write fails, the first still prevents replay after restart.
            _write_checkpoint(path, state)
            if coordinator_path:
                _write_checkpoint(coordinator_path, {'scope_sha256': scope, 'status': 'submission_intent',
                                                    'owner_proposal_sha256': plan['proposal_sha256']})
            try:
                receipt = submit(deepcopy(decision['ess_delegation_contract']))
                request_id = str(receipt['request_id'])
                require(request_id.isascii() and request_id.isdecimal(), 'Missing ESS receipt.')
            except Exception as exc:
                return {'status': 'submission_uncertain', **diagnostic(exc, 'ess_submit'),
                        'reason': 'Retain submission intent and reconcile receipt. Never replay this submission.'}
        else:
            request_id = str(decision['request_id'])
            require(request_id.isascii() and request_id.isdecimal(), 'Invalid retained ESS receipt.')
        submission_owner = ((state or {}).get('submission_owner', 'this_operation')
                            if state else 'this_operation' if adopted_own_receipt else 'existing_request')
        state = {'proposal_sha256': plan['proposal_sha256'], 'status': 'tracking', 'request_id': request_id,
                 'submission_owner': submission_owner,
                 'request_binding': {'job_definition_id': JOB, 'application': 'EarHcmEss',
                                     'mode': PAYLOAD['requestParameters'][0]['value']}}
        try:
            # Retain the shared receipt first so other local operations can safely
            # recover it even if this operation's checkpoint cannot be updated.
            if coordinator_path:
                owner = (plan['proposal_sha256'] if decision['status'] == 'ready_for_core_submission'
                         else (shared or {}).get('owner_proposal_sha256')
                         if (shared or {}).get('request_id') == request_id else None)
                may_update_shared = (decision['status'] == 'ready_for_core_submission' or not shared
                    or shared.get('request_id') == request_id
                    or (not retained_request and shared.get('status') == 'terminal'))
                if may_update_shared:
                    shared_receipt = {'scope_sha256': scope, 'status': 'tracking', 'request_id': request_id}
                    if owner: shared_receipt['owner_proposal_sha256'] = owner
                    _write_checkpoint(coordinator_path, shared_receipt)
            _write_checkpoint(path, state)
        except Exception as exc:
            return {'status': 'receipt_persistence_failed', 'request_id': request_id,
                    **diagnostic(exc, 'receipt_persistence'), 'failure_class': 'artifact persistence',
                    'reason': 'ESS receipt was accepted but could not be retained fully. Recover this exact request; never resubmit.'}
    diagnostics = []
    try:
        bound_adapter = getattr(track, '__self__', None)
        if isinstance(bound_adapter, CoreESS):
            bound_adapter.remember_receipt(request_id)
        processing = track(request_id)
        require(isinstance(processing, dict), 'Malformed ESS tracking result.')
    except Exception as exc:
        processing = {'status': 'unavailable', 'terminal': None, 'success': None}
        diagnostics.append(diagnostic(exc, 'ess_tracking'))
    # Never skip business verification because ESS tracking failed or was sparse.
    try:
        observed = observe()
        outcome = evaluate(observed)
        diagnostics.extend(observed.get('diagnostics', []))
    except Exception as exc:
        return {'status': 'reconciliation_required', 'request_id': request_id, 'processing': processing,
                'diagnostics': diagnostics+[diagnostic(exc, 'role_readback')],
                'reason': 'Membership readback failed; resume the retained request and readback.'}
    if coordinator_path and processing.get('terminal') is True:
        try:
            with _Lock(coordinator_path):
                shared = _checkpoint(coordinator_path)
                if shared and shared.get('scope_sha256') == scope and shared.get('request_id') == request_id:
                    _write_checkpoint(coordinator_path, {**shared, 'status': 'terminal'})
        except Exception as exc:
            diagnostics.append({**diagnostic(exc, 'coordinator_persistence'), 'failure_class': 'artifact persistence'})
    if (processing.get('terminal') is True and outcome['status'] != 'verified'
            and state['submission_owner'] == 'existing_request'):
        try:
            _write_checkpoint(path, {**state, 'status': 'existing_processing_finished'})
        except Exception as exc:
            return {'status': 'receipt_persistence_failed', 'request_id': request_id,
                    **diagnostic(exc, 'observed_request_persistence'), 'failure_class': 'artifact persistence',
                    'reason': 'Retain the observed completed request before considering this operation\'s approved continuation.'}
        if observed_retries < 1 and lookup is not None:
            return _continue_locked(saved, approval=approval, path=path, submit=submit,
                track=track, readback=readback, lookup=lookup, coordinator_path=coordinator_path,
                observed_retries=observed_retries+1, outcome_evaluator=outcome_evaluator)
    result = _processing_result(outcome, processing, request_id, diagnostics)
    if 'row_outcomes' in observed: result['row_outcomes'] = observed['row_outcomes']
    return result


class CoreESS:
    """Bound bridge to Core's documented importable API, with envelope validation.

    Construct with properties/token from the selected Core authentication route.
    Never serialize these credentials. Use submit/track as continuation callbacks.
    """
    def __init__(self, props, token, plan):
        from community_create_resolver import module
        self.core = module('community_processing_core_ess', 'core/fusion-api/ess-job-submitter/scripts/ess_job_submitter.py')
        self.props, self.token, self.plan = props, token, deepcopy(plan)
        self.bound_requests = set()
        self._bound()

    def _bound(self):
        from urllib.parse import urlsplit
        target = self.plan['proposal']['target']
        origin = urlsplit(self.props.get('_fusion_base_url', self.props.get('restBaseUrl', '')))
        require(target == {'environment': self.props.get('environment'),
                           'origin': f'{origin.scheme}://{origin.netloc}'}, 'ESS target differs from authenticated environment.')
        self.core.request_context(self.props, self.token)

    def submit(self, envelope):
        self._bound()
        validate_envelope(envelope, self.plan)
        response = self.core.submit_job_request(self.props, self.token, deepcopy(envelope['request_payload']))
        request_id = str(self.core.extract_request_id(response.body, response.headers))
        self.remember_receipt(request_id)
        return {'request_id': request_id}

    def remember_receipt(self, request_id):
        """Bind a receipt recovered from this continuation's validated checkpoint."""
        from community_membership_ess_lookup import request_id as valid_id
        request_id = valid_id({'requestId': request_id})
        if not hasattr(self, 'bound_requests'): self.bound_requests = set()
        self.bound_requests.add(request_id)

    def track(self, request_id):
        self._bound()
        options = self.plan['proposal']['execution_options']
        # The session host owns the bounded continuation loop. Read one Core
        # snapshot here so a single call cannot hide a long nested polling loop.
        status = self.core.get_job_request(self.props, self.token, request_id,
            fields=None, timeout=min(30, options['wait_seconds'])).body
        from community_membership_ess_lookup import request_identity, request_id as valid_id, status_flags
        bound = str(request_id) in getattr(self, 'bound_requests', set())
        if status.get('requestId', status.get('id')) is not None or not bound:
            require(valid_id(status) == str(request_id), 'ESS status belongs to a different request.')
        request_identity(status, job=JOB, application='EarHcmEss', mode=PAYLOAD['requestParameters'][0]['value'],
                         own_receipt=bound)
        flags = status_flags(self.core, status)
        # Free-form server descriptions/errors can echo source data. Only
        # process identifiers and machine states enter redacted project evidence.
        raw_summary = self.core.summarize_status(status)
        summary = {key: raw_summary[key] for key in
                   ('requestId', 'jobDefinitionId', 'state', 'processPhase', 'cause',
                    'completedTime', 'elapsedTime', 'terminal', 'success') if key in raw_summary}
        summary.update(flags)
        return {'request_id': str(request_id), 'status': summary,
                **flags}

    def lookup(self):
        """Read full job inventory through Core, preserving explicit paging evidence."""
        from community_membership_ess_lookup import lookup
        self._bound()
        p = self.plan['proposal']
        result = lookup(self.core, self.props, self.token, target=p['target'],
            operation_ref=p['operation_ref'], job=JOB, application='EarHcmEss',
            mode=PAYLOAD['requestParameters'][0]['value'])
        if result['status'] == 'complete':
            for rid in result['active_request_ids']: self.remember_receipt(rid)
        return result

    def recent(self, since_minutes=60):
        """Keep Core's lookup; do not turn errors/truncated searches into absence.

        A known request can always be tracked directly without this collection
        lookup. An empty recent result still needs automatic-trigger reconciliation.
        """
        from community_create_resolver import module
        recent = module('learning_common_ess_recent',
            'pillars/hcm/learning-management/learning-management-common/scripts/learning_ess_recent.py')
        self._bound()
        try:
            result = recent.recent_requests(self.core, self.props, self.token,
                job_definition=JOB, since_minutes=since_minutes, timeout=60)
            return {'status': 'requires_reconciliation', 'core_result': result}
        except Exception as exc:
            from community_membership_ess_lookup import diagnostic
            return {'status': 'unknown', **diagnostic(exc, 'ess_recent_lookup'),
                    'reason': 'Core recent-request lookup failed; retain known IDs or reconcile in Scheduled Processes. No submission authorized.',
                    'submission_absence_confirmed': False}
