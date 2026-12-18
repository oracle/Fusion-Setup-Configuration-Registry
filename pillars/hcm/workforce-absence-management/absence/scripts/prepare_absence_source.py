#!/usr/bin/env python3
"""Offline absence-specific relationship assembly; never calls Fusion.

Consumes resolved business decisions, not natural-language prompts or REST
responses. Core continues to own DAT formatting, approvals and execution.
"""
from __future__ import annotations

import argparse
from copy import deepcopy
from datetime import date
import hashlib
import io
import json
from pathlib import Path
import re
import secrets
import sys
import zipfile

SUPPORTED = {
    "absenceTypes", "absencePlans", "absenceReasons", "absenceCategories",
    "absenceLeaveAgreementTemplates", "absenceCertifications",
}
HIERARCHY = {
    "absenceTypeRegions": "AbsenceTypeRegionId",
    "absenceTypeRegionUsages": "AbsenceTypeRegionUsageId",
    "absenceUsageRules": "AbsenceUsageRuleId",
}
TYPE_PARENTS = {
    "absenceTypeRegions": "absenceTypes", "plans": "absenceTypes",
    "reasons": "absenceTypes", "certifications": "absenceTypes",
    "absenceTypeRegionUsages": "absenceTypeRegions",
    "absenceUsageRules": "absenceTypeRegionUsages",
}
TYPE_ASSOCIATIONS = {"plans", "reasons", "certifications"}
PERSONAS = ("Administrator", "Manager", "Employee")
# Shared Redwood controls, not the ordinary role-specific Display Features.
# Actual choices still come from the task's live single-persona resolver (or
# guarded US fallback) and requested edits; never choose a template default here.
TYPE_SINGLE_PERSONA_USAGES = frozenset({
    "SUPPL_PRIMARY_CERT_AUTH", "SUPPL_PRIMARY_CERT_DATE",
    "SUPPL_BLOCKED_LEAVE_CANDIDATE", "SCHED_II_START_DATE", "SUPPL_NOTIF_DATE",
})
TYPE_CREATE_OPTIONAL_RULE_FIELDS = frozenset({"EnableRuleEdit", "RuleReferenceDateLookupType"})
NATIVE_USER_KEYS = "native-user-keys"
ROOT_CREATE_WITHOUT_ATTRIBUTES = frozenset({
    "absencePlans", "absenceReasons", "absenceCategories", "absenceCertifications",
})
ROOT_CREATE_METADATA_REQUIREMENTS = (
    "verify Fusion-generated root identity after load",
    "detailed attribute constraints unavailable; retain task lookup and UI validation",
)
PLAN_DEFAULT_EXCLUSIONS = frozenset({
    "AbsencePlanId", "AbsencePlanName", "AbsencePlanTypeCode", "AbsencePlanStatusCode",
    "LegislationCode", "LegislativeDataGroupId", "EffectiveStartDate", "EffectiveEndDate",
    "RestAction", "effectiveOf", "CalendarStartMonth", "CalendarStartDay",
})


def plan_create_defaults(schema, intent):
    """Consume explicitly supplied policy defaults, never infer a profile from type.

    The task retains requester authorization and live lookup evidence. Identity,
    jurisdiction, dates, status intent and child contexts have separate gates.
    """
    supplied = intent.get("planCreateDefaults", {})
    if not isinstance(supplied, dict):
        raise ValueError("planCreateDefaults must be an object of explicitly supplied policy values")
    if not supplied:
        return {}
    if intent.get("businessObject") != "absencePlans":
        raise ValueError("planCreateDefaults applies only to absencePlans")
    roots = intent.get("records", [])
    if not roots or any(not isinstance(n, dict) or n.get("operation") != "create"
                        or not isinstance(n.get("values", {}), dict)
                        or n.get("values", {}).get("AbsencePlanTypeCode") != "ORA_ANC_COMP"
                        or n.get("contextOnly") for n in roots):
        raise ValueError("planCreateDefaults requires explicitly selected Compensatory parent creates only")
    headers = set(schema.sections_by_discriminator["absencePlans"].attribute_names)
    result = {}
    for field, value in supplied.items():
        if (field in PLAN_DEFAULT_EXCLUSIONS or field not in headers
                or field.startswith(("__FLEX", "FLEX:", "SourceRef"))
                or field in {"CreatedBy", "CreationDate", "LastUpdatedBy", "LastUpdateDate"}):
            raise ValueError("Unsupported policy default field: " + field)
        result[field] = scalar(value)
        if not result[field].strip():
            raise ValueError("Policy default must be nonblank: " + field)
    from absence_task_contracts import validate_compensatory_plan_values
    validate_compensatory_plan_values(result)
    return result


def validate_plan_defaults(model):
    """Bind each applied default to the exact final parent DAT value."""
    bindings = model.get("planDefaultIntents", [])
    if not isinstance(bindings, list):
        raise ValueError("Invalid plan default evidence")
    if bindings and model["businessObject"] != "absencePlans":
        raise ValueError("Plan default evidence applies only to absencePlans")
    seen = set()
    for binding in bindings:
        if not isinstance(binding, dict) or set(binding) != {"rowIndex", "path", "before", "after", "reason"}:
            raise ValueError("Invalid plan default evidence")
        index, path = binding["rowIndex"], binding["path"]
        if (type(index) is not int or index < 0 or not isinstance(path, str)
                or not path.startswith("absencePlans.") or binding["before"] is not None
                or not isinstance(binding["after"], str) or not binding["after"].strip()
                or not isinstance(binding["reason"], str) or not binding["reason"].strip()):
            raise ValueError("Invalid plan default evidence")
        key = (index, path)
        if key in seen:
            raise ValueError("Duplicate plan default evidence")
        seen.add(key)
        rows = model["sections"].get("absencePlans", [])
        ops = model["operations"].get("absencePlans", [])
        field = path.removeprefix("absencePlans.")
        if (index >= len(rows) or index >= len(ops) or ops[index] != "create"
                or rows[index].get("AbsencePlanTypeCode") != "ORA_ANC_COMP"
                or field in PLAN_DEFAULT_EXCLUSIONS or rows[index].get(field) != binding["after"]):
            raise ValueError("Applied plan default differs from final source: " + path)


def validate_native_user_key_candidate(schema, model):
    """Validate the metadata-backed, server-allocated create hierarchy.

    Multiple roots or repeated business keys cannot be disambiguated by the
    current nested user-key contract. Explicit rule creation has no LOCAL
    user-key alternative and requires a separately supported operation.
    """
    if model.get("hierarchyKeyStrategy") != NATIVE_USER_KEYS:
        return
    sections, operations = model["sections"], model["operations"]
    if schema.discriminator != "absenceTypes" or len(sections.get("absenceTypes", [])) != 1:
        raise ValueError("Native user-key validation requires exactly one new absence type")
    if any(op != "create" for values in operations.values() for op in values):
        raise ValueError("Native user-key validation is create-only; maintenance requires returned IDs")
    if sections.get("absenceUsageRules"):
        raise ValueError("Explicit rule creation is not covered by native user-key validation")
    expected = {
        "absenceTypeRegions": ("AbsenceTypeRegionId", "AbsenceRegionCode"),
        "absenceTypeRegionUsages": ("AbsenceTypeRegionUsageId", "AbsenceUsageCode"),
    }
    for section, (field, key) in expected.items():
        rows = sections.get(section, [])
        if not rows:
            continue
        attr = attributes(schema, section).get(field, {})
        if attr.get("AttributeMapKeyReferenceType") != "LOCAL" or user_keys(attr) != (key,):
            raise ValueError("Current metadata does not declare the native LOCAL user key: " + section)
        seen = set()
        for row in rows:
            if field in row:
                raise ValueError("Native user-key create must omit child LOCAL IDs")
            value = row.get(key, "")
            if not value.strip() or value in seen:
                raise ValueError("Native user keys must be populated and unique within the create: " + key)
            seen.add(value)
    for row in sections.get("absenceTypeRegionUsages", []):
        attr = attributes(schema, "absenceTypeRegionUsages").get("AbsenceTypeRegionId", {})
        if attr.get("AttributeMapKeyReferenceType") != "PARENT" or user_keys(attr) != ("AbsenceRegionCode",):
            raise ValueError("Current metadata does not declare the native region PARENT user key")
        if "AbsenceTypeRegionId" in row:
            raise ValueError("Native user-key create must omit child PARENT IDs")
    if model.get("generatedKeys") != []:
        raise ValueError("Native user-key create must not claim generated client IDs")
    if "complete post-load hierarchy reconciliation" not in model.get("requires", []):
        raise ValueError("Native user-key validation cannot omit its reconciliation gate")


def iso_date(value):
    if not isinstance(value, str) or date.fromisoformat(value).isoformat() != value:
        raise ValueError("An explicit ISO YYYY-MM-DD operation date is required")
    return value


def type_controls(section, operation, start=None, end=None):
    if operation == "zap" and (start is not None or end is not None):
        raise ValueError("ZAP has no range date; retain lookup dates separately")
    if operation not in ("zap", "end-date") and end is not None:
        raise ValueError("End-date intent needs its own validated representation; it cannot be discarded")
    if operation == "create":
        # Pattern hierarchy inherits the root date; do not invent child controls.
        if section in HIERARCHY:
            return {"RestAction": "POST"}
        return {"RestAction": "POST", "effectiveOf": "RangeStartDate=" + iso_date(start)}
    if operation in ("update", "correction", "delete-changes"):
        return {"RestAction": "DELETE" if operation == "delete-changes" else "PATCH",
                "effectiveOf": "RangeMode=" + operation.upper().replace("-", "_")
                + ";RangeStartDate=" + iso_date(start)}
    if operation == "end-date":
        return {"RestAction": "PATCH", "effectiveOf": "RangeMode=END_DATE;RangeEndDate=" + iso_date(end)}
    if operation == "zap":
        return {"RestAction": "DELETE", "effectiveOf": "RangeMode=ZAP"}
    raise ValueError("Unsupported or ambiguous absence type operation")


def scalar(value):
    if isinstance(value, bool):
        return "true" if value else "false"
    if not isinstance(value, (str, int)):
        raise ValueError("Resolved values must be strings, integers or booleans; omit unset fields")
    result = str(value)
    if any(c in result for c in ("|", "\r", "\n", "\x00")):
        raise ValueError("DAT values must not contain pipes, newlines or NUL")
    return result


def attributes(schema, section):
    values = schema.attributes.get(section, ())
    result = {v["AttributeName"]: v for v in values}
    if len(result) != len(values):
        raise ValueError("Duplicate attribute metadata for " + section)
    return result


NULL_TOKEN = "#NULL"


def validate_nullification(schema, section, field, operation):
    """A clear is explicit and must target an optional, non-identity field."""
    if operation not in {"create", "update", "correction", "edit"}:
        raise ValueError("Nullification requires a supported create or edit operation")
    from absence_source_io import core_modules
    metadata, _ = core_modules()
    attrs = attributes(schema, section)
    attr = attrs.get(field)
    controls = {"RestAction", "effectiveOf", "EffectiveStartDate", "EffectiveEndDate"}
    keys = {a["AttributeName"] for a in attrs.values()
            if a.get("AttributeMapKeyReferenceType") in {"LOCAL", "PARENT"}}
    keys.update(key for a in attrs.values()
                if a.get("AttributeMapKeyReferenceType") in {"LOCAL", "PARENT"}
                for key in user_keys(a))
    if field in controls | keys:
        raise ValueError("Cannot nullify an identity or operation control: " + field)
    if not attr or metadata.is_mandatory(attr) or (
            operation == "create" and metadata.is_required_for_create(attr)):
        raise ValueError("Cannot nullify a required or unresolved field: " + field)
    code = str(attr.get("MandatoryStatusCode") or "").strip()
    status = str(attr.get("MandatoryStatus") or "").strip().lower()
    if code not in {"ORA_N", "ORA_W"} and status not in {"no", "for new records"}:
        raise ValueError("Nullification requires current optional-field metadata: " + field)


def resolved_values(schema, section, values, operation, clear_fields=()):
    if (not isinstance(clear_fields, (list, tuple))
            or any(not isinstance(field, str) or not field.strip() or field != field.strip()
                   for field in clear_fields)
            or len(set(clear_fields)) != len(clear_fields)):
        raise ValueError("clearFields must list unique resolved fields explicitly requested for clearing")
    row = {}
    for field in clear_fields:
        if field in values and values[field] not in (None, "", NULL_TOKEN):
            raise ValueError("Clear request conflicts with a supplied value: " + field)
        validate_nullification(schema, section, field, operation)
        row[field] = NULL_TOKEN
    for field, value in values.items():
        if field in row:
            continue
        if value is None or value == NULL_TOKEN:
            raise ValueError("Explicit user clear request required in clearFields for " + field
                             + "; omit unset fields instead of inferring a clear from null")
        row[field] = scalar(value)
    return row


def validate_nullification_intents(model):
    expected = {(section, index, field) for section, rows in model["sections"].items()
                for index, row in enumerate(rows) for field, value in row.items() if value == NULL_TOKEN}
    intents = model.get("nullificationIntents", [])
    if not isinstance(intents, list):
        raise ValueError("Nullification intents must be an array")
    actual = set()
    for item in intents:
        if (not isinstance(item, dict) or set(item) != {"section", "rowIndex", "field"}
                or not isinstance(item["section"], str) or type(item["rowIndex"]) is not int
                or item["rowIndex"] < 0 or not isinstance(item["field"], str)):
            raise ValueError("Invalid explicit nullification intent")
        key = (item["section"], item["rowIndex"], item["field"])
        if key in actual:
            raise ValueError("Duplicate explicit nullification intent")
        actual.add(key)
    if actual != expected:
        raise ValueError("Null tokens differ from explicit clearFields intent; regenerate and revalidate")


def registered_sections(schema):
    return {s.discriminator: {"component": schema.components.get(s.discriminator, {}),
                              "headers": list(s.attribute_names),
                              "attributes": list(schema.attributes.get(s.discriminator, ())),
                              "keyAlternatives": {a["AttributeName"]: list(user_keys(a))
                                  for a in schema.attributes.get(s.discriminator, ())
                                  if a.get("AttributeMapKeyReferenceType") in {"LOCAL", "PARENT"}}} for s in schema.sections}


def contract_fingerprint(schema):
    payload = {"businessObject": schema.discriminator,
               "schemaSource": schema.schema_source,
               "businessObjectId": schema.business_object_id,
               "ucmContentId": schema.ucm_content_id,
               "sections": {s.discriminator: list(s.attribute_names) for s in schema.sections},
               "attributes": schema.attributes, "components": schema.components}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def root_create_metadata_limitations(schema, model):
    """Accept only a captured, template-backed singleton parent create.

    Native core can return a usable UCM template with an explicitly empty
    attribute collection. A new root uses task-defined business inputs and a
    Fusion-generated ID, rather than existing identity or relationship keys.
    Missing captures, contradictory attributes, children and maintenance still
    require their native key metadata. Run this during both preparation and
    exact-source verification; a caller-authored readiness flag is not evidence.
    """
    bo = schema.discriminator
    rows = model["sections"].get(bo, [])
    if not rows or any(a.get("AttributeMapKeyReferenceType") == "LOCAL"
                       for a in attributes(schema, bo).values()):
        return []
    blocked = "Current registered root LOCAL identity metadata is required"
    if (bo not in ROOT_CREATE_WITHOUT_ATTRIBUTES
            or bo not in schema.attributes or schema.attributes[bo]
            or schema.schema_source != "UCM_TEMPLATE"
            or not isinstance(schema.business_object_id, str)
            or not schema.business_object_id.strip()
            or schema.business_object_id.strip().lower() in {"none", "null"}
            or not isinstance(schema.ucm_content_id, str)
            or not schema.ucm_content_id.strip()
            or schema.ucm_content_id.strip().lower() in {"none", "null"}
            or set(model["sections"]) != {bo} or len(rows) != 1
            or model["operations"].get(bo) != ["create"]
            or model.get("hierarchyKeyStrategy")
            or model.get("generatedKeys") != []):
        raise ValueError(blocked + "; empty attributes support only one template-backed parent create without children")
    component = schema.components.get(bo, {})
    if (component.get("BusObjFileDiscriminator") != bo
            or str(component.get("BusinessObjectId", "")) != str(schema.business_object_id)
            or component.get("ParentBusObjFileDiscriminator")):
        raise ValueError(blocked + "; retain the matching native root component capture")
    from absence_task_contracts import ROOT_IDS
    root_id = ROOT_IDS[bo]
    headers = set(schema.sections_by_discriminator[bo].attribute_names)
    if not {root_id, "RestAction", "effectiveOf"}.issubset(headers):
        raise ValueError(blocked + "; the registered root ID and create control headers are required")
    row = rows[0]
    if root_id in row:
        raise ValueError("Parent-only create must omit the Fusion-generated root ID: " + root_id)
    if row.get("RestAction") != "POST":
        raise ValueError("Template-backed parent-only create requires RestAction POST")
    if bo == "absenceCategories":
        start = row.get("EffectiveStartDate")
        if ("EffectiveStartDate" not in headers or not start
                or row.get("effectiveOf") != "RangeStartDate=" + iso_date(start)):
            raise ValueError("Empty category attributes require an explicitly resolved physical EffectiveStartDate matching the create date")
    return [{"section": bo, "reason": "empty-root-attribute-collection",
             "validationBasis": "registered-UCM-template-and-task-rules"}]


def leave_context_fingerprint(contexts):
    return hashlib.sha256(json.dumps(contexts, sort_keys=True, separators=(",", ":")).encode("utf-8")).hexdigest()


def validate_leave_current_contexts(model):
    """Bind current Edit and existing-parent child POST controls to read-only context.

    This integrity check cannot prove that the supplied context came from Fusion;
    the task's fresh identity/read-context gate remains a live prerequisite.
    """
    contexts = model.get("leaveCurrentContexts", [])
    if not isinstance(contexts, list):
        raise ValueError("Leave Agreement current read context must be an array")
    if contexts or "leaveCurrentContextSha256" in model:
        if model.get("leaveCurrentContextSha256") != leave_context_fingerprint(contexts):
            raise ValueError("Leave Agreement current read context fingerprint differs; reread and prepare again")
    by_id = {}
    for context in contexts:
        if (not isinstance(context, dict) or set(context) != {"AbsenceAgreementId", "storedStartDate"}
                or not isinstance(context["AbsenceAgreementId"], str)
                or not re.fullmatch(r"[1-9][0-9]*", context["AbsenceAgreementId"])):
            raise ValueError("Leave Agreement current read context requires the exact returned agreement identity and stored Start Date")
        identity = context["AbsenceAgreementId"]
        if identity in by_id:
            raise ValueError("Duplicate Leave Agreement current read context identity")
        by_id[identity] = iso_date(context["storedStartDate"])
    for section, rows in model["sections"].items():
        for row, operation in zip(rows, model["operations"][section]):
            if operation != "edit" and (operation != "create" or section == "absenceLeaveAgreementTemplates"
                                        or not row.get("AbsenceAgreementId")):
                continue
            identity = row.get("AbsenceAgreementId")
            stored_start = by_id.get(identity)
            if stored_start is None:
                raise ValueError("Leave Agreement Edit or existing-parent child creation requires retained current read context")
            expected = ("RangeMode=CORRECTION;RangeStartDate=" if operation == "edit" else "RangeStartDate=")
            if row.get("effectiveOf") != expected + stored_start:
                raise ValueError("Leave Agreement current control differs from its bound parent's stored Start Date")


def user_keys(attr):
    # Reuse core's metadata normalization, loaded only after configuration preflight.
    from absence_source_io import core_modules
    metadata, _ = core_modules()
    return metadata.user_key_attribute_names(attr)


def require_equal(row, key, value):
    if key in row and row[key] != value:
        raise ValueError("Conflicting parent reference: " + key)
    row[key] = value


def parent_link(schema, section, row, parent_section, parent):
    component = schema.components.get(section, {})
    expected = component.get("ParentBusObjFileDiscriminator")
    if expected != parent_section:
        raise ValueError("Current metadata does not confirm parent section for " + section)
    refs = [a for a in attributes(schema, section).values()
            if a.get("AttributeMapKeyReferenceType") == "PARENT"]
    if not refs:
        raise ValueError("No current PARENT key metadata for " + section)
    for attr in refs:
        key = attr["AttributeName"]
        # New Type hierarchies use native business keys. Existing Type
        # association POSTs bind to a verified identity-only root carrier.
        type_parent = schema.discriminator == "absenceTypes" and parent_section == "absenceTypes"
        if type_parent and (key != "AbsenceTypeId" or set(user_keys(attr)) != {"Name", "LegislationCode"}):
            raise ValueError("Absence type parent-key contract changed; refresh task guidance")
        use_business_keys = type_parent and not (section in TYPE_ASSOCIATIONS and parent.get(key))
        if parent.get(key) and not use_business_keys:
            require_equal(row, key, parent[key])
        else:
            if row.get(key):
                raise ValueError("Parent ID must be omitted when binding by user keys: " + key)
            row.pop(key, None)
            keys = user_keys(attr)
            if not keys or any(not parent.get(k) for k in keys):
                raise ValueError("Missing complete parent user keys for " + section)
            for field in keys:
                require_equal(row, field, parent[field])


def validate_graph(schema, sections):
    """Validate actual rows, not declared task-hook pass flags."""
    positions = {section: position for position, section in enumerate(sections)}
    for section, rows in sections.items():
        details = attributes(schema, section)
        for row in rows:
            for key, value in row.items():
                scalar(value)
                length = details.get(key, {}).get("DataLength")
                if length and len(value) > int(length):
                    raise ValueError("Value exceeds current metadata length: " + section + "." + key)
            if section == schema.discriminator:
                continue
            parent_section = schema.components.get(section, {}).get("ParentBusObjFileDiscriminator")
            if not parent_section or parent_section not in sections:
                raise ValueError("Missing registered parent section for " + section)
            if positions[parent_section] >= positions[section]:
                raise ValueError("Parent section must precede its child: " + section)
            candidates = sections.get(parent_section, [])
            # Metadata-only roots intentionally carry no row. Exact external
            # identity remains a workflow precondition, not an offline claim.
            parent_refs = [a for a in details.values() if a.get("AttributeMapKeyReferenceType") == "PARENT"]
            if not parent_refs:
                raise ValueError("Missing registered PARENT metadata in " + section)
            for attr in parent_refs:
                key = attr["AttributeName"]
                keys = (key,) if row.get(key) else user_keys(attr)
                if not keys or any(not row.get(k) for k in keys):
                    raise ValueError("Unresolved parent reference in " + section)
                if candidates:
                    matches = [p for p in candidates if all(p.get(k) == row[k] for k in keys)]
                    if len(matches) != 1:
                        raise ValueError("Parent reference must resolve exactly once in " + section)
                elif parent_section != schema.discriminator:
                    raise ValueError("Missing parent carrier in " + section)


def validate_type_event_contract(schema, sections, operations):
    """Keep the MAP event selection separate from the ChildEventTypeCode LOV.

    Template membership is not an alias contract. Current lookup evidence is
    still required by the task; this check never guesses event codes.
    """
    headers = set(schema.sections_by_discriminator["absenceTypes"].attribute_names)
    for row, operation in zip(sections.get("absenceTypes", []), operations.get("absenceTypes", [])):
        if operation != "create":
            continue
        if row.get("AbsencePatternCode") == "MAP":
            if "ChildEventTypeCode" in row:
                raise ValueError("ChildEventTypeCode is not an alias for MapEventTypeCode; "
                                 "retain the resolved MAP event in MapEventTypeCode only")
            if "MapEventTypeCode" not in headers:
                raise ValueError("Catalog mismatch: current loader template does not expose "
                                 "MapEventTypeCode for MAP. Refresh/reconcile the contract; "
                                 "never substitute ChildEventTypeCode")
            if not row.get("MapEventTypeCode", "").strip() or row["MapEventTypeCode"] == NULL_TOKEN:
                raise ValueError("MAP create requires a resolved nonblank MapEventTypeCode "
                                 "from ANC_MAP_EVENT_TYPE; confirm the event selection")
        elif "MapEventTypeCode" in row:
            raise ValueError("MapEventTypeCode is supported only for the MAP pattern")


def validate_type_rows(sections, operations, native_user_keys=False):
    roots = sections.get("absenceTypes", [])
    for section, rows in sections.items():
        for row, operation in zip(rows, operations[section]):
            if "EffectiveStartDate" in row:
                raise ValueError("Absence type source uses operation controls, not physical start dates")
            control_parts = {}
            for part in row.get("effectiveOf", "").split(";") if row.get("effectiveOf") else []:
                key, separator, value = part.partition("=")
                if not separator or key in control_parts:
                    raise ValueError("Malformed type date-effective control")
                control_parts[key] = value
            expected = type_controls(section, operation, control_parts.get("RangeStartDate"),
                                     control_parts.get("RangeEndDate"))
            if row.get("RestAction") != expected["RestAction"] or row.get("effectiveOf") != expected.get("effectiveOf"):
                raise ValueError("Absence type controls differ from the selected operation")
            if section in HIERARCHY and any(k.startswith("SourceRef") for k in row):
                raise ValueError("SourceRef is not absence type hierarchy identity")
            if section == "absenceTypes" and operation == "create":
                if "AbsenceTypeId" in row:
                    raise ValueError("Fusion must generate the absence type root ID")
                for field in ("Name", "LegislationCode", "LegDataGroupId", "AbsencePatternCode"):
                    if not row.get(field, "").strip() or row[field] == NULL_TOKEN:
                        raise ValueError("Missing resolved type field: " + field)
                if row["AbsencePatternCode"] not in ("GENERIC", "II", "MAP"):
                    raise ValueError("Unsupported absence pattern")
                # UCM marks these optional, but Fusion's create business
                # validation requires resolved values. Never silently insert
                # lookup codes here or mutate an approved source during verify.
                missing = [label for field, label in (
                    ("PartialDayCode", "Partial Day Rule"),
                    ("MaximumDuration", "Maximum Duration"),
                ) if not row.get(field, "").strip() or row[field] == NULL_TOKEN]
                if missing:
                    raise ValueError(
                        "Missing resolved create values: " + ", ".join(missing) +
                        ". Apply absence-type create defaults and validate applicable "
                        "live lookups before preparing the source; preserve user values.")
            if section == "absenceTypes" and operation != "create":
                value = row.get("AbsenceTypeId", "")
                if (not value.isascii() or not value.isdecimal() or str(int(value)) != value or
                        not 0 < int(value) <= 9007199254740991):
                    raise ValueError("Non-create requires an exact returned AbsenceTypeId")
                # Maintenance targets the returned ID. Business-key context
                # belongs on metadata-only roots/child carriers, not a root
                # mutation. Without a baseline, even an echoed value cannot
                # be proved unchanged; never silently strip a requested edit.
                immutable = [label for field, label in (
                    ("LegislationCode", "Legislation"),
                    ("AbsencePatternCode", "Absence Pattern"),
                ) if field in row]
                if immutable:
                    raise ValueError("Absence type fields are immutable: " + ", ".join(immutable) +
                                     ". Omit them from root maintenance rows; retain the exact returned ID.")
            if section == "absenceTypeRegions" and operation == "create":
                for persona in PERSONAS:
                    if row.get(persona + "UsageCode") and not row.get(persona + "LookupType", "").strip():
                        raise ValueError("Region create needs its template-resolved persona lookup type: "
                                         + persona + "LookupType")
                if row.get("AbsenceRegionCode") == "SUPPLEMENTAL_DETAILS" and any(
                        row.get(persona + "UsageCode") != "ENABLE" for persona in PERSONAS):
                    raise ValueError("Create SUPPLEMENTAL_DETAILS must be enabled for all three personas")
            if section == "absenceTypeRegionUsages" and operation == "create" and "EnableFlag" in row:
                raise ValueError(
                    "Omit optional EnableFlag from absence-type usage create rows; pattern "
                    "EnableFlagCode is not a loader EnableFlag value. Preserve the three persona UsageCode settings.")
            if (section == "absenceTypeRegionUsages" and operation == "create"
                    and (not row.get("AbsenceUsageCode", "").strip() or row["AbsenceUsageCode"] == NULL_TOKEN)):
                raise ValueError("Usage create requires its resolved AbsenceUsageCode from the pattern template")
            if (section == "absenceTypeRegionUsages" and operation in ("create", "update", "correction")
                    and row.get("AbsenceUsageCode") in TYPE_SINGLE_PERSONA_USAGES):
                for suffix in ("UsageCode", "LookupType"):
                    values = [row.get(persona + suffix, "") for persona in PERSONAS]
                    if any(not value.strip() or value == NULL_TOKEN for value in values) or len(set(values)) != 1:
                        raise ValueError(
                            "Single-persona control " + row["AbsenceUsageCode"] + " requires the same nonblank "
                            + suffix + " for Employee, Manager and Administrator. Apply the resolved "
                            "single-persona overlay before user edits and prepare again; do not copy "
                            "differing master-template defaults or infer a shared choice.")
            if section == "plans":
                if "AbsenceTypePlanId" in row:
                    raise ValueError("Do not supply an AbsenceTypePlanId")
                for field in ("AbsencePlanId", "Priority", "PlanStatusCode"):
                    if not row.get(field) or row[field] == NULL_TOKEN:
                        raise ValueError("Missing resolved plan association field: " + field)
                if row["PlanStatusCode"] in ("C", "P"):
                    raise ValueError("Invalid type-plan association status")
            if section == "reasons" and operation == "create":
                if not row.get("AbsenceReasonId") or row.get("DefaultFlag") not in ("true", "false"):
                    raise ValueError("Reason association needs verified reason and explicit boolean DefaultFlag")
            if section in TYPE_ASSOCIATIONS and operation == "create" and not any(
                    op == "create" for op in operations.get("absenceTypes", [])):
                carriers = [root for root, op in zip(roots, operations.get("absenceTypes", []))
                            if op == "correction" and root.get("AbsenceTypeId") == row.get("AbsenceTypeId")]
                if (len(carriers) != 1 or set(carriers[0]) != {"AbsenceTypeId", "RestAction", "effectiveOf"}
                        or carriers[0].get("effectiveOf") != "RangeMode=CORRECTION;" + row["effectiveOf"]):
                    noun = {"plans": "plan", "reasons": "reason", "certifications": "certification"}[section]
                    raise ValueError(f"Adding a {noun} to an existing type requires one identity-only CORRECTION parent carrier at the association date")
            if section in HIERARCHY and operation != "create":
                if roots:
                    raise ValueError("Existing Display Features require a metadata-only type root")
                if section == "absenceTypeRegions":
                    allowed = {"AbsenceTypeRegionId", "LegislationCode", "Name", "RestAction", "effectiveOf"}
                    if set(row) - allowed or operation != "correction":
                        raise ValueError("Existing region must be an identity-only CORRECTION carrier")
                if section == "absenceTypeRegionUsages" and operation in ("update", "correction"):
                    if any(not row.get(p + "UsageCode") for p in PERSONAS):
                        raise ValueError("Preserve all three persona usage values")
    if any(op in ("end-date", "delete-changes", "zap") for op in operations.get("absenceTypes", [])):
        if any(rows for section, rows in sections.items() if section != "absenceTypes"):
            raise ValueError("Parent lifecycle operations must not synthesize child lifecycle rows")
    generated = []
    for section, field in HIERARCHY.items():
        for row, operation in zip(sections.get(section, []), operations.get(section, [])):
            if native_user_keys and operation == "create" and section != "absenceUsageRules":
                continue
            value = row.get(field, "")
            if (not value.isascii() or not value.isdecimal() or
                    not 0 < int(value) <= 9007199254740991 or str(int(value)) != value):
                raise ValueError("Hierarchy IDs must be exact positive JavaScript-safe decimals")
            if operation == "create":
                generated.append(value)
    if len(set(generated)) != len(generated):
        raise ValueError("Duplicate create hierarchy LOCAL key")


def validate_plan_status_intents(model):
    """Keep plan creation status bound to resolved intake, not staged rows."""
    rows = model["sections"].get("absencePlans", [])
    operations = model["operations"].get("absencePlans", [])
    expected = [i for i, op in enumerate(operations) if op == "create"]
    bindings = model.get("planStatusIntents", [])
    if not isinstance(bindings, list) or len(bindings) != len(expected):
        raise ValueError("Plan create requires requestedStatus evidence for every parent row")
    for index, binding in zip(expected, bindings):
        if (not isinstance(binding, dict) or set(binding) != {"rowIndex", "statusCode"}
                or type(binding["rowIndex"]) is not int or binding["rowIndex"] != index
                or not isinstance(binding["statusCode"], str) or not binding["statusCode"].strip()):
            raise ValueError("Invalid requestedStatus evidence for plan create")
        if index >= len(rows) or rows[index].get("AbsencePlanStatusCode") != binding["statusCode"]:
            raise ValueError("Plan status differs from requestedStatus; temporary status substitution is forbidden")


def validate_model(schema, model):
    sections, operations = model["sections"], model["operations"]
    if model["businessObject"] != schema.discriminator:
        raise ValueError("Model and registered business object differ")
    if model.get("contractSha256") != contract_fingerprint(schema):
        raise ValueError("Registered contract differs from the prepared model; regenerate and revalidate")
    if model.get("hierarchyKeyStrategy") not in (None, NATIVE_USER_KEYS):
        raise ValueError("Unsupported hierarchy key strategy")
    if set(sections) != set(operations):
        raise ValueError("Missing section operation evidence")
    validate_nullification_intents(model)
    validate_plan_status_intents(model)
    validate_plan_defaults(model)
    plan_type_contexts = model.get("planTypeContexts", [])
    if not isinstance(plan_type_contexts, list):
        raise ValueError("Plan type contexts must be an array")
    if plan_type_contexts or "planTypeContextSha256" in model:
        if (model["businessObject"] != "absencePlans"
                or model.get("planTypeContextSha256") != leave_context_fingerprint(plan_type_contexts)):
            raise ValueError("Plan type context fingerprint differs; reread the target and prepare again")
    if not any(sections.values()):
        raise ValueError("The source must contain at least one mutation row")
    requirements = model.get("requires", [])
    if not isinstance(requirements, list) or any(not isinstance(value, str) or not value.strip()
                                                for value in requirements):
        raise ValueError("Prepared model requirements must be an array of nonblank strings")
    limitations = root_create_metadata_limitations(schema, model)
    if model.get("metadataLimitations", []) != limitations:
        raise ValueError("Prepared metadata limitations differ from the current captured contract")
    if limitations and any(requirement not in requirements
                           for requirement in ROOT_CREATE_METADATA_REQUIREMENTS):
        raise ValueError("Template-backed parent create must retain its metadata limitations and root readback requirements")
    if schema.discriminator == "absenceTypes":
        validate_type_event_contract(schema, sections, operations)
    for section, rows in sections.items():
        header = set(schema.sections_by_discriminator[section].attribute_names)
        if len(rows) != len(operations[section]):
            raise ValueError("Missing row operation evidence")
        targets = set()
        local_ids = [a["AttributeName"] for a in attributes(schema, section).values()
                     if a.get("AttributeMapKeyReferenceType") == "LOCAL"]
        for row, operation in zip(rows, operations[section]):
            if set(row) - header:
                raise ValueError("Unsupported current template fields in " + section)
            for field, value in row.items():
                if value == NULL_TOKEN:
                    validate_nullification(schema, section, field, operation)
            if any(k in row for k in ("CreatedBy", "CreationDate", "LastUpdatedBy", "LastUpdateDate")):
                raise ValueError("Audit fields are not resolved mutation input")
            if local_ids and all(row.get(k) for k in local_ids):
                target = tuple(row[k] for k in local_ids) + (row.get("effectiveOf"),)
                if target in targets:
                    raise ValueError("Duplicate target identity/slice in " + section)
                targets.add(target)
    validate_graph(schema, sections)
    if schema.discriminator == "absenceTypes":
        validate_native_user_key_candidate(schema, model)
        validate_type_rows(sections, operations, model.get("hierarchyKeyStrategy") == NATIVE_USER_KEYS)
        validate_type_create_rule_metadata(schema, model)
    else:
        if model.get("hierarchyKeyStrategy"):
            raise ValueError("Hierarchy key strategy applies only to absence types")
        from absence_task_contracts import validate_task_rows
        validate_task_rows(schema.discriminator, sections, operations,
                           registered_sections=registered_sections(schema),
                           certification_contexts=model.get("certificationUiContexts"),
                           plan_type_contexts=plan_type_contexts)
        if schema.discriminator == "absenceCertifications":
            contexts = model.get("certificationUiContexts", {})
            if model.get("certificationUiContextSha256") != leave_context_fingerprint(contexts):
                raise ValueError("Certification UI context fingerprint differs; reread and prepare again")
            if not isinstance(contexts, dict) or set(contexts) - set(sections):
                raise ValueError("Certification UI context has unknown sections")
        if schema.discriminator == "absenceLeaveAgreementTemplates":
            validate_leave_current_contexts(model)


def validate_type_create_rule_metadata(schema, model):
    """Return eligible new-US-type usages without modifying their rule cells.

    A populated rule field requires its companion whether row shapes differ
    or are already uniform. Share this invariant with exact-source validation;
    it must not depend on whether optional blank cells need to be filled.
    """
    if schema.discriminator != "absenceTypes":
        return []
    sections, operations = model["sections"], model["operations"]
    roots = sections.get("absenceTypes", [])
    usages = sections.get("absenceTypeRegionUsages", [])
    if not roots or not usages or any(
        op != "create" for section in ("absenceTypes", "absenceTypeRegions", "absenceTypeRegionUsages")
        for op in operations.get(section, [])
    ):
        return []
    if any(root.get("LegislationCode") != "US" or
           root.get("AbsencePatternCode") not in ("GENERIC", "II", "MAP") for root in roots):
        return []
    # Historical create evidence covers absent pairs on non-rule usages, not
    # filling a missing half of populated rule metadata or disabling a rule.
    if any(any(row.get(field) for field in TYPE_CREATE_OPTIONAL_RULE_FIELDS) and
           not all(row.get(field) for field in TYPE_CREATE_OPTIONAL_RULE_FIELDS) for row in usages):
        raise ValueError("Incomplete populated rule metadata; resolve both rule fields from the pattern")
    return usages


def resolve_type_create_rule_cells(schema, model):
    """Resolve the two inapplicable rule cells for a new US pattern hierarchy.

    Captured GENERIC/II/MAP create DATs and exact usage readbacks establish
    blank -> null for these optional fields only. This is an absence-specific
    create resolution, NOT a general equivalence of omission and blank. Keep
    the adapter's strict field-set check for all other fields and operations.
    """
    usages = validate_type_create_rule_metadata(schema, model)
    if not usages:
        return []
    # Only add a cell when that column is needed elsewhere in the same DAT
    # section. If every usage omits a field, keep the column omitted as before.
    selected = set().union(*(set(row) for row in usages))
    differing = selected - set.intersection(*(set(row) for row in usages))
    if not differing or differing - TYPE_CREATE_OPTIONAL_RULE_FIELDS:
        return []
    from absence_source_io import core_modules
    metadata, _ = core_modules()
    details = attributes(schema, "absenceTypeRegionUsages")
    for field in differing:
        attr = details.get(field, {})
        if (attr.get("MandatoryStatusCode") != "ORA_N" or
                attr.get("MandatoryStatus") not in (None, "", "No") or
                attr.get("DataType") != "String" or
                attr.get("AttributeMapKeyReferenceType") or metadata.is_key_attribute(attr)):
            raise ValueError("Current optional non-key String metadata is required to resolve " + field)
    resolutions = []
    for index, row in enumerate(usages):
        missing = sorted(differing - set(row))
        if missing:
            row.update({field: "" for field in missing})
            resolutions.append({"section": "absenceTypeRegionUsages", "rowIndex": index,
                                "fields": missing, "value": "",
                                "reason": "new-US-type-inapplicable-optional-rule-metadata"})
    return resolutions


def build_model(schema, intent):
    bo = intent.get("businessObject")
    if bo not in SUPPORTED or bo != schema.discriminator:
        raise ValueError("Unsupported or mismatched absence business object")
    if not isinstance(intent.get("records"), list) or not intent["records"]:
        raise ValueError("At least one explicitly resolved record is required")
    strategy = intent.get("hierarchyKeyStrategy")
    if strategy == "native-user-keys-validation":
        strategy = NATIVE_USER_KEYS
    if strategy not in (None, NATIVE_USER_KEYS) or (strategy and bo != "absenceTypes"):
        raise ValueError("Unsupported hierarchy key strategy")
    sections, operations, generated = {bo: []}, {bo: []}, set()
    nullification_intents = []
    leave_contexts = []
    plan_status_intents = []
    defaults = plan_create_defaults(schema, intent)
    plan_default_intents = []
    plan_type_contexts = []
    certification_contexts = {}

    def visit(section, node, parent_section=None, parent=None, inherited=None):
        if not isinstance(node, dict) or set(node) - {
            "operation", "effectiveStartDate", "effectiveEndDate", "storedStartDate", "values", "children", "contextOnly", "uiContext", "requestedStatus", "resolvedPlanTypeCode", "clearFields"
        }:
            raise ValueError("Unknown or malformed resolved record input")
        if section not in schema.sections_by_discriminator:
            raise ValueError("Unknown current template section: " + section)
        op = node.get("operation", "create" if inherited and inherited[0] == "create" else None)
        # "Update" is user wording for the one current-version Redwood Edit.
        # Normalize before reading date input; a supplied date remains invalid.
        if bo == "absenceLeaveAgreementTemplates" and op == "update":
            op = "edit"
        start = node.get("effectiveStartDate", inherited[1] if inherited and op == "create" else None)
        end = node.get("effectiveEndDate")
        stored_start = None
        if "storedStartDate" in node:
            if (bo != "absenceLeaveAgreementTemplates" or section != bo
                    or (op != "edit" and not (op is None and node.get("contextOnly") is True))):
                raise ValueError("Stored Start Date is read-only context for an existing Leave Agreement")
            stored_start = iso_date(node["storedStartDate"])
        if bo == "absenceLeaveAgreementTemplates" and op == "delete" and node.get("children"):
            raise ValueError("Delete the current Leave Agreement as one parent action; do not synthesize child mutations or a cascade")
        if bo == "absenceCertifications" and op in {"end-date", "zap", "delete-changes"} and node.get("children"):
            raise ValueError("Certification End Date/Delete is one parent action; do not synthesize child mutations")
        if bo == "absenceLeaveAgreementTemplates" and parent is not None and op == "create" and inherited[0] != "create":
            if inherited[0] not in {"edit", None} or inherited[1] is None:
                raise ValueError("Adding a Leave Agreement child requires the exact current parent's stored Start Date")
            if start != inherited[1]:
                raise ValueError("A new Leave Agreement child must use the current parent's stored Start Date; "
                                 "a new date-effective intent is unavailable")
        if (bo == "absenceTypes" and section in HIERARCHY and op == "create" and inherited
                and start != inherited[1]):
            raise ValueError("New type hierarchy inherits the parent create date; a different child date is unsupported")
        row = resolved_values(schema, section, node.get("values", {}), op, node.get("clearFields", []))
        plan_create = bo == "absencePlans" and section == bo and op == "create"
        plan_fixed_maintenance = (bo == "absencePlans" and section == bo
                                  and op in {"update", "correction", "end-date", "delete-changes", "zap"}
                                  and any(field in row for field in ("AbsencePlanUOM", "ProcessingLevelCode")))
        if "resolvedPlanTypeCode" in node or plan_fixed_maintenance:
            from absence_task_contracts import PLAN_TYPE_CODES
            resolved_type = node.get("resolvedPlanTypeCode")
            if not plan_fixed_maintenance:
                raise ValueError("resolvedPlanTypeCode applies only to existing plan rows supplying Unit of Measure or Processing Level")
            if not isinstance(resolved_type, str) or resolved_type not in PLAN_TYPE_CODES:
                raise ValueError("Plan maintenance requires resolvedPlanTypeCode from the exact target before supplying Unit of Measure or Processing Level")
            identity = row.get("AbsencePlanId")
            if not identity or not re.fullmatch(r"[1-9][0-9]*", identity):
                raise ValueError("Resolved plan type context requires the exact returned plan identity")
            plan_type_contexts.append({"rowIndex": len(sections[bo]),
                                       "AbsencePlanId": identity, "AbsencePlanTypeCode": resolved_type})
        if "requestedStatus" in node and not plan_create:
            raise ValueError("requestedStatus is only supported on a plan parent create")
        if plan_create:
            requested_status = node.get("requestedStatus")
            if not isinstance(requested_status, str) or not requested_status.strip():
                raise ValueError("Plan create requires requestedStatus from resolved intake")
            # Intake resolves an explicit choice, or Active when omitted, via
            # the existing live lookup. Never derive this from a staged row.
            row.setdefault("AbsencePlanStatusCode", requested_status)
            if row["AbsencePlanStatusCode"] != requested_status:
                raise ValueError("Plan status differs from requestedStatus; temporary status substitution is forbidden")
            plan_status_intents.append({"rowIndex": len(sections[bo]), "statusCode": requested_status})
            for field, value in defaults.items():
                if field not in row:
                    row[field] = value
                    label = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", field)
                    plan_default_intents.append({"rowIndex": len(sections[bo]),
                        "path": "absencePlans." + field, "before": None, "after": value,
                        "reason": label + ": requester-supplied omitted-value default"})
            if row.get("AbsencePlanTypeCode") == "ORA_ANC_COMP":
                from absence_task_contracts import COMPENSATORY_PLAN_FIXED_VALUES
                for field, value in COMPENSATORY_PLAN_FIXED_VALUES.items():
                    if field not in row:
                        row[field] = value
                        label = re.sub(r"(?<=[a-z])(?=[A-Z])", " ", field)
                        plan_default_intents.append({"rowIndex": len(sections[bo]),
                            "path": "absencePlans." + field, "before": None, "after": value,
                            "reason": label + ": fixed Compensatory plan setting from the UI contract"})
        if "uiContext" in node and bo != "absenceCertifications":
            raise ValueError("uiContext applies only to certification Redwood field validation")
        if stored_start is not None:
            identity = row.get("AbsenceAgreementId")
            if not identity or not re.fullmatch(r"[1-9][0-9]*", identity):
                raise ValueError("Stored Start Date context requires the exact returned Leave Agreement identity")
            leave_contexts.append({"AbsenceAgreementId": identity, "storedStartDate": stored_start})
        # Documented create defaults, applied before rendering/approval only.
        # Omission is not an explicit blank or a request to clear a value.
        # Lookup evidence remains required by the task before submission.
        if bo == "absenceTypes" and section == bo and op == "create":
            pattern = row.get("AbsencePatternCode")
            if pattern in ("GENERIC", "II", "MAP"):
                row.setdefault("PartialDayCode", "N" if pattern == "MAP" else "A")
                row.setdefault("MaximumDuration", "4160")
        if (bo == "absencePlans" and section == bo and op == "create"
                and row.get("AbsencePlanTypeCode") == "A"):
            row.setdefault("RoundingRule", "ORA_ANC_RND_NONE")
        if "RestAction" in row or "effectiveOf" in row:
            raise ValueError("Supply semantic operation/date, never caller-authored controls")
        details = attributes(schema, section)
        context_only = node.get("contextOnly", False)
        if not isinstance(context_only, bool):
            raise ValueError("contextOnly must be a boolean")
        if context_only:
            if section != bo or bo not in ("absenceTypes", "absencePlans", "absenceCategories", "absenceLeaveAgreementTemplates") or op is not None:
                raise ValueError("Only a type/plan/category/leave agreement root may be a metadata-only context without operation")
            identity = {a["AttributeName"] for a in details.values()
                        if a.get("AttributeMapKeyReferenceType") == "LOCAL"}
            for a in details.values():
                if a.get("AttributeMapKeyReferenceType") == "LOCAL":
                    identity.update(user_keys(a))
            if set(row) - identity:
                raise ValueError("Metadata-only root must contain identity context only")
        else:
            if op is None:
                raise ValueError("An explicit operation is required")
            for field, attr in details.items():
                if attr.get("AttributeMapKeyReferenceType") != "LOCAL":
                    continue
                if bo == "absenceTypes" and section == "plans" and field == "AbsenceTypePlanId":
                    if field in row:
                        raise ValueError("Type-plan associations must not supply AbsenceTypePlanId")
                    continue
                if op == "create":
                    if field in row:
                        raise ValueError("Create IDs must not be copied or supplied: " + field)
                    if bo == "absenceTypes" and HIERARCHY.get(section) == field:
                        if strategy == NATIVE_USER_KEYS:
                            continue
                        if not attr.get("DataLength") or int(attr["DataLength"]) < 15:
                            raise ValueError("Current LOCAL key contract cannot carry safe 15-digit keys")
                        value = str(100000000000000 + secrets.randbelow(900000000000000))
                        while value in generated:
                            value = str(100000000000000 + secrets.randbelow(900000000000000))
                        generated.add(value)
                        row[field] = value
                elif not row.get(field):
                    raise ValueError("Non-create requires exact returned identity: " + field)
            if parent is not None:
                parent_link(schema, section, row, parent_section, parent)
            # These tasks retain a physical create date as well as effectiveOf.
            # This maps an already resolved business date; it is not a default.
            if op == "create" and section == bo:
                physical_start = bo == "absenceReasons"
                if bo == "absenceCategories":
                    from absence_source_io import core_modules
                    metadata, _ = core_modules()
                    physical_start = metadata.is_required_for_create(details.get("EffectiveStartDate", {}))
                if physical_start:
                    require_equal(row, "EffectiveStartDate", iso_date(start))
            if bo == "absenceTypes":
                controls = type_controls(section, op, start, end)
            else:
                from absence_task_contracts import derive_controls
                control_stored_start = stored_start if section == bo else inherited[1] if inherited else None
                controls = derive_controls(bo, section, op, start, end,
                                           stored_start=control_stored_start,
                                           registered_sections=registered_sections(schema))
            row.update(controls)
            sections.setdefault(section, []).append(row)
            operations.setdefault(section, []).append(op)
            nullification_intents.extend({"section": section, "rowIndex": len(sections[section]) - 1,
                                         "field": field} for field in node.get("clearFields", []))
            if bo == "absenceCertifications":
                certification_contexts.setdefault(section, []).append(deepcopy(node.get("uiContext", {})))
        for child, nodes in node.get("children", {}).items():
            if not isinstance(nodes, list):
                raise ValueError("Children must be arrays of resolved records")
            for child_node in nodes:
                visit(child, child_node, section, row, (op, stored_start if stored_start is not None else start))

    for node in deepcopy(intent["records"]):
        visit(bo, node)
    # Use registered section order, which core validates as the DAT contract.
    sections = {s.discriminator: sections[s.discriminator] for s in schema.sections
                if s.discriminator in sections}
    model = {"businessObject": bo, "sections": sections, "operations": operations,
             "contractSha256": contract_fingerprint(schema),
             "generatedKeys": sorted(generated), "status": "offline_prepared_not_approved",
             "requires": ["current metadata and lookup evidence", "live child-key collision check" if generated else
                          "exact target identity verification", "core Data Loader validation, preview and approval"]}
    if strategy:
        model["hierarchyKeyStrategy"] = strategy
        model["requires"].append("complete post-load hierarchy reconciliation")
    if nullification_intents:
        model["nullificationIntents"] = nullification_intents
        model["requires"].append("verify explicitly cleared fields read back as null after load")
    if plan_status_intents:
        model["planStatusIntents"] = plan_status_intents
        model["requires"].append("verify saved plan status matches requestedStatus after load")
    if plan_default_intents:
        model["planDefaultIntents"] = plan_default_intents
    if plan_type_contexts:
        model["planTypeContexts"] = plan_type_contexts
        model["planTypeContextSha256"] = leave_context_fingerprint(plan_type_contexts)
        model["requires"].append("verify resolved plan type against the exact target identity and operation date before preview")
    if bo == "absenceCertifications":
        model["certificationUiContexts"] = certification_contexts
        model["certificationUiContextSha256"] = leave_context_fingerprint(certification_contexts)
        model["requires"].append("fresh target Redwood visibility, retained before-state and resolved-meaning provenance before preview")
    if leave_contexts:
        model["leaveCurrentContexts"] = leave_contexts
        model["leaveCurrentContextSha256"] = leave_context_fingerprint(leave_contexts)
        model["requires"].append("verify current parent stored Start Date before Edit or child creation")
    if bo == "absenceLeaveAgreementTemplates" and any(
            op in {"edit", "delete"} for rows in operations.values() for op in rows):
        model["requires"].append("verify native current-version adapter mapping for every included Edit or Delete section")
        if not leave_contexts and any(op == "create" for section, rows in operations.items() if section != bo for op in rows):
            model["requires"].append("verify current parent stored Start Date before child creation")
    if bo in ("absenceLeaveAgreementTemplates", "absenceCertifications"):
        for section, rows in sections.items():
            for index, row in enumerate(rows):
                if row.get("EffectiveStartDate"):
                    model["requires"].append(
                        f"current {bo}/{section}/{operations[section][index]} Fusion evidence for dual date population before preview")
    limitations = root_create_metadata_limitations(schema, model)
    if limitations:
        model["metadataLimitations"] = limitations
        model["requires"].extend(ROOT_CREATE_METADATA_REQUIREMENTS)
    validate_model(schema, model)
    resolutions = resolve_type_create_rule_cells(schema, model)
    if resolutions:
        model["fieldResolutions"] = resolutions
        validate_model(schema, model)
    return model


def check_exact_source(schema, model, content):
    from absence_source_io import read_rows, validate_rows
    validate_model(schema, model)
    validate_rows(content, schema)
    actual = read_rows(content)
    # Omitted and explicitly empty are different business decisions. Never
    # erase that distinction when checking the bytes that will be uploaded.
    if actual != model["sections"]:
        raise ValueError("Exact DAT rows differ from the prepared model")
    validate_graph(schema, actual)
    return {"status": "offline_source_verified_not_approved", "sha256": hashlib.sha256(content).hexdigest(),
            "contractSha256": model["contractSha256"],
            "requires": model["requires"],
            "metadataLimitations": model.get("metadataLimitations", []),
            "fieldResolutions": model.get("fieldResolutions", []),
            "rowCounts": {k: len(v) for k, v in actual.items()}}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--contract", required=True, type=Path)
    parser.add_argument("--intent", type=Path, help="Resolved nested business rows; prepare mode")
    parser.add_argument("--output-dir", type=Path, help="New local directory; never overwritten")
    parser.add_argument("--model", type=Path, help="Prepared model for verify mode")
    parser.add_argument("--verify", type=Path, help="Exact DAT or single-DAT ZIP to check offline")
    args = parser.parse_args(argv)
    try:
        from absence_source_io import checked_local_path, load_contract, render_rows, write_new_artifact
        # Check every selected path before importing Core or reading input data.
        args.contract = checked_local_path(args.contract)
        for name in ("intent", "model", "verify"):
            value = getattr(args, name)
            if value is not None:
                setattr(args, name, checked_local_path(value))
        if args.output_dir is not None:
            args.output_dir = checked_local_path(args.output_dir, must_exist=False, directory=True)
            if args.output_dir.exists():
                raise ValueError("Preparation output directory already exists; never overwrite an earlier run")
        schema = load_contract(args.contract)
        if args.verify:
            if not args.model or args.intent or args.output_dir:
                raise ValueError("Verify requires --model and excludes prepare arguments")
            model = json.loads(args.model.read_text(encoding="utf-8"))
            raw = args.verify.read_bytes()
            if args.verify.suffix.lower() == ".zip":
                # Parse the same captured bytes used for the archive digest.
                with zipfile.ZipFile(io.BytesIO(raw)) as archive:
                    entries = archive.infolist()
                    if len(entries) != 1 or not entries[0].filename.lower().endswith(".dat"):
                        raise ValueError("Expected exactly one DAT member and no other ZIP entries")
                    member = entries[0]
                    member_path = Path(member.filename.replace("\\", "/"))
                    if (member_path.is_absolute() or re.match(r"^[A-Za-z]:", member.filename)
                            or ".." in member_path.parts
                            or (member.external_attr >> 16) & 0o170000 == 0o120000
                            or member.flag_bits & 1):
                        raise ValueError("Unsafe or encrypted DAT archive member")
                    if entries[0].file_size > 50_000_000:
                        raise ValueError("DAT exceeds the 50 MB local verification limit")
                    content = archive.read(entries[0])
            else:
                content = raw
            receipt = check_exact_source(schema, model, content)
            receipt["archiveSha256"] = hashlib.sha256(raw).hexdigest()
        else:
            if not args.intent or not args.output_dir or args.model:
                raise ValueError("Prepare requires --intent and --output-dir")
            model = build_model(schema, json.loads(args.intent.read_text(encoding="utf-8")))
            content = render_rows(schema, model["sections"])
            receipt = check_exact_source(schema, model, content)
            args.output_dir.mkdir(mode=0o700, parents=True, exist_ok=False)
            for name, data in (
                (schema.discriminator + ".dat", content),
                ("prepared-model.json", (json.dumps(model, indent=2) + "\n").encode("utf-8")),
                ("source-validation.json", (json.dumps(receipt, indent=2) + "\n").encode("utf-8")),
            ):
                write_new_artifact(args.output_dir / name, data)
        print(json.dumps(receipt))
        return 0
    except (ValueError, OSError, KeyError, TypeError, zipfile.BadZipFile) as exc:
        print(json.dumps({"status": "failed", "stage": "offline_absence_source",
                          "failure_class": "input_validation", "message": str(exc),
                          "recommended_action": "Correct the resolved input/contract; do not upload or retry Fusion"}))
        return 1


if __name__ == "__main__":
    sys.exit(main())
