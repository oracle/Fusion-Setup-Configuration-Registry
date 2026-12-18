"""Build the Daily Rates source ZIP from target-resolved inputs and exact-date evidence."""
import argparse
import csv
import hashlib
import io
import json
import os
import sys
import zipfile
from decimal import Decimal
from pathlib import Path

from project_exports import export_directory, publish
from daily_rates import MEMBER, currency_windows, package, prepare, resolve_selectors


def unique_fields(pairs):
    """Preserve a usable baseline identity when another field is ambiguous."""
    record = {}
    duplicates = set()
    for name, value in pairs:
        if name in record:
            duplicates.add(name)
        record[name] = value
    if duplicates:
        error = {"error": "Duplicate JSON field: " + ", ".join(sorted(duplicates))}
        if "key" in record and "key" not in duplicates:
            error["key"] = record["key"]
        return error
    return record


def build(request, output, project_id=None):
    with export_directory(project_id, output) as (destination, directory):
        return build_in_directory(request, destination, directory)


def build_in_directory(request, output, directory):
    if os.path.lexists(output):
        raise FileExistsError(f"Output already exists: {output}")
    if not isinstance(request, dict) or set(request) != {"inputs", "baseline", "references"}:
        raise ValueError("Supply inputs, baseline and current target references")
    inputs, evidence = request["inputs"], request["baseline"]
    if not isinstance(inputs, list):
        raise ValueError("inputs must be an array of resolved rate records")
    if not isinstance(evidence, list):
        raise ValueError("baseline must be an array of exact-date lookup records")
    inputs = resolve_selectors(inputs, request["references"])
    windows = currency_windows(request["references"]["currencies"])
    baseline = {}
    controls = {}
    unavailable = set()
    for row in evidence:
        if not isinstance(row, dict):
            raise ValueError("Every baseline record requires a directional key")
        key = row.get("key")
        if not isinstance(key, list) or len(key) != 4 or not all(isinstance(k, str) for k in key):
            raise ValueError("Every baseline key requires four text values")
        key = tuple(key)
        if (key in baseline or key in unavailable
                or set(row) not in ({"key", "stored"}, {"key", "stored", "controls"})):
            unavailable.add(key)
            continue
        stored = row["stored"]
        if stored is not None and (not isinstance(stored, dict) or "rate" not in stored
                                   or set(stored) - {"rate", "flex"}):
            unavailable.add(key)
            continue
        baseline[key] = stored
        controls[key] = row.get("controls")
    for key in unavailable:
        baseline.pop(key, None)
    outcomes = prepare(inputs, baseline, windows=windows, controls=controls)
    content = package(outcomes)
    report = {"outcomes": [{k: v for k, v in row.items() if k != "cells"} for row in outcomes],
              "package": None}
    if content is None:
        return report
    expected = [list(row["cells"]) for row in outcomes if row["status"] in ("create", "update")]
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        if archive.namelist() != [MEMBER]:
            raise ValueError("Unexpected native ZIP member list")
        body = archive.read(MEMBER)
    with io.StringIO(body.decode("utf-8"), newline="") as source:
        rows = list(csv.reader(source, strict=True))
    if rows != expected or any(len(row) != 33 for row in rows):
        raise ValueError("Native CSV differs from the prepared daily rate records")
    digest = hashlib.sha256(content).hexdigest()
    publish(output, directory, content)
    report["package"] = {"path": str(output), "member": MEMBER, "rows": len(rows),
                         "columns": 33, "zip_sha256": digest,
                         "csv_sha256": hashlib.sha256(body).hexdigest()}
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-id", help="active Run Book project ID (defaults to FDOS_PROJECT_ID or the sole project)")
    parser.add_argument("--output-zip", type=Path, required=True,
                        help="new source ZIP in the active project's exports directory")
    args = parser.parse_args()
    try:
        request = json.load(sys.stdin, parse_float=Decimal, object_pairs_hook=unique_fields)
        print(json.dumps(build(request, args.output_zip, args.project_id), default=str))
    except (ValueError, OSError, zipfile.BadZipFile) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
