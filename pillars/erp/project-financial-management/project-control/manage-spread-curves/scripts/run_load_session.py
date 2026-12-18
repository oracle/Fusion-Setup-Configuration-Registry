#!/usr/bin/env python3
"""Offline task preflight; live loads use the owning core Data Loader workflow."""
import argparse
import json
from pathlib import Path
import re

import prepare_import as preparer
import validate_import as validator

REPOSITORY = Path(__file__).resolve().parents[6]


def inside(path, root):
    path, root = Path(path).absolute(), Path(root).absolute()
    if root.resolve() != root or ".." in root.parts:
        raise ValueError("SYMLINK_PATH_UNSUPPORTED")
    if ".." in path.parts or not path.resolve().is_relative_to(root.resolve()):
        raise ValueError("PATH_OUTSIDE_ACTIVE_PROJECT")
    for part in (path, *path.parents):
        if part.is_symlink():
            raise ValueError("SYMLINK_PATH_UNSUPPORTED")
        if part == root:
            break
    return path.resolve()


def preflight(args):
    """Local artifact/intent check only; core owns active Run Book and target checks."""
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", args.project_id) or args.project_id == "_template":
        raise ValueError("INVALID_PROJECT_ID")
    project = REPOSITORY / "project" / args.project_id
    if project.is_symlink():
        raise ValueError("SYMLINK_PATH_UNSUPPORTED")
    state = json.loads(inside(project / "state/project-state.json", project).read_text())
    if state.get("project_id") != args.project_id:
        raise ValueError("PROJECT_IDENTITY_MISMATCH")
    source = inside(args.source, project / "artifacts")
    template = inside(args.template, project / "exports").read_bytes()
    baseline = inside(args.baseline, project / "exports").read_bytes()
    request = json.loads(inside(args.request, project / "artifacts").read_text())
    selection = json.loads(inside(args.task_context, project).read_text())
    selected = [row for row in selection.get("tasks", [])
                if isinstance(row, dict) and row.get("sequence") == args.sequence]
    if len(selected) != 1 or selected[0].get("task_code") != validator.TASK:
        raise ValueError("TASK_SELECTION_REQUIRED")
    expected, report = preparer.prepare_archive(template, baseline, request, environment=args.environment)
    if expected is None or report["status"] != "locally_valid":
        return report
    actual = validator.read_package(source.read_bytes(), environment=args.environment)
    wanted = validator.read_package(expected, environment=args.environment)
    if any(actual[key] != wanted[key] for key in ("metadata", "headers", "rows")):
        raise ValueError("SOURCE_REQUEST_MISMATCH")
    return dict(status="preflight_passed", execution="not_started",
                taskCode=validator.TASK, parentCount=len(actual["rows"][validator.PARENT]),
                workflowOwnedChecks=["Active Run Book, configured target and privileges",
                                     "Live metadata, final-archive task rules and immutable approval"],
                nextAction="Follow core.data-loader preflight and the public Task Hook data-load, build-data-load-preview, approval and archive-verification lifecycle.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-id", required=True)
    for name in ("source", "template", "baseline", "request", "task-context"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--sequence", type=int, required=True)
    parser.add_argument("--environment", required=True)
    parser.add_argument("--properties", type=Path, help="Compatibility option; pass this only to the owning core workflow.")
    parser.add_argument("--run-config", type=Path, help="Compatibility option; core owns Run Book configuration.")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--interactive-session", action="store_true", help="Retired task adapter; returns the public workflow next action without starting a load.")
    args = parser.parse_args()
    if args.interactive_session:
        print(json.dumps(dict(status="blocked", execution="not_started", code="USE_CORE_DATA_LOADER_WORKFLOW", failureClass="input_validation", stage="task-preflight",
                              nextAction="Follow core.data-loader SKILL.md and core.data-loader.task-hook: data-load, build-data-load-preview, approve-data-load-preview and verify-approved-data-load-archive. No task-owned session or import is started.")))
        return 1
    try:
        result = preflight(args)
    except (ValueError, OSError, KeyError, TypeError, AttributeError) as exc:
        result = dict(status="blocked", execution="not_started", code="TASK_PREFLIGHT_FAILED",
                      stage="task-preflight", failureClass="artifact_persistence" if isinstance(exc, OSError) else "input_validation",
                      nextAction="Check selected project/task identity, native artifacts, original request and declared reference evidence.")
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "preflight_passed" else 1


if __name__ == "__main__":
    raise SystemExit(main())
