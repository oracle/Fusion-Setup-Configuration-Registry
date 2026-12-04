#!/usr/bin/env python3
"""Validate PPP CSV date pairs and structural parent context, offline only.

This supplements the ordinary adapter's candidate validation. It neither creates
packages nor grants execution authority. The report applies only to the exact
archive SHA supplied by the caller.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import importlib.util
import sys
from datetime import date, datetime
from pathlib import Path

# Load only the pinned sibling by exact file path. Import discovery may exclude
# script directories (safe-path/isolated runtimes); never widen sys.path.
_ADAPTER_NAME = "ppp_candidate_context_adapter"
_ADAPTER_PATH = Path(__file__).resolve().with_name("fsm_task_adapter.py")
_SPEC = importlib.util.spec_from_file_location(_ADAPTER_NAME, _ADAPTER_PATH)
if _SPEC is None or _SPEC.loader is None:
    raise RuntimeError("Cannot load the pinned task adapter")
adapter = importlib.util.module_from_spec(_SPEC)
sys.modules[_ADAPTER_NAME] = adapter
_SPEC.loader.exec_module(adapter)

ROOT = "ORA_IBY_PAYMENT_PROCESS_PROFILE"
ACCOUNT = "ORA_ACCOUNT_PAYMENT_PROFILE"
ROOT_LINK = ROOT + ".SystemProfileCode"
SINGLE_ROW_CHILDREN = (
    "IBY_PAYMENT_CREATION_RULE",
    "IBY_PAYMENT_INSTRUCTION_CREATION_RULE",
    "ORA_PAYMENT_GROUPING_RULE",
    "ORA_PAYMENT_PROCESS_REMIT_ADVICE",
)
SENTINEL = date(4712, 12, 31)


def calendar(value: str) -> date:
    """Compare supported CSV calendar representations; do not rewrite bytes."""
    for pattern in ("%Y-%m-%d", "%Y/%m/%d", "%m/%d/%Y"):
        try:
            parsed = datetime.strptime(value, pattern).date()
            if parsed.strftime(pattern) == value:
                return parsed
        except ValueError:
            pass
    raise ValueError("Expected a date-only ISO or source CSV date representation")


def validate(archive: Path, expected_sha256: str, baseline: Path, baseline_sha256: str) -> dict:
    actual_sha = hashlib.sha256(archive.read_bytes()).hexdigest()
    report = {"schemaVersion": "ppp-candidate-context-v1", "status": "BLOCKED",
              "candidateSha256": actual_sha, "expectedSha256": expected_sha256,
              "scope": "strict-package/date-pairs/structural-parent-context/adf-string-precision",
              "baselineSha256": hashlib.sha256(baseline.read_bytes()).hexdigest(),
              "issues": [], "rowCounts": {}}
    issues = report["issues"]
    precision_path = Path(__file__).resolve().parents[1] / "ora-resource/ora_string_precision.json"
    precision_bytes = precision_path.read_bytes()
    precision = json.loads(precision_bytes)
    if (precision.get("schemaVersion") != "fscr-ppp-adf-string-precision-v1"
            or precision.get("lengthUnit") != "utf16-code-units"):
        raise ValueError("Invalid source-backed ADF string-precision contract")
    report["precisionContractSha256"] = hashlib.sha256(precision_bytes).hexdigest()
    if actual_sha != expected_sha256 or len(expected_sha256) != 64:
        issues.append({"code": "CANDIDATE_HASH_MISMATCH"})
        return report
    if report["baselineSha256"] != baseline_sha256 or len(baseline_sha256) != 64:
        issues.append({"code": "BASELINE_HASH_MISMATCH"})
        return report
    contract = adapter._load_contract(adapter._default_contract_path())
    package = adapter._read_package(archive, contract)
    original = adapter._read_package(baseline, contract)
    known_entities = {e["name"]: e for e in contract["package"]["entities"]}
    if set(precision["entities"]) != set(known_entities):
        raise ValueError("Precision contract entity ownership mismatch")
    for name, limits in precision["entities"].items():
        if not isinstance(limits, dict):
            raise ValueError("Invalid precision field map")
        for field, limit in limits.items():
            if (field not in known_entities[name]["headers"] or not isinstance(limit, dict)
                    or type(limit.get("maxUnits")) is not int or limit["maxUnits"] <= 0
                    or not limit.get("sourceIds")
                    or any(s not in precision["sources"] for s in limit["sourceIds"])):
                raise ValueError("Unqualified precision field contract")
    root_codes = {r["SystemProfileCode"] for p in (original, package) for r in p.rows[ROOT]}
    # FSM emits accessor wrappers from the package metadata. A header-only
    # single-row child produces an empty wrapper, which ADF passes to
    # ViewRowImpl.readXML as a null row element. A baseline row cannot fill an
    # absent candidate XML row. Keep this packet check separate from whether
    # the payment consumer permits a missing database row.
    for root_ordinal, root_row in enumerate(package.rows[ROOT], 1):
        for child in SINGLE_ROW_CHILDREN:
            matching = [r for r in package.rows[child]
                        if r.get("SystemProfileCode") == root_row["SystemProfileCode"]
                        and r.get(ROOT_LINK) == root_row["SystemProfileCode"]]
            if len(matching) != 1:
                issues.append({"code": "MISSING_SINGLE_ROW_CHILD_CONTEXT",
                               "entity": ROOT, "row": root_ordinal,
                               "field": child})
    account_keys = set()
    for p in (original, package):
        for row in p.rows[ACCOUNT]:
            account_keys.add((row["SystemProfileCode"], row["PaymentProfileName"],
                              calendar(row["StartDate"]), calendar(row["EndDate"])))
    for entity, rows in package.rows.items():
        report["rowCounts"][entity] = len(rows)
        for ordinal, row in enumerate(rows, 1):
            def issue(code: str, field: str) -> None:
                issues.append({"code": code, "entity": entity,
                               "row": ordinal, "field": field})

            for field, kind in known_entities[entity]["types"].items():
                if kind.lower() == "date" and row.get(field):
                    try:
                        calendar(row[field])
                    except ValueError:
                        issue("UNQUALIFIED_DATE_REPRESENTATION", field)

            for field, limit in precision["entities"][entity].items():
                units = len(row[field].encode("utf-16-le", errors="surrogatepass")) // 2
                if units > limit["maxUnits"]:
                    issue("ADF_STRING_PRECISION_EXCEEDED", field)

            if entity != ROOT:
                own_code = row.get("SystemProfileCode", row.get(ACCOUNT + ".SystemProfileCode", ""))
                if not row.get(ROOT_LINK) or row[ROOT_LINK] != own_code:
                    issue("INVALID_ROOT_PARENT_CONTEXT", ROOT_LINK)
                elif own_code not in root_codes:
                    issue("MISSING_ROOT_PARENT", ROOT_LINK)
            if (entity == ROOT and row.get("ProcessingType") == "PRINTED"
                    and row.get("SeededFlag") != "Y"
                    and row.get("MarkCompleteEvent") != "PRINTED"):
                issue("PRINTED_MARK_COMPLETE_EVENT_MISMATCH", "MarkCompleteEvent")
            if entity in (ROOT, ACCOUNT):
                try:
                    end = calendar(row.get("EndDate", ""))
                    display = row.get("EndDateDsp", "")
                    if end == SENTINEL:
                        if display:
                            issue("SENTINEL_DISPLAY_MUST_BE_BLANK", "EndDateDsp")
                    elif not display or calendar(display) != end:
                        issue("MISSING_OR_CONFLICTING_DATE_DISPLAY", "EndDateDsp")
                except ValueError:
                    issue("INVALID_END_DATE_PAIR", "EndDate/EndDateDsp")
            if entity == ACCOUNT + "_TRANSLATION":
                for field in ("PaymentProfileName", "StartDate", "EndDate"):
                    qualified = ACCOUNT + "." + field
                    if not row.get(qualified):
                        issue("MISSING_ACCOUNT_PARENT_CONTEXT", qualified)
                try:
                    key = (row[ACCOUNT + ".SystemProfileCode"], row[ACCOUNT + ".PaymentProfileName"],
                           calendar(row[ACCOUNT + ".StartDate"]), calendar(row[ACCOUNT + ".EndDate"]))
                    if key not in account_keys:
                        issue("MISMATCHED_ACCOUNT_PARENT_CONTEXT", ACCOUNT)
                except (KeyError, ValueError):
                    issue("INVALID_ACCOUNT_PARENT_CONTEXT", ACCOUNT)
    if not issues:
        report["status"] = "PASS"
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path, required=True)
    parser.add_argument("--expected-sha256", required=True)
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--baseline-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Output already exists; retain each candidate receipt separately")
    try:
        report = validate(args.archive, args.expected_sha256, args.baseline, args.baseline_sha256)
    except (OSError, ValueError) as exc:
        report = {"schemaVersion": "ppp-candidate-context-v1", "status": "BLOCKED",
                  "issues": [{"code": "INVALID_PACKAGE", "detail": str(exc)}]}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report))
    return 0 if report["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
