"""Deterministic offline checks for Value Definition Group mutations.

Canonical policy lives in ``../ora-resource``. Governed callers must resolve
the selected Legislative Data Group and the current registered business object
before using this helper. It renders and validates the runtime-proven flat-root
Create, Name Edit, and Delete DAT contracts and reconciles normalized
loader/REST evidence.

This module performs no network, authentication, token-cache, archive upload,
Data Loader initiation, polling, approval, or filesystem write operation.
Exceptions contain stable codes and never echo supplied business values.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path


ROOT = "payrollValueDefinitionGroups"
DAT_FILENAME = "payrollValueDefinitionGroups.dat"
CREATE_FIELDS = (
    "BaseName",
    "LegislativeDataGroupId",
    "Name",
    "RestAction",
)
FIELDS = CREATE_FIELDS
DELETE_FIELDS = ("ValueGroupId", "RestAction")
DELETE_KEY_ATTRIBUTES = DELETE_FIELDS
EDIT_FIELDS = ("ValueGroupId", "Name", "RestAction")
MANDATORY_ON_CREATE = frozenset(("BaseName", "LegislativeDataGroupId", "Name"))
USER_KEY_ATTRIBUTES = (
    "BaseName",
    "LegislationCode",
    "LegislativeDataGroupId",
)


class ContractError(ValueError):
    """A sanitized, stable contract failure code."""


def require(condition, code):
    """Raise ``ContractError(code)`` when a contract invariant is false."""
    if not condition:
        raise ContractError(code)


def _safe_text(value, code):
    require(isinstance(value, str) and bool(value.strip()), code)
    require(value == value.strip() and len(value) <= 120, code)
    require(not any(char in value for char in ("|", "\r", "\n", "\x00")), code)
    return value


def _identifier(value, code="LDG_ID_INVALID"):
    require(not isinstance(value, bool) and isinstance(value, (str, int)), code)
    text = str(value)
    require(text.isdigit() and 1 <= len(text) <= 18 and int(text) > 0, code)
    return text


def expected_row(resolved):
    """Return the exact row from current-operation, already-resolved inputs."""
    require(isinstance(resolved, dict), "RESOLVED_INPUT_SHAPE")
    row = {
        "BaseName": _safe_text(resolved.get("base_name"), "BASE_NAME_INVALID"),
        "LegislativeDataGroupId": _identifier(
            resolved.get("legislative_data_group_id")
        ),
        "Name": _safe_text(resolved.get("name"), "NAME_INVALID"),
        "RestAction": "POST",
    }
    require(tuple(row) == FIELDS, "FIELD_ORDER_INVALID")
    return row


def render_dat(resolved):
    """Render the exact UTF-8 DAT text for one registered flat-root row."""
    row = expected_row(resolved)
    return (
        "METADATA|" + ROOT + "|" + "|".join(FIELDS) + "\n"
        + "MERGE|" + ROOT + "|" + "|".join(row[field] for field in FIELDS) + "\n"
    )


def expected_delete_row(resolved):
    """Return the exact destructive row from an already resolved target."""
    require(isinstance(resolved, dict), "RESOLVED_INPUT_SHAPE")
    row = {
        "ValueGroupId": _identifier(
            resolved.get("value_group_id"), "VALUE_GROUP_ID_INVALID"
        ),
        "RestAction": "DELETE",
    }
    require(tuple(row) == DELETE_FIELDS, "FIELD_ORDER_INVALID")
    return row


def render_delete_dat(resolved):
    """Render one permanent non-date-effective registered-root Delete row."""
    row = expected_delete_row(resolved)
    return (
        "METADATA|" + ROOT + "|" + "|".join(DELETE_FIELDS) + "\n"
        + "DELETE|" + ROOT + "|"
        + "|".join(row[field] for field in DELETE_FIELDS) + "\n"
    )


def expected_edit_row(resolved):
    """Return the exact Name-only PATCH row for one freshly resolved group."""
    require(isinstance(resolved, dict), "RESOLVED_INPUT_SHAPE")
    current_name = _safe_text(resolved.get("current_name"), "CURRENT_NAME_INVALID")
    new_name = _safe_text(resolved.get("new_name"), "NAME_INVALID")
    require(current_name != new_name, "NO_OP")
    row = {
        "ValueGroupId": _identifier(
            resolved.get("value_group_id"), "VALUE_GROUP_ID_INVALID"
        ),
        "Name": new_name,
        "RestAction": "PATCH",
    }
    require(tuple(row) == EDIT_FIELDS, "FIELD_ORDER_INVALID")
    return row


def render_edit_dat(resolved):
    """Render one non-date-effective registered-root Name Edit row."""
    row = expected_edit_row(resolved)
    return (
        "METADATA|" + ROOT + "|" + "|".join(EDIT_FIELDS) + "\n"
        + "MERGE|" + ROOT + "|"
        + "|".join(row[field] for field in EDIT_FIELDS) + "\n"
    )


def validate_dat(text, resolved):
    """Validate immutable DAT text against independently resolved inputs."""
    require(isinstance(text, str) and not text.startswith("\ufeff"), "DAT_ENCODING")
    require("COMMENT" not in text, "COMMENT_UNSUPPORTED")
    require(text == render_dat(resolved), "DAT_CONTRACT_MISMATCH")
    return {
        "status": "PASS",
        "profile": "create_value_definition_group",
        "rows": 1,
        "scope": "offline_only",
    }


def validate_delete_dat(text, resolved):
    """Validate immutable Delete DAT text against the freshly resolved ID."""
    require(isinstance(text, str) and not text.startswith("\ufeff"), "DAT_ENCODING")
    require("COMMENT" not in text, "COMMENT_UNSUPPORTED")
    require(text == render_delete_dat(resolved), "DAT_CONTRACT_MISMATCH")
    return {
        "status": "PASS",
        "profile": "delete_value_definition_group",
        "rows": 1,
        "scope": "offline_only",
    }


def validate_edit_dat(text, resolved):
    """Validate immutable Name Edit DAT text against the fresh target."""
    require(isinstance(text, str) and not text.startswith("\ufeff"), "DAT_ENCODING")
    require("COMMENT" not in text, "COMMENT_UNSUPPORTED")
    require(text == render_edit_dat(resolved), "DAT_CONTRACT_MISMATCH")
    return {
        "status": "PASS",
        "profile": "edit_value_definition_group",
        "rows": 1,
        "scope": "offline_only",
    }


def validate_registration(snapshot):
    """Validate a normalized live registration without fixed tenant IDs."""
    require(isinstance(snapshot, dict), "REGISTRATION_SHAPE")
    require(snapshot.get("root_discriminator") == ROOT, "REGISTRATION_DRIFT")
    require(snapshot.get("template_filename") == DAT_FILENAME, "REGISTRATION_DRIFT")
    require(snapshot.get("object_type") == "ADF_REST", "REGISTRATION_DRIFT")
    _identifier(snapshot.get("registered_business_object_id"), "REGISTRATION_ID_INVALID")
    require(snapshot.get("finder_visible") is True, "REGISTERED_BO_DISCOVERY_UNAVAILABLE")
    require(snapshot.get("flat_root") is True, "REGISTRATION_DRIFT")
    require(snapshot.get("date_effective") is False, "REGISTRATION_DRIFT")
    require("MERGE" in set(snapshot.get("valid_operations", ())), "REGISTRATION_DRIFT")
    require(
        set(snapshot.get("mandatory_on_create", ())) == MANDATORY_ON_CREATE,
        "REGISTRATION_DRIFT",
    )
    require(
        tuple(snapshot.get("user_key_attributes", ())) == USER_KEY_ATTRIBUTES,
        "REGISTRATION_DRIFT",
    )
    return {
        "status": "PASS",
        "route": "registered_adf_rest_via_core_data_loader",
    }


def validate_delete_registration(snapshot):
    """Require the current registration to expose the proven Delete contract."""
    result = validate_registration(snapshot)
    require("DELETE" in set(snapshot.get("valid_operations", ())), "REGISTRATION_DRIFT")
    require(
        tuple(snapshot.get("delete_key_attributes", ())) == DELETE_KEY_ATTRIBUTES,
        "REGISTRATION_DRIFT",
    )
    return result


def validate_edit_registration(snapshot):
    """Require the current registration to expose the proven Name Edit shape."""
    result = validate_registration(snapshot)
    require(
        tuple(snapshot.get("edit_fields", ())) == EDIT_FIELDS,
        "REGISTRATION_DRIFT",
    )
    writable = set(snapshot.get("writable_attributes", ()))
    require("Name" in writable, "REGISTRATION_DRIFT")
    return result


def assess_duplicate(evidence):
    """Classify complete scoped Name/BaseName duplicate evidence.

    An exact existing business object is an idempotent no-op, not permission to
    resubmit. A collision on only Name or only BaseName is a conflict. All
    counts must come from complete pagination in the selected LDG.
    """
    require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    require(evidence.get("pagination_complete") is True, "INCOMPLETE_READBACK")
    exact = evidence.get("exact_composite_count")
    name = evidence.get("name_only_collision_count")
    base = evidence.get("base_name_only_collision_count")
    require(all(isinstance(value, int) and value >= 0 for value in (exact, name, base)),
            "COLLISION_COUNT_INVALID")
    if exact == 0 and name == 0 and base == 0:
        return {"status": "READY", "approval_eligible": True}
    if exact == 1 and name == 0 and base == 0:
        return {"status": "ALREADY_EXISTS", "approval_eligible": False}
    raise ContractError("VALUE_DEFINITION_GROUP_CONFLICT")


def assess_retry(evidence):
    """Allow a new attempt only after the prior outcome is conclusively known."""
    require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    if evidence.get("prior_outcome_unknown") is True:
        require(evidence.get("reconciliation_complete") is True, "OUTCOME_UNKNOWN")
        require(evidence.get("exact_composite_count") == 0, "ALREADY_EXISTS")
    if evidence.get("prior_terminal_failed") is True:
        require(evidence.get("loaded_rows") == 0, "OUTCOME_UNKNOWN")
        require(evidence.get("target_absence_confirmed") is True, "OUTCOME_UNKNOWN")
    return {"status": "READY_FOR_NEW_ARCHIVE", "reuse_prior_archive": False}


def assess_delete_target(evidence):
    """Require one exact current target and no referencing value definitions."""
    require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    require(evidence.get("target_pagination_complete") is True, "INCOMPLETE_READBACK")
    require(evidence.get("reference_pagination_complete") is True, "INCOMPLETE_READBACK")
    target_count = evidence.get("exact_target_count")
    reference_count = evidence.get("referencing_value_definition_count")
    require(isinstance(target_count, int) and target_count >= 0, "TARGET_COUNT_INVALID")
    require(
        isinstance(reference_count, int) and reference_count >= 0,
        "REFERENCE_COUNT_INVALID",
    )
    if target_count == 0:
        raise ContractError("VALUE_DEFINITION_GROUP_NOT_FOUND")
    require(target_count == 1, "VALUE_DEFINITION_GROUP_AMBIGUOUS")
    require(reference_count == 0, "VALUE_DEFINITION_GROUP_IN_USE")
    value_group_id = _identifier(
        evidence.get("value_group_id"), "VALUE_GROUP_ID_INVALID"
    )
    return {
        "status": "READY",
        "approval_eligible": True,
        "value_group_id": value_group_id,
    }


def assess_edit_target(evidence):
    """Require one exact target, a distinct Name, and preserved dependencies."""
    require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    require(evidence.get("target_pagination_complete") is True, "INCOMPLETE_READBACK")
    require(
        evidence.get("reference_pagination_complete") is True,
        "INCOMPLETE_READBACK",
    )
    target_count = evidence.get("exact_target_count")
    collision_count = evidence.get("proposed_name_collision_count")
    reference_count = evidence.get("referencing_value_definition_count")
    require(isinstance(target_count, int) and target_count >= 0, "TARGET_COUNT_INVALID")
    require(
        isinstance(collision_count, int) and collision_count >= 0,
        "COLLISION_COUNT_INVALID",
    )
    require(
        isinstance(reference_count, int) and reference_count >= 0,
        "REFERENCE_COUNT_INVALID",
    )
    if target_count == 0:
        raise ContractError("VALUE_DEFINITION_GROUP_NOT_FOUND")
    require(target_count == 1, "VALUE_DEFINITION_GROUP_AMBIGUOUS")
    current_name = _safe_text(evidence.get("current_name"), "CURRENT_NAME_INVALID")
    new_name = _safe_text(evidence.get("new_name"), "NAME_INVALID")
    require(current_name != new_name, "NO_OP")
    require(collision_count == 0, "VALUE_DEFINITION_GROUP_CONFLICT")
    return {
        "status": "READY",
        "approval_eligible": True,
        "value_group_id": _identifier(
            evidence.get("value_group_id"), "VALUE_GROUP_ID_INVALID"
        ),
        "reference_count": reference_count,
    }


def reconcile_create(evidence):
    """Require one loaded row and one exact scoped REST match."""
    require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    loader_ok = (
        evidence.get("loader_terminal") is True
        and evidence.get("submission_count") == 1
        and evidence.get("loaded_rows") == 1
        and evidence.get("failed_rows") == 0
    )
    require(loader_ok, "LOADER_RESULT_UNPROVEN")
    require(evidence.get("pagination_complete") is True, "INCOMPLETE_READBACK")
    require(evidence.get("exact_composite_count") == 1, "READBACK_MISMATCH")
    require(evidence.get("requested_values_match") is True, "READBACK_MISMATCH")
    return {"status": "PASS", "operation": "create_value_definition_group"}


def reconcile_delete(evidence):
    """Require one loaded Delete plus complete target-absence reconciliation."""
    require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    loader_ok = (
        evidence.get("loader_terminal") is True
        and evidence.get("submission_count") == 1
        and evidence.get("loaded_rows") == 1
        and evidence.get("failed_rows") == 0
    )
    require(loader_ok, "LOADER_RESULT_UNPROVEN")
    require(evidence.get("target_pagination_complete") is True, "INCOMPLETE_READBACK")
    require(evidence.get("reference_pagination_complete") is True, "INCOMPLETE_READBACK")
    require(evidence.get("exact_target_count") == 0, "READBACK_MISMATCH")
    require(
        evidence.get("referencing_value_definition_count") == 0,
        "READBACK_MISMATCH",
    )
    return {"status": "PASS", "operation": "delete_value_definition_group"}


def reconcile_edit(evidence):
    """Require one loaded PATCH plus exact identity and dependency preservation."""
    require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    loader_ok = (
        evidence.get("loader_terminal") is True
        and evidence.get("submission_count") == 1
        and evidence.get("loaded_rows") == 1
        and evidence.get("failed_rows") == 0
    )
    require(loader_ok, "LOADER_RESULT_UNPROVEN")
    require(evidence.get("pagination_complete") is True, "INCOMPLETE_READBACK")
    require(
        evidence.get("reference_pagination_complete") is True,
        "INCOMPLETE_READBACK",
    )
    require(evidence.get("exact_requested_count") == 1, "READBACK_MISMATCH")
    require(evidence.get("exact_former_count") == 0, "READBACK_MISMATCH")
    for field in (
        "requested_values_match",
        "value_group_id_unchanged",
        "base_name_unchanged",
        "ldg_unchanged",
        "reference_fingerprint_unchanged",
    ):
        require(evidence.get(field) is True, "READBACK_MISMATCH")
    return {"status": "PASS", "operation": "edit_value_definition_group"}


def _read_json(path):
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    require(isinstance(value, dict), "JSON_OBJECT_REQUIRED")
    return value


def main():
    """Expose only non-mutating validation and reconciliation commands."""
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    check = commands.add_parser("validate-dat")
    check.add_argument("--dat", required=True)
    check.add_argument("--resolved", required=True)

    delete_check = commands.add_parser("validate-delete-dat")
    delete_check.add_argument("--dat", required=True)
    delete_check.add_argument("--resolved", required=True)

    edit_check = commands.add_parser("validate-edit-dat")
    edit_check.add_argument("--dat", required=True)
    edit_check.add_argument("--resolved", required=True)

    registration = commands.add_parser("validate-registration")
    registration.add_argument("--snapshot", required=True)

    delete_registration = commands.add_parser("validate-delete-registration")
    delete_registration.add_argument("--snapshot", required=True)

    edit_registration = commands.add_parser("validate-edit-registration")
    edit_registration.add_argument("--snapshot", required=True)

    duplicate = commands.add_parser("assess-duplicate")
    duplicate.add_argument("--evidence", required=True)

    retry = commands.add_parser("assess-retry")
    retry.add_argument("--evidence", required=True)

    delete_target = commands.add_parser("assess-delete-target")
    delete_target.add_argument("--evidence", required=True)

    edit_target = commands.add_parser("assess-edit-target")
    edit_target.add_argument("--evidence", required=True)

    reconcile = commands.add_parser("reconcile")
    reconcile.add_argument("--evidence", required=True)

    delete_reconcile = commands.add_parser("reconcile-delete")
    delete_reconcile.add_argument("--evidence", required=True)

    edit_reconcile = commands.add_parser("reconcile-edit")
    edit_reconcile.add_argument("--evidence", required=True)

    args = parser.parse_args()
    try:
        if args.command == "validate-dat":
            result = validate_dat(
                Path(args.dat).read_text(encoding="utf-8"),
                _read_json(args.resolved),
            )
        elif args.command == "validate-delete-dat":
            result = validate_delete_dat(
                Path(args.dat).read_text(encoding="utf-8"),
                _read_json(args.resolved),
            )
        elif args.command == "validate-edit-dat":
            result = validate_edit_dat(
                Path(args.dat).read_text(encoding="utf-8"),
                _read_json(args.resolved),
            )
        elif args.command == "validate-registration":
            result = validate_registration(_read_json(args.snapshot))
        elif args.command == "validate-delete-registration":
            result = validate_delete_registration(_read_json(args.snapshot))
        elif args.command == "validate-edit-registration":
            result = validate_edit_registration(_read_json(args.snapshot))
        elif args.command == "assess-duplicate":
            result = assess_duplicate(_read_json(args.evidence))
        elif args.command == "assess-retry":
            result = assess_retry(_read_json(args.evidence))
        elif args.command == "assess-delete-target":
            result = assess_delete_target(_read_json(args.evidence))
        elif args.command == "assess-edit-target":
            result = assess_edit_target(_read_json(args.evidence))
        elif args.command == "reconcile-delete":
            result = reconcile_delete(_read_json(args.evidence))
        elif args.command == "reconcile-edit":
            result = reconcile_edit(_read_json(args.evidence))
        else:
            result = reconcile_create(_read_json(args.evidence))
        print(json.dumps(result, sort_keys=True))
        return 0
    except (ContractError, OSError, json.JSONDecodeError) as error:
        print(json.dumps({"status": "BLOCKED", "code": str(error)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
