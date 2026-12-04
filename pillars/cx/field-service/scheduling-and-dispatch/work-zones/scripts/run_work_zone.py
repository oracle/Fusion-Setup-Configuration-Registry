#!/usr/bin/env python3
"""Run Work Zones only through the shared Field Service task workflow."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import sys


SHARED = Path(__file__).resolve().parents[2] / "scripts"
sys.path.insert(0, str(SHARED))
from task_orchestration import REST_SERVICE, add_service_argument, PartialExecutionBlocked, WorkflowBlocked, progress_after_persistence_failure, run
from task_adapter import WorkZonesAdapter


ROOT = Path(__file__).resolve().parents[6]
from project_workspace_paths import ProjectWorkspace



def _workspace_io(project_id: str) -> ProjectWorkspace:
    try:
        return ProjectWorkspace(project_id, repository_root=ROOT)
    except (OSError, ValueError) as error:
        raise WorkflowBlocked("project_id must reference a single initialized project workspace without symlinks.") from error


def _project_evidence(project_id: str, path: Path) -> Path:
    try:
        return _workspace_io(project_id).validate_destination(path.absolute())
    except (OSError, ValueError) as error:
        raise WorkflowBlocked("output must be a nonsymlinked evidence path under the selected initialized project workspace.") from error

def _environment(properties: Path) -> str:
    try:
        values = dict(
            line.split("=", 1) for line in properties.read_text(encoding="utf-8").splitlines()
            if "=" in line
        )
    except OSError:
        return "unavailable"
    return values.get("environment", "unavailable").strip() or "unavailable"


def _persist_redacted_run(project_id: str, result: dict[str, object], properties: Path) -> Path:
    run_root = _workspace_io(project_id).path / "state" / "runs"
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    evidence = {
        "taskCode": "ORA_FFS_TS_WORK_ZONES",
        "skillId": "cx.field-service.scheduling-and-dispatch.work-zones",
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
    for key in ("failureClass", "completedCount", "safeSummary", "message", "recommendedAction", "errors", "apiFailureClass", "completedSequences"):
        if key in result:
            evidence[key] = result[key]
    path = run_root / f"work-zones-{timestamp}.json"
    _workspace_io(project_id).write_json(path, evidence)
    return path


def _append_token_usage(project_id: str, started_at: str, result: dict[str, object]) -> None:
    log = ROOT / "project" / project_id / "artifacts" / "shared" / "token-usage" / "current" / "token-usage-log.md"
    estimated_output = max(1, len(json.dumps(result, sort_keys=True)) // 4)
    row = (
        f"| {started_at} | cx.field-service.scheduling-and-dispatch.work-zones | Work Zones REST workflow | CLI | 2 | 3 | 0 | {estimated_output} | {estimated_output} | chars/4 estimate | "
        f"status={result.get('status', 'blocked')}; redacted evidence only. |\n"
    )
    _workspace_io(project_id).append_text(log, row)


def _failure_class(error: Exception) -> str:
    if isinstance(error, WorkflowBlocked):
        return error.failure_class
    if isinstance(error, OSError):
        return "artifact_persistence"
    return "input_validation"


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
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    result = None
    project_ready = False
    started_at = datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")
    try:
        if arguments.include_exact_preview and arguments.mode != "preview":
            raise WorkflowBlocked("--include-exact-preview is available only in preview mode.")
        output = _project_evidence(arguments.project_id, arguments.output)
        project_ready = True
        result = run(WorkZonesAdapter(), arguments.workbook, arguments.execution_direction, arguments.mode, arguments.approve_checksum, arguments.properties, output, include_exact_preview=arguments.include_exact_preview)
        result["service"] = REST_SERVICE
        _persist_redacted_run(arguments.project_id, result, arguments.properties)
        _append_token_usage(arguments.project_id, started_at, result)
        print(json.dumps(result, ensure_ascii=False, sort_keys=True))
        return 0
    except PartialExecutionBlocked as error:
        result = error.as_result()
        try:
            evidence = _persist_redacted_run(arguments.project_id, result, arguments.properties)
            _append_token_usage(arguments.project_id, started_at, result)
        except (OSError, ValueError, WorkflowBlocked):
            result["errors"].append({"stage": "project_evidence", "failure_class": "artifact_persistence",
                "message": "Partial execution evidence could not be saved.", "recommended_action": "Preserve this returned result and repair storage; do not replay verified requests."})
        print(json.dumps(result, sort_keys=True), file=sys.stderr)
        print(f"Work Zones workflow blocked: {error}", file=sys.stderr)
        return 2
    except (OSError, ValueError, WorkflowBlocked) as error:
        retained = progress_after_persistence_failure(result)
        if retained is not None:
            print(json.dumps(retained, sort_keys=True), file=sys.stderr)
            return 2
        try:
            if project_ready:
                result = {
                    "status": "blocked", "stage": "validation_or_preflight", "failureClass": _failure_class(error),
                    "message": "Work Zones workflow blocked before a write was attempted.",
                    "recommendedAction": "Correct the reported workbook, design, environment, or preflight issue, then create a fresh preview.",
                }
                _persist_redacted_run(arguments.project_id, result, arguments.properties)
                _append_token_usage(arguments.project_id, started_at, result)
        except (OSError, ValueError, WorkflowBlocked):
            pass
        print(f"Work Zones workflow blocked: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
