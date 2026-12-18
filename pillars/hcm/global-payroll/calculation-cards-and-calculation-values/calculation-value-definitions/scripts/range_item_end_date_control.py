"""General contract for registered RangeItems End Date, including overrides.

This helper is deliberately offline. It validates fresh, normalized metadata
and target evidence supplied by the governed CVD workflow, renders one
registered-BO DAT row, checks the loader-generated REST batch, and reconciles
the terminal result.  It never authenticates, registers a business object,
uploads an archive, starts Data Loader, polls Fusion, or grants approval.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import registered_child_contract as base


ROOT = "payrollCalculationValueDefinitions"
RANGE_ITEM = "RangeItems"
END_OF_TIME = "4712-12-31"

ROOT_FIELDS = (
    "ValueDefnId",
    "EffectiveStartDate",
    "EffectiveEndDate",
    "effectiveOf",
    "RestAction",
)
RANGE_ITEM_FIELDS = (
    "RangeDefId",
    "EffectiveStartDate",
    "EffectiveEndDate",
    "SysEffectiveDate",
    "ValueDefnId",
    "effectiveOf",
    "RestAction",
)
RANGE_ITEM_OBJECT_USER_KEYS = "RangeDefId,EffectiveStartDate,EffectiveEndDate"
RANGE_ITEM_PARENT_USER_KEYS = "EffectiveStartDate,ValueDefnId"
RANGE_ITEM_PATCH_URL = (
    "/payrollCalculationValueDefinitions/"
    "<SysEffectiveDate>,<ValueDefnId>/child/RangeItems/"
    "<RangeDefId>,<SysEffectiveDate>"
)


def _metadata(discriminator, fields):
    return "METADATA|" + discriminator + "|" + "|".join(fields)


def _bool(value, code):
    base.require(value is True, code)
    return True


def validate_registration(snapshot):
    """Validate the current normalized REST BO registration for this operation."""
    base.require(isinstance(snapshot, dict), "REGISTRATION_SHAPE")
    for field, expected in (
        ("root_discriminator", ROOT),
        ("template_filename", base.DAT_FILENAME),
        ("object_type", "ADF_REST"),
    ):
        base.require(snapshot.get(field) == expected, "REGISTRATION_DRIFT")
    base._identifier(snapshot.get("registered_business_object_id"),
                     "REGISTRATION_ID_INVALID")
    _bool(snapshot.get("finder_visible"), "REGISTERED_BO_DISCOVERY_UNAVAILABLE")
    _bool(snapshot.get("registration_current"), "STALE_REGISTRATION")

    fingerprint = base._safe_text(snapshot.get("schema_fingerprint"),
                                  "REGISTRATION_DRIFT")

    root = snapshot.get("root")
    base.require(isinstance(root, dict), "REGISTRATION_DRIFT")
    base.require(
        root.get("object_user_key_attributes") == RANGE_ITEM_PARENT_USER_KEYS,
        "REGISTRATION_DRIFT",
    )

    item = snapshot.get("range_item")
    base.require(isinstance(item, dict), "REGISTRATION_DRIFT")
    expected = {
        "parent_id": "ValueDefnId",
        "parent_user_key_attributes": RANGE_ITEM_PARENT_USER_KEYS,
        "object_user_key_attributes": RANGE_ITEM_OBJECT_USER_KEYS,
        "patch_url": RANGE_ITEM_PATCH_URL,
        "headers": [],
        "array_attributes": [],
    }
    base.require({key: item.get(key) for key in expected} == expected,
                 "REGISTRATION_DRIFT")
    fields = item.get("template_fields")
    excluded = item.get("exclude_in_payload")
    for values in (fields, excluded):
        base.require(
            isinstance(values, list)
            and values
            and all(isinstance(value, str) and value and value == value.strip()
                    for value in values)
            and len(values) == len(set(values)),
            "REGISTRATION_DRIFT",
        )
    base.require(
        tuple(field for field in fields if field in RANGE_ITEM_FIELDS)
        == RANGE_ITEM_FIELDS,
        "REGISTRATION_DRIFT",
    )
    base.require(
        {
            "RangeDefId",
            "EffectiveStartDate",
            "EffectiveEndDate",
            "SysEffectiveDate",
            "ValueDefnId",
        }.issubset(excluded),
        "REGISTRATION_DRIFT",
    )
    return {
        "status": "PASS",
        "route": "registered_adf_rest_via_core_data_loader",
        "schema_fingerprint": fingerprint,
        "executable": True,
        "expected_method": "PATCH",
        "expected_payload": {},
    }


def validate_target(values, registration):
    """Validate one fresh terminal Range Item and one inclusive boundary."""
    base.require(isinstance(values, dict), "RESOLVED_INPUT_SHAPE")
    validate_registration(registration)
    base.require(
        values.get("validated_registration_fingerprint")
        == registration.get("schema_fingerprint"),
        "REGISTRATION_DRIFT",
    )
    for field in (
        "target_current",
        "parent_current",
        "pagination_complete",
        "expanded_parent_complete",
        "exact_range_detail_complete",
        "timeline_complete",
    ):
        _bool(values.get(field), "CONTRACT_INCOMPLETE")
    base.require(values.get("exact_target_count") == 1, "TARGET_NOT_EXACT")
    base.require(values.get("future_slice_count") == 0, "FUTURE_SLICE_EXISTS")

    value_definition_id = base._identifier(values.get("value_definition_id"))
    range_definition_id = base._identifier(values.get("range_definition_id"))
    legislative_data_group_id = base._identifier(
        values.get("legislative_data_group_id")
    )
    base.require(
        legislative_data_group_id
        == base._identifier(values.get("target_legislative_data_group_id")),
        "TARGET_CONTEXT_MISMATCH",
    )
    effective_start = base._iso_date(values.get("effective_start_date"))
    effective_end = base._iso_date(values.get("effective_end_date"))
    boundary = base._iso_date(values.get("inclusive_end_date"))
    parent_start = base._iso_date(values.get("parent_effective_start_date"))
    parent_end = base._iso_date(values.get("parent_effective_end_date"))
    base.require(effective_end == END_OF_TIME, "TARGET_NOT_OPEN_ENDED")
    base.require(effective_start <= boundary < END_OF_TIME,
                 "END_DATE_BOUNDARY_INVALID")
    base.require(parent_start <= effective_start <= boundary <= parent_end,
                 "PARENT_RANGE_MISMATCH")
    fingerprints = {
        "target_fingerprint": base._safe_text(
            values.get("target_fingerprint"), "TARGET_FINGERPRINT_MISSING"
        ),
        "timeline_fingerprint": base._safe_text(
            values.get("timeline_fingerprint"), "TIMELINE_FINGERPRINT_MISSING"
        ),
        "sibling_fingerprint": base._safe_text(
            values.get("sibling_fingerprint"), "SIBLING_FINGERPRINT_MISSING"
        ),
        "unrelated_child_fingerprint": base._safe_text(
            values.get("unrelated_child_fingerprint"),
            "UNRELATED_CHILD_FINGERPRINT_MISSING",
        ),
    }
    return {
        "value_definition_id": value_definition_id,
        "range_definition_id": range_definition_id,
        "legislative_data_group_id": legislative_data_group_id,
        "effective_start_date": effective_start,
        "effective_end_date": effective_end,
        "inclusive_end_date": boundary,
        "registration_fingerprint": registration["schema_fingerprint"],
        **fingerprints,
    }


def _row_from_normalized(normalized):
    boundary = normalized["inclusive_end_date"]
    return {
        "RangeDefId": normalized["range_definition_id"],
        "EffectiveStartDate": normalized["effective_start_date"],
        "EffectiveEndDate": normalized["effective_end_date"],
        "SysEffectiveDate": boundary,
        "ValueDefnId": normalized["value_definition_id"],
        "effectiveOf": f"RangeMode=END_DATE;RangeEndDate={boundary}",
        "RestAction": "PATCH",
    }


def expected_row(values, registration):
    return _row_from_normalized(validate_target(values, registration))


def _render_from_normalized(normalized):
    row = _row_from_normalized(normalized)
    return "\n".join((
        _metadata(ROOT, ROOT_FIELDS),
        _metadata(RANGE_ITEM, RANGE_ITEM_FIELDS),
        "MERGE|RangeItems|" + "|".join(row[field] for field in RANGE_ITEM_FIELDS),
    )) + "\n"


def _plan_fingerprint_from_normalized(normalized, dat_text):
    binding = {
        "operation": "end_date_range_item",
        "value_definition_id": normalized["value_definition_id"],
        "range_definition_id": normalized["range_definition_id"],
        "legislative_data_group_id": normalized["legislative_data_group_id"],
        "effective_start_date": normalized["effective_start_date"],
        "effective_end_date": normalized["effective_end_date"],
        "inclusive_end_date": normalized["inclusive_end_date"],
        "registration_fingerprint": normalized["registration_fingerprint"],
        "target_fingerprint": normalized["target_fingerprint"],
        "timeline_fingerprint": normalized["timeline_fingerprint"],
        "sibling_fingerprint": normalized["sibling_fingerprint"],
        "unrelated_child_fingerprint": normalized["unrelated_child_fingerprint"],
        "dat_sha256": hashlib.sha256(dat_text.encode("utf-8")).hexdigest(),
    }
    canonical = json.dumps(binding, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def plan_fingerprint(values, registration):
    """Bind the exact target, preservation state, registration, and DAT."""
    normalized = validate_target(values, registration)
    return _plan_fingerprint_from_normalized(
        normalized, _render_from_normalized(normalized)
    )


def render_dat(values, registration):
    """Render one routing-only child PATCH row in the registered BO DAT."""
    return _render_from_normalized(validate_target(values, registration))


def validate_dat(text, values, registration):
    base.require(isinstance(text, str) and not text.startswith("\ufeff"),
                 "DAT_ENCODING")
    base.require("COMMENT" not in text, "COMMENT_UNSUPPORTED")
    normalized = validate_target(values, registration)
    base.require(text == _render_from_normalized(normalized),
                 "DAT_CONTRACT_MISMATCH")
    return {
        "status": "PASS",
        "rows": 1,
        "scope": "offline_only",
        "executable": True,
        "expected_payload": {},
        "plan_fingerprint": _plan_fingerprint_from_normalized(normalized, text),
    }


def expected_batch_part(values, registration):
    normalized = validate_target(values, registration)
    boundary = normalized["inclusive_end_date"]
    return {
        "path": (
            f"/payrollCalculationValueDefinitions/{boundary},"
            f"{normalized['value_definition_id']}/child/RangeItems/"
            f"{normalized['range_definition_id']},{boundary}"
        ),
        "operation": "update",
        "effectiveOf": f"RangeMode=END_DATE;RangeEndDate={boundary}",
        "payload": {},
    }


def validate_generated_batch(batch, values, registration):
    """Require exactly the UI-style END_DATE request generated by the BO."""
    base.require(isinstance(batch, dict), "GENERATED_BATCH_SHAPE")
    parts = batch.get("parts")
    base.require(isinstance(parts, list) and len(parts) == 1,
                 "GENERATED_BATCH_SHAPE")
    part = parts[0]
    base.require(isinstance(part, dict), "GENERATED_BATCH_SHAPE")
    base._identifier(part.get("id"), "GENERATED_BATCH_PART_ID_INVALID")
    expected = expected_batch_part(values, registration)
    base.require(
        {key: part.get(key) for key in expected} == expected,
        "GENERATED_BATCH_MISMATCH",
    )
    base.require(set(part) == {"id", *expected}, "GENERATED_BATCH_MISMATCH")
    return {
        "status": "PASS",
        "parts": 1,
        "expected_method": "PATCH",
        "expected_payload": {},
        "executable": True,
        "plan_fingerprint": plan_fingerprint(values, registration),
    }


def reconcile(evidence, values, registration):
    """Require terminal loader success and independent inclusive read-back."""
    base.require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    normalized = validate_target(values, registration)
    expected_plan_fingerprint = _plan_fingerprint_from_normalized(
        normalized, _render_from_normalized(normalized)
    )
    base.require(
        evidence.get("approved_plan_fingerprint") == expected_plan_fingerprint,
        "APPROVAL_BINDING_MISMATCH",
    )
    for field in (
        "value_definition_id",
        "range_definition_id",
        "legislative_data_group_id",
    ):
        base.require(
            base._identifier(evidence.get(field), "READBACK_TARGET_MISMATCH")
            == normalized[field],
            "READBACK_TARGET_MISMATCH",
        )
    base.require(
        evidence.get("registration_fingerprint")
        == normalized["registration_fingerprint"],
        "REGISTRATION_DRIFT",
    )
    for field in (
        "target_fingerprint",
        "timeline_fingerprint",
        "sibling_fingerprint",
        "unrelated_child_fingerprint",
    ):
        base.require(
            base._safe_text(
                evidence.get(f"{field}_before"), "READBACK_TARGET_MISMATCH"
            )
            == normalized[field],
            "READBACK_TARGET_MISMATCH",
        )
    for field in ("sibling_fingerprint", "unrelated_child_fingerprint"):
        base.require(
            base._safe_text(
                evidence.get(f"{field}_after"), "READBACK_MISMATCH"
            )
            == normalized[field],
            "READBACK_MISMATCH",
        )
    base.require(
        evidence.get("loader_terminal") is True
        and evidence.get("loaded_rows") == 1
        and evidence.get("failed_rows") == 0
        and evidence.get("submission_count") == 1,
        "LOADER_RESULT_UNPROVEN",
    )
    start = base._iso_date(evidence.get("effective_start_date"),
                           "INCOMPLETE_READBACK")
    boundary = base._iso_date(evidence.get("inclusive_end_date"),
                              "INCOMPLETE_READBACK")
    base.require(
        start == normalized["effective_start_date"]
        and boundary == normalized["inclusive_end_date"],
        "READBACK_TARGET_MISMATCH",
    )
    actual_end = base._iso_date(
        evidence.get("actual_effective_end_date"), "INCOMPLETE_READBACK"
    )
    base.require(actual_end == boundary, "READBACK_MISMATCH")
    base.require(start <= boundary < END_OF_TIME, "END_DATE_BOUNDARY_INVALID")
    expected_before = 0 if start == boundary else 1
    for field, expected, code in (
        ("target_before_boundary_count", expected_before, "BASELINE_MISMATCH"),
        ("target_on_boundary_count", 1, "READBACK_MISMATCH"),
        ("target_after_boundary_count", 0, "READBACK_MISMATCH"),
    ):
        base.require(type(evidence.get(field)) is int
                     and evidence[field] == expected, code)
    before_count = evidence.get("physical_slice_count_before")
    base.require(type(before_count) is int and before_count >= 1,
                 "BASELINE_MISMATCH")
    base.require(evidence.get("physical_slice_count_after") == before_count,
                 "READBACK_MISMATCH")
    for field in (
        "expanded_parent_complete",
        "exact_range_detail_complete",
        "same_physical_range_through_boundary",
        "parent_unchanged",
        "sibling_ranges_unchanged",
        "prior_timeline_slices_unchanged",
        "allowed_overrides_and_usages_unchanged",
        "unrelated_collections_unchanged",
        "omitted_fields_unchanged",
        "nested_and_exact_root_detail_agree",
        "pagination_complete",
    ):
        _bool(evidence.get(field), "READBACK_MISMATCH")
    return {
        "status": "PASS",
        "operation": "end_date_range_item",
        "end_date_verified": True,
        "plan_fingerprint": expected_plan_fingerprint,
    }


def _read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=(
            "Offline contract for registered Range Item and Range Item "
            "Override End Date."
        )
    )
    parser.add_argument(
        "action",
        choices=(
            "render",
            "validate-registration",
            "validate-dat",
            "validate-batch",
            "reconcile",
        ),
    )
    parser.add_argument("--values")
    parser.add_argument("--registration")
    parser.add_argument("--dat")
    parser.add_argument("--batch")
    parser.add_argument("--evidence")
    args = parser.parse_args(argv)
    if args.action == "validate-registration":
        base.require(args.registration, "ARGUMENT_REQUIRED")
        result = validate_registration(_read_json(args.registration))
        print(json.dumps(result, sort_keys=True))
        return 0
    if args.action == "reconcile":
        base.require(
            args.evidence and args.values and args.registration,
            "ARGUMENT_REQUIRED",
        )
        result = reconcile(
            _read_json(args.evidence),
            _read_json(args.values),
            _read_json(args.registration),
        )
        print(json.dumps(result, sort_keys=True))
        return 0
    base.require(args.values and args.registration, "ARGUMENT_REQUIRED")
    values = _read_json(args.values)
    registration = _read_json(args.registration)
    if args.action == "render":
        print(render_dat(values, registration), end="")
        return 0
    if args.action == "validate-dat":
        base.require(args.dat, "ARGUMENT_REQUIRED")
        result = validate_dat(
            Path(args.dat).read_text(encoding="utf-8"), values, registration
        )
        print(json.dumps(result, sort_keys=True))
        return 0
    base.require(args.batch, "ARGUMENT_REQUIRED")
    result = validate_generated_batch(_read_json(args.batch), values, registration)
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
