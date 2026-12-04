#!/usr/bin/env python3
"""Bound one minimum-input experiment; never connect, approve or submit.

Blank optional cells are experimental inputs, not asserted Fusion defaults.
Caller owns target identity, freshness, privileges, exceptions and Core approval.
"""
from __future__ import annotations

import argparse
from datetime import datetime
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from validate_qualification import (
    DOCUMENT, ENTRY, METADATA, SOURCE, TASK, TRANSLATIONS, hierarchy,
    protocol_loads, read_package, require, sha256,
)

EXCEPTIONS = {
    "incomplete_registry", "native_create_matching", "optional_blank_defaults",
    "mandatory_input_contract", "native_partial_outcomes", "field_domain_bindings",
}
INPUT_PROFILES = {"all_optional_blank", "required_native_inputs_v1", "required_native_inputs_v2",
                  "required_native_inputs_v3", "required_native_inputs_v4", "required_native_inputs_v5"}
KEYS = {
    SOURCE: ("UserTransactionSource",),
    DOCUMENT: ("PJF_TXN_SOURCE.UserTransactionSource", "DocumentName"),
    ENTRY: ("PJF_TXN_SOURCE.UserTransactionSource", "PJF_TXN_DOC.DocumentName", "DocEntryName"),
    TRANSLATIONS[0]: ("PJF_TXN_SOURCE.UserTransactionSource", "Language"),
    TRANSLATIONS[1]: ("PJF_TXN_SOURCE.UserTransactionSource", "PJF_TXN_DOC.DocumentName", "Language"),
    TRANSLATIONS[2]: ("PJF_TXN_SOURCE.UserTransactionSource", "PJF_TXN_DOC.DocumentName",
                      "PJF_TXN_DOC_ENTRY.DocEntryName", "Language"),
}


def release(files):
    root = ET.fromstring(files[METADATA].decode("utf-8-sig"))
    values = [(e.text or "").strip() for e in root.iter()
              if e.tag.split("}")[-1] == "ProcessRelease"]
    require(len(values) == 1 and bool(values[0]), "Missing or ambiguous target release.")
    return values[0]


def minimum_rows(tables, fixture, start, profile="all_optional_blank"):
    """Retain all columns with only the chosen bounded profile's explicit inputs."""
    require(isinstance(profile, str) and profile in INPUT_PROFILES,
            "Unknown minimum-input profile.")
    rows = {name: dict.fromkeys(tables[name][0], "") for name in (SOURCE, DOCUMENT, ENTRY)}
    rows[SOURCE].update(UserTransactionSource=fixture, PredefinedFlag="N")
    rows[DOCUMENT].update({"PJF_TXN_SOURCE.UserTransactionSource": fixture,
                           "DocumentName": fixture + "_DOC", "StartDateActive": start,
                           "PredefinedFlag": "N"})
    rows[ENTRY].update({"PJF_TXN_SOURCE.UserTransactionSource": fixture,
                        "PJF_TXN_DOC.DocumentName": fixture + "_DOC",
                        "DocumentName": fixture + "_DOC", "DocEntryName": fixture + "_ENTRY",
                        "SystemLinkageFunction": "USG", "PredefinedFlag": "N"})
    if profile in {"required_native_inputs_v1", "required_native_inputs_v2", "required_native_inputs_v3",
                   "required_native_inputs_v4", "required_native_inputs_v5"}:
        rows[SOURCE]["BatchSize"] = "10000"
        rows[DOCUMENT]["CostedFlag"] = "N"
        rows[ENTRY].update(AllowAdjustmentsFlag="N", AllowReversalFlag="N", CcProcessFlag="N")
    if profile in {"required_native_inputs_v2", "required_native_inputs_v3", "required_native_inputs_v4",
                   "required_native_inputs_v5"}:
        rows[DOCUMENT]["ImportCostAccFlag"] = "N"
    if profile in {"required_native_inputs_v3", "required_native_inputs_v4", "required_native_inputs_v5"}:
        rows[DOCUMENT].update(AllowBurdenFlag="N", CostAccJournalFlag="N", PurgeableFlag="N",
                              AllowDuplicateRefFlag="N")
    if profile in {"required_native_inputs_v4", "required_native_inputs_v5"}:
        rows[DOCUMENT]["AdjustAccJournalFlag"] = "N"
    if profile == "required_native_inputs_v5":
        rows[DOCUMENT].update(AllowEmpOrgOverrideFlag="N", CommitmentFlag="N", RevalidateFlag="N",
                              ExpBatchApprovalFlag="N", AllowInactiveSuspAssgnFlag="N")
        rows[ENTRY]["ModifyInterfaceFlag"] = "N"
    return rows


def validate_minimum_input(protocol, template, baseline, candidate):
    require(isinstance(protocol, dict) and protocol.get("schema_version") == "1.0" and
            protocol.get("mode") == "native_minimum_input_qualification" and
            protocol.get("task_code") == TASK, "Wrong minimum-input protocol or task.")
    profile = protocol.get("input_profile", "all_optional_blank")
    require(isinstance(profile, str) and profile in INPUT_PROFILES,
            "Unknown minimum-input profile.")
    environment, fixture = protocol.get("environment", ""), protocol.get("fixture_id", "")
    require(isinstance(environment, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,80}", environment),
            "Explicit target environment is required.")
    require(protocol.get("environment_class") == "non-production",
            "Require independently confirmed non-production target.")
    require(isinstance(fixture, str) and re.fullmatch(r"FSCR_TXNS_MIN_\d{8}_[a-f0-9]{8}", fixture),
            "Require a fresh synthetic minimum-input identity.")
    require(protocol.get("cleanup_policy") == "retain" and
            protocol.get("automatic_retry") is False and protocol.get("automatic_polling") is False,
            "Require retention, no automatic retry and no automatic polling.")
    start = protocol.get("document_start_date", "")
    require(isinstance(start, str) and re.fullmatch(r"\d{4}/\d{2}/\d{2}", start),
            "Require explicit YYYY/MM/DD start date.")
    try:
        datetime.strptime(start, "%Y/%m/%d")
        datetime.strptime(fixture.split("_")[3], "%Y%m%d")
    except ValueError:
        require(False, "Invalid calendar date.")
    requests = protocol.get("exception_requests")
    require(isinstance(requests, list) and len(requests) == len(EXCEPTIONS) and
            all(isinstance(r, dict) and isinstance(r.get("contract"), str) and
                isinstance(r.get("reason"), str) and r["reason"].strip() for r in requests) and
            {r["contract"] for r in requests} == EXCEPTIONS,
            "Require exactly six minimum-input exception requests with reasons.")
    data = {"template": template, "baseline": baseline, "candidate": candidate}
    hashes = protocol.get("artifact_sha256")
    require(isinstance(hashes, dict) and set(hashes) == set(data) and
            all(hashes[k] == sha256(v) for k, v in data.items()),
            "Missing or changed immutable artifact hashes.")
    tf, tt = read_package(template, environment)
    bf, bt = read_package(baseline, environment)
    cf, ct = read_package(candidate, environment)
    require(all(not rows for _, rows in tt.values()), "Template contains setup rows.")
    require(cf[METADATA] == tf[METADATA], "Candidate must retain exact template metadata.")
    require(release(tf) == release(bf), "Template and baseline releases differ.")
    require(all(tt[n][0] == bt[n][0] == ct[n][0] for n in tt), "Native headers differ.")
    original = hierarchy(bt)
    hierarchy(ct)
    require(all(not ct[n][1] for n in TRANSLATIONS), "No authored translations are permitted.")
    expected = minimum_rows(tt, fixture, start, profile)
    for name, row in expected.items():
        require(ct[name][1] == [row], "Require exact one minimum-input row matching the selected profile: " + name)
        key = tuple(row[k] for k in KEYS[name])
        normalize = lambda values: tuple(v.strip().casefold() for v in values)
        require(normalize(key) not in {normalize(k) for k in original[name]},
                "Synthetic name collides with baseline setup: " + name)
    return {"status": "eligible_for_exception_review", "task_code": TASK,
            "environment": environment, "fixture_id": fixture, "artifact_sha256": hashes,
            "input_profile": profile,
            "exceptions_approved": False, "load_approved": False, "production_ready": False,
            "remaining_gates": ["Independent target identity, non-production, freshness and privilege checks",
                                "Explicit acceptance of the exact six experiment-only exceptions",
                                "Core retained-session validation and exact-package approval"],
            "risks": ["Fusion may reject, default or partially persist blank settings",
                      "No automatic cleanup, retry, polling or rollback"]}


def verify_minimum_input(protocol, template, baseline, candidate, readback):
    result = validate_minimum_input(protocol, template, baseline, candidate)
    env, fixture = result["environment"], result["fixture_id"]
    bf, before = read_package(baseline, env)
    af, after = read_package(readback, env)
    _, intended = read_package(candidate, env)
    hierarchy(after)
    require(release(bf) == release(af), "Readback target release changed.")
    new_rows = {}
    for name, columns in KEYS.items():
        require(before[name][0] == after[name][0], "Readback headers changed: " + name)
        def index(rows):
            keys = [tuple(r[c] for c in columns) for r in rows]
            require(len(keys) == len(set(keys)) and all(all(k) for k in keys),
                    "Readback contains duplicate or empty keys: " + name)
            return dict(zip(keys, rows))
        old, current = index(before[name][1]), index(after[name][1])
        require(all(k in current and current[k] == r for k, r in old.items()),
                "Pre-existing setup changed or is missing: " + name)
        additions = [r for k, r in current.items() if k not in old]
        owner = "UserTransactionSource" if name == SOURCE else "PJF_TXN_SOURCE.UserTransactionSource"
        require(all(r[owner] == fixture for r in additions),
                "Readback additions outside fixture: " + name)
        if name in (SOURCE, DOCUMENT, ENTRY):
            require(len(additions) == 1, "Require exactly one new base row: " + name)
            row, supplied = additions[0], intended[name][1][0]
            require(all(row[k] == v for k, v in supplied.items() if v),
                    "Explicit identity, date, state or class changed: " + name)
            # Every formerly blank field is an observation. Generated values
            # neither authorize authored DFF/extensions nor establish defaults.
            new_rows[name] = row
        else:
            require(bool(additions), "Missing derived translations: " + name)
            new_rows[name] = additions
    derived = {}
    for name, base in zip(TRANSLATIONS, (SOURCE, DOCUMENT, ENTRY)):
        rows, base_row = new_rows[name], new_rows[base]
        for row in rows:
            for field in row:
                if field in {"Description", "UserTransactionSource", "DocumentName", "DocEntryName"}:
                    require(row[field] == base_row[field], "Derived translation differs from actual base: " + name)
        derived[name] = {"rows": len(rows), "languages": sorted({r["Language"] for r in rows}),
                         "source_languages": sorted({r["SourceLang"] for r in rows})}
    observations = {name: {k: {"submitted": "", "observed": new_rows[name][k]}
                           for k, v in intended[name][1][0].items() if not v}
                    for name in (SOURCE, DOCUMENT, ENTRY)}
    return {"status": "verified_minimum_input_readback", "task_code": TASK,
            "environment": env, "fixture_id": fixture, "blank_field_observations": observations,
            "input_profile": result["input_profile"],
            "preexisting_rows_changed_or_missing": 0, "unexpected_additions": 0,
            "derived_translations": derived, "production_ready": False, "load_approved": False,
            "terminal_import_status": "Must be verified independently through Core Data Loader",
            "interpretation": "Observed blank-input outcomes for this exact create only; not universal defaults",
            "not_established": ["Omitted headers, explicit nulls, update or clearing",
                                "Other classes, accounting choices or business combinations",
                                "Failure atomicity, safe retry or cross-release applicability"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True)
    for name in ("protocol", "template", "baseline", "candidate"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--readback", type=Path)
    args = parser.parse_args()
    try:
        repo = next(p for p in Path(__file__).resolve().parents if (p / "schemas").is_dir())
        root = args.project_root.resolve(strict=True)
        require(root.parent == repo / "project" and root.name != "_template" and
                (root / "state/project-state.json").is_file(), "Select an initialized project.")
        def read(path):
            path = path.resolve(strict=True)
            require(root in path.parents and path.is_file(), "Artifacts must stay in selected project.")
            require(path.stat().st_size <= 70_000_000, "Qualification artifact exceeds size bound.")
            return path.read_bytes()
        protocol = protocol_loads(read(args.protocol))
        data = [read(getattr(args, k)) for k in ("template", "baseline", "candidate")]
        result = (verify_minimum_input(protocol, *data, read(args.readback)) if args.readback else
                  validate_minimum_input(protocol, *data))
        print(json.dumps(result, indent=2))
        return 0
    except (OSError, ValueError, StopIteration, TypeError) as exc:
        print(json.dumps({"status": "blocked", "failure_class": "input_validation",
                          "message": str(exc), "load_approved": False}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
