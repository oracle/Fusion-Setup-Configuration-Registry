#!/usr/bin/env python3
"""Reconcile Core's local Run Book artifacts with exact Goal Management routes.

This is a local planning handoff. It never creates a Fusion Run Book or calls
Fusion. Initial reconciliation follows Core's pending-project artifact refresh.
For an active Run Book use --amend-active for approved nested-operation changes
without refreshing bound Core files, or --verify-active for unchanged/unstarted
evidence recovery.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
from datetime import datetime, timezone
from html import escape
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import tempfile
from typing import Any
from runpy import run_path

load_repo_module = run_path(str(
    Path(__file__).resolve().parents[3] / "goal-management-common/scripts/repository_module.py"
))["load_repo_module"]

from resolve_goal_management_task_context import (
    build_goal_management_task_context, _normalized, _operations, _sequence,
)


SCRIPT_PATH = Path(__file__).resolve()
REPOSITORY_ROOT = SCRIPT_PATH.parents[6]
RUNBOOK_RELATIVE = Path("artifacts/shared/runbook/current")
GOAL_CONTEXT_RELATIVE = Path("artifacts/pillars/hcm/goal-management/current/exact-task-context.json")
AUDIT_RELATIVE = Path("artifacts/pillars/hcm/goal-management/current/runbook-route-reconciliation.json")
SKILL_ID = "hcm.goal-management"
EXACT_SELECTION = "EXACT_TASK_CODE_NAME_OFFERING_FUNCTIONAL_AREA"
# Dependency execution stays with its declared provider. This is a
# planning allowlist, not permission to run their operations.
DEPENDENCY_OWNERS = {
    "approval options": "approval-options",
    "approval rules": "approval-rules",
    "approval task": "approval-task",
    "alert foundation": "alert-foundation",
}


class ReconciliationError(ValueError):
    """The generated local plan cannot be safely reconciled."""


def _metadata_value(path: Path, field: str) -> str | None:
    content = path.read_text(encoding="utf-8")
    frontmatter = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", content, re.DOTALL)
    if not frontmatter:
        return None
    match = re.search(rf"^{re.escape(field)}:[ \t]*(.*)$", frontmatter[1], re.MULTILINE)
    return match[1].strip().strip("\"'") if match else None


def build_project_task_context(rows: Any, repository_root: Path) -> dict[str, Any]:
    """Combine strict Goal Management routes and validated dependency owners."""
    if not isinstance(rows, list) or not rows or any(not isinstance(row, dict) for row in rows):
        raise ReconciliationError("Confirmed mapping must contain task objects")
    goal_rows, dependency_rows = [], []
    for row in rows:
        offering = _normalized(row.get("Offering"), "Offering")
        (goal_rows if offering.casefold() == "goal management" else dependency_rows).append(row)
    if not goal_rows:
        raise ReconciliationError("Goal Management reconciliation requires a Goal Management task")
    result = build_goal_management_task_context(goal_rows, repository_root)
    for row in dependency_rows:
        offering = _normalized(row.get("Offering"), "Offering")
        area = _normalized(row.get("Functional Area"), "Functional Area")
        slug = DEPENDENCY_OWNERS.get(area.casefold())
        if (offering.casefold(), area.casefold()) == ("benefits configuration", "benefits eligibility"):
            owner_dir = repository_root / "pillars/hcm/benefits-configuration/benefits-eligibility"
            owner_id = "hcm.benefits-configuration.benefits-eligibility"
            candidate_paths = [owner_dir / "eligibility-profiles/SKILL.md"]
        elif offering.casefold() == "hcm tool" and slug is not None:
            owner_dir = repository_root / "pillars/hcm/hcm-tool" / slug
            owner_id = f"hcm.hcm-tool.{slug}"
            candidate_paths = owner_dir.rglob("*.md")
        else:
            raise ReconciliationError(f"Unsupported dependency owner: {offering} / {area}")
        owner = owner_dir / "SKILL.md"
        if (not owner.is_file() or _metadata_value(owner, "skill_id") != owner_id
                or (_metadata_value(owner, "offering") or "").casefold() != offering.casefold()
                or (_metadata_value(owner, "functional_area") or "").casefold() != area.casefold()):
            raise ReconciliationError(f"Missing or mismatched dependency owner: {owner_id}")
        task = {
            "sequence": _sequence(row.get("Resolver Sequence")),
            "source_sequence": row.get("Source Sequence"),
            "task_code": _normalized(row.get("Matched Task Code"), "Matched Task Code"),
            "task_name": _normalized(row.get("Matched Task Name", row.get("Source Task Name")), "Task Name"),
            "offering": offering, "functional_area": area,
            "operations": _operations(row.get("Operations", row.get("operations"))),
        }
        candidates = []
        for path in candidate_paths:
            if not path.resolve().is_relative_to(owner_dir.resolve()):
                raise ReconciliationError("Dependency metadata escapes its owner directory")
            if not path.is_file():
                continue
            metadata = {field: _metadata_value(path, field) for field in
                        ("task_code", "task_name", "offering", "functional_area")}
            if all(metadata.values()) and _identity(metadata) == _identity(task):
                candidates.append(path)
        if len(candidates) != 1:
            raise ReconciliationError(f"Expected one exact dependency task: {_identity(task)}; found {len(candidates)}")
        path = candidates[0]
        if _metadata_value(path, "parent_skill_id") != owner_id:
            raise ReconciliationError(f"Dependency task does not delegate to {owner_id}")
        task["skill_path"] = path.relative_to(repository_root).as_posix()
        task["owner_skill_path"] = owner.relative_to(repository_root).as_posix()
        task["task_identity"] = {field: task[field] for field in
                                 ("task_code", "task_name", "offering", "functional_area")}
        task["skill_selection"] = {"status": "selected", "selected_by": EXACT_SELECTION,
                                   "candidates": [task["skill_path"]]}
        result["tasks"].append(task)
    _indexed(result["tasks"], label="combined exact task context")
    result["tasks"].sort(key=lambda task: task["sequence"])
    return result


def _read_json(path: Path) -> dict[str, Any]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise ReconciliationError(f"Cannot read {path}: {error}") from error
    if not isinstance(value, dict):
        raise ReconciliationError(f"Expected a JSON object: {path}")
    return value


def _identity(task: dict[str, Any], *, plan: bool = False) -> tuple[str, str, str, str]:
    fields = (
        task.get("task_id" if plan else "task_code"),
        task.get("name" if plan else "task_name"),
        task.get("offering"),
        task.get("functional_area"),
    )
    if any(not isinstance(value, str) or not value.strip() for value in fields):
        raise ReconciliationError("Every task requires code, name, offering, and functional area")
    return (fields[0].strip(), *(" ".join(value.split()).casefold() for value in fields[1:]))


def _indexed(tasks: Any, *, label: str, plan: bool = False) -> dict[tuple[str, str, str, str], dict[str, Any]]:
    if not isinstance(tasks, list) or not tasks:
        raise ReconciliationError(f"{label} must contain a nonempty tasks array")
    result = {}
    sequences = set()
    for task in tasks:
        if not isinstance(task, dict):
            raise ReconciliationError(f"{label} contains a non-object task")
        key = _identity(task, plan=plan)
        sequence = task.get("sequence")
        if type(sequence) is not int or sequence < 1 or sequence in sequences or key in result:
            raise ReconciliationError(f"{label} has a duplicate or invalid task identity/sequence")
        sequences.add(sequence)
        result[key] = task
    return result


def _business_objects(manifest: Path) -> list[str]:
    """Read only the generator-owned businessObject(s) frontmatter fields."""
    content = manifest.read_text(encoding="utf-8")
    frontmatter = re.match(r"\A---\r?\n(.*?)\r?\n---(?:\r?\n|\Z)", content, re.DOTALL)
    if not frontmatter:
        raise ReconciliationError(f"Missing manifest frontmatter: {manifest}")
    metadata = frontmatter.group(1)
    singular = re.search(r"^businessObject:\s*(.*?)\s*$", metadata, re.MULTILINE)
    plural = re.search(r"^businessObjects:\s*\r?\n((?:[ \t]+-\s+.*(?:\r?\n|\Z))+)", metadata, re.MULTILINE)
    raw_values = ([singular.group(1)] if singular else
                  re.findall(r"^[ \t]+-\s+(.+?)\s*$", plural.group(1), re.MULTILINE) if plural else [])
    values = []
    for raw in raw_values:
        try:
            value = json.loads(raw)
        except json.JSONDecodeError:
            value = raw.strip().strip("\"'")
        if isinstance(value, str) and value.strip() and value.strip() not in values:
            values.append(value.strip())
    return values


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _encoded(value: dict[str, Any]) -> bytes:
    return (json.dumps(value, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def _registry(root: Path, outputs: dict[Path, bytes], timestamp: str, *, update: bool) -> tuple[Path, bytes, bool]:
    index_path = root / "artifacts/artifact-index.json"
    index = _read_json(index_path)
    records = index.get("artifacts")
    if (index.get("project_id") != root.name or not isinstance(records, list)
            or any(not isinstance(row, dict) for row in records)):
        raise ReconciliationError("Project artifact index has an invalid identity or artifacts array")
    specs = {
        root / RUNBOOK_RELATIVE / "setup-task-plan.json": ("setup_task_sequence", "Reconciled Setup Task Plan"),
        root / RUNBOOK_RELATIVE / "task-context.json": ("task_context", "Reconciled Run Book Task Context"),
        root / RUNBOOK_RELATIVE / "runbook-plan.json": ("runbook_plan", "Reconciled Run Book Plan"),
        root / GOAL_CONTEXT_RELATIVE: ("task_context", "Exact Goal Management Task Context"),
        root / AUDIT_RELATIVE: ("validation_result", "Goal Management Run Book Route Reconciliation"),
    }
    mapping_path = root / RUNBOOK_RELATIVE / "identified-task-mapping.json"
    checksums = {path.relative_to(REPOSITORY_ROOT).as_posix(): _sha(outputs[path]) for path in specs}
    checksums[mapping_path.relative_to(REPOSITORY_ROOT).as_posix()] = _sha(mapping_path.read_bytes())
    current = True
    for location, checksum in checksums.items():
        matches = [row for row in records if isinstance(row, dict) and row.get("location") == location]
        if len(matches) > 1:
            raise ReconciliationError(f"Duplicate artifact index location: {location}")
        if not matches or matches[0].get("checksum") != checksum:
            current = False
    if not update or current:
        return index_path, index_path.read_bytes(), current
    for path, (artifact_type, name) in specs.items():
        location = path.relative_to(REPOSITORY_ROOT).as_posix()
        match = next((row for row in records if row.get("location") == location), None)
        if match is None:
            records.append({"artifact_id": f"goal-management-{path.stem}-{root.name}-v1",
                            "name": name, "artifact_type": artifact_type, "skill_id": SKILL_ID,
                            "location": location, "version": "1.0.0", "status": "draft",
                            "change_type": "initial", "supersedes": None,
                            "checksum": checksums[location], "created_at": timestamp,
                            "updated_at": timestamp})
        else:
            match.update({"checksum": checksums[location], "updated_at": timestamp,
                          "artifact_type": artifact_type, "change_type": "minor"})
    mapping_location = mapping_path.relative_to(REPOSITORY_ROOT).as_posix()
    mapping_record = next((row for row in records if row.get("location") == mapping_location), None)
    if mapping_record is None:
        records.append({"artifact_id": f"identified-task-mapping-{root.name}-v1",
                        "name": "Identified Task Mapping", "artifact_type": "task_mapping",
                        "skill_id": SKILL_ID, "location": mapping_location, "version": "1.0.0",
                        "status": "draft", "change_type": "initial", "supersedes": None,
                        "checksum": checksums[mapping_location], "created_at": timestamp,
                        "updated_at": timestamp})
    elif mapping_record.get("checksum") != checksums[mapping_location]:
        mapping_record.update({"checksum": checksums[mapping_location],
                               "updated_at": timestamp, "change_type": "minor"})
    index["updated_at"] = timestamp
    return index_path, _encoded(index), False


def _replace_files(changes: dict[Path, bytes]) -> None:
    """Pre-stage all local files; roll back ordinary write errors."""
    originals = {path: path.read_bytes() if path.exists() else None for path in changes}
    staged = {}
    replaced = []
    try:
        for path, data in changes.items():
            path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=path.parent, prefix=f".{path.name}.", delete=False) as handle:
                handle.write(data)
                staged[path] = Path(handle.name)
        for path, temporary in staged.items():
            os.replace(temporary, path)
            replaced.append(path)
        for path, data in changes.items():
            if path.read_bytes() != data:
                raise OSError(f"Post-write verification failed for {path}")
    except OSError:
        for path in reversed(replaced):
            original = originals[path]
            if original is None:
                path.unlink(missing_ok=True)
            else:
                with tempfile.NamedTemporaryFile(dir=path.parent, prefix=f".{path.name}.rollback.", delete=False) as handle:
                    handle.write(original)
                    rollback = Path(handle.name)
                os.replace(rollback, path)
        raise
    finally:
        for temporary in staged.values():
            temporary.unlink(missing_ok=True)


def reconcile(project_root: Path, *, apply: bool = False) -> dict[str, Any]:
    root = project_root.resolve(strict=True)
    if root.parent != (REPOSITORY_ROOT / "project").resolve() or (root / "DISCARDED.json").exists():
        raise ReconciliationError("Project root must be one direct workspace under project/")
    state = _read_json(root / "state/project-state.json")
    control = state.get("runbook_control")
    if (not isinstance(control, dict) or control.get("mode") not in (None, "required")
            or control.get("status") != "pending" or control.get("plan_sha256")
            or control.get("active_runbook_ref")
            or (root / "state/runbook/current/create-runbook-response.json").exists()):
        raise ReconciliationError("Reconciliation requires a pending, unbound initial Run Book")

    paths = {name: root / RUNBOOK_RELATIVE / name for name in (
        "identified-task-mapping.json", "setup-task-plan.json", "task-context.json", "runbook-plan.json")}
    mapping = _read_json(paths["identified-task-mapping.json"])
    validation = mapping.get("catalog_validation")
    if (not isinstance(validation, dict) or validation.get("method") != "exact-name"
            or validation.get("matched") != validation.get("total")
            or validation.get("unmatched") or validation.get("ambiguous")):
        raise ReconciliationError("Confirmed, exact-name catalog task mapping is required")
    exact = build_project_task_context(mapping.get("tasks"), REPOSITORY_ROOT)
    exact_by_key = _indexed(exact["tasks"], label="exact Goal Management context")
    setup = _read_json(paths["setup-task-plan.json"])
    context = _read_json(paths["task-context.json"])
    plan = _read_json(paths["runbook-plan.json"])
    if setup.get("schema_version") != "1.0" or context.get("schema_version") != "1.0":
        raise ReconciliationError("Unsupported Core planning artifact schema")
    setup_by_key = _indexed(setup.get("tasks"), label="setup-task-plan")
    context_by_key = _indexed(context.get("tasks"), label="task-context")
    plan_by_key = _indexed(plan.get("tasks"), label="runbook-plan", plan=True)
    if not (exact_by_key.keys() == setup_by_key.keys() == context_by_key.keys() == plan_by_key.keys()):
        raise ReconciliationError("Generated task set differs from exact Goal Management task context")

    output = {"setup-task-plan.json": deepcopy(setup), "task-context.json": deepcopy(context),
              "runbook-plan.json": deepcopy(plan)}
    output_indexes = {
        "setup-task-plan.json": _indexed(output["setup-task-plan.json"]["tasks"], label="setup-task-plan"),
        "task-context.json": _indexed(output["task-context.json"]["tasks"], label="task-context"),
        "runbook-plan.json": _indexed(output["runbook-plan.json"]["tasks"], label="runbook-plan", plan=True),
    }
    reconciled_tasks = []
    for key, exact_task in exact_by_key.items():
        rows = [setup_by_key[key], context_by_key[key], plan_by_key[key]]
        if any(row["sequence"] != exact_task["sequence"] for row in rows):
            raise ReconciliationError(f"Sequence drift for {key}")
        if any(row.get("match_status") != "matched" for row in rows[:2]):
            raise ReconciliationError(f"Unmatched generated task: {key}")
        old_paths = [row.get("skill_path") for row in rows]
        if len(set(old_paths)) != 1:
            raise ReconciliationError(f"Conflicting generated skill paths for {key}")
        old_objects = [row.get("business_objects") for row in rows]
        if any(not isinstance(value, list) for value in old_objects) or not all(value == old_objects[0] for value in old_objects):
            raise ReconciliationError(f"Conflicting business object metadata for {key}")
        selection = rows[0].get("skill_selection")
        if selection != rows[1].get("skill_selection") or not isinstance(selection, dict):
            raise ReconciliationError(f"Conflicting generated selection evidence for {key}")
        expected_path = exact_task["skill_path"]
        if (selection.get("status") != "selected" or
                old_paths[0] not in selection.get("candidates", []) or
                expected_path not in selection.get("candidates", [])):
            raise ReconciliationError(f"Exact route is absent from generated candidate evidence for {key}")
        if old_paths[0] != expected_path and selection.get("selected_by") != "LEXICOGRAPHIC_PATH":
            raise ReconciliationError(f"Non-lexical route mismatch for {key}")
        new_objects = _business_objects(REPOSITORY_ROOT / expected_path)
        new_selection = exact_task["skill_selection"]
        for artifact_name, artifact_rows in output_indexes.items():
            row = artifact_rows[key]
            row["skill_path"] = expected_path
            row["business_objects"] = new_objects
            if artifact_name != "runbook-plan.json":
                row["skill_selection"] = deepcopy(new_selection)
        if old_paths[0] != expected_path or selection != new_selection or old_objects[0] != new_objects:
            reconciled_tasks.append({"task_code": key[0], "functional_area": exact_task["functional_area"],
                                     "before": old_paths[0], "after": expected_path})

    updates = {paths[name]: _encoded(value) for name, value in output.items()}
    exact_path = root / GOAL_CONTEXT_RELATIVE
    updates[exact_path] = _encoded(exact)
    before = {name: _sha(paths[name].read_bytes()) for name in output}
    after = {name: _sha(updates[paths[name]]) for name in output}
    result = {"status": "reconciliation_needed" if reconciled_tasks else "already_exact", "project_id": root.name,
              "reconciled_tasks": reconciled_tasks, "before_sha256": before, "after_sha256": after,
              "exact_context": str(exact_path.relative_to(REPOSITORY_ROOT)),
              "oracle_requests": 0}
    if apply:
        audit_path = root / AUDIT_RELATIVE
        mapping_sha = _sha(paths["identified-task-mapping.json"].read_bytes())
        timestamp = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
        audit = {**result, "status": "completed", "stage": "local_runbook_route_reconciliation",
                 "timestamp": timestamp, "mapping_sha256": mapping_sha}
        updates[audit_path] = _encoded(audit)
        registry_probe = dict(updates)
        if audit_path.is_file():
            registry_probe[audit_path] = audit_path.read_bytes()
        _, _, registry_current = _registry(root, registry_probe, timestamp, update=False)
        if not reconciled_tasks and exact_path.is_file() and audit_path.is_file():
            previous_audit = _read_json(audit_path)
            if (exact_path.read_bytes() == updates[exact_path]
                    and previous_audit.get("mapping_sha256") == mapping_sha
                    and previous_audit.get("after_sha256") == after):
                if not registry_current:
                    index_path, index_bytes, _ = _registry(root, registry_probe, timestamp, update=True)
                    _replace_files({index_path: index_bytes})
                result["audit"] = str(audit_path.relative_to(REPOSITORY_ROOT))
                return result
        index_path, index_bytes, _ = _registry(root, updates, timestamp, update=True)
        updates[index_path] = index_bytes
        _replace_files(updates)
        result["status"] = "reconciled" if reconciled_tasks else "already_exact"
        result["audit"] = str(audit_path.relative_to(REPOSITORY_ROOT))
    return result


def _verify_active_multiple(root, evidence, mapping, setup, context, plan, *, allow_started=False):
    """Verify an unchanged, unstarted queue against Core's create contract."""
    validation = mapping.get("catalog_validation", {})
    if (validation.get("method") != "exact-name" or
            validation.get("matched") != validation.get("total") or
            validation.get("unmatched") or validation.get("ambiguous")):
        raise ReconciliationError("Confirmed exact-name mapping is required")
    try:
        observed = datetime.fromisoformat(evidence["retrieved_at"].replace("Z", "+00:00"))
        age = (datetime.now(timezone.utc) - observed).total_seconds()
    except (KeyError, TypeError, ValueError) as error:
        raise ReconciliationError("Fresh timestamped Core evidence is required") from error
    if not 0 <= age <= 300:
        raise ReconciliationError("Core evidence is expired or future-dated")
    exact = build_project_task_context(mapping.get("tasks"), REPOSITORY_ROOT)
    indexes = [_indexed(exact["tasks"], label="exact context"),
               _indexed(setup.get("tasks"), label="setup plan"),
               _indexed(context.get("tasks"), label="task context"),
               _indexed(plan.get("tasks"), label="bound plan", plan=True)]
    if any(index.keys() != indexes[0].keys() for index in indexes[1:]):
        raise ReconciliationError("Active task sets differ")
    for key, expected in indexes[0].items():
        for index in indexes[1:]:
            row = index[key]
            if (row["sequence"] != expected["sequence"] or
                    row.get("skill_path") != expected["skill_path"] or
                    row.get("business_objects") != _business_objects(REPOSITORY_ROOT / expected["skill_path"])):
                raise ReconciliationError("Recovery cannot change bound sequence, route or business objects")
        for index in indexes[1:3]:
            row = index[key]
            selection = row.get("skill_selection", {})
            if (row.get("match_status") != "matched" or selection.get("status") != "selected" or
                    selection.get("selected_by") == "LEXICOGRAPHIC_PATH" or
                    expected["skill_path"] not in selection.get("candidates", [])):
                raise ReconciliationError("Missing exact route candidate evidence")
    # Core owns runtime sequence scaling, stages and dependency serialization.
    sys.path.insert(0, str(REPOSITORY_ROOT / "core/runbook/scripts"))
    build_create_payload = load_repo_module("core/runbook/scripts/runbook_service.py").build_create_payload
    built = build_create_payload(plan, [row.get("task_description") or "" for row in plan["tasks"]])
    if built["skippedTasks"]:
        raise ReconciliationError("Core would skip bound tasks")
    expected_live = built["payload"]["taskDetails"]
    live = evidence.get("tasks")
    if not isinstance(live, list) or len(live) != len(expected_live):
        raise ReconciliationError("Live Runbook task set differs")
    by_sequence, ids = {}, set()
    for task in live:
        if not isinstance(task, dict):
            raise ReconciliationError("Malformed live task")
        sequence, task_id = task.get("Sequence"), task.get("WorkerJourneyTaskId")
        if (type(sequence) is not int or sequence in by_sequence or
                not task_id or str(task_id) in ids):
            raise ReconciliationError("Duplicate or missing live task identity/sequence")
        by_sequence[sequence] = task
        ids.add(str(task_id))
    for expected in expected_live:
        task = by_sequence.get(expected["sequence"], {})
        for field, value in (("ApplicationTaskName", expected["taskActionCode"]),
                             ("Name", expected["taskName"]), ("Type", expected["taskType"]),
                             ("StageName", expected.get("groupName")),
                             ("StageSequence", expected.get("groupSequence")),
                             ("DependentTaskName", expected.get("dependentOn"))):
            if task.get(field) != value:
                raise ReconciliationError(f"Live task differs at {field}")
        if (task.get("Status") not in {"INI", "INP", "RFR", "DEP", "COM", "CWE"}
                or not allow_started and task.get("Status") != "INI"):
            raise ReconciliationError("Live task is started or has an unsupported status")
        if task.get("DependentTaskId") and not expected.get("dependentOn"):
            raise ReconciliationError("Unexpected live dependency")
        objects = expected["embeddedApplicationTaskCode"]
        if objects and task.get("EmbeddedApplicationTaskCode") != objects:
            raise ReconciliationError("Live business-object mapping is unverified")
    return exact


def amend_active(project_root: Path, evidence: dict[str, Any], proposal: dict[str, Any],
                 *, approval: dict[str, Any] | None = None, apply: bool = False) -> dict[str, Any]:
    """Amend nested work for the four Goal Management object tasks locally.

    The caller obtains fresh read-only Core evidence. This local transaction
    never changes the live Run Book or approves a Data Loader submission.
    """
    from render_goal_management_runbook_preview import planning_fingerprint, render_preview

    root = project_root.resolve(strict=True)
    if root.parent != (REPOSITORY_ROOT / "project").resolve() or (root / "DISCARDED.json").exists():
        raise ReconciliationError("An eligible current project workspace is required")
    base = root / GOAL_CONTEXT_RELATIVE.parent
    paths = {name: root / RUNBOOK_RELATIVE / name for name in
             ("identified-task-mapping.json", "setup-task-plan.json", "task-context.json", "runbook-plan.json")}
    paths.update(state=root / "state/project-state.json", exact=root / GOAL_CONTEXT_RELATIVE,
                 configuration=base / "configuration-plan.json", audit=root / AUDIT_RELATIVE,
                 index=root / "artifacts/artifact-index.json")
    before = {name: path.read_bytes() for name, path in paths.items()}
    values = {name: _read_json(path) for name, path in paths.items()}
    control = values["state"].get("runbook_control", {})
    if (control.get("status") != "active" or not control.get("active_runbook_ref")
            or not control.get("server_url") or control.get("failure")):
        raise ReconciliationError("A confirmed active Run Book binding is required")
    if (evidence.get("workerJourneyId") != control["active_runbook_ref"]
            or evidence.get("serverUrl") != control["server_url"] or evidence.get("complete") is not True):
        raise ReconciliationError("Fresh complete Core evidence must match the active binding")
    # Catch a refresh BEFORE it destroys the previously reconciled handoff.
    for name in ("setup-task-plan.json", "task-context.json", "runbook-plan.json"):
        if values["audit"].get("after_sha256", {}).get(name) != _sha(before[name]):
            raise ReconciliationError("Bound Core artifacts changed; do not refresh an active project")
    mapping = values["identified-task-mapping.json"]
    validation = mapping.get("catalog_validation", {})
    if (validation.get("method") != "exact-name" or validation.get("matched") != validation.get("total")
            or validation.get("unmatched") or validation.get("ambiguous")):
        raise ReconciliationError("Confirmed exact-name mapping is required")
    resolved = _verify_active_multiple(root, evidence, mapping, values["setup-task-plan.json"],
                                      values["task-context.json"], values["runbook-plan.json"],
                                      allow_started=True)
    existing = _indexed(values["exact"].get("tasks"), label="current exact context")
    planned = _indexed(values["configuration"].get("tasks"), label="current configuration plan")
    proposed = _indexed(proposal.get("tasks"), label="proposed configuration plan")
    resolved = _indexed(resolved["tasks"], label="catalog-resolved task context")
    if not (existing.keys() == planned.keys() == proposed.keys() == resolved.keys()):
        raise ReconciliationError("An amendment cannot add or remove catalog tasks")
    amended = deepcopy(values["exact"])
    amended_tasks = _indexed(amended["tasks"], label="amended context")
    live_by_key = {_identity(task): live for task, live in zip(
        sorted(resolved.values(), key=lambda row: row["sequence"]),
        sorted(evidence["tasks"], key=lambda row: row["Sequence"]))}
    changed = []
    operation_changes = []
    current_fingerprint = planning_fingerprint(values["configuration"])
    for key, current in existing.items():
        live = live_by_key[key]
        if (not current.get("worker_journey_task_id") or not current.get("parent_worker_journey_id")
                or str(live.get("WorkerJourneyTaskId")) != str(current["worker_journey_task_id"])
                or str(live.get("ParentWorkerJourneyId")) != str(current["parent_worker_journey_id"])):
            raise ReconciliationError("Preserve the Core-bound task and stage-parent identities")
        for field in ("business_objects", "execution_mode", "load_method", "transport", "provider", "execution_provider"):
            if proposed[key].get(field, current.get(field)) != current.get(field):
                raise ReconciliationError("An amendment cannot change business-object or provider mappings")
        for candidate in (planned[key], proposed[key], resolved[key]):
            if (candidate.get("sequence") != current["sequence"]
                    or candidate.get("skill_path") != current.get("skill_path")):
                raise ReconciliationError("An amendment cannot change task order or routes")
        old_ops = _operations(current.get("operations"))
        if old_ops != _operations(planned[key].get("operations")) or old_ops != resolved[key]["operations"]:
            raise ReconciliationError("Current operations differ across local planning artifacts")
        new_ops = _operations(proposed[key].get("operations"))
        if new_ops != old_ops:
            allowed_paths = {
                "pillars/hcm/goal-management/" + owner + "/SKILL.md" for owner in (
                    "performance-library-goals/goal-library", "development-library-goals/goal-library",
                    "review-period/review-periods", "goal-plan/goal-plans")
            }
            if current.get("skill_path") not in allowed_paths:
                raise ReconciliationError("Amendments belong to a Goal Management object task")
            old_by_sequence = {op["sequence"]: op for op in old_ops}
            new_by_sequence = {op["sequence"]: op for op in new_ops}
            proof = current.get("owner_verification", {})
            if not isinstance(proof, dict):
                raise ReconciliationError("Operation execution evidence must be an object")
            outcomes = proof.get("operation_results", [])
            if not isinstance(outcomes, list):
                raise ReconciliationError("Operation execution evidence must be a list")
            for sequence, old in old_by_sequence.items():
                if new_by_sequence.get(sequence) == old:
                    continue
                # Editing or withdrawing work requires affirmative evidence of
                # non-dispatch. Missing history or INI alone proves nothing.
                matches = [item for item in outcomes if isinstance(item, dict)
                           and item.get("sequence") == sequence]
                bound_task = proof.get("task", {})
                if not isinstance(bound_task, dict):
                    raise ReconciliationError("Operation evidence requires an exact task binding")
                identity_fields = ("sequence", "task_code", "offering", "functional_area", "skill_path",
                                   "worker_journey_task_id", "parent_worker_journey_id")
                if (proof.get("plan_fingerprint") != current_fingerprint
                        or proof.get("status") not in {"pending", "passed"}
                        or any(bound_task.get(field) != current.get(field) for field in identity_fields)
                        or len(matches) != 1 or matches[0].get("activity") != old["activity"]
                        or matches[0].get("status") != "pending"
                        or matches[0].get("dispatch_state") != "not_submitted"
                        or not matches[0].get("evidence_ref")
                        or any(matches[0].get(field) for field in
                               ("request_id", "content_id", "preview_id", "dispatch", "dispatches"))
                        or any(item.get("status") in {"submitted", "unknown", "failed"}
                               for item in outcomes if isinstance(item, dict))):
                    raise ReconciliationError("Preserve submitted/completed work; edits require bound undispatched evidence")
            for sequence, op in new_by_sequence.items():
                if old_by_sequence.get(sequence) == op:
                    continue
                if sequence not in old_by_sequence and sequence <= max(old_by_sequence, default=0):
                    raise ReconciliationError("Append new operation sequences after existing work")
                if not isinstance(op.get("operation"), str) or not op["operation"].strip():
                    raise ReconciliationError("Resolve each amended operation through its owning task")
                # A local amendment cannot change a previously planned immutable
                # external identity while naming the same created object.
                if op["operation"] == "activate" and any(
                    create.get("operation") == "create" and create.get("object_name") == op.get("object_name")
                    and create.get("external_id") != op.get("external_id") for create in old_ops
                ):
                    raise ReconciliationError("Activation must preserve the planned object's external identity")
            changed.append(current["sequence"])
            for sequence in sorted(old_by_sequence.keys() | new_by_sequence.keys()):
                if old_by_sequence.get(sequence) != new_by_sequence.get(sequence):
                    operation_changes.append(dict(task_sequence=current["sequence"], operation_sequence=sequence,
                        before=old_by_sequence.get(sequence), proposed=new_by_sequence.get(sequence)))
        # Keep runtime IDs and owner verification exactly as observed. The owner
        # must freshly verify and rebind evidence to the new plan before a load.
        amended_tasks[key]["operations"] = new_ops
    previous_fp = planning_fingerprint(values["configuration"])
    fingerprint = planning_fingerprint(proposal)
    if changed and fingerprint == previous_fp:
        raise ReconciliationError("Refresh the reviewed activity or decision text to describe amended business values")
    if not changed and fingerprint != previous_fp:
        raise ReconciliationError("Plan-only changes without nested-operation amendments are unsupported")
    preview = render_preview(proposal, resolved_context=amended)
    if operation_changes:
        preview += "\n## Nested-operation amendment details\n\n| Task | Operation | Before | Proposed |\n|---:|---:|---|---|\n"
        for change in operation_changes:
            cells = [escape(json.dumps(change[key], ensure_ascii=False, sort_keys=True)).replace("|", "\\|")
                     for key in ("before", "proposed")]
            preview += f"| {change['task_sequence']} | {change['operation_sequence']} | {cells[0]} | {cells[1]} |\n"
    result = dict(status="amendment_ready" if changed else "no_change", project_id=root.name,
                  previous_plan_fingerprint=previous_fp, plan_fingerprint=fingerprint,
                  previous_plan_sha256=_sha(_encoded(values["configuration"])),
                  proposed_plan_sha256=_sha(_encoded(proposal)), operation_changes=operation_changes,
                  changed_task_sequences=changed, oracle_requests=0, bound_artifacts_preserved=True,
                  markdown=preview)
    if not apply or not changed:
        return result
    if (not isinstance(approval, dict) or approval.get("approval") != "approved"
            or approval.get("configuration_plan_fingerprint") != fingerprint
            or approval.get("previous_plan_fingerprint") != previous_fp
            or approval.get("previous_plan_sha256") != result["previous_plan_sha256"]
            or approval.get("proposed_plan_sha256") != result["proposed_plan_sha256"]
            or approval.get("workerJourneyId") != control["active_runbook_ref"]
            or approval.get("serverUrl") != control["server_url"]):
        raise ReconciliationError("Explicit approval must bind both plans and the active environment/Run Book")
    updated_mapping = deepcopy(mapping)
    for row in updated_mapping["tasks"]:
        sequence = row["Resolver Sequence"]
        row["Operations"] = next(task["operations"] for task in amended["tasks"] if task["sequence"] == sequence)
    stamp = datetime.now(timezone.utc).isoformat()
    history = root / "baselines/goal-management/active-plan-amendments" / result["proposed_plan_sha256"]
    if history.exists():
        raise ReconciliationError("Amendment history already exists; reconcile rather than overwrite")
    updates = {paths["exact"]: _encoded(amended), paths["configuration"]: _encoded(proposal),
               paths["identified-task-mapping.json"]: _encoded(updated_mapping),
               base / "combined-preview.md": preview.encode("utf-8")}
    for name in ("exact", "configuration", "identified-task-mapping.json"):
        updates[history / paths[name].name] = before[name]
    audit_path = history / "amendment.json"
    updates[audit_path] = _encoded({key: value for key, value in result.items()
                                   if key not in {"markdown", "operation_changes"}})
    index = deepcopy(values["index"])
    if index.get("project_id") != root.name or not isinstance(index.get("artifacts"), list):
        raise ReconciliationError("Invalid project artifact index")
    for path, content in updates.items():
        location = path.relative_to(REPOSITORY_ROOT).as_posix()
        matches = [a for a in index["artifacts"] if a.get("location") == location]
        if len(matches) > 1:
            raise ReconciliationError("Duplicate artifact index location")
        if matches:
            matches[0].update(checksum=_sha(content), updated_at=stamp, change_type="minor")
        else:
            index["artifacts"].append(dict(artifact_id="active-amendment-" + _sha(location.encode())[:16],
                name=path.name, artifact_type="other", skill_id=SKILL_ID, location=location,
                version="1.0.0", status="draft", change_type="initial", supersedes=None,
                checksum=_sha(content), created_at=stamp, updated_at=stamp))
    index["updated_at"] = stamp
    updates[paths["index"]] = _encoded(index)
    if any(path.read_bytes() != before[name] for name, path in paths.items()):
        raise ReconciliationError("Project changed during amendment preparation")
    _replace_files(updates)
    result.update(status="amended", audit=str(audit_path.relative_to(REPOSITORY_ROOT)))
    return result


def verify_active(project_root: Path, evidence: dict[str, Any], *, apply: bool = False) -> dict[str, Any]:
    """Recover missing local evidence only; never rewrite a bound plan or state.

    The trusted caller supplies freshly read core.runbook evidence. This is not
    an alternate identity/authentication boundary or a task-mapping repair.
    """
    root = project_root.resolve(strict=True)
    if root.parent != (REPOSITORY_ROOT / "project").resolve() or (root / "DISCARDED.json").exists():
        raise ReconciliationError("Project root must be one direct workspace under project/")
    state_path = root / "state/project-state.json"
    state_bytes = state_path.read_bytes()
    state = _read_json(state_path)
    control = state.get("runbook_control", {})
    if (control.get("status") != "active" or not control.get("active_runbook_ref")
            or not control.get("server_url") or control.get("failure")):
        raise ReconciliationError("Active recovery requires a confirmed active binding")
    if (evidence.get("workerJourneyId") != control["active_runbook_ref"]
            or evidence.get("serverUrl") != control["server_url"]
            or evidence.get("complete") is not True):
        raise ReconciliationError("Fresh complete core Runbook evidence must match the active binding")
    paths = {name: root / RUNBOOK_RELATIVE / name for name in
             ("identified-task-mapping.json", "setup-task-plan.json", "task-context.json", "runbook-plan.json")}
    before = {name: path.read_bytes() for name, path in paths.items()}
    mapping, setup, context, plan = (_read_json(paths[name]) for name in paths)
    if len(plan.get("tasks", [])) > 1:
        exact = _verify_active_multiple(root, evidence, mapping, setup, context, plan)
        result = {"status": "active_verified", "project_id": root.name,
                  "plan_sha256": _sha(before["runbook-plan.json"]),
                  "binding_preserved": True, "bound_artifacts_preserved": True,
                  "task_count": len(exact["tasks"]), "oracle_writes": 0}
        if apply:
            if state_path.read_bytes() != state_bytes or any(paths[n].read_bytes() != data for n, data in before.items()):
                raise ReconciliationError("Active project changed during verification")
            output = root / "artifacts/pillars/hcm/goal-management/current/active-runbook-verification.json"
            _replace_files({root / GOAL_CONTEXT_RELATIVE: _encoded(exact), output: _encoded(result)})
            result["audit"] = str(output.relative_to(REPOSITORY_ROOT))
        return result
    if any(len(value.get("tasks", [])) != 1 for value in (mapping, setup, context, plan)):
        raise ReconciliationError("Active recovery supports one unchanged task only")
    a, b, c = setup["tasks"][0], context["tasks"][0], plan["tasks"][0]
    if not (_identity(a) == _identity(b) == _identity(c, plan=True)):
        raise ReconciliationError("Active plan task identities differ")
    if any(row.get("sequence") != 1 for row in (a, b, c)) or c.get("depends_on"):
        raise ReconciliationError("Active single-task sequence/dependencies differ")
    rows = deepcopy(mapping["tasks"])
    rows[0]["Resolver Sequence"] = b["sequence"]
    exact = build_goal_management_task_context(rows, REPOSITORY_ROOT)
    expected = exact["tasks"][0]
    if _identity(expected) != _identity(b):
        raise ReconciliationError("Mapping and active plan identities differ")
    for row in (a, b, c):
        if (row.get("skill_path") != expected["skill_path"] or
                row.get("business_objects") != _business_objects(REPOSITORY_ROOT / expected["skill_path"])):
            raise ReconciliationError("Recovery cannot change bound routes or business objects")
    for row in (a, b):
        selection = row.get("skill_selection", {})
        if (row.get("match_status") != "matched" or selection.get("status") != "selected"
                or expected["skill_path"] not in selection.get("candidates", [])):
            raise ReconciliationError("Missing exact route candidate evidence")
    live = evidence.get("tasks")
    if not isinstance(live, list) or len(live) != 1:
        raise ReconciliationError("Live Runbook task set differs")
    task = live[0]
    if (task.get("ApplicationTaskName") != expected["task_code"]
            or task.get("Name") != expected["task_name"]
            or task.get("Type") != "ORA_CHK_DATA_LOADER"
            or task.get("Status") != "INI"
            or task.get("DependentTaskName") or task.get("DependentTaskId")
            or not task.get("WorkerJourneyTaskId")):
        raise ReconciliationError("Live task is changed, started, or mismatched")
    result = {"status": "active_verified", "project_id": root.name,
              "plan_sha256": _sha(before["runbook-plan.json"]),
              "binding_preserved": True, "bound_artifacts_preserved": True,
              "task_code": expected["task_code"], "oracle_writes": 0}
    if apply:
        if state_path.read_bytes() != state_bytes or any(paths[n].read_bytes() != data for n, data in before.items()):
            raise ReconciliationError("Active project changed during verification")
        output = root / "artifacts/pillars/hcm/goal-management/current/active-runbook-verification.json"
        _replace_files({root / GOAL_CONTEXT_RELATIVE: _encoded(exact), output: _encoded(result)})
        result["audit"] = str(output.relative_to(REPOSITORY_ROOT))
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--apply", action="store_true", help="Persist the reconciled local artifacts")
    parser.add_argument("--verify-active", type=Path, help="Fresh sanitized core.runbook evidence; verify an unchanged unstarted active binding without altering bound files")
    parser.add_argument("--amend-active", type=Path, help="Fresh Core evidence for local Goal Management object amendments; no Fusion writes")
    parser.add_argument("--proposed-plan", type=Path, help="Reviewed configuration plan with Goal Management nested-operation amendments")
    parser.add_argument("--approval", type=Path, help="Plan amendment approval; required with --amend-active --apply")
    args = parser.parse_args()
    try:
        if args.amend_active:
            if args.verify_active or not args.proposed_plan:
                raise ReconciliationError("--amend-active requires --proposed-plan and excludes --verify-active")
            result = amend_active(args.project_root, _read_json(args.amend_active),
                                  _read_json(args.proposed_plan),
                                  approval=_read_json(args.approval) if args.approval else None, apply=args.apply)
        else:
            if args.proposed_plan or args.approval:
                raise ReconciliationError("--proposed-plan/--approval require --amend-active")
            result = (verify_active(args.project_root, _read_json(args.verify_active), apply=args.apply)
                      if args.verify_active else reconcile(args.project_root, apply=args.apply))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
