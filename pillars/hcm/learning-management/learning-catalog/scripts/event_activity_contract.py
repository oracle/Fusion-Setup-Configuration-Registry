"""Read-only Events mapping and business graph checks; never a load executor.

Core Data Loader owns mapping, captured input, serialization and submission. This module
checks Events business intent against current registered operation facts.
"""
from copy import deepcopy
import csv
import hashlib
import importlib.util
import io
import json
from pathlib import Path

from catalog_access import validate_envelope
from community_create_resolver import attributes, resource
from community_registration_contract import resolve_parent_post

ROOT = "learningEvents"
CHILD = "activities"
PROVIDER = "learning-catalog.manage-events"
SOURCE = "event_activity_contract.collect_observation"
CHECKS = {"exact_registration", "create_actions", "activity_parent", "template_columns", "parent_key_mapping"}
FIELDS = {ROOT: ("learningItemNumber", "learningItemTitle", "learningItemVisibility", "RestAction"),
          CHILD: ("learningItemNumber", "title", "activityType", "startDate", "endDate", "timezone", "RestAction")}
IMPORT_KEYS = {ROOT: ("EventImportKey",), CHILD: ("EventImportKey", "EventActivityImportKey")}


def apex_key_attributes(schema, export_content, csv_content):
    """Verify APEX BO overrides and VO rows against the selected live DL BO.

    This is a narrow fallback for ADF REST registrations whose DL attributes
    collection is empty. It proves keys only; template and Describe prove fields.
    """
    try:
        payload = json.loads(export_content)["jsonPayload"]
        nodes = {}
        overrides = {}
        for section in (ROOT, CHILD):
            records = payload[section]
            if not isinstance(records, list) or len(records) != 1:
                raise ValueError("APEX export has an ambiguous component")
            node = records[0]["hrc_dl_business_objects"]
            override = json.loads(node["metadata_override"])
            live = schema.components[section]
            if (str(node["business_object_id"]) != str(live["BusinessObjectId"])
                    or node["bus_obj_file_discriminator"] != section
                    or node["bus_obj_top_discriminator"] != ROOT
                    or node["object_type"] != "ADF_REST"
                    or node["rest_top_resource"] != ROOT
                    or node["rest_child_resource"] != section):
                raise ValueError("APEX component differs from live DL registration")
            nodes[section], overrides[section] = node, override
        if (str(nodes[ROOT]["business_object_id"]) != str(schema.business_object_id)
                or nodes[ROOT]["parent_business_object_id"] is not None
                or str(nodes[CHILD]["parent_business_object_id"]) != str(schema.business_object_id)):
            raise ValueError("APEX parent component differs from live DL registration")
        def key(override, name, field):
            values = override.get(field)
            return (isinstance(values, list) and len(values) == 1
                    and values[0].get("UserKeySet") == 0
                    and values[0].get("UserKeyAttributes") == name)
        root, child = overrides[ROOT], overrides[CHILD]
        if (root.get("SurrogateId") != "learningItemNumber"
                or not key(root, "EventImportKey", "ObjectUserKeys")
                or child.get("SurrogateId") != "activityNumber"
                or child.get("ParentId") != "learningItemNumber"
                or not key(child, "EventActivityImportKey", "ObjectUserKeys")
                or not key(child, "EventImportKey", "ParentUserKeys")
                or "EventImportKey" not in root.get("ExcludeInPayload", "").split(",")
                or "EventActivityImportKey" not in child.get("ExcludeInPayload", "").split(",")):
            raise ValueError("APEX surrogate, parent or import-key override is incomplete")
        rows = list(csv.DictReader(io.StringIO(csv_content)))
        if not rows or not all({"VO_MAPPING_ID", "VO_ATTRIBUTE_NAME", "REF_TYPE", "INCLUDE_IN_PAYLOAD"} <= set(row) for row in rows):
            raise ValueError("APEX VO mapping CSV is incomplete")
        groups = {}
        for row in rows:
            groups.setdefault(row["VO_MAPPING_ID"], []).append(row)
        if len(groups) != 2 or any(not name for name in groups):
            raise ValueError("APEX VO mapping CSV must identify exactly two components")
        expected = {
            ROOT: {"learningItemNumber": ("LOCAL", "Y"), "EventImportKey": ("", "N"), "RestAction": ("", "N")},
            CHILD: {"learningItemNumber": ("PARENT", "N"), "activityNumber": ("LOCAL", "Y"),
                    "EventImportKey": ("", "N"), "EventActivityImportKey": ("", "N"), "RestAction": ("", "N")},
        }
        assigned = {}
        for section, required in expected.items():
            matches = [group for group in groups.values()
                       if len(group) == len(required)
                       and {r["VO_ATTRIBUTE_NAME"]: (r["REF_TYPE"], r["INCLUDE_IN_PAYLOAD"]) for r in group} == required]
            if len(matches) != 1 or len({r["VO_ATTRIBUTE_NAME"] for r in matches[0]}) != len(matches[0]):
                raise ValueError("APEX VO key mapping is incomplete or ambiguous")
            assigned[section] = matches[0][0]["VO_MAPPING_ID"]
        if assigned[ROOT] == assigned[CHILD]:
            raise ValueError("APEX VO components share one mapping ID")
        attrs = {
            ROOT: [
                {"AttributeName": "learningItemNumber", "AttributeType": "ORA_SURROGATE_KEY",
                 "AttributeMapKeyReferenceType": "LOCAL", "UserKeyAttrNames": "EventImportKey"},
                {"AttributeName": "EventImportKey", "AttributeType": "ORA_USER_KEY"},
            ],
            CHILD: [
                {"AttributeName": "learningItemNumber", "AttributeType": "ORA_PARENT_SURROGATE_KEY",
                 "AttributeMapKeyReferenceType": "PARENT", "UserKeyAttrNames": "EventImportKey"},
                {"AttributeName": "activityNumber", "AttributeType": "ORA_SURROGATE_KEY",
                 "AttributeMapKeyReferenceType": "LOCAL", "UserKeyAttrNames": "EventActivityImportKey"},
                {"AttributeName": "EventImportKey", "AttributeType": "ORA_USER_KEY"},
                {"AttributeName": "EventActivityImportKey", "AttributeType": "ORA_USER_KEY"},
            ],
        }
        return attrs, {"apexExportSha256": hashlib.sha256(export_content.encode()).hexdigest(),
                       "voMappingSha256": hashlib.sha256(csv_content.encode()).hexdigest(),
                       "voMappingIds": assigned}
    except (KeyError, TypeError, AttributeError, json.JSONDecodeError, csv.Error) as exc:
        raise ValueError("APEX key evidence is malformed") from exc


def import_key_mapping(schema, writable):
    """Recognize the registered user-key alternatives, never infer them from names."""
    expected = ((ROOT, "learningItemNumber", "EventImportKey", "ORA_SURROGATE_KEY", "LOCAL"),
                (CHILD, "learningItemNumber", "EventImportKey", "ORA_PARENT_SURROGATE_KEY", "PARENT"),
                (CHILD, "activityNumber", "EventActivityImportKey", "ORA_SURROGATE_KEY", "LOCAL"))
    has_keys = any(a.get("AttributeName") in IMPORT_KEYS[section] or
                   a.get("UserKeyAttrNames") for section in IMPORT_KEYS for a in schema.attributes[section]
                   if a.get("AttributeName") in {*IMPORT_KEYS[section], "learningItemNumber", "activityNumber"})
    if not has_keys:
        return {}
    for section, surrogate, alternative, kind, reference in expected:
        attrs = schema.attributes[section]
        matches = [a for a in attrs if a.get("AttributeName") == surrogate]
        if (len(matches) != 1 or matches[0].get("AttributeType") != kind or
                matches[0].get("AttributeMapKeyReferenceType") != reference or
                matches[0].get("UserKeyAttrNames") != alternative):
            raise ValueError("Incomplete registered import-key alternative for " + section + "." + surrogate)
        keys = [a for a in attrs if a.get("AttributeName") == alternative]
        columns = list(schema.sections_by_discriminator[section].attribute_names)
        if (len(keys) != 1 or keys[0].get("AttributeType") != "ORA_USER_KEY" or
                columns.count(alternative) != 1 or alternative in writable[section]):
            raise ValueError("Import key must be a unique registered template control: " + alternative)
    return {k: list(v) for k, v in IMPORT_KEYS.items()}
_spec = importlib.util.spec_from_file_location("_event_create_validation",
    Path(__file__).resolve().parents[1] / "manage-events/scripts/validate_create_contract.py")
_validator = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_validator)


def applies(request):
    # Every parent create needs activities, even if scope flags were omitted.
    return request.get("task") == "manage-events" and request.get("operation") == "create"


def collect_observation(envelope, schema, registration, describe, apex_evidence=None):
    fact = {**{k: deepcopy(envelope[k]) for k in ("binding", "checked_at", "expires_at")},
            "provider": PROVIDER, "source": SOURCE,
            "business_object_id": str(schema.business_object_id)}
    try:
        resolve_parent_post(schema, registration, ROOT, "ORA_HCM_REST")
        if schema.discriminator != ROOT or schema.schema_source != "UCM_TEMPLATE":
            raise ValueError("Require the exact live Events UCM template")
        root = resource(describe, ROOT)
        child = root.get("children", {}).get(CHILD, {})
        for node in (root, child):
            if not any(a.get("name") == "create" and a.get("method") == "POST"
                       for a in node.get("collection", {}).get("actions", [])):
                raise ValueError("Parent and activities must both advertise Create")
        component = schema.components.get(CHILD, {})
        if (component.get("BusObjFileDiscriminator") != CHILD
                or component.get("ParentBusObjFileDiscriminator") != ROOT
                or component.get("SupportedActionsCode") not in ("MERGE", "MERGE_DELETE")):
            raise ValueError("Require create-capable activities registered beneath learningEvents")
        use_apex = registration.get("ObjectType") == "ADF_REST" and any(
            not schema.attributes.get(section) for section in (ROOT, CHILD))
        apex_details = None
        verified_keys = None
        if use_apex:
            if not apex_evidence:
                raise ValueError("ADF REST child/attributes is empty; verify current APEX Event and Activity key mappings")
            verified_keys, apex_details = apex_key_attributes(
                schema, apex_evidence["export"], apex_evidence["vo_mappings"])
        columns, writable = {}, {}
        for section, required in FIELDS.items():
            columns[section] = list(schema.sections_by_discriminator[section].attribute_names)
            registered = list(verified_keys[section] if use_apex else schema.attributes[section])
            if len(columns[section]) != len(set(columns[section])):
                raise ValueError("Duplicate template columns")
            for name in required:
                if columns[section].count(name) != 1:
                    raise ValueError("Missing template column " + section + "." + name)
                # RestAction is a loader control and may be absent from business attributes.
                count = sum(a.get("AttributeName") == name for a in registered)
                if (name != "RestAction" and not use_apex and count != 1) or count > 1:
                    raise ValueError("Missing or ambiguous registered attribute " + section + "." + name)
            key = [a for a in registered if a.get("AttributeName") == "learningItemNumber"]
            expected = ("ORA_SURROGATE_KEY", "LOCAL") if section == ROOT else ("ORA_PARENT_SURROGATE_KEY", "PARENT")
            if len(key) != 1 or (key[0].get("AttributeType"), key[0].get("AttributeMapKeyReferenceType")) != expected:
                raise ValueError("Parent/activity key mapping is not established")
            node = root if section == ROOT else child
            writable[section] = sorted(n for n, a in attributes(node).items()
                if a.get("creatable", a.get("updatable")) is True
                and a.get("allowChanges") in ("always", "inCreate"))
            payload_required = set(required) - {"RestAction"}
            if section == CHILD:
                payload_required.discard("learningItemNumber")  # loader parent linkage
            if not payload_required <= set(writable[section]):
                raise ValueError("Required create fields lack writable Describe evidence")
        if use_apex:
            # Reuse the exact key validator without pretending that the live
            # attributes collection contained the APEX-derived records.
            key_schema = type("ApexKeySchema", (), {"attributes": verified_keys,
                "sections_by_discriminator": schema.sections_by_discriminator})()
            import_keys = import_key_mapping(key_schema, writable)
        else:
            import_keys = import_key_mapping(schema, writable)
        fact.update(status="satisfied", checks=sorted(CHECKS), columns=columns, writable=writable,
                    import_keys=import_keys)
        if apex_details:
            fact["apex_mapping_evidence"] = apex_details
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        fact.update(status="unverified", reason=str(exc))
    return fact


def assess(request, fact, now=None):
    if request.get("execution_route", "data_loader") != "data_loader":
        return {"status": "unsupported", "reason": "Parent Event creation requires Data Loader"}
    if (not validate_envelope(request, fact, now) or fact.get("provider") != PROVIDER
            or fact.get("source") != SOURCE):
        return {"status": "unverified", "reason": "Collect fresh Events activity metadata bound to this request"}
    if fact.get("status") != "satisfied":
        return {"status": "unverified", "reason": fact.get("reason", "Activity metadata is incomplete")}
    if custom_number_blocked(request, fact):
        return {'status': 'unsupported', 'reason': 'EVT-NUMBER-MAPPING: Registered custom Event numbers with import-key activities failed live parent linkage (204590). Preserve the supplied number; obtain an owner-qualified same-graph contract before execution.'}
    checks = fact.get("checks")
    if (not isinstance(checks, list) or any(not isinstance(c, str) for c in checks)
            or len(checks) != len(CHECKS) or set(checks) != CHECKS
            or any(not isinstance(fact.get(k), dict) for k in ("columns", "writable"))):
        return {"status": "unverified", "reason": "Incomplete Events mapping findings"}
    for key in ("columns", "writable"):
        for section in FIELDS:
            values = fact[key].get(section)
            if not isinstance(values, list) or not values or any(not isinstance(v, str) for v in values):
                return {"status": "unverified", "reason": "Incomplete Events field mapping"}
    if fact.get("import_keys"):
        if fact["import_keys"] != {k: list(v) for k, v in IMPORT_KEYS.items()}:
            return {"status": "unverified", "reason": "Incomplete Events import-key mapping"}
        for section, names in IMPORT_KEYS.items():
            if not set(names) <= set(fact["columns"][section]) or set(names) & set(fact["writable"][section]):
                return {"status": "unverified", "reason": "Import keys must remain loader controls"}
    return {"status": "satisfied", "reason": "Registered activity linkage verified; complete core preflight and Events artifact checks"}


def graph(request):
    inputs = request.get("inputs", {})
    if any(inputs.get(k) for k in ("children", "child", "binary_reference")):
        raise ValueError("Additional child scope requires its separate contract")
    value = inputs.get("event")
    if not isinstance(value, dict):
        raise ValueError("Retain the normalized final graph in inputs.event; resolve automatic numbering and wire values during preparation")
    value = deepcopy(value)
    if value.get('learningItemType') not in {'ORA_IN_PERSON', 'ORA_WEBINAR'}:
        raise ValueError('Retain the resolved In-person or Webinar subtype before final Event preparation')
    for alias, field in (("title", "learningItemTitle"), ("learningItemNumber", "learningItemNumber")):
        if alias in inputs and inputs[alias] != value.get(field):
            raise ValueError("Normalized Event differs from retained " + alias)
    # Business checks only; all loader validation belongs to core.
    report = _validator.validate_create_contract({"event": value})
    issues = [i["message"] for i in report["issues"]]
    for activity in value.get("activities", []):
        if isinstance(activity, dict):
            for name in ("title", "activityType"):
                if not isinstance(activity.get(name), str) or not activity[name].strip():
                    issues.append("Each activity requires an approved title and resolved activityType")
    if issues:
        raise ValueError("; ".join(issues))
    for index, row in enumerate([dict((k, v) for k, v in value.items() if k != CHILD), *value[CHILD]]):
        if any(not isinstance(v, str) or not v or any(c in v for c in "|\r\n") for v in row.values()):
            raise ValueError("Graph fields must be explicit nonblank scalar DAT strings")
        if (set(row) & {"RestAction", "EventImportKey", "EventActivityImportKey"}
                or (index > 0 and "learningItemNumber" in row)):
            raise ValueError("Retain loader actions and child parent keys outside business payload intent")
    return value


def custom_number_blocked(request, fact):
    # Scope the live failure to its owning registration, including legacy facts
    # that cannot identify a different contract. Do not infer a global REST limit.
    return (bool(request.get('inputs', {}).get('event', {}).get('learningItemNumber'))
            and fact.get('business_object_id') in (None, '25046949126588874'))


def expected_rows(request, fact):
    """Exact business intent plus registered transport keys; no serialization."""
    event = graph(request)
    if custom_number_blocked(request, fact):
        raise ValueError('EVT-NUMBER-MAPPING: Custom Event number with ADF REST import-key activities lacks a qualified same-graph contract; preserve the number and do not substitute generated numbering')
    parent = {k: v for k, v in event.items() if k != CHILD}
    parent['RestAction'] = 'POST'
    linkage = request.get('inputs', {}).get('loader_keys')
    if linkage is None:
        raise ValueError('Generated activity numbers require verified, retained import keys even with a custom Event number')
    else:
        if (fact.get('import_keys') != {k: list(v) for k, v in IMPORT_KEYS.items()}
                or not isinstance(linkage, dict)
                or set(linkage) != {'EventImportKey', 'EventActivityImportKeys'}):
            raise ValueError('Require complete registered import-key alternatives')
        keys = linkage['EventActivityImportKeys']
        if not isinstance(keys, list) or len(keys) != len(event[CHILD]) or len(set(keys)) != len(keys):
            raise ValueError('Each activity requires one distinct retained import key')
        values = [linkage['EventImportKey'], *keys]
        if any(not isinstance(v, str) or not v.strip() or v != v.strip()
               or any(c in v for c in '|\r\n\x00') for v in values):
            raise ValueError('Import keys must be nonblank scalar values')
        parent['EventImportKey'] = linkage['EventImportKey']
        children = [{**row, 'EventImportKey': linkage['EventImportKey'],
                     'EventActivityImportKey': key, 'RestAction': 'POST'}
                    for row, key in zip(event[CHILD], keys)]
    return [(ROOT, parent), *[(CHILD, row) for row in children]]


def validate_artifact(request, fact, content, now=None):
    """Retired input cannot authorize a load. Use the same live Core connection."""
    return ['Saved Event archive/preflight validation is retired; start a live Data Loader session']
