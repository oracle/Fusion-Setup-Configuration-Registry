#!/usr/bin/env python3
"""Create a local pre-read request context; performs no authentication or network call."""
import argparse
import datetime as dt
import importlib.util
import json
import os
from pathlib import Path
import sys
from urllib.parse import urlsplit, urlunsplit
import uuid

REPO = Path(__file__).resolve().parents[6]
TASK = "PJF_MANAGE_PROJECT_UNIT_SET_ASSIGNMENTS"
TASK_ARTIFACTS = Path("artifacts/pillars/erp/project-financial-management/project-organizations/manage-project-unit-set-assignments/current/requests")


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    if not spec or not spec.loader:
        raise ValueError("Required core helper unavailable")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


AUTH = load_module("pusa_core_auth", REPO / "core/auth/fusion-oauth-authentication/scripts/fusion_auth.py")
GUARD = load_module("pusa_core_runbook_guard", REPO / "core/runbook/scripts/runbook_guard.py")


def origin(value):
    parsed = urlsplit(value)
    if parsed.scheme.lower() != "https" or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
        raise ValueError("Configured target must be an HTTPS URL without userinfo, query or fragment")
    port = parsed.port or 443
    host = parsed.hostname.lower()
    host = "[" + host + "]" if ":" in host else host
    return urlunsplit(("https", host if port == 443 else f"{host}:{port}", "", "", ""))


def checked_file(project, relative):
    path = project / relative
    resolved = path.resolve(strict=True)
    if not resolved.is_relative_to(project) or not resolved.is_file():
        raise ValueError("Project state path is unsafe")
    return resolved


def private_directory(project, relative):
    current = project
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            raise ValueError("Symlink in project output path")
        current.mkdir(mode=0o700, exist_ok=True)
        if not current.is_dir() or not current.resolve(strict=True).is_relative_to(project):
            raise ValueError("Project output path is unsafe")
    return current


def begin(project_root, properties_path=None):
    project = project_root.resolve(strict=True)
    state_file = checked_file(project, Path("state/project-state.json"))
    binding = GUARD.require_project_runbook(project)
    state = json.loads(state_file.read_text())
    if state.get("project_id") != project.name or state.get("status") not in ("in_progress", "active"):
        raise ValueError("Project identity or initialized status is invalid")
    context = json.loads(checked_file(project, Path("artifacts/shared/runbook/current/task-context.json")).read_text())
    tasks = context.get("tasks") if isinstance(context, dict) else None
    matching = [t for t in tasks if isinstance(t, dict) and t.get("task_code") == TASK and t.get("match_status") == "matched" and isinstance(t.get("skill_selection"), dict) and t["skill_selection"].get("status") == "selected" and t.get("skill_path") == "pillars/erp/project-financial-management/project-organizations/manage-project-unit-set-assignments/SKILL.md"] if isinstance(tasks, list) else []
    if len(matching) != 1:
        raise ValueError("Active Run Book task context is missing or ambiguous")
    # The shared parser reads the properties file; only its public endpoint is
    # retained. No token cache or authentication operation is accessed.
    props = AUTH.read_properties(properties_path or REPO / "core/auth/fusionEnv.properties")
    target = origin(props.get("restBaseUrl", ""))
    del props
    if target != origin(binding["serverUrl"]):
        raise ValueError("Configured target does not match the active Run Book")
    now = dt.datetime.now(dt.timezone.utc)
    run_id = "pusa-" + now.strftime("%Y%m%dT%H%M%S%fZ-") + uuid.uuid4().hex
    identity = "local-validation-context-" + uuid.uuid4().hex
    requests = private_directory(project, TASK_ARTIFACTS)
    exports = private_directory(project, Path("exports") / "manage-project-unit-set-assignments")
    request_dir = requests / run_id
    export_root = exports / run_id
    request_dir.mkdir(mode=0o700)
    export_root.mkdir(mode=0o700)
    for role in ("organizations", "assignments", "options", "template"):
        (export_root / role).mkdir(mode=0o700)
    context_file = request_dir / "context.json"
    result = {"project_id": project.name, "project_root": str(project), "task_code": TASK, "runbook_ref": binding["workerJourneyId"], "run_id": run_id, "run_started_at": now.isoformat(), "as_of": now.astimezone().date().isoformat(), "evidence_mode": "current_run", "identity": identity, "identity_note": "Nonsecret caller-owned correlation tag; not authentication proof.", "target": target, "context_file": str(context_file), "export_root": str(export_root)}
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    with os.fdopen(os.open(context_file, flags, 0o600), "w", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
        handle.write("\n")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True, type=Path, help="Existing initialized project with an active Run Book")
    args = parser.parse_args()
    try:
        print(json.dumps(begin(args.project_root), indent=2))
        return 0
    except (OSError, ValueError, TypeError, KeyError) as exc:
        print(json.dumps({"status": "BLOCKED", "stage": "local_request_bootstrap", "message": str(exc)}, indent=2))
        return 1


if __name__ == "__main__":
    sys.exit(main())
