#!/usr/bin/env python3
"""Local owner serialization and jurisdiction-aware default-rate checks.

No network, authentication, target identity discovery or import is performed.
Callers supply identities resolved by the owning task's approved lookup route.
"""

from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from path_containment import read_bytes, require_single_workspace, TASK_TEST_ROOTS


def required(value: object, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label} is required")
    return value


def owner_kind(value: str) -> str:
    aliases = {"GCO": "GCO", "BU": "OU", "OU": "OU", "LE": "LE",
               "LEGAL_ENTITY": "LE", "FIRST_PARTY": "LE"}
    try:
        return aliases[required(value, "owner type").upper()]
    except KeyError:
        raise ValueError("Owner type needs a target-metadata field mapping; test history is not an allowlist") from None


def owner_fields(owner: dict, *, subscription: bool = False,
                 task_code: str | None = None) -> dict[str, str]:
    """Map resolved GCO/BU/LE identity to the task's existing CSV carriers.

    ``subscription=True`` returns regime-usage columns, also used as dotted
    parent keys by subscription children. It does not create a GCO root row.
    FSM owner carriers use the raw party-profile alternate key, so logical LE
    ownership is FIRST_PARTY on the wire. ``task_code`` remains accepted for
    existing callers; it is not an allowlist. Use only actual template columns.
    """
    kind = owner_kind(owner.get("type", ""))
    bu = enterprise = le = ""
    if kind == "OU":
        bu = required(owner.get("bu_name"), "resolved BU name")
        enterprise = required(owner.get("enterprise_id"), "resolved EnterpriseId")
        if owner.get("legal_entity_identifier"):
            raise ValueError("BU identity must not carry an LE identifier")
    elif kind == "LE":
        le = required(owner.get("legal_entity_identifier"), "resolved LegalEntityIdentifier")
        if owner.get("bu_name") or owner.get("enterprise_id"):
            raise ValueError("LE identity must not be replaced by a same-named BU")
    elif any(owner.get(k) for k in ("bu_name", "enterprise_id", "legal_entity_identifier")):
        raise ValueError("GCO identity must not carry BU or LE identity fields")
    if subscription:
        return {"FirstPtyPartyTypeCode": "FIRST_PARTY" if kind == "LE" else kind,
                "FirstPtyBuName": bu, "FirstPtyEnterpriseId": enterprise,
                "LegalEntityIdentifier": le}
    party_type = "FIRST_PARTY" if kind == "LE" else kind
    return {"ContentOwnerPartyTypeCode": party_type, "BuName": bu,
            "EnterpriseId": enterprise, "LegalEntityIdentifier": le}


def validate_fsm_owner_encoding(rows: list[dict]) -> None:
    """Reject a business-owner label accidentally written to a PTP wire key."""
    carriers = {"ContentOwnerPartyTypeCode", "FirstPtyPartyTypeCode",
                "ParentFirstPtyPartyTypeCode"}
    for index, row in enumerate(rows, start=1):
        for field, value in row.items():
            if field.rsplit(".", 1)[-1] in carriers and value == "LE":
                raise ValueError(
                    f"Row {index} field {field}: logical LE must serialize as FIRST_PARTY; "
                    "retain the resolved LegalEntityIdentifier and verify its FIRST_PARTY profile")


def recovery_type(value: object) -> str:
    """Preserve any supplied nonblank code; Fusion validates allowed values."""
    return required(value, "RecoveryTypeCode")


def default_scope(row: dict) -> tuple[str, ...]:
    """A blank jurisdiction is its own ordinary-rate bucket, never a wildcard."""
    kind = required(row.get("RateTypeCode"), "RateTypeCode")
    owner = owner_kind(row.get("ContentOwnerPartyTypeCode", ""))
    identity = row.get("ContentOwnerId")
    if owner == "GCO":
        if identity not in (None, "", "-99"):
            raise ValueError("GCO ContentOwnerId must be -99")
        identity = "-99"
    else:
        identity = required(identity, "resolved ContentOwnerId")
    common = (required(row.get("TaxRegimeCode"), "TaxRegimeCode"),
              required(row.get("Tax"), "Tax"), owner, identity, kind)
    if kind == "RECOVERY":
        # Recovery has neither a Status nor a jurisdiction association.
        return common + (recovery_type(row.get("RecoveryTypeCode")),)
    if kind != "PERCENTAGE":
        raise ValueError("Rate kind needs its own task mapping")
    if "TaxJurisdictionCode" not in row or row["TaxJurisdictionCode"] is None:
        raise ValueError("TaxJurisdictionCode must be known; use an explicit empty string for no jurisdiction")
    return common + (required(row.get("TaxStatusCode"), "TaxStatusCode"),
                     row["TaxJurisdictionCode"])


def _date(value: str) -> date:
    return date.fromisoformat(required(value, "effective date")[:10].replace("/", "-"))


def default_interval(row: dict) -> tuple[date, date]:
    start = _date(row.get("EffectiveFrom", ""))
    end = _date(row["EffectiveTo"]) if row.get("EffectiveTo") else date.max
    default_start = _date(row["DefaultFlgEffectiveFrom"]) if row.get("DefaultFlgEffectiveFrom") else start
    default_end = _date(row["DefaultFlgEffectiveTo"]) if row.get("DefaultFlgEffectiveTo") else end
    if not start <= default_start <= default_end <= end:
        raise ValueError("Default effective period must be ordered and within the rate period")
    return default_start, default_end


def default_overlaps(rows: list[dict]) -> list[dict]:
    groups: dict[tuple, list] = {}
    conflicts = []
    for index, row in enumerate(rows):
        # Validate complete scope even for nondefault rows; absent metadata must
        # not hide a conflict by making a row disappear from the comparison.
        scope = default_scope(row)
        flag = row.get("DefaultRateFlag")
        if flag not in ("Y", "N", ""):
            raise ValueError("DefaultRateFlag must be known (Y, N or explicit blank)")
        if flag != "Y":
            continue
        start, end = default_interval(row)
        for previous, other_start, other_end in groups.get(scope, []):
            if max(start, other_start) <= min(end, other_end):
                conflicts.append({"rows": [previous, index], "scope": list(scope)})
        groups.setdefault(scope, []).append((index, start, end))
    return conflicts


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True, help="JSON array of rate rows, or serialized FSM rows with --check-owner-types")
    parser.add_argument("--dry-run", action="store_true", help="Check in memory; this tool always performs no writes")
    parser.add_argument("--check-owner-types", action="store_true", help="Validate serialized FSM owner carriers instead of rate-default overlaps")
    parser.add_argument('--task', choices=sorted(TASK_TEST_ROOTS), default='transaction-tax',
                        help='Owning task for retained test inputs; project inputs remain bound to one workspace')
    args = parser.parse_args()
    require_single_workspace((args.input,), args.task)
    rows = json.loads(read_bytes(args.input, args.task, label='Tax policy input').decode('utf-8-sig'))
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError("Input must be an array of row objects")
    if args.check_owner_types:
        validate_fsm_owner_encoding(rows)
        print(json.dumps({"status": "clear", "rows_checked": len(rows)}, indent=2))
        return 0
    conflicts = default_overlaps(rows)
    print(json.dumps({"status": "conflict" if conflicts else "clear", "conflicts": conflicts}, indent=2))
    return 1 if conflicts else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (ValueError, OSError) as error:
        raise SystemExit(f"input_validation: {error}")
