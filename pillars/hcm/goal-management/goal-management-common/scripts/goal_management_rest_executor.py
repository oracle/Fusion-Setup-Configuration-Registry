"""Goal Management offline mutation validation and read-only Core transport.

Import from the owning task workflow. Direct mutation execution is disabled; writes require core.data-loader.
Fresh business validation and verification are callbacks from that workflow,
not booleans or executable module names accepted from an input document.
"""
from __future__ import annotations

from copy import deepcopy
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import unquote, urlsplit

from plan_guided_next_actions import resolve_controlled_next_task
from goal_task_completion import TASK_CODES, validate_pending_operation
from goal_management_route_selector import rest_mutation_policy, batch_record_counts
from library_goal_reference_handoff import validate_capture

ROOT = Path(__file__).resolve().parents[5]
AREA = ROOT / 'pillars/hcm/goal-management'
CORE = ROOT / 'core/fusion-api/rest-api-client/scripts'
OWNERS = {
    'goal-plan/goal-plans': {'goalPlans', 'performanceGoalsV2', 'goalPlanAssignees'},
    'review-period/review-periods': {'reviewPeriods'},
    'performance-library-goals/goal-library': {'libraryGoals'},
    'development-library-goals/goal-library': {'libraryGoals'},
}
HEADERS = {'Content-Type', 'Accept', 'If-Match', 'REST-Framework-Version', 'Effective-Of'}


def read_goal_management_resource(path, query=()):
    """Read one Goal Management resource through the declared Core client."""
    if (not isinstance(path, str)
            or not re.fullmatch(r'/hcmRestApi/resources/(latest|\d+(?:\.\d+)*)/'
                                r'(goalPlans|performanceGoalsV2|libraryGoals)(/[^?#\\\s]+)?', path)
            or any(part in {'.', '..'} for part in unquote(path).split('/'))):
        raise ValueError('Unsupported Goal Management read path')
    if (not isinstance(query, (list, tuple))
            or any(not isinstance(item, (list, tuple)) or len(item) != 2
                   or not all(isinstance(value, str) and '\r' not in value and '\n' not in value
                              for value in item) for item in query)):
        raise ValueError('Goal Management read query must contain safe string pairs')
    command = [sys.executable, str(CORE / 'fusion_rest_client.py'), path, '--method', 'GET']
    for key, value in query:
        command.extend(['--query', f'{key}={value}'])
    command.append('--no-open-browser')
    result = subprocess.run(command, cwd=ROOT, text=True, capture_output=True,
                            timeout=120, check=False)
    if result.returncode:
        raise ValueError('Core Goal Management read failed: ' + result.stderr.strip()[:300])
    payload = json.loads(result.stdout)
    if not isinstance(payload, dict):
        raise ValueError('Core Goal Management read did not return an object')
    return payload


def read_library_goal_primary_key(goal_id):
    """Read one Library Goal through the declared Core REST client.

    This narrow owner read supports guarded post-HDL identity verification;
    it never selects a mutation transport or sends a write.
    """
    if not str(goal_id).isdigit() or int(goal_id) < 1:
        raise ValueError('Positive returned GoalId required')
    payload = read_goal_management_resource(
        '/hcmRestApi/resources/latest/libraryGoals',
        [('finder', f'PrimaryKey;GoalId={goal_id}'), ('fields', '*')])
    if not isinstance(payload, dict) or payload.get('hasMore') is True or len(payload.get('items', [])) != 1:
        raise ValueError('Core Library Goal PrimaryKey read is ambiguous')
    return payload['items'][0]


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def _owner(task):
    path = Path(task['skill_path'])
    choices = {str((AREA / key / 'SKILL.md').relative_to(ROOT)): key for key in OWNERS}
    if str(path) not in choices:
        raise ValueError('Unsupported Goal Management mutation owner')
    text = (ROOT / path).read_text()
    for field in ('task_code', 'task_name', 'offering', 'functional_area'):
        match = re.search(r'^' + field + r':\s*"([^"]+)"', text, re.M)
        if not match or task.get(field) != match[1]:
            raise ValueError('Resolved task does not match its owning manifest')
    return choices[str(path)]


def _control(task, control_inputs, preconditions):
    result = resolve_controlled_next_task(requested_task=task, **control_inputs)
    if result.get('allowed') is not True:
        raise ValueError('Goal Management execution control is blocked')
    if result['next_task']['skill_path'] != task['skill_path']:
        raise ValueError('Execution control selects another skill')
    if (result['execution_control'].get('completion_evidence_required')
            or (result['next_task']['task_code'] in TASK_CODES
                and result['next_task'].get('owner_verification') is not None)):
        validate_pending_operation(result['next_task'],
            control_inputs['configuration_plan_fingerprint'], preconditions.get('taskOperation'))
    return result['execution_control_fingerprint']


def _request(request, owner):
    if set(request) != {'method', 'url', 'headers', 'body'}:
        raise ValueError('Request must contain exactly method, url, headers and body')
    if request['method'] not in {'POST', 'PUT', 'PATCH', 'DELETE'}:
        raise ValueError('Only mutations belong in this handoff')
    parsed = urlsplit(request['url'])
    decoded = unquote(parsed.path)
    if (parsed.scheme != 'https' or not parsed.hostname or parsed.username or parsed.password
            or parsed.query or parsed.fragment or '\\' in decoded
            or any(c in request['url'] for c in '\r\n\t ')
            or any(part in {'.', '..'} for part in decoded.split('/'))
            or decoded.count('/') != parsed.path.count('/') or '%' in decoded):
        raise ValueError('Unsafe Goal Management request URL')
    match = re.fullmatch(r'/hcmRestApi/resources/(latest|\d+(?:\.\d+)*)(/.*)?', decoded)
    if not match:
        raise ValueError('Request must use a current HCM resource root')
    headers = request['headers']
    if (not isinstance(headers, dict) or set(headers) - HEADERS
            or any(not isinstance(v, str) or '\r' in v or '\n' in v for v in headers.values())):
        raise ValueError('Unsupported mutation headers; credentials belong to core')
    if headers.get('If-Match') == '*':
        raise ValueError('Wildcard concurrency is not supported')
    relative = match[2] or '/'
    body = request['body']
    if relative == '/':
        if (request['method'] != 'POST' or headers.get('Content-Type') != 'application/vnd.oracle.adf.batch+json'
                or not isinstance(body, dict) or set(body) != {'parts'} or not body['parts']):
            raise ValueError('Only an existing validated ADF batch may use the resource root')
        for part in body['parts']:
            path = part.get('path', '')
            if (not re.fullmatch(r'/(goalPlans|reviewPeriods|libraryGoals|performanceGoalsV2)(/[^?#\\\s]+)?', path)
                    or any(p in {'.', '..', 'action'} for p in unquote(path).split('/'))
                    or '%' in path or part.get('operation') not in {'create', 'update', 'delete'}):
                raise ValueError('Unsupported Goal Management batch part')
    elif relative.split('/')[1] not in OWNERS[owner]:
        raise ValueError('Request resource belongs to another task')
    if '/action/' in relative and relative not in {
        '/goalPlans/action/importGoals', '/goalPlans/action/essProcessTrigger',
        '/goalPlanAssignees/action/batchDelete',
        '/goalPlans/action/findByAdvancedSearchQuery',
        '/goalPlanAssignees/action/findByAdvancedSearchQuery',
        '/reviewPeriods/action/findByAdvancedSearchQuery',
        '/libraryGoals/action/findByAdvancedSearchQuery',
    }:
        raise ValueError('Unknown Goal Management action; resolve its owning contract first')
    if '/action/' in relative and request['method'] != 'POST':
        raise ValueError('Goal Management actions require their declared POST method')
    if relative.endswith('/action/findByAdvancedSearchQuery'):
        raise ValueError('Read-only search retains its existing core read route')
    if request['method'] == 'DELETE' and body is not None:
        raise ValueError('DELETE requires a null body')
    if request['method'] != 'DELETE' and not isinstance(body, dict):
        raise ValueError('Mutation requires an existing validated object payload')
    return parsed


def build_preview(*, task, control_inputs, request, preconditions, owner_preview_sha256, project_binding, operation_id):
    """Wrap the owning workflow's validated preview before its final approval.

    The existing final approval covers this exact envelope, without a second
    user confirmation. Existing builders and their stricter checks stay in use.
    """
    if not isinstance(operation_id, str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,120}', operation_id):
        raise ValueError('Stable owning-workflow operation identity is required')
    owner = _owner(task)
    _request(request, owner)
    if not isinstance(preconditions, dict) or not preconditions:
        raise ValueError('Fresh domain preconditions, including create duplicate checks, are required')
    preconditions = deepcopy(preconditions)
    if owner in {'performance-library-goals/goal-library', 'development-library-goals/goal-library'} and request['method'] != 'DELETE':
        body = request['body']
        actual = [part['payload'] for part in body['parts'] if part.get('operation') != 'delete'] if 'parts' in body else [body]
        if actual:
            capture = preconditions.get('referenceCapture')
            if not isinstance(capture, dict) or capture.get('provider') != 'rest':
                raise ValueError('Library Goal REST reference capture required')
            run_id = str(project_binding.get('workerJourneyId', '')) + ':' + control_inputs['configuration_plan_fingerprint']
            expected_variant = 'DEVELOPMENT' if owner.startswith('development-') else 'PERFORMANCE'
            preconditions['referenceCapture'] = validate_capture(capture,
                environment=project_binding.get('serverUrl', '').rstrip('/'), run_id=run_id,
                variant=expected_variant, actual_rows=actual)
    if owner in {'review-period/review-periods', 'goal-plan/goal-plans'}:
        from goal_object_references import request_rows, guard_if_required
        reference_rows, reference_objects = request_rows(request, owner)
        checked = guard_if_required(preconditions.get('objectReferenceCapture'),
            rows=reference_rows, objects=reference_objects,
            environment=project_binding.get('serverUrl', '').rstrip('/'),
            run_id=str(project_binding.get('workerJourneyId', '')) + ':' + control_inputs['configuration_plan_fingerprint'],
            providers={'rest'})
        if checked is not None:
            from goal_object_references import validate_request_parents
            validate_request_parents(preconditions['objectReferenceCapture'], request)
            preconditions['objectReferenceCapture'] = checked
    routing = preconditions.get('mutationRouting', {})
    recovery = routing.get('restRecoveryDecision')
    recovery_context = routing.get('restRecoveryContext')
    if recovery is not None:
        operation = {'POST': 'create', 'PATCH': 'update'}.get(request['method'])
        from goal_management_operation_contracts import CONTRACTS, validate_target
        if operation is None or not isinstance(recovery_context, dict):
            raise ValueError('REST recovery requires its exact create/update operation')
        path = urlsplit(request['url']).path.split('/hcmRestApi/resources/', 1)[-1]
        target = '/' + path.split('/', 1)[-1]
        validate_target(owner, operation, target)
        if 'targetPath' in recovery_context:
            if recovery_context['targetPath'] != target:
                raise ValueError('REST recovery target differs from the current parent/child path')
        else:
            root = CONTRACTS[owner][1]
            pattern = '/' + root + (r'$' if operation == 'create' else r'/[^/]+$')
            if not re.fullmatch(pattern, target):
                raise ValueError('Parent recovery cannot authorize a child operation')
        actual_binding = dict(projectRoot=project_binding.get('projectRoot'),
            serverUrl=project_binding.get('serverUrl', '').rstrip('/'),
            workerJourneyId=str(project_binding.get('workerJourneyId', '')),
            workerJourneyTaskId=str(task.get('worker_journey_task_id', '')),
            taskCode=task['task_code'], skillPath=task['skill_path'], sequence=task['sequence'],
            planFingerprint=control_inputs['configuration_plan_fingerprint'],
            operationId=operation_id, object=owner, operation=operation,
            recordCount=(routing.get('recordCounts') or {}).get(owner))
        if any(recovery_context.get(key) != value for key, value in actual_binding.items()):
            raise ValueError('REST recovery binding differs from the current preview task and scope')
    # Read-semantic calls never enter this mutation adapter. Custom actions
    # retain their owning contract; entity CRUD and batches require this policy.
    if '/action/' not in request['url']:
        fallback = routing.get('capabilityContexts')
        mutation_operation = {'POST': 'create', 'PATCH': 'update'}.get(request['method'])
        if fallback is not None:
            if (request.get('body') or {}).get('parts') is not None or mutation_operation is None:
                raise ValueError('Capability fallback uses individually governed create/update operations')
        policy = rest_mutation_policy(
            routing.get('intent', ''), routing.get('recordCounts'),
            capability_contexts=fallback,
            environment=project_binding.get('serverUrl', '').rstrip('/'),
            operation=mutation_operation,
            rest_recovery_decision=recovery, rest_recovery_context=recovery_context)
        if policy['status'] != 'READY':
            raise ValueError('REST mutation routing: ' + policy['status'])
        counts = routing['recordCounts']
        parts = (request.get('body') or {}).get('parts')
        if parts is not None:
            operations = [{'path': p.get('path', ''), 'payload': p.get('payload', {}),
                           'operation': p.get('operation'),
                           'objectKey': routing.get('recordObjects', {}).get(p.get('id'))} for p in parts]
            minimum = batch_record_counts(operations)
        else:
            resource = owner
            minimum = {resource: 1}
        # Full-scope counts use canonical owning paths for single writes and
        # resource collection keys for multi-owner ADF batches.
        if any(type(counts.get(k)) is not int or counts[k] < v for k, v in minimum.items()):
            raise ValueError('Full-request record counts do not cover this mutation')
    if not re.fullmatch(r'[a-f0-9]{64}', owner_preview_sha256):
        raise ValueError('Owning workflow preview fingerprint is required')
    if not isinstance(project_binding, dict) or set(project_binding) != {'projectRoot', 'workerJourneyId', 'serverUrl'}:
        raise ValueError('Existing core Run Book binding is required')
    envelope = deepcopy(dict(task=task, operation_id=operation_id, request=request, preconditions=preconditions,
                             project_binding=project_binding,
                             owner_preview_sha256=owner_preview_sha256,
                             control_fingerprint=_control(task, control_inputs, preconditions)))
    return {**envelope, 'sha256': fingerprint(envelope)}


def _core_send(request, properties):
    # No shell, token handling, HTTP implementation, refresh or write retry here.
    raise ValueError("DIRECT_REST_MUTATION_UNSUPPORTED: use core.data-loader; reconcile loader failures before retrying.")



def _execute(preview, *, approved_sha256, project_root, properties, refresh, verify):
    raise ValueError("DIRECT_REST_MUTATION_UNSUPPORTED: use core.data-loader; reconcile loader failures before retrying.")



def execute(preview, *, approved_sha256, project_root, properties, refresh, verify):
    raise ValueError("DIRECT_REST_MUTATION_UNSUPPORTED: use core.data-loader; reconcile loader failures before retrying.")
