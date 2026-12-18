#!/usr/bin/env python3
"""Build an explicit rule-results waiver for one live Learning load event.

Read a Data Loader awaiting_task_rules event from stdin and write a single
`rules` command to stdout. The command must be sent to that same live session.
This does not approve or submit the load.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[5]
LEARNING = ROOT / "pillars/hcm/learning-management"


def rule_command(event: dict, reason: str) -> dict:
    if not isinstance(reason, str) or not reason.strip():
        raise ValueError("An explicit user waiver reason is required.")
    if not isinstance(event, dict) or event.get("state") != "awaiting_task_rules":
        raise ValueError("Supply the current awaiting_task_rules event.")
    plan = event.get("taskValidation")
    if not isinstance(plan, dict) or plan.get("taskValidationStatus") != "overridden":
        raise ValueError("The live task must report overridden readiness.")
    registry_name = plan.get("registryPath")
    if not isinstance(registry_name, str):
        raise ValueError("The live task has no registry path.")
    registry_path = (ROOT / registry_name).resolve(strict=True)
    if not registry_path.is_relative_to(LEARNING.resolve()) or registry_path.name != "ora_rule_registry.json":
        raise ValueError("The live task does not use a Learning registry.")
    registry = json.loads(registry_path.read_text(encoding="utf-8"))
    tasks = registry.get("tasks")
    selected = [task for task in tasks if isinstance(task, dict)
                and task.get("task_code") == plan.get("taskCode")
                and task.get("task_name") == plan.get("taskName")] if isinstance(tasks, list) else []
    if len(selected) != 1:
        raise ValueError("The live task does not identify one Learning registry task.")
    findings = selected[0].get("readiness", {}).get("blocking_reasons")
    if not isinstance(findings, list) or not findings:
        raise ValueError("The registry has no original readiness findings to retain.")
    resources = plan.get("ruleResources")
    if not isinstance(resources, list) or not resources:
        raise ValueError("The live task has no rule resources.")
    files = [resource.get("file") for resource in resources if isinstance(resource, dict)]
    if len(files) != len(resources) or any(not isinstance(name, str) or not name for name in files) or len(set(files)) != len(files):
        raise ValueError("The live task has invalid rule resources.")
    summary = "; ".join(f"{finding.get('file', '?')}:{finding.get('line', '?')}: "
                        f"{finding.get('message', '?')}" for finding in findings if isinstance(finding, dict))
    if not summary:
        raise ValueError("The original readiness findings are malformed.")
    results = []
    for index, name in enumerate(files):
        message = "User waived task-rule readiness for this load: " + reason.strip()
        if index == 0:
            message += ". Original registry findings: " + summary
        results.append({"source": name, "status": "overridden",
                        "issues": [{"severity": "warning", "message": message}], "changes": []})
    return {"command": "rules", "ruleResults": results}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reason", required=True)
    args = parser.parse_args(argv)
    try:
        event = json.loads(sys.stdin.read(1024 * 1024 + 1))
        result = rule_command(event, args.reason)
    except (OSError, ValueError, TypeError, json.JSONDecodeError) as error:
        print(f"Learning waiver could not be built: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
