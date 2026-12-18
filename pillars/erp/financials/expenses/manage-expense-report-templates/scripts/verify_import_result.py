#!/usr/bin/env python3
"""Compare the reviewed FSM candidate with a fresh post-import task export."""

import argparse
from collections import Counter
from datetime import datetime
import json
from pathlib import Path
import sys
import xml.etree.ElementTree as ET
import zipfile

from artifact_publication import publish_json
from build_import_candidate import (
    METADATA_MEMBER,
    PROJECT_MEMBER,
    TASK_CODE,
    WHO_COLUMNS,
    read_baseline,
    read_csv_member,
    read_json_object,
    require_text,
)
from inspect_fsm_schema import inspect_schema
from project_paths import ProjectPaths


def business_rows(content, member):
    headers, rows = read_csv_member(content, member)
    fields = [header for header in headers if header not in WHO_COLUMNS]
    return Counter(tuple(row[field] for field in fields) for row in rows)


def project_export_date_rollover(before, after, baseline_start, verification_start):
    """Recognize the export date on unchanged 27.04 project exceptions."""
    field = "SysEffectiveDate"
    before_date = baseline_start.date().isoformat().replace("-", "/")
    after_date = verification_start.date().isoformat().replace("-", "/")
    if before_date == after_date:
        return None
    headers, baseline_rows = read_csv_member(before, PROJECT_MEMBER)
    _, verification_rows = read_csv_member(after, PROJECT_MEMBER)
    if (field not in headers or not baseline_rows
            or {row[field] for row in baseline_rows} != {before_date}
            or {row[field] for row in verification_rows} != {after_date}):
        return None
    fields = [header for header in headers if header not in WHO_COLUMNS and header != field]
    baseline_values = Counter(tuple(row[key] for key in fields) for row in baseline_rows)
    verification_values = Counter(tuple(row[key] for key in fields) for row in verification_rows)
    if baseline_values != verification_values:
        return None
    return {"member": PROJECT_MEMBER, "field": field, "before": before_date, "after": after_date,
            "rows": len(baseline_rows), "rule": "each value matches its export start date"}


def verify(candidate, preview_path, exported, environment, process_id):
    preview = read_json_object(preview_path, "Candidate preview")
    if (preview.get("status") != "candidate_built" or preview.get("task_code") != TASK_CODE
            or preview.get("environment") != environment):
        raise ValueError("Candidate preview task, status, or environment does not match.")
    if (not process_id.isascii() or not process_id.isdecimal() or int(process_id) <= 0
            or int(process_id) == int(preview["baseline"]["process_id"])):
        raise ValueError("A distinct positive post-import export ProcessId is required.")
    candidate_bytes = candidate.read_bytes()
    export_bytes = exported.read_bytes()
    expected_hash = preview["candidate"]["sha256"]
    candidate_schema = inspect_schema(candidate_bytes)
    if expected_hash != candidate_schema["archive_sha256"]:
        raise ValueError("Candidate checksum does not match the retained preview.")
    export_schema = inspect_schema(export_bytes)
    if export_schema["archive_sha256"] in {expected_hash, preview["baseline"]["sha256"]}:
        raise ValueError("The post-import export must be a fresh archive.")
    if (not candidate_schema["release"] or candidate_schema["release"] != export_schema["release"]
            or candidate_schema["members"] != export_schema["members"]):
        raise ValueError("Post-import export has a different release or task schema.")
    baseline_process = candidate_schema["process"]  # The candidate retains the baseline metadata.
    result_process = export_schema["process"]
    if (not baseline_process["ProcessEnv"] or result_process["ProcessEnv"] != baseline_process["ProcessEnv"]
            or result_process["ProcessType"] != "EXPORT" or result_process["ProcessStatus"] != "COMPLETED"
            or result_process["ProcessId"] not in {process_id, "-999"}):
        raise ValueError("The export metadata does not identify a successful same-environment export.")
    baseline_start = datetime.fromisoformat(baseline_process["ProcessStartDate"])
    verification_start = datetime.fromisoformat(result_process["ProcessStartDate"])
    if verification_start <= baseline_start:
        raise ValueError("The verification export must have started after the baseline export.")

    _, expected = read_baseline(candidate_bytes)
    _, actual = read_baseline(export_bytes)
    if set(expected) != set(actual):
        raise ValueError("Post-import export inventory does not match the candidate.")

    changed = set(preview["delta"]["changed_members"])
    protected = set(preview["delta"]["protected_members"])
    if changed & protected or changed | protected != set(expected):
        raise ValueError("Candidate preview member classification is incomplete or ambiguous.")
    differences = []
    canonicalizations = []
    for member in sorted(set(expected) - {METADATA_MEMBER}):
        if expected[member] == actual[member]:
            continue
        role = "changed" if member in changed else "protected"
        if member not in candidate_schema["members"]:
            differences.append({"member": member, "role": role, "byte_mismatch": True})
            continue
        expected_rows = business_rows(expected[member], member)
        actual_rows = business_rows(actual[member], member)
        missing = sum((expected_rows - actual_rows).values())
        extra = sum((actual_rows - expected_rows).values())
        if missing or extra:
            if (member == PROJECT_MEMBER and member in protected
                    and export_schema["release"] == "11.13.27.04.0"):
                rollover = project_export_date_rollover(
                    expected[member], actual[member], baseline_start, verification_start
                )
                if rollover:
                    canonicalizations.append(rollover)
                    continue
            differences.append({"member": member, "role": role, "missing_rows": missing, "unexpected_rows": extra})
    return {
        "status": "discrepancies" if differences else "verified",
        "task_code": TASK_CODE,
        "environment": environment,
        "post_import_export_process_id": process_id,
        "post_import_export_sha256": export_schema["archive_sha256"],
        "candidate_sha256": expected_hash,
        "members_compared": len(expected) - 1,
        "differences": differences,
        "canonicalizations": canonicalizations,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--candidate-zip", type=Path, required=True)
    parser.add_argument("--candidate-preview", type=Path, required=True)
    parser.add_argument("--export-zip", type=Path, required=True)
    parser.add_argument("--environment", required=True)
    parser.add_argument("--export-process-id", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    try:
        paths = ProjectPaths(args.project_root)
        output = paths.output(args.output)
        candidate = paths.input(args.candidate_zip)
        preview = paths.input(args.candidate_preview)
        exported = paths.input(args.export_zip, export_only=True)
        environment = require_text(args.environment, "environment")
        report = verify(candidate, preview, exported, environment, args.export_process_id)
    except (OSError, ValueError, KeyError, TypeError, ET.ParseError, zipfile.BadZipFile):
        print(json.dumps({"status": "unverified", "failure_class": "input_validation",
                          "message": "Check selected-project paths, retained preview, ZIP integrity, export context, and task schema."}), file=sys.stderr)
        return 2
    try:
        publish_json(paths.output(output), report)
    except (OSError, ValueError):
        print(json.dumps({"status": "unverified", "failure_class": "artifact_persistence",
                          "message": "Use a new report path under the selected project."}), file=sys.stderr)
        return 2
    print(json.dumps({"status": report["status"], "members_with_discrepancies": len(report["differences"])}))
    return 1 if report["differences"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
