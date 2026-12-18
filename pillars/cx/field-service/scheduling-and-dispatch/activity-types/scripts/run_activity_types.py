#!/usr/bin/env python3
"""Run Activity Types through the shared Field Service task workflow."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import tempfile

SHARED = Path(__file__).resolve().parents[2] / "scripts"
sys.path.insert(0, str(SHARED))
from task_orchestration import REST_SERVICE, add_service_argument, PartialExecutionBlocked, WorkflowBlocked, progress_after_persistence_failure, run
from task_adapter import ActivityTypesAdapter
from diagnostic_output import emit_workflow_error

ROOT = Path(__file__).resolve().parents[6]
from token_usage_logger import append_token_usage_log, utc_now
from project_workspace_paths import ProjectWorkspace


SKILL_ID = "cx.field-service.scheduling-and-dispatch.activity-types"
TASK_CODE = "ORA_FFS_TS_ACTIVITY_TYPES"


def _under(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def _transient_output(path: Path) -> bool:
    """Exact previews contain customer configuration and may only live in OS temp."""
    roots = {Path(tempfile.gettempdir()).resolve(), Path("/tmp").resolve(), Path("/private/tmp").resolve()}
    return any(_under(path, root) for root in roots)


def _workspace_io(project_id: str) -> ProjectWorkspace:
    try:
        return ProjectWorkspace(project_id, repository_root=ROOT)
    except (OSError, ValueError) as error:
        raise WorkflowBlocked("project_id must reference a single initialized project workspace without symlinks.") from error


def _project_workspace(project_id: str) -> Path:
    return _workspace_io(project_id).path

def _environment(properties: Path) -> str:
    try:
        values = dict(
            line.split("=", 1)
            for line in properties.read_text(encoding="utf-8").splitlines()
            if "=" in line
        )
    except OSError:
        return "unavailable"
    return values.get("environment", "unavailable").strip() or "unavailable"


def _persist_redacted_evidence(project_id: str, result: dict[str, object], properties: Path) -> Path:
    workspace = _project_workspace(project_id)
    run_root = workspace / "state" / "runs"
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    evidence = {
        "taskCode": TASK_CODE,
        "skillId": SKILL_ID,
        "status": result.get("status", "blocked"),
        "stage": result.get("stage", "preview" if result.get("status") == "approval_required" else "completed"),
        "environment": _environment(properties),
        "executionDirection": result.get("executionDirection"),
        "sha256": result.get("sha256"),
        "requestCount": result.get("requestCount", len(result.get("verified", []))),
        "completedCount": result.get("completedCount", len(result.get("verified", []))),
        "checksRun": result.get("checksRun", []),
        "unchangedCount": result.get("unchangedCount", 0),
        "designReview": result.get("designReview", {"status": "not_run", "issueCount": 0, "ruleIds": []}),
        "artifactRefs": [],
        "redaction": "No credentials, tokens, request bodies, baselines, labels, response bodies, or customer values persisted.",
    }
    for key in ("failureClass", "recommendedAction", "message", "errors", "safeSummary", "apiFailureClass", "completedSequences"):
        if key in result:
            evidence[key] = result[key]
    path = run_root / f"activity-types-{timestamp}.json"
    _workspace_io(project_id).write_json(path, evidence)
    return path


def _update_project_state(project_id: str, evidence: Path, status: str) -> None:
    """Record only the safe run reference in durable project state."""
    workspace = _project_workspace(project_id)
    path = workspace / "state" / "project-state.json"
    try:
        state = _workspace_io(project_id).read_json("state/project-state.json")
    except (OSError, json.JSONDecodeError) as error:
        raise WorkflowBlocked("Project state could not be read for redacted run recording.") from error
    if not isinstance(state, dict):
        raise WorkflowBlocked("Project state is not a JSON object for redacted run recording.")
    state["latest_run_ref"] = str(evidence.relative_to(ROOT.resolve()))
    active = state.get("active_skill_path")
    if isinstance(active, list) and SKILL_ID not in active:
        state["active_skill_path"] = [*active, SKILL_ID]
    state["updated_at"] = utc_now()
    state["status"] = "blocked" if status in {"blocked", "partial_failure"} else "in_progress"
    _workspace_io(project_id).write_json("state/project-state.json", state, replace=True)


def _record_token_usage(project_id: str, evidence: Path, status: str) -> None:
    append_token_usage_log(
        project_id=project_id,
        skill_id=SKILL_ID,
        task=TASK_CODE,
        trigger="task runner",
        activity_start_time=utc_now(),
        artifact_paths=[evidence],
        files_read=1,
        notes=f"Redacted {status} workflow evidence only; no customer payload retained.",
        root=ROOT,
    )


def _blocked_result(error: Exception) -> dict[str, object]:
    message = str(error)
    if "checksum" in message:
        failure_class, action = "approval_blocker", "Create and approve a fresh immutable preview checksum."
    elif "cannot execute" in message:
        failure_class, action = "catalog_mismatch", "Use the declared ora_rest_execution contract; unsupported directions stop before transport."
    elif message.startswith(("GET ", "PUT ", "POST ")):
        failure_class, action = "fusion_api", "Correct the environment or API issue, then create a fresh preview."
    elif "environment" in message.lower():
        failure_class, action = "transport_or_environment", "Select a valid FSCR environment profile and rerun preview."
    else:
        failure_class, action = "input_validation", "Correct the reported validation issue and rerun preview."
    return {
        "status": "blocked",
        "stage": "validation_or_preflight",
        "failureClass": failure_class,
        "message": "Activity Types workflow blocked before a write was attempted.",
        "recommendedAction": action,
        "errors": [{"stage": "validation_or_preflight", "entity_id": "workflow", "failure_class": failure_class, "recommended_action": action}],
    }


def _safe_result(result: dict[str, object], evidence: Path) -> dict[str, object]:
    """Return the exact preview only to the active caller; durable evidence stays redacted."""
    summary = {
        key: result[key]
        for key in ("status", "taskCode", "sha256", "requestCount", "executionDirection", "stage", "unchangedCount", "designReview", "checksRun")
        if key in result
    }
    if isinstance(result.get("verified"), list):
        summary["verifiedCount"] = len(result["verified"])
    if isinstance(result.get("failures"), list):
        summary["failureCount"] = len(result["failures"])
    if result.get("status") == "approval_required" and isinstance(result.get("exactPreview"), dict):
        summary["exactPreview"] = result["exactPreview"]
    summary["service"] = REST_SERVICE
    summary["redactedEvidence"] = str(evidence)
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    add_service_argument(parser)
    parser.add_argument("--workbook", type=Path, required=True)
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--execution-direction", choices=("ora_rest_execution",))
    parser.add_argument("--mode", choices=("preview", "execute"), default="preview")
    parser.add_argument("--approve-checksum")
    parser.add_argument("--properties", type=Path, default=ROOT / "core/auth/fusionEnv.properties")
    parser.add_argument("--output", type=Path, required=True, help="Ephemeral exact preview under the OS temporary directory; never under project/.")
    args = parser.parse_args()
    result = None
    try:
        _project_workspace(args.project_id)
        if not _transient_output(args.output):
            raise WorkflowBlocked("Immutable preview output must be under the OS temporary directory because it contains customer configuration.")
        result = run(
            ActivityTypesAdapter(), args.workbook, args.execution_direction, args.mode,
            args.approve_checksum, args.properties, args.output,
            include_exact_preview=args.mode == "preview",
        )
        result["service"] = REST_SERVICE
        result["executionDirection"] = args.execution_direction or "ora_rest_execution"
        result["stage"] = "preview" if result.get("status") == "approval_required" else "completed"
        evidence = _persist_redacted_evidence(args.project_id, result, args.properties)
        _update_project_state(args.project_id, evidence, str(result["status"]))
        _record_token_usage(args.project_id, evidence, str(result["status"]))
        print(json.dumps(_safe_result(result, evidence), sort_keys=True))
        return 0
    except PartialExecutionBlocked as error:
        result = error.as_result()
        try:
            evidence = _persist_redacted_evidence(args.project_id, result, args.properties)
            _update_project_state(args.project_id, evidence, "partial_failure")
            _record_token_usage(args.project_id, evidence, "partial_failure")
        except (OSError, ValueError, WorkflowBlocked):
            result["errors"].append({"stage": "project_evidence", "failure_class": "artifact_persistence",
                "message": "Partial execution evidence could not be saved.", "recommended_action": "Preserve this returned result and repair storage; do not replay verified requests."})
        emit_workflow_error(f"Activity Types workflow blocked: {error}", task_code=TASK_CODE, result=result)
        return 2
    except (OSError, ValueError, WorkflowBlocked, RuntimeError) as error:
        retained = progress_after_persistence_failure(result)
        if retained is not None:
            print(json.dumps(retained, sort_keys=True), file=sys.stderr)
            return 2
        try:
            evidence = _persist_redacted_evidence(args.project_id, _blocked_result(error), args.properties)
            _update_project_state(args.project_id, evidence, "blocked")
            _record_token_usage(args.project_id, evidence, "blocked")
        except (OSError, ValueError, WorkflowBlocked):
            pass
        emit_workflow_error(f"Activity Types workflow blocked: {error}", task_code=TASK_CODE,
                            failure_class=getattr(error, 'failure_class', 'input_validation'))
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
