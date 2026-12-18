#!/usr/bin/env python3
"""Offline Talent Review notification route checks; never authenticates or calls Fusion."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit

ROOT = next(parent for parent in Path(__file__).resolve().parents if (parent / "schemas/skill-manifest.schema.json").is_file())
TASK = "HRT_MANAGE_TALENT_NOTIFICATIONS"
TASK_NAME = "Talent Notifications"
OFFERING = "ORA_TALENT_REVIEW_SETUP"
AREA = "ORA_TALENT_REVIEW_HCM_TOOL"
SKILL_PATH = "pillars/hcm/talent-review-setup/talent-review-hcm-tool/talent-notifications/SKILL.md"


class PreflightError(ValueError):
    """A local prerequisite is missing or conflicts with the selected task."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise PreflightError(message)


def origin(value: str) -> str:
    require(isinstance(value, str) and bool(value)
            and not any(char.isspace() or ord(char) < 32 for char in value),
            "Target must be a credential-free HTTPS origin.")
    parsed = urlsplit(value)
    require(parsed.scheme == "https" and bool(parsed.hostname) and not parsed.username
            and not parsed.password and not parsed.query and not parsed.fragment
            and parsed.path in ("", "/"), "Target must be a credential-free HTTPS origin.")
    return value.rstrip("/").lower()


def validate_route(environment_context: dict, state: dict, context: dict, catalog: dict, task_catalog: dict, *, environment: str, sequence: int) -> dict:
    """Validate domain context without treating local success as privilege evidence."""
    require(isinstance(environment_context, dict), "Workflow environment context must be a JSON object.")
    require(isinstance(environment, str) and bool(environment.strip())
            and environment_context.get("environment_name") == environment,
            "Workflow environment differs from the selected environment.")
    target = origin(environment_context.get("environment", ""))
    require(type(sequence) is int and sequence > 0, "Task sequence must be a positive integer.")
    control = state.get("runbook_control", {})
    require(control.get("status") == "active" and bool(control.get("active_runbook_ref")), "An active Run Book binding is required.")
    require(origin(control.get("server_url", "")) == target, "Run Book target differs from the workflow target.")
    area = catalog.get("offerings", {}).get(OFFERING, {}).get("functionalAreas", {}).get(AREA)
    require(isinstance(area, dict), "Talent Review offering/functional area is missing from the effective catalog.")
    tasks = area.get("tasks", [])
    if isinstance(tasks, dict):
        tasks = list(tasks.values())
    matches = [row for row in tasks if row.get("taskShortName") == TASK]
    require(len(matches) == 1, "Talent Notifications must match exactly one effective catalog task.")
    task = matches[0]
    require(task.get("taskName") == TASK_NAME, "Effective task name differs from Talent Notifications.")
    require(task.get("csvExportImportSupportedFlag") == "Y", "Hierarchy does not support CSV export/import.")
    definitions = [row for row in task_catalog.get("items", []) if row.get("TaskCode") == TASK]
    require(len(definitions) == 1, "Task definition is missing or ambiguous.")
    definition = definitions[0]
    require(definition.get("TaskName") == TASK_NAME and definition.get("AvailableFlag") == "Y"
            and definition.get("ExportImportSupportedFlag") == "Y"
            and definition.get("CSVExportImportSupportedFlag") == "Y", "Task is unavailable or export/import is unsupported.")
    bound = [row for row in context.get("tasks", []) if row.get("sequence") == sequence]
    require(len(bound) == 1, "Task sequence is missing or duplicated in project context.")
    row = bound[0]
    require(row.get("task_code") == TASK and row.get("task_name") == TASK_NAME
            and row.get("offering") == "Talent Review Setup"
            and row.get("functional_area") == "Talent Review HCM Tool", "Project task binding does not identify Talent Review Notifications.")
    require(row.get("skill_path") == SKILL_PATH, "Project task must select the Talent Review skill, not another product's notification alias.")
    return {"status": "ready_for_export", "task_code": TASK, "task_name": TASK_NAME,
            "environment": environment, "target_environment": target, "sequence": sequence,
            "configuration_trust": "not_tested", "authentication": "not_tested",
            "authorization": "not_tested", "external_calls": 0,
            "next_step": "Use shared.setup-export.task-level-export with the same selected profile and target; Core must validate configuration/trust and authentication before dispatch, with exact export approval."}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("--context", required=True, type=Path,
                        help="Project-owned workflow context: environment_name and environment HTTPS origin; not authentication evidence")
    parser.add_argument("--environment", required=True)
    parser.add_argument("--sequence", required=True, type=int)
    parser.add_argument("--dry-run", action="store_true", help="Explicit offline validation; this helper always writes nothing.")
    args = parser.parse_args()
    try:
        project = args.project_root.resolve()
        require(project.is_relative_to((ROOT / "project").resolve()) and project != (ROOT / "project").resolve(), "Project must be a child workspace under project/.")
        context_path = args.context.resolve()
        require(context_path.is_relative_to(project), "Workflow context must be inside the selected project.")
        # Domain readiness only. The shared executor owns configuration trust and authentication.
        read = lambda path: json.loads(path.read_text(encoding="utf-8-sig"))
        result = validate_route(read(context_path), read(project / "state/project-state.json"),
                                read(project / "artifacts/shared/runbook/current/task-context.json"),
                                read(ROOT / "knowledge/setup-task-catalog/effective/offering-functional-area-task-catalog.json"),
                                read(ROOT / "knowledge/setup-task-catalog/effective/setupTasksAll.json"),
                                environment=args.environment, sequence=args.sequence)
        print(json.dumps(result, indent=2))
        return 0
    except PreflightError as error:
        print(json.dumps({"status": "blocked", "failure_class": "input_validation", "message": str(error)}))
    except (ValueError, OSError, KeyError, TypeError):
        # Input diagnostics may contain environment details; do not echo raw exceptions.
        print(json.dumps({"status": "blocked", "failure_class": "input_validation", "message": "Workflow context, catalog or project evidence could not be validated."}))
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
