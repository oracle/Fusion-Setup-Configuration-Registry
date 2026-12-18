"""Owning-workflow guard around an existing Core Data Loader session.

No HTTP, authentication, source serialization, approval UI, or alternate loader.
Callbacks are trusted host functions, never names loaded from business input.
"""
from copy import deepcopy
from datetime import datetime, timezone, timedelta
import json
from pathlib import Path

from plan_guided_next_actions import resolve_controlled_next_task
from goal_task_completion import TASK_CODES, validate_pending_operation
from mutation_route_capabilities import select_capability_route
from goal_business_rules import goal_edit_permission_mapping, resolve_goal_edit_permission
from library_goal_native_identity import (validate as validate_native_identity,
                                         mark_dispatch, record_repair_terminal, reconcile)
from library_goal_reference_handoff import validate_capture
from goal_load_summary import build_business_summary

AREA = Path(__file__).resolve().parents[2]
ROOT = AREA.parents[2]
OWNERS = {
    'review-period/review-periods': 'REVIEW_PERIODS',
    'goal-plan/goal-plans': 'GOAL_PLANS',
    'performance-library-goals/goal-library': 'GOAL_LIBRARY',
    'development-library-goals/goal-library': 'GOAL_LIBRARY',
}


def validate_context(*, plan, task, control_inputs, node_results, rule_results,
                     preconditions):
    """Validate fresh owning-task evidence; Core independently binds source bytes."""
    owners = {str((AREA / owner / 'SKILL.md').relative_to(ROOT)): prefix
              for owner, prefix in OWNERS.items()}
    path = task.get('skill_path')
    if path not in owners or plan.get('skillPath') != path:
        raise ValueError('Exact Goal Management task owner is required')
    if (plan.get('taskValidationStatus') != 'ready'
            or plan.get('taskCode') != task.get('task_code')
            or plan.get('taskName') != task.get('task_name')
            or plan.get('sequence') != task.get('sequence')):
        raise ValueError('Missing, skipped, overridden or mismatched task guidance')
    control = resolve_controlled_next_task(requested_task=task, **control_inputs)
    if control.get('allowed') is not True:
        raise ValueError('Current Goal Management task is not authorized')
    if (control['execution_control'].get('completion_evidence_required')
            or (control['next_task']['task_code'] in TASK_CODES
                and control['next_task'].get('owner_verification') is not None)):
        validate_pending_operation(control['next_task'],
            control_inputs['configuration_plan_fingerprint'],
            (preconditions or {}).get('taskOperation'))
    expected = [r['file'] for r in plan['ruleResources']]
    if [r.get('source') for r in rule_results] != expected or any(
        r.get('status') != 'passed' or r.get('issues') != []
        or r.get('changes') != [] for r in rule_results
    ):
        raise ValueError('All task resources must pass; changed data requires a new Core session')
    registry = json.loads((ROOT / path).parent.joinpath('ora-resource/ora_rule_registry.json').read_text())
    selected = [t for t in registry['tasks'] if t['task_code'] == task['task_code']]
    if len(selected) != 1 or selected[0]['readiness']['status'] != 'ready':
        raise ValueError('Current task registry is not ready')
    graph = selected[0]
    nodes = {n['id']: n for n in graph['nodes']}
    current, visited = graph['start_node'], set()
    for result in node_results:
        if result.get('id') != current or current in visited:
            raise ValueError('Missing or out-of-order task node evidence')
        node = nodes[current]
        if not set(node['prerequisites']) <= visited or not result.get('evidence'):
            raise ValueError('Task node prerequisites or evidence missing')
        visited.add(current)
        current = node['transitions'].get(result.get('outcome'))
        if current is None:
            raise ValueError('Unsupported task node outcome')
    prefix = owners[path]
    terminal = prefix + ('.LOADER_READY' if prefix == 'REVIEW_PERIODS' else '.HDL_READY')
    required = {prefix + '.' + name for name in
                ('INTAKE', 'VALIDATE', 'DEPENDENCIES', 'LOOKUPS', 'DEFAULTS', 'DESIGN')}
    if current != terminal or not required <= visited:
        raise ValueError('Applicable business validation path is incomplete')
    if not {nodes[n]['source']['file'] for n in visited} <= set(expected):
        raise ValueError('Core rule plan omits an executed business-rule resource')
    if not isinstance(preconditions, dict) or not preconditions:
        raise ValueError('Fresh target, metadata and business preconditions are required')
    preconditions = deepcopy(preconditions)
    if prefix == 'GOAL_LIBRARY':
        runbook_id = preconditions.get('workerJourneyId')
        identity_stage = preconditions.get('nativeIdentityStage')
        identity_operation = identity_stage.get('operation') if isinstance(identity_stage, dict) else None
        narrow_follow_up = identity_operation in {'repair', 'activate'}
        if not runbook_id or not preconditions.get('sourceFingerprint'):
            raise ValueError('Complete Core captured Library Goal rows and active Run Book binding required')
        if narrow_follow_up:
            if preconditions.get('referenceCapture') or preconditions.get('capturedLibraryRows'):
                raise ValueError('Narrow native follow-up must not carry create references')
            proof_key = 'repairRead' if identity_operation == 'repair' else 'activationRead'
            proof = preconditions.get(proof_key)
            if not isinstance(proof, dict) or proof.get('environment') != preconditions.get('environment') or not proof.get('evidence_ref'):
                raise ValueError('Fresh exact native follow-up read required')
            try:
                verified = datetime.fromisoformat(proof['verifiedAt'].replace('Z', '+00:00'))
            except (KeyError, AttributeError, ValueError) as exc:
                raise ValueError('Timestamped native follow-up read required') from exc
            if verified.tzinfo is None or not timedelta(0) <= datetime.now(timezone.utc) - verified.astimezone(timezone.utc) <= timedelta(minutes=5):
                raise ValueError('Native follow-up read is stale or future-dated')
        else:
            capture = preconditions.get('referenceCapture')
            actual = preconditions.get('capturedLibraryRows')
            if not isinstance(capture, dict) or capture.get('provider') not in {'native_hdl', 'fscr_hdl'}:
                raise ValueError('Library Goal loader provider reference capture required')
            if not isinstance(actual, list) or not actual:
                raise ValueError('Complete Core captured Library Goal rows and active Run Book binding required')
            expected_variant = 'DEVELOPMENT' if 'development-library-goals/' in path else 'PERFORMANCE'
            run_id = str(runbook_id) + ':' + control_inputs['configuration_plan_fingerprint']
            preconditions['referenceCapture'] = validate_capture(capture,
                environment=preconditions.get('environment'), run_id=run_id,
                variant=expected_variant, actual_rows=actual)
    if prefix in {'GOAL_PLANS', 'REVIEW_PERIODS'}:
        from goal_object_references import validate_capture as validate_object_capture
        actual = preconditions.get('capturedObjectRows')
        capture = preconditions.get('objectReferenceCapture')
        if not isinstance(actual, list) or not actual or not preconditions.get('sourceFingerprint') or not preconditions.get('workerJourneyId'):
            raise ValueError('Complete Core captured object rows and active Run Book binding required')
        preconditions['objectReferenceCapture'] = validate_object_capture(capture,
            rows=actual, environment=preconditions.get('environment'),
            run_id=str(preconditions['workerJourneyId']) + ':' + control_inputs['configuration_plan_fingerprint'],
            providers={'native_hdl','fscr_hdl'})
        allowed_objects = {'review_period'} if prefix == 'REVIEW_PERIODS' else {'goal_plan','plan_goal','included_worker','excluded_worker','eligibility_profile','document_association','assignee','goal_task','goal_measurement','goal_target_outcome','goal_dff'}
        if set(capture['objects']) - allowed_objects: raise ValueError('Reference capture belongs to another task owner')
    identity = preconditions.get('nativeIdentityStage')
    if identity is not None:
        if prefix != 'GOAL_LIBRARY':
            raise ValueError('Native identity stages belong only to Library Goals')
        record_path = Path(identity['recordPath']).resolve()
        if not record_path.is_relative_to(ROOT / 'project'):
            raise ValueError('Native identity stages must be persisted in the project')
        record = json.loads(record_path.read_text())
        validate_native_identity(record)
        if record != identity.get('record'):
            raise ValueError('Persisted native stage differs from current preview')
        expected_type = 'DEVELOPMENT' if 'development-library-goals/' in path else 'PERFORMANCE'
        if record['binding']['type_code'] != expected_type:
            raise ValueError('Native stage belongs to another Library Goal owner')
        # Native evidence uses Core's environment name; capability routing
        # independently binds the configured server URL below.
        if record['binding']['environment'] != preconditions.get('environment'):
            raise ValueError('Native identity stage environment mismatch')
        operation = identity.get('operation')
        mark_dispatch(record, operation, 'preflight-only')
        if operation in {'repair', 'activate'}:
            proof = preconditions.get('repairRead' if operation == 'repair' else 'activationRead')
            if not isinstance(proof, dict) or not isinstance(proof.get('goal'), dict):
                raise ValueError('Fresh exact native follow-up read required')
            goal = dict(proof['goal'], business_verification='passed')
            current = reconcile(record, [goal], environment=preconditions['environment'],
                evidence_ref=proof['evidence_ref'],
                successful_create_ids=list(record.get('observed_ids', {}).values()),
                required_active=operation == 'activate',
                external_id_max_length=record['binding']['update_contract']['maxLength'])
            expected_stage = {'repair': 'repair_prepared', 'activate': 'activation_prepared'}[operation]
            if (current.get('stage') != expected_stage
                    or current.get('next_rows') != record.get('next_rows')):
                raise ValueError('Fresh goal no longer matches the narrow native follow-up')
        captured = identity.get('capturedSemanticRows') if operation == 'create' else identity.get('capturedNativeRows')
        expected_rows = record['binding']['rows'] if operation == 'create' else record.get('next_rows')
        if not identity.get('sourceFingerprint') or captured != expected_rows or not captured:
            raise ValueError('Core-captured rows differ from native identity stage')
    if prefix == 'GOAL_PLANS':
        proof = control['next_task'].get('owner_verification') or {}
        if proof.get('continuation') == 'plan_goal_association_pending':
            # Preserve the existing exact association checks in addition to the
            # complete operation evidence required by the common postcondition.
            if (not all(str(proof.get(key, '')).isdigit() and int(proof[key]) > 0
                        for key in ('goal_plan_id', 'library_goal_id'))
                    or str(preconditions.get('expectedPlanId')) != str(proof['goal_plan_id'])
                    or str(preconditions.get('expectedLibraryGoalId')) != str(proof['library_goal_id'])
                    or preconditions.get('nativePreflight') != 'passed'
                    or preconditions.get('nativeRows') != 2):
                raise ValueError('Goal Plans association differs from its verified exact target')
        # Host derives this inventory from the SAME Core capture, including an
        # explicit empty list for header-only work. Never reopen mutable files.
        capture = preconditions.get('goalPermissionCapture')
        if (not isinstance(capture, dict) or not capture.get('sourceFingerprint')
                or capture.get('complete') is not True
                or not isinstance(capture.get('rows'), list)):
            raise ValueError('Complete Core captured goal edit-permission inventory required')
        for record in capture['rows']:
            if record.get('operation') not in {'create', 'update', 'delete'}:
                raise ValueError('Captured goal operation must be resolved')
            if record['operation'] != 'create':
                continue
            field, codes = goal_edit_permission_mapping(capture, record.get('object'))
            desired = resolve_goal_edit_permission(record.get('requestedValues', {}))
            if record.get('values', {}).get(field) != codes[desired]:
                raise ValueError('Captured goal edit permission differs from resolved create intent')
    capability = preconditions.get('loaderCapabilityContext')
    if capability is not None:
        selected_route = select_capability_route(capability)
        if selected_route.get('route') != 'data_loader' or selected_route.get('status') != 'READY':
            raise ValueError('Loader capability evidence must select a supported loader')
        if capability.get('object') != str(Path(path).parent.relative_to(AREA.relative_to(ROOT))):
            raise ValueError('Loader capability owner differs from task')
        if capability.get('environment') != preconditions.get('serverUrl', '').rstrip('/'):
            raise ValueError('Loader capability environment differs from target')
        if preconditions.get('loaderBusinessObject') != selected_route['businessObject']:
            raise ValueError('Captured loader business object differs from selected provider')
        schemas = capability['candidates'][selected_route['provider']].get('providerSchemaEvidence')
        if schemas is not None and preconditions.get('capturedLoaderSchemas') != schemas:
            raise ValueError('Provider schema evidence differs from immutable Core capture')
    return deepcopy(dict(plan=plan, task=task, control_inputs=control_inputs,
                         node_results=node_results, rule_results=rule_results,
                         preconditions=preconditions))


class GuardedApproval:
    """One in-memory Core preview, refreshed immediately before approval dispatch.

send(command) uses the SAME retained Core session. refresh() re-evaluates the
captured records with fresh declared reads and returns validate_context kwargs.
The host presents Core's own preview and calls approve only after user approval.
"""
    def __init__(self, *, context, send, refresh):
        self._context = validate_context(**context)
        self._send, self._refresh = send, refresh
        self._preview_id = None
        self._consumed = False

    def preview(self):
        if self._preview_id is not None or self._consumed:
            raise ValueError('Preview already requested; start a new guarded session')
        try:
            summary = build_business_summary(self._context)
            self._send({'command': 'rules', 'ruleResults': deepcopy(self._context['rule_results'])})
            result = self._send({'command': 'preview'})
            if result.get('state') != 'awaiting_approval' or not result.get('previewId'):
                raise ValueError('Core did not return an approval preview')
            self._preview_id = result['previewId']
            # Separate informational sidecar; Core's Markdown and approval
            # envelope remain unchanged. The host displays the summary first.
            return dict(result, businessSummary=summary)
        except Exception:
            self._consumed = True
            self._send({'command': 'cancel'})
            raise

    def approve(self, preview_id):
        if self._consumed or self._preview_id is None or preview_id != self._preview_id:
            raise ValueError('Approval must identify the current unconsumed Core preview')
        self._consumed = True
        try:
            refreshed = validate_context(**self._refresh())
            # Narrow native follow-up reads carry a fresh observation time.
            # Compare the exact goal and every stable precondition, while
            # requiring each read to pass its own freshness check above.
            def stable(value):
                value = deepcopy(value)
                preconditions = value.get('preconditions', {})
                for key in ('repairRead', 'activationRead'):
                    preconditions.get(key, {}).pop('verifiedAt', None)
                capture = preconditions.get('objectReferenceCapture')
                if isinstance(capture, dict):
                    resolution = capture.get('resolution')
                    if isinstance(resolution, dict):
                        resolution.pop('verifiedAt', None)
                        for proof in resolution.get('evidence', {}).values():
                            if isinstance(proof, dict):
                                proof.pop('verifiedAt', None)
                return value
            if stable(refreshed) != stable(self._context):
                raise ValueError('Business preconditions changed; cancel and obtain a fresh preview')
        except Exception:
            self._send({'command': 'cancel'})
            raise
        identity = self._context['preconditions'].get('nativeIdentityStage')
        if identity is not None:
            # Save the uncertain-dispatch marker before Core may perform a write.
            # A later request ID is bound by the host, never inferred on failure.
            import os
            import tempfile
            path = Path(identity['recordPath']).resolve()
            pending = mark_dispatch(identity['record'], identity['operation'], preview_id)
            try:
                with tempfile.NamedTemporaryFile(mode='w', dir=path.parent, delete=False) as stream:
                    temp = Path(stream.name)
                    json.dump(pending, stream, indent=2)
                    stream.flush()
                    os.fsync(stream.fileno())
                os.replace(temp, path)
            except Exception:
                if 'temp' in locals():
                    temp.unlink(missing_ok=True)
                self._send({'command': 'cancel'})
                raise
        # Never retry or cancel after dispatch: an error here may be an uncertain write.
        result = self._send({'command': 'approve', 'previewId': preview_id})
        if (identity is not None and identity['operation'] == 'repair'
                and identity.get('coreSourceNames') == ['ContentItem.dat']
                and result.get('state') == 'failure' and result.get('stage') == 'ucm-upload'
                and result.get('confirmedUploads') == [] and result.get('submissionStarted') is True):
            # Core emitted its terminal event on this same session. For this
            # single native DAT route, an upload exception precedes initiation.
            # Persist only redacted outcome facts, never Markdown or payloads.
            current = json.loads(path.read_text())
            if current != pending:
                raise ValueError('Native dispatch changed before terminal result capture')
            outcome = record_repair_terminal(current, result,
                environment=self._context['preconditions']['environment'],
                preview_ref=preview_id, source_names=identity['coreSourceNames'],
                session_terminated=True, evidence_ref='Core terminal event for current repair dispatch')
            with tempfile.NamedTemporaryFile(mode='w', dir=path.parent, delete=False) as stream:
                temp = Path(stream.name)
                json.dump(outcome, stream, indent=2)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temp, path)
        return result
