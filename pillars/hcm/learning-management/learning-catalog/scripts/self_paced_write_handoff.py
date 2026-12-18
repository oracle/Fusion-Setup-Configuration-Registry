"""SPL handoff guard and historical serializer/readback helpers.

File-based prepare/preview is retired in Core and fails closed before writes.
Use self_paced_load_session for the new retained live-session contract. These helpers never upload, approve or retry.
"""
import argparse
import csv
import io
import json
from pathlib import Path

from catalog_foundations import FoundationReads
from community_create_handoff import shared, read_json, inside, require
from community_create_resolver import REPO
import self_paced_state as state
import self_paced_content_contract as content_contract

checker = state.checker
checker_input = state.checker_input
validate_final = state.validate_artifact

TASK_CODE = "CUSTOM_SELF_PACED_LEARNING"


class SPLGateError(ValueError):
    def __init__(self, rule):
        self.self_paced_rule = rule
        super().__init__('Self-paced learning readiness gate unresolved')


def require_report(report, *, early=False):
    blocked = [b for b in report['blockers'] if not early or b['requirement'] != 'final_artifact']
    if blocked:
        raise SPLGateError(blocked[0]['requirement'])


def configured_target(project, request):
    # Constructor reads configuration and Run Book binding only; no transport.
    selected_reader = FoundationReads(project, "manage-self-paced-learning")
    require(all(str(getattr(selected_reader, key)) == request[key] for key in ("host", "environment", "runbook_ref")),
            "Configured environment differs from the retained Self-paced learning request")


def recheck_registration(project, request, facts, *, reader_factory=FoundationReads):
    """Invoke again immediately before executing an approved, retained preview."""
    reads = reader_factory(project, 'manage-self-paced-learning')
    require(all(str(getattr(reads, k)) == request[k] for k in ('host', 'environment', 'runbook_ref')),
            'Registration reader differs from the selected target')
    schema, registration = reads.loader()
    current = state.registration_contract.contract(schema, registration, content=request['operation'] == 'create',
                                                   binaries=content_contract.binary_applies(request),
                                                   all_sections=True, describe=reads.get(state.PATH + '/describe'),
                                                   request=request, qualification=facts.get('registration_qualification'))
    expected = facts['self_paced_snapshot']['loaderContract'].get('registration_contract')
    state.registration_contract.require_same(expected, current)
    recheck_audience_registration(request, facts, reads)
    return current


def recheck_audience_registration(request, facts, reads):
    if request.get('audience_intent'):
        from self_paced_audience import validate_loader_schema, read_loader_schema
        current = validate_loader_schema(read_loader_schema(reads))
        require(current == facts.get('learner_audience', {}).get('loader'),
                'Audience registration changed before parent submission; refresh the preview')


def recheck_registrations(project, members, *, reader_factory=FoundationReads):
    """One current metadata read, independently checked against each member contract."""
    reads = reader_factory(project, 'manage-self-paced-learning')
    require(all(all(str(getattr(reads,k)) == m['request'][k] for k in
                    ('host','environment','runbook_ref')) for m in members),
            'Batch registration reader differs from selected target')
    schema, registration = reads.loader()
    describe = reads.get(state.PATH + '/describe')
    for member in members:
        request, facts = member['request'], member['evidence']['foundations']
        current = state.registration_contract.contract(schema, registration, content=request['operation'] == 'create',
            binaries=content_contract.binary_applies(request), all_sections=True,
            describe=describe, request=request, qualification=facts.get('registration_qualification'))
        state.registration_contract.require_same(
            facts['self_paced_snapshot']['loaderContract']['registration_contract'], current)
        recheck_audience_registration(request, facts, reads)
    return reads


def selected(project_root, context_path, request):
    project, context = Path(project_root).resolve(strict=True), Path(context_path).resolve(strict=True)
    require(inside(project, REPO / "project") and inside(context, project), "Use the selected project and its retained task context")
    guard = shared("self_paced_handoff_guard", "core/runbook/scripts/runbook_guard.py")
    binding = guard.require_project_runbook(project)
    require(guard.server_identity(request["host"]) == binding["serverUrl"]
            and request["runbook_ref"] == binding["workerJourneyId"], "Self-paced learning target or Run Book changed")
    tasks = [t for t in read_json(context).get("tasks", []) if t.get("task_code") == TASK_CODE]
    require(len(tasks) == 1, "Task context must select one Self-Paced Learning task")
    task = tasks[0]
    skill = REPO / "pillars/hcm/learning-management/learning-catalog/manage-self-paced-learning"
    require((REPO / task.get("skill_path", "")).resolve() in (skill, skill / "SKILL.md")
            and type(task.get("sequence")) is int and task["sequence"] > 0, "Self-paced learning task identity is invalid")
    return project, context, task, binding


def source_rows(request, facts, now=None):
    """Exact rows for the SPL workbook helper; Core still owns serialization."""
    from self_paced_workflow import require_file_creation_route
    require_file_creation_route(request)
    from self_paced_url_lifecycle import require as require_url_lifecycle
    require_url_lifecycle(request, facts, now)
    payload = state.proposed(request)
    sections = [(state.ROOT, state.create_linkage.parent_row(request, payload))]
    if request['operation'] == 'create':
        selected_content = content_contract.assess(request, facts.get('child_eligibility'), now)
        require(selected_content['status'] == 'satisfied', 'Resolve current URL content capability')
        if content_contract.binary_applies(request):
            import self_paced_binary_contract as binary
            child, attachment = binary.child_rows(selected_content)
            sections.extend((('content', child), ('contentBinaries', attachment)))
        else:
            sections.append(('content', state.create_linkage.content_row(request, selected_content)))
    from self_paced_evaluation import row as evaluation_row
    if 'evaluation' in request.get('inputs', {}):
        sections.append(('learnerFeedback', evaluation_row(request, facts.get('child_eligibility', {}).get('evaluation'), now)))
    return dict(sections)


def source_bytes(request, facts, loader):
    sections = source_rows(request, facts)
    parts = []
    for section, row in sections.items():
        buffer = io.StringIO(newline='')
        writer = csv.writer(buffer)
        writer.writerow(list(row))
        writer.writerow(list(row.values()))
        parts.append(loader._csv_to_dat(Path(section + '.csv'), buffer.getvalue().encode(), discriminator=section))
    return b'\n'.join(p.rstrip(b'\n') for p in parts) + b'\n'


def prepare(*, request_path, evidence_path, context_path, project_root, output_dir, no_proxy=False, timeout=180):
    """Retired file handoff: stop before creating files or invoking Core."""
    from self_paced_load_session import require_submission_binding
    require_submission_binding()


def preview(*, request_path, evidence_path, context_path, project_root, preflight_path, rule_results_path, output_path):
    """A saved preview cannot be revived in Core's current live session."""
    from self_paced_load_session import require_submission_binding
    require_submission_binding()


def result_evaluator(request):
    state.proposed(request)
    import self_paced_readback
    return self_paced_readback


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser('initialize', help='Retain one create routing key before collecting evidence; never submits')
    for name in ('request', 'context', 'project-root', 'output'):
        init.add_argument('--' + name, required=True, type=Path)
    for command in ("prepare", "preview"):
        sub = commands.add_parser(command)
        for name in ("request", "evidence", "context", "project-root"):
            sub.add_argument("--" + name, required=True, type=Path)
        if command == "prepare":
            sub.add_argument("--output-dir", required=True, type=Path)
            sub.add_argument("--no-proxy", action="store_true")
        else:
            for name in ("preflight", "rule-results", "output"):
                sub.add_argument("--" + name, required=True, type=Path)
    args = parser.parse_args()
    try:
        if args.command == 'initialize':
            request = read_json(args.request)
            project, _, _, _ = selected(args.project_root, args.context, request)
            state.create_linkage.initialize(request, project, args.output)
            print(json.dumps({'status': 'initialized', 'request': str(args.output), 'write_eligible': False}))
            return 0
        common = dict(request_path=args.request, evidence_path=args.evidence, context_path=args.context, project_root=args.project_root)
        result = (prepare(**common, output_dir=args.output_dir, no_proxy=args.no_proxy) if args.command == "prepare" else
                  preview(**common, preflight_path=args.preflight, rule_results_path=args.rule_results, output_path=args.output))
        print(json.dumps(result, indent=2))
        return 0
    except Exception as exc:
        import self_paced_run_state as monitor
        import uuid
        # Core raises its own DataLoadError type; never print its private response
        # or lose a partial preparation by attempting an automatic replay.
        stage = getattr(exc, "stage", "self_paced-preparation")
        known_stages = {"approval", "artifact-persistence", "authentication", "file-validation", "business-object-validation"}
        stage = stage if stage in known_stages else "self_paced-preparation"
        failure = {"approval": "approval_blocker", "artifact-persistence": "artifact_persistence",
                   "authentication": "auth/authz", "business-object-validation": "catalog_mismatch"}.get(stage, "input_validation")
        declared = getattr(exc, "failure_class", None)
        if declared in {"input_validation", "catalog_mismatch", "auth/authz", "transport/environment", "Fusion API", "process timeout", "process failed", "artifact_persistence", "approval_blocker"}:
            failure = declared
        http_status = getattr(exc, "http_status", None)
        if type(http_status) is int and http_status >= 400:
            failure = "auth/authz" if http_status in (401, 403) else "Fusion API"
        if isinstance(exc, OSError):
            failure = "artifact_persistence"
        diagnostic = {"status": "blocked", "stage": stage, "failureClass": failure,
                      "write_eligible": False, "automaticRetry": False,
                      "message": "SPL preparation or preview failed; inspect retained evidence and core diagnostics. No load submitted.",
                      "recommended_action": "Resolve the failed gate using retained artifacts before preparing a new preview."}
        if getattr(exc, 'self_paced_rule', None) == 'SPL-RETIRED-HANDOFF':
            from self_paced_load_session import qualification
            diagnostic.update(rule=qualification()['rule'], owner=qualification()['owner'],
                              message='Saved SPL prepare/preview handoffs are retired; use the current live-session adapter.',
                              recommended_action=qualification()['next_action'])
        try:
            request = read_json(args.request)
            project, _, _, _ = selected(args.project_root, args.context, request)
            diagnostic.update(environment=request['environment'], operation=request['operation'],
                              row_id=monitor.safe_id(request['row_id']),
                              rule=getattr(exc, 'self_paced_rule', 'SPL-WORKFLOW'))
            path = project / 'state/runs/manage-self-paced-learning' / (diagnostic['row_id'] + '-' + uuid.uuid4().hex + '.json')
            monitor.persist(path, diagnostic, project)
            diagnostic['diagnostic_ref'] = str(path)
        except Exception:
            diagnostic['persistence'] = 'unavailable; retain this sanitized diagnostic'
        print(json.dumps(diagnostic))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
