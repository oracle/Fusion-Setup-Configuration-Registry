"""Partition at most 50 requested CAP roots or people into existing 20-row routes.

Planning only. Each part needs its own current preparation, exact approval,
submission and verification. No part is automatically submitted or retried.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import cap_platform as platform_support
from pathlib import Path
import re
import sys

import cap_contributors
from cap_batch_update import BatchError

PER_LOAD = 20
MAX_REQUEST = 50


def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                     separators=(",", ":"), allow_nan=False).encode()).hexdigest()


def _chunks(values):
    return [values[i:i + PER_LOAD] for i in range(0, len(values), PER_LOAD)]


def plan_roots(rows):
    """Return positions and row IDs; preserve the original reviewed row order."""
    if not isinstance(rows, list) or not 1 <= len(rows) <= MAX_REQUEST:
        raise ValueError("Supply 1 to 50 root rows; no silent truncation")
    ids = []
    for row in rows:
        row_id = row.get("row_id") if isinstance(row, dict) else None
        if not isinstance(row_id, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,100}", row_id):
            raise ValueError("Every root needs a stable row ID")
        ids.append(row_id)
    if len(set(ids)) != len(ids):
        raise ValueError("Duplicate root row IDs require review")
    batches = [{"batch": n, "start": start, "end_exclusive": min(start + PER_LOAD, len(ids)),
                "row_ids": ids[start:start + PER_LOAD]}
               for n, start in enumerate(range(0, len(ids), PER_LOAD), 1)]
    return {"schema": "cap_capacity_plan_v1", "kind": "root_create",
            "requested_count": len(ids), "per_load_limit": PER_LOAD,
            "request_limit": MAX_REQUEST, "request_sha256": _digest(ids),
            "batches": batches, "next_batch": 1,
            "next_gate": "prepare and approve only batch 1; verify its load and every root before batch 2",
            "write_eligible": False}


def plan_contributors_csv(content):
    """Return private per-load person-number selectors and a redacted summary.

    The caller must keep this result in owner-only private storage. It is not
    suitable for project artifacts or stdout because chunks contain identifiers.
    """
    parsed = cap_contributors.parse_csv(content, "personNumber")
    if parsed["status"] != "syntax_valid" or not 1 <= parsed["unique_identifiers"] <= MAX_REQUEST:
        raise ValueError("Supply 1 to 50 valid unique person numbers in one CSV")
    groups = _chunks(parsed["identifiers"])
    private = [{"batch": n, "people": [{"kind": "person_number", "value": value}
                                     for value in group]}
               for n, group in enumerate(groups, 1)]
    summary = {**cap_contributors.summarize(parsed), "schema": "cap_capacity_plan_v1",
               "kind": "add_person", "per_load_limit": PER_LOAD,
               "request_limit": MAX_REQUEST, "batch_count": len(private),
               "batch_sizes": [len(group) for group in groups], "next_batch": 1,
               "next_gate": "prepare and approve only batch 1; verify criteria and membership before batch 2",
               "write_eligible": False}
    return private, summary


def write_private_contributor_plan(base_request, content, output_dir):
    """Create separate private preparation requests; perform no Fusion operation."""
    import cap_contributor_loader as loader
    import cap_direct_person as person

    if not isinstance(base_request, dict) or "people" in base_request:
        raise ValueError("Supply an existing-CAP read request without people")
    private, summary = plan_contributors_csv(content)
    for group in private:
        loader.request_rows({**base_request, "people": group["people"]})
    destination = person.private_path(output_dir)
    if (not destination.parent.is_dir() or not platform_support.owned(destination.parent, private=True) or destination.exists()):
        raise ValueError("Use a new directory beneath owner-only private storage")
    platform_support.mkdir_private(destination)
    for group in private:
        path = destination / ("batch-%02d-request.json" % group["batch"])
        descriptor = platform_support.open_file(path, os.O_WRONLY | os.O_CREAT | os.O_EXCL, private=True)
        with os.fdopen(descriptor, "w", encoding="utf-8") as stream:
            json.dump({**base_request, "people": group["people"]}, stream)
            stream.write("\n")
    return {**summary, "private_output": str(destination),
            "request_files": ["batch-%02d-request.json" % group["batch"] for group in private]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("roots", "contributors"))
    parser.add_argument("--request-file", type=Path)
    parser.add_argument("--csv-file", type=Path)
    parser.add_argument("--private-output", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.action == "roots":
            if any(v is not None for v in (args.request_file, args.csv_file, args.private_output)):
                raise ValueError("Root planner reads rows from stdin only")
            request = json.load(sys.stdin)
            result = plan_roots(request["rows"])
        else:
            import cap_direct_person as person
            if any(v is None for v in (args.request_file, args.csv_file, args.private_output)):
                raise ValueError("Private CAP request, person-number CSV and output directory required")
            request = json.loads(person.private_file(args.request_file).read_text())
            with person.private_file(args.csv_file).open("rb") as stream:
                csv_bytes = stream.read(1048577)
            result = write_private_contributor_plan(request, csv_bytes, args.private_output)
    except (ValueError, KeyError, OSError, TypeError, json.JSONDecodeError, BatchError):
        print(json.dumps({"status": "blocked", "write_eligible": False,
                          "next_step": "Review the selected CAP, private CSV, identifiers and capacity inputs; no upload occurred."}))
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
