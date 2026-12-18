#!/usr/bin/env python3
"""Compare successful assignment and option exports after an FSM import."""

import argparse
from collections import Counter
import io
import json
from pathlib import Path
import zipfile

from prepare_assignments import CSV, GROUPS, OPTIONS, TASK, rows, source_export


OPTIONS_CSV = "PJF_PROJECT_UNIT.csv"


def export_tables(path, task, required_columns):
    data = path.read_bytes()
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        names = [name for name in archive.namelist() if name.endswith(".csv")]
    if not required_columns.keys() <= set(names):
        raise ValueError(f"{task} export is missing a required CSV")
    members = source_export(data, names, task)
    return {name: rows(members[name], required_columns.get(name, ())) for name in names}


def comparable(table):
    header, records = table
    return frozenset(header), Counter(tuple(sorted(row.items())) for row in records)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("before-assignments", "after-assignments", "before-options", "after-options"):
        parser.add_argument(f"--{name}", type=Path, required=True)
    for name in ("unit", "definition-set", "transaction-types-set"):
        parser.add_argument(f"--{name}", required=True)
    args = parser.parse_args()
    expected = {
        "PJF_DEFINITION": args.definition_set,
        "PJF_TRANSACTION_TYPES": args.transaction_types_set,
    }
    result = {"status": "VERIFICATION_INCOMPLETE", "expected": expected, "issues": []}
    try:
        if not all(value.strip() for value in (args.unit, *expected.values())):
            raise ValueError("Unit name and both expected Set Codes are required")
        columns = {CSV: ("Name", "ReferenceGroupName", "SetCode")}
        before = export_tables(args.before_assignments, TASK, columns)
        after = export_tables(args.after_assignments, TASK, columns)
        actual = {group: [] for group in GROUPS}

        def targeted(row):
            return row["Name"] == args.unit and row["ReferenceGroupName"] in GROUPS

        for row in after[CSV][1]:
            if targeted(row):
                actual[row["ReferenceGroupName"]].append(row["SetCode"])
        result["actual"] = actual
        mismatches = [group for group, code in expected.items() if actual[group] != [code]]
        if mismatches:
            result["issues"].append("Missing, duplicate or unexpected assignment for " + ", ".join(mismatches))

        for tables in (before, after):
            header, records = tables[CSV]
            tables[CSV] = header, [row for row in records if not targeted(row)]
        if {name: comparable(table) for name, table in before.items()} != {
            name: comparable(table) for name, table in after.items()
        }:
            result["issues"].append("Non-target assignment data changed")

        columns = {OPTIONS_CSV: ("Name", "SetCode")}
        before_options = export_tables(args.before_options, OPTIONS, columns)
        after_options = export_tables(args.after_options, OPTIONS, columns)
        if any(sum(row["Name"] == args.unit for row in tables[OPTIONS_CSV][1]) > 1
               for tables in (before_options, after_options)):
            result["issues"].append("Owning project-unit option row is ambiguous")
        if {name: comparable(table) for name, table in before_options.items()} != {
            name: comparable(table) for name, table in after_options.items()
        }:
            result["issues"].append("Project-unit options or default changed")
    except (OSError, ValueError, RuntimeError, zipfile.BadZipFile) as exc:
        result["issues"].append(str(exc))
    if not result["issues"]:
        result["status"] = "EXPORTS_VERIFIED"
    print(json.dumps(result))
    return int(bool(result["issues"]))


if __name__ == "__main__":
    raise SystemExit(main())
