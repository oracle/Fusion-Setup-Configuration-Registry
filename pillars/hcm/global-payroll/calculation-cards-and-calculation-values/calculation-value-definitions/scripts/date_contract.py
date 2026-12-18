"""Serialize CVD dates for the selected Data Loader route.

Business-date input is normalized as ISO ``YYYY-MM-DD``. Native HDL Date
attributes are rendered as ``YYYY/MM/DD``; registered ADF REST-backed child
profiles retain ISO dates in their body and ``effectiveOf`` values.

This helper is deterministic and offline. It performs no discovery,
authentication, filesystem write, archive creation, approval, or Fusion call.
"""

from __future__ import annotations

import argparse
from datetime import date, datetime
import json


NATIVE_HDL_PROFILES = frozenset({
    "CVD-HDL04",
    "CVD-HDL05",
    "CVD-HDL07A",
    "CVD-HDL07B",
    "CVD-HDL07C",
    "CVD-HDL07D",
    "CVD-HDL09A",
    "CVD-HDL09B",
    "CVD-HDL09D",
    "CVD-HDL10",
    "CVD-HDL11",
    "CVD-HDL12",
    "CVD-HDL13",
})
REGISTERED_REST_PROFILES = frozenset({
    "CVD-RBO18",
    "CVD-RBO21",
    "CVD-RBO22",
    "CVD-RBO24",
    "CVD-RBO25",
    "CVD-RBO26",
    "CVD-RBO27",
    "CVD-RBO28",
    "CVD-RBO31",
    "CVD-RBO32",
    "CVD-RBO34",
})
PROFILES = NATIVE_HDL_PROFILES | REGISTERED_REST_PROFILES


class ContractError(ValueError):
    """A stable date-contract failure code."""


def _profile(value: str) -> str:
    if value not in PROFILES:
        raise ContractError("PROFILE_UNSUPPORTED")
    return value


def normalize_business_date(value: str) -> str:
    """Require and return one exact ISO business date."""

    if not isinstance(value, str) or value != value.strip():
        raise ContractError("DATE_FORMAT_INVALID")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as error:
        raise ContractError("DATE_FORMAT_INVALID") from error
    if parsed.isoformat() != value:
        raise ContractError("DATE_FORMAT_INVALID")
    return value


def serialize_date(profile: str, value: str) -> str:
    """Render one normalized business date in the profile's wire format."""

    selected = _profile(profile)
    normalized = normalize_business_date(value)
    if selected in NATIVE_HDL_PROFILES:
        return normalized.replace("-", "/")
    return normalized


def validate_serialized_date(profile: str, value: str) -> dict[str, str]:
    """Validate an already rendered DAT value without converting it."""

    selected = _profile(profile)
    try:
        if selected in NATIVE_HDL_PROFILES:
            parsed = datetime.strptime(value, "%Y/%m/%d").date()
            valid = parsed.strftime("%Y/%m/%d") == value
            wire_format = "YYYY/MM/DD"
            route = "native_hdl"
        else:
            parsed = date.fromisoformat(value)
            valid = parsed.isoformat() == value
            wire_format = "YYYY-MM-DD"
            route = "registered_adf_rest"
    except (TypeError, ValueError) as error:
        raise ContractError("DATE_WIRE_FORMAT_INVALID") from error
    if not valid:
        raise ContractError("DATE_WIRE_FORMAT_INVALID")
    return {
        "status": "PASS",
        "profile": selected,
        "route": route,
        "wire_format": wire_format,
    }


def main() -> int:
    """Expose offline serialization and validation commands."""

    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    serialize = commands.add_parser("serialize")
    serialize.add_argument("--profile", required=True, choices=sorted(PROFILES))
    serialize.add_argument("--date", required=True)

    validate = commands.add_parser("validate")
    validate.add_argument("--profile", required=True, choices=sorted(PROFILES))
    validate.add_argument("--value", required=True)

    args = parser.parse_args()
    try:
        if args.command == "serialize":
            print(serialize_date(args.profile, args.date))
        else:
            print(json.dumps(validate_serialized_date(args.profile, args.value)))
    except ContractError as error:
        parser.exit(2, f"{error}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
