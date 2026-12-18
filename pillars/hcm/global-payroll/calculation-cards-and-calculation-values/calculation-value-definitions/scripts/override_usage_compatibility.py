"""Offline Correct/Update preparation for the released ancestor-date BO route.

Delegates normal registration, DAT, and lifecycle checks to registered_child_contract.
No network, approval, archive, upload, or filesystem write is performed. Inputs
are normalized current-operation evidence from the governed task workflow.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
from pathlib import Path
import re

import registered_child_contract as base


PROFILES = ("correct_override_usage", "update_override_usage")
ROUTE_FIELDS = (*base.OVERRIDE_USAGE_MUTATION_ROUTE_FIELDS,
                "SysEffectiveDate", "ValueDefnId")


def _payload_value(cell, field_contract):
    """Use the current loader mapping's JSON type, never guess from digits."""
    kind = field_contract.get("rest_json_type")
    base.require(kind in {"string", "number"}, "MUTATION_PAYLOAD_TYPE_UNRESOLVED")
    # DataLoaderAMImpl.appendJsonValue recognizes HDL's explicit-null marker.
    if cell.upper() == "#NULL":
        return None
    if kind == "string":
        return cell
    try:
        value = json.loads(cell)
    except ValueError as exc:
        raise base.ContractError("MUTATION_PAYLOAD_NUMBER_INVALID") from exc
    base.require(type(value) in {int, float}
                 and (type(value) is int or math.isfinite(value)),
                 "MUTATION_PAYLOAD_NUMBER_INVALID")
    return value


def _part(url, row, payload):
    """Expand a known BO path without interpreting any business value as code."""
    path = re.sub(r"<([^>]+)>", lambda match: row[match[1]], url)
    return {"path": path, "operation": "update",
            "effectiveOf": row["effectiveOf"], "payload": payload}


def prepare(profile, resolved, registration, existing_rows):
    """Return a validated ordinary DAT and expected semantic batch part.

    SysEffectiveDate deliberately equals the retained usage physical start for
    BOTH operations. Update's later boundary remains exclusively in effectiveOf.
    This reproduces the legacy request path; it does not borrow End Date's
    boundary-addressing semantics or claim a new runtime proof.
    """
    base.require(profile in PROFILES, "COMPATIBILITY_PROFILE_UNSUPPORTED")
    base.validate_registration(registration, profile, resolved)
    fingerprint = registration["schema_fingerprint"]
    mutation = base._validated_mutation_shape(
        resolved, "override_usage_mutation_shape",
        (*ROUTE_FIELDS, *base.OVERRIDE_USAGE_MUTATION_CONTROL_FIELDS),
        "OVERRIDE_USAGE_UPDATE_NO_OP" if profile == "update_override_usage"
        else "OVERRIDE_USAGE_CORRECT_NO_OP",
    )
    preflight = (base.validate_override_usage_update_preflight
                 if profile == "update_override_usage"
                 else base.validate_override_usage_correct_preflight)
    preflight(resolved, existing_rows)
    start, _ = base._normalize_effective_range(resolved)
    usage = registration["override_usage"]
    row = base.expected_row(profile, resolved)
    contracts = resolved["override_usage_mutation_shape"]["field_contracts"]
    payload = {field: _payload_value(row[field], contracts[field])
               for field in mutation["authored_fields"]}
    expected = _part(usage["patch_url"], row, payload)
    legacy = _part(base.OVERRIDE_USAGE_PATCH_URL, row, payload)
    base.require(expected == legacy, "REQUEST_EQUIVALENCE_FAILED")
    dat = base.render_dat(profile, resolved)
    return {"status": "PASS", "scope": "offline_only",
            "profile": profile, "executable": True,
            "schema_fingerprint": fingerprint, "ancestor_as_of_date": start,
            "request_equivalent_to_legacy": True, "expected_part": expected,
            "dat": dat, "dat_sha256": hashlib.sha256(dat.encode("utf-8")).hexdigest()}


def validate_dat(text, profile, resolved, registration, existing_rows):
    candidate = prepare(profile, resolved, registration, existing_rows)
    base.require(text == candidate["dat"], "DAT_CONTRACT_MISMATCH")
    return {key: value for key, value in candidate.items() if key != "dat"}


def reconcile(profile, resolved, registration, existing_rows, observed_batch, evidence):
    """Require the loader's actual request AND ordinary lifecycle reconciliation."""
    candidate = prepare(profile, resolved, registration, existing_rows)
    base.require(isinstance(observed_batch, dict), "BATCH_EVIDENCE_INVALID")
    parts = observed_batch.get("parts")
    base.require(isinstance(parts, list) and len(parts) == 1
                 and isinstance(parts[0], dict), "BATCH_EVIDENCE_INVALID")
    actual = {key: value for key, value in parts[0].items() if key != "id"}
    base.require(json.dumps(actual, sort_keys=True) == json.dumps(
        candidate["expected_part"], sort_keys=True), "GENERATED_REQUEST_MISMATCH")
    base.require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    for field, expected in (("loaded_rows", 1), ("failed_rows", 0), ("submission_count", 1)):
        base.require(type(evidence.get(field)) is int and evidence[field] == expected,
                     "LOADER_RESULT_UNPROVEN")
    counts = (("target_before_boundary_count", "target_on_boundary_count")
              if profile == "update_override_usage"
              else ("target_before_count", "target_after_count"))
    for field in counts:
        base.require(type(evidence.get(field)) is int and evidence[field] == 1,
                     "READBACK_MISMATCH")
    check = (base.reconcile_override_usage_update if profile == "update_override_usage"
             else base.reconcile_override_usage_correct)
    result = check(evidence)
    return {**result, "scope": "reconciled_evidence", "ordinary_route_promoted": True,
            "generated_request_matches": True, "dat_sha256": candidate["dat_sha256"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("prepare", "validate-dat", "reconcile"))
    parser.add_argument("--profile", required=True, choices=PROFILES)
    parser.add_argument("--inputs", required=True, type=Path,
                        help="JSON with resolved, registration, existing_rows; for reconcile also observed_batch/evidence")
    parser.add_argument("--dat", type=Path, help="Required only for validate-dat")
    args = parser.parse_args()
    if (args.command == "validate-dat") != (args.dat is not None):
        parser.error("--dat is required only for validate-dat")
    try:
        inputs = json.loads(args.inputs.read_text(encoding="utf-8"))
        values = (args.profile, inputs["resolved"], inputs["registration"], inputs["existing_rows"])
        if args.command == "prepare":
            result = prepare(*values)
        elif args.command == "validate-dat":
            result = validate_dat(args.dat.read_text(encoding="utf-8"), *values)
        else:
            result = reconcile(*values, inputs["observed_batch"], inputs["evidence"])
    except base.ContractError as exc:
        print(json.dumps({"status": "BLOCKED", "code": str(exc)}))
        return 1
    except (OSError, ValueError, TypeError, KeyError):
        print(json.dumps({"status": "BLOCKED", "code": "COMPATIBILITY_INPUT_INVALID"}))
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
