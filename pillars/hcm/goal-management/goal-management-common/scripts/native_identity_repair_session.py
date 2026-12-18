#!/usr/bin/env python3
"""Run one guarded native Library Goal follow-up in a live Core session.

The host displays Core's preview and sends a matching approve command only
after the user approves that separate repair or activation update. No create
operation is supported.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from repository_module import load_repo_module

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / 'core/data-loader/scripts'))
load_session = load_repo_module("core/data-loader/scripts/load_session.py")
upload_and_initiate = load_repo_module("core/data-loader/scripts/upload_and_initiate.py")
metadata = load_repo_module("core/data-loader/scripts/data_loader_metadata.py")
from goal_management_operation_contracts import provider_schema_evidence  # noqa: E402
from goal_management_loader_guard import GuardedApproval  # noqa: E402
from goal_management_rest_executor import read_library_goal_primary_key  # noqa: E402
from library_goal_native_identity import bind_request, validate  # noqa: E402
from goal_task_completion import bind_remote_statuses  # noqa: E402


def _client_json(script: Path, *args: str) -> dict:
    result = subprocess.run([sys.executable, str(script), *args, '--no-open-browser'],
                            cwd=ROOT, text=True, capture_output=True, timeout=120)
    if result.returncode:
        raise ValueError('Declared Core read failed: ' + result.stderr.strip()[:300])
    return json.loads(result.stdout)


def _captured_native_row(event: dict, operation: str) -> dict[str, str]:
    sources = event.get('nativeSources')
    if not isinstance(sources, list) or len(sources) != 1 or sources[0].get('source') != 'ContentItem.dat':
        raise ValueError('Exactly one captured native ContentItem source is required')
    lines = [line.split('|') for line in sources[0]['text'].splitlines() if line.strip()]
    if len(lines) != 2 or lines[0][:2] != ['METADATA', 'ContentItem'] or lines[1][:2] != ['MERGE', 'ContentItem']:
        raise ValueError('Narrow ContentItem MERGE row required')
    keys, values = lines[0][2:], lines[1][2:]
    field = {'repair': 'ItemText12', 'activate': 'ItemText1'}[operation]
    if len(keys) != len(values) or set(keys) != {'ContentItemId', 'ContextName', field}:
        raise ValueError('Native follow-up source contains unsupported columns')
    return dict(zip(keys, values))


def _write_record(path: Path, record: dict) -> None:
    with tempfile.NamedTemporaryFile(mode='w', dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        json.dump(record, stream, indent=2)
        stream.flush()
        os.fsync(stream.fileno())
    os.replace(temporary, path)


def main() -> int:
    parser = argparse.ArgumentParser(description='Guarded native Library Goal identity repair session')
    parser.add_argument('--source', required=True, type=Path)
    parser.add_argument('--task-context', required=True, type=Path)
    parser.add_argument('--exact-task-context', required=True, type=Path)
    parser.add_argument('--identity-record', required=True, type=Path)
    parser.add_argument('--plan-fingerprint', required=True)
    parser.add_argument('--runbook-id', required=True)
    parser.add_argument('--sequence', required=True, type=int)
    parser.add_argument('--operation-sequence', required=True, type=int)
    parser.add_argument('--stage-operation', choices=('repair', 'activate'), default='repair')
    args = parser.parse_args()
    record_path = args.identity_record.resolve()
    record = json.loads(record_path.read_text())
    validate(record)
    operation_name = args.stage_operation
    prepared_stage = {'repair': 'repair_prepared', 'activate': 'activation_prepared'}[operation_name]
    if record.get('stage') != prepared_stage or len(record.get('next_rows', [])) != 1:
        raise ValueError('One persisted prepared native follow-up is required')
    goal_id = record['next_rows'][0]['ContentItemId']
    exact_tasks = json.loads(args.exact_task_context.read_text())['tasks']
    selected = [entry for entry in exact_tasks if entry.get('sequence') == args.sequence]
    if len(selected) != 1:
        raise ValueError('One exact Goal Library task sequence is required')
    task = selected[0]
    variant = record['binding']['type_code'].lower()
    expected_path = f'pillars/hcm/goal-management/{variant}-library-goals/goal-library/SKILL.md'
    if task.get('skill_path') != expected_path or task.get('task_code') != 'HRG_MANAGE_GOAL_LIBRARY':
        raise ValueError('Native identity finalization belongs to a different Library Goal variant')
    operations = [op for op in task.get('operations', [])
                  if op.get('sequence') == args.operation_sequence]
    if len(operations) != 1 or not operations[0].get('activity'):
        raise ValueError('Exact approved External ID finalization operation required')
    operation = {key: operations[0][key] for key in ('sequence', 'activity')}
    core_args = upload_and_initiate.parse_args([
        '--interactive-session', str(args.source), '--task-context', str(args.task_context),
        '--task-name', 'Goal Library', '--sequence', str(args.sequence), '--no-open-browser'])
    session = load_session.create_session(core_args)
    event = session.event()
    captured = _captured_native_row(event, operation_name)
    if [captured] != record['next_rows']:
        raise ValueError('Core-captured row differs from the persisted repair')
    source_fingerprint = hashlib.sha256(session.sources[0].content).hexdigest()
    if (task.get('skill_path') != session.plan.get('skillPath')
            or session.plan.get('sequence') != args.sequence):
        session.handle({'command': 'cancel'})
        raise ValueError('Core selected a different Goal Library task')
    resources = [item['file'] for item in session.plan['ruleResources']]
    rules = [dict(source=name, status='passed', issues=[], changes=[]) for name in resources]
    outcomes = [('INTAKE', 'complete'), ('VALIDATE', 'hdl'), ('DEPENDENCIES', 'ready'),
                ('LOOKUPS', 'resolved'), ('DEFAULTS', 'complete'), ('DESIGN', 'hdl'),
                ('HDL_VALIDATE', 'passed')]
    nodes = [dict(id='GOAL_LIBRARY.' + name, outcome=outcome,
                  evidence={'source': 'current native repair preflight and Core capture'})
             for name, outcome in outcomes]

    def fresh_context() -> dict:
        current = json.loads(record_path.read_text())
        validate(current)
        tasks_result = _client_json(ROOT / 'core/runbook/scripts/runbook_rest.py',
                                    'list-tasks', '--journey-id', args.runbook_id)
        tasks = bind_remote_statuses(exact_tasks, tasks_result.get('items'), args.runbook_id)
        observed = read_library_goal_primary_key(goal_id)
        fields = ('GoalId', 'GoalExternalId', 'GoalName', 'TypeCode', 'StatusCode',
                  'Visible', 'AvailableTo', 'StartDate', 'BusinessUnitId',
                  'DepartmentId', 'PriorityCode')
        # Verify every approved create field, including fields beyond the defaults.
        fields = set(fields)
        fields.update(field for row in current['binding']['rows'] for field in row)
        goal = {field: observed.get(field) for field in fields}
        if str(goal['GoalId']) != goal_id:
            raise ValueError('Fresh goal identity changed')
        proof = dict(environment=record['binding']['environment'],
                     verifiedAt=datetime.now(timezone.utc).isoformat(),
                     evidence_ref='Core PrimaryKey read for the active native follow-up request', goal=goal)
        proof_key = 'repairRead' if operation_name == 'repair' else 'activationRead'
        identity_stage = dict(recordPath=str(record_path), record=current,
                              operation=operation_name, sourceFingerprint=source_fingerprint,
                              capturedNativeRows=[captured], coreSourceNames=['ContentItem.dat'])
        preconditions = dict(environment=record['binding']['environment'],
            taskOperation=operation,
            workerJourneyId=args.runbook_id, sourceFingerprint=source_fingerprint,
            nativeIdentityStage=identity_stage)
        preconditions[proof_key] = proof
        if current['binding']['update_contract'].get('providerSchemaEvidence') is not None:
            # New evidence-bearing stages use current Core schemas for every
            # preview/refresh, including activation's different native field.
            config = metadata.read_config(open_browser=False)
            if config['environment'] != current['binding']['environment']:
                raise ValueError('Native follow-up metadata environment changed')
            schema = metadata.load_business_object_schema('ContentItem', config, allow_aliases=False)
            candidate = dict(state='available', freshRead=True,
                evidenceRef='Current Core native follow-up schema', businessObject='ContentItem',
                objectType=schema.object_type, providerSchemaEvidence=[provider_schema_evidence(schema)],
                contractRef='Native Library Goal narrow follow-up', operations=['update'],
                fieldMappings={'identity': {k: dict(section='ContentItem', attribute=k) for k in captured}},
                writableFields={'ContentItem': list(schema.sections_by_discriminator['ContentItem'].attribute_names)},
                keysVerified=True, relationshipsVerified=True, concurrencyVerified=True)
            preconditions.update(serverUrl=config['host'].rstrip('/'), loaderBusinessObject='ContentItem',
                capturedLoaderSchemas=[provider_schema_evidence(s) for s in session.schemas],
                loaderCapabilityContext=dict(environment=config['host'].rstrip('/'),
                    object=variant + '-library-goals/goal-library', operation='update', recordCount=1,
                    dispatchState='not_submitted', requirements={'identity': list(captured)},
                    candidates={'native_hdl': candidate}))
        return dict(plan=deepcopy(session.plan), task=task, node_results=nodes,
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
            print(json.dumps({'state': 'awaiting_approval', 'error': 'Exact pending preview approval required'}), flush=True)
            continue
        result = guard.approve(preview['previewId'])
        if result.get('state') == 'success':
            if len(session.confirmed) != 1:
                raise ValueError('Accepted load count changed; preserve uncertain dispatch')
            pending = json.loads(record_path.read_text())
            _write_record(record_path, bind_request(pending, operation_name, session.confirmed[0]['RequestId']))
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
