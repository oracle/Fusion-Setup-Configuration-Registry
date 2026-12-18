#!/usr/bin/env python3
"""Read and validate a released Learning task graph without authoring tools.

The checked-in registry is an execution input, not permission to call Fusion.
This reader fails closed when its task identity, graph, or Task Nodes source rows
no longer agree. Recompiling a changed registry remains a maintainer action.
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path


LEARNING = Path(__file__).resolve().parents[2]
EXECUTION_GUIDE = "pillars/hcm/learning-management/learning-management-common/references/task-node-execution.md"
SOURCE_FILES = {
    "ora_input_validation.md", "ora_dependency_readiness.md",
    "ora_reference_lookups.md", "ora_defaulting_rules.md",
    "ora_design_enforcement.md", "ora_error_handling.md", "ora_coordinated_validation.md",
}
NODE_COLUMNS = {
    "Rule ID", "Node Type", "Sequence", "Action Type", "Transitions",
    "Prerequisites", "On Failure", "Applies When",
}
ACTION_ROUTES = {
    "validate_input": "local", "resolve_dependency": "local",
    "reference_lookup": "fusion-rest", "apply_default": "local",
    "design_enforcement": "local", "execution_gate": "local",
    "evaluate_result": "local", "error_handler": "local", "terminal": "local",
}
ACTION_SOURCES = {
    "validate_input": {"ora_input_validation.md", "ora_coordinated_validation.md"},
    "resolve_dependency": {"ora_dependency_readiness.md"},
    "reference_lookup": {"ora_reference_lookups.md"},
    "apply_default": {"ora_defaulting_rules.md"},
    "design_enforcement": {"ora_design_enforcement.md"},
    "execution_gate": {"ora_error_handling.md"},
    "evaluate_result": {"ora_input_validation.md", "ora_reference_lookups.md"},
    "error_handler": {"ora_error_handling.md"},
    "terminal": {"ora_error_handling.md"},
}
CRITICAL_COLUMNS = {
    "ora_coordinated_validation.md": {"What Happens", "Resolver"},
    "ora_input_validation.md": {"Accepted Fields", "If Missing", "How to Resolve", "Next Action", "What Happens", "Resolver"},
    "ora_dependency_readiness.md": {"Resolver", "Value Source", "Values to Fill"},
    "ora_reference_lookups.md": {"Resolver", "Source Values", "Request Path or URL", "Requested Fields", "Match Rule", "Values to Fill", "If No Match or Many Matches"},
    "ora_defaulting_rules.md": {"Default", "Default Value", "Applies When", "Resolver"},
    "ora_design_enforcement.md": {"Required Lookup", "Resolver", "When Required", "Values Needed"},
    "ora_error_handling.md": {"What Should Happen", "Next Action", "What Must Be Shown", "What Must Not Happen"},
}
RESOLVER_NAME = re.compile(r"^[a-z][a-z0-9_]*$")
TBD = re.compile(r"\bTBD\b", re.IGNORECASE)


class RulePlanError(ValueError):
    """A released task graph is missing, incomplete, or out of sync."""


def _frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n") or "\n---\n" not in text[4:]:
        raise RulePlanError(f"Task metadata is missing: {path}")
    front = text.split("\n---\n", 1)[0].splitlines()[1:]
    values: dict[str, str] = {}
    for line in front:
        match = re.fullmatch(r"([A-Za-z][A-Za-z0-9_]*):\s*(.*)", line)
        if match:
            values[match[1]] = match[2].strip().strip('"\'')
    return values


def _task_source(folder: Path, requested: str) -> tuple[Path, Path, str]:
    """Resolve one flat task file or nested task manifest within Learning."""
    folder = folder.resolve()
    if not folder.is_relative_to(LEARNING.resolve()) or not folder.is_dir():
        raise RulePlanError("Selected skill folder must be within Learning Management")
    candidates: list[tuple[Path, Path, str]] = []
    if (folder / "ora-resource/ora_rule_registry.json").is_file():
        own = folder / "SKILL.md"
        if own.is_file() and _frontmatter(own).get("task_code"):
            candidates.append((own, folder, "nested"))
        else:
            candidates.extend((path, folder, "flat") for path in folder.glob("*.md")
                              if path.name != "SKILL.md")
    for child in folder.iterdir():
        manifest = child / "SKILL.md"
        if manifest.is_file() and (child / "ora-resource/ora_rule_registry.json").is_file():
            candidates.append((manifest, child, "nested"))
    matches = []
    for metadata_path, owner, representation in candidates:
        meta = _frontmatter(metadata_path)
        if requested.casefold() in {
            metadata_path.stem.casefold(), metadata_path.parent.name.casefold(),
            meta.get("task_code", "").casefold(), meta.get("task_name", "").casefold(),
        }:
            matches.append((metadata_path, owner, representation))
    if len(matches) != 1:
        raise RulePlanError(f"Expected one exact Learning task for {requested!r}; found {len(matches)}")
    return matches[0]


def tables(path: Path):
    """Yield Markdown table rows with their heading and one-based source line."""
    lines = path.read_text(encoding="utf-8").splitlines()
    heading = ""
    index = 0
    while index < len(lines):
        if lines[index].startswith("#"):
            heading = lines[index].lstrip("#").strip().lower().replace(" ", "-")
        if (lines[index].startswith("|") and index + 1 < len(lines)
                and re.fullmatch(r"[|:\-\s]+", lines[index + 1])):
            headers = [cell.strip() for cell in lines[index].strip("|").split("|")]
            row = index + 2
            while row < len(lines) and lines[row].startswith("|"):
                values = [cell.strip() for cell in lines[row].strip("|").split("|")]
                if len(values) != len(headers):
                    raise RulePlanError(f"Malformed table row: {path}:{row + 1}")
                yield heading, dict(zip(headers, values)), row + 1
                row += 1
            index = row
            continue
        index += 1


def _transitions(text: str) -> dict[str, str]:
    if text.lower() == "none":
        return {}
    result: dict[str, str] = {}
    for part in text.split(";"):
        outcome, separator, target = part.strip().partition("->")
        if not separator or not outcome or not target or outcome in result:
            raise RulePlanError(f"Invalid Task Nodes transition: {text}")
        result[outcome] = target
    return result


def _source_nodes(resources: Path, code: str, name: str, representation: str):
    rows: dict[str, tuple[str, dict[str, str], int]] = {}
    for filename in sorted(SOURCE_FILES):
        path = resources / filename
        if not path.is_file():
            continue
        for heading, row, line in tables(path):
            if heading != "task-nodes":
                continue
            if not NODE_COLUMNS <= row.keys():
                raise RulePlanError(f"Task Nodes columns are incomplete: {path}:{line}")
            if representation == "flat":
                if row.get("Task Code") != code or row.get("Task Name") != name:
                    continue
            elif "Task Code" in row or "Task Name" in row:
                raise RulePlanError(f"Nested Task Nodes repeat task identity: {path}:{line}")
            node_id = row["Rule ID"]
            if not node_id or node_id in rows:
                raise RulePlanError(f"Duplicate or blank Rule ID: {path}:{line}")
            rows[node_id] = (filename, row, line)
    if not rows:
        raise RulePlanError(f"No Task Nodes rows for {code}")
    return rows


def _validate_behavior(resources: Path, code: str, name: str, representation: str,
                       used_files: set[str]) -> None:
    """Reject changed lookup bindings and unresolved selected source rows."""
    definitions: dict[str, int] = {}
    used: list[tuple[str, str, int]] = []
    design_required: list[str] = []
    design_declared: dict[str, int] = {}
    for filename in sorted(used_files | {"ora_reference_lookups.md", "ora_design_enforcement.md"}):
        path = resources / filename
        if not path.is_file():
            continue
        for heading, row, line in tables(path):
            if NODE_COLUMNS <= row.keys():
                continue
            if representation == "flat":
                if row.get("Task Code") != code or row.get("Task Name") != name:
                    continue
            elif "Task Code" in row or "Task Name" in row:
                raise RulePlanError(f"Nested resource row repeats task identity: {path}:{line}")
            if filename in used_files:
                for column in CRITICAL_COLUMNS[filename] & row.keys():
                    if TBD.search(row[column]):
                        raise RulePlanError(f"Unresolved {column} in {path}:{line}")
            resolver = row.get("Resolver", "").strip()
            is_definition = filename == "ora_reference_lookups.md" and heading in {
                "local-lookups", "live-lookups", "lookup-operations",
            }
            if resolver and not TBD.search(resolver):
                if not RESOLVER_NAME.fullmatch(resolver) or re.fullmatch(
                        r"(?:lookup|resolver)_?\d+", resolver):
                    raise RulePlanError(f"Invalid resolver name {resolver} in {path}:{line}")
                if is_definition:
                    definitions[resolver] = definitions.get(resolver, 0) + 1
                elif filename in used_files:
                    used.append((resolver, filename, line))
            if filename == "ora_design_enforcement.md":
                if heading == "design-rules" and row.get("Required Lookup", "").strip():
                    design_required.append(row["Required Lookup"].strip())
                elif heading == "design-lookup-requirements" and resolver:
                    design_declared[resolver] = design_declared.get(resolver, 0) + 1
    for resolver, filename, line in used:
        if definitions.get(resolver) != 1:
            raise RulePlanError(f"Resolver {resolver} in {filename}:{line} has {definitions.get(resolver, 0)} definitions")
    for resolver in design_required:
        if TBD.search(resolver) or design_declared.get(resolver) != 1:
            raise RulePlanError(f"Required design lookup {resolver} is missing or ambiguous")
    if "ora_reference_lookups.md" in used_files:
        for resolver, count in definitions.items():
            if count != 1:
                raise RulePlanError(f"Resolver {resolver} has {count} definitions")


def _validate_task(task: dict, metadata_path: Path, resources: Path, representation: str) -> None:
    meta = _frontmatter(metadata_path)
    code, name = meta.get("task_code"), meta.get("task_name")
    if not code or not name or task.get("task_code") != code or task.get("task_name") != name:
        raise RulePlanError("Task metadata and registry identity differ")
    nodes = task.get("nodes")
    if not isinstance(nodes, list) or not nodes:
        raise RulePlanError("Task graph has no nodes")
    source = _source_nodes(resources, code, name, representation)
    ids = [node.get("id") for node in nodes if isinstance(node, dict)]
    if len(ids) != len(nodes) or len(set(ids)) != len(ids) or set(ids) != set(source):
        raise RulePlanError("Task Nodes source rows and registry nodes differ")
    order: dict[str, int] = {}
    for node in nodes:
        node_id = node["id"]
        filename, row, line = source[node_id]
        if not re.fullmatch(r"[A-Z0-9][A-Z0-9._-]*", node_id):
            raise RulePlanError(f"Invalid Task Nodes rule ID: {node_id}")
        identity = node.get("source")
        if identity != {"file": filename, "anchor": "task-nodes", "line": line}:
            raise RulePlanError(f"Task node {node_id} has a stale source anchor")
        try:
            sequence = int(row["Sequence"])
        except ValueError as exc:
            raise RulePlanError(f"Invalid Sequence for {node_id}") from exc
        if sequence <= 0:
            raise RulePlanError(f"Sequence must be positive for {node_id}")
        prerequisites = ([] if row["Prerequisites"].lower() == "none" else
                         [part.strip() for part in row["Prerequisites"].split(",") if part.strip()])
        expected = {
            "node_type": row["Node Type"], "sequence": sequence,
            "action_type": row["Action Type"], "transitions": _transitions(row["Transitions"]),
            "prerequisites": prerequisites, "on_failure": row["On Failure"],
            "applies_when": row["Applies When"],
        }
        if any(node.get(key) != value for key, value in expected.items()):
            raise RulePlanError(f"Task node {node_id} differs from its source row")
        if filename not in ACTION_SOURCES.get(node["action_type"], set()):
            raise RulePlanError(f"Task node {node_id} uses the wrong source file")
        if node.get("execution_route") != ACTION_ROUTES.get(node.get("action_type")):
            raise RulePlanError(f"Task node {node_id} has an unsupported execution route")
        if node["node_type"] not in {"step", "decision", "terminal"}:
            raise RulePlanError(f"Task node {node_id} has an invalid node type")
        if (node["node_type"] == "terminal") != (node["action_type"] == "terminal" and not node["transitions"]):
            raise RulePlanError(f"Task node {node_id} has an invalid terminal shape")
        if node["node_type"] == "terminal" and len(node["prerequisites"]) > 1:
            raise RulePlanError(f"Terminal task node {node_id} has multiple prerequisites")
        if node["on_failure"] not in {"stop", "continue"}:
            raise RulePlanError(f"Task node {node_id} has an invalid failure action")
        node_readiness = node.get("readiness")
        if (not isinstance(node_readiness, dict)
                or node_readiness.get("status") not in {"ready", "incomplete"}
                or not isinstance(node_readiness.get("blocking_reasons"), list)):
            raise RulePlanError(f"Task node {node_id} has invalid readiness")
        order[node_id] = sequence
    if len(set(order.values())) != len(order) or task.get("start_node") != min(order, key=order.get):
        raise RulePlanError("Task graph start or sequence is invalid")
    for node in nodes:
        for target in node["transitions"].values():
            if target not in order or order[target] <= order[node["id"]]:
                raise RulePlanError(f"Invalid transition from {node['id']} to {target}")
        for previous in node["prerequisites"]:
            if previous not in order or order[previous] >= order[node["id"]]:
                raise RulePlanError(f"Invalid prerequisite for {node['id']}: {previous}")
    _validate_behavior(resources, code, name, representation,
                       {node["source"]["file"] for node in nodes})
    readiness = task.get("readiness")
    if (not isinstance(readiness, dict) or readiness.get("status") not in {"ready", "incomplete"}
            or not isinstance(readiness.get("blocking_reasons"), list)):
        raise RulePlanError("Task graph has invalid readiness")
    if readiness["status"] != "ready" or readiness["blocking_reasons"]:
        raise RulePlanError(f"Task graph is incomplete: {code}")
    if any(node["readiness"]["status"] != "ready" for node in nodes):
        raise RulePlanError(f"Task graph contains an incomplete node: {code}")


def build_plan(pillar_skill_path: Path, setup_task: str) -> dict:
    metadata_path, owner, representation = _task_source(Path(pillar_skill_path), setup_task)
    resources = owner / "ora-resource"
    registry = json.loads((resources / "ora_rule_registry.json").read_text(encoding="utf-8"))
    if (registry.get("schema_version") != "3.0"
            or registry.get("representation") != representation
            or not isinstance(registry.get("tasks"), list)):
        raise RulePlanError("Task registry has an unsupported schema or representation")
    code = _frontmatter(metadata_path)["task_code"]
    matches = [task for task in registry["tasks"] if task.get("task_code") == code]
    if len(matches) != 1:
        raise RulePlanError(f"Registry does not identify exactly one task for {code}")
    task = matches[0]
    _validate_task(task, metadata_path, resources, representation)
    return {
        "representation": representation,
        "execution_guide": EXECUTION_GUIDE,
        "validation": {"status": "ready", "override_scope": None, "warning": None,
                       "task_specific_approval_required": True},
        "task": task,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pillar-skill-path", required=True, type=Path)
    parser.add_argument("--setup-task", required=True)
    args = parser.parse_args()
    try:
        plan = build_plan(args.pillar_skill_path, args.setup_task)
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "error", "failure_class": "catalog_mismatch",
                          "message": str(exc)}, indent=2))
        return 1
    print(json.dumps({"status": "planned", "node_count": len(plan["task"]["nodes"]),
                      "plan": plan}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
