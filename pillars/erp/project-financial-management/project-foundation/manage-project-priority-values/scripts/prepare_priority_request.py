"""Local Project Priority validation, route selection and native FSM preparation.

No authentication, network, approval or submission implementation lives here.
The owning skills perform live reference checks and execution.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import stat
import sys
import zipfile
from datetime import date, datetime, timezone
from decimal import Decimal
from pathlib import Path, PurePosixPath
from xml.etree import ElementTree as ET

TASK = "PJF_MANAGE_PROJECT_PRIORITY_VALUES"
LOOKUP = "PJF_PROJECT_PRIORITY_CODE"
PARENT = "FND_APP_STANDARD_LOOKUP.csv"
CHILD = "ORA_FND_APP_STANDARD_LOOKUP_CODE.csv"
ASM = "ASM_SETUP_CSV_METADATA.xml"
HEADERS = {
    PARENT: "LookupType,Meaning,Description,CreatedBy,CreationDate,LastUpdatedBy,LastUpdateDate,LastUpdateLogin,ModuleId,CustomizationLevel,RestAccessSecured,BossAppPackageName,BossAppPackageVersion,BossModuleName,BossIdentifier".split(","),
    CHILD: "FND_APP_STANDARD_LOOKUP.LookupType,LookupCode,Meaning,Description,EnabledFlag,StartDateActive,EndDateActive,DisplaySequence,CreatedBy,CreationDate,LastUpdatedBy,LastUpdateDate,LastUpdateLogin,Tag".split(","),
}
MANAGED = {"Meaning", "Description", "EnabledFlag", "StartDateActive", "EndDateActive", "DisplaySequence", "Tag"}
OPTIONAL = {"Description", "StartDateActive", "EndDateActive", "DisplaySequence", "Tag"}
# Exact customer-code columns supported by the traced native CSV -> XML
# explicit-null importer contract. Parent Description has its own qualified contract.
NATIVE_CODE_CLEAR_FIELDS = frozenset({"Description", "Tag", "StartDateActive", "EndDateActive", "DisplaySequence"})
NATIVE_PARENT_CLEAR_FIELDS = frozenset({"Description"})


class NativeClearContractError(ValueError):
    """A valid clear intent with no established native import representation."""

    def __init__(self, scope, fields):
        fields = sorted(set(fields))
        message = "FSM clear semantics are unverified for " + scope + ": " + ", ".join(fields)
        super().__init__(message + "; no ZIP prepared")
        self.diagnostic = {
            "status": "blocked",
            "failure_class": "catalog_or_metadata_mismatch",
            "reason_code": "native_clear_contract_missing",
            "scope": scope,
            "fields": fields,
            "native_clear_representation": "TBD",
            "message": message,
            "mutation_allowed": False,
            "zip": None,
            "submission_occurred": False,
            "next_action": "Establish the exact task importer's field-specific clear representation for the selected release; re-author the mapping and rerun validation. Do not substitute another writer or infer success from an empty native cell.",
        }


PARENT_OPERATIONS = {
    "update_lookup_type": {"Meaning", "Description"},
    "update_lookup_security": {"RestAccessSecured"},
}
SECURITY_CHOICES = {"anonymous": "ANON", "authenticated": "AUTH", "secure": "SECURE"}
PARENT_FIELDS = {"LookupType", "Meaning", "Description", "ModuleId", "CustomizationLevel", "RestAccessSecured"}
NATIVE_TYPES = {
    "FND_APP_STANDARD_LOOKUP": "string,string,string,string,dateTime,string,dateTime,string,string,string,string,string,string,string,string",
    "ORA_FND_APP_STANDARD_LOOKUP_CODE": "string,string,string,string,date,date,long,string,dateTime,string,dateTime,string,string",
}


def read_request(path):
    def pairs(values):
        result = {}
        for key, value in values:
            if key in result:
                raise ValueError("Duplicate JSON property")
            result[key] = value
        return result
    def invalid(_):
        raise ValueError("Non-finite JSON number")
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=pairs, parse_constant=invalid, parse_float=Decimal)


def normalize(request):
    if isinstance(request, dict) and isinstance(request.get("operation"), str) and request["operation"] in PARENT_OPERATIONS:
        return normalize_parent_request(request)
    if not isinstance(request, dict) or set(request) - {"operation", "channel", "delivery", "language", "records"}:
        raise ValueError("Unknown request field or invalid request object")
    operation = request.get("operation", "create")
    channel = request.get("channel", "auto")
    delivery = request.get("delivery", "configuration")
    language = request.get("language", "service-default")
    if any(not isinstance(value, str) for value in (operation, channel, delivery)) or operation not in {"create", "update", "update_dff"} or channel not in {"auto", "rest", "fsm"} or delivery not in {"configuration", "native-package"}:
        raise ValueError("Unsupported operation, channel or delivery")
    if not isinstance(language, str) or (language != "service-default" and (not re.fullmatch(r"[A-Za-z]{2,8}(?:-[A-Za-z0-9]{1,8})*", language) or len(language) > 63 or language.lower() in {"und", "mul", "mis", "zxx"})):
        raise ValueError("Unresolved language context")
    if channel == "rest" and delivery == "native-package":
        raise ValueError("REST cannot deliver a native FSM package; clarify the conflicting request")
    if channel == "fsm" or delivery == "native-package":
        route = "fsm"
    elif channel == "rest":
        route = "rest"
    else:
        route = "fsm" if operation in {"create", "update"} and language == "service-default" else "rest"
    if route == "fsm" and (operation not in {"create", "update"} or language != "service-default"):
        raise ValueError("FSM supports service-default base creates and updates only; no automatic route fallback")
    rows = request.get("records")
    if not isinstance(rows, list) or not rows or len(rows) > 500:
        raise ValueError("Supply between 1 and 500 priority records")
    has_dff = any(isinstance(row, dict) and "dff" in row for row in rows)
    if operation == "update" and has_dff:
        raise ValueError("Use separate standard update and explicit update_dff requests")
    if has_dff and channel == "auto" and delivery == "configuration" and len(rows) == 1:
        route = "rest"
    normalized, mappings, codes, meanings = [], [], set(), set()
    pending_dff = []
    for position, source in enumerate(rows, 1):
        if not isinstance(source, dict) or set(source) - (MANAGED | {"LookupCode", "LookupType", "dff"}):
            raise ValueError("Unknown or excluded priority field")
        if "LookupType" in source and source["LookupType"] != LOOKUP:
            raise ValueError("Conflicting Project Priority lookup type")
        code = source.get("LookupCode")
        if not isinstance(code, str) or not code.strip() or len(code.strip()) > 30 or any(ord(c) < 32 for c in code):
            raise ValueError("LookupCode must be nonblank text of at most 30 characters")
        if operation == "create":
            code = code.strip()
            if not re.fullmatch(r"[A-Z0-9_]+", code):
                raise ValueError("New LookupCode requires uppercase ASCII letters, digits or underscore")
        elif code != code.strip():
            raise ValueError("Update identity cannot contain outside whitespace")
        if code in {"HIGH", "MEDIUM", "LOW"} or code in codes:
            raise ValueError("Protected or duplicate code")
        codes.add(code)
        if "dff" in source:
            values = source["dff"]
            if not isinstance(values, dict) or not values or any(not isinstance(k, str) or not isinstance(v, str) or not v.strip() or any(ord(c) < 32 for c in v) for k, v in values.items()):
                raise ValueError("DFF requires nonblank text values keyed by resolved deployed segment names; metadata validation is still required")
            if any(c.isspace() for c in code):
                raise ValueError("DFF writes on space-containing codes require a verified item-link contract; no rename or route fallback")
            pending_dff.append({"identity": code, "desired": dict(values)})
        if operation == "update_dff" and ("dff" not in source or set(source) & MANAGED):
            raise ValueError("update_dff requires dff only, without standard-field changes")
        body = {key: value for key, value in source.items() if key in MANAGED}
        if operation == "create" and "Meaning" not in body:
            raise ValueError("Meaning is required for create")
        if operation == "update" and not body:
            raise ValueError("Update requires at least one requested change")
        for key, value in list(body.items()):
            if operation == "create" and key in OPTIONAL and (value is None or value == ""):
                body[key] = None
                continue
            if value is None:
                if operation == "update" and key in OPTIONAL:
                    continue
                raise ValueError("Null requires an optional field; create leaves it empty and update requests a clear")
            if key in {"Meaning", "Description", "Tag"}:
                if not isinstance(value, str) or not value.strip() or len(value) > {"Meaning": 80, "Description": 240, "Tag": 150}[key]:
                    raise ValueError(key + " is blank, invalid or too long")
            elif key == "EnabledFlag":
                if type(value) is bool:
                    body[key] = "Y" if value else "N"
                elif isinstance(value, str) and value in {"Y", "N"}:
                    pass
                else:
                    raise ValueError("EnabledFlag requires Y/N or a business boolean choice")
            elif key.endswith("DateActive"):
                if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
                    raise ValueError("Dates require YYYY-MM-DD")
                date.fromisoformat(value)
            elif key == "DisplaySequence":
                if type(value) not in (int, float, Decimal):
                    raise ValueError("DisplaySequence requires a finite nonnegative JSON number within 0 through 999999999999999999")
                exact = Decimal(str(value))
                if not exact.is_finite() or not 0 <= exact <= 999999999999999999:
                    raise ValueError("DisplaySequence requires a finite nonnegative JSON number within 0 through 999999999999999999")
                body[key] = int(exact)
        if body.get("StartDateActive") and body.get("EndDateActive") and body["EndDateActive"] < body["StartDateActive"]:
            raise ValueError("End date precedes start date")
        if "Meaning" in body:
            if body["Meaning"] in meanings:
                raise ValueError("Duplicate requested Meaning under the task collision policy")
            meanings.add(body["Meaning"])
        if operation == "create":
            body = {"LookupCode": code, **body}
            body.setdefault("EnabledFlag", "Y")
        # Keep explicit clear intent distinct from both zero and omission.
        # The selected execution route must establish its clear representation.
        sequence_clear = operation == "update" and "DisplaySequence" in body and body["DisplaySequence"] is None
        normalized.append({"identity": code, "body": body})
        for field in ["LookupCode", *sorted(MANAGED)]:
            supplied = field in source
            prepared = code if field == "LookupCode" else body.get(field)
            create_empty = operation == "create" and supplied and field in OPTIONAL and prepared is None
            mappings.append({"row": position, "field": field, "supplied": supplied,
                             "business_value": str(source[field]) if isinstance(source.get(field), Decimal) else source.get(field), "prepared_value": prepared,
                             "business_value_encoding": "exact decimal number text" if isinstance(source.get(field), Decimal) else "JSON value",
                             "provenance": "supplied numeric sequence; discard fractional part toward zero after range validation" if field == "DisplaySequence" and prepared is not None and supplied else "explicit empty create optional normalized to null; no inferred default" if create_empty else "explicit sequence clear retained as null; selected route clear contract required" if field == "DisplaySequence" and sequence_clear else "supplied" if supplied else "create default Y" if operation == "create" and field == "EnabledFlag" else "omitted; preserve on update" if operation != "create" else "omitted; empty native cell, effect unverified" if route == "fsm" else "omitted from create payload; saved default unverified",
                             "native_column": field if route == "fsm" else None,
                             "fsm_blank_semantics": "explicit empty optional on create; independent saved-state verification required" if route == "fsm" and create_empty else "explicit null through traced native CSV/XML importer; independent saved-state verification required" if route == "fsm" and operation == "update" and supplied and field in NATIVE_CODE_CLEAR_FIELDS and prepared is None else "unverified for absent create optionals" if route == "fsm" and operation == "create" and field in OPTIONAL and not supplied else None})
    return {"task_code": TASK, "lookup_type": LOOKUP, "operation": operation, "channel": route,
            "language": language.lower(), "status": "prepared_not_approved", "provisional": route == "fsm",
            "mutation_allowed": False, "execution_availability": "pending_native_preparation" if route == "fsm" else "held_pending_write_route_qualification",
            "records": normalized, "mappings": mappings,
            "pending_dff": pending_dff,
            "execution_phases": (["DFF_UPDATE"] if operation == "update_dff" else (["FSM_BASE_CREATE" if operation == "create" else "FSM_BASE_UPDATE"] if route == "fsm" else ["REST_BASE_CREATE" if operation == "create" else "REST_BASE_UPDATE"]) + (["DFF_UPDATE_AFTER_VERIFIED_BASE"] if pending_dff else [])),
            "required_live_checks": ["configured authenticated target and authorized business operation", "complete current code/Meaning state", "customer ownership for updates", "merged stored/requested update dates", "fresh baseline before execution", "deployed DFF metadata and complete child state when requested", "independent saved-state verification"],
            "submission_owner": "core.data-loader interactive session" if route == "fsm" else "core.fusion-api.apps-common.lookups supported workflow"}


def normalize_parent_request(request):
    """Prepare fixed-lookup parent intent, separately from priority-code rows."""
    if set(request) - {"operation", "channel", "delivery", "language", "changes"}:
        raise ValueError("Parent changes cannot include records, keys or child fields")
    operation = request["operation"]
    channel, delivery = request.get("channel", "auto"), request.get("delivery", "configuration")
    if not isinstance(channel, str) or channel not in {"auto", "rest", "fsm"} or delivery not in ("configuration", "native-package") or channel == "rest" and delivery == "native-package":
        raise ValueError("Conflicting or unsupported parent channel/delivery")
    route = "rest" if channel == "rest" else "fsm"
    if request.get("language", "service-default") != "service-default":
        raise ValueError("Parent preparation supports service-default language only")
    changes = request.get("changes")
    if not isinstance(changes, dict) or not changes:
        raise ValueError("Parent update requires nonempty changes")
    if set(changes) & {"Module", "ModuleId", "ModuleName"}:
        raise ValueError("Module changes are outside this skill's supported scope")
    if "CustomizationLevel" in changes:
        raise ValueError("Configuration-level changes are outside this skill's supported scope")
    if set(changes) - PARENT_OPERATIONS[operation]:
        raise ValueError("Parent operation accepts only its declared non-key fields; request REST security separately")
    body, mappings = {}, []
    for field, value in changes.items():
        if field == "RestAccessSecured":
            if not isinstance(value, str) or value.casefold() not in SECURITY_CHOICES:
                raise ValueError("REST access requires Anonymous, Authenticated or Secure; no inferred setting")
            body[field] = SECURITY_CHOICES[value.casefold()]
            provenance = "explicit business choice mapped to documented REST access code; verify target contract"
        elif value is None and field == "Description":
            body[field] = None
            provenance = "explicit parent description clear; verify nullable target metadata and saved state"
        elif isinstance(value, str) and value.strip() and len(value) <= {"Meaning": 80, "Description": 240}[field]:
            body[field] = value
            provenance = "supplied parent value; preserve exact text"
        else:
            raise ValueError("Parent " + field + " is blank, invalid or too long")
        mappings.append({"scope": "lookup_type", "field": field, "business_value": value,
                         "prepared_value": body[field], "provenance": provenance})
    return {"task_code": TASK, "lookup_type": LOOKUP, "operation": operation,
            "scope": "lookup_type", "channel": route, "language": "service-default", "provisional": route == "fsm",
            "status": "pending_parent_state", "mutation_allowed": False,
            "execution_availability": "pending_native_preparation" if route == "fsm" else "held_pending_write_route_qualification",
            "records": [], "parent_change": {"identity": LOOKUP, "body": body},
            "mappings": mappings, "pending_dff": [],
            "execution_phases": [("FSM_" if route == "fsm" else "REST_") + ("LOOKUP_SECURITY_UPDATE" if operation == "update_lookup_security" else "LOOKUP_TYPE_UPDATE")],
            "required_live_checks": ["exact fixed parent and complete code baseline", "target-bound writable parent describe", "native acquisition and persistent Data Loader Task Hook" if route == "fsm" else "policy-qualified public REST write route", "exact owner approval including REST visibility impact when requested", "fresh pre-dispatch baseline", "independent parent and child preservation verification"],
            "submission_owner": "core.data-loader interactive session" if route == "fsm" else "core.fusion-api.apps-common.lookups public standard-lookup workflow; policy qualification required"}


def state_fingerprint(parent, items):
    """Hash preserved data, separately from evidence timestamps and transient links."""
    def stable(value):
        if isinstance(value, dict):
            return {key: stable(item) for key, item in value.items() if key not in {"links", "@context"}}
        if isinstance(value, list):
            return [stable(item) for item in value]
        return value
    state = {"parent": stable(parent), "items": sorted((stable(row) for row in items), key=lambda row: row["LookupCode"])}
    return hashlib.sha256(json.dumps(state, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def validate_parent_state(plan, snapshot, schema_evidence, environment):
    """Reconcile parent-only deltas; never qualifies or performs a live write."""
    operation = plan.get("operation")
    change = plan.get("parent_change", {})
    if operation not in PARENT_OPERATIONS or plan.get("channel") not in {"rest", "fsm"} or plan.get("lookup_type") != LOOKUP or change.get("identity") != LOOKUP:
        raise ValueError("Exact Project Priority parent operation required")
    body = change.get("body")
    if not isinstance(body, dict) or not body or set(body) - PARENT_OPERATIONS[operation]:
        raise ValueError("Parent proposal contains missing or excluded fields")
    for evidence in (snapshot, schema_evidence):
        if not isinstance(evidence, dict) or not isinstance(evidence.get("captured_at"), str):
            raise ValueError("Target-bound parent state and describe evidence required")
        captured = datetime.fromisoformat(evidence["captured_at"].replace("Z", "+00:00"))
        if not isinstance(environment, str) or not environment or not isinstance(evidence.get("environment"), str) or evidence["environment"].casefold() != environment.casefold() or captured.tzinfo is None or captured > datetime.now(timezone.utc):
            raise ValueError("Target-bound parent evidence has wrong environment or capture time")
    parent, items = snapshot.get("parent"), snapshot.get("items")
    if not isinstance(parent, dict) or not PARENT_FIELDS <= set(parent) or parent["LookupType"] != LOOKUP or parent["CustomizationLevel"] != "E":
        raise ValueError("Complete exact Extensible parent required")
    if snapshot.get("hasMore") is not False or not isinstance(items, list):
        raise ValueError("Complete code preservation baseline required")
    required_code = MANAGED | {"LookupCode", "CreatedBy", "LastUpdatedBy"}
    if any(not isinstance(row, dict) or not required_code <= set(row) or not isinstance(row["LookupCode"], str) or not row["LookupCode"] for row in items):
        raise ValueError("Complete code preservation rows required")
    if len({row["LookupCode"] for row in items}) != len(items):
        raise ValueError("Duplicate code preservation identity")
    document = schema_evidence.get("describe")
    resources = document.get("Resources") if isinstance(document, dict) else None
    resource = resources.get("standardLookups") if isinstance(resources, dict) else None
    if not isinstance(resource, dict):
        raise ValueError("Actual standardLookups parent describe required")
    delta = {field: value for field, value in body.items()
             if parent[field] != value and not (field == "Description" and value is None and parent[field] == "")}
    if delta:
        item = resource.get("item")
        actions = item.get("actions") if isinstance(item, dict) else None
        if plan["channel"] == "rest" and (not isinstance(actions, list) or not any(action.get("method") == "PATCH" for action in actions if isinstance(action, dict))):
            raise ValueError("Target parent describe does not expose update")
        attrs = resource.get("attributes", [])
        if not isinstance(attrs, list) or any(not isinstance(attr, dict) or not isinstance(attr.get("name"), str) for attr in attrs):
            raise ValueError("Malformed parent attributes")
        attributes = {attr["name"]: attr for attr in attrs}
        if len(attributes) != len(attrs):
            raise ValueError("Ambiguous parent attributes")
        for field, value in delta.items():
            attr = attributes.get(field, {})
            if attr.get("updatable") is not True or attr.get("readOnly") is True or attr.get("type") != "string":
                raise ValueError("Parent field not writable in target describe: " + field)
            if value is None:
                if attr.get("mandatory") is True or attr.get("nullable") is False or not (attr.get("mandatory") is False or attr.get("nullable") is True):
                    raise ValueError("Parent description clear requires nullable target metadata")
            else:
                limit = attr.get("maxLength", attr.get("precision"))
                if limit is None or type(limit) is bool or not str(limit).isdigit() or len(value) > int(limit):
                    raise ValueError("Parent field exceeds or lacks a verified target length: " + field)
    fingerprint = state_fingerprint(parent, items)
    return {**plan, "status": "prepared_not_approved" if delta else "already_configured",
            "mutation_allowed": False, "parent_change": {"identity": LOOKUP, "body": delta},
            "execution_phases": plan["execution_phases"] if delta else [],
            "baseline_sha256": fingerprint, "baseline_state_sha256": fingerprint,
            "execution_availability": plan["execution_availability"] if delta else "no_write_required",
            "preserved_parent_fields": sorted(PARENT_FIELDS - set(body)),
            "preserved_code_count": len(items),
            "mappings": [{**mapping, "before_value": parent[mapping["field"]], "changed": mapping["field"] in delta} for mapping in plan["mappings"]]}


def inspect_template(path, populated=False):
    raw = Path(path).read_bytes()
    if len(raw) > 2_000_000:
        raise ValueError("Template archive exceeds supported size")
    with zipfile.ZipFile(io.BytesIO(raw)) as archive:
        infos = archive.infolist()
        names = [i.filename for i in infos]
        if len(names) != 3 or set(names) != {PARENT, CHILD, ASM}:
            raise ValueError("Template must contain exactly the two native CSV members and ASM metadata")
        if sum(i.file_size for i in infos) > 4_000_000:
            raise ValueError("Template expansion exceeds supported size")
        for info in infos:
            mode = info.external_attr >> 16
            if info.flag_bits & 1 or stat.S_ISLNK(mode) or PurePosixPath(info.filename).is_absolute() or ".." in PurePosixPath(info.filename).parts:
                raise ValueError("Unsafe template member")
        members = {name: archive.read(name) for name in names}
    for name, header in HEADERS.items():
        data = list(csv.reader(io.StringIO(members[name].decode("utf-8-sig"), newline="")))
        if not data or data[0] != header or any(len(row) != len(header) for row in data[1:]) or (not populated and any(any(cell for cell in row) for row in data[1:])):
            raise ValueError("Native template headers changed or template contains data")
    if b"<!DOCTYPE" in members[ASM].upper() or b"<!ENTITY" in members[ASM].upper():
        raise ValueError("Unsafe ASM XML")
    xml = ET.fromstring(members[ASM])
    statuses = xml.findall(".//ProcessStatus")
    if len(statuses) != 1:
        raise ValueError("Native artifact metadata requires exactly one ProcessStatus")
    if (statuses[0].text or "").strip() != "COMPLETED":
        raise ValueError("Native artifact metadata ProcessStatus must be COMPLETED")
    if xml.findtext(".//ObjectShortName") != TASK or xml.findtext(".//ObjectType") != "TASK":
        raise ValueError("Template belongs to another task")
    services = xml.findall(".//ServiceName")
    if len(services) != 1 or services[0].text != "oracle.apps.fnd.applcore.lookups.webservice.LookupWS":
        raise ValueError("Unexpected native lookup importer service")
    scopes = {row.findtext("ScopeValueBoAttributeId"): row.findtext("ScopeValueBoAttributeValue")
              for row in xml.findall(".//MigrationProcessScopeValueCSVMetadataVORow")}
    if scopes.get("lookupType") != LOOKUP or scopes.get("mode") != "edit":
        raise ValueError("Template lookup scope differs")
    entries = xml.findall(".//MigrationProcessBusinessObjectCSVMetadataVORow")
    expected = {"FND_APP_STANDARD_LOOKUP": ("/StandardLookupType1VO/StandardLookupType1VORow", HEADERS[PARENT]),
                "ORA_FND_APP_STANDARD_LOOKUP_CODE": ("/StandardLookupType1VO/StandardLookupType1VORow/Lookup1VO/Lookup1VORow", HEADERS[CHILD][1:])}
    if len(entries) != 2:
        raise ValueError("Unexpected ASM object mapping")
    for row in entries:
        key = row.findtext("BusinessObjectShortName")
        if key not in expected or row.findtext("XmlAttributeTypeList") != NATIVE_TYPES.get(key) or (row.findtext("XmlNodePath"), row.findtext("XmlAttributeList", "").split(",")) != expected.pop(key):
            raise ValueError("ASM row mapping differs")
    return raw, members, xml


def validate_update_state(plan, snapshot, environment):
    """Reconcile a standard update with host-acquired complete current state.

    The host still owns authenticated acquisition, freshness, approval, writable
    schema checks and the public execution workflow. No body is executed here.
    """
    if plan["operation"] != "update" or plan["channel"] not in {"rest", "fsm"}:
        raise ValueError("Update-state validation requires a standard code update")
    if not isinstance(snapshot, dict) or not isinstance(snapshot.get("captured_at"), str):
        raise ValueError("Target-bound snapshot with capture timestamp required")
    captured = datetime.fromisoformat(snapshot["captured_at"].replace("Z", "+00:00"))
    if not environment or snapshot.get("environment", "").casefold() != environment.casefold() or snapshot.get("hasMore") is not False or captured.tzinfo is None or captured > datetime.now(timezone.utc):
        raise ValueError("Complete target-bound update snapshot required")
    parent = snapshot.get("parent", {})
    if parent.get("LookupType") != LOOKUP or parent.get("CustomizationLevel") != "E":
        raise ValueError("Exact extensible Priority parent required")
    items = snapshot.get("items")
    if not isinstance(items, list) or any(not isinstance(r, dict) or not isinstance(r.get("LookupCode"), str) for r in items):
        raise ValueError("Complete current identities required")
    current = {row["LookupCode"]: row for row in items}
    if len(current) != len(items):
        raise ValueError("Ambiguous current identities")
    changes = []
    for row in plan["records"]:
        saved = current.get(row["identity"])
        if saved is None or not (MANAGED | {"CreatedBy", "LastUpdatedBy"}) <= set(saved):
            raise ValueError("Exact complete customer record required")
        if saved["CreatedBy"] == "SEED_DATA_FROM_APPLICATION" or saved["LastUpdatedBy"] == "SEED_DATA_FROM_APPLICATION":
            raise ValueError("Predefined record is protected")
        if any(not isinstance(saved[f], str) or not saved[f] for f in ("CreatedBy", "LastUpdatedBy")):
            raise ValueError("Customer ownership evidence missing")
        saved = dict(saved)
        # An already-empty optional value satisfies a business clear.
        # Normalize only the comparison copy; retain original native bytes.
        for field in OPTIONAL:
            if saved[field] == "":
                saved[field] = None
        sequence = saved["DisplaySequence"]
        if isinstance(sequence, str) and re.fullmatch(r"-?\d{1,18}", sequence):
            saved["DisplaySequence"] = int(sequence)
        elif sequence is not None and type(sequence) is not int:
            raise ValueError("Stored sequence must be exact integer text, integer or null")
        merged = {**saved, **row["body"]}
        start, end = merged["StartDateActive"], merged["EndDateActive"]
        if start is not None:
            date.fromisoformat(start)
        if end is not None:
            date.fromisoformat(end)
        if start and end and end < start:
            raise ValueError("Merged end date precedes start date")
        if "Meaning" in row["body"] and any(other["LookupCode"] != row["identity"] and other.get("Meaning") == merged["Meaning"] for other in items):
            raise ValueError("Resulting Meaning belongs to another code")
        delta = {k: v for k, v in row["body"].items() if saved[k] != v}
        changes.append({"identity": row["identity"], "body": delta, "omitted_fields": sorted(MANAGED - row["body"].keys())})
    changed = any(r["body"] for r in changes)
    return {**plan, "records": changes, "status": "prepared_not_approved" if changed else "already_configured",
            "execution_phases": plan["execution_phases"] if changed else [],
            "execution_availability": plan["execution_availability"] if changed else "no_write_required"}


def prepare_fsm(plan, template, output, project_root, environment, allow_provisional=False, baseline=None, snapshot=None, parent_schema=None, *, schema_from_baseline=False):
    if plan["channel"] != "fsm" or plan["operation"] not in {"create", "update", *PARENT_OPERATIONS} or not allow_provisional:
        raise ValueError("FSM preparation requires an explicitly selected supported native operation")
    project = Path(project_root).resolve(strict=True)
    state = json.loads((project / "state/project-state.json").read_text())
    if not state.get("project_id"):
        raise ValueError("Select an initialized project")
    destination = Path(output).absolute()
    destination = destination.resolve()
    if not destination.is_relative_to(project / "exports") or project.name == "_template" or destination.suffix.lower() != ".zip":
        raise ValueError("FSM ZIP must be a new file under the selected project's exports directory")
    if schema_from_baseline and template is not None:
        raise ValueError("Select either a header-only template or schema from baseline, not both")
    if not schema_from_baseline and template is None:
        raise ValueError("Select a header-only template or explicit schema from baseline")
    if baseline is None or not isinstance(snapshot, dict):
        raise ValueError("FSM requires a fresh populated native baseline and independent complete business snapshot")
    baseline_raw, baseline_members, baseline_xml = inspect_template(baseline, populated=True)
    if schema_from_baseline:
        # This checks native provenance only. The public export workflow owns
        # successful acquisition evidence; local metadata never establishes it.
        for field, expected in (("ProcessType", "EXPORT"), ("CreatedByFlow", "TASK_CSV_SERVICE")):
            values = baseline_xml.findall(".//" + field)
            if len(values) != 1 or (values[0].text or "").strip() != expected:
                raise ValueError("Baseline schema requires native data-export metadata: " + field)
        for field in ("ProcessEnv", "ProcessRelease"):
            values = baseline_xml.findall(".//" + field)
            if len(values) != 1 or not (values[0].text or "").strip():
                raise ValueError("Baseline schema requires unique nonblank metadata: " + field)
        raw, members, xml = baseline_raw, dict(baseline_members), baseline_xml
    else:
        raw, members, xml = inspect_template(template)
    if not isinstance(environment, str) or not environment or xml.findtext(".//ProcessEnv", "").casefold() != environment.casefold():
        raise ValueError("Native schema environment differs from the selected target")
    if baseline_xml.findtext(".//ProcessEnv", "").casefold() != environment.casefold() or baseline_xml.findtext(".//ProcessRelease") != xml.findtext(".//ProcessRelease"):
        raise ValueError("Baseline target/release differs from the native schema source")
    if not isinstance(snapshot.get("captured_at"), str):
        raise ValueError("Snapshot requires an aware capture timestamp")
    captured = datetime.fromisoformat(snapshot["captured_at"].replace("Z", "+00:00"))
    if snapshot.get("environment", "").casefold() != environment.casefold() or snapshot.get("hasMore") is not False or captured.tzinfo is None or captured > datetime.now(timezone.utc):
        raise ValueError("Require complete same-target independently captured current state")
    def table(name):
        return list(csv.DictReader(io.StringIO(baseline_members[name].decode("utf-8-sig"), newline="")))
    parents = table(PARENT)
    parent = snapshot.get("parent", {})
    if not isinstance(parent, dict) or len(parents) != 1 or parents[0]["LookupType"] != LOOKUP or parents[0]["CustomizationLevel"] != "E" or parent.get("LookupType") != LOOKUP or parent.get("CustomizationLevel") != "E":
        raise ValueError("Baseline must contain the one existing extensible Priority parent")
    # Native exports may represent audit users differently from REST. Preserve
    # every native cell; compare business controls here, REST audits after import.
    for field in ("Meaning", "Description", "ModuleId", "CustomizationLevel", "RestAccessSecured"):
        if field not in parent or parents[0][field] != ("" if parent[field] is None else str(parent[field])):
            raise ValueError("Parent baseline differs from independent current state: " + field)
    items = snapshot.get("items")
    if not isinstance(items, list) or any(not isinstance(row, dict) or not isinstance(row.get("LookupCode"), str) for row in items):
        raise ValueError("Complete current code collection required")
    current = {row["LookupCode"]: row for row in items}
    native = table(CHILD)
    if len(current) != len(items) or len({row["LookupCode"] for row in native}) != len(native) or {row["LookupCode"] for row in native} != set(current):
        raise ValueError("Native baseline and independent current identity sets differ")
    for row in native:
        if row[HEADERS[CHILD][0]] != LOOKUP:
            raise ValueError("Unexpected native child parent")
        for field in MANAGED:
            value = current[row["LookupCode"]].get(field)
            observed = row[field].replace("/", "-") if field.endswith("DateActive") else row[field]
            if field not in current[row["LookupCode"]] or observed != ("" if value is None else str(value)):
                raise ValueError("Native baseline differs from independent code state: " + field)
    def native_value(field, value):
        if value is None:
            return ""
        return value.replace("-", "/") if field.endswith("DateActive") else str(value)
    native_by_code = {row["LookupCode"]: row for row in native}
    output_rows, cell_changes = [], []
    parent_delta = {}
    already_configured_codes = []
    if plan["operation"] == "create":
        for row in plan["records"]:
            code, body = row["identity"], row["body"]
            if any(saved["LookupCode"] != code and saved.get("Meaning") == body["Meaning"] for saved in items):
                raise ValueError("Requested Meaning belongs to another code; no implicit replay/upsert")
            if code in current:
                saved = current[code]
                owners = (saved.get("CreatedBy"), saved.get("LastUpdatedBy"))
                if any(not isinstance(owner, str) or not owner or owner == "SEED_DATA_FROM_APPLICATION" for owner in owners):
                    raise ValueError("Existing customer ownership evidence required")
                if plan["pending_dff"]:
                    raise ValueError("Pending DFF intent requires independent child-state verification; no create no-op classification")
                if any(native_by_code[code][field] != native_value(field, value) for field, value in body.items()):
                    raise ValueError("Existing code differs from requested values; explicit update intent required; no implicit replay/upsert")
                already_configured_codes.append(code)
                continue
            output_rows.append({column: LOOKUP if column == HEADERS[CHILD][0] else native_value(column, row["body"].get(column)) for column in HEADERS[CHILD]})
    elif plan["operation"] == "update":
        plan = validate_update_state(plan, snapshot, environment)
        clear_fields = {field for row in plan["records"] for field, value in row["body"].items() if value is None}
        unsupported_clears = clear_fields - NATIVE_CODE_CLEAR_FIELDS
        if unsupported_clears:
            raise NativeClearContractError("lookup_code", unsupported_clears)
        for row in plan["records"]:
            if not row["body"]:
                continue
            merged = dict(native_by_code[row["identity"]])
            for field, value in row["body"].items():
                after = native_value(field, value)
                cell_changes.append({"scope": "lookup_code", "identity": row["identity"], "field": field, "before": merged[field], "after": after})
                merged[field] = after
            output_rows.append(merged)
    else:
        plan = validate_parent_state(plan, snapshot, parent_schema, environment)
        parent_delta = plan["parent_change"]["body"]
        unsupported_clears = {field for field, value in parent_delta.items() if value is None} - NATIVE_PARENT_CLEAR_FIELDS
        if unsupported_clears:
            raise NativeClearContractError("lookup_type", unsupported_clears)
        for field, value in parent_delta.items():
            cell_changes.append({"scope": "lookup_type", "identity": LOOKUP, "field": field, "before": parents[0][field], "after": native_value(field, value)})
    evidence = {"template_sha256": None if schema_from_baseline else hashlib.sha256(raw).hexdigest(),
                "template_release": None if schema_from_baseline else xml.findtext(".//ProcessRelease"),
                "schema_source": {"kind": "baseline" if schema_from_baseline else "template",
                                  "sha256": hashlib.sha256(raw).hexdigest(),
                                  "release": xml.findtext(".//ProcessRelease"),
                                  "asm_sha256": hashlib.sha256(members[ASM]).hexdigest()},
                "baseline_sha256": hashlib.sha256(baseline_raw).hexdigest(),
                "baseline_state_sha256": state_fingerprint(parent, items),
                "snapshot_sha256": hashlib.sha256(json.dumps(snapshot, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()).hexdigest()}
    if already_configured_codes:
        reconciled_mappings = []
        for mapping in plan["mappings"]:
            identity = plan["records"][mapping["row"] - 1]["identity"]
            if identity in already_configured_codes:
                field = mapping["field"]
                omitted_optional = field in OPTIONAL and not mapping["supplied"]
                mapping = {**mapping, "existing_value": current[identity].get(field),
                           "prepared_value": current[identity].get(field) if omitted_optional else mapping["prepared_value"],
                           "provenance": "omitted create optional; preserve existing value without a write" if omitted_optional else mapping["provenance"] + "; matches existing value; no write",
                           "fsm_blank_semantics": None}
            reconciled_mappings.append(mapping)
        plan = {**plan, "mappings": reconciled_mappings}
    if not output_rows and not parent_delta:
        mappings = [{**mapping, "included_in_zip": False, "zip_value": None} for mapping in plan["mappings"]]
        return {**plan, **evidence, "mappings": mappings, "already_configured_codes": already_configured_codes,
                "status": "already_configured", "zip": None, "code_rows": 0, "parent_rows": 0,
                "execution_phases": [], "mutation_allowed": False, "execution_availability": "no_write_required"}
    def render(name, rows):
        text = io.StringIO(newline="")
        writer = csv.DictWriter(text, fieldnames=HEADERS[name], lineterminator="\n", quoting=csv.QUOTE_ALL)
        writer.writeheader()
        writer.writerows(rows)
        return text.getvalue().encode("utf-8")
    members[PARENT] = render(PARENT, [{**parents[0], **{k: native_value(k, v) for k, v in parent_delta.items()}}]) if parent_delta else baseline_members[PARENT]
    members[CHILD] = render(CHILD, output_rows)
    output_bytes = io.BytesIO()
    with zipfile.ZipFile(output_bytes, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for name in (PARENT, CHILD, ASM):
            archive.writestr(name, members[name])
    payload = output_bytes.getvalue()
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("xb") as stream:
        stream.write(payload)
    emitted = {row["LookupCode"]: row for row in output_rows}
    native_mappings = []
    for mapping in plan["mappings"]:
        field = mapping["field"]
        identity = plan["records"][mapping["row"] - 1]["identity"] if "row" in mapping else LOOKUP
        included = identity in emitted if "row" in mapping else bool(parent_delta)
        cell = emitted[identity][field] if included and "row" in mapping else native_value(field, parent_delta.get(field, parent.get(field))) if included else None
        code_clear = (plan["operation"] == "update" and mapping["supplied"]
                      and field in NATIVE_CODE_CLEAR_FIELDS and mapping["business_value"] is None)
        parent_clear = (plan["operation"] == "update_lookup_type"
                        and field in NATIVE_PARENT_CLEAR_FIELDS and mapping["business_value"] is None)
        native_mappings.append({**mapping, "native_column": field, "included_in_zip": included, "zip_value": cell,
                                "prepared_value": current[identity].get(field) if plan["operation"] == "update" and not mapping["supplied"] else mapping["prepared_value"],
                                "fsm_blank_semantics": "explicit null through qualified parent Description native CSV/XML contract; independent saved-state verification required" if parent_clear else "explicit null through traced native CSV/XML importer; independent saved-state verification required" if code_clear else mapping.get("fsm_blank_semantics"),
                                "provenance": "explicit parent Description clear retained as null; native empty CSV cell; preserve all other parent cells and emit no child rows" if parent_clear else "explicit customer-code clear retained as null; native empty CSV cell under traced explicit-null contract" if code_clear else "omitted business update; preserve exact current native cell" if plan["operation"] == "update" and not mapping["supplied"] else mapping["provenance"]})
    return {**plan, **evidence, "mappings": native_mappings, "already_configured_codes": already_configured_codes,
            "zip": str(destination), "sha256": hashlib.sha256(payload).hexdigest(),
            "mutation_allowed": False,
            "execution_availability": "held_pending_write_route_qualification" if plan["pending_dff"] else "pending_data_loader_validation_and_approval",
            "cell_changes": cell_changes,
            "native_artifact_statuses": {"template": None if schema_from_baseline else xml.findtext(".//ProcessStatus").strip(), "baseline": baseline_xml.findtext(".//ProcessStatus").strip()},
            "acquisition_outcome": "not_established_by_local_preparation",
            "parent_rows": 1, "parent_preserved": not bool(parent_delta), "code_rows": len(output_rows), "asm_preserved": True,
            "limitations": ["Preparation does not establish field-specific saved-state behavior", "Native clears outside the scope-specific allowlists remain held", "No execution approval or acceptance established by preparation"]
                            + (["Base-only ZIP excludes DFF values/context; the dependent DFF route is unqualified, so base dispatch remains held"] if plan["pending_dff"] else [])}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True)
    schema_source = parser.add_mutually_exclusive_group()
    schema_source.add_argument("--template", help="Fresh exact-task header-only native schema source")
    schema_source.add_argument("--schema-from-baseline", action="store_true", help="Use the successfully acquired populated baseline as native schema/ASM source; acquisition remains owned by the public export workflow")
    parser.add_argument("--baseline", help="Fresh populated exact-task native export; never a manual counterpart comparison export")
    parser.add_argument("--snapshot", help="Independent complete same-target Apps Common parent/code read envelope")
    parser.add_argument("--update-snapshot", help="Host-acquired complete current state for standard REST merged-date/conflict validation")
    parser.add_argument("--parent-snapshot", help="Target-bound fixed parent and complete code preservation snapshot for parent-only proposals")
    parser.add_argument("--parent-schema", help="Target-bound evidence envelope containing the actual standardLookups describe")
    parser.add_argument("--output")
    parser.add_argument("--project-root")
    parser.add_argument("--environment")
    parser.add_argument("--allow-provisional-fsm", action="store_true", help="Acknowledges native preparation is not saved-state proof; never authorizes import or waives guards")
    args = parser.parse_args()
    plan = normalize(read_request(args.source))
    if plan["operation"] in PARENT_OPERATIONS:
        if not args.parent_schema or not args.environment or args.update_snapshot:
            raise ValueError("Parent proposal requires --parent-schema and --environment; no child-update snapshot")
        if plan["channel"] == "rest":
            if not args.parent_snapshot:
                raise ValueError("REST parent proposal requires --parent-snapshot")
            plan = validate_parent_state(plan, read_request(args.parent_snapshot), read_request(args.parent_schema), args.environment)
        elif args.parent_snapshot:
            raise ValueError("Native parent preparation uses only --snapshot; do not supply a second parent snapshot")
    elif args.parent_snapshot or args.parent_schema:
        raise ValueError("Parent evidence is not a priority-code input")
    if args.update_snapshot:
        if plan["channel"] == "fsm":
            raise ValueError("--update-snapshot is REST-only; native updates require the complete native --snapshot")
        plan = validate_update_state(plan, read_request(args.update_snapshot), args.environment)
    if plan["channel"] == "fsm":
        if not all((args.template or args.schema_from_baseline, args.baseline, args.snapshot, args.output, args.project_root, args.environment)):
            raise ValueError("FSM requires a selected native schema source, baseline, snapshot, new ZIP output, project and environment")
        plan = prepare_fsm(plan, args.template, args.output, args.project_root, args.environment, args.allow_provisional_fsm, args.baseline, read_request(args.snapshot), read_request(args.parent_schema) if args.parent_schema else None, schema_from_baseline=args.schema_from_baseline)
    elif any((args.template, args.schema_from_baseline, args.baseline, args.snapshot, args.output, args.allow_provisional_fsm)):
        raise ValueError("FSM-only arguments conflict with the selected REST route")
    print(json.dumps(plan, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    try:
        main()
    except NativeClearContractError as error:
        print(json.dumps(error.diagnostic, ensure_ascii=False, allow_nan=False), file=sys.stderr)
        raise SystemExit(2)
    except (ValueError, OSError, zipfile.BadZipFile, ET.ParseError, UnicodeError, csv.Error) as error:
        print("Preparation blocked: " + str(error) + ". No submission occurred.", file=sys.stderr)
        raise SystemExit(2)
