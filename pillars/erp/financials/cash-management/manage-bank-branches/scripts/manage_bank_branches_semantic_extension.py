#!/usr/bin/env python3
"""Source-backed semantic checks specific to Manage Bank Branches."""

from __future__ import annotations

import argparse
import re
from typing import Any


_BIC_PATTERN = re.compile(r"[A-Za-z0-9]{8}(?:[A-Za-z0-9]{3})?")


def validate_field(
    entity_name: str, field: str, value: Any, operation_id: str
) -> None:
    """Validate task-specific field semantics used by the generated adapter."""
    if entity_name != "CE_BRANCH_INFORMATION" or field != "EftSwiftCode":
        return
    if value is None or (isinstance(value, str) and not value.strip()):
        return
    if not isinstance(value, str) or _BIC_PATTERN.fullmatch(value.strip()) is None:
        raise ValueError(
            f"Operation {operation_id} field CE_BRANCH_INFORMATION.EftSwiftCode "
            "must contain exactly 8 or 11 alphanumeric characters."
        )


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate Manage Bank Branches task-specific field semantics."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    validate = subparsers.add_parser("validate")
    validate.add_argument("--entity", required=True)
    validate.add_argument("--field", required=True)
    validate.add_argument("--value", required=True)
    validate.add_argument("--operation", default="extension-validation")
    args = parser.parse_args()
    try:
        validate_field(args.entity, args.field, args.value, args.operation)
    except ValueError as exc:
        parser.error(str(exc))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
