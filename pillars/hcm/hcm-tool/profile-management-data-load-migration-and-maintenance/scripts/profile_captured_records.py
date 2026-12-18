#!/usr/bin/env python3
"""Validate profile keys in Core session records without rereading any source."""
from __future__ import annotations

import argparse
import json
import sys
from typing import Any


def validate_captured_records(records: Any, *, complete_create: bool = False) -> list[str]:
    if not isinstance(records, list) or not records:
        return ["Core captured records must be a nonempty list"]
    roots: set[str] = set()
    children: list[tuple[str, str]] = []
    errors: list[str] = []
    root_count = 0
    for source in records:
        if not isinstance(source, dict) or not isinstance(source.get("sections"), list):
            errors.append("A captured source is missing its sections")
            continue
        for section in source["sections"]:
            if not isinstance(section, dict):
                errors.append("Invalid captured section")
                continue
            headers, rows = section.get("headers"), section.get("rows")
            if (not isinstance(headers, list) or not all(isinstance(h, str) for h in headers)
                    or len(set(headers)) != len(headers) or not isinstance(rows, list)):
                errors.append("Invalid captured section headers or rows")
                continue
            for index, row in enumerate(rows, start=2):
                location = f"{source.get('source', 'source')}/{section.get('discriminator', 'section')} row {index}"
                if not isinstance(row, list) or len(row) != len(headers):
                    errors.append(location + ": row does not match captured headers")
                    continue
                if "ProfileCode" not in headers:
                    continue
                code = row[headers.index("ProfileCode")]
                if not isinstance(code, str) or not code.strip():
                    # Optional/alternative keys are determined by Core's live schema.
                    continue
                if "ProfileTypeCode" in headers:
                    root_count += 1
                    if complete_create and code in roots:
                        errors.append(location + ": duplicate root ProfileCode")
                    roots.add(code)
                else:
                    children.append((location, code))
    if complete_create and root_count:
        errors.extend(location + ": ProfileCode does not reference a supplied root"
                      for location, code in children if code not in roots)
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--complete-create", action="store_true", help="Validate supplied root/child ProfileCode references for an explicitly requested complete new-profile set")
    args = parser.parse_args()
    try:
        errors = validate_captured_records(json.load(sys.stdin), complete_create=args.complete_create)
    except (ValueError, TypeError) as error:
        print(json.dumps({"status": "blocked", "errors": [str(error)]}))
        return 2
    print(json.dumps({"status": "blocked" if errors else "passed", "errors": errors}))
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
