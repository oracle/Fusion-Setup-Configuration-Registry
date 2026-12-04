#!/usr/bin/env python3
"""Validate one explicitly approved repeat experiment; never connect or submit.

This extends qualification, not production scope. Original create evidence and
fresh task exports remain mandatory. Core owns terminal status and approval.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import xml.etree.ElementTree as ET

from validate_qualification import (
    DOCUMENT, ENTRY, METADATA, SOURCE, TASK, TRANSLATIONS, WAIVERS,
    QualificationError, hierarchy, protocol_loads, read_package, require,
    sha256, verify_readback,
)

EVIDENCE = {"protocol", "template", "baseline", "candidate", "readback"}
REPEAT_WAIVERS = (WAIVERS - {"native_create_matching"}) | {"native_repeat_matching"}


def release(files):
    root = ET.fromstring(files[METADATA].decode("utf-8-sig"))
    values = [(e.text or "").strip() for e in root.iter()
              if e.tag.split("}")[-1] == "ProcessRelease"]
    require(len(values) == 1 and bool(values[0]), "Missing or ambiguous target release.")
    return values[0]


def validate_repeat(protocol, template, baseline, candidate, create_evidence):
    require(isinstance(protocol, dict) and protocol.get("schema_version") == "1.0" and
            protocol.get("mode") == "native_repeat_qualification" and
            protocol.get("task_code") == TASK, "Wrong repeat qualification protocol or task.")
    require(isinstance(create_evidence, dict) and set(create_evidence) == EVIDENCE,
            "Require all five original create evidence artifacts.")
    hashes = protocol.get("prior_create_sha256")
    require(isinstance(hashes, dict) and set(hashes) == EVIDENCE and
            all(hashes[k] == sha256(v) for k, v in create_evidence.items()),
            "Original create evidence changed or has missing hashes.")
    original = protocol_loads(create_evidence["protocol"])
    verified = verify_readback(original, *[create_evidence[k] for k in
                                         ("template", "baseline", "candidate", "readback")])
    for field in ("environment", "environment_class", "fixture_id", "document_start_date",
                  "cleanup_policy", "automatic_retry", "automatic_polling"):
        require(field in protocol and type(protocol[field]) is type(original[field]) and
                protocol[field] == original[field], "Repeat changes the qualified context: " + field)
    requests = protocol.get("waiver_requests")
    require(isinstance(requests, list) and all(isinstance(w, dict) and
            isinstance(w.get("contract"), str) and isinstance(w.get("reason"), str) and
            w["reason"].strip() for w in requests), "Repeat waiver requests require explicit reasons.")
    require(len(requests) == len(REPEAT_WAIVERS) and
            {w["contract"] for w in requests} == REPEAT_WAIVERS,
            "Require the six repeat-specific experimental waiver requests.")
    artifacts = {"template": template, "baseline": baseline, "candidate": candidate}
    hashes = protocol.get("artifact_sha256")
    require(isinstance(hashes, dict) and set(hashes) == set(artifacts) and
            all(hashes[k] == sha256(v) for k, v in artifacts.items()),
            "Repeat artifacts changed or have missing hashes.")
    environment = verified["environment"]
    tf, tt = read_package(template, environment)
    bf, bt = read_package(baseline, environment)
    cf, ct = read_package(candidate, environment)
    old_files, old = read_package(create_evidence["candidate"], environment)
    hierarchy(bt)
    hierarchy(ct)
    require(all(not rows for _, rows in tt.values()), "Fresh template contains setup rows.")
    require(cf[METADATA] == tf[METADATA], "Repeat must preserve fresh template metadata.")
    require(release(tf) == release(bf) == release(old_files),
            "Repeat target release differs from the qualified create.")
    require(all(tt[n][0] == bt[n][0] == ct[n][0] == old[n][0] for n in tt),
            "Repeat schema differs from the qualified create.")
    require(all(ct[n][1] == old[n][1] for n in ct),
            "Repeat must contain exactly the original create values; no edits or extra rows.")
    fixture = verified["fixture_id"]
    for name in (SOURCE, DOCUMENT, ENTRY):
        owner = "UserTransactionSource" if name == SOURCE else "PJF_TXN_SOURCE.UserTransactionSource"
        rows = [row for row in bt[name][1] if row[owner] == fixture]
        require(rows == old[name][1], "Current fixture is missing, changed or expanded: " + name)
    for name, columns in (
        (SOURCE, ("UserTransactionSource",)),
        (DOCUMENT, ("PJF_TXN_SOURCE.UserTransactionSource", "DocumentName")),
        (ENTRY, ("PJF_TXN_SOURCE.UserTransactionSource", "PJF_TXN_DOC.DocumentName", "DocEntryName")),
    ):
        normalize = lambda row: tuple(row[c].strip().casefold() for c in columns)
        key = normalize(old[name][1][0])
        require(sum(normalize(row) == key for row in bt[name][1]) == 1,
                "Repeat identity has a possible normalized collision: " + name)
    # Original translations must still be intact. Other independently created
    # baseline setup may exist; it is protected by the full post-test comparison.
    _, prior = read_package(create_evidence["readback"], environment)
    for name in TRANSLATIONS:
        rows = [row for row in bt[name][1] if row["PJF_TXN_SOURCE.UserTransactionSource"] == fixture]
        expected = [row for row in prior[name][1] if row["PJF_TXN_SOURCE.UserTransactionSource"] == fixture]
        require(sorted_rows(bt[name][0], rows) == sorted_rows(prior[name][0], expected),
                "Current fixture translations differ from verified create: " + name)
    return {"status": "eligible_for_repeat_waiver_review", "task_code": TASK,
            "environment": environment, "fixture_id": fixture, "artifact_sha256": hashes,
            "waivers_approved": False, "load_approved": False, "production_ready": False,
            "remaining_gates": ["Independent current target, freshness, privilege and Run Book checks",
                                "Separate user acceptance of the repeat-specific exceptions",
                                "Core captured-source rule evaluation and fresh exact-package approval"],
            "risks": ["Importer may reject, update, duplicate or partially process existing setup",
                      "No automatic retry, cleanup or rollback; reconcile the original request"]}


def sorted_rows(headers, rows):
    return sorted(tuple(row[h] for h in headers) for row in rows)


def verify_repeat(protocol, template, baseline, candidate, create_evidence, readback):
    result = validate_repeat(protocol, template, baseline, candidate, create_evidence)
    bf, before = read_package(baseline, result["environment"])
    af, after = read_package(readback, result["environment"])
    hierarchy(after)
    require(release(bf) == release(af), "Repeat readback target release changed.")
    for name in before:
        headers, rows = before[name]
        require(headers == after[name][0], "Repeat readback headers changed: " + name)
        require(sorted_rows(headers, rows) == sorted_rows(headers, after[name][1]),
                "Repeat changed, added or removed setup: " + name)
    return {"status": "verified_repeat_unchanged_readback", "task_code": TASK,
            "environment": result["environment"], "fixture_id": result["fixture_id"],
            "all_six_members_unchanged": True, "production_ready": False,
            "terminal_import_status": "Must be verified independently through Core Data Loader",
            "interpretation": "Unchanged state alone cannot distinguish accepted repeat from rejection",
            "not_established": ["Case normalization or changed-value upsert", "Omitted/null or clearing",
                                "Other business areas or processing combinations", "Failure atomicity or safe replay"]}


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
            path = Path(path).resolve(strict=True)
            require(root in path.parents and path.is_file(), "Artifacts must remain in the selected project.")
            require(path.stat().st_size <= 70_000_000, "Qualification artifact exceeds size bound.")
            return path.read_bytes()

        protocol = protocol_loads(read(args.protocol))
        require(isinstance(protocol, dict), "Repeat protocol must be a JSON object.")
        refs = protocol.get("create_evidence")
        require(isinstance(refs, dict) and set(refs) == EVIDENCE and
                all(isinstance(v, str) and v and not Path(v).is_absolute() and
                    ".." not in Path(v).parts for v in refs.values()),
                "Require project-relative create evidence paths without traversal.")
        evidence = {k: read(root / v) for k, v in refs.items()}
        data = [read(getattr(args, k)) for k in ("template", "baseline", "candidate")]
        result = (verify_repeat(protocol, *data, evidence, read(args.readback)) if args.readback else
                  validate_repeat(protocol, *data, evidence))
        print(json.dumps(result, indent=2))
        return 0
    except (OSError, ValueError, StopIteration, TypeError) as exc:
        print(json.dumps({"status": "blocked", "failure_class": "input_validation",
                          "message": str(exc), "load_approved": False}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
