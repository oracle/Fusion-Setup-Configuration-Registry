"""Render acceptance from versioned inputs and explicit operation evidence.

No task-prefix inference, historical mutations, live calls, or embedded users.
Input hashes prevent regenerating a current report from superseded selections.
"""
import hashlib
import json
from pathlib import Path

STATUSES = {"input_clarified", "verified", "blocked", "not_run"}


def input_hash(inputs):
    return hashlib.sha256(json.dumps(inputs, sort_keys=True).encode()).hexdigest()


def build_report(inputs, evidence, cases):
    if evidence.get("input_sha256") != input_hash(inputs):
        raise ValueError("Evidence is bound to different acceptance inputs")
    if evidence.get("environment") != inputs.get("environment"):
        raise ValueError("Evidence target differs from acceptance inputs")
    operations = evidence["operations"]
    ids = [op["id"] for op in operations]
    if len(ids) != len(set(ids)):
        raise ValueError("Duplicate operation identity")
    for op in operations:
        if op["status"] not in STATUSES or not op.get("reason"):
            raise ValueError("Explicit operation status and reason are required")
        if op["status"] != "not_run" and not op.get("evidence_refs"):
            raise ValueError("A nonempty evidence reference is required")
        if op["status"] == "blocked" and not (op.get("owner") and op.get("next_action")):
            raise ValueError("A blocker requires its owner and next action")
    by_id = {op["id"]: op for op in operations}
    bindings = evidence.get("case_operations", {})
    case_ids = {c["id"] for c in cases}
    if set(bindings) - case_ids:
        raise ValueError("Unknown acceptance case")
    results = []
    for case in cases:
        binding = bindings.get(case["id"], {})
        required = binding.get("operations", [])
        if any(op not in by_id for op in required):
            raise ValueError("Unknown operation in acceptance case")
        states = [by_id[op]["status"] for op in required]
        if states and all(s == "verified" for s in states) and binding.get("covers_complete_case") is True:
            status = "verified"
        elif "verified" in states:
            status = "partially_verified"
        elif "blocked" in states:
            status = "blocked"
        else:
            status = "not_run"
        results.append({"id": case["id"], "scenario": case["scenario"], "live_status": status,
                        "operation_refs": required,
                        "reason": binding.get("reason", "No operation-specific live evidence was recorded for this scenario")})
    return {"environment": inputs["environment"], "runbook_ref": inputs["runbook_ref"],
            "input_revision": inputs["revision"], "input_sha256": input_hash(inputs),
            "people": inputs["people"], "operations": operations, "cases": results,
            "complete_live_cases_passed": sum(c["live_status"] == "verified" for c in results)}


def render_markdown(report):
    lines = ["# Learning Catalog follow-up status", "", f"Target: `{report['environment']}`. Run Book: `{report['runbook_ref']}`.", "",
             "Statuses describe individual operations. Offline tests and clarified inputs do not certify live acceptance.", "",
             "| Operation | Status | Evidence / finding | Owner and next action |", "|---|---|---|---|"]
    for op in report["operations"]:
        refs = ", ".join(f"[evidence]({r})" for r in op.get("evidence_refs", []))
        lines.append(f"| {op['scope']} | {op['status']} | {op['reason']} {refs} | {op.get('owner', '')}: {op.get('next_action', '')} |")
    lines += ["", "## Current person inputs", "", "| Role | Username | PersonId | PersonNumber |", "|---|---|---|---|"]
    for p in report["people"]:
        lines.append(f"| {p['role']} | {p['username']} | `{p['PersonId']}` | `{p['PersonNumber']}` |")
    lines += ["", "## Requirements v10 scenarios", "", "A partial operation does not pass a complete multi-feature case.", "", "| Case | Live status | Scope and limits |", "|---|---|---|"]
    lines += [f"| {c['id']} | {c['live_status']} | {c['reason']} |" for c in report["cases"]]
    lines += ["", "Historical evidence and approvals remain unchanged. Verified identity does not authorize a membership or assignment mutation. See each operation's evidence for retained external IDs and retry requirements.", ""]
    return "\n".join(lines)


def write_report(inputs_path, evidence_path, cases_path, output_dir):
    inputs = json.loads(Path(inputs_path).read_text())
    evidence = json.loads(Path(evidence_path).read_text())
    cases = json.loads(Path(cases_path).read_text())["cases"]
    report = build_report(inputs, evidence, cases)
    out = Path(output_dir)
    # Historical artifacts are append-only. A rerun must choose a new report folder.
    out.mkdir(parents=True, exist_ok=False)
    (out / "acceptance-report.json").write_text(json.dumps(report, indent=2) + "\n")
    (out / "acceptance-report.md").write_text(render_markdown(report))
    return report
