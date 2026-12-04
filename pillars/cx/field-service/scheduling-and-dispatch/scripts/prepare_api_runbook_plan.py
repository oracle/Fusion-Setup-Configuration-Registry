"""Prepare an optional tracking conversion; ordinary API setup does not require it."""
from __future__ import annotations

import argparse
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import uuid

from project_workspace_paths import ProjectWorkspace
from token_usage_logger import append_token_usage_log

TASKS = {
    'ORA_FFS_TS_ACTIVITY_TYPES': ('activity-types', 'Activity Types'),
    'ORA_FFS_TS_RESOURCE_TYPES': ('resource-types', 'Resource Types'),
    'ORA_FFS_TS_WORK_SKILLS': ('work-skills', 'Work Skills'),
    'ORA_FFS_TS_WORK_ZONES': ('work-zones', 'Work Zones'),
    'ORA_FFS_TS_TIME_SLOTS': ('time-slots', 'Time Slots'),
    'ORA_FFS_TS_SHIFTS_AND_SCHEDULES': ('shifts-and-schedules', 'Shifts and Schedules'),
}
CANONICAL_PLAN = 'artifacts/shared/runbook/current/runbook-plan.json'
SKILL_ID = 'cx.field-service.scheduling-and-dispatch'


def validate_index(index: dict) -> None:
    if (not isinstance(index.get('artifacts'), list)
            or any(not isinstance(record, dict) for record in index['artifacts'])):
        raise ValueError('Project artifact index must contain an array of artifact records.')


def prepare_plan(source: dict) -> tuple[dict, int]:
    """Keep skill execution intact; use native manual tracking for external API work."""
    if not isinstance(source, dict) or not isinstance(source.get('tasks'), list):
        raise ValueError('A resolved Run Book plan with a tasks array is required.')
    plan = deepcopy(source)
    changed = 0
    for task in plan['tasks']:
        if not isinstance(task, dict):
            raise ValueError('Every planned task must be an object.')
        identity = task.get('task_id')
        if not isinstance(identity, str) or not identity:
            raise ValueError('Every planned task requires a stable task identity.')
        if identity not in TASKS:
            continue
        slug, name = TASKS[identity]
        skill_path = f'pillars/cx/field-service/scheduling-and-dispatch/{slug}/SKILL.md'
        if (task.get('name') != name or task.get('skill_path') != skill_path
                or task.get('offering') != 'Field Service'
                or task.get('functional_area') != 'Scheduling and Dispatch'
                or task.get('execution_mode') == 'manual'):
            raise ValueError('Field Service task identity or API skill ownership is ambiguous.')
        if task.get('taskType') not in {'ORA_CHK_DATA_LOADER', 'ORA_CHK_MANUAL', None}:
            raise ValueError('An incompatible Run Book task type cannot be reclassified.')
        before = deepcopy(task)
        task.update({
            'taskType': 'ORA_CHK_MANUAL',
            'execution_direction': 'ora_rest_execution',
            'execution_route': 'pillar-direct-rest',
            'execution_skill_path': skill_path,
            'load_method': 'ora_rest_execution',
        })
        # ORA_CHK_MANUAL is the native tracking type, not the skill execution route.
        # Keep sequence, prerequisites, source notes and the selected pillar skill.
        if before != task:
            changed += 1
    return plan, changed


def persist_plan(workspace: ProjectWorkspace, source: dict, prepared: dict) -> list[str]:
    """Publish an immutable source-bound proposal, never shared mutable state.

    A per-project lock owned only here cannot coordinate Core or other editors.
    Canonical activation and shared-index registration therefore stay with a
    separately selected project workflow; this helper does not claim either.
    """
    if workspace.read_json(CANONICAL_PLAN) != source:
        raise ValueError('The local Run Book plan changed; regenerate the proposal.')
    validate_index(workspace.read_json('artifacts/artifact-index.json'))
    validated, _ = prepare_plan(source)
    if prepared != validated:
        raise ValueError('Prepared proposal does not match the validated source.')
    now = datetime.now(timezone.utc).isoformat()
    run_id = 'api-runbook-proposal-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S') + '-' + uuid.uuid4().hex
    base = f'artifacts/pillars/cx/field-service/scheduling-and-dispatch/runbook/{run_id}/'
    refs = [base + 'before.json', base + 'prepared-plan.json', base + 'proposal-manifest.json']
    run_ref = f'state/runs/{run_id}.json'
    written = []
    try:
        workspace.write_json(refs[0], source)
        written.append(refs[0])
        workspace.write_json(refs[1], prepared)
        written.append(refs[1])
        # Detect a planning refresh without ever replacing the newer plan.
        if workspace.read_json(CANONICAL_PLAN) != source:
            raise ValueError('The local Run Book plan changed; regenerate the proposal.')
        manifest = {
            'schema_version': 1, 'project_id': workspace.project_id,
            'skill_id': SKILL_ID, 'status': 'proposal',
            'source_ref': CANONICAL_PLAN,
            'source_snapshot_ref': refs[0],
            'prepared_plan_ref': refs[1],
            'source_sha256': hashlib.sha256(workspace.read_text(refs[0]).encode()).hexdigest(),
            'prepared_sha256': hashlib.sha256(workspace.read_text(refs[1]).encode()).hexdigest(),
            'canonical_plan_updated': False, 'shared_index_updated': False,
            'activation': 'requires_selected_project_workflow',
        }
        workspace.write_json(refs[2], manifest)
        written.append(refs[2])
        append_token_usage_log(
            project_id=workspace.project_id, skill_id=SKILL_ID,
            task='Prepare immutable API Run Book proposal', trigger='Pillar planning handoff',
            activity_start_time=now, artifact_paths=[workspace.path / p for p in refs],
            files_read=3, estimated_input_tokens=len(json.dumps(source)) // 4,
            estimated_output_tokens=len(json.dumps(prepared)) // 4, root=workspace.repository,
            notes='Proposal only; canonical plan, shared index and remote tasks unchanged.',
        )
        # This is the completion marker, after every required artifact/log write.
        workspace.write_json(run_ref, {
            'run_id': run_id, 'skill_id': SKILL_ID, 'started_at': now,
            'completed_at': datetime.now(timezone.utc).isoformat(), 'status': 'completed',
            'inputs': [CANONICAL_PLAN],
            'outputs': ['Immutable API tracking proposal prepared; canonical plan and remote tasks unchanged.'],
            'artifact_refs': refs,
        })
    except (OSError, ValueError):
        diagnostic_ref = base + 'failure-diagnostic.json'
        diagnostic_note = 'Proposal failure details are retained in the referenced diagnostic artifact.'
        try:
            workspace.write_json(diagnostic_ref, {
                'status': 'failed', 'stage': 'proposal_persistence',
                'failure_class': 'artifact_persistence', 'skill_id': SKILL_ID,
                'message': 'Proposal publication did not complete; canonical state was not modified.',
                'recommended_action': 'Repair storage or refresh the source and create a new proposal.',
                'artifact_refs': list(written),
            })
            written.append(diagnostic_ref)
        except (OSError, ValueError):
            # Diagnostic persistence must not hide the initiating failure or
            # prevent a schema-valid run record when that destination works.
            diagnostic_note = 'Proposal failure diagnostic could not be saved; repair storage before retrying.'
        try:
            workspace.write_json(run_ref, {
                'run_id': run_id, 'skill_id': SKILL_ID, 'started_at': now,
                'completed_at': datetime.now(timezone.utc).isoformat(), 'status': 'failed',
                'inputs': [CANONICAL_PLAN], 'outputs': [], 'artifact_refs': list(written),
                'notes': diagnostic_note,
            })
        except (OSError, ValueError):
            pass
        raise
    return refs + [run_ref]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project-id', required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--dry-run', action='store_true')
    mode.add_argument('--apply', action='store_true')
    args = parser.parse_args()
    try:
        workspace = ProjectWorkspace(args.project_id)
        # Validate writable registry before changing a canonical plan.
        index = workspace.read_json('artifacts/artifact-index.json')
        validate_index(index)
        source = workspace.read_json(CANONICAL_PLAN)
        prepared, changed = prepare_plan(source)
        refs = persist_plan(workspace, source, prepared) if args.apply and changed else []
        print(json.dumps({'status': 'proposal_prepared' if refs else 'dry_run' if args.dry_run else 'no_changes',
                          'changed_task_count': changed, 'remote_operations': 0, 'canonical_plan_updated': False, 'shared_index_updated': False,
                          'artifact_refs': refs}))
        return 0
    except (OSError, ValueError) as error:
        # Inputs contain customer context; return a safe diagnostic without dumping plans.
        print(json.dumps({'status': 'blocked', 'failure_class': 'input_validation' if isinstance(error, ValueError) else 'artifact_persistence',
                          'message': str(error), 'remote_operations': 0}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
