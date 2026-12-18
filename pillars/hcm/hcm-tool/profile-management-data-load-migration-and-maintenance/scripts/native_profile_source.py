#!/usr/bin/env python3
"""Check a Core-captured native source event; no disk reads or Fusion calls."""
from __future__ import annotations

import argparse
import csv
import io
import json
from pathlib import PurePosixPath
import sys
from typing import Any
from xml.etree import ElementTree as ET


def validate_native_event(event: Any, *, allow_delete: bool = False) -> list[str]:
    if not isinstance(event, dict):
        return ["Supply the current captured event from Core"]
    validation = event.get("taskValidation")
    task_code = validation.get("taskCode") if isinstance(validation, dict) else None
    if not isinstance(task_code, str) or not task_code:
        return ["The Core event has no selected task code"]
    errors: list[str] = []
    count = 0

    def check_rows(headers, rows, label, directives=()):
        nonlocal count
        if (not isinstance(headers, (list, tuple)) or not headers
                or not all(isinstance(h, str) and h.strip() for h in headers)
                or len(set(headers)) != len(headers) or not isinstance(rows, (list, tuple))):
            errors.append(label + ": invalid or duplicate headers/rows")
            return
        for row in rows:
            if not isinstance(row, (list, tuple)) or len(row) != len(headers):
                errors.append(label + ": row width differs from headers")
                continue
            count += int(any(str(value).strip() for value in row))
            for action in ("RestAction", "DataLoaderAction", "$operation"):
                if action in headers and str(row[headers.index(action)]).strip().upper() == "DELETE" and not allow_delete:
                    errors.append(label + ": DELETE needs an explicit user deletion request")
        if not allow_delete and any(str(action).upper() == "DELETE" for action in directives):
            errors.append(label + ": DELETE needs an explicit user deletion request")

    records, native = event.get("records", []), event.get("nativeSources", [])
    if not isinstance(records, list) or not isinstance(native, list):
        return ["Invalid Core captured source lists"]
    for source in records:
        if not isinstance(source, dict) or not isinstance(source.get("sections"), list):
            errors.append("Invalid Core captured record source")
            continue
        for section in source["sections"]:
            if not isinstance(section, dict):
                errors.append("Invalid Core captured section")
                continue
            check_rows(section.get("headers"), section.get("rows"), str(section.get("discriminator")), section.get("directives", ()))
    for source in native:
        if not isinstance(source, dict):
            errors.append("Invalid captured native member")
            continue
        name = str(source.get("member") or source.get("source") or "")
        path = PurePosixPath(name)
        if source.get("member") is not None and (path.is_absolute() or ".." in path.parts or "\\" in name):
            errors.append("Unsafe captured member path")
            continue
        text = source.get("text")
        if path.name == "ASM_SETUP_CSV_METADATA.xml":
            try:
                xml = ET.fromstring(text)
                identities = [n.text for n in xml.iter() if n.tag.rsplit("}", 1)[-1] == "ObjectShortName"]
                if identities != [task_code]:
                    errors.append("FSM marker does not identify the selected Core task")
            except (ET.ParseError, TypeError):
                errors.append("FSM marker is unreadable")
        elif path.suffix.lower() == ".csv":
            try:
                rows = list(csv.reader(io.StringIO(text), strict=True))
                check_rows(rows[0] if rows else [], rows[1:], name)
            except (csv.Error, TypeError):
                errors.append(name + ": captured CSV is unreadable")
        elif path.suffix.lower() in {".dat", ".txt"} and isinstance(text, str):
            # DAT content is already schema-validated by Core.
            lines = text.splitlines()
            count += sum(line.startswith(("MERGE|", "DELETE|")) for line in lines)
            if not allow_delete and any(line.startswith("DELETE|") for line in lines):
                errors.append(name + ": DELETE needs an explicit user deletion request")
    if not count:
        errors.append("Native source has no business rows to load")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allow-delete", action="store_true")
    args = parser.parse_args()
    try:
        errors = validate_native_event(json.load(sys.stdin), allow_delete=args.allow_delete)
    except (ValueError, TypeError) as error:
        errors = [str(error)]
    print(json.dumps({"status": "blocked" if errors else "passed", "errors": errors}))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
