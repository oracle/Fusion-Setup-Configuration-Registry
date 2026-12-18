#!/usr/bin/env python3
"""Create an empty JSON input scaffold using the exact exported CSV headers."""

from __future__ import annotations

import argparse
import csv
import io
import json
import sys
import zipfile
from pathlib import Path

TRANSACTION_TAX_ROOT = Path(__file__).resolve().parents[2]
if str(TRANSACTION_TAX_ROOT) not in sys.path:
    sys.path.insert(0, str(TRANSACTION_TAX_ROOT))
from path_containment import ensure_output_absent, read_bytes, validate_input_file, write_bytes_no_replace, validate_setup_archive, require_single_workspace

TASK_CODE = "ZX_MANAGE_TAX_REGIMES"
METADATA = "ASM_SETUP_CSV_METADATA.xml"
ROOT_CSV = "ZX_TAX_REGIME.csv"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--template", required=True, type=Path, help="Same-task FSM template ZIP under the active project or this task's noship test area")
    parser.add_argument("--output", required=True, type=Path, help="New JSON scaffold under project artifacts/exports/baselines/decisions/blueprints or this task's noship test area")
    args = parser.parse_args()
    require_single_workspace((args.template, args.output), "manage-tax-regimes")
    args.template = validate_input_file(args.template, "manage-tax-regimes", label="Template")
    ensure_output_absent(args.output, "manage-tax-regimes", label="scaffold output")
    if not args.template.is_file():
        raise ValueError(f"Template file not found: {args.template}")
    content = read_bytes(args.template, "manage-tax-regimes", label="Template")
    validate_setup_archive(content)
    with zipfile.ZipFile(io.BytesIO(content), "r") as archive:
        bad = archive.testzip()
        if bad:
            raise ValueError(f"Template ZIP integrity check failed at {bad!r}")
        names = archive.namelist()
        if names.count(METADATA) != 1 or f"<ObjectShortName>{TASK_CODE}</ObjectShortName>".encode() not in archive.read(METADATA):
            raise ValueError(f"Template metadata must identify exactly {TASK_CODE}")
        members = {}
        for name in names:
            if not name.endswith(".csv"):
                continue
            rows = csv.reader(io.StringIO(archive.read(name).decode("utf-8-sig"), newline=""), strict=True)
            headers = next(rows, None)
            if not headers or len(headers) != len(set(headers)):
                raise ValueError(f"Template CSV has missing or duplicate headers: {name}")
            members[name] = [{header: "" for header in headers}] if name == ROOT_CSV else []
        if ROOT_CSV not in members:
            raise ValueError(f"Template does not contain {ROOT_CSV}")
    scaffold = members
    encoded = (json.dumps(scaffold, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
    write_bytes_no_replace(args.output, encoded, "manage-tax-regimes", label="scaffold output")
    print(json.dumps({"status": "scaffold_created", "path": str(args.output.resolve()), "csv_members": len(members)}, indent=2))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, zipfile.BadZipFile, UnicodeDecodeError, csv.Error, ValueError, StopIteration) as exc:
        print(f"error: {exc}", file=sys.stderr)
        raise SystemExit(2)
