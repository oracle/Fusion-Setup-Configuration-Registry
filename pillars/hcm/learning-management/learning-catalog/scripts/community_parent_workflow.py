"""Community parent plan/resolve/prepare/verify. No write, approval or upload command."""
import argparse
from copy import deepcopy
import csv
from datetime import datetime, timezone
import io
import json
from pathlib import Path

from community_parent_proposal import TASK, TASKS, ContractError, require, build, fingerprint, verify_fingerprint
from community_parent_operations import R, LiveProvider, resolve_row, source_fingerprint, preflight
from community_parent_completion import verify, verify_current_state
import community_create_handoff as H


def parent_scope(provider):
    """Keep custom/offline providers compatible; live owners supply fresh scopes."""
    return provider.parent_scope() if callable(getattr(provider, 'parent_scope', None)) else provider


def resolve(request, provider):
    return build(request, lambda row: resolve_row(row, parent_scope(provider)),
                 task=getattr(provider, 'task', TASK))


def selected(proposal, row_id, task=TASK):
    require(proposal.get('task') == task, 'Proposal belongs to another community task.')
    verify_fingerprint(proposal)
    rows = [r for r in proposal['rows'] if r['row_id'] == row_id]
    require(len(rows) == 1, 'Select exactly one stable parent row.')
    row = rows[0]
    require(row['status'] == 'ready_for_preparation', 'Selected row is blocked, already a no-op or not resolved.')
    now = datetime.now(timezone.utc)
    try:
        start, end = (datetime.fromisoformat(row[k]) for k in ('checked_at', 'expires_at'))
        fresh = start.tzinfo and end.tzinfo and start <= now < end
    except (ValueError, KeyError, TypeError):
        fresh = False
    require(fresh and row['source_fingerprint'] == source_fingerprint(task), 'Resolution or task sources are stale; resolve again.')
    return row


def prepare(proposal, row_id, project, context_path, output, provider, *, preflight_runner=H.run_preflight, proposal_path=None,
            staged_readback_context=None):
    """Revalidate one row and invoke unchanged core serialization/preflight/Task Hook."""
    raise ValueError('File-based load handoff is retired. Use catalog_import.py with an existing native source and community_update_session.evaluate in the same interactive session. Saved previews cannot authorize execution.')
    selected_task = getattr(provider, 'task', TASK)
    task_name, task_code, _ = TASKS[selected_task]
    row = selected(proposal, row_id, selected_task)
    project, context_path, output = Path(project).resolve(strict=True), Path(context_path).resolve(strict=True), Path(output).resolve()
    require(H.inside(project, R.REPO / 'project') and H.inside(context_path, project)
            and H.inside(output, project) and not output.exists(), 'Use this project and a new project artifact directory.')
    require(Path(provider.project).resolve() == project, 'Provider project differs from preparation project.')
    proposal_sha = None
    if proposal_path is not None:
        proposal_path = Path(proposal_path).resolve(strict=True)
        require(H.inside(proposal_path, project) and H.read_json(proposal_path) == proposal, 'Saved proposal differs from selected input.')
        proposal_sha = H.digest(proposal_path)
    context = H.read_json(context_path)
    context_sha = H.digest(context_path)
    tasks = [t for t in context.get('tasks', []) if t.get('task_code') == task_code
             and t.get('task_name') == task_name]
    require(len(tasks) == 1 and type(tasks[0].get('sequence')) is int and tasks[0]['sequence'] > 0,
            'Task context must identify one sequenced selected community task.')
    task = tasks[0]
    require((R.REPO / task.get('skill_path', '')).resolve() in (R.AREA / selected_task, R.AREA / selected_task / 'SKILL.md'), 'Wrong task skill path.')
    guard = H.shared('official_runbook_guard', 'core/runbook/scripts/runbook_guard.py')
    binding = guard.require_project_runbook(project)
    require(guard.server_identity(provider.host) == binding['serverUrl'] and str(binding['workerJourneyId']) == provider.runbook_ref,
            'Run Book binding differs from proposal target.')
    require(provider.runbook_ref.isascii() and provider.runbook_ref.isdecimal(), 'Numeric Run Book identity required.')
    planner = H.shared('official_plan_builder', 'pillars/hcm/learning-management/learning-management-common/scripts/rule_execution_plan.py')
    plan = planner.build_plan(R.AREA, task['task_name'])
    require(plan.get('validation', {}).get('status') == 'ready', 'Task registry is stale or blocked.')
    fresh = resolve_row(row['retained_row'], provider)
    compare = ('status', 'intended_fields', 'loader_fields', 'state_fingerprint', 'metadata_fingerprint',
               'describe_fingerprint', 'binding', 'creator_person_id', 'source_fingerprint')
    require(all(row[k] == fresh[k] for k in compare)
            and row['authorization']['request'] == fresh['authorization']['request'],
            'Inputs, principal, parent/managers, metadata or target changed; rebuild the preview.', 'approval blocker')
    if staged_readback_context is not None:
        import community_parent_reconciliation as reconciliation
        require(row['operation'] == 'create', 'Staged candidate reconciliation applies only to parent creation.')
        reconciliation.validate_context(staged_readback_context, row, provider, recheck=True)
    loader = H.shared('official_loader', 'core/data-loader/scripts/upload_and_initiate.py')
    hook = H.shared('official_task_hook', 'core/data-loader/task-hook/scripts/task_hook.py')
    hook_plan = hook.data_load(context_path, task['task_name'], task['sequence'], False)
    require(hook_plan['taskValidation'].get('taskValidationStatus') == 'ready', 'Task Hook validation is unavailable.')
    fields = fresh['loader_fields']
    text = io.StringIO(newline='')
    writer = csv.writer(text)
    writer.writerow(fields)
    writer.writerow(fields.values())
    dat = loader._csv_to_dat(Path('learningCommunities.csv'), text.getvalue().encode(), discriminator='learningCommunities')
    output.mkdir(parents=True, mode=0o700)
    source = output / 'learningCommunities.dat'
    source.write_bytes(dat)
    run_config = output / 'run.properties'
    run_config.write_text('runID=' + provider.runbook_ref + '\n')
    envelope_path = output / 'shared-preflight.json'
    preflight_runner(source, envelope_path, run_config, 180)
    envelope = loader.load_preflight_envelope(envelope_path)
    require(envelope.get('taskRouted') is True and envelope.get('mappingComplete') is True,
            'Shared preflight is not completely mapped.')
    require(envelope.get('host') == provider.host and envelope.get('environment') == provider.environment
            and str(envelope.get('runID')) == provider.runbook_ref, 'Shared preflight target changed.')
    archive = Path(envelope.get('approvedArtifactPath', '')).resolve()
    require(H.inside(archive, output) and archive.is_file() and H.digest(archive) == envelope.get('archiveSha256'),
            'Immutable core artifact is missing or changed.')
    require(source.read_bytes() == dat and loader.prepare_archive(source).content == archive.read_bytes(),
            'Core artifact differs from the selected parent payload.')
    # Assess original provider evidence without renewing or rebinding it. The final
    # artifact check is a task-owned observation of the exact bytes compared above.
    evidence = deepcopy(fresh['authorization']['evidence'])
    before = preflight.assess(fresh['authorization']['request'], evidence)
    require(not [b for b in before['blockers'] if b['requirement'] != 'final_artifact'],
            'Readiness evidence expired or failed before the exact artifact preview.')
    final_check = {'requirement': 'final_artifact', 'status': 'satisfied',
                   'source': 'community_parent_workflow.prepare exact-byte comparison',
                   'artifact_sha256': H.digest(archive), 'checks_executed': [
                       'single_selected_parent', 'current_metadata_and_fields', 'unchanged_principal_and_state',
                       'explicit_child_dispositions', 'core_mapping_complete', 'exact_archive_bytes']}
    final_readiness = {**before, 'checks': [c for c in before['checks'] if c['requirement'] != 'final_artifact'] + [final_check],
                       'blockers': [], 'status': 'ready_for_exact_approval', 'execution_approval_ready': True,
                       'write_eligible': False, 'artifact_sha256': H.digest(archive)}
    frozen = {p: H.digest(p) for p in (source, run_config, envelope_path, archive, context_path)}
    final = {'archiveSha256': H.digest(archive), 'archivePath': str(archive), 'businessObject': 'learningCommunities',
             'restAction': fields['RestAction'], 'taskCode': task_code,
             'environment': provider.environment, 'host': provider.host, 'runID': provider.runbook_ref,
             'intendedFields': fields, ('officialCommunityProposal' if selected_task == TASK else 'communityParentProposal'): proposal, 'selectedRow': row_id,
             'resolution': fresh, 'finalReadiness': final_readiness, 'writeEligible': False}
    if staged_readback_context is not None:
        final['stagedReadback'] = deepcopy(staged_readback_context)
    results = [{'source': r['file'], 'status': 'passed', 'changes': [],
                'issues': [{'severity': 'info', 'message': 'Parent-only prepared artifact; retained child dispositions are explicit.'}]}
               for r in hook_plan['taskValidation']['ruleResources']]
    preview = hook.build_data_load_preview({'taskContextPath': str(context_path), 'taskName': task['task_name'],
        'sequence': task['sequence'], 'finalData': final, 'ruleResults': results})
    require(all(H.digest(p) == sha for p, sha in frozen.items()) and H.digest(context_path) == context_sha
            and source_fingerprint(selected_task) == fresh['source_fingerprint'] and guard.require_project_runbook(project) == binding
            and (proposal_path is None or H.digest(proposal_path) == proposal_sha),
            'Preparation artifacts, source or Run Book changed; discard this preview.')
    result = {'status': 'awaiting_exact_load_approval', 'approval': None, 'write_eligible': False,
              'preview': preview['preview'], 'archivePath': str(archive), 'archiveSha256': H.digest(archive),
              'sharedPreflightPath': str(envelope_path), 'selectedRow': row_id,
              'next_step': 'Existing core.data-loader exact-artifact approval/submission; then Learning automatic monitoring and parent/manager readback.',
              'monitoring': {'interval_seconds': 30, 'budget_seconds': 1800, 'owner': 'Learning data-loader-monitoring.md'}}
    preview_name = 'official-community-preview.json' if selected_task == TASK else 'community-parent-preview.json'
    (output / preview_name).write_text(json.dumps(result, indent=2) + '\n')
    return result


def save(path, value):
    # Exclusive creation preserves historical approval/verification artifacts.
    with Path(path).open('x', encoding='utf-8') as stream:
        json.dump(value, stream, indent=2)
        stream.write('\n')


def main(task=TASK):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('plan', 'resolve', 'prepare', 'verify', 'verify-current-state'))
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--project-root', type=Path)
    parser.add_argument('--owner-evidence', type=Path)
    parser.add_argument('--context', type=Path)
    parser.add_argument('--row-id')
    parser.add_argument('--parent-id')
    parser.add_argument('--parent-number')
    args = parser.parse_args()
    try:
        require(not args.output.exists(), 'Output already exists; use a new artifact path.')
        data = H.read_json(args.input)
        if args.action == 'plan':
            result = build(data, task=task)
            save(args.output, result)
        else:
            require(args.project_root is not None, 'Live reads/preparation require the active project.')
            project = args.project_root.resolve(strict=True)
            for path in (args.input, args.output, args.owner_evidence, args.context):
                if path is not None:
                    require(H.inside(path, project), 'Runtime input/output artifacts must belong to the selected project.')
            provider = LiveProvider(project, H.read_json(args.owner_evidence) if args.owner_evidence else None, task=task)
            if args.action == 'resolve':
                result = resolve(data, provider)
                save(args.output, result)
            elif args.action == 'prepare':
                require(args.context is not None and bool(args.row_id), 'Prepare requires task context and row ID.')
                result = prepare(data, args.row_id, project, args.context, args.output, provider, proposal_path=args.input)
            else:
                require(data.get('task') == task, 'Proposal belongs to another community task.')
                verify_fingerprint(data)
                rows = [r for r in data['rows'] if r['row_id'] == args.row_id]
                require(len(rows) == 1, 'Verify requires one proposal row ID.')
                result = (verify_current_state(rows[0], provider) if args.action == 'verify-current-state' else
                          verify(rows[0], {'id': args.parent_id, 'number': args.parent_number}, provider))
                save(args.output, result)
        print(json.dumps({'status': result['status'], 'output': str(args.output), 'write_eligible': False}))
        return 2 if result['status'] in ('blocked', 'partial', 'failed_verification') else 0
    except Exception as exc:
        # Keep provider bodies and file contents out of diagnostics.
        message = str(exc) if isinstance(exc, (ContractError, R.ResolutionError)) else 'Invalid input, unavailable provider or artifact persistence failure; inspect the owning workflow.'
        print(json.dumps({'status': 'blocked', 'message': message,
                          'failure_class': getattr(exc, 'failure_class', 'artifact persistence' if isinstance(exc, OSError) else 'input_validation')}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
