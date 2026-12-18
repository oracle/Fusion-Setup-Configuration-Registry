#!/usr/bin/env python3
"""Only entry point for Resource Types task execution."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys

SHARED = Path(__file__).resolve().parents[2] / "scripts"
sys.path.insert(0, str(SHARED))
from task_orchestration import REST_SERVICE, add_service_argument, PartialExecutionBlocked, WorkflowBlocked, progress_after_persistence_failure, run
from diagnostic_output import emit_workflow_error
from task_adapter import ResourceTypesAdapter

ROOT = Path(__file__).resolve().parents[6]
TASK_CODE = "ORA_FFS_TS_RESOURCE_TYPES"
from project_workspace_paths import ProjectWorkspace



def _workspace_io(project_id: str) -> ProjectWorkspace:
    try:
        return ProjectWorkspace(project_id, repository_root=ROOT)
    except (OSError, ValueError) as error:
        raise WorkflowBlocked("project_id must reference a single initialized project workspace without symlinks.") from error


def _under(path: Path, parent: Path) -> bool:
    try:
        path.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def _environment(properties: Path) -> str:
    try:
        values = dict(
            line.split("=", 1) for line in properties.read_text(encoding="utf-8").splitlines()
            if "=" in line
        )
    except OSError:
        return "unavailable"
    return values.get("environment", "unavailable").strip() or "unavailable"


def _persist_redacted_evidence(project_id: str, result: dict[str, object], properties: Path) -> Path:
    project_root = _workspace_io(project_id).path
    run_root = project_root / "state" / "runs"
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    evidence = {
        "taskCode": "ORA_FFS_TS_RESOURCE_TYPES",
        "skillId": "cx.field-service.scheduling-and-dispatch.resource-types",
        "status": result["status"],
        "designReview": result.get("designReview", {"status": "not_run", "issueCount": 0, "ruleIds": []}) if result else {"status": "not_run", "issueCount": 0, "ruleIds": []},
        "unchangedCount": result.get("unchangedCount", 0) if result else 0,
        "stage": result.get("stage", "preview" if result.get("status") == "approval_required" else "completed"),
        "environment": _environment(properties),
        "sha256": result.get("sha256"),
        "requestCount": result.get("requestCount", len(result.get("verified", []))),
        "checksRun": result.get("checksRun", []),
        "artifactRefs": [],
        "redaction": "No credentials, tokens, request bodies, baselines, labels, or payload values persisted.",
    }
    for key in ("completedSequences", "apiFailureClass", "safeSummary"):
        if key in result:
            evidence[key] = result[key]
    if "safeSummary" in result:
        evidence["safeFailureSummary"] = result["safeSummary"]
    if "failureClass" in result:
        evidence["failureClass"] = result["failureClass"]
    if "completedCount" in result:
        evidence["completedCount"] = result["completedCount"]
    if "message" in result:
        evidence["message"] = result["message"]
    if "recommendedAction" in result:
        evidence["recommendedAction"] = result["recommendedAction"]
    if "safeFailureSummary" in result:
        evidence["safeFailureSummary"] = result["safeFailureSummary"]
    if "errors" in result:
        evidence["errors"] = result["errors"]
    path = run_root / f"resource-types-{timestamp}.json"
    _workspace_io(project_id).write_json(path, evidence)
    return path


def _partial_failure_summary(error: PartialExecutionBlocked) -> str:
    """Persist only the shared workflow's safe diagnostic summary."""
    if isinstance(error.safe_summary, str) and error.safe_summary:
        return error.safe_summary
    status = re.search(r"\bHTTP\s+(\d{3})\b", str(error))
    return f"HTTP {status.group(1)}" if status else "Fusion REST client error"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    add_service_argument(parser)
    parser.add_argument("--workbook", type=Path, required=True)
    parser.add_argument("--execution-direction", choices=("ora_rest_execution",))
    parser.add_argument("--mode", choices=("preview", "execute"), default="preview")
    parser.add_argument("--approve-checksum")
    parser.add_argument("--include-exact-preview", action="store_true", help="Return the exact preview to the caller in preview mode; durable evidence remains redacted.")
    parser.add_argument("--properties", type=Path, default=ROOT / "core/auth/fusionEnv.properties")
    parser.add_argument("--project-id", required=True)
    parser.add_argument("--rationale-file", type=Path, help="Optional task-local rationale JSON; never store it in project evidence.")
    parser.add_argument("--english-names-file", type=Path, help="Required for future workbook mapping; never store it in project evidence.")
    parser.add_argument("--test-payload-file", type=Path, help="Restricted synthetic fscr_test_ fixture using the documented OFSC body; never use customer data.")
    parser.add_argument("--output", type=Path, required=True, help="Immutable preview output; do not place customer data in project evidence.")
    args = parser.parse_args()
    result = None
    project_ready = False
    try:
        if args.include_exact_preview and args.mode != "preview":
            raise WorkflowBlocked("--include-exact-preview is available only in preview mode.")
        _workspace_io(args.project_id)
        project_ready = True
        if _under(args.output, ROOT / "project" / args.project_id):
            raise WorkflowBlocked("Immutable preview output must not be persisted inside project evidence.")
        adapter = ResourceTypesAdapter(args.rationale_file, args.english_names_file, args.test_payload_file)
        result = run(adapter, args.workbook, args.execution_direction, args.mode, args.approve_checksum, args.properties, args.output, include_exact_preview=args.include_exact_preview)
        result["service"] = REST_SERVICE
        _persist_redacted_evidence(args.project_id, result, args.properties)
        print(json.dumps(result, sort_keys=True))
        return 0
    except PartialExecutionBlocked as error:
        result = error.as_result()
        try:
            evidence = _persist_redacted_evidence(args.project_id, result, args.properties)
        except (OSError, ValueError, WorkflowBlocked):
            result["errors"].append({"stage": "project_evidence", "failure_class": "artifact_persistence",
                "message": "Partial execution evidence could not be saved.", "recommended_action": "Preserve this returned result and repair storage; do not replay verified requests."})
        emit_workflow_error(f"Resource Types workflow blocked: {error}", task_code=TASK_CODE, result=result)
        return 2
    except (OSError, ValueError, WorkflowBlocked) as error:
        retained = progress_after_persistence_failure(result)
        if retained is not None:
            print(json.dumps(retained, sort_keys=True), file=sys.stderr)
            return 2
        try:
            if project_ready:
                failure_class = "fusion_api" if str(error).startswith(("GET ", "PUT ")) else "input_validation"
                _persist_redacted_evidence(args.project_id, {
                    "status": "blocked", "stage": "validation_or_preflight", "failureClass": failure_class,
                    "message": "Resource Types workflow blocked before a write was attempted.",
                    "recommendedAction": "Correct the workbook or preflight issue, then create a fresh preview.",
                    "errors": [{"stage": "validation_or_preflight", "entity_id": "workflow", "message": "Workflow blocked before a write was attempted.", "failure_class": "input_validation", "recommended_action": "Correct the reported issue and rerun preview."}],
                }, args.properties)
        except (OSError, ValueError, WorkflowBlocked):
            pass
        emit_workflow_error(f"Resource Types workflow blocked: {error}", task_code=TASK_CODE,
                            failure_class=getattr(error, 'failure_class', 'input_validation'))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
