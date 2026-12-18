#!/usr/bin/env python3
"""Delegate read-only load preflight to core; Task Hook and submission remain host-owned."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path
import re
import sys

from qualify_export_evidence import REPOSITORY, contained, path_alias
from evidence_io import read_evidence
from validate_import import TASK, ContractError, origin, require


def preflight(args):
    """Check task-owned paths/selection only; core owns its own execution guards."""
    require(bool(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", args.project_id)), "INVALID_PROJECT_ID")
    project = REPOSITORY / "project" / args.project_id
    require(project.is_dir() and not path_alias(project) and project.name != "_template", "ACTIVE_PROJECT_REQUIRED")
    state = contained(project / "state/project-state.json", project)
    state_data = json.loads(read_evidence(state))
    require(isinstance(state_data, dict) and state_data.get("project_id") == args.project_id,
            "PROJECT_IDENTITY_MISMATCH")
    source = contained(args.source, project / "artifacts")
    require(source.is_file() and source.suffix.lower() == ".zip", "NATIVE_ZIP_REQUIRED")
    task_context = contained(args.task_context, project)
    require(task_context.is_file() and args.sequence > 0, "TASK_SELECTION_REQUIRED")
    task_data = json.loads(read_evidence(task_context))
    require(isinstance(task_data, dict) and isinstance(task_data.get("tasks"), list), "TASK_SELECTION_REQUIRED")
    selected = [row for row in task_data["tasks"]
                if isinstance(row, dict) and row.get("sequence") == args.sequence]
    require(len(selected) == 1 and selected[0].get("task_code") == TASK, "TASK_SELECTION_REQUIRED")
    origin(args.environment)
    baseline = contained(args.baseline, project / "exports")
    require(baseline.is_file(), "BASELINE_REQUIRED")
    for name in ("context", "intent"):
        path = contained(getattr(args, name), project / "artifacts")
        require(path.is_file() and isinstance(json.loads(read_evidence(path)), dict), "EVIDENCE_OBJECTS_REQUIRED")
    envelope = contained(args.preflight_envelope_output, project / "artifacts")
    require(envelope.suffix.lower() == ".json" and envelope.parent.is_dir(), "PREFLIGHT_OUTPUT_REQUIRED")
    require(not envelope.exists(), "PREFLIGHT_OUTPUT_ALREADY_EXISTS")
    args.preflight_envelope_output = envelope
    if args.run_config:
        args.run_config = contained(args.run_config, project / "artifacts")
    return source, task_context


def public_arguments(args, source):
    """No core imports, factories, wrappers, approval handling or execution replay."""
    entry = REPOSITORY / "core/data-loader/scripts/upload_and_initiate.py"
    require(entry.is_file(), "PUBLIC_DATA_LOADER_ENTRYPOINT_REQUIRED")
    argv = [str(entry), str(source), "--task-routed", "--preflight-envelope-output",
            str(args.preflight_envelope_output), "--project-root",
            str(REPOSITORY / "project" / args.project_id)]
    for name in ("properties", "run_config"):
        value = getattr(args, name)
        if value is not None:
            argv.extend(["--" + name.replace("_", "-"), str(value)])
    return argv


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-id", required=True)
    for name in ("source", "task-context", "baseline", "context", "intent"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--sequence", type=int, required=True)
    parser.add_argument("--operation", choices=("create", "update"), required=True)
    parser.add_argument("--environment", required=True)
    parser.add_argument("--properties", type=Path)
    parser.add_argument("--run-config", type=Path)
    parser.add_argument("--preflight-envelope-output", type=Path, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true")
    mode.add_argument("--prepare-load", action="store_true",
                      help="Run core's read-only preflight. Does not approve, upload or initiate a load.")
    args = parser.parse_args()
    try:
        source, _ = preflight(args)
        argv = public_arguments(args, source)
        if args.dry_run:
            print(json.dumps({"status": "preflight_passed", "execution": "not_started",
                              "taskRules": "Host must validate the immutable archive and retained evidence through the installed Task Hook workflow after core preflight.",
                              "note": "Core owns Run Book, configured target, live metadata, immutable artifact, preview, approval and submission checks."}))
            return 0
        # Delegate only the installed public preflight command. The host resumes
        # Task Hook with this selected task after core has retained its artifact.
        # Approval and submission are separate owning-workflow steps.
        os.execv(sys.executable, [sys.executable, "-B", *argv])
    except (OSError, ValueError, KeyError, TypeError) as error:
        code = str(error) if isinstance(error, ContractError) else "TASK_SESSION_PREFLIGHT_FAILED"
        print(json.dumps({"status": "blocked", "stage": "task-session-preflight", "taskCode": TASK,
                          "code": code, "nextAction": "Correct the task inputs or use the documented public Data Loader workflow; do not bypass its guards."}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
