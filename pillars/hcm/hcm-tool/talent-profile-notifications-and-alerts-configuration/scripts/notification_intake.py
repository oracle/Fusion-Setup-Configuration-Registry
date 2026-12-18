#!/usr/bin/env python3
"""Map the notification requirements workbook/CSV to an offline FSM package.

Python 3.10+. Only exact current-export identifiers or labels are resolved.
Business-intent interpretation stays with the owning skill's reviewed workflow.
No authentication, export, upload, import or approval is performed.
"""
from __future__ import annotations

import argparse
import csv
import importlib.util
import io
import json
import os
from pathlib import Path
import sys
import zipfile
from xml.etree import ElementTree as ET

import notification_review as review


ROOT = Path(__file__).resolve().parents[1]
TARGET_HEADERS = {
    "Notification Identifier, Label, or Business Intent", "Notification Identifier or Label",
    "Business Intent", "Desired Workforce Outcome",
}
STATE_HEADER = "Notification Enabled"


def workbook_rows(path):
    # Reuse the bounded, literal OOXML reader already maintained by Profiles.
    scripts = ROOT.parent / "profile-types-and-content-section-configuration/scripts"
    spec = importlib.util.spec_from_file_location("notification_workbook_reader", scripts / "profile_section_workbook.py")
    module = importlib.util.module_from_spec(spec)
    saved_path = list(sys.path)
    try:
        sys.path.insert(0, str(scripts))
        spec.loader.exec_module(module)
        return module.safe_workbook(path)
    finally:
        sys.path[:] = saved_path


def read_requirements(path):
    if path.stat().st_size > 5 * 1024 * 1024:
        raise ValueError("Requirements exceed the supported 5 MiB size.")
    if path.suffix.lower() == ".xlsx":
        sheets = workbook_rows(path)
        if set(sheets) != {"Instructions", "Notification Requirements"}:
            raise ValueError("Use the notification requirements workbook; no additional sheets are discarded.")
        rows = sheets["Notification Requirements"]
        candidates = [index for index, row in enumerate(rows) if len(row) >= 2
                      and row[0] in TARGET_HEADERS and row[1] == STATE_HEADER]
        if len(candidates) != 1:
            raise ValueError("Use one unchanged notification requirements header.")
        header_index = candidates[0]
        baseline = workbook_rows(ROOT / "assets/talent-profile-notifications-requirements.xlsx")
        baseline_header = next(index for index, row in enumerate(baseline["Notification Requirements"])
                               if len(row) >= 2 and row[0] in TARGET_HEADERS and row[1] == STATE_HEADER)
        if (header_index != baseline_header or sheets["Instructions"] != baseline["Instructions"]
                or rows[:header_index] != baseline["Notification Requirements"][:header_index]):
            raise ValueError("Keep guidance unchanged and enter requirements below the header.")
    elif path.suffix.lower() == ".csv":
        rows = list(csv.reader(io.StringIO(path.read_text(encoding="utf-8-sig"), newline=""), strict=True))
        header_index = 0
    else:
        raise ValueError("Use the skill's requirements XLSX or a two-column requirements CSV.")
    if len(rows) <= header_index:
        raise ValueError("Notification requirements header is missing.")
    header = list(rows[header_index])
    while header and header[-1] == "":
        header.pop()
    if len(header) != 2 or header[0] not in TARGET_HEADERS or header[1] != STATE_HEADER:
        raise ValueError("Use one notification identifier/label/business-intent column and one Notification Enabled column.")
    result = []
    for number, row in enumerate(rows[header_index + 1:], header_index + 2):
        if not any(row):
            continue
        if len(row) < 2 or any(row[2:]) or not row[0].strip():
            raise ValueError(f"Row {number}: provide a notification and explicit enabled state; additional values are not discarded.")
        # Do not case-fold/trim identities into a different confirmed target.
        result.append({"row": number, "target": row[0], "requested_enabled": review.enabled(row[1])})
    if not result:
        raise ValueError("No notification requirements were supplied.")
    return result


def map_requirements(requirements, export, inventory):
    choices, mappings, unresolved = {}, [], []
    for supplied in requirements:
        exact = [row for row in export["rows"]
                 if supplied["target"] in (row["NotifId"], row["NotifName"], row["NotifLabel"])]
        matches = [row for row in exact if row["ProductCode"] == "HRT"]
        if len(matches) != 1:
            reason = "ambiguous" if matches else "no_exact_match"
            if not matches and exact:
                reason = "out_of_scope_notification" if all(row["ProductCode"].strip() for row in exact) else "invalid_product_scope"
            unresolved.append({**supplied, "reason": reason})
            continue
        match = matches[0]
        selected = [row for row in inventory["inventory"] if match[row["identifier_field"]] == row["identifier"]]
        if len(selected) != 1:
            raise ValueError("Notification is not uniquely bound to the current review.")
        row_id = selected[0]["reference"][0]
        desired = supplied["requested_enabled"]
        if row_id in choices and choices[row_id]["requested_enabled"] != desired:
            raise ValueError(f"Row {supplied['row']}: conflicting enabled states for one notification.")
        choices[row_id] = {"selection_id": row_id, "selected": True, "requested_enabled": desired}
        mappings.append({**supplied, "selection_id": row_id,
                         "identifier_field": selected[0]["identifier_field"], "identifier": selected[0]["identifier"]})
    if unresolved:
        return None, mappings, unresolved
    return review.normalize_rows(inventory, list(choices.values())), mappings, []


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    command = parser.add_subparsers(dest="command", required=True).add_parser("build")
    for name in ("input", "export", "export-sha256", "environment", "output", "report"):
        command.add_argument("--" + name, required=True)
    command.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        source, exported = Path(args.input), Path(args.export)
        if source.stat().st_size > 5 * 1024 * 1024 or exported.stat().st_size > 8 * 1024 * 1024:
            raise ValueError("Requirements or export exceeds the supported size.")
        original, export_bytes = source.read_bytes(), exported.read_bytes()
        requirements = read_requirements(source)
        captured = review.read_export(exported, args.environment, args.export_sha256)
        context = {"environment": args.environment, "export_sha256": args.export_sha256,
                   "request_mode": "implementation", "scope_intent": "Exact notifications explicitly named in the supplied requirements"}
        inventory = review.create_review(captured, context)
        selection, mappings, unresolved = map_requirements(requirements, captured, inventory)
        package = review.prepare_package(captured, inventory, selection) if selection else None
        invalid_scope = any(row["reason"] in ("out_of_scope_notification", "invalid_product_scope") for row in unresolved)
        status = "validation_failed" if invalid_scope else ("mapping_confirmation_required" if unresolved else ("prepared" if package else "exact_match_no_change"))
        report = {"status": status, "taskCode": review.TASK, "sourceMode": "generated_configuration",
                  "sourceName": source.name, "sourceSha256": review.digest(original),
                  "exportSha256": args.export_sha256, "environment": args.environment,
                  "sourceRowCount": len(requirements), "mappings": mappings, "unresolved": unresolved,
                  "selection": selection, "review": inventory, "localOnly": True,
                  "tenantValidated": False, "executionAuthorized": False,
                  "nextStep": ("Correct requirements outside Profile Management or with invalid product scope; no partial package was prepared."
                               if invalid_scope else "Resolve every ambiguous or business-intent row against the full current inventory; preserve all supplied rows."
                               if unresolved else "Continue the owning task rules and Core validation; submission requires its immutable approval.")}
        if invalid_scope:
            report["failure_class"] = "input_validation"
        if package:
            report["packageSha256"] = review.digest(package)
        if source.read_bytes() != original or exported.read_bytes() != export_bytes:
            raise ValueError("An input changed during preparation; retry with the current file.")
        output, result = Path(args.output), Path(args.report)
        if output.suffix.lower() != ".zip" or result.suffix.lower() != ".json":
            raise ValueError("Use ZIP and JSON output filenames.")
        if not args.dry_run:
            if any(path.exists() or path.is_symlink() for path in (output, result)):
                raise ValueError("Use new output paths; existing inputs and artifacts are preserved.")
            outputs = [(result, (json.dumps(report, indent=2) + "\n").encode())]
            if package:
                outputs.insert(0, (output, package))
            published = []
            try:
                for path, content in outputs:
                    with os.fdopen(os.open(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as stream:
                        published.append(path)
                        stream.write(content)
            except Exception:
                for path in published:
                    path.unlink()
                raise
        print(json.dumps(report, indent=2))
        return 2 if unresolved else 0
    except (ValueError, OSError, KeyError, csv.Error, zipfile.BadZipFile, ET.ParseError) as error:
        print("Notification preparation: " + str(error), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
