"""Offline contract checks for the Payroll Components task.

Canonical policy lives in ``../ora-resource``. Governed callers supply already
resolved business values, immutable DAT text, and complete readback evidence.
This helper makes native and registered record shapes, delta classification and
reconciliation comparisons deterministic; it does not discover Fusion values
or authorize an operation.

The module performs no network, authentication, token-cache, archive upload,
Data Loader initiation, approval, polling, or filesystem write operation.
Exceptions contain stable codes only and never echo supplied business values.
"""
from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
from urllib.parse import urlsplit


ROOT = "PayrollDeductionType"
CHILD = "DeductionContextUsage"
ROOT_KEY = ("DeductionCode", "LegislativeDataGroupName")
PARENT_CREATE = (
    "DeductionCode", "DeductionName", "LegislativeDataGroupName",
    "DeductionGroupId", "DisplaySequence", "UseAllTaxUnits",
)
PARENT_NAME_UPDATE = ("DeductionCode", "DeductionName", "LegislativeDataGroupName")
PARENT_SEQUENCE_UPDATE = ("DeductionCode", "LegislativeDataGroupName", "DisplaySequence")
PARENT_GROUP_UPDATE = ("DeductionCode", "LegislativeDataGroupName", "DeductionGroupId")
CHILD_CREATE = (
    "DeductionTypeId", "LegislativeDataGroupId", "ContextId", "UsageType",
    "Sequence", "NavigationUse", "SourceSystemOwner", "SourceSystemId",
)
CHILD_DISPLAY_UPDATE = (
    "DeductionTypeId", "LegislativeDataGroupId", "NavigationUse",
    "SourceSystemOwner", "SourceSystemId",
)
CHILD_DELETE = (
    "DeductionTypeId", "LegislativeDataGroupId", "SourceSystemOwner",
    "SourceSystemId",
)


PROFILES = {
    "create_parent": ("MERGE", ROOT, PARENT_CREATE, None),
    "create_reference_t": ("MERGE", CHILD, CHILD_CREATE, "T"),
    "create_reference_c": ("MERGE", CHILD, CHILD_CREATE, "C"),
    "update_parent_name": ("MERGE", ROOT, PARENT_NAME_UPDATE, None),
    "update_parent_display_sequence": ("MERGE", ROOT, PARENT_SEQUENCE_UPDATE, None),
    "update_parent_component_group": ("MERGE", ROOT, PARENT_GROUP_UPDATE, None),
    "update_reference_display_in_overview": (
        "MERGE", CHILD, CHILD_DISPLAY_UPDATE, None,
    ),
    "delete_reference": ("DELETE", CHILD, CHILD_DELETE, None),
    "delete_parent": ("DELETE", ROOT, ROOT_KEY, None),
}


class ContractError(ValueError):
    """A sanitized stable contract code."""


def require(condition, code):
    """Raise ``ContractError(code)`` when a contract condition is false."""
    if not condition:
        raise ContractError(code)


def _safe_text(value, code="TEXT_INVALID"):
    require(isinstance(value, str), code)
    require(bool(value.strip()), code)
    require(not any(character in value for character in ("|", "\r", "\n", "\x00")), code)
    return value


def _integer(value, minimum, code):
    require(not isinstance(value, bool) and isinstance(value, (str, int)), code)
    text = str(value)
    require(text.isdigit() and int(text) >= minimum, code)
    return int(text)


def _boolean(value, code="BOOLEAN_INVALID"):
    if isinstance(value, bool):
        return value
    require(isinstance(value, str) and value.lower() in ("true", "false"), code)
    return value.lower() == "true"


def _metadata(section, fields):
    return "METADATA|" + section + "|" + "|".join(fields)


def validate_dat(text, profile, expected_row):
    """Validate one immutable DAT against one independently resolved row.

    ``expected_row`` must be supplied independently from the DAT under test.
    The function validates representation only; a pass is not permission to
    prepare an archive or perform a live load.
    """
    require(profile in PROFILES, "PROFILE_UNSUPPORTED")
    require(isinstance(text, str) and "\x00" not in text, "DAT_ENCODING")
    require(not text.startswith("\ufeff"), "DAT_BOM")
    lines = text.splitlines()
    require(bool(lines) and all(lines), "DAT_EMPTY_LINE")

    instruction, section, fields, usage = PROFILES[profile]
    if section == ROOT:
        require(len(lines) == 2, "DAT_LINE_COUNT")
        require(lines[0] == _metadata(ROOT, fields), "HEADER_SHAPE")
        row_line = lines[1]
    else:
        require(len(lines) == 3, "DAT_LINE_COUNT")
        require(lines[0] == _metadata(ROOT, ROOT_KEY), "ROOT_HEADER_SHAPE")
        require(lines[1] == _metadata(CHILD, fields), "HEADER_SHAPE")
        row_line = lines[2]

    cells = row_line.split("|")
    require(cells[:2] == [instruction, section], "ROW_INSTRUCTION")
    require(len(cells) == len(fields) + 2, "FIELD_COUNT")
    row = dict(zip(fields, cells[2:]))
    require(isinstance(expected_row, dict), "EXPECTED_ROW_SHAPE")
    require(tuple(expected_row) == fields, "EXPECTED_FIELDS")
    require(all(isinstance(value, str) for value in expected_row.values()),
            "EXPECTED_VALUES")
    require(row == expected_row, "EXPECTED_VALUES_MISMATCH")

    for key in ROOT_KEY:
        if key in row:
            _safe_text(row[key], "PARENT_KEY_INVALID")
    for key in ("SourceSystemOwner", "SourceSystemId"):
        if key in row:
            _safe_text(row[key], "SOURCE_KEY_INVALID")
    for key in ("DeductionTypeId", "LegislativeDataGroupId", "DeductionGroupId",
                "ContextId"):
        if key in row:
            _integer(row[key], 1, "ID_INVALID")
    if "DisplaySequence" in row:
        _integer(row["DisplaySequence"], 0, "DISPLAY_SEQUENCE_INVALID")
    if "Sequence" in row:
        _integer(row["Sequence"], 1, "REFERENCE_SEQUENCE_INVALID")
    if "NavigationUse" in row:
        _boolean(row["NavigationUse"], "NAVIGATION_USE_INVALID")
    if "UseAllTaxUnits" in row:
        require(_boolean(row["UseAllTaxUnits"]) is True,
                "SPECIFIC_TAX_UNITS_UNSUPPORTED")
    if usage is not None:
        require(row["UsageType"] == usage, "USAGE_TYPE_MISMATCH")

    return {"status": "PASS", "profile": profile, "rows": 1,
            "scope": "offline_contract_only"}


def normalize_compound_request(request):
    """Split one business request without discarding unsupported portions."""
    require(isinstance(request, dict), "REQUEST_SHAPE")
    operations = []
    if request.get("new_name") not in (None, ""):
        operations.append({"operation": "update_parent_name", "status": "SUPPORTED"})
    if request.get("new_display_sequence") not in (None, ""):
        operations.append({"operation": "update_parent_display_sequence",
                           "status": "SUPPORTED"})
    if request.get("new_component_group") not in (None, ""):
        operations.append({"operation": "update_parent_component_group",
                           "status": "SUPPORTED"})
    intent = request.get("assignment_intent")
    require(intent in (None, "add_preserving_existing", "remove", "replace", "all"),
            "ASSIGNMENT_INTENT_INVALID")
    if intent in ("replace", "all"):
        operations.append({"operation": "replace_reporting_establishments" if
                           intent == "replace" else "use_all_tax_reporting_units",
                           "status": "SUPPORTED" if intent == "all" or
                           request.get("reporting_establishment") or
                           request.get("reporting_establishments") else "NEEDS_INPUT"})
    elif request.get("reporting_establishment") not in (None, "") or intent == "remove":
        operations.append({
            "operation": "remove_reporting_establishment" if intent == "remove"
            else "assign_reporting_establishment",
            "status": "SUPPORTED" if request.get("reporting_establishment")
            not in (None, "") else "NEEDS_INPUT",
        })
    if request.get("end_date") not in (None, ""):
        operations.append({"operation": "end_date_parent",
                           "status": "NOT_APPLICABLE"})
    reference = request.get("reference")
    if reference is not None:
        require(isinstance(reference, dict), "REFERENCE_REQUEST_SHAPE")
        journey = reference.get("journey")
        require(journey in ("Calculation Factor Reference", "Wage Basis Rule Reference"),
                "REFERENCE_JOURNEY_UNSUPPORTED")
        operations.append({
            "operation": "ensure_reference_c" if journey == "Calculation Factor Reference"
            else "create_reference_t",
            "status": "SUPPORTED",
        })
    require(bool(operations), "NO_OPERATION")
    return {
        "operations": operations,
        "supported_count": sum(item["status"] == "SUPPORTED" for item in operations),
        "unsupported_count": sum(item["status"] == "UNSUPPORTED" for item in operations),
        "not_applicable_count": sum(
            item["status"] == "NOT_APPLICABLE" for item in operations),
    }


def classify_parent_matches(matches):
    """Classify exact parent lookup cardinality without selecting a substitute."""
    require(isinstance(matches, list), "PARENT_MATCHES_SHAPE")
    if not matches:
        return {"status": "NOT_FOUND", "match_count": 0}
    if len(matches) > 1:
        return {"status": "AMBIGUOUS", "match_count": len(matches)}
    require(isinstance(matches[0], dict), "PARENT_MATCH_SHAPE")
    return {"status": "READY", "match_count": 1}


def classify_parent_change(current_value, requested_value, numeric=False):
    """Classify one narrow parent-field change and detect a no-op."""
    if numeric:
        current = _integer(current_value, 0, "DISPLAY_SEQUENCE_INVALID")
        requested = _integer(requested_value, 0, "DISPLAY_SEQUENCE_INVALID")
    else:
        current = _safe_text(current_value)
        requested = _safe_text(requested_value)
    return "ALREADY_SATISFIED" if current == requested else "READY"


def reference_business_key(row):
    """Return the documented child business key; sequence is intentionally data."""
    require(isinstance(row, dict), "REFERENCE_SHAPE")
    fields = ("component_code", "ldg", "context", "journey")
    require(all(field in row for field in fields), "REFERENCE_FIELDS_MISSING")
    return tuple(_safe_text(row[field], "REFERENCE_KEY_INVALID") for field in fields)


def _matching_receipts(receipts, key):
    require(isinstance(receipts, list), "RECEIPTS_SHAPE")
    matches = []
    for receipt in receipts:
        require(isinstance(receipt, dict), "RECEIPT_SHAPE")
        if reference_business_key(receipt) == key:
            _safe_text(receipt.get("source_owner", ""), "SOURCE_KEY_INVALID")
            _safe_text(receipt.get("source_id", ""), "SOURCE_KEY_INVALID")
            require(receipt.get("create_reconciled") is True, "RECEIPT_NOT_RECONCILED")
            matches.append(receipt)
    return matches


def classify_reference_intent(matches, requested_sequence, requested_display, receipts):
    """Classify intent; route readiness still needs current keys and metadata."""
    require(isinstance(matches, list), "REFERENCE_MATCHES_SHAPE")
    if not matches:
        return {"status": "READY", "operation": "create_reference_c"}
    require(len(matches) == 1, "REFERENCE_TARGET_AMBIGUOUS")
    row = matches[0]
    key = reference_business_key(row)
    current_sequence = _integer(row.get("sequence"), 1, "REFERENCE_SEQUENCE_INVALID")
    requested_sequence = (current_sequence if requested_sequence is None else
                          _integer(requested_sequence, 1, "REFERENCE_SEQUENCE_INVALID"))
    if current_sequence != requested_sequence:
        return {"status": "PCOMP_HDL_ROUTE_FROZEN",
                "reason": "REFERENCE_IDENTITY_CHANGE"}
    current_display = _boolean(row.get("display_in_overview"))
    requested_display = _boolean(requested_display)
    if current_display == requested_display:
        return {"status": "ALREADY_SATISFIED", "operation": None}
    owned = _matching_receipts(receipts, key)
    if not owned:
        return {"status": "READY", "operation": REGISTERED_REFERENCE_UPDATE_PROFILE}
    require(len(owned) == 1, "OWNED_RECEIPT_AMBIGUOUS")
    return {"status": "READY", "operation": "update_reference_display_in_overview",
            "source_owner": owned[0]["source_owner"],
            "source_id": owned[0]["source_id"]}


def select_reference_delete(matches, receipts):
    """Classify Delete origin; registered readiness needs its separate preflight."""
    require(isinstance(matches, list), "REFERENCE_MATCHES_SHAPE")
    require(bool(matches), "REFERENCE_NOT_FOUND")
    require(len(matches) == 1, "REFERENCE_DELETE_AMBIGUOUS")
    owned = _matching_receipts(receipts, reference_business_key(matches[0]))
    if not owned:
        return {"status": "READY", "operation": REGISTERED_REFERENCE_DELETE_PROFILE}
    require(len(owned) == 1, "OWNED_RECEIPT_AMBIGUOUS")
    return {"status": "READY", "operation": "delete_reference",
            "source_owner": owned[0]["source_owner"],
            "source_id": owned[0]["source_id"]}


def select_parent_delete(parent, dependencies, create_receipts, disposable):
    """Apply the task-owned and zero-dependency Parent Delete safeguards."""
    require(isinstance(parent, dict), "PARENT_SHAPE")
    key = tuple(_safe_text(parent.get(field, ""), "PARENT_KEY_INVALID") for field in
                ("component_code", "ldg"))
    require(isinstance(create_receipts, list), "RECEIPTS_SHAPE")
    owned = [receipt for receipt in create_receipts
             if isinstance(receipt, dict)
             and (receipt.get("component_code"), receipt.get("ldg")) == key
             and receipt.get("create_reconciled") is True]
    require(bool(owned), "OWNED_PARENT_REQUIRED")
    require(len(owned) == 1, "OWNED_RECEIPT_AMBIGUOUS")
    require(disposable is True, "DISPOSABLE_DECLARATION_REQUIRED")
    require(isinstance(dependencies, dict) and dependencies.get("complete") is True,
            "DEPENDENCY_EVIDENCE_INCOMPLETE")
    counts = ("references", "reporting_unit_assignments", "related_elements")
    require(all(_integer(dependencies.get(name), 0, "DEPENDENCY_COUNT_INVALID") == 0
                for name in counts), "PARENT_HAS_DEPENDENCIES")
    return {"status": "READY", "operation": "delete_parent"}


def _reference_signature(row):
    return (reference_business_key(row),
            _integer(row.get("sequence"), 1, "REFERENCE_SEQUENCE_INVALID"),
            _boolean(row.get("display_in_overview")))


def reconcile_reference_update(evidence):
    """Require one display-only change while preserving identity and siblings."""
    require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    require(evidence.get("complete") is True, "INCOMPLETE_READBACK")
    require(evidence.get("loader_success") is True, "LOADER_SUCCESS_UNPROVEN")
    before, after = evidence.get("before"), evidence.get("after")
    require(isinstance(before, list) and isinstance(after, list), "READBACK_SHAPE")
    target = tuple(evidence.get("target_key", ()))
    require(len(target) == 4, "TARGET_KEY_SHAPE")
    before_target = [row for row in before if reference_business_key(row) == target]
    after_target = [row for row in after if reference_business_key(row) == target]
    require(len(before_target) == len(after_target) == 1, "TARGET_AMBIGUOUS")
    requested = _boolean(evidence.get("display_in_overview"))
    preserved = _integer(before_target[0].get("sequence"), 1, "REFERENCE_SEQUENCE_INVALID") == \
        _integer(after_target[0].get("sequence"), 1, "REFERENCE_SEQUENCE_INVALID")
    siblings_before = Counter(_reference_signature(row) for row in before
                              if reference_business_key(row) != target)
    siblings_after = Counter(_reference_signature(row) for row in after
                             if reference_business_key(row) != target)
    passed = preserved and _boolean(after_target[0].get("display_in_overview")) == requested \
        and siblings_before == siblings_after
    return {"status": "PASS" if passed else "CONTRACT_INCOMPLETE",
            "operation": "update_reference_display_in_overview"}


def reconcile_reference_delete(evidence):
    """Require exact target absence, retained parent, and unchanged siblings."""
    require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    require(evidence.get("complete") is True, "INCOMPLETE_READBACK")
    require(evidence.get("loader_success") is True, "LOADER_SUCCESS_UNPROVEN")
    require(evidence.get("parent_present") is True, "PARENT_NOT_RETAINED")
    before, after = evidence.get("before"), evidence.get("after")
    require(isinstance(before, list) and isinstance(after, list), "READBACK_SHAPE")
    target = tuple(evidence.get("target_key", ()))
    require(len(target) == 4, "TARGET_KEY_SHAPE")
    before_target = [row for row in before if reference_business_key(row) == target]
    after_target = [row for row in after if reference_business_key(row) == target]
    require(len(before_target) == 1, "REFERENCE_DELETE_AMBIGUOUS")
    siblings_before = Counter(_reference_signature(row) for row in before
                              if reference_business_key(row) != target)
    siblings_after = Counter(_reference_signature(row) for row in after
                             if reference_business_key(row) != target)
    passed = not after_target and siblings_before == siblings_after
    return {"status": "PASS" if passed else "CONTRACT_INCOMPLETE",
            "operation": "delete_reference"}



# Registered assignment checks ----------------------------------------------
# The field sets are the promoted contract, not tenant or fixture allowlists.
# Core owns serialization, live metadata validation, approval and execution.
REGISTERED_PROFILE = "assign_reporting_establishment"
REGISTERED_REMOVAL_PROFILE = "remove_reporting_establishment"
REGISTERED_ALL_PROFILE = "set_all_tax_reporting_units"
REGISTERED_REFERENCE_UPDATE_PROFILE = "update_registered_reference_display"
REGISTERED_REFERENCE_DELETE_PROFILE = "delete_registered_reference"
REGISTERED_ROOT = "payrollComponentsAndComponentGroups"
REGISTERED_REFERENCE = "DeductionContextUsageRest"
REGISTERED_TRU = "DeductionReportUseRest"
REGISTERED_FIELDS = {
    REGISTERED_ROOT: ("DeductionTypeId", "UseAllTaxUnits", "RestAction"),
    REGISTERED_REFERENCE: (
        "ContextId", "DeductionTypeId", "LegislativeDataGroupId",
        "NavigationUse", "Sequence", "UsageType", "RestAction"),
    REGISTERED_TRU: (
        "DeductionTypeId", "TaxUnitId", "LegislativeDataGroupId", "RestAction"),
}
REGISTERED_REFERENCE_UPDATE_FIELDS = (
    "DeductionContextUsageId", "DeductionTypeId", "LegislativeDataGroupId",
    "NavigationUse", "RestAction",
)
REGISTERED_REFERENCE_DELETE_FIELDS = (
    "DeductionContextUsageId", "DeductionTypeId", "LegislativeDataGroupId", "RestAction",
)
_AUDIT = frozenset((
    "@context", "CreatedBy", "CreationDate", "LastUpdatedBy",
    "LastUpdateDate", "LastUpdateLogin",
))
_COLLECTIONS = ("references", "reporting_units", "related_elements", "groups")


def _id(value):
    return str(_integer(value, 1, "ID_INVALID"))


def _registered_state(state):
    """Validate explicit complete scoped projections, never infer missing = empty."""
    require(isinstance(state, dict), "STATE_SHAPE")
    complete = state.get("complete")
    require(isinstance(complete, dict) and
            all(complete.get(k) is True for k in ("parent",) + _COLLECTIONS),
            "PRESERVATION_INCOMPLETE")
    parent = state.get("parent")
    require(isinstance(parent, dict), "PARENT_SHAPE")
    for key in ("DeductionCode", "Name"):
        _safe_text(parent.get(key), "PARENT_KEY_INVALID")
    for key in ("DeductionTypeId", "LegislativeDataGroupId", "DeductionGroupId",
                "ObjectVersionNumber"):
        _id(parent.get(key))
    _integer(parent.get("DisplaySequence"), 0, "DISPLAY_SEQUENCE_INVALID")
    _boolean(parent.get("UseAllTaxUnits"))
    for key in _COLLECTIONS:
        require(isinstance(state.get(key), list) and
                all(isinstance(row, dict) for row in state[key]), "COLLECTION_SHAPE")
    for key in ("references", "reporting_units"):
        for row in state[key]:
            require(_id(row.get("DeductionTypeId")) == _id(parent["DeductionTypeId"])
                    and _id(row.get("LegislativeDataGroupId")) ==
                    _id(parent["LegislativeDataGroupId"]), "CHILD_SCOPE_MISMATCH")
    for row in state["references"]:
        # Equal partial snapshots do not prove identity preservation. Accept
        # either live reference alias, but never conflicting aliases.
        identities = [_id(row[key]) for key in
                      ("DeductionContextUsageId", "DedContextUsageId")
                      if row.get(key) is not None]
        require(bool(identities), "REFERENCE_IDENTITY_UNPROVEN")
        require(len(set(identities)) == 1, "REFERENCE_IDENTITY_ALIAS_MISMATCH")
    for row in state["related_elements"]:
        require(_id(row.get("DeductionTypeId")) == _id(parent["DeductionTypeId"]),
                "ELEMENT_SCOPE_MISMATCH")
        require(row.get("ElementTypeId") is not None, "ELEMENT_IDENTITY_UNPROVEN")
        _id(row["ElementTypeId"])
        # The joined parent version does not replace the element's own version.
        _integer(row.get("ObjectVersionNumber"), 1, "ELEMENT_VERSION_UNPROVEN")
    require(len(state["groups"]) == 1 and
            _id(state["groups"][0].get("DeductionGroupId")) ==
            _id(parent["DeductionGroupId"]), "CURRENT_GROUP_AMBIGUOUS")
    return parent


def plan_registered_assignment(state, request):
    """Select required deltas from independently resolved current business intent.

    IDs in this input are internal live-lookup outputs, not user-authored keys.
    This local function does not prove lookup freshness, metadata or approval.
    It never includes existing-reference maintenance in the registered packet.
    """
    parent = _registered_state(state)
    require(isinstance(request, dict), "REQUEST_SHAPE")
    if request.get("assignment_intent") == "remove":
        return plan_registered_removal(state, request)
    intent = request.get("assignment_intent")
    require(intent in (None, "add_preserving_existing", "replace", "remove", "all"),
            "ASSIGNMENT_INTENT_INVALID")
    if intent in ("replace", "all"):
        # Reference work remains in the compound queue; it is not part of a
        # replacement/All stage. Do not lose it or absorb it into a deletion.
        result = plan_reporting_transition(state, {
            k: v for k, v in request.items() if k != "reference"})
        result["reference_followup"] = request.get("reference")
        return result
    tax_unit = _id(request.get("tax_unit_id"))
    assignments = state["reporting_units"]
    matches = [r for r in assignments if _id(r.get("TaxUnitId")) == tax_unit]
    require(len(matches) <= 1, "DUPLICATE_ASSIGNMENT")
    other_units = [r for r in assignments if _id(r.get("TaxUnitId")) != tax_unit]
    if other_units and intent is None:
        return {"status": "NEEDS_INPUT", "reason": "ASSIGNMENT_INTENT_REQUIRED"}
    pid, lid = _id(parent["DeductionTypeId"]), _id(parent["LegislativeDataGroupId"])
    rows = []
    if _boolean(parent["UseAllTaxUnits"]):
        rows.append({"section": REGISTERED_ROOT, "values": {
            "DeductionTypeId": pid, "UseAllTaxUnits": "false", "RestAction": "PATCH"}})
    reference = request.get("reference")
    followup = None
    if reference is not None:
        require(isinstance(reference, dict), "REFERENCE_REQUEST_SHAPE")
        context = _id(reference.get("ContextId"))
        refs = [r for r in state["references"]
                if _id(r.get("ContextId")) == context and r.get("UsageType") == "C"]
        require(len(refs) <= 1, "REFERENCE_TARGET_AMBIGUOUS")
        sequence = _integer(
            reference.get("Sequence", refs[0]["Sequence"] if refs else 1),
            1, "REFERENCE_SEQUENCE_INVALID")
        display = _boolean(reference.get(
            "NavigationUse", refs[0]["NavigationUse"] if refs else False))
        if not refs:
            rows.append({"section": REGISTERED_REFERENCE, "values": {
                "ContextId": context, "DeductionTypeId": pid,
                "LegislativeDataGroupId": lid, "NavigationUse": str(display).lower(),
                "Sequence": str(sequence), "UsageType": "C", "RestAction": "POST"}})
        elif _integer(refs[0].get("Sequence"), 1, "REFERENCE_SEQUENCE_INVALID") != sequence:
            followup = "REFERENCE_IDENTITY_CHANGE_BLOCKED"
        elif _boolean(refs[0].get("NavigationUse")) != display:
            followup = REGISTERED_REFERENCE_UPDATE_PROFILE
    if not matches:
        rows.append({"section": REGISTERED_TRU, "values": {
            "DeductionTypeId": pid, "TaxUnitId": tax_unit,
            "LegislativeDataGroupId": lid, "RestAction": "POST"}})
    return {
        "status": "READY" if rows else "ALREADY_SATISFIED",
        "profile": REGISTERED_PROFILE, "rows": rows,
        "reference_followup": followup,
        "scope": "offline_contract_only",
    }


def _assignment_identities(rows):
    """A complete scoped set must not hide duplicate business or surrogate keys."""
    units, identities = set(), set()
    for row in rows:
        unit = _id(row.get("TaxUnitId"))
        identity = _id(row.get("DednReportUseId"))
        require(unit not in units, "DUPLICATE_ASSIGNMENT")
        require(identity not in identities, "DUPLICATE_ASSIGNMENT_IDENTITY")
        units.add(unit)
        identities.add(identity)


def plan_registered_removal(state, request):
    """Select one association, not a parent/establishment or a replacement set.

    User consent and business-label resolution belong to the governed caller.
    This pure planner accepts their normalized outputs, never allocates IDs or
    applies mode defaults, and imposes no test-fixture or native-ownership gate.
    """
    parent = _registered_state(state)
    require(isinstance(request, dict), "REQUEST_SHAPE")
    require(set(request) <= {"tax_unit_id", "assignment_intent"},
            "REMOVAL_REQUEST_FIELDS")
    if request.get("assignment_intent") != "remove":
        return {"status": "NEEDS_INPUT", "reason": "REMOVAL_INTENT_REQUIRED"}
    if request.get("tax_unit_id") in (None, ""):
        return {"status": "NEEDS_INPUT", "reason": "TRU_SELECTION_REQUIRED"}
    tax_unit = _id(request["tax_unit_id"])
    _assignment_identities(state["reporting_units"])
    matches = [r for r in state["reporting_units"] if _id(r["TaxUnitId"]) == tax_unit]
    rows = []
    if matches:
        rows.append({"section": REGISTERED_TRU, "values": {
            "DeductionTypeId": _id(parent["DeductionTypeId"]),
            "TaxUnitId": tax_unit,
            "LegislativeDataGroupId": _id(parent["LegislativeDataGroupId"]),
            "RestAction": "DELETE",
        }})
    return {"status": "READY" if rows else "ALREADY_SATISFIED",
            "profile": REGISTERED_REMOVAL_PROFILE, "rows": rows,
            "remaining_assignment_count": len(state["reporting_units"]) - len(matches),
            "retained_use_all_tax_units": _boolean(parent["UseAllTaxUnits"]),
            "scope": "offline_contract_only"}


def _validate_registered_removal_dat(text, expected_plan):
    """Match the proved root-header plus child DELETE shape, with no fallback key."""
    require(expected_plan.get("status") == "READY", "EXPECTED_PLAN_INVALID")
    rows = expected_plan.get("rows")
    require(isinstance(rows, list) and len(rows) == 1 and isinstance(rows[0], dict),
            "EXPECTED_ROWS_INVALID")
    record = rows[0]
    require(record.get("section") == REGISTERED_TRU, "REGISTERED_REMOVAL_SECTION")
    values = record.get("values")
    require(isinstance(values, dict) and tuple(values) == REGISTERED_FIELDS[REGISTERED_TRU],
            "EXPECTED_FIELDS")
    for key, value in values.items():
        _safe_text(value, "EXPECTED_VALUES")
        if key.endswith("Id"):
            _id(value)
    require(values["RestAction"] == "DELETE", "REGISTERED_CHILD_ACTION")
    require(isinstance(text, str) and "\x00" not in text and
            not text.startswith("\ufeff"), "DAT_ENCODING")
    expected_lines = [
        _metadata(REGISTERED_ROOT, REGISTERED_FIELDS[REGISTERED_ROOT]),
        _metadata(REGISTERED_TRU, REGISTERED_FIELDS[REGISTERED_TRU]),
        "DELETE|" + REGISTERED_TRU + "|" + "|".join(values.values()),
    ]
    require(text.splitlines() == expected_lines, "REGISTERED_DAT_MISMATCH")
    return {"status": "PASS", "profile": REGISTERED_REMOVAL_PROFILE, "rows": 1,
            "scope": "offline_contract_only"}


def validate_registered_dat(text, expected_plan):
    """Validate captured DAT against independently planned, nonempty delta rows."""
    if isinstance(expected_plan, dict) and expected_plan.get("profile") == REGISTERED_REFERENCE_DELETE_PROFILE:
        return _validate_registered_reference_delete_dat(text, expected_plan)
    if isinstance(expected_plan, dict) and expected_plan.get("profile") == REGISTERED_REFERENCE_UPDATE_PROFILE:
        return _validate_registered_reference_update_dat(text, expected_plan)
    if isinstance(expected_plan, dict) and expected_plan.get("profile") == REGISTERED_REMOVAL_PROFILE:
        return _validate_registered_removal_dat(text, expected_plan)
    if isinstance(expected_plan, dict) and expected_plan.get("profile") == REGISTERED_ALL_PROFILE:
        require(expected_plan.get("status") == "READY", "EXPECTED_PLAN_INVALID")
        rows = expected_plan.get("rows")
        require(isinstance(rows, list) and len(rows) == 1 and isinstance(rows[0], dict),
                "EXPECTED_ROWS_INVALID")
        record = rows[0]
        require(record.get("section") == REGISTERED_ROOT, "REGISTERED_ALL_SECTION")
        values = record.get("values")
        require(isinstance(values, dict) and tuple(values) == REGISTERED_FIELDS[REGISTERED_ROOT],
                "EXPECTED_FIELDS")
        require(values == {"DeductionTypeId": _id(values["DeductionTypeId"]),
                           "UseAllTaxUnits": "true", "RestAction": "PATCH"},
                "REGISTERED_ALL_SHAPE")
        require(isinstance(text, str), "DAT_ENCODING")
        require(text.splitlines() == [
            _metadata(REGISTERED_ROOT, REGISTERED_FIELDS[REGISTERED_ROOT]),
            "MERGE|" + REGISTERED_ROOT + "|" + "|".join(values.values()),
        ], "REGISTERED_DAT_MISMATCH")
        return {"status": "PASS", "profile": REGISTERED_ALL_PROFILE, "rows": 1,
                "scope": "offline_contract_only"}
    require(isinstance(expected_plan, dict) and
            expected_plan.get("profile") == REGISTERED_PROFILE and
            expected_plan.get("status") == "READY", "EXPECTED_PLAN_INVALID")
    rows = expected_plan.get("rows")
    require(isinstance(rows, list) and 1 <= len(rows) <= 3, "EXPECTED_ROWS_INVALID")
    sections = [row.get("section") for row in rows if isinstance(row, dict)]
    require(len(sections) == len(rows) and
            sections == [k for k in REGISTERED_FIELDS if k in sections],
            "SECTION_ORDER_OR_DUPLICATE")
    require(isinstance(text, str) and "\x00" not in text and
            not text.startswith("\ufeff"), "DAT_ENCODING")
    expected_lines = [_metadata(REGISTERED_ROOT, REGISTERED_FIELDS[REGISTERED_ROOT])]
    parent_id = ldg_id = None
    for record in rows:
        section, values = record["section"], record.get("values")
        fields = REGISTERED_FIELDS[section]
        require(isinstance(values, dict) and tuple(values) == fields, "EXPECTED_FIELDS")
        for field, value in values.items():
            _safe_text(value, "EXPECTED_VALUES")
            if field.endswith("Id"):
                _id(value)
        this_parent = values["DeductionTypeId"]
        require(parent_id in (None, this_parent), "CHILD_SCOPE_MISMATCH")
        parent_id = this_parent
        if section == REGISTERED_ROOT:
            require(values["UseAllTaxUnits"] == "false" and
                    values["RestAction"] == "PATCH", "REGISTERED_PARENT_SHAPE")
        else:
            require(values["RestAction"] == "POST", "REGISTERED_CHILD_ACTION")
            require(ldg_id in (None, values["LegislativeDataGroupId"]),
                    "CHILD_SCOPE_MISMATCH")
            ldg_id = values["LegislativeDataGroupId"]
            expected_lines.append(_metadata(section, fields))
            if section == REGISTERED_REFERENCE:
                require(values["UsageType"] == "C", "USAGE_TYPE_MISMATCH")
                _integer(values["Sequence"], 1, "REFERENCE_SEQUENCE_INVALID")
                require(values["NavigationUse"] in ("true", "false"),
                        "NAVIGATION_USE_INVALID")
        expected_lines.append("MERGE|" + section + "|" + "|".join(values.values()))
    require(text.splitlines() == expected_lines, "REGISTERED_DAT_MISMATCH")
    return {"status": "PASS", "profile": REGISTERED_PROFILE, "rows": len(rows),
            "scope": "offline_contract_only"}


def _business_record(row, *, parent=False, element=False):
    """Fixed server-audit exclusions only; callers cannot suppress scalar fields."""
    result = {}
    for key, value in row.items():
        if key in _AUDIT or (parent and key == "ObjectVersionNumber") or (
                element and key == "ObjectVersionNumberEO"):
            continue
        if value is not None:
            if key.endswith("Id") or key.endswith("IdEO"):
                # Transport can encode numeric keys as JSON numbers or strings.
                # Preserved fields are NOT new targeting inputs: ModuleId may
                # be hexadecimal and optional base keys may use sentinels.
                # Keep these values verbatim rather than imposing the positive
                # surrogate-key rule used for the resolved operation address.
                if (isinstance(value, int) and not isinstance(value, bool)) or (
                        isinstance(value, str) and value.lstrip("-").isascii()
                        and value.lstrip("-").isdigit()):
                    value = str(int(value))
            elif key in ("Sequence", "DisplaySequence", "ObjectVersionNumber"):
                value = _integer(value, 0, "INTEGER_INVALID")
            elif key in ("UseAllTaxUnits", "NavigationUse"):
                value = _boolean(value)
        result[key] = value
    return result


def _signatures(rows, **kwargs):
    return Counter(json.dumps(_business_record(r, **kwargs), sort_keys=True)
                   for r in rows)


def _reference_identity(row):
    """Normalize the two known read aliases; the registration uses the long name."""
    identities = [_id(row[k]) for k in ("DeductionContextUsageId", "DedContextUsageId")
                  if row.get(k) is not None]
    require(bool(identities), "REFERENCE_IDENTITY_UNPROVEN")
    require(len(set(identities)) == 1, "REFERENCE_IDENTITY_ALIAS_MISMATCH")
    return identities[0]


def _reference_identities(rows):
    """Reject duplicate business keys or surrogate identities before selecting."""
    keys, identities = set(), set()
    for row in rows:
        key = (_id(row.get("ContextId")), _safe_text(row.get("UsageType")))
        identity = _reference_identity(row)
        require(key not in keys, "REFERENCE_TARGET_AMBIGUOUS")
        require(identity not in identities, "DUPLICATE_REFERENCE_IDENTITY")
        keys.add(key)
        identities.add(identity)
        _integer(row.get("Sequence"), 1, "REFERENCE_SEQUENCE_INVALID")
        _boolean(row.get("NavigationUse"))


def _reference_update_state(state):
    """Require preservation keys/versions, not merely equal partial snapshots.

    Validation applies to the selected reference and every preserved sibling
    or TRU assignment. A completeness flag cannot supply omitted record fields.
    The known returned usage codes map to the three supported read journeys;
    an unknown code needs catalog reconciliation, not a guessed interpretation.
    """
    parent = _registered_state(state)
    _reference_identities(state["references"])
    _assignment_identities(state["reporting_units"])
    for row in state["references"]:
        require(row["UsageType"] in ("T", "C", "D"), "CATALOG_MISMATCH")
        _integer(row.get("ObjectVersionNumber"), 1, "REFERENCE_VERSION_UNPROVEN")
    for row in state["reporting_units"]:
        _integer(row.get("ObjectVersionNumber"), 1, "ASSIGNMENT_VERSION_UNPROVEN")
    return parent


def plan_registered_reference_update(state, request):
    """Plan one display-only PATCH from fresh scoped reads, never source receipts.

    The caller resolves business labels to ContextId/UsageType internally. An
    explicit maintenance request cannot create an absent reference. Sequence
    defaults to the existing value, not the Create default. This result does
    not establish published metadata, source freshness or execution approval.
    """
    parent = _reference_update_state(state)
    require(isinstance(request, dict), "REQUEST_SHAPE")
    require(set(request) <= {"ContextId", "UsageType", "Sequence", "NavigationUse"},
            "REFERENCE_UPDATE_REQUEST_FIELDS")
    if any(request.get(k) in (None, "") for k in
           ("ContextId", "UsageType", "NavigationUse")):
        return {"status": "NEEDS_INPUT", "reason": "REFERENCE_UPDATE_INPUT_REQUIRED"}
    context, usage = _id(request["ContextId"]), request["UsageType"]
    require(usage in ("C", "T"), "REFERENCE_JOURNEY_UNSUPPORTED")
    display = _boolean(request["NavigationUse"])
    matches = [r for r in state["references"] if
               _id(r["ContextId"]) == context and r["UsageType"] == usage]
    if not matches:
        return {"status": "NOT_FOUND", "reason": "REFERENCE_NOT_FOUND"}
    target = matches[0]
    sequence = _integer(target["Sequence"], 1, "REFERENCE_SEQUENCE_INVALID")
    if "Sequence" in request and _integer(request["Sequence"], 1,
                                         "REFERENCE_SEQUENCE_INVALID") != sequence:
        return {"status": "PCOMP_HDL_ROUTE_FROZEN", "reason": "REFERENCE_IDENTITY_CHANGE"}
    rows = []
    if _boolean(target["NavigationUse"]) != display:
        rows = [{"section": REGISTERED_REFERENCE, "values": {
            "DeductionContextUsageId": _reference_identity(target),
            "DeductionTypeId": _id(parent["DeductionTypeId"]),
            "LegislativeDataGroupId": _id(parent["LegislativeDataGroupId"]),
            "NavigationUse": str(display).lower(), "RestAction": "PATCH",
        }}]
    return {"status": "READY" if rows else "ALREADY_SATISFIED",
            "profile": REGISTERED_REFERENCE_UPDATE_PROFILE, "rows": rows,
            "scope": "offline_contract_only"}


def _reference_delete_state(state):
    """Validate Delete identity/scope without imposing a business-record layout.

    Completeness is established against the current schema by the governed
    reader. Preserve all returned business fields; display-update and assignment
    requirements (mode, group cardinality, sequence/defaults) do not apply.
    """
    require(isinstance(state, dict), "STATE_SHAPE")
    complete = state.get("complete")
    require(isinstance(complete, dict) and
            all(complete.get(k) is True for k in ("parent",) + _COLLECTIONS),
            "PRESERVATION_INCOMPLETE")
    parent = state.get("parent")
    require(isinstance(parent, dict), "PARENT_SHAPE")
    _safe_text(parent.get("DeductionCode"), "PARENT_KEY_INVALID")
    pid, lid = _id(parent.get("DeductionTypeId")), _id(parent.get("LegislativeDataGroupId"))
    for collection in _COLLECTIONS:
        require(isinstance(state.get(collection), list) and
                all(isinstance(row, dict) for row in state[collection]), "COLLECTION_SHAPE")
    for collection in ("references", "reporting_units"):
        for row in state[collection]:
            require(_id(row.get("DeductionTypeId")) == pid and
                    _id(row.get("LegislativeDataGroupId")) == lid, "CHILD_SCOPE_MISMATCH")
    keys, identities = set(), set()
    for row in state["references"]:
        key = (_id(row.get("ContextId")), _safe_text(row.get("UsageType")))
        identity = _reference_identity(row)
        require(key not in keys, "REFERENCE_TARGET_AMBIGUOUS")
        require(identity not in identities, "DUPLICATE_REFERENCE_IDENTITY")
        keys.add(key)
        identities.add(identity)
    _assignment_identities(state["reporting_units"])
    for row in state["related_elements"]:
        require(_id(row.get("DeductionTypeId")) == pid, "ELEMENT_SCOPE_MISMATCH")
        _id(row.get("ElementTypeId"))
    return parent


def _reference_delete_preservation_checks(before, after):
    """Compare all captured fields; no fixed parent mode or group/child counts."""
    checks = {"parent": _business_record(before["parent"], parent=True) ==
              _business_record(after["parent"], parent=True)}
    for collection in ("reporting_units", "groups"):
        checks[collection] = _signatures(before[collection]) == _signatures(after[collection])
    # When returned, the joined parent version may advance with the parent;
    # the element's own version and every other returned value remain unchanged.
    projection_ok = all(
        "ObjectVersionNumberEO" not in row or (
            _integer(row["ObjectVersionNumberEO"], 1, "PARENT_VERSION_PROJECTION_MISSING") ==
            _integer(state["parent"].get("ObjectVersionNumber"), 1, "ID_INVALID"))
        for state in (before, after) for row in state["related_elements"])
    def elements(state):
        return Counter((json.dumps(_business_record(row, element=True), sort_keys=True),
                        "ObjectVersionNumberEO" in row) for row in state["related_elements"])
    checks["related_elements"] = projection_ok and elements(before) == elements(after)
    return checks


def plan_registered_reference_delete(state, request):
    """Select one current reference by resolved context/journey, irrespective of origin.

    IDs are operation-local lookup results. The governed caller must establish
    freshness, current published DELETE support and destructive approval.
    """
    parent = _reference_delete_state(state)
    require(isinstance(request, dict), "REQUEST_SHAPE")
    require(set(request) <= {"ContextId", "UsageType"}, "REFERENCE_DELETE_REQUEST_FIELDS")
    if any(request.get(k) in (None, "") for k in ("ContextId", "UsageType")):
        return {"status": "NEEDS_INPUT", "reason": "REFERENCE_DELETE_INPUT_REQUIRED"}
    context, usage = _id(request["ContextId"]), request["UsageType"]
    require(usage in ("C", "T"), "REFERENCE_JOURNEY_UNSUPPORTED")
    matches = [r for r in state["references"] if
               _id(r["ContextId"]) == context and r["UsageType"] == usage]
    if not matches:
        return {"status": "NOT_FOUND", "profile": REGISTERED_REFERENCE_DELETE_PROFILE,
                "rows": [], "scope": "offline_contract_only"}
    require(len(matches) == 1, "REFERENCE_DELETE_AMBIGUOUS")
    return {"status": "READY", "profile": REGISTERED_REFERENCE_DELETE_PROFILE,
            "rows": [{"section": REGISTERED_REFERENCE, "values": {
                "DeductionContextUsageId": _reference_identity(matches[0]),
                "DeductionTypeId": _id(parent["DeductionTypeId"]),
                "LegislativeDataGroupId": _id(parent["LegislativeDataGroupId"]),
                "RestAction": "DELETE"}}], "scope": "offline_contract_only"}


def normalize_registered_reference_delete_contract(registration, resource):
    """Derive the public Delete contract from independently retrieved live metadata.

    Registration proves loader hierarchy and key roles; product describe proves
    the child-item method and its declared body contract. Neither proves the
    loader's internal transport or persisted result. Those require the approved
    registered load's diagnostics and independent preservation reconciliation.
    """
    require(isinstance(registration, dict) and isinstance(resource, dict),
            "REFERENCE_CONTRACT_INCOMPLETE")
    component = registration.get("component")
    require(isinstance(component, dict) and
            component.get("BusObjFileDiscriminator") == REGISTERED_REFERENCE and
            component.get("ParentBusObjFileDiscriminator") == REGISTERED_ROOT and
            component.get("SupportedActionsCode") in ("MERGE_DELETE", "DELETE"),
            "REFERENCE_CONTRACT_MISMATCH")
    attributes = registration.get("attributes")
    require(isinstance(attributes, (list, tuple)) and
            all(isinstance(a, dict) for a in attributes), "REFERENCE_CONTRACT_INCOMPLETE")
    for name, role in (("DeductionContextUsageId", "ORA_SURROGATE_KEY"),
                       ("DeductionTypeId", "ORA_PARENT_SURROGATE_KEY")):
        matches = [a for a in attributes if a.get("AttributeName") == name]
        require(len(matches) == 1 and matches[0].get("AttributeType") == role,
                "REFERENCE_CONTRACT_MISMATCH")
    collection, item = resource.get("collection"), resource.get("item")
    require(isinstance(collection, dict) and isinstance(item, dict),
            "REFERENCE_CONTRACT_INCOMPLETE")
    finders = collection.get("finders", [])
    require(isinstance(finders, list), "REFERENCE_CONTRACT_INCOMPLETE")
    primary = [f for f in finders if isinstance(f, dict) and f.get("name") == "PrimaryKey"]
    require(len(primary) == 1 and isinstance(primary[0].get("attributes"), list) and
            all(isinstance(a, dict) for a in primary[0]["attributes"]) and
            [a.get("name") for a in primary[0]["attributes"]] == ["DeductionContextUsageId"],
            "REFERENCE_CONTRACT_MISMATCH")
    links, actions = item.get("links", []), item.get("actions", [])
    require(isinstance(links, list) and isinstance(actions, list) and
            all(isinstance(a, dict) for a in actions), "REFERENCE_CONTRACT_INCOMPLETE")
    suffix = "/" + REGISTERED_ROOT + "/"
    item_paths = [urlsplit(link.get("href", "")).path for link in links
                  if isinstance(link, dict) and link.get("rel") == "self"
                  and link.get("kind") == "item" and isinstance(link.get("href"), str)]
    require(any(suffix in path and
                len(path.split(suffix, 1)[1].split("/")) == 4 and
                path.split(suffix, 1)[1].split("/")[1:3] == ["child", REGISTERED_REFERENCE]
                for path in item_paths), "REFERENCE_CONTRACT_MISMATCH")
    deletes = [a for a in actions if a.get("method") == "DELETE"]
    require(len(deletes) == 1, "REFERENCE_DELETE_UNAVAILABLE")
    require(not any(deletes[0].get(k) for k in
                    ("requestType", "requestBody", "requestSchema")),
            "REFERENCE_DELETE_BODY_UNSUPPORTED")
    contract = {"object_type": registration.get("object_type"),
                "root": registration.get("root"), "section": REGISTERED_REFERENCE,
                "parent": component["ParentBusObjFileDiscriminator"],
                "surrogate_id": "DeductionContextUsageId", "parent_id": "DeductionTypeId",
                "delete_target": "child_item", "delete_body": "none",
                "item_methods": [a.get("method") for a in actions],
                "template_fields": registration.get("template_fields")}
    validate_registered_reference_delete_contract(contract)
    return contract


def validate_registered_reference_delete_contract(contract):
    """Require independently normalized current item DELETE/registration facts.

    Create or PATCH capability is not evidence of DELETE capability. The caller
    must establish the public child-item contract from current registration and
    product metadata. This does not attest hidden loader transport or absence
    of collateral effects; the approved load must reconcile exact preservation.
    """
    require(isinstance(contract, dict), "REFERENCE_CONTRACT_INCOMPLETE")
    for key, expected in {
        "object_type": "ADF_REST", "root": REGISTERED_ROOT,
        "section": REGISTERED_REFERENCE, "parent": REGISTERED_ROOT,
        "surrogate_id": "DeductionContextUsageId", "parent_id": "DeductionTypeId",
        "delete_target": "child_item", "delete_body": "none",
    }.items():
        require(contract.get(key) == expected, "REFERENCE_CONTRACT_MISMATCH")
    for key in ("item_methods", "template_fields"):
        require(isinstance(contract.get(key), list) and
                all(isinstance(v, str) for v in contract[key]), "REFERENCE_CONTRACT_INCOMPLETE")
    require("DELETE" in contract["item_methods"], "REFERENCE_DELETE_UNAVAILABLE")
    fields = contract["template_fields"]
    require(len(fields) == len(set(fields)) and
            tuple(f for f in fields if f in REGISTERED_REFERENCE_DELETE_FIELDS) ==
            REGISTERED_REFERENCE_DELETE_FIELDS, "REFERENCE_TEMPLATE_MISMATCH")
    return {"status": "PASS", "scope": "offline_contract_only"}


def _validate_registered_reference_delete_dat(text, expected_plan):
    """Permit exactly one registered child DELETE and a header-only root."""
    require(expected_plan.get("status") == "READY", "EXPECTED_PLAN_INVALID")
    rows = expected_plan.get("rows")
    require(isinstance(rows, list) and len(rows) == 1 and isinstance(rows[0], dict),
            "EXPECTED_ROWS_INVALID")
    require(rows[0].get("section") == REGISTERED_REFERENCE, "REFERENCE_DELETE_SECTION")
    values = rows[0].get("values")
    require(isinstance(values, dict) and tuple(values) == REGISTERED_REFERENCE_DELETE_FIELDS,
            "EXPECTED_FIELDS")
    for key, value in values.items():
        _safe_text(value, "EXPECTED_VALUES")
        if key.endswith("Id"):
            _id(value)
    require(values["RestAction"] == "DELETE", "REGISTERED_CHILD_ACTION")
    require(isinstance(text, str) and "\x00" not in text and
            not text.startswith("\ufeff"), "DAT_ENCODING")
    require(text.splitlines() == [
        _metadata(REGISTERED_ROOT, REGISTERED_FIELDS[REGISTERED_ROOT]),
        _metadata(REGISTERED_REFERENCE, REGISTERED_REFERENCE_DELETE_FIELDS),
        "DELETE|" + REGISTERED_REFERENCE + "|" + "|".join(values.values()),
    ], "REGISTERED_DAT_MISMATCH")
    return {"status": "PASS", "profile": REGISTERED_REFERENCE_DELETE_PROFILE,
            "rows": 1, "scope": "offline_contract_only"}


def reconcile_registered_reference_delete(evidence):
    """Require exact business-key and surrogate absence plus full preservation."""
    require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    before, after = evidence.get("before"), evidence.get("after")
    _reference_delete_state(before)
    _reference_delete_state(after)
    request = evidence.get("request")
    plan = plan_registered_reference_delete(before, request)
    require(plan["status"] == "READY", "NO_MUTATION_REQUIRED")
    loader = evidence.get("loader")
    require(isinstance(loader, dict) and loader.get("success") is True and
            loader.get("diagnostics_complete") is True, "LOADER_SUCCESS_UNPROVEN")
    require(_integer(loader.get("loaded_lines"), 0, "LOADER_COUNTS_INVALID") == 1 and
            _integer(loader.get("failed_lines"), 0, "LOADER_COUNTS_INVALID") == 0 and
            _integer(loader.get("error_count"), 0, "LOADER_COUNTS_INVALID") == 0,
            "LOADER_COUNTS_MISMATCH")
    identity = plan["rows"][0]["values"]["DeductionContextUsageId"]
    checks = _reference_delete_preservation_checks(before, after)
    checks["target_absent"] = not any(
        _reference_identity(r) == identity or
        (_id(r["ContextId"]) == _id(request["ContextId"]) and
         r["UsageType"] == request["UsageType"]) for r in after["references"])
    def signatures(rows):
        return Counter(json.dumps(_reference_business_record(r), sort_keys=True) for r in rows)
    checks["references"] = signatures([
        r for r in before["references"] if _reference_identity(r) != identity
    ]) == signatures(after["references"])
    return {"status": "PASS" if all(checks.values()) else "CONTRACT_INCOMPLETE",
            "operation": REGISTERED_REFERENCE_DELETE_PROFILE, "checks": checks}


def validate_registered_reference_contract(contract):
    """Check normalized metadata facts, not a caller's generic verified boolean.

    The governed resolver must establish provenance/current publication and
    normalize the live template and describe plus registration configuration.
    This offline check cannot establish those external facts by itself.
    """
    require(isinstance(contract, dict), "REFERENCE_CONTRACT_INCOMPLETE")
    for key, expected in {
        "object_type": "ADF_REST", "root": REGISTERED_ROOT,
        "section": REGISTERED_REFERENCE, "parent": REGISTERED_ROOT,
        "surrogate_id": "DeductionContextUsageId", "parent_id": "DeductionTypeId",
    }.items():
        require(contract.get(key) == expected, "REFERENCE_CONTRACT_MISMATCH")
    for key in ("item_methods", "updateable_fields", "excluded_payload_fields",
                "template_fields"):
        require(isinstance(contract.get(key), list) and
                all(isinstance(v, str) for v in contract[key]), "REFERENCE_CONTRACT_INCOMPLETE")
    require("PATCH" in contract["item_methods"], "REFERENCE_PATCH_UNAVAILABLE")
    require("NavigationUse" in contract["updateable_fields"], "REFERENCE_DISPLAY_NOT_WRITABLE")
    require("DeductionContextUsageId" in contract["excluded_payload_fields"],
            "REFERENCE_KEY_PAYLOAD_EXCLUSION_REQUIRED")
    require("NavigationUse" not in contract["excluded_payload_fields"],
            "REFERENCE_DISPLAY_EXCLUDED")
    fields = contract["template_fields"]
    require(len(fields) == len(set(fields)), "REFERENCE_TEMPLATE_MISMATCH")
    require(tuple(f for f in fields if f in REGISTERED_REFERENCE_UPDATE_FIELDS) ==
            REGISTERED_REFERENCE_UPDATE_FIELDS, "REFERENCE_TEMPLATE_MISMATCH")
    return {"status": "PASS", "scope": "offline_contract_only"}


def _validate_registered_reference_update_dat(text, expected_plan):
    """Check one child MERGE/PATCH, header-only root, and no unrelated changes."""
    require(expected_plan.get("status") == "READY", "EXPECTED_PLAN_INVALID")
    rows = expected_plan.get("rows")
    require(isinstance(rows, list) and len(rows) == 1 and isinstance(rows[0], dict),
            "EXPECTED_ROWS_INVALID")
    require(rows[0].get("section") == REGISTERED_REFERENCE, "REFERENCE_UPDATE_SECTION")
    values = rows[0].get("values")
    require(isinstance(values, dict) and tuple(values) == REGISTERED_REFERENCE_UPDATE_FIELDS,
            "EXPECTED_FIELDS")
    for key, value in values.items():
        _safe_text(value, "EXPECTED_VALUES")
        if key.endswith("Id"):
            _id(value)
    require(values["NavigationUse"] in ("true", "false"), "NAVIGATION_USE_INVALID")
    require(values["RestAction"] == "PATCH", "REGISTERED_CHILD_ACTION")
    require(isinstance(text, str) and "\x00" not in text and
            not text.startswith("\ufeff"), "DAT_ENCODING")
    require(text.splitlines() == [
        _metadata(REGISTERED_ROOT, REGISTERED_FIELDS[REGISTERED_ROOT]),
        _metadata(REGISTERED_REFERENCE, REGISTERED_REFERENCE_UPDATE_FIELDS),
        "MERGE|" + REGISTERED_REFERENCE + "|" + "|".join(values.values()),
    ], "REGISTERED_DAT_MISMATCH")
    return {"status": "PASS", "profile": REGISTERED_REFERENCE_UPDATE_PROFILE,
            "rows": 1, "scope": "offline_contract_only"}


def _reference_business_record(row, *, target=False):
    """Only the changed row's server version may advance; preserve sibling versions."""
    result = _business_record(row)
    identity = _reference_identity(row)
    result.pop("DedContextUsageId", None)
    result["DeductionContextUsageId"] = identity
    if target:
        result.pop("ObjectVersionNumber", None)
    return result


def reconcile_registered_reference_update(evidence):
    """Prove display change on the same child, preserving every unrelated record."""
    require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    before, after = evidence.get("before"), evidence.get("after")
    _reference_update_state(before)
    _reference_update_state(after)
    plan = plan_registered_reference_update(before, evidence.get("request"))
    require(plan["status"] == "READY", "NO_MUTATION_REQUIRED")
    loader = evidence.get("loader")
    require(isinstance(loader, dict) and loader.get("success") is True and
            loader.get("diagnostics_complete") is True, "LOADER_SUCCESS_UNPROVEN")
    require(_integer(loader.get("loaded_lines"), 0, "LOADER_COUNTS_INVALID") == 1 and
            _integer(loader.get("failed_lines"), 0, "LOADER_COUNTS_INVALID") == 0 and
            _integer(loader.get("error_count"), 0, "LOADER_COUNTS_INVALID") == 0,
            "LOADER_COUNTS_MISMATCH")
    values = plan["rows"][0]["values"]
    identity = values["DeductionContextUsageId"]
    target = next(r for r in before["references"] if _reference_identity(r) == identity)
    matches = [r for r in after["references"] if _reference_identity(r) == identity]
    wanted = _reference_business_record(target, target=True)
    wanted["NavigationUse"] = _boolean(values["NavigationUse"])
    # Reuse fixed preservation checks, replacing only the references comparison.
    checks = _preserved_state_checks(before, after)
    checks["target"] = len(matches) == 1 and wanted == _reference_business_record(matches[0], target=True)
    def siblings(state):
        return Counter(json.dumps(_reference_business_record(r), sort_keys=True)
                       for r in state["references"] if _reference_identity(r) != identity)
    checks["references"] = siblings(before) == siblings(after)
    return {"status": "PASS" if all(checks.values()) else "CONTRACT_INCOMPLETE",
            "operation": REGISTERED_REFERENCE_UPDATE_PROFILE, "checks": checks}


def reconcile_registered_assignment(evidence):
    """Prove planned effects and preservation; status/count alone never suffices."""
    require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    before, after = evidence.get("before"), evidence.get("after")
    before_parent = _registered_state(before)
    after_parent = _registered_state(after)
    loader = evidence.get("loader")
    require(isinstance(loader, dict) and loader.get("success") is True and
            loader.get("diagnostics_complete") is True, "LOADER_SUCCESS_UNPROVEN")
    plan = plan_registered_assignment(before, evidence.get("request"))
    require(plan.get("profile") == REGISTERED_PROFILE, "RECONCILIATION_PROFILE_MISMATCH")
    require(plan["status"] == "READY", "NO_MUTATION_REQUIRED")
    require(_integer(loader.get("loaded_lines"), 0, "LOADER_COUNTS_INVALID") ==
            len(plan["rows"]) and
            _integer(loader.get("failed_lines"), 0, "LOADER_COUNTS_INVALID") == 0 and
            _integer(loader.get("error_count"), 0, "LOADER_COUNTS_INVALID") == 0,
            "LOADER_COUNTS_MISMATCH")
    expected_parent = _business_record(before_parent, parent=True)
    expected_parent["UseAllTaxUnits"] = False
    checks = {
        "parent": expected_parent == _business_record(after_parent, parent=True),
        "groups": _signatures(before["groups"]) == _signatures(after["groups"]),
    }
    for collection, section in (("references", REGISTERED_REFERENCE),
                                ("reporting_units", REGISTERED_TRU)):
        remaining = list(after[collection])
        new_rows = [r["values"] for r in plan["rows"] if r["section"] == section]
        added_ok = True
        for expected in new_rows:
            target_key = ("ContextId", "UsageType") if collection == "references" else ("TaxUnitId",)
            candidates = [row for row in remaining if all(
                str(row.get(k)) == str(expected[k]) for k in target_key)]
            if len(candidates) != 1:
                added_ok = False
                continue
            row = candidates[0]
            wanted = _business_record({k: v for k, v in expected.items() if k != "RestAction"})
            observed = _business_record(row)
            added_ok &= all(observed.get(k) == v for k, v in wanted.items())
            surrogate_names = ("DeductionContextUsageId", "DedContextUsageId") if (
                collection == "references") else ("DednReportUseId",)
            ids = [_id(row[k]) for k in surrogate_names if row.get(k) is not None]
            require(bool(ids) and len(set(ids)) == 1, "GENERATED_CHILD_ID_UNPROVEN")
            before_ids = {_id(r[k]) for r in before[collection]
                          for k in surrogate_names if r.get(k) is not None}
            added_ok &= ids[0] not in before_ids
            remaining.remove(row)
        checks[collection] = added_ok and (
            _signatures(before[collection]) == _signatures(remaining))
    # Joined version is not element data: corroborate it rather than ignoring
    # arbitrary differences. Preserve the element's own ObjectVersionNumber.
    projection_ok = True
    for state, parent in ((before, before_parent), (after, after_parent)):
        for row in state["related_elements"]:
            projection_ok &= (_integer(row.get("ObjectVersionNumberEO"), 1,
                                       "PARENT_VERSION_PROJECTION_MISSING") ==
                              _integer(parent["ObjectVersionNumber"], 1, "ID_INVALID"))
    checks["related_elements"] = projection_ok and (
        _signatures(before["related_elements"], element=True) ==
        _signatures(after["related_elements"], element=True))
    return {"status": "PASS" if all(checks.values()) else "CONTRACT_INCOMPLETE",
            "operation": REGISTERED_PROFILE, "checks": checks,
            "reference_followup": plan["reference_followup"]}


def reconcile_registered_removal(evidence):
    """Require the exact deletion and full preservation, not merely zero matches.

    Retain the independently captured before state across submission. Missing
    evidence cannot be reconstructed from an after read or a successful loader
    count. Keep surrogate identities in comparisons to detect delete/recreate.
    """
    require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    before, after = evidence.get("before"), evidence.get("after")
    before_parent, after_parent = _registered_state(before), _registered_state(after)
    plan = plan_registered_removal(before, evidence.get("request"))
    require(plan["status"] == "READY", "NO_MUTATION_REQUIRED")
    _assignment_identities(after["reporting_units"])
    loader = evidence.get("loader")
    require(isinstance(loader, dict) and loader.get("success") is True and
            loader.get("diagnostics_complete") is True, "LOADER_SUCCESS_UNPROVEN")
    require(_integer(loader.get("loaded_lines"), 0, "LOADER_COUNTS_INVALID") == 1 and
            _integer(loader.get("failed_lines"), 0, "LOADER_COUNTS_INVALID") == 0 and
            _integer(loader.get("error_count"), 0, "LOADER_COUNTS_INVALID") == 0,
            "LOADER_COUNTS_MISMATCH")
    tax_unit = plan["rows"][0]["values"]["TaxUnitId"]
    target = next(r for r in before["reporting_units"] if _id(r["TaxUnitId"]) == tax_unit)
    target_id = _id(target["DednReportUseId"])
    remaining = [r for r in before["reporting_units"] if _id(r["TaxUnitId"]) != tax_unit]
    checks = {
        "target_absent": all(_id(r["TaxUnitId"]) != tax_unit and
                             _id(r["DednReportUseId"]) != target_id
                             for r in after["reporting_units"]),
        "parent": _business_record(before_parent, parent=True) ==
                  _business_record(after_parent, parent=True),
        "reporting_units": _signatures(remaining) == _signatures(after["reporting_units"]),
        "references": _signatures(before["references"]) == _signatures(after["references"]),
        "groups": _signatures(before["groups"]) == _signatures(after["groups"]),
    }
    projection_ok = True
    for state, parent in ((before, before_parent), (after, after_parent)):
        for row in state["related_elements"]:
            projection_ok &= (_integer(row.get("ObjectVersionNumberEO"), 1,
                                       "PARENT_VERSION_PROJECTION_MISSING") ==
                              _integer(parent["ObjectVersionNumber"], 1, "ID_INVALID"))
    checks["related_elements"] = projection_ok and (
        _signatures(before["related_elements"], element=True) ==
        _signatures(after["related_elements"], element=True))
    return {"status": "PASS" if all(checks.values()) else "CONTRACT_INCOMPLETE",
            "operation": REGISTERED_REMOVAL_PROFILE, "checks": checks}


def plan_registered_all(state):
    """Plan only the final mode change, never an implicit association cascade."""
    parent = _registered_state(state)
    _assignment_identities(state["reporting_units"])
    if state["reporting_units"]:
        return {"status": "CLEANUP_REQUIRED", "profile": REGISTERED_ALL_PROFILE,
                "rows": []}
    rows = [] if _boolean(parent["UseAllTaxUnits"]) else [{
        "section": REGISTERED_ROOT, "values": {
            "DeductionTypeId": _id(parent["DeductionTypeId"]),
            "UseAllTaxUnits": "true", "RestAction": "PATCH"}}]
    return {"status": "READY" if rows else "ALREADY_SATISFIED",
            "profile": REGISTERED_ALL_PROFILE, "rows": rows,
            "scope": "offline_contract_only"}


def _transition_request(request):
    """Normalize fresh LOV outputs, not user IDs or a packaged TRU allowlist."""
    require(isinstance(request, dict), "REQUEST_SHAPE")
    require(set(request) <= {"assignment_intent", "tax_unit_id", "tax_unit_ids"},
            "TRANSITION_REQUEST_FIELDS")
    intent = request.get("assignment_intent")
    require(intent in ("replace", "all"), "TRANSITION_INTENT_REQUIRED")
    if intent == "all":
        require(not (set(request) & {"tax_unit_id", "tax_unit_ids"}),
                "ALL_WITH_SPECIFIC_TARGETS")
        return {"assignment_intent": "all"}
    require(not ("tax_unit_id" in request and "tax_unit_ids" in request),
            "CONFLICTING_TRU_SELECTIONS")
    units = request.get("tax_unit_ids")
    if units is None and request.get("tax_unit_id") not in (None, ""):
        units = [request["tax_unit_id"]]
    if units is None or units == []:
        return None
    require(isinstance(units, list), "TRU_SELECTION_SHAPE")
    units = [_id(value) for value in units]
    require(len(set(units)) == len(units), "DUPLICATE_DESIRED_TRU")
    return {"assignment_intent": "replace", "tax_unit_ids": sorted(units)}


def plan_reporting_transition(state, request):
    """Return only the next independently approved stage, never a batch write.

    Replacement adds missing desired units before removing extras. All mode
    removes explicit associations first. Repeated single-row contracts support
    any live-validated set; counts and fixture values are not eligibility gates.
    Call advance_reporting_transition after each requested load verification.
    """
    parent = _registered_state(state)
    _assignment_identities(state["reporting_units"])
    intent = _transition_request(request)
    if intent is None:
        return {"status": "NEEDS_INPUT", "reason": "REPLACEMENT_SET_REQUIRED"}
    current = {_id(r["TaxUnitId"]) for r in state["reporting_units"]}
    desired = set(intent.get("tax_unit_ids", []))
    missing, extra = sorted(desired - current), sorted(current - desired)
    stage_request, packet = None, None
    if missing or (intent["assignment_intent"] == "replace" and
                   _boolean(parent["UseAllTaxUnits"])):
        stage_request = {"tax_unit_id": (missing or sorted(desired))[0],
                         "assignment_intent": "add_preserving_existing"}
        packet = plan_registered_assignment(state, stage_request)
    elif extra:
        stage_request = {"tax_unit_id": extra[0], "assignment_intent": "remove"}
        packet = plan_registered_removal(state, stage_request)
    elif intent["assignment_intent"] == "all":
        packet = plan_registered_all(state)
        if packet["status"] == "ALREADY_SATISFIED":
            packet = None
    return {"status": "READY" if packet else "ALREADY_SATISFIED",
            "operation": "replace_reporting_establishments" if
            intent["assignment_intent"] == "replace" else "use_all_tax_reporting_units",
            "request": intent, "add_count": len(missing), "remove_count": len(extra),
            "next_operation": packet["profile"] if packet else None,
            "stage_request": stage_request, "packet": packet,
            "scope": "offline_contract_only"}


def _preserved_state_checks(before, after, *, all_mode=False):
    """Compare complete business state; only fixed audit exclusions are allowed."""
    bp, ap = _registered_state(before), _registered_state(after)
    expected = _business_record(bp, parent=True)
    if all_mode:
        expected["UseAllTaxUnits"] = True
    checks = {"parent": expected == _business_record(ap, parent=True)}
    for collection in ("references", "reporting_units", "groups"):
        checks[collection] = _signatures(before[collection]) == _signatures(after[collection])
    projection_ok = all(
        _integer(row.get("ObjectVersionNumberEO"), 1, "PARENT_VERSION_PROJECTION_MISSING") ==
        _integer(parent["ObjectVersionNumber"], 1, "ID_INVALID")
        for state, parent in ((before, bp), (after, ap))
        for row in state["related_elements"])
    checks["related_elements"] = projection_ok and (
        _signatures(before["related_elements"], element=True) ==
        _signatures(after["related_elements"], element=True))
    return checks


def reconcile_registered_all(evidence):
    """Prove the mode delta and complete preservation independently of load status."""
    require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    before, after = evidence.get("before"), evidence.get("after")
    require(plan_registered_all(before)["status"] == "READY", "ALL_MODE_NOT_READY")
    loader = evidence.get("loader")
    require(isinstance(loader, dict) and loader.get("success") is True and
            loader.get("diagnostics_complete") is True, "LOADER_SUCCESS_UNPROVEN")
    require(_integer(loader.get("loaded_lines"), 0, "LOADER_COUNTS_INVALID") == 1 and
            _integer(loader.get("failed_lines"), 0, "LOADER_COUNTS_INVALID") == 0 and
            _integer(loader.get("error_count"), 0, "LOADER_COUNTS_INVALID") == 0,
            "LOADER_COUNTS_MISMATCH")
    checks = _preserved_state_checks(before, after, all_mode=True)
    checks["zero_assignments"] = after["reporting_units"] == []
    return {"status": "PASS" if all(checks.values()) else "CONTRACT_INCOMPLETE",
            "operation": REGISTERED_ALL_PROFILE, "checks": checks}


def reconcile_reporting_transition_step(evidence):
    """A successful step is not success of the whole request until the set matches."""
    require(isinstance(evidence, dict), "EVIDENCE_SHAPE")
    plan = plan_reporting_transition(evidence.get("before"), evidence.get("request"))
    require(plan["status"] == "READY", "NO_MUTATION_REQUIRED")
    stage = {**evidence, "request": plan["stage_request"]}
    reconciler = {REGISTERED_PROFILE: reconcile_registered_assignment,
                  REGISTERED_REMOVAL_PROFILE: reconcile_registered_removal,
                  REGISTERED_ALL_PROFILE: reconcile_registered_all}[plan["next_operation"]]
    result = reconciler(stage)
    result["transition_complete"] = False
    if result["status"] == "PASS":
        next_plan = plan_reporting_transition(evidence["after"], evidence["request"])
        result["transition_complete"] = next_plan["status"] == "ALREADY_SATISFIED"
        result["next_operation"] = next_plan["next_operation"]
    return result


def advance_reporting_transition(evidence, fresh_state, request):
    """Require prior-stage reconciliation plus a fresh unchanged state before planning.

    Retain evidence independently of core's loader session. A failed/unknown
    stage or unexpected set change must never authorize the next removal.
    Workflow callers re-resolve business labels in the same verified environment.
    """
    result = reconcile_reporting_transition_step(evidence)
    require(result["status"] == "PASS", "PRIOR_STAGE_UNRECONCILED")
    require(_transition_request(request) == _transition_request(evidence["request"]),
            "STALE_PLAN")
    require(all(_preserved_state_checks(evidence["after"], fresh_state).values()),
            "STALE_PLAN")
    return plan_reporting_transition(fresh_state, request)


# Non-networking command-line adapter -----------------------------------------

def read_json(path):
    """Read one UTF-8 JSON object supplied by the governed caller."""
    value = json.loads(Path(path).read_text(encoding="utf-8"))
    require(isinstance(value, dict), "JSON_OBJECT_REQUIRED")
    return value


def main():
    """Expose deterministic DAT and reconciliation checks without Fusion I/O."""
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)

    check = commands.add_parser(
        "validate-dat", help="Check supplied immutable DAT against one exact row")
    check.add_argument("--profile", required=True, choices=sorted(PROFILES))
    check.add_argument("--dat", required=True)
    check.add_argument("--expected", required=True)

    update = commands.add_parser(
        "reconcile-reference-update",
        help="Compare complete normalized before and after reference collections")
    update.add_argument("--evidence", required=True)

    delete = commands.add_parser(
        "reconcile-reference-delete",
        help="Prove exact reference absence while retaining parent and siblings")
    delete.add_argument("--evidence", required=True)

    registered = commands.add_parser(
        "validate-registered-dat", help="Check registered assignment, removal, reference update/delete or All-mode rows")
    registered.add_argument("--dat", required=True)
    registered.add_argument("--expected", required=True)
    reconcile = commands.add_parser(
        "reconcile-registered-assignment",
        help="Check all registered effects and preserved business collections")
    reconcile.add_argument("--evidence", required=True)
    removal = commands.add_parser(
        "reconcile-registered-removal",
        help="Check exact TRU removal with full parent and sibling preservation")
    removal.add_argument("--evidence", required=True)
    for name, help_text in (
            ("reconcile-registered-reference-delete", "Check exact reference absence and complete preservation"),
            ("reconcile-registered-reference-update", "Check display-only update and complete preservation"),
            ("reconcile-registered-all", "Check All mode and complete preservation"),
            ("reconcile-reporting-transition-step", "Verify one staged replacement/All step")):
        commands.add_parser(name, help=help_text).add_argument("--evidence", required=True)

    args = parser.parse_args()
    try:
        if args.command == "validate-dat":
            result = validate_dat(
                Path(args.dat).read_text(encoding="utf-8"),
                args.profile,
                read_json(args.expected),
            )
        elif args.command == "reconcile-reference-update":
            result = reconcile_reference_update(read_json(args.evidence))
        elif args.command == "validate-registered-dat":
            result = validate_registered_dat(
                Path(args.dat).read_text(encoding="utf-8"), read_json(args.expected))
        elif args.command == "reconcile-registered-assignment":
            result = reconcile_registered_assignment(read_json(args.evidence))
        elif args.command == "reconcile-registered-removal":
            result = reconcile_registered_removal(read_json(args.evidence))
        elif args.command == "reconcile-registered-reference-update":
            result = reconcile_registered_reference_update(read_json(args.evidence))
        elif args.command == "reconcile-registered-reference-delete":
            result = reconcile_registered_reference_delete(read_json(args.evidence))
        elif args.command == "reconcile-registered-all":
            result = reconcile_registered_all(read_json(args.evidence))
        elif args.command == "reconcile-reporting-transition-step":
            result = reconcile_reporting_transition_step(read_json(args.evidence))
        else:
            result = reconcile_reference_delete(read_json(args.evidence))
    except ContractError as error:
        result = {"status": "FAILED", "code": str(error)}
    except (OSError, UnicodeError, ValueError, TypeError, KeyError):
        result = {"status": "FAILED", "code": "INVALID_OR_UNREADABLE_INPUT"}
    print(json.dumps(result, sort_keys=True))
    return 0 if result["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
