#!/usr/bin/env python3
"""Validate a preflighted expense-template ZIP and retain the native Task Hook preview."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
from xml.etree import ElementTree
import zipfile

from artifact_publication import publish_json
from build_import_candidate import TASK_CODE, default_seed_reference, render_candidate, sha256_bytes
from inspect_fsm_schema import inspect_schema


TASK_NAME = "Manage Expense Report Templates"
SKILL_DIR = Path(__file__).resolve().parents[1]
REPOSITORY_ROOT = SKILL_DIR.parents[4]
for scripts in (
    SKILL_DIR.parent / "scripts",
    REPOSITORY_ROOT / "core/data-loader/scripts",
    REPOSITORY_ROOT / "core/data-loader/task-hook/scripts",
):
    sys.path.insert(0, str(scripts))

from plan_task_rules import plan_task_rules
from task_hook import build_data_load_preview, data_load, runbook_from_task_context
from runbook_guard import server_identity
from upload_and_initiate import DataLoadError, load_preflight_envelope


# Only these plan nodes are covered by this task's retained-input evaluation.
COVERAGE = {
    "ora_input_validation.md": (
        ("SELECT_FLOW", "REQUIRE_WORKBOOK", "PARSE_WORKBOOK", "SELECT_MEDIUM", "COMPLETE_INPUT", "VALIDATE_CANDIDATE"),
        "The normalized intake passed builder validation and reproduced the exact preflighted ZIP.",
    ),
    "ora_dependency_readiness.md": (
        ("RESOLVE_DEPENDENCIES",),
        "The active Run Book, selected task, FSM preflight and required evidence providers were verified.",
    ),
    "ora_reference_lookups.md": (
        ("EXPORT_BASELINE",),
        "The completed same-environment export, CSV schema and applicable retained reference evidence were checked.",
    ),
    "ora_design_enforcement.md": (
        ("PREPARE_CANDIDATE",),
        "The builder verified supported changes and protected baseline content against the exact upload bytes.",
    ),
    "ora_error_handling.md": (
        ("REVIEW_APPROVAL",),
        "The exact ZIP passed read-only validation. The review and separate import approval are pending.",
    ),
}


def matches_environment(value: str | None, preflight: dict, server_url: str) -> bool:
    if not isinstance(value, str) or not value:
        return False
    if "://" in value:
        return server_identity(value) == server_url
    name = preflight.get("environment")
    return isinstance(name, str) and value.casefold() == name.casefold()


def prepare_preview(args: argparse.Namespace) -> dict:
    plan_task_rules(REPOSITORY_ROOT, SKILL_DIR, TASK_NAME, TASK_CODE)
    plan = data_load(args.task_context, TASK_NAME, args.sequence, False)["taskValidation"]
    if (plan["taskCode"] != TASK_CODE or plan["skillPath"] != str(SKILL_DIR.relative_to(REPOSITORY_ROOT) / "SKILL.md")
            or plan["taskValidationStatus"] != "ready"):
        raise ValueError("Task Hook must select the ready Manage Expense Report Templates skill.")
    resources = [(item["file"], tuple(node["id"] for node in item["nodes"])) for item in plan["ruleResources"]]
    if resources != [(source, tuple(f"EXMERT.{node}" for node in nodes)) for source, (nodes, _) in COVERAGE.items()]:
        raise ValueError("The Task Hook plan includes rules outside the supported expense-template evaluation.")

    preflight = load_preflight_envelope(args.preflight_envelope)
    binding = runbook_from_task_context(args.task_context)
    if (preflight.get("taskRouted") is not True or preflight.get("mappingComplete") is not True
            or preflight.get("sourceType") != "FSM" or not preflight.get("eligible")
            or server_identity(preflight.get("host")) != binding["serverUrl"]
            or preflight.get("runID") not in (None, binding["workerJourneyId"])):
        raise ValueError("A complete task-routed FSM preflight for this Run Book is required.")
    artifact = Path(preflight["approvedArtifactPath"])
    if artifact.is_symlink() or not artifact.is_file():
        raise ValueError("The preflighted upload ZIP is missing or unsafe.")
    actual_bytes = artifact.read_bytes()
    digest = sha256_bytes(actual_bytes)
    if digest != str(preflight.get("archiveSha256", "")).lower():
        raise ValueError("The final ZIP no longer matches Data Loader preflight.")

    expected_bytes, candidate = render_candidate(
        args.baseline_zip, args.design_json, artifact, default_seed_reference(), args.reference_evidence,
        args.policy_export_zip, args.tax_product_export_zip, args.tax_options_export_zip,
    )
    if not matches_environment(candidate["environment"], preflight, binding["serverUrl"]):
        raise ValueError("The design and Data Loader preflight select different environments.")
    schema = inspect_schema(args.baseline_zip)
    process = schema["process"]
    if (schema["archive_sha256"] != candidate["baseline"]["sha256"]
            or not matches_environment(process["ProcessEnv"], preflight, binding["serverUrl"])
            or process["ProcessType"] != "EXPORT"
            or process["ProcessStatus"] != "COMPLETED"):
        raise ValueError("The baseline must be the same completed task export from the selected environment.")
    if actual_bytes != expected_bytes:
        raise ValueError("The final ZIP differs from the validated design and baseline.")

    result = build_data_load_preview({
        "taskContextPath": str(args.task_context),
        "taskName": TASK_NAME,
        "sequence": args.sequence,
        "finalData": {"archiveSha256": digest},
        "ruleResults": [
            {"source": source, "status": "passed", "changes": [], "issues": [{"severity": "info", "message": message}]}
            for source, (_, message) in COVERAGE.items()
        ],
    })
    if result["preview"]["runbookBinding"] != binding or result["taskValidation"] != plan:
        raise ValueError("Task Hook context changed during validation. Run preflight and validation again.")
    return result["preview"]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("task-context", "preflight-envelope", "baseline-zip", "design-json", "reference-evidence", "output"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    for name in ("policy-export-zip", "tax-product-export-zip", "tax-options-export-zip"):
        parser.add_argument(f"--{name}", type=Path)
    parser.add_argument("--sequence", type=int, required=True, help="Sequence from the project's generated task-context.json")
    args = parser.parse_args()
    try:
        publish_json(args.output, prepare_preview(args))
    except (DataLoadError, ValueError, OSError, KeyError, TypeError, zipfile.BadZipFile, ElementTree.ParseError) as error:
        parser.exit(2, f"Expense template Task Hook preview blocked: {error}\n")
    print("Expense template Task Hook preview saved. Import approval is pending.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
