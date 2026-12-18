#!/usr/bin/env python3
"""Offline General/Process preflight; consumes fresh read evidence, never imports."""

import argparse
import json
from decimal import Decimal, InvalidOperation
from pathlib import Path


PERIOD_LOCKED = {
    "TemplateTypeCode", "DateFrom", "ProcessFlowId", "DigitalSignatureFlag",
    "WkrSeeMgrPcpnsFlag", "AutoPopulateMatrixMgrFlag", "SendRequestToMatrixMgrFlag",
    "AllMatrixMgrTypeCode", "MatrixPcpnMgrType", "DefaultMatrixPcpnRoleId",
}
STRUCTURE_LOCKED = {"EnableSyncFlag", "CalculateRatingsFlag", "UseCalculatedRatingsOnlyFlag"}
DISPLAY_ROLES = {
    "ShowWkrCalculatedRatingsFlag": "WORKER", "ShowMgrCalculatedRatingsFlag": "MANAGER",
    "ShowPcpnCalculatedRatingsFlag": "PARTICIPANT", "ShowMatrixMgrCalculatedRatingsFlag": "MATRIX",
}
ESS_FIELDS = {
    "StarRatingEnabledFlag", "KudosRegionFlag", "SetRoleMinimumsFlag", "SetRoleMaximumsFlag",
    "TotalMinimumPcpns", "TotalMaximumPcpns", *DISPLAY_ROLES,
}


def flag(value):
    if value is True or value in ("Y", "true"):
        return True
    if value is False or value in ("N", "false"):
        return False
    return None


def comparable(field, value):
    if field.endswith("Flag") and flag(value) is not None:
        return flag(value)
    if field.endswith("Id") and value is not None:
        return str(value)
    return value


def numeric_issues(values, pairs):
    """Validate populated finite numbers, lower bounds and min/max ordering."""
    issues = []
    for lower, upper, floor in pairs:
        numbers = {}
        for field in (lower, upper):
            value = values.get(field)
            if value is None or value == "":
                continue
            try:
                number = Decimal(str(value))
                if not number.is_finite():
                    raise InvalidOperation
            except (InvalidOperation, ValueError):
                issues.append((field, "must be a finite number"))
                continue
            numbers[field] = number
            minimum = floor if field == lower else (1 if floor == 0 else None)
            if minimum is not None and number < minimum:
                issues.append((field, f"must be at least {minimum}"))
        if lower in numbers and upper in numbers and numbers[lower] > numbers[upper]:
            issues.append((upper, f"must be greater than or equal to {lower}"))
    return issues


ROOT_NUMBERS = [("TotalMinimumPcpns", "TotalMaximumPcpns", 0),
                ("MinimumLengthComments", "MaximumLengthComments", 1)]
ROLE_NUMBERS = [("MinimumNumberPcpns", "MaximumNumberPcpns", 0)]
ALERT_NUMBERS = [("CriticalAlertDays", "StandardAlertDays", None)]


def validate(spec):
    """Input uses REST read names; changes is a patch, child arrays replace in full."""
    issues, impacts = [], []

    def issue(code, field, message):
        item = {"code": code, "field": field, "message": message}
        if item not in issues:
            issues.append(item)

    def require(value, field, reason):
        observed = flag(value)
        if observed is None:
            issue("NEEDS_VERIFICATION", field, "Missing verified evidence: " + reason)
        elif not observed:
            issue("NOT_ALLOWED", field, reason)

    def complete(owner, key):
        collection = owner.get(key)
        if isinstance(collection, dict):
            if "hasMore" in collection and flag(collection["hasMore"]) is not False:
                return False
            collection = collection.get("items")
        return isinstance(collection, list) and all(isinstance(row, dict) for row in collection)

    def items(owner, key):
        if not complete(owner, key):
            issue("NEEDS_VERIFICATION", key, "Read the complete child collection and every page; missing is not empty.")
            return []
        collection = owner[key]
        if isinstance(collection, dict):
            collection = collection["items"]
        return collection

    if not isinstance(spec, dict) or spec.get("operation") not in ("create", "update"):
        return {"status": "blocked", "issues": [{"code": "INPUT", "field": "operation", "message": "Use create or update."}], "impacts": []}
    current = spec.get("current", {})
    changes = spec.get("changes")
    context = spec.get("context", {})
    if not all(isinstance(value, dict) for value in (current, changes, context)):
        return {"status": "blocked", "issues": [{"code": "INPUT", "field": "input", "message": "current, changes and context must be objects."}], "impacts": []}
    update = spec["operation"] == "update"
    if update and not current.get("TemplateDefnId"):
        issue("NEEDS_VERIFICATION", "TemplateDefnId", "Read the exact existing template before update preflight.")
    if not update and current:
        issue("INPUT", "current", "Create must not carry an existing template snapshot.")
    changed = {key for key, value in changes.items()
               if not update or key not in current or comparable(key, value) != comparable(key, current.get(key))}
    for key in changed:
        if update and key not in current:
            issue("NEEDS_VERIFICATION", key, "Read the current field before deciding whether it changes.")
        if key.endswith("Flag") and changes[key] is not None and flag(changes[key]) is None:
            issue("INPUT", key, "Expected a boolean or Y/N, not an inferred flag value.")
    if changed:
        permission, access = context.get("can_manage"), context.get("authenticated_access")
        if flag(access) is False:
            require(False, "permission", "Authenticated access to the selected target was denied.")
        elif permission is not None:
            require(permission, "permission", "The selected workflow must verify permission to manage Performance Templates.")
        else:
            require(access, "permission", "Verify authenticated access through a fresh declared read in the selected target and session.")
            if flag(access) is True:
                impacts.append("Manage permission is unverified; Fusion enforces write authorization on the approved FSM/Data Loader operation. Do not retry a denied write.")
    effective = {**current, **changes}
    profiles = context.get("profiles", {})
    flow = context.get("process_flow", {})
    if not isinstance(profiles, dict) or not isinstance(flow, dict):
        issue("INPUT", "context", "profiles and process_flow must be objects.")
        profiles, flow = {}, {}
    flow_fields = {"UseCalculatedRatingsOnlyFlag", "DigitalSignatureFlag", "WkrSeeMgrPcpnsFlag",
                   "AutoPopulateMatrixMgrFlag", "AllowWkrSelectMatrixMgrRoleFlag", "AllowMgrSelectMatrixMgrRoleFlag"}
    if changed & flow_fields and flow and comparable("ProcessFlowId", flow.get("ProcessFlowId")) != comparable("ProcessFlowId", effective.get("ProcessFlowId")):
        issue("NEEDS_VERIFICATION", "ProcessFlowId", "Process-flow evidence must belong to the effective selected flow.")
        flow = {}

    def has_children(key):
        return bool(items(current, key)) if update else False

    def documents():
        value = flag(current.get("DocumentExistsFlag")) if update else False
        if value is None:
            issue("NEEDS_VERIFICATION", "DocumentExistsFlag", "Read document existence before evaluating the requested edit.")
        return value

    for field in changed & (PERIOD_LOCKED | STRUCTURE_LOCKED):
        if has_children("periods"):
            issue("NOT_ALLOWED", field, "Document periods already exist; this field is locked in the UI.")
        if field in STRUCTURE_LOCKED and has_children("sections"):
            issue("NOT_ALLOWED", field, "Sections already exist; this field is locked in the UI.")
    if "DocumentTypeId" in changed and documents():
        issue("NOT_ALLOWED", "DocumentTypeId", "Performance documents already exist; the selected document type is locked.")
    if "EnableSyncFlag" in changed:
        redwood = flag(profiles.get("ORA_HRA_PERFORMANCE_DOCUMENTS_AND_GOALS_REDWOOD_ENABLED"))
        if redwood is None:
            issue("NEEDS_VERIFICATION", "EnableSyncFlag", "Read the effective Performance Documents and Goals Redwood profile.")
        elif redwood and (update or flag(effective.get("EnableSyncFlag")) is not True):
            issue("NOT_ALLOWED", "EnableSyncFlag", "Redwood controls synchronization; the UI does not allow this change.")
        elif update or flag(effective.get("EnableSyncFlag")) is not redwood:
            require(profiles.get("ORA_HRA_SYNCHRONIZED_GOALS"), "EnableSyncFlag", "The synchronized-goals profile must be enabled to edit synchronization.")

    def has_role(kind):
        roles = items(effective, "roles")
        if not complete(effective, "roles"):
            return None
        if any(row.get("RoleTypeCode") == ("PARTICIPANT" if kind == "MATRIX" else kind)
                   and (kind != "MATRIX" or flag(row.get("MatrixParticipantFlag")) is True) for row in roles):
            return True
        if any(row.get("RoleTypeCode") is None or (kind == "MATRIX" and row.get("RoleTypeCode") == "PARTICIPANT" and flag(row.get("MatrixParticipantFlag")) is None) for row in roles):
            issue("NEEDS_VERIFICATION", "roles", "Read role types and applicable matrix-participant flags.")
            return None
        return False

    if "UseCalculatedRatingsOnlyFlag" in changed and flag(effective.get("UseCalculatedRatingsOnlyFlag")) is True:
        require(effective.get("CalculateRatingsFlag"), "UseCalculatedRatingsOnlyFlag", "Calculated ratings must be enabled.")
        calibration = flag(flow.get("IncludeTalentReviewCalibFlag"))
        if calibration is True:
            issue("NOT_ALLOWED", "UseCalculatedRatingsOnlyFlag", "The selected process flow includes talent-review calibration; calculated-only must be false.")
        elif calibration is None:
            impacts.append("Calibration compatibility is unverified; retain the existing governed FSM compatibility check, never infer false.")
    for field in changed & DISPLAY_ROLES.keys():
        value = flag(effective.get(field))
        if value is True:
            require(effective.get("CalculateRatingsFlag"), field, "Calculated ratings must be enabled.")
            require(has_role(DISPLAY_ROLES[field]), field, "The corresponding template role must exist.")
        elif flag(effective.get("UseCalculatedRatingsOnlyFlag")) is True and has_role(DISPLAY_ROLES[field]):
            issue("NOT_ALLOWED", field, "Calculated-only mode controls visibility for configured roles; it cannot be independently disabled.")
    if "EnforceMinimumPcpnsFlag" in changed and flag(effective.get("EnforceMinimumPcpnsFlag")) is True:
        # The General total-minimum listener derives this flag before enabling enforcement.
        minimums_enabled = effective.get("SetRoleMinimumsFlag")
        if "TotalMinimumPcpns" in changed:
            try:
                minimums_enabled = Decimal(str(effective["TotalMinimumPcpns"])) > 0
            except InvalidOperation:
                minimums_enabled = None
        require(minimums_enabled, "EnforceMinimumPcpnsFlag", "Participant minimums must be enabled before enforcing them.")
    if "DigitalSignatureFlag" in changed and flag(effective.get("DigitalSignatureFlag")) is True:
        require(flow.get("WkrFinalFeedbackFlag"), "DigitalSignatureFlag", "The selected process flow must include worker final feedback.")
    for field in changed & {"WkrSeeMgrPcpnsFlag", "AutoPopulateMatrixMgrFlag", "AllowWkrSelectMatrixMgrRoleFlag", "AllowMgrSelectMatrixMgrRoleFlag"}:
        if flag(effective.get(field)) is True:
            require(flow.get("AssignPcpnsFlag"), field, "The selected flow must support participant assignment.")
            if field != "WkrSeeMgrPcpnsFlag":
                require(has_role("MATRIX"), field, "A matrix-participant template role must exist.")
            if field.startswith("Allow"):
                worker = field.startswith("AllowWkr")
                require(has_role("WORKER" if worker else "MANAGER"), field, "The selecting worker/manager role must exist.")
                require(flow.get("WkrSelectPcpnsFlag" if worker else "MgrSelectPcpnsFlag"), field, "The flow must allow this role to select participants.")
    for field in changed & {"SendRequestToMatrixMgrFlag", "AllMatrixMgrTypeCode", "MatrixPcpnMgrType", "DefaultMatrixPcpnRoleId"}:
        if effective.get(field) not in (None, "", False, "N", []):
            require(effective.get("AutoPopulateMatrixMgrFlag"), field, "Matrix-manager auto-population must be enabled.")
            require(has_role("MATRIX"), field, "A matrix-participant template role must exist.")
    if changed & {"DefaultMatrixPcpnRoleId", "AutoPopulateMatrixMgrFlag", "AllMatrixMgrTypeCode", "MatrixPcpnMgrType"} and flag(effective.get("AutoPopulateMatrixMgrFlag")) is True:
        candidates = items(effective, "roles")
        selected = effective.get("DefaultMatrixPcpnRoleId")
        if complete(effective, "roles"):
            matching = [row for row in candidates if selected and str(row.get("RoleId")) == str(selected)]
            if any(row.get("RoleId") is None for row in candidates) or any(row.get("RoleTypeCode") is None or (row.get("RoleTypeCode") == "PARTICIPANT" and flag(row.get("MatrixParticipantFlag")) is None) for row in matching):
                issue("NEEDS_VERIFICATION", "DefaultMatrixPcpnRoleId", "Read the selected role identity, type and matrix-participant flag.")
            elif not matching or not any(row.get("RoleTypeCode") == "PARTICIPANT" and flag(row.get("MatrixParticipantFlag")) is True for row in matching):
                issue("NOT_ALLOWED", "DefaultMatrixPcpnRoleId", "Select a matrix-participant role already present in this template.")
        if effective.get("AllMatrixMgrTypeCode") == "ORA_HRA_SPECIFIC_MANAGER_TYPES" and not effective.get("MatrixPcpnMgrType"):
            issue("NOT_ALLOWED", "MatrixPcpnMgrType", "Specific-manager-types mode requires at least one resolved manager type.")

    if "roles" in changed:
        old_roles = items(current, "roles") if update else []
        new_roles = items(effective, "roles")
        if any(not row.get("RoleId") or row.get("RoleTypeCode") not in ("WORKER", "MANAGER", "PARTICIPANT") for row in new_roles):
            issue("INPUT", "roles", "Each role requires a resolved RoleId and WORKER, MANAGER or PARTICIPANT type.")
        def role_key(row):
            return ("template", str(row["TmplRoleId"])) if row.get("TmplRoleId") else ("role", str(row.get("RoleId")))
        old = {role_key(row): row for row in old_roles}
        new = {role_key(row): row for row in new_roles}
        if len(new) != len(new_roles) or len({str(row.get("RoleId")) for row in new_roles}) != len(new_roles):
            issue("NOT_ALLOWED", "roles", "Duplicate template roles are not allowed.")
        if old.keys() - new.keys():
            issue("UNSUPPORTED", "roles", "Removing a role requires a supported deletion workflow; FSM omission is not deletion.")
        identity_edits = [row for key, row in new.items() if key not in old or
                          any(comparable(f, row.get(f)) != comparable(f, old[key].get(f)) for f in ("RoleId", "RoleTypeCode"))]
        if identity_edits:
            locked_documents = documents()
            sections = items(current, "sections") if update else []
            actions = [action for section in sections for action in items(section, "roleActions")]
            if any(not action.get("RoleId") and not action.get("TmplRoleId") and action.get("RoleTypeCode") not in ("WORKER", "MANAGER") for action in actions):
                issue("NEEDS_VERIFICATION", "roleActions", "Read the role identity for every section role action.")
            for row in identity_edits:
                previous = old.get(role_key(row), row)
                used = any(str(action.get("RoleId")) == str(previous.get("RoleId")) or
                           (previous.get("TmplRoleId") is not None and str(action.get("TmplRoleId")) == str(previous["TmplRoleId"])) or
                           (previous.get("RoleTypeCode") in ("WORKER", "MANAGER") and action.get("RoleTypeCode") == previous.get("RoleTypeCode")) for action in actions)
                if locked_documents or used:
                    issue("NOT_ALLOWED", "roles", "Role selection is locked by existing documents or section role actions.")
                if role_key(row) not in old and row.get("RoleTypeCode") == "PARTICIPANT" and has_children("periods"):
                    issue("NOT_ALLOWED", "roles", "Participant roles cannot be added after document periods exist.")

    numeric_values = dict(effective)
    if "TotalMaximumPcpns" in changed:
        try:
            if Decimal(str(effective.get("TotalMaximumPcpns"))) == 0:
                numeric_values["TotalMaximumPcpns"] = None  # UI clear; defaults own dependent resets.
        except InvalidOperation:
            pass  # The numeric validator reports malformed values.
    relevant_pairs = [pair for pair in ROOT_NUMBERS if changed.intersection(pair[:2])]
    for field, message in numeric_issues(numeric_values, relevant_pairs):
        issue("INPUT_VALIDATION", field, message)
    for child, pairs in (("roles", ROLE_NUMBERS), ("alerts", ALERT_NUMBERS)):
        if child in changed:
            for index, row in enumerate(items(effective, child)):
                for field, message in numeric_issues(row, pairs):
                    issue("INPUT_VALIDATION", f"{child}[{index}].{field}", message)
    if changed & (ESS_FIELDS | {"roles", "alerts"}) and update and documents():
        impacts.append("This change can affect existing performance documents; disclose the background-processing impact in the existing Data Loader approval and monitoring workflow.")
    # The UI's pending-status wiring and star-rating condition disagree. Do not
    # manufacture an ESS prohibition here; retain the existing workflow checks.
    status = "blocked" if any(i["code"] != "NEEDS_VERIFICATION" for i in issues) else "needs_verification" if issues else "passed" if changed else "no_change"
    return {"status": status, "issues": issues, "impacts": impacts}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSON with operation, current, changes and context")
    args = parser.parse_args()
    try:
        result = validate(json.loads(args.input.read_text(encoding="utf-8")))
    except (OSError, ValueError) as error:
        result = {"status": "blocked", "issues": [{"code": "INPUT", "field": "input", "message": str(error)}], "impacts": []}
    print(json.dumps(result, indent=2))
    return 0 if result["status"] in ("passed", "no_change") else 1


if __name__ == "__main__":
    raise SystemExit(main())
