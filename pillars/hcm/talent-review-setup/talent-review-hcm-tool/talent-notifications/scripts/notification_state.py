#!/usr/bin/env python3
"""Offline exact notification lookup and post-import readback; no Fusion calls."""
from __future__ import annotations

import argparse
import csv
import json
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET

import notification_review as review_tools


def resolve_notification(export: dict, value: str, field: str = "NotifLabel") -> dict:
    if field not in {"NotifId", "NotifName", "NotifLabel"} or not value.strip():
        raise ValueError("Supply an exact nonblank notification label or explicit provider key.")
    matches = [row for row in export["rows"] if row[field] == value and row["ProductCode"] == "HRR"]
    if not matches:
        if any(row[field] == value for row in export["rows"]):
            raise ValueError("out_of_scope_notification: matching notification is not ProductCode HRR.")
        raise ValueError("unsupported_by_current_fsm_provider: no exact Talent Review match; confirm a target from the inventory.")
    if len(matches) != 1:
        raise ValueError("candidate_selection_required: multiple exact matches; select a provider key.")
    row = matches[0]
    key = "NotifId" if row["NotifId"].strip() else "NotifName"
    if not row[key].strip() or sum(item[key] == row[key] for item in export["rows"]) != 1:
        raise ValueError("Provider identity is blank or duplicated across the export.")
    if row["NotifEnabled"] not in {"Y", "N"}:
        raise ValueError("Invalid notification enabled state.")
    return {"identifier_field": key, "identifier": row[key], "notification": row["NotifLabel"],
            "product_code": "HRR", "enabled": row["NotifEnabled"],
            "state": "enabled" if row["NotifEnabled"] == "Y" else "disabled",
            "provider_key_status": "confirmed_notifid" if key == "NotifId" else "provisional_notifname"}


def verify_readback(export: dict, context: dict, review: dict, selection: dict) -> dict:
    if review.get("version") != 1 or review.get("environment") != context["environment"]:
        raise ValueError("Readback environment differs from the approved review.")
    normalized = review_tools.normalize_rows(review, [
        {"selection_id": row["selection_id"], "selected": True,
         "requested_enabled": row["requested_enabled"]} for row in selection["selected"]])
    if normalized != selection or not selection["selected"]:
        raise ValueError("Readback requires an unchanged, nonempty normalized selection.")
    if context["export_sha256"] == review["export_sha256"]:
        raise ValueError("Readback must use an independent fresh export, not the pre-import source.")
    results = []
    for chosen in selection["selected"]:
        field, value = chosen["identifier_field"], chosen["identifier"]
        matches = [row for row in export["rows"] if row[field] == value]
        if len(matches) != 1 or matches[0]["ProductCode"] != "HRR":
            raise ValueError("Readback identity missing, ambiguous, or outside HRR; do not substitute a different key.")
        row = matches[0]
        results.append({"identifier_field": field, "identifier": value,
                        "expected_enabled": chosen["requested_enabled"], "actual_enabled": row["NotifEnabled"],
                        "matches": row["NotifEnabled"] == chosen["requested_enabled"]})
    return {"status": "verified" if all(row["matches"] for row in results) else "readback_failed",
            "environment": context["environment"], "export_sha256": context["export_sha256"], "rows": results}


def trusted_json(path: Path, expected: str) -> dict:
    raw = path.read_bytes()
    if review_tools.digest(raw) != expected:
        raise ValueError("Approved artifact fingerprint changed.")
    result = json.loads(raw)
    if not isinstance(result, dict):
        raise ValueError("Artifact must be a JSON object.")
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("inspect", "verify-readback"):
        command = sub.add_parser(name)
        command.add_argument("--export", type=Path, required=True)
        command.add_argument("--context", type=Path, required=True)
        if name == "inspect":
            command.add_argument("--notification", required=True)
            command.add_argument("--field", choices=("NotifLabel", "NotifName", "NotifId"), default="NotifLabel")
        else:
            command.add_argument("--review", type=Path, required=True)
            command.add_argument("--review-sha256", required=True)
            command.add_argument("--selection", type=Path, required=True)
            command.add_argument("--selection-sha256", required=True)
    args = parser.parse_args()
    try:
        context = review_tools.load_json(args.context)
        export = review_tools.read_export(args.export, context["environment"], context["export_sha256"])
        if args.command == "inspect":
            if context.get("request_mode") != "inspect_current_settings" or context.get("requested_enabled"):
                raise ValueError("Inspection requires read-only intent with no requested state.")
            result = resolve_notification(export, args.notification, args.field)
            result.update(environment=context["environment"], export_sha256=context["export_sha256"])
        else:
            if context.get("request_mode") != "continuation":
                raise ValueError("Readback requires continuation of the recorded import.")
            result = verify_readback(export, context,
                                     trusted_json(args.review, args.review_sha256),
                                     trusted_json(args.selection, args.selection_sha256))
        print(json.dumps(result, indent=2))
        return 0 if result.get("status") != "readback_failed" else 2
    except (ValueError, KeyError, TypeError, OSError, csv.Error, zipfile.BadZipFile, ET.ParseError) as error:
        print(f"Notification state blocked: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
