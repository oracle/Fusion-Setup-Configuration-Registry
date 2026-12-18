"""Course intent initialization and historical helpers; prepare/preview are retired.

New execution uses course_session_runner. Historical helpers grant no approval.
"""
import argparse
from copy import deepcopy
import csv
import io
import json
from pathlib import Path

from catalog_access import validate_envelope
from catalog_identity import proxy_policy
from catalog_preflight import assess
from catalog_foundations import FoundationReads
from community_create_handoff import shared, digest, read_json, inside, run_preflight, require
from community_create_resolver import REPO
from course_write_preflight import checker, checker_input, validate_final
import course_combined_create as combined

TASK_CODE = "CUSTOM_COURSES"


class CourseGateError(ValueError):
    def __init__(self, rule):
        self.course_rule = rule
        super().__init__('Course readiness gate unresolved')


def require_report(report, *, early=False):
    blocked = [b for b in report['blockers'] if not early or b['requirement'] != 'final_artifact']
    if blocked:
        raise CourseGateError(blocked[0]['requirement'])


def configured_target(project, request):
    # Constructor reads configuration and Run Book binding only; no transport.
    selected_reader = FoundationReads(project, "manage-courses")
    require(all(str(getattr(selected_reader, key)) == request[key] for key in ("host", "environment", "runbook_ref")),
            "Configured environment differs from the retained Course request")


def selected(project_root, context_path, request):
    project, context = Path(project_root).resolve(strict=True), Path(context_path).resolve(strict=True)
    require(inside(project, REPO / "project") and inside(context, project), "Use the selected project and its retained task context")
    guard = shared("course_handoff_guard", "core/runbook/scripts/runbook_guard.py")
    binding = guard.require_project_runbook(project)
    require(guard.server_identity(request["host"]) == binding["serverUrl"]
            and request["runbook_ref"] == binding["workerJourneyId"], "Course target or Run Book changed")
    tasks = [t for t in read_json(context).get("tasks", []) if t.get("task_code") == TASK_CODE]
    require(len(tasks) == 1, "Task context must select one Courses task")
    task = tasks[0]
    skill = REPO / "pillars/hcm/learning-management/learning-catalog/manage-courses"
    require((REPO / task.get("skill_path", "")).resolve() in (skill, skill / "SKILL.md")
            and type(task.get("sequence")) is int and task["sequence"] > 0, "Course task identity is invalid")
    return project, context, task, binding


def source_bytes(request, facts, loader):
    """Core serializes each exact section. The empty root header selects the BO."""
    value = checker_input(request, facts)
    if value.get("mode") == combined.MODE:
        parts = []
        for section, rows in (("learningCourses", value["rows"]), ("activities", value["activityRows"])):
            buffer = io.StringIO(newline="")
            writer = csv.writer(buffer)
            names = list(rows[0]["payload"])
            writer.writerow(names)
            writer.writerows([row["payload"][name] for name in names] for row in rows)
            parts.append(loader._csv_to_dat(Path(section + ".csv"), buffer.getvalue().encode(), discriminator=section))
        return b"\n".join(p.rstrip(b"\n") for p in parts) + b"\n"
    rows = value.get("activityRows") if value.get("mode") == "association" else value["rows"]
    section = "activities" if value.get("mode") == "association" else "learningCourses"
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    names = list(rows[0]["payload"])
    writer.writerow(names)
    for row in rows:
        writer.writerow([row["payload"][name] for name in names])
    dat = loader._csv_to_dat(Path(section + ".csv"), buffer.getvalue().encode(), discriminator=section)
    if section == "activities":
        dat = b"METADATA|learningCourses|learningItemNumber|RestAction\n" + dat
    return dat


def initialize(*, request_path, context_path, project_root, output_path):
    """Persist the import key before evidence collection; safely reuse on resume."""
    request = read_json(request_path)
    project, _, _, _ = selected(project_root, context_path, request)
    configured_target(project, request)
    destination = Path(output_path).resolve()
    require(inside(request_path, project) and inside(destination, project), "Retain Course intent in the selected project")
    if destination.exists():
        retained = read_json(destination)
        # A missing original key is filled only from the persisted request.
        candidate = deepcopy(request)
        candidate.setdefault("inputs", {}).setdefault(combined.KEY, retained.get("inputs", {}).get(combined.KEY))
        require(combined.initialize_request(candidate) == retained, "Retained Course request differs; use a new request path")
    else:
        retained = combined.initialize_request(request)
        with destination.open("x", encoding="utf-8") as stream:
            json.dump(retained, stream, indent=2)
            stream.write("\n")
    return {"status": "awaiting_foundation_evidence", "requestPath": str(destination), "write_eligible": False}


def prepare(*, request_path, evidence_path, context_path, project_root, output_dir, no_proxy=False, timeout=180):
    raise ValueError('CRS-RETIRED-HANDOFF: use course_session_runner.py and its live Core approval; saved Course preflights are retired')


def preview(*, request_path, evidence_path, context_path, project_root, preflight_path, rule_results_path, output_path):
    raise ValueError('CRS-RETIRED-HANDOFF: use course_session_runner.py; saved Course previews cannot authorize execution')


def result_evaluator(request):
    """Select the declared bounded result owner; never infer success or replay."""
    import course_field_update as fields
    import course_parent_create as parent
    if fields.applies(request):
        import course_field_readback
        return course_field_readback
    if parent.applies(request):
        parent.proposed(request)
        import course_parent_readback
        return course_parent_readback
    import course_child_eligibility as children
    if request.get('operation') == 'update' and children.association_requested(request):
        import course_association_readback
        return course_association_readback
    raise ValueError("Use the existing association/activation or combined-create result workflow for this operation")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    initial = commands.add_parser("initialize")
    for name in ("request", "context", "project-root", "output"):
        initial.add_argument("--" + name, required=True, type=Path)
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
    if args.command in ('prepare', 'preview'):
        print(json.dumps({'status': 'blocked', 'message': 'CRS-RETIRED-HANDOFF: use course_session_runner.py and a fresh live session',
                          'automaticRetry': False}))
        return 2
    try:
        if args.command == "initialize":
            print(json.dumps(initialize(request_path=args.request, context_path=args.context,
                project_root=args.project_root, output_path=args.output), indent=2))
            return 0
        common = dict(request_path=args.request, evidence_path=args.evidence, context_path=args.context, project_root=args.project_root)
        result = (prepare(**common, output_dir=args.output_dir, no_proxy=args.no_proxy) if args.command == "prepare" else
                  preview(**common, preflight_path=args.preflight, rule_results_path=args.rule_results, output_path=args.output))
        print(json.dumps(result, indent=2))
        return 0
    except Exception as exc:
        import course_run_state as state
        import uuid
        try:
            request = read_json(args.request)
            project, _, _, _ = selected(args.project_root, args.context, request)
            diagnostic = state.diagnostic(request, args.command, exc)
            path = project / 'state/runs/manage-courses' / (state.safe_id(request['row_id']) + '-' + uuid.uuid4().hex + '.json')
            state.persist(path, diagnostic, project)
            diagnostic['diagnostic_ref'] = str(path)
            print(json.dumps(diagnostic))
            return 2
        except Exception:
            pass  # Preserve the original sanitized failure if diagnostic persistence also fails.
        # Core raises its own DataLoadError type; never print its private response
        # or lose a partial preparation by attempting an automatic replay.
        stage = getattr(exc, "stage", "course-preparation")
        known_stages = {"approval", "artifact-persistence", "authentication", "file-validation", "business-object-validation"}
        stage = stage if stage in known_stages else "course-preparation"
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
        print(json.dumps({"status": "blocked", "stage": stage, "failureClass": failure,
                          "write_eligible": False, "automaticRetry": False,
                          "message": "Course preparation or preview failed; inspect retained evidence and core diagnostics. No load submitted."}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
