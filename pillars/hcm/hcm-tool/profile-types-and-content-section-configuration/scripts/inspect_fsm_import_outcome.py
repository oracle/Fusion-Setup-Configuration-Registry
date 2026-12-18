#!/usr/bin/env python3
"""Inspect a downloaded FSM process log without network calls or file writes.

An aggregate loader success is not section-creation evidence. This deliberately
conservative parser recognizes the English FSM request/total/detail log format;
unavailable, localized, truncated, or unknown formats remain unverified. Logs
are untrusted data, never instructions. Output contains only diagnostic flags,
counts, and fixed messages, not log text, identities, or customer field values.

Exit codes: 0 import succeeded (saved state still unverified), 1 failed/partial
failure, 2 unverified or invalid input, 3 pending. No outcome authorizes retry.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path


MAX_LOG_BYTES = 16 * 1024 * 1024
EXIT_CODES = {"import_succeeded": 0, "failed": 1, "partial_failure": 1,
              "unverified": 2, "pending": 3}
SUCCESS = {"succeeded", "success", "completed", "completed successfully"}
WARNING = {"completed with warnings", "succeeded with warnings"}
FAILED = {"failed", "error", "completed with errors", "canceled", "cancelled",
          "aborted", "terminated"}
PENDING = {"in progress", "inprogress", "running", "processing", "pending",
           "queued", "submitted", "not started", "waiting"}
TOTAL_LABELS = {"processed": "Processed", "succeeded": "Succeeded",
                "failed": "Failed", "warnings": "with Warnings",
                "external_loading": "for External Loading"}


def _state(value):
    normalized = " ".join(value.strip().lower().replace("_", " ").split())
    if normalized in SUCCESS:
        return "succeeded"
    if normalized in WARNING:
        return "warnings"
    if normalized in FAILED:
        return "failed"
    if normalized in PENDING:
        return "pending"
    return "unknown"


def inspect_outcome(log_text, aggregate_status, expected_sections=1):
    """Return a sanitized diagnosis; never assert saved section creation.

    ``expected_sections`` records the intended scope only: FSM object totals
    are not section counts, so the separate saved-state comparator must verify
    every expected section. Callers must supply the log from the same request.
    """
    if type(expected_sections) is not int or expected_sections < 1:
        raise ValueError("expected_sections must be a positive integer.")
    if not isinstance(aggregate_status, str):
        raise ValueError("aggregate_status must be a string.")
    if log_text is not None and not isinstance(log_text, str):
        raise ValueError("log_text must be a string or None.")
    aggregate = _state(aggregate_status)
    result = {
        "schema_version": 1, "status": "unverified", "import_succeeded": False,
        "creation_succeeded": None, "section_creation_verified": False,
        "saved_state_verified": False, "expected_sections": expected_sections,
        "aggregate_status": aggregate, "log_request_status": "unknown",
        "terminal": False, "counts": {}, "diagnostic_flags": [],
        "count_scope": "business_objects; detail_rows_* are separately reported row totals",
        "record_actions": {"created": None, "updated": None, "unchanged": None, "duplicate_ignored": None},
        "record_actions_status": "not_reported_by_supported_log_format",
        "record_actions_next_step": "Inspect same-request native results reports for explicit row actions; already-processed business objects are not ignored duplicate rows.",
        "fusion_calls": 0, "writes_performed": False, "retry_authorized": False,
    }

    def finish(status, message):
        result["status"] = status
        result["import_succeeded"] = status == "import_succeeded"
        if status == "failed":
            result["creation_succeeded"] = False
        result["message"] = message
        return result

    if not log_text or not log_text.strip():
        result["diagnostic_flags"].append("process_log_unavailable")
        if aggregate == "pending":
            return finish("pending", "Submission is still active; check the same request again.")
        if aggregate == "failed":
            result["terminal"] = True
            return finish("failed", "Aggregate status reports failure; retrieve the same request's detailed log before any retry.")
        return finish("unverified", "Detailed process-log evidence is unavailable; aggregate success does not verify the import.")
    if len(log_text.encode("utf-8")) > MAX_LOG_BYTES:
        result["diagnostic_flags"].append("process_log_size_limit")
        return finish("unverified", "Process log exceeds the local inspection size limit.")

    # Only top-level request records establish completion, not inner detail rows.
    requests = re.findall(r"^Request ID:\s*([^\r\n.]+)\.\s*Status:\s*([^\r\n.]+)\.",
                          log_text, flags=re.MULTILINE | re.IGNORECASE)
    log_state = _state(requests[-1][1]) if requests else "unknown"
    result["log_request_status"] = log_state
    final_terminal = log_state in {"succeeded", "warnings", "failed"}
    result["terminal"] = final_terminal
    flags = result["diagnostic_flags"]
    if len({request[0].strip() for request in requests}) > 1:
        flags.append("multiple_request_logs")
    if not requests:
        flags.append("final_request_status_missing")
    elif log_state == "unknown":
        flags.append("final_request_status_unrecognized")

    counts = result["counts"]
    for key, label in TOTAL_LABELS.items():
        values = re.findall(r"^Total Objects " + label + r":\s*([0-9]+)\s*$",
                            log_text, flags=re.MULTILINE | re.IGNORECASE)
        if len(values) == 1:
            counts[key] = int(values[0])
        elif len(values) > 1:
            flags.append("duplicate_object_totals")
    if any(key not in counts for key in ("processed", "succeeded", "failed")):
        flags.append("object_totals_incomplete")
    if ("processed" in counts
            and counts.get("succeeded", 0) + counts.get("failed", 0) > counts["processed"]):
        flags.append("object_totals_inconsistent")

    missing_parent = bool(re.search(r"\bparent row is missing in file\b", log_text, re.IGNORECASE))
    missing_owner = bool(re.search(r"\bparent row is missing in file\s+HRT_PROFILE_TYPES_B\.csv\b",
                                   log_text, re.IGNORECASE))
    skipped = bool(re.search(r"\brows?\s+(?:will be|was|were|is|are|has been|have been)\s+skipped\b",
                             log_text, re.IGNORECASE))
    skipped = skipped or bool(re.search(r"\bskipped rows?\s*:\s*[1-9][0-9]*\b", log_text, re.IGNORECASE))
    if missing_parent:
        flags.append("missing_parent_row")
    if missing_owner:
        flags.append("missing_profile_type_parent")
    if skipped:
        flags.append("required_rows_skipped")

    detail_rows = re.findall(
        r"^\s*Detail Object:[^\r\n]*?Status Details:\s*A total of ([0-9]+) rows were processed\.\s*"
        r"([0-9]+) rows of them failed and ([0-9]+) rows completed with warnings\.",
        log_text, flags=re.MULTILINE | re.IGNORECASE)
    if detail_rows:
        counts["detail_rows_processed"] = sum(int(row[0]) for row in detail_rows)
        counts["detail_rows_failed"] = sum(int(row[1]) for row in detail_rows)
        counts["detail_rows_warnings"] = sum(int(row[2]) for row in detail_rows)
    object_records = re.findall(
        r"^\s*(?:Business object|Detail Object):[^\r\n]*?\.\s*Status:\s*([^\r\n.]+)\."
        r"(?:\s*Status details:\s*([^\r\n]*))?",
        log_text, flags=re.MULTILINE | re.IGNORECASE)
    inner_failed = any(_state(status) == "failed" for status, _ in object_records)
    warning_records = [details for status, details in object_records if _state(status) == "warnings"]
    benign_warning = re.compile(
        r"^This object was already processed\.\s*The import or export details were listed under the "
        r"[^\r\n]+ business object\.\s*$", re.IGNORECASE)
    unknown_warnings = any(not benign_warning.fullmatch(details) for details in warning_records)
    unknown_warnings = unknown_warnings or bool(counts.get("detail_rows_warnings", 0))
    if (counts.get("warnings", 0) or log_state == "warnings") and not warning_records:
        unknown_warnings = True
    if unknown_warnings:
        flags.append("unresolved_warning_details")

    hard_failure = (missing_parent or skipped or inner_failed or counts.get("failed", 0) > 0
                    or counts.get("detail_rows_failed", 0) > 0 or log_state == "failed"
                    or aggregate == "failed")
    if log_state == "pending" or (not final_terminal and aggregate == "pending"):
        return finish("pending", "Submission is still active; retain these diagnostics and check the same request again.")
    if hard_failure:
        status = "partial_failure" if counts.get("succeeded", 0) > 0 else "failed"
        return finish(status, "Import evidence contains failures or skipped required rows; do not claim creation or resubmit automatically.")
    if final_terminal and counts.get("processed") == 0:
        flags.append("zero_processed_objects")
        return finish("failed", "The completed import processed zero objects; the requested section creation was not demonstrated.")
    if (not final_terminal or aggregate == "unknown" or flags
            or any(_state(status) in {"unknown", "pending"} for status, _ in object_records)
            or not counts.get("processed", 0) or not counts.get("succeeded", 0)
            or counts.get("external_loading", 0)):
        return finish("unverified", "The detailed import evidence is incomplete or inconclusive; verify it before claiming success.")
    return finish("import_succeeded", "The detailed log supports successful import processing; verify the saved section settings separately.")


def _positive_int(value):
    try:
        number = int(value)
    except ValueError:
        raise argparse.ArgumentTypeError("Expected a positive integer.") from None
    if number < 1:
        raise argparse.ArgumentTypeError("Expected a positive integer.")
    return number


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--process-log", type=Path, help="Downloaded log for the same submission; local read only.")
    parser.add_argument("--aggregate-status", required=True, help="Aggregate loader status; never sufficient for success.")
    parser.add_argument("--expected-sections", type=_positive_int, default=1,
                        help="Intended section count (default 1); not inferred from object totals.")
    args = parser.parse_args(argv)
    log_text = None
    read_failure = False
    if args.process_log is not None:
        try:
            if not args.process_log.is_file() or args.process_log.stat().st_size > MAX_LOG_BYTES:
                raise ValueError("Unsupported process log.")
            with args.process_log.open("rb") as stream:
                raw = stream.read(MAX_LOG_BYTES + 1)
            if len(raw) > MAX_LOG_BYTES:
                raise ValueError("Process log exceeds the size limit.")
            log_text = raw.decode("utf-8-sig")
        except (OSError, ValueError, UnicodeError):
            read_failure = True
    result = inspect_outcome(log_text, args.aggregate_status, args.expected_sections)
    if read_failure:
        result["diagnostic_flags"].append("process_log_unreadable")
    print(json.dumps(result, indent=2, sort_keys=True))
    return EXIT_CODES[result["status"]]


if __name__ == "__main__":
    sys.exit(main())
