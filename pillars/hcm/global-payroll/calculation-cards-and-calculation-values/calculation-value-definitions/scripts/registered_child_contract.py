"""Deterministic offline checks for released CVD registered ADF REST contracts.

Canonical policy lives in ``../ora-resource``. Governed callers must resolve
all Fusion identifiers and business choices in the current operation before
calling this helper. The helper renders or validates registered DAT shapes
and compares normalized readback evidence; it does not discover values,
authorize a mutation, or communicate with Fusion.
Override Usage Correct, Update, End Date, and Delete use the proven ancestor
as-of-date route and explicit parent routing. Offline validation never proves a
live load outcome.

This module performs no network, authentication, token-cache, archive upload,
Data Loader initiation, polling, approval, or filesystem write operation.
Exceptions contain stable codes and never echo supplied business values.
"""

from __future__ import annotations

import argparse
from datetime import date
import json
from pathlib import Path


ROOT = "payrollCalculationValueDefinitions"
ALLOWED_OVERRIDE = "AllowedOverrides"
OVERRIDE_USAGE = "OverrideUsages"
DAT_FILENAME = "payrollCalculationValueDefinitions.dat"

ROOT_FIELDS = (
    "ValueDefnId",
    "EffectiveStartDate",
    "EffectiveEndDate",
    "effectiveOf",
    "RestAction",
)
ROOT_PATCH_URL = (
    "/payrollCalculationValueDefinitions/"
    "<EffectiveStartDate>,<ValueDefnId>"
)
ROOT_USER_KEY_ATTRIBUTES = "EffectiveStartDate,ValueDefnId"
ROOT_END_DATE_EXCLUDED_FIELDS = frozenset({
    "ValueDefnId",
    "EffectiveStartDate",
    "EffectiveEndDate",
})
ALLOWED_OVERRIDE_FIELDS = (
    "EffectiveStartDate",
    "EffectiveEndDate",
    "ValueDefnId",
    "OverrideType",
    "Prompt",
    "LegislativeDataGroupId",
    "effectiveOf",
    "RestAction",
)
ALLOWED_OVERRIDE_CORRECT_ROUTE_FIELDS = (
    "AllowOverridesId",
    "EffectiveStartDate",
    "EffectiveEndDate",
    "ValueDefnId",
)
ALLOWED_OVERRIDE_CORRECT_CONTROL_FIELDS = (
    "effectiveOf",
    "RestAction",
)
ALLOWED_OVERRIDE_LIFECYCLE_FIELDS = (
    "AllowOverridesId",
    "EffectiveStartDate",
    "EffectiveEndDate",
    "ValueDefnId",
    "effectiveOf",
    "RestAction",
)
ALLOWED_OVERRIDE_HIERARCHY_FIELDS = (
    "AllowOverridesId",
    "EffectiveStartDate",
    "EffectiveEndDate",
    "ValueDefnId",
    "effectiveOf",
    "RestAction",
)
OVERRIDE_USAGE_FIELDS = (
    "EffectiveStartDate",
    "EffectiveEndDate",
    "AllowOverridesId",
    "DirCardComponentDefId",
    "LegislativeDataGroupId",
    "effectiveOf",
    "RestAction",
)
OVERRIDE_USAGE_OPTIONAL_CREATE_FIELD = "ValueSetCode"
OVERRIDE_USAGE_MUTATION_ROUTE_FIELDS = (
    "DirOverrideUsageId",
    "EffectiveStartDate",
    "EffectiveEndDate",
    "DCCDDirCardComponentDefId",
    "DCCDEffectiveStartDate",
    "DCCDEffectiveEndDate",
    "DCDDirCardDefinitionId",
    "AllowOverridesId",
)
OVERRIDE_USAGE_MUTATION_CONTROL_FIELDS = (
    "effectiveOf",
    "RestAction",
)
OVERRIDE_USAGE_ANCESTOR_ROUTE_FIELDS = ("SysEffectiveDate", "ValueDefnId")
OVERRIDE_USAGE_LIFECYCLE_FIELDS = (
    *OVERRIDE_USAGE_MUTATION_ROUTE_FIELDS,
    *OVERRIDE_USAGE_MUTATION_CONTROL_FIELDS,
)
OVERRIDE_USAGE_END_DATE_FIELDS = (
    *OVERRIDE_USAGE_MUTATION_ROUTE_FIELDS,
    "SysEffectiveDate",
    *OVERRIDE_USAGE_MUTATION_CONTROL_FIELDS,
    "ValueDefnId",
)
OVERRIDE_USAGE_DELETE_FIELDS = OVERRIDE_USAGE_END_DATE_FIELDS

PROFILES = {
    "end_date_parent": ROOT_FIELDS,
    "create_allowed_override": ALLOWED_OVERRIDE_FIELDS,
    "correct_allowed_override": ALLOWED_OVERRIDE_CORRECT_ROUTE_FIELDS,
    "update_allowed_override": ALLOWED_OVERRIDE_CORRECT_ROUTE_FIELDS,
    "end_date_allowed_override": ALLOWED_OVERRIDE_LIFECYCLE_FIELDS,
    "delete_allowed_override": ALLOWED_OVERRIDE_LIFECYCLE_FIELDS,
    "create_override_usage": OVERRIDE_USAGE_FIELDS,
    "correct_override_usage": OVERRIDE_USAGE_MUTATION_ROUTE_FIELDS,
    "update_override_usage": OVERRIDE_USAGE_MUTATION_ROUTE_FIELDS,
    "end_date_override_usage": OVERRIDE_USAGE_END_DATE_FIELDS,
    "delete_override_usage": OVERRIDE_USAGE_DELETE_FIELDS,
}

ALLOWED_OVERRIDE_PATCH_URL = (
    "/payrollCalculationValueDefinitions/"
    "<EffectiveStartDate>,<ValueDefnId>/child/AllowedOverrides/"
    "<AllowOverridesId>,<EffectiveStartDate>"
)

OVERRIDE_USAGE_PATCH_URL = (
    "/payrollCalculationValueDefinitions/"
    "<EffectiveStartDate>,<ValueDefnId>/child/AllowedOverrides/"
    "<AllowOverridesId>,<EffectiveStartDate>/child/OverrideUsages/"
    "<DirOverrideUsageId>,<EffectiveStartDate>,<EffectiveEndDate>,"
    "<DCCDDirCardComponentDefId>,<DCCDEffectiveStartDate>,"
    "<DCCDEffectiveEndDate>,<DCDDirCardDefinitionId>"
)

# Correct/Update ancestors use the retained usage start; End Date uses its
# inclusive boundary; Delete uses the current resolved as-of date. The seven
# usage item keys always retain physical dates.
OVERRIDE_USAGE_ANCESTOR_PATCH_URL = OVERRIDE_USAGE_PATCH_URL.replace(
    "<EffectiveStartDate>", "<SysEffectiveDate>", 2
)
OVERRIDE_USAGE_END_DATE_PATCH_URL = OVERRIDE_USAGE_ANCESTOR_PATCH_URL

OVERRIDE_USAGE_ITEM_KEY_FIELDS = (
    "dir_override_usage_id",
    "effective_start_date",
    "effective_end_date",
    "current_calculation_component_id",
    "current_component_effective_start_date",
    "current_component_effective_end_date",
    "calculation_card_id",
)

ALLOWED_OVERRIDE_ENTITY_KEY_FIELDS = (
    "value_definition_id",
    "effective_start_date",
    "effective_end_date",
    "override_type",
    "legislation_code",
    "legislative_data_group_id",
)

EXPECTED_REGISTRATION = {
    "root_discriminator": ROOT,
    "template_filename": DAT_FILENAME,
    "object_type": "ADF_REST",
    "allowed_override": {
        "parent_id": "ValueDefnId",
        "object_user_keys": [],
        "parent_user_key_attributes": "EffectiveStartDate,ValueDefnId",
        "post_url": (
            "/payrollCalculationValueDefinitions/"
            "<EffectiveStartDate>,<ValueDefnId>/child/AllowedOverrides"
        ),
    },
    "override_usage": {
        "parent_id": "AllowOverridesId",
        "parent_user_key_attributes": "AllowOverridesId,EffectiveStartDate",
        "foreign_key_attribute": "ValueDefnId",
        "foreign_key_user_key_attributes": "AllowOverridesId,EffectiveStartDate",
        "post_url": (
            "/payrollCalculationValueDefinitions/"
            "<EffectiveStartDate>,<ValueDefnId>/child/AllowedOverrides/"
            "<AllowOverridesId>,<EffectiveStartDate>/child/OverrideUsages"
        ),
        "patch_url": (
            OVERRIDE_USAGE_PATCH_URL
        ),
    },
}


class ContractError(ValueError):
    """A sanitized, stable contract failure code."""


def require(condition, code):
    """Raise ``ContractError(code)`` when a contract invariant is false."""
    if not condition:
        raise ContractError(code)


def _safe_text(value, code="TEXT_INVALID"):
    require(isinstance(value, str) and bool(value.strip()), code)
    require(value == value.strip(), code)
    require(not any(character in value for character in ("|", "\r", "\n", "\x00")), code)
    return value


def _identifier(value, code="ID_INVALID"):
    require(not isinstance(value, bool) and isinstance(value, (str, int)), code)
    text = str(value)
    require(text.isdigit() and 1 <= len(text) <= 18 and int(text) > 0, code)
    return text


def _iso_date(value, code="DATE_FORMAT_INVALID"):
    text = _safe_text(value, code)
    try:
        parsed = date.fromisoformat(text)
    except ValueError as error:
        raise ContractError(code) from error
    require(parsed.isoformat() == text, code)
    return text


def _safe_dat_value(value, code="FIELD_VALUE_INVALID"):
    """Return one normalized DAT cell without imposing proof-fixture values."""
    require(not isinstance(value, bool) and isinstance(value, (str, int)), code)
    return _safe_text(str(value), code)


def _validated_mutation_shape(resolved, shape_key, locked_fields, no_op_code):
    """Validate one current-metadata-derived business-field mutation shape.

    The caller supplies normalized current/requested values and current
    registration evidence.  This helper deliberately has no packaged list of
    eligible business fields: live template membership, attribute writability,
    resolver/typed-input evidence, dependencies, collisions, and read-back
    mappings decide eligibility.
    """
    require(isinstance(resolved, dict), "RESOLVED_INPUT_SHAPE")
    shape = resolved.get(shape_key)
    require(isinstance(shape, dict), "MUTATION_SHAPE_UNRESOLVED")
    require(shape.get("registration_current") is True, "MUTATION_SHAPE_UNRESOLVED")
    fingerprint = _safe_text(
        shape.get("schema_fingerprint"), "MUTATION_SHAPE_UNRESOLVED"
    )
    require(
        resolved.get("validated_registration_fingerprint") == fingerprint,
        "MUTATION_SHAPE_UNRESOLVED",
    )
    template_fields = shape.get("template_fields")
    changed_fields = shape.get("changed_fields")
    supporting_fields = shape.get("supporting_fields", [])
    field_contracts = shape.get("field_contracts")
    current_values = shape.get("current_values")
    requested_values = shape.get("requested_values")
    mappings = shape.get("readback_mappings")
    require(
        isinstance(template_fields, list)
        and template_fields
        and len(template_fields) == len(set(template_fields)),
        "MUTATION_TEMPLATE_INVALID",
    )
    require(
        isinstance(changed_fields, list)
        and changed_fields
        and len(changed_fields) == len(set(changed_fields)),
        no_op_code,
    )
    require(
        isinstance(supporting_fields, list)
        and len(supporting_fields) == len(set(supporting_fields))
        and not set(changed_fields).intersection(supporting_fields),
        "MUTATION_SHAPE_UNRESOLVED",
    )
    require(
        all(isinstance(value, dict) for value in (
            field_contracts,
            current_values,
            requested_values,
            mappings,
        )),
        "MUTATION_SHAPE_UNRESOLVED",
    )
    authored_fields = set(changed_fields) | set(supporting_fields)
    locked_fields = set(locked_fields)
    require(not authored_fields.intersection(locked_fields), "MUTATION_FIELD_LOCKED")
    for field in authored_fields:
        require(isinstance(field, str) and field in template_fields, "MUTATION_FIELD_UNSUPPORTED")
        contract = field_contracts.get(field)
        require(isinstance(contract, dict), "MUTATION_SHAPE_UNRESOLVED")
        require(
            contract.get("metadata_complete") is True
            and contract.get("template_member") is True
            and contract.get("writable") is True
            and contract.get("hidden") is False
            and contract.get("excluded_from_payload") is False
            and contract.get("resolver_or_typed_input_valid") is True,
            "MUTATION_FIELD_UNSUPPORTED",
        )
        mapping = mappings.get(field)
        require(isinstance(mapping, str) and bool(mapping.strip()), "MUTATION_READBACK_UNRESOLVED")
        require(field in requested_values, "MUTATION_REQUESTED_VALUE_MISSING")
        _safe_dat_value(requested_values[field])
    for field in changed_fields:
        require(field in current_values, "MUTATION_CURRENT_VALUE_MISSING")
        current = _safe_dat_value(current_values[field])
        requested = _safe_dat_value(requested_values[field])
        require(current != requested, no_op_code)
    require(
        shape.get("dependency_compatibility_valid") is True,
        "DEPENDENCY_CONFLICT",
    )
    collisions = shape.get("changed_business_key_collision_count")
    require(
        isinstance(collisions, int)
        and not isinstance(collisions, bool)
        and collisions >= 0,
        "MUTATION_COLLISION_EVIDENCE_INCOMPLETE",
    )
    require(collisions == 0, "MUTATION_BUSINESS_KEY_CONFLICT")
    ordered_authored = tuple(
        field for field in template_fields if field in authored_fields
    )
    require(len(ordered_authored) == len(authored_fields), "MUTATION_TEMPLATE_INVALID")
    return {
        "shape": shape,
        "changed_fields": tuple(changed_fields),
        "authored_fields": ordered_authored,
        "requested_values": requested_values,
        "readback_mappings": mappings,
        "schema_fingerprint": fingerprint,
    }


def _optional_scope_code(value):
    """Normalize an optional legislative scope without inventing a value."""
    if value is None or value == "":
        return None
    return _safe_text(value, "LEGISLATION_CODE_INVALID")


def _allowed_override_entity_key(values):
    """Return the Fusion AllowedOverrideFUK1-equivalent effective key.

    Callers must hydrate child rows with their owning parent and LDG context
    before invoking this offline helper. Prompt is intentionally excluded: the
    Fusion entity alternate key does not use it to distinguish Create rows.
    """
    require(isinstance(values, dict), "ALLOWED_OVERRIDE_KEY_SHAPE")
    return (
        _identifier(values.get("value_definition_id"), "VALUE_DEFINITION_ID_INVALID"),
        _iso_date(values.get("effective_start_date")),
        _iso_date(values.get("effective_end_date")),
        _safe_text(values.get("override_type"), "OVERRIDE_TYPE_INVALID"),
        _optional_scope_code(values.get("legislation_code")),
        _identifier(
            values.get("legislative_data_group_id"), "LDG_ID_INVALID"
        ),
    )


def validate_allowed_override_create_preflight(resolved, existing_rows):
    """Block a Create when its entity key already exists in the active parent.

    ``resolved`` and every item in ``existing_rows`` are operation-local,
    normalized read evidence. A different Prompt never makes the candidate
    unique. One match is a conflict; multiple matches are an ambiguity that
    must fail closed before preview or approval.
    """
    require(isinstance(resolved, dict), "RESOLVED_INPUT_SHAPE")
    _safe_text(resolved.get("prompt"), "PROMPT_INVALID")
    require(isinstance(existing_rows, list), "EXISTING_ROWS_SHAPE")
    candidate_key = _allowed_override_entity_key(resolved)
    matches = 0
    for row in existing_rows:
        if _allowed_override_entity_key(row) == candidate_key:
            matches += 1
    require(matches == 0, (
        "ALLOWED_OVERRIDE_ENTITY_KEY_CONFLICT"
        if matches == 1
        else "ALLOWED_OVERRIDE_ENTITY_KEY_AMBIGUOUS"
    ))
    return {
        "status": "PASS",
        "collision_count": 0,
        "prompt_part_of_entity_key": False,
        "key_fields": list(ALLOWED_OVERRIDE_ENTITY_KEY_FIELDS),
    }


def _validate_allowed_override_mutation_preflight(
    resolved,
    existing_rows,
    shape_key,
    no_op_code,
):
    """Require one exact target and one metadata-proved business-field delta.

    Nested Override Usages and prior physical slices are preservation evidence,
    not Correct eligibility blockers.  The caller must therefore supply
    complete hierarchy/timeline fingerprints so reconciliation can prove that
    the requested correction did not alter either collection.
    """
    require(isinstance(resolved, dict), "RESOLVED_INPUT_SHAPE")
    require(isinstance(existing_rows, list), "EXISTING_ROWS_SHAPE")
    target_id = _identifier(
        resolved.get("allowed_override_id"), "ALLOWED_OVERRIDE_ID_INVALID"
    )
    parent_id = _identifier(resolved.get("value_definition_id"))
    start = _iso_date(resolved.get("effective_start_date"))
    end = _iso_date(resolved.get("effective_end_date"))
    current_prompt = _safe_text(
        resolved.get("current_prompt"), "CURRENT_PROMPT_INVALID"
    )
    override_type = _safe_text(
        resolved.get("override_type"), "OVERRIDE_TYPE_INVALID"
    )
    mutation = _validated_mutation_shape(
        resolved,
        shape_key,
        (*ALLOWED_OVERRIDE_CORRECT_ROUTE_FIELDS,
         *ALLOWED_OVERRIDE_CORRECT_CONTROL_FIELDS),
        no_op_code,
    )

    matches = [
        row
        for row in existing_rows
        if _identifier(
            row.get("allowed_override_id"), "ALLOWED_OVERRIDE_ID_INVALID"
        )
        == target_id
        and _identifier(row.get("value_definition_id")) == parent_id
        and _iso_date(row.get("effective_start_date")) == start
        and _iso_date(row.get("effective_end_date")) == end
    ]
    require(len(matches) == 1, (
        "ALLOWED_OVERRIDE_TARGET_NOT_FOUND"
        if not matches
        else "ALLOWED_OVERRIDE_TARGET_AMBIGUOUS"
    ))
    target = matches[0]
    require(
        _safe_text(target.get("prompt"), "CURRENT_PROMPT_INVALID")
        == current_prompt,
        "ALLOWED_OVERRIDE_TARGET_STALE",
    )
    require(
        _safe_text(target.get("override_type"), "OVERRIDE_TYPE_INVALID")
        == override_type,
        "ALLOWED_OVERRIDE_TARGET_STALE",
    )
    usage_count = target.get("override_usage_count")
    require(
        isinstance(usage_count, int)
        and not isinstance(usage_count, bool)
        and usage_count >= 0,
        "ALLOWED_OVERRIDE_USAGE_COUNT_INVALID",
    )
    require(
        target.get("nested_usage_collection_complete") is True,
        "INCOMPLETE_READBACK",
    )
    _safe_text(
        target.get("nested_usage_fingerprint"),
        "ALLOWED_OVERRIDE_USAGE_FINGERPRINT_INCOMPLETE",
    )
    require(
        target.get("complete_timeline") is True,
        "ALLOWED_OVERRIDE_TIMELINE_INCOMPLETE",
    )
    _safe_text(
        target.get("timeline_fingerprint"),
        "ALLOWED_OVERRIDE_TIMELINE_INCOMPLETE",
    )
    require(
        target.get("dependency_compatibility_valid") is True,
        "DEPENDENCY_CONFLICT",
    )
    require(target.get("self_link_resolved") is True, "ALLOWED_OVERRIDE_LINK_MISSING")
    require(target.get("pagination_complete") is True, "INCOMPLETE_READBACK")

    return {
        "status": "PASS",
        "target_count": 1,
        "target_override_usage_count": usage_count,
        "nested_usage_fingerprint": target["nested_usage_fingerprint"],
        "timeline_fingerprint": target["timeline_fingerprint"],
        "changed_business_key_collision_count": 0,
        "changed_fields": list(mutation["changed_fields"]),
        "authored_fields": list(mutation["authored_fields"]),
        "fixture_field_allowlist_applied": False,
    }


def validate_allowed_override_correct_preflight(resolved, existing_rows):
    """Require one exact target for an in-place metadata-driven correction."""
    return _validate_allowed_override_mutation_preflight(
        resolved,
        existing_rows,
        "allowed_override_correction_shape",
        "ALLOWED_OVERRIDE_CORRECT_NO_OP",
    )


def validate_allowed_override_update_preflight(resolved, existing_rows):
    """Require one exact terminal target and an unoccupied later boundary.

    Fusion owns how an effective-dated Allowed Override field is exposed across
    the logical history.  The task therefore validates the requested boundary
    and mutation shape but does not require a new physical slice or require the
    old value to remain visible before the boundary.
    """
    result = _validate_allowed_override_mutation_preflight(
        resolved,
        existing_rows,
        "allowed_override_update_shape",
        "ALLOWED_OVERRIDE_UPDATE_NO_OP",
    )
    start, end = _normalize_effective_range(resolved)
    boundary = _iso_date(
        resolved.get("new_effective_start_date"),
        "UPDATE_DATE_FORMAT_INVALID",
    )
    require(end == "4712-12-31", "ALLOWED_OVERRIDE_NOT_OPEN_ENDED")
    require(start < boundary <= end, "UPDATE_BOUNDARY_INVALID")
    target = _select_allowed_override_lifecycle_target(resolved, existing_rows)
    require(
        target.get("selected_terminal_slice_exact") is True,
        "ALLOWED_OVERRIDE_TARGET_NOT_TERMINAL",
    )
    require(target.get("has_future_slice") is False, "ALLOWED_OVERRIDE_FUTURE_SLICE")
    require(target.get("boundary_unoccupied") is True, "UPDATE_BOUNDARY_OCCUPIED")
    return {
        **result,
        "new_effective_start_date": boundary,
        "physical_slice_count_before": target["physical_slice_count"],
        "timeline_fingerprint": target.get("timeline_fingerprint"),
        "application_scope_product_managed": True,
    }


def validate_override_usage_correct_preflight(
    resolved,
    existing_rows,
    no_op_code="OVERRIDE_USAGE_CORRECT_NO_OP",
):
    """Require one exact usage and a metadata-proved in-place correction.

    The seven current item-key values identify the existing physical usage.
    Any changed component is payload data and must never be substituted into
    ``DCCDDirCardComponentDefId``, which remains part of the old row key.
    """
    require(isinstance(resolved, dict), "RESOLVED_INPUT_SHAPE")
    require(isinstance(existing_rows, list), "EXISTING_ROWS_SHAPE")
    mutation = _validated_mutation_shape(
        resolved,
        "override_usage_mutation_shape",
        (*OVERRIDE_USAGE_MUTATION_ROUTE_FIELDS,
         *OVERRIDE_USAGE_ANCESTOR_ROUTE_FIELDS,
         *OVERRIDE_USAGE_MUTATION_CONTROL_FIELDS),
        no_op_code,
    )
    usage_id = _identifier(
        resolved.get("dir_override_usage_id"), "OVERRIDE_USAGE_ID_INVALID"
    )
    allowed_override_id = _identifier(
        resolved.get("allowed_override_id"), "ALLOWED_OVERRIDE_ID_INVALID"
    )
    start, end = _normalize_effective_range(resolved)
    _validate_override_usage_ancestor_route(resolved, start)
    current_component_id = _identifier(
        resolved.get("current_calculation_component_id"),
        "CURRENT_COMPONENT_ID_INVALID",
    )
    component_start = _iso_date(
        resolved.get("current_component_effective_start_date"),
        "COMPONENT_DATE_FORMAT_INVALID",
    )
    component_end = _iso_date(
        resolved.get("current_component_effective_end_date"),
        "COMPONENT_DATE_FORMAT_INVALID",
    )
    require(component_start <= component_end, "COMPONENT_EFFECTIVE_RANGE_INVALID")
    card_id = _identifier(
        resolved.get("calculation_card_id"), "CALCULATION_CARD_ID_INVALID"
    )
    ldg_id = _identifier(
        resolved.get("legislative_data_group_id"), "LDG_ID_INVALID"
    )
    require(resolved.get("expanded_parent_complete") is True, "INCOMPLETE_READBACK")
    require(resolved.get("exact_usage_detail_complete") is True, "INCOMPLETE_READBACK")
    require(resolved.get("pagination_complete") is True, "INCOMPLETE_READBACK")

    matches = []
    for row in existing_rows:
        if (
            _identifier(
                row.get("dir_override_usage_id"), "OVERRIDE_USAGE_ID_INVALID"
            )
            == usage_id
            and _identifier(
                row.get("allowed_override_id"), "ALLOWED_OVERRIDE_ID_INVALID"
            )
            == allowed_override_id
            and _iso_date(row.get("effective_start_date")) == start
            and _iso_date(row.get("effective_end_date")) == end
            and _identifier(
                row.get("calculation_component_id"),
                "CURRENT_COMPONENT_ID_INVALID",
            )
            == current_component_id
            and _iso_date(
                row.get("component_effective_start_date"),
                "COMPONENT_DATE_FORMAT_INVALID",
            )
            == component_start
            and _iso_date(
                row.get("component_effective_end_date"),
                "COMPONENT_DATE_FORMAT_INVALID",
            )
            == component_end
            and _identifier(
                row.get("calculation_card_id"), "CALCULATION_CARD_ID_INVALID"
            )
            == card_id
        ):
            matches.append(row)
    require(len(matches) == 1, (
        "OVERRIDE_USAGE_TARGET_NOT_FOUND"
        if not matches
        else "OVERRIDE_USAGE_TARGET_AMBIGUOUS"
    ))
    target = matches[0]
    require(_identifier(target.get("value_definition_id"))
            == _identifier(resolved.get("value_definition_id")), "PARENT_ROUTE_MISMATCH")
    require(
        _identifier(target.get("legislative_data_group_id"), "LDG_ID_INVALID")
        == ldg_id,
        "OVERRIDE_USAGE_TARGET_STALE",
    )

    component_collision_count = 0
    if "DirCardComponentDefId" in mutation["changed_fields"]:
        replacement_component_id = _identifier(
            mutation["requested_values"].get("DirCardComponentDefId"),
            "NEW_COMPONENT_ID_INVALID",
        )
        replacement_card_id = _identifier(
            resolved.get("new_component_calculation_card_id"),
            "NEW_COMPONENT_CARD_ID_INVALID",
        )
        require(card_id == replacement_card_id, "COMPONENT_CARD_MISMATCH")
        collisions = [
            row
            for row in existing_rows
            if str(row.get("dir_override_usage_id")) != usage_id
            and _identifier(
                row.get("allowed_override_id"), "ALLOWED_OVERRIDE_ID_INVALID"
            )
            == allowed_override_id
            and _identifier(
                row.get("legislative_data_group_id"), "LDG_ID_INVALID"
            )
            == ldg_id
            and _identifier(
                row.get("calculation_component_id"), "CURRENT_COMPONENT_ID_INVALID"
            )
            == replacement_component_id
        ]
        component_collision_count = len(collisions)
        require(not collisions, "OVERRIDE_USAGE_COMPONENT_CONFLICT")
    return {
        "status": "PASS",
        "target_count": 1,
        "replacement_component_collision_count": component_collision_count,
        "changed_fields": list(mutation["changed_fields"]),
        "authored_fields": list(mutation["authored_fields"]),
        "fixture_field_allowlist_applied": False,
        "item_key_fields": list(OVERRIDE_USAGE_ITEM_KEY_FIELDS),
    }


def validate_override_usage_update_preflight(resolved, existing_rows):
    """Require one open-ended usage and a metadata-proved later slice.

    Update retains the selected row's seven current item-key values and uses a
    current-template-writable business-field delta as payload. The boundary
    creates a new physical slice; it must not correct the current slice or
    overlap an already known future slice.
    """
    result = validate_override_usage_correct_preflight(
        resolved,
        existing_rows,
        no_op_code="OVERRIDE_USAGE_UPDATE_NO_OP",
    )
    start, end = _normalize_effective_range(resolved)
    boundary = _iso_date(
        resolved.get("new_effective_start_date"),
        "UPDATE_DATE_FORMAT_INVALID",
    )
    require(end == "4712-12-31", "OVERRIDE_USAGE_NOT_OPEN_ENDED")
    require(start < boundary <= end, "UPDATE_BOUNDARY_INVALID")
    require(
        resolved.get("complete_timeline") is True,
        "OVERRIDE_USAGE_TIMELINE_INCOMPLETE",
    )
    slice_count = resolved.get("physical_slice_count")
    require(
        isinstance(slice_count, int)
        and not isinstance(slice_count, bool)
        and slice_count >= 1,
        "OVERRIDE_USAGE_TIMELINE_INCOMPLETE",
    )
    _safe_text(
        resolved.get("timeline_fingerprint"),
        "OVERRIDE_USAGE_TIMELINE_INCOMPLETE",
    )
    require(
        resolved.get("selected_terminal_slice_exact") is True,
        "OVERRIDE_USAGE_TARGET_NOT_TERMINAL",
    )
    require(
        resolved.get("has_future_slice") is False,
        "OVERRIDE_USAGE_FUTURE_SLICE",
    )
    require(
        resolved.get("boundary_unoccupied") is True,
        "UPDATE_BOUNDARY_OCCUPIED",
    )
    return {
        **result,
        "new_effective_start_date": boundary,
        "creates_new_slice": True,
        "physical_slice_count_before": slice_count,
        "timeline_fingerprint": resolved["timeline_fingerprint"],
    }


def _select_override_usage_lifecycle_target(resolved, existing_rows):
    """Return one exact usage with complete current-key and timeline evidence."""
    require(isinstance(resolved, dict), "RESOLVED_INPUT_SHAPE")
    require(isinstance(existing_rows, list), "EXISTING_ROWS_SHAPE")
    usage_id = _identifier(
        resolved.get("dir_override_usage_id"), "OVERRIDE_USAGE_ID_INVALID"
    )
    allowed_override_id = _identifier(
        resolved.get("allowed_override_id"), "ALLOWED_OVERRIDE_ID_INVALID"
    )
    start, end = _normalize_effective_range(resolved)
    current_component_id = _identifier(
        resolved.get("current_calculation_component_id"),
        "CURRENT_COMPONENT_ID_INVALID",
    )
    component_start = _iso_date(
        resolved.get("current_component_effective_start_date"),
        "COMPONENT_DATE_FORMAT_INVALID",
    )
    component_end = _iso_date(
        resolved.get("current_component_effective_end_date"),
        "COMPONENT_DATE_FORMAT_INVALID",
    )
    require(component_start <= component_end, "COMPONENT_EFFECTIVE_RANGE_INVALID")
    card_id = _identifier(
        resolved.get("calculation_card_id"), "CALCULATION_CARD_ID_INVALID"
    )
    ldg_id = _identifier(
        resolved.get("legislative_data_group_id"), "LDG_ID_INVALID"
    )
    require(resolved.get("expanded_parent_complete") is True, "INCOMPLETE_READBACK")
    require(resolved.get("exact_usage_detail_complete") is True, "INCOMPLETE_READBACK")
    require(resolved.get("pagination_complete") is True, "INCOMPLETE_READBACK")

    matches = [
        row
        for row in existing_rows
        if _identifier(
            row.get("dir_override_usage_id"), "OVERRIDE_USAGE_ID_INVALID"
        ) == usage_id
        and _identifier(
            row.get("allowed_override_id"), "ALLOWED_OVERRIDE_ID_INVALID"
        ) == allowed_override_id
        and _iso_date(row.get("effective_start_date")) == start
        and _iso_date(row.get("effective_end_date")) == end
        and _identifier(
            row.get("calculation_component_id"), "CURRENT_COMPONENT_ID_INVALID"
        ) == current_component_id
        and _iso_date(
            row.get("component_effective_start_date"),
            "COMPONENT_DATE_FORMAT_INVALID",
        ) == component_start
        and _iso_date(
            row.get("component_effective_end_date"),
            "COMPONENT_DATE_FORMAT_INVALID",
        ) == component_end
        and _identifier(
            row.get("calculation_card_id"), "CALCULATION_CARD_ID_INVALID"
        ) == card_id
    ]
    require(len(matches) == 1, (
        "OVERRIDE_USAGE_TARGET_NOT_FOUND"
        if not matches
        else "OVERRIDE_USAGE_TARGET_AMBIGUOUS"
    ))
    target = matches[0]
    require(
        _identifier(target.get("legislative_data_group_id"), "LDG_ID_INVALID")
        == ldg_id,
        "OVERRIDE_USAGE_TARGET_STALE",
    )
    require(target.get("self_link_resolved") is True, "OVERRIDE_USAGE_LINK_MISSING")
    require(target.get("complete_timeline") is True, "OVERRIDE_USAGE_TIMELINE_INCOMPLETE")
    slice_count = target.get("physical_slice_count")
    require(
        isinstance(slice_count, int)
        and not isinstance(slice_count, bool)
        and slice_count >= 1,
        "OVERRIDE_USAGE_TIMELINE_INCOMPLETE",
    )
    _safe_text(
        target.get("timeline_fingerprint"),
        "OVERRIDE_USAGE_TIMELINE_INCOMPLETE",
    )
    return target


def _validate_override_usage_end_date_route(resolved):
    """Bind routing to the selected ancestors at the requested boundary.

    Ancestor physical starts may differ from each other and from the usage.
    Their histories, sibling counts, and unrelated children are not gates.
    """
    boundary = _iso_date(resolved.get("inclusive_end_date"), "END_DATE_FORMAT_INVALID")
    return _validate_override_usage_ancestor_route(resolved, boundary)


def _validate_override_usage_ancestor_route(resolved, boundary):
    """Bind an explicit parent route to a current receipt at one exact date."""
    boundary = _iso_date(boundary)
    if "ancestor_as_of_date" in resolved:
        require(
            _iso_date(resolved["ancestor_as_of_date"]) == boundary,
            "ANCESTOR_AS_OF_DATE_MISMATCH",
        )
    receipt = resolved.get("parent_route_receipt")
    require(isinstance(receipt, dict), "PARENT_ROUTE_UNRESOLVED")
    require(receipt.get("current") is True
            and receipt.get("pagination_complete") is True,
            "PARENT_ROUTE_UNRESOLVED")
    require(_iso_date(receipt.get("as_of_date")) == boundary,
            "ANCESTOR_AS_OF_DATE_MISMATCH")
    for field in ("value_definition_id", "allowed_override_id", "legislative_data_group_id"):
        require(_identifier(resolved.get(field)) == _identifier(receipt.get(field)),
                "PARENT_ROUTE_MISMATCH")
    for start_field, end_field in (
        ("effective_start_date", "effective_end_date"),
        ("parent_effective_start_date", "parent_effective_end_date"),
    ):
        require(_iso_date(receipt.get(start_field)) <= boundary
                <= _iso_date(receipt.get(end_field)), "PARENT_RANGE_MISMATCH")
    return boundary


def validate_override_usage_end_date_preflight(resolved, existing_rows):
    """Require one exact terminal open-ended usage and an inclusive boundary."""
    target = _select_override_usage_lifecycle_target(resolved, existing_rows)
    start, current_end = _normalize_effective_range(resolved)
    inclusive_end = _iso_date(
        resolved.get("inclusive_end_date"), "END_DATE_FORMAT_INVALID"
    )
    require(current_end == "4712-12-31", "OVERRIDE_USAGE_NOT_OPEN_ENDED")
    require(start <= inclusive_end < current_end, "END_DATE_BOUNDARY_INVALID")
    _validate_override_usage_end_date_route(resolved)
    require(_identifier(target.get("value_definition_id"))
            == _identifier(resolved.get("value_definition_id")), "PARENT_ROUTE_MISMATCH")
    require(
        target.get("selected_terminal_slice_exact") is True,
        "OVERRIDE_USAGE_TARGET_NOT_TERMINAL",
    )
    require(target.get("has_future_slice") is False, "OVERRIDE_USAGE_FUTURE_SLICE")
    return {
        "status": "PASS",
        "target_count": 1,
        "physical_slice_count": target["physical_slice_count"],
        "timeline_fingerprint": target["timeline_fingerprint"],
        "inclusive_end_date": inclusive_end,
        "item_key_fields": list(OVERRIDE_USAGE_ITEM_KEY_FIELDS),
    }


def validate_override_usage_delete_preflight(resolved, existing_rows):
    """Bind one exact usage history to the payload-free ZAP contract."""
    target = _select_override_usage_lifecycle_target(resolved, existing_rows)
    start, current_end = _normalize_effective_range(resolved)
    as_of = _iso_date(
        resolved.get("ancestor_as_of_date"), "ANCESTOR_AS_OF_DATE_INVALID"
    )
    require(start <= as_of <= current_end, "ANCESTOR_AS_OF_DATE_INVALID")
    _validate_override_usage_ancestor_route(resolved, as_of)
    require(
        _identifier(target.get("value_definition_id"))
        == _identifier(resolved.get("value_definition_id")),
        "PARENT_ROUTE_MISMATCH",
    )
    return {
        "status": "PASS",
        "target_count": 1,
        "physical_slice_count": target["physical_slice_count"],
        "timeline_fingerprint": target["timeline_fingerprint"],
        "ancestor_as_of_date": as_of,
        "item_key_fields": list(OVERRIDE_USAGE_ITEM_KEY_FIELDS),
        "delete_scope": "logical_history",
    }


def _select_allowed_override_lifecycle_target(
    resolved,
    existing_rows,
):
    """Return one exact current target with complete lifecycle evidence.

    Lifecycle selection records history and nested-usage topology for preview
    and reconciliation.  It does not turn the topology of the original proof
    fixture into an eligibility gate.
    """
    require(isinstance(resolved, dict), "RESOLVED_INPUT_SHAPE")
    require(isinstance(existing_rows, list), "EXISTING_ROWS_SHAPE")
    target_id = _identifier(
        resolved.get("allowed_override_id"), "ALLOWED_OVERRIDE_ID_INVALID"
    )
    parent_id = _identifier(resolved.get("value_definition_id"))
    start, end = _normalize_effective_range(resolved)
    current_prompt = _safe_text(
        resolved.get("current_prompt"), "CURRENT_PROMPT_INVALID"
    )
    override_type = _safe_text(
        resolved.get("override_type"), "OVERRIDE_TYPE_INVALID"
    )
    matches = [
        row
        for row in existing_rows
        if _identifier(
            row.get("allowed_override_id"), "ALLOWED_OVERRIDE_ID_INVALID"
        )
        == target_id
        and _identifier(row.get("value_definition_id")) == parent_id
        and _iso_date(row.get("effective_start_date")) == start
        and _iso_date(row.get("effective_end_date")) == end
    ]
    require(len(matches) == 1, (
        "ALLOWED_OVERRIDE_TARGET_NOT_FOUND"
        if not matches
        else "ALLOWED_OVERRIDE_TARGET_AMBIGUOUS"
    ))
    target = matches[0]
    require(
        _safe_text(target.get("prompt"), "CURRENT_PROMPT_INVALID")
        == current_prompt,
        "ALLOWED_OVERRIDE_TARGET_STALE",
    )
    require(
        _safe_text(target.get("override_type"), "OVERRIDE_TYPE_INVALID")
        == override_type,
        "ALLOWED_OVERRIDE_TARGET_STALE",
    )
    usage_count = target.get("override_usage_count")
    require(
        isinstance(usage_count, int)
        and not isinstance(usage_count, bool)
        and usage_count >= 0,
        "ALLOWED_OVERRIDE_USAGE_COUNT_INVALID",
    )
    require(target.get("self_link_resolved") is True, "ALLOWED_OVERRIDE_LINK_MISSING")
    require(target.get("pagination_complete") is True, "INCOMPLETE_READBACK")
    require(target.get("complete_timeline") is True, "ALLOWED_OVERRIDE_TIMELINE_INCOMPLETE")
    slice_count = target.get("physical_slice_count")
    require(
        isinstance(slice_count, int)
        and not isinstance(slice_count, bool)
        and slice_count >= 1,
        "ALLOWED_OVERRIDE_TIMELINE_INCOMPLETE",
    )
    return target


def validate_allowed_override_end_date_preflight(resolved, existing_rows):
    """Require one exact open-ended row and a valid inclusive boundary."""
    target = _select_allowed_override_lifecycle_target(resolved, existing_rows)
    start, current_end = _normalize_effective_range(resolved)
    inclusive_end = _iso_date(
        resolved.get("inclusive_end_date"), "END_DATE_FORMAT_INVALID"
    )
    require(current_end == "4712-12-31", "ALLOWED_OVERRIDE_NOT_OPEN_ENDED")
    require(start <= inclusive_end < current_end, "END_DATE_BOUNDARY_INVALID")
    return {
        "status": "PASS",
        "target_count": 1,
        "target_override_usage_count": target["override_usage_count"],
        "physical_slice_count": target["physical_slice_count"],
        "inclusive_end_date": inclusive_end,
    }


def validate_parent_end_date_preflight(resolved, existing_rows):
    """Require one exact open-ended parent and complete preservation evidence."""
    require(isinstance(resolved, dict), "RESOLVED_INPUT_SHAPE")
    require(isinstance(existing_rows, list), "EXISTING_ROWS_SHAPE")
    target_id = _identifier(
        resolved.get("value_definition_id"), "VALUE_DEFINITION_ID_INVALID"
    )
    start, current_end = _normalize_effective_range(resolved)
    inclusive_end = _iso_date(
        resolved.get("inclusive_end_date"), "END_DATE_FORMAT_INVALID"
    )
    require(current_end == "4712-12-31", "PARENT_NOT_OPEN_ENDED")
    require(start <= inclusive_end < current_end, "END_DATE_BOUNDARY_INVALID")
    matches = [
        row
        for row in existing_rows
        if _identifier(
            row.get("value_definition_id"), "VALUE_DEFINITION_ID_INVALID"
        )
        == target_id
        and _iso_date(row.get("effective_start_date")) == start
        and _iso_date(row.get("effective_end_date")) == current_end
    ]
    require(len(matches) == 1, (
        "PARENT_TARGET_NOT_FOUND" if not matches else "PARENT_TARGET_AMBIGUOUS"
    ))
    target = matches[0]
    for field, code in (
        ("pagination_complete", "INCOMPLETE_READBACK"),
        ("expanded_parent_complete", "INCOMPLETE_READBACK"),
        ("complete_timeline", "PARENT_TIMELINE_INCOMPLETE"),
        ("child_topology_complete", "PARENT_TOPOLOGY_INCOMPLETE"),
    ):
        require(target.get(field) is True, code)
    slice_count = target.get("physical_slice_count")
    require(
        isinstance(slice_count, int)
        and not isinstance(slice_count, bool)
        and slice_count >= 1,
        "PARENT_TIMELINE_INCOMPLETE",
    )
    _safe_text(target.get("target_fingerprint"), "TARGET_FINGERPRINT_MISSING")
    _safe_text(target.get("child_topology_fingerprint"), "TOPOLOGY_FINGERPRINT_MISSING")
    return {
        "status": "PASS",
        "target_count": 1,
        "physical_slice_count": slice_count,
        "inclusive_end_date": inclusive_end,
        "executable": True,
    }


def validate_allowed_override_delete_preflight(resolved, existing_rows):
    """Require one exact row and retain its complete topology for disclosure."""
    target = _select_allowed_override_lifecycle_target(resolved, existing_rows)
    return {
        "status": "PASS",
        "target_count": 1,
        "target_override_usage_count": target["override_usage_count"],
        "physical_slice_count": target["physical_slice_count"],
        "cascade_behavior_assumed": False,
        "delete_scope_product_managed": True,
    }


def _metadata(section, fields):
    return "METADATA|" + section + "|" + "|".join(fields)


def _normalize_effective_range(resolved):
    require(isinstance(resolved, dict), "RESOLVED_INPUT_SHAPE")
    start = _iso_date(resolved.get("effective_start_date"))
    end = _iso_date(resolved.get("effective_end_date"))
    require(start <= end, "EFFECTIVE_RANGE_INVALID")
    return start, end


def _normalize_common(resolved):
    start, end = _normalize_effective_range(resolved)
    return {
        "EffectiveStartDate": start,
        "EffectiveEndDate": end,
        "LegislativeDataGroupId": _identifier(
            resolved.get("legislative_data_group_id"), "LDG_ID_INVALID"
        ),
        "effectiveOf": f"RangeStartDate={start}",
        "RestAction": "POST",
    }


def _override_usage_create_fields(resolved):
    """Return the metadata-derived Create field order for Override Usage.

    The runtime-proven base row remains valid when no value set is requested.
    A supplied ``value_set_code`` is never silently discarded: it is accepted
    only with a current normalized registration/template receipt and an exact
    live TABLE-value-set lookup receipt.  The caller obtains those receipts
    through the governed read-only resolvers before invoking this offline
    helper.
    """

    require(isinstance(resolved, dict), "RESOLVED_INPUT_SHAPE")
    require(
        "value_set_id" not in resolved and "ValueSetId" not in resolved,
        "VALUE_SET_ID_UNSUPPORTED",
    )
    require(
        "ValueSetCode" not in resolved,
        "VALUE_SET_CODE_INPUT_NOT_NORMALIZED",
    )
    requested = resolved.get("value_set_code") not in (None, "")
    shape = resolved.get("override_usage_create_shape")
    require(isinstance(shape, dict), "VALUE_SET_CONTRACT_UNRESOLVED")
    require(shape.get("registration_current") is True, "VALUE_SET_CONTRACT_UNRESOLVED")
    require(
        isinstance(shape.get("schema_fingerprint"), str)
        and bool(shape["schema_fingerprint"].strip()),
        "VALUE_SET_CONTRACT_UNRESOLVED",
    )
    require(
        resolved.get("validated_registration_fingerprint")
        == shape["schema_fingerprint"],
        "VALUE_SET_CONTRACT_UNRESOLVED",
    )
    template_fields = shape.get("template_fields")
    require(
        isinstance(template_fields, list)
        and template_fields
        and all(isinstance(field, str) and field for field in template_fields)
        and len(template_fields) == len(set(template_fields)),
        "VALUE_SET_CONTRACT_UNRESOLVED",
    )
    template_fields = tuple(template_fields)
    require(
        tuple(
            field for field in template_fields
            if field in OVERRIDE_USAGE_FIELDS
        ) == OVERRIDE_USAGE_FIELDS,
        "VALUE_SET_CONTRACT_UNRESOLVED",
    )

    field_contract = shape.get("value_set_code")
    require(isinstance(field_contract, dict), "VALUE_SET_CONTRACT_UNRESOLVED")
    require(
        field_contract.get("metadata_complete") is True,
        "VALUE_SET_CONTRACT_UNRESOLVED",
    )
    require(
        all(
            isinstance(field_contract.get(name), bool)
            for name in (
                "template_member",
                "writable",
                "hidden",
                "excluded_from_payload",
                "mandatory",
            )
        ),
        "VALUE_SET_CONTRACT_UNRESOLVED",
    )

    template_member = OVERRIDE_USAGE_OPTIONAL_CREATE_FIELD in template_fields
    require(
        field_contract.get("template_member") is template_member,
        "VALUE_SET_CONTRACT_UNRESOLVED",
    )
    unsupported = (
        not template_member
        or field_contract.get("writable") is not True
        or field_contract.get("hidden") is True
        or field_contract.get("excluded_from_payload") is True
    )
    if requested:
        require(not unsupported, "VALUE_SET_CODE_UNSUPPORTED")
        require(
            field_contract.get("readback_attribute") == "ValueSetCode",
            "VALUE_SET_CONTRACT_UNRESOLVED",
        )
        lookup = field_contract.get("lookup")
        require(isinstance(lookup, dict), "VALUE_SET_LOOKUP_UNRESOLVED")
        require(lookup.get("pagination_complete") is True, "VALUE_SET_LOOKUP_UNRESOLVED")
        match_count = lookup.get("match_count")
        require(isinstance(match_count, int) and not isinstance(match_count, bool),
                "VALUE_SET_LOOKUP_UNRESOLVED")
        require(match_count != 0, "VALUE_SET_CODE_NOT_FOUND")
        require(match_count == 1, "VALUE_SET_CODE_AMBIGUOUS")
        require(lookup.get("validation_type") == "TABLE", "VALUE_SET_TYPE_INVALID")
        value_set_code = _safe_text(
            resolved.get("value_set_code"), "VALUE_SET_CODE_INVALID"
        )
        require(
            lookup.get("resolved_code") == value_set_code,
            "VALUE_SET_LOOKUP_UNRESOLVED",
        )
        return tuple(
            field for field in template_fields
            if field in {*OVERRIDE_USAGE_FIELDS, OVERRIDE_USAGE_OPTIONAL_CREATE_FIELD}
        )

    require(field_contract.get("mandatory") is not True, "VALUE_SET_CODE_REQUIRED")
    return OVERRIDE_USAGE_FIELDS


def _profile_fields(profile, resolved):
    """Return the exact field order for the normalized operation shape."""

    if profile == "create_override_usage":
        return _override_usage_create_fields(resolved)
    if profile in {"correct_allowed_override", "update_allowed_override"}:
        shape_key = (
            "allowed_override_update_shape"
            if profile == "update_allowed_override"
            else "allowed_override_correction_shape"
        )
        mutation = _validated_mutation_shape(
            resolved,
            shape_key,
            (*ALLOWED_OVERRIDE_CORRECT_ROUTE_FIELDS,
             *ALLOWED_OVERRIDE_CORRECT_CONTROL_FIELDS),
            (
                "ALLOWED_OVERRIDE_UPDATE_NO_OP"
                if profile == "update_allowed_override"
                else "ALLOWED_OVERRIDE_CORRECT_NO_OP"
            ),
        )
        return (
            *ALLOWED_OVERRIDE_CORRECT_ROUTE_FIELDS,
            *mutation["authored_fields"],
            *ALLOWED_OVERRIDE_CORRECT_CONTROL_FIELDS,
        )
    if profile in {"correct_override_usage", "update_override_usage"}:
        mutation = _validated_mutation_shape(
            resolved,
            "override_usage_mutation_shape",
            (*OVERRIDE_USAGE_MUTATION_ROUTE_FIELDS,
             *OVERRIDE_USAGE_ANCESTOR_ROUTE_FIELDS,
             *OVERRIDE_USAGE_MUTATION_CONTROL_FIELDS),
            (
                "OVERRIDE_USAGE_UPDATE_NO_OP"
                if profile == "update_override_usage"
                else "OVERRIDE_USAGE_CORRECT_NO_OP"
            ),
        )
        return (
            *OVERRIDE_USAGE_MUTATION_ROUTE_FIELDS,
            *mutation["authored_fields"],
            *OVERRIDE_USAGE_MUTATION_CONTROL_FIELDS,
            *OVERRIDE_USAGE_ANCESTOR_ROUTE_FIELDS,
        )
    return PROFILES[profile]


def expected_row(profile, resolved):
    """Return one exact row from current-operation, already-resolved inputs."""
    require(profile in PROFILES, "PROFILE_UNSUPPORTED")
    if profile == "end_date_parent":
        start, end = _normalize_effective_range(resolved)
        inclusive_end = _iso_date(
            resolved.get("inclusive_end_date"), "END_DATE_FORMAT_INVALID"
        )
        require(end == "4712-12-31", "PARENT_NOT_OPEN_ENDED")
        require(start <= inclusive_end < end, "END_DATE_BOUNDARY_INVALID")
        row = {
            "ValueDefnId": _identifier(
                resolved.get("value_definition_id"), "VALUE_DEFINITION_ID_INVALID"
            ),
            "EffectiveStartDate": start,
            "EffectiveEndDate": end,
            "effectiveOf": f"RangeMode=END_DATE;RangeEndDate={inclusive_end}",
            "RestAction": "PATCH",
        }
    elif profile == "end_date_override_usage":
        start, end = _normalize_effective_range(resolved)
        inclusive_end = _iso_date(
            resolved.get("inclusive_end_date"), "END_DATE_FORMAT_INVALID"
        )
        component_start = _iso_date(
            resolved.get("current_component_effective_start_date"),
            "COMPONENT_DATE_FORMAT_INVALID",
        )
        component_end = _iso_date(
            resolved.get("current_component_effective_end_date"),
            "COMPONENT_DATE_FORMAT_INVALID",
        )
        require(component_start <= component_end, "COMPONENT_EFFECTIVE_RANGE_INVALID")
        require(end == "4712-12-31", "OVERRIDE_USAGE_NOT_OPEN_ENDED")
        require(start <= inclusive_end < end, "END_DATE_BOUNDARY_INVALID")
        _validate_override_usage_end_date_route(resolved)
        row = {
            "DirOverrideUsageId": _identifier(
                resolved.get("dir_override_usage_id"),
                "OVERRIDE_USAGE_ID_INVALID",
            ),
            "EffectiveStartDate": start,
            "EffectiveEndDate": end,
            "DCCDDirCardComponentDefId": _identifier(
                resolved.get("current_calculation_component_id"),
                "CURRENT_COMPONENT_ID_INVALID",
            ),
            "DCCDEffectiveStartDate": component_start,
            "DCCDEffectiveEndDate": component_end,
            "DCDDirCardDefinitionId": _identifier(
                resolved.get("calculation_card_id"),
                "CALCULATION_CARD_ID_INVALID",
            ),
            "AllowOverridesId": _identifier(
                resolved.get("allowed_override_id"),
                "ALLOWED_OVERRIDE_ID_INVALID",
            ),
            "SysEffectiveDate": inclusive_end,
            "effectiveOf": f"RangeMode=END_DATE;RangeEndDate={inclusive_end}",
            "RestAction": "PATCH",
            "ValueDefnId": _identifier(resolved.get("value_definition_id")),
        }
    elif profile == "delete_override_usage":
        start, end = _normalize_effective_range(resolved)
        component_start = _iso_date(
            resolved.get("current_component_effective_start_date"),
            "COMPONENT_DATE_FORMAT_INVALID",
        )
        component_end = _iso_date(
            resolved.get("current_component_effective_end_date"),
            "COMPONENT_DATE_FORMAT_INVALID",
        )
        require(component_start <= component_end, "COMPONENT_EFFECTIVE_RANGE_INVALID")
        as_of = _iso_date(
            resolved.get("ancestor_as_of_date"), "ANCESTOR_AS_OF_DATE_INVALID"
        )
        require(start <= as_of <= end, "ANCESTOR_AS_OF_DATE_INVALID")
        _validate_override_usage_ancestor_route(resolved, as_of)
        row = {
            "DirOverrideUsageId": _identifier(
                resolved.get("dir_override_usage_id"),
                "OVERRIDE_USAGE_ID_INVALID",
            ),
            "EffectiveStartDate": start,
            "EffectiveEndDate": end,
            "DCCDDirCardComponentDefId": _identifier(
                resolved.get("current_calculation_component_id"),
                "CURRENT_COMPONENT_ID_INVALID",
            ),
            "DCCDEffectiveStartDate": component_start,
            "DCCDEffectiveEndDate": component_end,
            "DCDDirCardDefinitionId": _identifier(
                resolved.get("calculation_card_id"),
                "CALCULATION_CARD_ID_INVALID",
            ),
            "AllowOverridesId": _identifier(
                resolved.get("allowed_override_id"),
                "ALLOWED_OVERRIDE_ID_INVALID",
            ),
            "SysEffectiveDate": as_of,
            "effectiveOf": "RangeMode=ZAP",
            "RestAction": "DELETE",
            "ValueDefnId": _identifier(resolved.get("value_definition_id")),
        }
    elif profile in {"correct_override_usage", "update_override_usage"}:
        mutation = _validated_mutation_shape(
            resolved,
            "override_usage_mutation_shape",
            (*OVERRIDE_USAGE_MUTATION_ROUTE_FIELDS,
             *OVERRIDE_USAGE_ANCESTOR_ROUTE_FIELDS,
             *OVERRIDE_USAGE_MUTATION_CONTROL_FIELDS),
            (
                "OVERRIDE_USAGE_UPDATE_NO_OP"
                if profile == "update_override_usage"
                else "OVERRIDE_USAGE_CORRECT_NO_OP"
            ),
        )
        start, end = _normalize_effective_range(resolved)
        component_start = _iso_date(
            resolved.get("current_component_effective_start_date"),
            "COMPONENT_DATE_FORMAT_INVALID",
        )
        component_end = _iso_date(
            resolved.get("current_component_effective_end_date"),
            "COMPONENT_DATE_FORMAT_INVALID",
        )
        require(component_start <= component_end, "COMPONENT_EFFECTIVE_RANGE_INVALID")
        _validate_override_usage_ancestor_route(resolved, start)
        current_component_id = _identifier(
            resolved.get("current_calculation_component_id"),
            "CURRENT_COMPONENT_ID_INVALID",
        )
        if profile == "update_override_usage":
            boundary = _iso_date(
                resolved.get("new_effective_start_date"),
                "UPDATE_DATE_FORMAT_INVALID",
            )
            require(start < boundary <= end, "UPDATE_BOUNDARY_INVALID")
            effective_of = f"RangeMode=UPDATE;RangeStartDate={boundary}"
        else:
            effective_of = f"RangeMode=CORRECTION;RangeStartDate={start}"
        values = {
            "DirOverrideUsageId": _identifier(
                resolved.get("dir_override_usage_id"),
                "OVERRIDE_USAGE_ID_INVALID",
            ),
            "EffectiveStartDate": start,
            "EffectiveEndDate": end,
            "DCCDDirCardComponentDefId": current_component_id,
            "DCCDEffectiveStartDate": component_start,
            "DCCDEffectiveEndDate": component_end,
            "DCDDirCardDefinitionId": _identifier(
                resolved.get("calculation_card_id"),
                "CALCULATION_CARD_ID_INVALID",
            ),
            "AllowOverridesId": _identifier(
                resolved.get("allowed_override_id"),
                "ALLOWED_OVERRIDE_ID_INVALID",
            ),
            "effectiveOf": effective_of,
            "RestAction": "PATCH",
            "SysEffectiveDate": start,
            "ValueDefnId": _identifier(resolved.get("value_definition_id")),
        }
        values.update({
            field: _safe_dat_value(mutation["requested_values"][field])
            for field in mutation["authored_fields"]
        })
        fields = _profile_fields(profile, resolved)
        row = {field: values[field] for field in fields}
    elif profile in {"correct_allowed_override", "update_allowed_override"}:
        shape_key = (
            "allowed_override_update_shape"
            if profile == "update_allowed_override"
            else "allowed_override_correction_shape"
        )
        mutation = _validated_mutation_shape(
            resolved,
            shape_key,
            (*ALLOWED_OVERRIDE_CORRECT_ROUTE_FIELDS,
             *ALLOWED_OVERRIDE_CORRECT_CONTROL_FIELDS),
            (
                "ALLOWED_OVERRIDE_UPDATE_NO_OP"
                if profile == "update_allowed_override"
                else "ALLOWED_OVERRIDE_CORRECT_NO_OP"
            ),
        )
        start, end = _normalize_effective_range(resolved)
        values = {
            "AllowOverridesId": _identifier(
                resolved.get("allowed_override_id"), "ALLOWED_OVERRIDE_ID_INVALID"
            ),
            "EffectiveStartDate": start,
            "EffectiveEndDate": end,
            "ValueDefnId": _identifier(resolved.get("value_definition_id")),
            "effectiveOf": (
                "RangeMode=UPDATE;RangeStartDate="
                + _iso_date(
                    resolved.get("new_effective_start_date"),
                    "UPDATE_DATE_FORMAT_INVALID",
                )
                if profile == "update_allowed_override"
                else f"RangeMode=CORRECTION;RangeStartDate={start}"
            ),
            "RestAction": "PATCH",
        }
        if profile == "update_allowed_override":
            boundary = _iso_date(
                resolved.get("new_effective_start_date"),
                "UPDATE_DATE_FORMAT_INVALID",
            )
            require(start < boundary <= end, "UPDATE_BOUNDARY_INVALID")
        values.update({
            field: _safe_dat_value(mutation["requested_values"][field])
            for field in mutation["authored_fields"]
        })
        fields = _profile_fields(profile, resolved)
        row = {field: values[field] for field in fields}
    elif profile == "end_date_allowed_override":
        start, end = _normalize_effective_range(resolved)
        inclusive_end = _iso_date(
            resolved.get("inclusive_end_date"), "END_DATE_FORMAT_INVALID"
        )
        require(start <= inclusive_end < end, "END_DATE_BOUNDARY_INVALID")
        row = {
            "AllowOverridesId": _identifier(
                resolved.get("allowed_override_id"), "ALLOWED_OVERRIDE_ID_INVALID"
            ),
            "EffectiveStartDate": start,
            "EffectiveEndDate": end,
            "ValueDefnId": _identifier(resolved.get("value_definition_id")),
            "effectiveOf": f"RangeMode=END_DATE;RangeEndDate={inclusive_end}",
            "RestAction": "PATCH",
        }
    elif profile == "delete_allowed_override":
        start, end = _normalize_effective_range(resolved)
        row = {
            "AllowOverridesId": _identifier(
                resolved.get("allowed_override_id"), "ALLOWED_OVERRIDE_ID_INVALID"
            ),
            "EffectiveStartDate": start,
            "EffectiveEndDate": end,
            "ValueDefnId": _identifier(resolved.get("value_definition_id")),
            "effectiveOf": f"RangeMode=DELETE_CHANGES;RangeStartDate={start}",
            "RestAction": "DELETE",
        }
    else:
        common = _normalize_common(resolved)
    if profile == "create_allowed_override":
        row = {
            "EffectiveStartDate": common["EffectiveStartDate"],
            "EffectiveEndDate": common["EffectiveEndDate"],
            "ValueDefnId": _identifier(resolved.get("value_definition_id")),
            "OverrideType": _safe_text(
                resolved.get("override_type"), "OVERRIDE_TYPE_INVALID"
            ),
            "Prompt": _safe_text(resolved.get("prompt"), "PROMPT_INVALID"),
            "LegislativeDataGroupId": common["LegislativeDataGroupId"],
            "effectiveOf": common["effectiveOf"],
            "RestAction": common["RestAction"],
        }
    elif profile == "create_override_usage":
        values = {
            "EffectiveStartDate": common["EffectiveStartDate"],
            "EffectiveEndDate": common["EffectiveEndDate"],
            "AllowOverridesId": _identifier(resolved.get("allowed_override_id")),
            "DirCardComponentDefId": _identifier(
                resolved.get("calculation_component_id"), "COMPONENT_ID_INVALID"
            ),
            "LegislativeDataGroupId": common["LegislativeDataGroupId"],
            "effectiveOf": common["effectiveOf"],
            "RestAction": common["RestAction"],
        }
        if resolved.get("value_set_code") not in (None, ""):
            values[OVERRIDE_USAGE_OPTIONAL_CREATE_FIELD] = _safe_text(
                resolved.get("value_set_code"), "VALUE_SET_CODE_INVALID"
            )
        fields = _profile_fields(profile, resolved)
        row = {field: values[field] for field in fields}
    require(tuple(row) == _profile_fields(profile, resolved), "FIELD_ORDER_INVALID")
    return row


def render_dat(profile, resolved):
    """Render the exact UTF-8 DAT text for one registered ADF REST row."""
    row = expected_row(profile, resolved)
    fields = _profile_fields(profile, resolved)
    lines = [_metadata(ROOT, ROOT_FIELDS)]
    if profile == "end_date_parent":
        section = ROOT
    elif profile in {
        "create_allowed_override",
        "correct_allowed_override",
        "update_allowed_override",
        "end_date_allowed_override",
        "delete_allowed_override",
    }:
        lines.append(_metadata(ALLOWED_OVERRIDE, fields))
        section = ALLOWED_OVERRIDE
    else:
        lines.append(_metadata(ALLOWED_OVERRIDE, ALLOWED_OVERRIDE_HIERARCHY_FIELDS))
        lines.append(_metadata(OVERRIDE_USAGE, fields))
        section = OVERRIDE_USAGE
    directive = (
        "DELETE"
        if profile in {"delete_allowed_override", "delete_override_usage"}
        else "MERGE"
    )
    lines.append(
        directive + "|" + section + "|"
        + "|".join(row[field] for field in fields)
    )
    return "\n".join(lines) + "\n"


def validate_dat(text, profile, resolved):
    """Validate immutable DAT text against independently resolved inputs."""
    require(isinstance(text, str) and not text.startswith("\ufeff"), "DAT_ENCODING")
    require("COMMENT" not in text, "COMMENT_UNSUPPORTED")
    require(text == render_dat(profile, resolved), "DAT_CONTRACT_MISMATCH")
    result = {
        "status": "PASS",
        "profile": profile,
        "rows": 1,
        "scope": "offline_only",
        "executable": True,
    }
    return result


def validate_registration(snapshot, profile=None, resolved=None):
    """Validate a normalized current registration without accepting fixed IDs.

    The caller obtains ``snapshot`` from the governed current-environment
    metadata route. A positive registration ID is checked for shape only and is
    never compared with a packaged value. The current core Data Loader contract
    requires finder visibility; when absent, the result is a safe blocker.
    """
    require(isinstance(snapshot, dict), "REGISTRATION_SHAPE")
    usage_ancestor_route = profile in {
        "correct_override_usage", "update_override_usage", "end_date_override_usage",
        "delete_override_usage",
    }
    usage_patch_url = (
        OVERRIDE_USAGE_END_DATE_PATCH_URL
        if usage_ancestor_route else OVERRIDE_USAGE_PATCH_URL
    )
    for field in ("root_discriminator", "template_filename", "object_type"):
        require(snapshot.get(field) == EXPECTED_REGISTRATION[field], "REGISTRATION_DRIFT")
    _identifier(snapshot.get("registered_business_object_id"), "REGISTRATION_ID_INVALID")
    require(snapshot.get("finder_visible") is True, "REGISTERED_BO_DISCOVERY_UNAVAILABLE")
    if profile == "end_date_parent":
        root = snapshot.get("root")
        require(isinstance(root, dict), "REGISTRATION_DRIFT")
        require(
            root.get("object_user_key_attributes") == ROOT_USER_KEY_ATTRIBUTES,
            "REGISTRATION_DRIFT",
        )
        require(root.get("patch_url") == ROOT_PATCH_URL, "REGISTRATION_DRIFT")
        template_fields = root.get("template_fields")
        require(
            isinstance(template_fields, list)
            and tuple(field for field in template_fields if field in ROOT_FIELDS)
            == ROOT_FIELDS,
            "REGISTRATION_DRIFT",
        )
        excluded = root.get("exclude_in_payload")
        require(
            isinstance(excluded, list)
            and ROOT_END_DATE_EXCLUDED_FIELDS.issubset(excluded),
            "REGISTRATION_DRIFT",
        )
    if profile != "end_date_parent":
        for section in ("allowed_override", "override_usage"):
            actual = snapshot.get(section)
            expected = dict(EXPECTED_REGISTRATION[section])
            if section == "override_usage":
                if usage_ancestor_route:
                    expected["patch_url"] = usage_patch_url
                elif profile in {
                    "create_override_usage", "create_allowed_override",
                    "correct_allowed_override", "update_allowed_override",
                    "end_date_allowed_override", "delete_allowed_override",
                }:
                    # A route this operation does not call must not block it.
                    expected.pop("patch_url")
            require(isinstance(actual, dict), "REGISTRATION_DRIFT")
            require(
                {key: actual.get(key) for key in expected} == expected,
                "REGISTRATION_DRIFT",
            )
            if section == "allowed_override" and profile in {
                "correct_allowed_override",
                "update_allowed_override",
                "end_date_allowed_override",
                "delete_allowed_override",
            }:
                require(
                    actual.get("patch_url") == ALLOWED_OVERRIDE_PATCH_URL,
                    "REGISTRATION_DRIFT",
                )
            if section == "override_usage" and profile in {
                "correct_override_usage",
                "update_override_usage",
                "end_date_override_usage",
                "delete_override_usage",
            }:
                require(
                    actual.get("patch_url") == usage_patch_url,
                    "REGISTRATION_DRIFT",
                )
    if usage_ancestor_route:
        usage = snapshot["override_usage"]
        require(usage.get("sys_effective_date_supported") is True, "REGISTRATION_DRIFT")
        template_fields = usage.get("template_fields")
        excluded = usage.get("exclude_in_payload")
        required_fields = set(OVERRIDE_USAGE_END_DATE_FIELDS)
        require(
            isinstance(template_fields, list)
            and all(isinstance(field, str) and field.strip() == field and field
                    for field in template_fields)
            and len(template_fields) == len(set(template_fields))
            and required_fields.issubset(template_fields),
            "REGISTRATION_DRIFT",
        )
        parent_route = snapshot.get("explicit_parent_routing", {})
        require(isinstance(parent_route, dict)
                and parent_route.get("attribute_map_key_reference_type") == "FOREIGN_KEY"
                and parent_route.get("omitted_from_payload") is True,
                "EXPLICIT_PARENT_ROUTE_UNPROVEN")
        require(
            isinstance(excluded, list)
            and {*OVERRIDE_USAGE_MUTATION_ROUTE_FIELDS, "SysEffectiveDate"}.issubset(excluded),
            "REGISTRATION_DRIFT",
        )
        if profile in {"correct_override_usage", "update_override_usage"}:
            require(isinstance(resolved, dict), "RESOLVED_INPUT_SHAPE")
            fingerprint = _safe_text(snapshot.get("schema_fingerprint"), "REGISTRATION_DRIFT")
            require(resolved.get("validated_registration_fingerprint") == fingerprint,
                    "REGISTRATION_DRIFT")
            fields = _profile_fields(profile, resolved)
            shape = resolved["override_usage_mutation_shape"]
            require(shape["template_fields"] == template_fields
                    and set(fields).issubset(template_fields), "REGISTRATION_DRIFT")
            authored = set(fields) - set(OVERRIDE_USAGE_MUTATION_ROUTE_FIELDS) \
                - set(OVERRIDE_USAGE_MUTATION_CONTROL_FIELDS) \
                - set(OVERRIDE_USAGE_ANCESTOR_ROUTE_FIELDS)
            require(not authored.intersection(excluded), "MUTATION_FIELD_UNSUPPORTED")
    result = {
        "status": "PASS",
        "route": "registered_adf_rest_via_core_data_loader",
    }
    if profile in {"end_date_parent", "end_date_override_usage"}:
        result.update({
            "executable": True,
            "expected_method": "PATCH",
            "expected_payload": {},
        })
    if profile == "delete_override_usage":
        result.update({
            "executable": True,
            "expected_method": "DELETE",
            "expected_payload_omitted": True,
            "expected_effective_of": "RangeMode=ZAP",
        })
    if profile == "create_override_usage":
        fingerprint = snapshot.get("schema_fingerprint")
        require(
            isinstance(fingerprint, str) and bool(fingerprint.strip()),
            "REGISTRATION_DRIFT",
        )
        shape = snapshot.get("override_usage_create_shape")
        require(isinstance(shape, dict), "REGISTRATION_DRIFT")
        require(
            shape.get("registration_current") is True
            and shape.get("schema_fingerprint") == fingerprint,
            "REGISTRATION_DRIFT",
        )
        result.update({
            "schema_fingerprint": fingerprint,
            "override_usage_create_shape": shape,
        })
    return result


def _loader_succeeded(evidence):
    return (
        evidence.get("loader_terminal") is True
        and evidence.get("loaded_rows") == 1
        and evidence.get("failed_rows") == 0
        and evidence.get("submission_count") == 1
    )


def reconcile_allowed_override(evidence):
    """Require one exact newly created Allowed Override in expanded readback."""
    require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    require(_loader_succeeded(evidence), "LOADER_RESULT_UNPROVEN")
    require(evidence.get("expanded_parent_complete") is True, "INCOMPLETE_READBACK")
    require(evidence.get("matching_allowed_override_count") == 1, "READBACK_MISMATCH")
    require(evidence.get("requested_values_match") is True, "READBACK_MISMATCH")
    return {"status": "PASS", "operation": "create_allowed_override"}


def reconcile_override_usage(evidence):
    """Require one exact nested usage while preserving its ancestors."""
    require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    require(_loader_succeeded(evidence), "LOADER_RESULT_UNPROVEN")
    require(evidence.get("expanded_parent_complete") is True, "INCOMPLETE_READBACK")
    require(evidence.get("parent_preserved") is True, "ANCESTOR_DRIFT")
    require(evidence.get("allowed_override_preserved") is True, "ANCESTOR_DRIFT")
    require(evidence.get("matching_override_usage_count") == 1, "READBACK_MISMATCH")
    require(evidence.get("requested_values_match") is True, "READBACK_MISMATCH")
    require("expected_value_set_code" in evidence, "INCOMPLETE_READBACK")
    require("observed_value_set_code" in evidence, "INCOMPLETE_READBACK")
    expected_value_set_code = evidence["expected_value_set_code"]
    if expected_value_set_code is not None:
        expected_value_set_code = _safe_text(
            expected_value_set_code, "READBACK_MISMATCH"
        )
    require(
        evidence["observed_value_set_code"] == expected_value_set_code,
        "READBACK_MISMATCH",
    )
    return {"status": "PASS", "operation": "create_override_usage"}


def reconcile_override_usage_correct(evidence):
    """Require one metadata-proved correction on the same physical usage."""
    require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    require(
        all(type(evidence.get(field)) is int
            for field in ("loaded_rows", "failed_rows", "submission_count"))
        and _loader_succeeded(evidence),
        "LOADER_RESULT_UNPROVEN",
    )
    require(evidence.get("expanded_parent_complete") is True, "INCOMPLETE_READBACK")
    require(evidence.get("exact_usage_detail_complete") is True, "INCOMPLETE_READBACK")
    require(type(evidence.get("target_before_count")) is int
            and evidence["target_before_count"] == 1, "BASELINE_MISMATCH")
    require(type(evidence.get("target_after_count")) is int
            and evidence["target_after_count"] == 1, "READBACK_MISMATCH")
    require(evidence.get("requested_changed_fields_match") is True, "READBACK_MISMATCH")
    require(evidence.get("omitted_fields_unchanged") is True, "READBACK_MISMATCH")
    for field in (
        "same_override_usage_record",
        "effective_start_date_unchanged",
        "effective_end_date_unchanged",
        "parent_unchanged",
        "allowed_override_unchanged",
        "other_allowed_overrides_unchanged",
        "sibling_usages_unchanged",
        "nested_and_exact_root_detail_agree",
        "unrelated_collections_unchanged",
        "pagination_complete",
    ):
        require(evidence.get(field) is True, "READBACK_MISMATCH")
    return {"status": "PASS", "operation": "correct_override_usage"}


def reconcile_override_usage_update(evidence):
    """Require a later metadata-proved slice and preserved surrounding scope."""
    require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    require(
        all(type(evidence.get(field)) is int
            for field in ("loaded_rows", "failed_rows", "submission_count"))
        and _loader_succeeded(evidence),
        "LOADER_RESULT_UNPROVEN",
    )
    require(evidence.get("expanded_parent_complete") is True, "INCOMPLETE_READBACK")
    require(evidence.get("exact_usage_detail_complete") is True, "INCOMPLETE_READBACK")
    require(type(evidence.get("target_before_boundary_count")) is int
            and evidence["target_before_boundary_count"] == 1, "BASELINE_MISMATCH")
    require(type(evidence.get("target_on_boundary_count")) is int
            and evidence["target_on_boundary_count"] == 1, "READBACK_MISMATCH")
    require(evidence.get("prior_state_matches_before_boundary") is True,
            "BASELINE_MISMATCH")
    require(evidence.get("requested_changed_fields_match_on_boundary") is True,
            "READBACK_MISMATCH")
    require(evidence.get("omitted_fields_unchanged") is True, "READBACK_MISMATCH")
    for field in (
        "selected_usage_identity_preserved",
        "old_slice_ends_day_before_boundary",
        "new_slice_starts_on_boundary",
        "new_slice_open_ended",
        "parent_and_allowed_override_unchanged",
        "sibling_usages_unchanged",
        "usage_count_unchanged",
        "timeline_fingerprint_unchanged",
        "nested_and_exact_root_detail_agree",
        "pagination_complete",
    ):
        require(evidence.get(field) is True, "READBACK_MISMATCH")
    return {"status": "PASS", "operation": "update_override_usage"}


def reconcile_override_usage_end_date(evidence):
    """Require date-bound physical-slice counts and unchanged surrounding state."""
    require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    require(
        all(type(evidence.get(field)) is int
            for field in ("loaded_rows", "failed_rows", "submission_count"))
        and _loader_succeeded(evidence),
        "LOADER_RESULT_UNPROVEN",
    )
    require(evidence.get("expanded_parent_complete") is True, "INCOMPLETE_READBACK")
    require(evidence.get("exact_usage_detail_complete") is True, "INCOMPLETE_READBACK")
    start = _iso_date(evidence.get("effective_start_date"), "INCOMPLETE_READBACK")
    boundary = _iso_date(evidence.get("inclusive_end_date"), "INCOMPLETE_READBACK")
    require(start <= boundary < "4712-12-31", "END_DATE_BOUNDARY_INVALID")
    # Counts identify the selected physical slice, not an earlier slice of the
    # same logical usage. A slice ended on its start day was absent the day before.
    expected_before = 0 if start == boundary else 1
    for field, expected, code in (
        ("target_before_boundary_count", expected_before, "BASELINE_MISMATCH"),
        ("target_on_boundary_count", 1, "READBACK_MISMATCH"),
        ("target_after_boundary_count", 0, "READBACK_MISMATCH"),
    ):
        require(type(evidence.get(field)) is int and evidence[field] == expected, code)
    slice_count_before = evidence.get("physical_slice_count_before")
    require(
        isinstance(slice_count_before, int)
        and not isinstance(slice_count_before, bool)
        and slice_count_before >= 1,
        "BASELINE_MISMATCH",
    )
    require(
        type(evidence.get("physical_slice_count_after")) is int
        and evidence["physical_slice_count_after"] == slice_count_before,
        "READBACK_MISMATCH",
    )
    require(evidence.get("effective_end_date_matches") is True, "READBACK_MISMATCH")
    for field in (
        "same_physical_usage_through_boundary",
        "parent_and_allowed_override_unchanged",
        "sibling_usages_unchanged",
        "prior_timeline_slices_unchanged",
        "omitted_fields_unchanged",
        "unrelated_collections_unchanged",
        "nested_and_exact_root_detail_agree",
        "pagination_complete",
    ):
        require(evidence.get(field) is True, "READBACK_MISMATCH")
    return {"status": "PASS", "operation": "end_date_override_usage"}


def reconcile_override_usage_delete(evidence):
    """Require full target-history absence and unchanged surrounding state."""
    require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    require(
        all(
            type(evidence.get(field)) is int
            for field in ("loaded_rows", "failed_rows", "submission_count")
        )
        and _loader_succeeded(evidence),
        "LOADER_RESULT_UNPROVEN",
    )
    require(evidence.get("expanded_parent_complete") is True, "INCOMPLETE_READBACK")
    require(evidence.get("exact_usage_detail_complete") is True, "INCOMPLETE_READBACK")
    before = evidence.get("physical_slice_count_before")
    require(
        isinstance(before, int) and not isinstance(before, bool) and before >= 1,
        "BASELINE_MISMATCH",
    )
    for field in (
        "nested_target_after_count",
        "exact_id_target_after_count",
        "physical_slice_count_after",
    ):
        require(
            type(evidence.get(field)) is int and evidence[field] == 0,
            "READBACK_MISMATCH",
        )
    for field in (
        "parent_unchanged",
        "allowed_override_unchanged",
        "sibling_usages_unchanged",
        "unrelated_collections_unchanged",
        "owner_nested_collection_complete",
        "exact_id_collection_complete",
        "pagination_complete",
    ):
        require(evidence.get(field) is True, "READBACK_MISMATCH")
    return {
        "status": "PASS",
        "operation": "delete_override_usage",
        "observed_delete_scope": "logical_history",
        "pre_delete_physical_slice_count": before,
    }


def reconcile_allowed_override_correct(evidence):
    """Require one exact metadata-proved in-place correction and no scope drift."""
    require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    require(_loader_succeeded(evidence), "LOADER_RESULT_UNPROVEN")
    require(evidence.get("expanded_parent_complete") is True, "INCOMPLETE_READBACK")
    require(evidence.get("requested_changed_fields_match") is True, "READBACK_MISMATCH")
    require(evidence.get("omitted_fields_unchanged") is True, "READBACK_MISMATCH")
    for field in (
        "same_physical_record",
        "effective_start_date_unchanged",
        "effective_end_date_unchanged",
        "parent_unchanged",
        "other_allowed_overrides_unchanged",
        "unrelated_child_counts_unchanged",
        "nested_usage_fingerprint_unchanged",
        "timeline_fingerprint_unchanged",
        "pagination_complete",
    ):
        require(evidence.get(field) is True, "READBACK_MISMATCH")
    usage_count_before = evidence.get("override_usage_count_before")
    usage_count_after = evidence.get("override_usage_count_after")
    require(
        isinstance(usage_count_before, int)
        and not isinstance(usage_count_before, bool)
        and usage_count_before >= 0,
        "BASELINE_MISMATCH",
    )
    require(usage_count_after == usage_count_before, "READBACK_MISMATCH")
    return {"status": "PASS", "operation": "correct_allowed_override"}


def reconcile_allowed_override_update(evidence):
    """Reconcile the requested delta and report Fusion's application scope."""
    require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    require(_loader_succeeded(evidence), "LOADER_RESULT_UNPROVEN")
    require(evidence.get("expanded_parent_complete") is True, "INCOMPLETE_READBACK")
    require(evidence.get("target_before_boundary_count") == 1, "BASELINE_MISMATCH")
    require(evidence.get("target_on_boundary_count") == 1, "READBACK_MISMATCH")
    require(
        evidence.get("requested_changed_fields_match_on_boundary") is True,
        "READBACK_MISMATCH",
    )
    require(evidence.get("omitted_fields_unchanged") is True, "READBACK_MISMATCH")
    for field in (
        "parent_unchanged",
        "other_allowed_overrides_unchanged",
        "unrelated_child_counts_unchanged",
        "nested_usage_fingerprint_unchanged",
        "pagination_complete",
    ):
        require(evidence.get(field) is True, "READBACK_MISMATCH")
    prior_preserved = evidence.get("prior_state_matches_before_boundary") is True
    new_visible_before = (
        evidence.get("requested_changed_fields_match_before_boundary") is True
    )
    require(prior_preserved != new_visible_before, "UPDATE_SCOPE_UNRESOLVED")
    observed_scope = "boundary_only" if prior_preserved else "logical_history"
    return {
        "status": "PASS",
        "operation": "update_allowed_override",
        "observed_update_scope": observed_scope,
    }


def reconcile_allowed_override_end_date(evidence):
    """Require inclusive-boundary retention and post-boundary absence."""
    require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    require(_loader_succeeded(evidence), "LOADER_RESULT_UNPROVEN")
    require(evidence.get("expanded_parent_complete") is True, "INCOMPLETE_READBACK")
    require(evidence.get("target_before_boundary_count") == 1, "BASELINE_MISMATCH")
    slice_count_before = evidence.get("physical_slice_count_before")
    require(
        isinstance(slice_count_before, int)
        and not isinstance(slice_count_before, bool)
        and slice_count_before >= 1,
        "BASELINE_MISMATCH",
    )
    require(evidence.get("target_on_boundary_count") == 1, "READBACK_MISMATCH")
    require(evidence.get("target_after_boundary_count") == 0, "READBACK_MISMATCH")
    require(
        evidence.get("physical_slice_count_after") == slice_count_before,
        "READBACK_MISMATCH",
    )
    require(evidence.get("effective_end_date_matches") is True, "READBACK_MISMATCH")
    for field in (
        "same_physical_record_through_boundary",
        "parent_unchanged",
        "other_allowed_overrides_unchanged",
        "unrelated_child_counts_unchanged",
        "prior_timeline_slices_unchanged",
        "nested_usage_fingerprint_through_boundary_unchanged",
        "pagination_complete",
    ):
        require(evidence.get(field) is True, "READBACK_MISMATCH")
    usage_count_before = evidence.get("override_usage_count_before")
    require(
        isinstance(usage_count_before, int)
        and not isinstance(usage_count_before, bool)
        and usage_count_before >= 0,
        "BASELINE_MISMATCH",
    )
    require(
        evidence.get("override_usage_count_on_boundary") == usage_count_before,
        "READBACK_MISMATCH",
    )
    return {"status": "PASS", "operation": "end_date_allowed_override"}


def reconcile_parent_end_date(evidence):
    """Require loader success plus inclusive parent boundary reconciliation."""
    require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    require(_loader_succeeded(evidence), "LOADER_RESULT_UNPROVEN")
    require(evidence.get("expanded_parent_complete") is True, "INCOMPLETE_READBACK")
    require(evidence.get("target_before_boundary_count") == 1, "BASELINE_MISMATCH")
    require(evidence.get("target_on_boundary_count") == 1, "READBACK_MISMATCH")
    require(evidence.get("target_after_boundary_count") == 0, "READBACK_MISMATCH")
    slice_count_before = evidence.get("physical_slice_count_before")
    require(
        isinstance(slice_count_before, int)
        and not isinstance(slice_count_before, bool)
        and slice_count_before >= 1,
        "BASELINE_MISMATCH",
    )
    require(
        evidence.get("physical_slice_count_after") == slice_count_before,
        "READBACK_MISMATCH",
    )
    require(evidence.get("effective_end_date_matches") is True, "READBACK_MISMATCH")
    for field in (
        "same_physical_record_through_boundary",
        "parent_configuration_unchanged",
        "prior_timeline_slices_unchanged",
        "child_topology_through_boundary_unchanged",
        "surrounding_parents_unchanged",
        "pagination_complete",
    ):
        require(evidence.get(field) is True, "READBACK_MISMATCH")
    return {
        "status": "PASS",
        "operation": "end_date_parent",
        "end_date_verified": True,
    }


def reconcile_allowed_override_delete(evidence):
    """Report Fusion's observed Delete scope while retaining the parent."""
    require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    require(_loader_succeeded(evidence), "LOADER_RESULT_UNPROVEN")
    require(evidence.get("expanded_parent_complete") is True, "INCOMPLETE_READBACK")
    require(evidence.get("target_before_count") == 1, "BASELINE_MISMATCH")
    former_count = evidence.get("target_at_former_start_count")
    later_count = evidence.get("target_at_later_date_count")
    for count in (former_count, later_count):
        require(
            isinstance(count, int) and not isinstance(count, bool) and count >= 0,
            "INCOMPLETE_READBACK",
        )
    usage_count_before = evidence.get("override_usage_count_before")
    slice_count_before = evidence.get("physical_slice_count_before")
    require(
        isinstance(usage_count_before, int)
        and not isinstance(usage_count_before, bool)
        and usage_count_before >= 0,
        "BASELINE_MISMATCH",
    )
    require(
        isinstance(slice_count_before, int)
        and not isinstance(slice_count_before, bool)
        and slice_count_before >= 1,
        "BASELINE_MISMATCH",
    )
    for field in (
        "parent_preserved",
        "parent_scalar_configuration_unchanged",
        "unrelated_collections_unchanged",
        "pagination_complete",
    ):
        require(evidence.get(field) is True, "READBACK_MISMATCH")
    if former_count == 0 and later_count == 0:
        observed_scope = "logical_history_absent_at_sampled_dates"
    elif former_count == 0:
        observed_scope = "selected_start_absent_later_history_present"
    else:
        observed_scope = "target_visible_after_loader_success"
    return {
        "status": "PASS",
        "operation": "delete_allowed_override",
        "observed_delete_scope": observed_scope,
        "pre_delete_override_usage_count": usage_count_before,
        "pre_delete_physical_slice_count": slice_count_before,
    }


def _read_json(path):
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    require(isinstance(value, dict), "JSON_OBJECT_REQUIRED")
    return value


def _read_items(path):
    value = _read_json(path)
    items = value.get("items")
    require(isinstance(items, list), "EXISTING_ROWS_SHAPE")
    return items


def main():
    """Expose non-mutating validation and reconciliation commands."""
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    check = commands.add_parser("validate-dat")
    check.add_argument("--profile", required=True, choices=sorted(PROFILES))
    check.add_argument("--dat", required=True)
    check.add_argument("--resolved", required=True)

    registration = commands.add_parser("validate-registration")
    registration.add_argument("--snapshot", required=True)
    registration.add_argument("--profile", choices=sorted(PROFILES))
    registration.add_argument("--resolved", help="Required for Override Usage Correct/Update metadata binding")

    preflight = commands.add_parser("validate-allowed-override-create")
    preflight.add_argument("--resolved", required=True)
    preflight.add_argument("--existing", required=True)

    correct_preflight = commands.add_parser("validate-allowed-override-correct")
    correct_preflight.add_argument("--resolved", required=True)
    correct_preflight.add_argument("--existing", required=True)

    update_preflight = commands.add_parser("validate-allowed-override-update")
    update_preflight.add_argument("--resolved", required=True)
    update_preflight.add_argument("--existing", required=True)

    usage_correct_preflight = commands.add_parser("validate-override-usage-correct")
    usage_correct_preflight.add_argument("--resolved", required=True)
    usage_correct_preflight.add_argument("--existing", required=True)

    usage_update_preflight = commands.add_parser("validate-override-usage-update")
    usage_update_preflight.add_argument("--resolved", required=True)
    usage_update_preflight.add_argument("--existing", required=True)

    usage_end_date_preflight = commands.add_parser("validate-override-usage-end-date")
    usage_end_date_preflight.add_argument("--resolved", required=True)
    usage_end_date_preflight.add_argument("--existing", required=True)

    usage_delete_preflight = commands.add_parser("validate-override-usage-delete")
    usage_delete_preflight.add_argument("--resolved", required=True)
    usage_delete_preflight.add_argument("--existing", required=True)

    end_date_preflight = commands.add_parser("validate-allowed-override-end-date")
    end_date_preflight.add_argument("--resolved", required=True)
    end_date_preflight.add_argument("--existing", required=True)

    parent_end_date_preflight = commands.add_parser("validate-parent-end-date")
    parent_end_date_preflight.add_argument("--resolved", required=True)
    parent_end_date_preflight.add_argument("--existing", required=True)

    delete_preflight = commands.add_parser("validate-allowed-override-delete")
    delete_preflight.add_argument("--resolved", required=True)
    delete_preflight.add_argument("--existing", required=True)

    reconcile = commands.add_parser("reconcile")
    reconcile.add_argument("--profile", required=True, choices=sorted(PROFILES))
    reconcile.add_argument("--evidence", required=True)

    args = parser.parse_args()
    try:
        if args.command == "validate-dat":
            result = validate_dat(
                Path(args.dat).read_text(encoding="utf-8"),
                args.profile,
                _read_json(args.resolved),
            )
        elif args.command == "validate-registration":
            result = validate_registration(
                _read_json(args.snapshot), args.profile,
                _read_json(args.resolved) if args.resolved else None,
            )
        elif args.command == "validate-allowed-override-create":
            result = validate_allowed_override_create_preflight(
                _read_json(args.resolved),
                _read_items(args.existing),
            )
        elif args.command == "validate-allowed-override-correct":
            result = validate_allowed_override_correct_preflight(
                _read_json(args.resolved),
                _read_items(args.existing),
            )
        elif args.command == "validate-allowed-override-update":
            result = validate_allowed_override_update_preflight(
                _read_json(args.resolved),
                _read_items(args.existing),
            )
        elif args.command == "validate-override-usage-correct":
            result = validate_override_usage_correct_preflight(
                _read_json(args.resolved),
                _read_items(args.existing),
            )
        elif args.command == "validate-override-usage-update":
            result = validate_override_usage_update_preflight(
                _read_json(args.resolved),
                _read_items(args.existing),
            )
        elif args.command == "validate-override-usage-end-date":
            result = validate_override_usage_end_date_preflight(
                _read_json(args.resolved),
                _read_items(args.existing),
            )
        elif args.command == "validate-override-usage-delete":
            result = validate_override_usage_delete_preflight(
                _read_json(args.resolved),
                _read_items(args.existing),
            )
        elif args.command == "validate-allowed-override-end-date":
            result = validate_allowed_override_end_date_preflight(
                _read_json(args.resolved),
                _read_items(args.existing),
            )
        elif args.command == "validate-parent-end-date":
            result = validate_parent_end_date_preflight(
                _read_json(args.resolved),
                _read_items(args.existing),
            )
        elif args.command == "validate-allowed-override-delete":
            result = validate_allowed_override_delete_preflight(
                _read_json(args.resolved),
                _read_items(args.existing),
            )
        elif args.profile == "end_date_parent":
            result = reconcile_parent_end_date(_read_json(args.evidence))
        elif args.profile == "create_allowed_override":
            result = reconcile_allowed_override(_read_json(args.evidence))
        elif args.profile == "correct_allowed_override":
            result = reconcile_allowed_override_correct(_read_json(args.evidence))
        elif args.profile == "update_allowed_override":
            result = reconcile_allowed_override_update(_read_json(args.evidence))
        elif args.profile == "end_date_allowed_override":
            result = reconcile_allowed_override_end_date(_read_json(args.evidence))
        elif args.profile == "delete_allowed_override":
            result = reconcile_allowed_override_delete(_read_json(args.evidence))
        elif args.profile == "correct_override_usage":
            result = reconcile_override_usage_correct(_read_json(args.evidence))
        elif args.profile == "update_override_usage":
            result = reconcile_override_usage_update(_read_json(args.evidence))
        elif args.profile == "end_date_override_usage":
            result = reconcile_override_usage_end_date(_read_json(args.evidence))
        elif args.profile == "delete_override_usage":
            result = reconcile_override_usage_delete(_read_json(args.evidence))
        else:
            result = reconcile_override_usage(_read_json(args.evidence))
    except (ContractError, OSError, UnicodeError, json.JSONDecodeError) as error:
        result = {
            "status": "FAILED",
            "code": str(error) if isinstance(error, ContractError) else "INVALID_INPUT",
        }
    print(json.dumps(result, sort_keys=True))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
