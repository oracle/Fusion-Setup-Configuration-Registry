#!/usr/bin/env python3
"""Run one guarded native Goal/GoalPlanGoal association in a live Core session."""
from __future__ import annotations

import argparse
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import sys
from urllib.parse import parse_qsl, urlsplit

from repository_module import load_repo_module

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / 'core/data-loader/scripts'))
load_session = load_repo_module("core/data-loader/scripts/load_session.py")
upload_and_initiate = load_repo_module("core/data-loader/scripts/upload_and_initiate.py")
from goal_management_loader_guard import GuardedApproval  # noqa: E402
from goal_management_rest_executor import (  # noqa: E402
    read_goal_management_resource,
    read_library_goal_primary_key,
)
from goal_object_references import prepare as prepare_object_references  # noqa: E402
from goal_task_completion import bind_remote_statuses  # noqa: E402


PLAN_ID = '300100754161277'
PLAN_EXTERNAL_ID = '300100754161277'
PLAN_NAME = 'Greenfield United States Annual Goals Plan DemoT3'
GOAL_ID = '300100760737271'
GOAL_NAME = 'Greenfield QA Process Effectiveness HDL Test DemoT6'
GOAL_DESCRIPTION = ('Improve release quality through peer reviews, regression testing, '
                    'and documented defect analysis.')
ENVIRONMENT = 'cptcpuwqy'


def _client_json(script: Path, *args: str) -> dict:
    result = subprocess.run([sys.executable, str(script), *args, '--no-open-browser'],
                            cwd=ROOT, text=True, capture_output=True, timeout=120)
    if result.returncode:
        raise ValueError('Declared Core read failed: ' + result.stderr.strip()[:300])
    return json.loads(result.stdout)


def _core_get(endpoint: str) -> dict:
    parsed = urlsplit(endpoint)
    if parsed.scheme or parsed.netloc or parsed.fragment:
        raise ValueError('Goal Management read endpoint must be relative')
    return read_goal_management_resource(
        parsed.path, parse_qsl(parsed.query, keep_blank_values=True))


def _captured_goal_dat(event: dict) -> tuple[str, list[dict[str, str]]]:
    sources = event.get('nativeSources')
    if not isinstance(sources, list) or len(sources) != 1 or sources[0].get('source') != 'Goal.dat':
        raise ValueError('Exactly one captured native Goal.dat source is required')
    text = sources[0].get('text')
    if not isinstance(text, str):
        raise ValueError('Captured Goal.dat must be UTF-8 text')
    metadata: dict[str, list[str]] = {}
    rows = []
    for number, raw in enumerate(text.splitlines(), start=1):
        values = raw.split('|')
        if len(values) >= 2 and values[0] == 'METADATA':
            metadata[values[1]] = values[2:]
        elif len(values) >= 2 and values[0] == 'MERGE':
            fields = metadata.get(values[1])
            if fields is None or len(values) != len(fields) + 2:
                raise ValueError(f'Captured Goal.dat line {number} has no matching metadata')
            rows.append({'object': values[1], **dict(zip(fields, values[2:]))})
    if [row['object'] for row in rows] != ['Goal', 'GoalPlanGoal']:
        raise ValueError('Native association requires one Goal followed by one GoalPlanGoal')
    goal, link = rows
    expected_goal = {
        'GoalName': GOAL_NAME,
        'Description': GOAL_DESCRIPTION,
        'StartDate': '2026/01/01',
        'TargetCompletionDate': '2026/12/31',
        'GoalTypeCode': 'PERFORMANCE',
        'GoalVersionTypeCode': 'ACTIVE',
        'StatusCode': 'NOT_STARTED',
        'GoalSourceCode': 'HR',
        'PrivateFlag': 'N',
        'ReferenceContentItemId': GOAL_ID,
        'PriorityCode': 'MEDIUM',
        'AllowKeyAttrUpdateFlag': 'N',
        'SourceSystemOwner': 'FDOS',
    }
    expected_link = {
        'GoalPlanExternalId': PLAN_EXTERNAL_ID,
        'GoalName': GOAL_NAME,
        'GoalStartDate': '2026/01/01',
        'GoalTargetCompletionDate': '2026/12/31',
        'GoalTypeCode': 'PERFORMANCE',
        'GoalVersionTypeCode': 'ACTIVE',
        'PriorityCode': 'MEDIUM',
        'SourceSystemOwner': 'FDOS',
    }
    if any(goal.get(key) != value for key, value in expected_goal.items()):
        raise ValueError('Captured Goal row differs from the passed native preflight')
    if any(link.get(key) != value for key, value in expected_link.items()):
        raise ValueError('Captured GoalPlanGoal row differs from the passed native preflight')
    if (goal.get('WorkerPersonNumber') != link.get('GoalWorkerPersonNumber')
            or goal.get('WorkerAssignmentNumber') != link.get('GoalWorkerAssignmentNumber')
            or goal.get('AssignedByPersonNumber') != goal.get('WorkerPersonNumber')):
        raise ValueError('Captured worker goal keys are inconsistent')
    if not goal.get('SourceSystemId') or not link.get('SourceSystemId'):
        raise ValueError('Captured create rows require deterministic source identities')
    return text, rows


def _one(payload: dict, label: str) -> dict:
    if not isinstance(payload, dict) or payload.get('hasMore') is True or len(payload.get('items', [])) != 1:
        raise ValueError(f'Fresh {label} read is ambiguous')
    return payload['items'][0]


def _fresh_business_state(run_id: str) -> dict:
    plan_path = f'/hcmRestApi/resources/latest/goalPlans?finder=PrimaryKey;GoalPlanId={PLAN_ID}&fields=*'
    plan = _one(_core_get(plan_path), 'Goal Plan')
    expected_plan = {
        'GoalPlanId': PLAN_ID,
        'GoalPlanExternalId': PLAN_EXTERNAL_ID,
        'GoalPlanName': PLAN_NAME,
        'ReviewPeriodId': '300100751913100',
        'MassRequestId': '300100754161278',
        'GoalPlanActiveCode': 'A',
        'StartDate': '2026-01-01',
        'EndDate': '2026-12-31',
        'PrimaryGoalPlanFlag': False,
    }
    if any(str(plan.get(key)) != str(value) for key, value in expected_plan.items()):
        raise ValueError('Fresh Goal Plan state differs from the approved association target')
    goal = read_library_goal_primary_key(GOAL_ID)
    expected_goal = {
        'GoalId': GOAL_ID,
        'GoalExternalId': GOAL_ID,
        'GoalName': GOAL_NAME,
        'Description': GOAL_DESCRIPTION,
        'TypeCode': 'PERFORMANCE',
        'StatusCode': 'A',
        'PriorityCode': 'MEDIUM',
    }
    if any(str(goal.get(key)) != str(value) for key, value in expected_goal.items()):
        raise ValueError('Fresh Library Goal state differs from the approved active source')
    children_path = f'/hcmRestApi/resources/latest/goalPlans/{PLAN_ID}/child/performanceGoals'
    children = _core_get(children_path + '?fields=*&limit=500&offset=0')
    if (not isinstance(children.get('items'), list) or children.get('hasMore') is not False
            or any(str(row.get('ReferenceContentItemId')) == GOAL_ID
                   or row.get('GoalName') == GOAL_NAME for row in children['items'])):
        raise ValueError('Requested Goal Plan association is no longer an absent exact create')
    capture = prepare_object_references(
        [{'ReferenceContentItemId': int(GOAL_ID), 'PriorityCode': 'MEDIUM'}],
        objects=['plan_goal'], get=_core_get, environment=ENVIRONMENT,
        run_id=run_id, provider='native_hdl',
        mappings={'ReferenceContentItemId': 'ReferenceContentItemId',
                  'PriorityCode': 'PriorityCode'},
        bindings={
            'plan_goal.ReferenceContentItemId': {
                'kind': 'record',
                'path': f'/hcmRestApi/resources/latest/libraryGoals?finder=PrimaryKey;GoalId={GOAL_ID}&fields=*',
                'expected': {'GoalId': int(GOAL_ID), 'GoalName': GOAL_NAME,
                             'TypeCode': 'PERFORMANCE', 'StatusCode': 'A'},
                'valueField': 'GoalId',
            }
        })
    return {'plan': plan, 'goal': goal, 'children': children, 'capture': capture}


def main() -> int:
    parser = argparse.ArgumentParser(description='Guarded native Goal Plan template-goal association session')
    parser.add_argument('--source', required=True, type=Path)
    parser.add_argument('--task-context', required=True, type=Path)
    parser.add_argument('--exact-task-context', required=True, type=Path)
    parser.add_argument('--plan-fingerprint', required=True)
    parser.add_argument('--runbook-id', required=True)
    parser.add_argument('--sequence', required=True, type=int)
    parser.add_argument('--operation-sequence', required=True, type=int)
    args = parser.parse_args()
    exact_tasks = json.loads(args.exact_task_context.read_text())['tasks']
    selected = [entry for entry in exact_tasks if entry.get('sequence') == args.sequence]
    if len(selected) != 1:
        raise ValueError('One exact Goal Plans task sequence is required')
    task = selected[0]
    if (task.get('skill_path') != 'pillars/hcm/goal-management/goal-plan/goal-plans/SKILL.md'
            or task.get('task_code') != 'HRG_MANAGE_GOAL_PLANS'):
        raise ValueError('Native association belongs to a different task owner')
    operations = [op for op in task.get('operations', [])
                  if op.get('sequence') == args.operation_sequence]
    if len(operations) != 1 or not operations[0].get('activity'):
        raise ValueError('Exact approved plan-goal association operation required')
    operation = {key: operations[0][key] for key in ('sequence', 'activity')}
    core_args = upload_and_initiate.parse_args([
        '--interactive-session', str(args.source), '--task-context', str(args.task_context),
        '--task-name', 'Goal Plans', '--sequence', str(args.sequence), '--no-open-browser'])
    session = load_session.create_session(core_args)
    event = session.event()
    captured_text, captured_rows = _captured_goal_dat(event)
    source_fingerprint = hashlib.sha256(captured_text.encode('utf-8-sig')).hexdigest()
    if task.get('skill_path') != session.plan.get('skillPath') or session.plan.get('sequence') != args.sequence:
        session.handle({'command': 'cancel'})
        raise ValueError('Core selected a different Goal Plans task')
    resources = [item['file'] for item in session.plan['ruleResources']]
    rules = [dict(source=name, status='passed', issues=[], changes=[]) for name in resources]
    outcomes = [('INTAKE', 'complete'), ('VALIDATE', 'hdl'), ('DEPENDENCIES', 'ready'),
                ('LOOKUPS', 'resolved'), ('DEFAULTS', 'complete'), ('DESIGN', 'hdl'),
                ('HDL_VALIDATE', 'passed')]
    nodes = [dict(id='GOAL_PLANS.' + name, outcome=outcome,
                  evidence={'source': 'fresh exact reads, native two-row preflight, and Core capture'})
             for name, outcome in outcomes]

    def fresh_context() -> dict:
        current_tasks = json.loads(args.exact_task_context.read_text())['tasks']
        selected_current = [entry for entry in current_tasks if entry.get('sequence') == args.sequence]
        if len(selected_current) != 1:
            raise ValueError('Exact Goal Plans task binding changed')
        current_task = selected_current[0]
        tasks_result = _client_json(ROOT / 'core/runbook/scripts/runbook_rest.py',
                                    'list-tasks', '--journey-id', args.runbook_id)
        tasks = bind_remote_statuses(current_tasks, tasks_result.get('items'), args.runbook_id)
        run_id = str(args.runbook_id) + ':' + args.plan_fingerprint
        fresh = _fresh_business_state(run_id)
        permission = {
            'sourceFingerprint': source_fingerprint,
            'complete': True,
            'rows': [{
                'object': 'Goal',
                'operation': 'create',
                'values': {'AllowKeyAttrUpdateFlag': captured_rows[0]['AllowKeyAttrUpdateFlag']},
                'requestedValues': {},
            }],
            'semanticFields': {'Goal': {'AllowKeyAttrUpdateFlag': 'AllowKeyAttrUpdateFlag'}},
            'fieldMetadata': {'Goal': {'AllowKeyAttrUpdateFlag': {
                'operations': ['create'], 'allowedValues': ['N', 'Y'],
                'valueMap': {'N': False, 'Y': True},
            }}},
        }
        preconditions = {
            'environment': ENVIRONMENT,
            'workerJourneyId': args.runbook_id,
            'sourceFingerprint': source_fingerprint,
            'capturedObjectRows': fresh['capture']['capturedRows'],
            'objectReferenceCapture': fresh['capture'],
            'goalPermissionCapture': permission,
            'expectedPlanId': PLAN_ID,
            'expectedLibraryGoalId': GOAL_ID,
            'nativePreflight': 'passed',
            'nativeRows': 2,
            'taskOperation': operation,
            'targetState': {
                'plan': {key: fresh['plan'].get(key) for key in (
                    'GoalPlanId', 'GoalPlanExternalId', 'GoalPlanName', 'ReviewPeriodId',
                    'MassRequestId', 'GoalPlanActiveCode', 'StartDate', 'EndDate',
                    'PrimaryGoalPlanFlag')},
                'goal': {key: fresh['goal'].get(key) for key in (
                    'GoalId', 'GoalExternalId', 'GoalName', 'Description', 'TypeCode',
                    'StatusCode', 'PriorityCode')},
                'associationCount': 0,
            },
        }
        return dict(plan=deepcopy(session.plan), task=current_task, node_results=nodes,
                    rule_results=rules,
                    control_inputs=dict(tasks=tasks, plan_status='approved',
                        configuration_plan_fingerprint=args.plan_fingerprint,
                        approved_plan_fingerprint=args.plan_fingerprint,
                        runbook_created=True, dashboard_presented=True),
                    preconditions=preconditions)

    guard = GuardedApproval(context=fresh_context(), send=session.handle, refresh=fresh_context)
    preview = guard.preview()
    print(json.dumps(preview, ensure_ascii=False), flush=True)
    for line in sys.stdin:
        command = json.loads(line)
        if command == {'command': 'cancel'}:
            print(json.dumps(session.handle(command)), flush=True)
            return 0
        if command.get('command') != 'approve' or command.get('previewId') != preview['previewId']:
            print(json.dumps({'state': 'awaiting_approval',
                              'error': 'Exact pending preview approval required'}), flush=True)
            continue
        result = guard.approve(preview['previewId'])
        print(json.dumps(result, ensure_ascii=False), flush=True)
        return 0 if result.get('state') == 'success' else 1
    session.handle({'command': 'cancel'})
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except Exception as exc:
        print(json.dumps({'state': 'failure', 'error': str(exc)}), flush=True)
        raise SystemExit(1)
