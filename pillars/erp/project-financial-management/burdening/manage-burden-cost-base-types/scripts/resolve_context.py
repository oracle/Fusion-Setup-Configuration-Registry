"""Prepare a metadata-bound lookup DFF context/text delta, without live execution.

Consumes captures acquired by the existing core clients. Does not authenticate,
transport, mutate, deploy flexfields, approve, or establish saved-state parity.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from urllib.parse import parse_qs, quote, urlsplit

from resolve_dff import (BASE, COLLECTION, DESCRIBE, PARENT, DffError, bound,
                         item_path, one, origin, stop, strict_json, validate_text)

POLYMORPHIC = "standardLookups.lookupCodes.lookupsDFF"
LOV = BASE + "/FlexFndDffDescriptiveFlexfieldContexts"
FINDER = "ValidValuesFinder;Bind_ApplicationId=0,Bind_DescriptiveFlexfieldCode=FND_LOOKUP_VALUES_B"
CONTEXT = "__FLEX_Context"
ALIAS = "__FLEX_Context_DisplayValue"
KEYS = {"LookupType", "LookupCode", "ViewApplicationId", "SetId"}


def preserve_and_hold(code, message, request, row, authority):
    error = DffError(code, message)
    error.handoff = {"code": request["code"], "requested_context": request["context"],
                     "requested_fields": dict(request.get("fields", {})),
                     "preserved_context": row[CONTEXT],
                     "preserved_values": {k: v for k, v in row.items() if k not in KEYS | {"links", CONTEXT, ALIAS}},
                     "current_authority": authority, "execution_ready": False,
                     "next_action": "Retain the whole request and existing DFF data; resolve the affected field or context through its owning configuration workflow"}
    raise error


def captured(entry, request, endpoint, query=None):
    value, source = bound(entry, request, endpoint)
    if entry["receipt"].get("query", {}) != (query or {}):
        stop("invalid_evidence", "Read receipt query does not match its metadata-derived contract")
    return value, source


def reference(href, request, endpoint, query):
    parsed = urlsplit(href)
    if (parsed.scheme != "https" or origin(parsed.scheme + "://" + parsed.netloc) != origin(request["target"])
            or parsed.path != endpoint or parsed.fragment
            or parse_qs(parsed.query) != {k: [v] for k, v in query.items()}):
        stop("invalid_evidence", "Returned metadata reference differs from the selected same-target contract")


def attributes(schema):
    attrs = schema.get("attributes")
    if (not isinstance(attrs, list) or not attrs or any(not isinstance(a, dict) or not a.get("name")
            or not isinstance(a.get("properties", {}), dict) for a in attrs)
            or len({a["name"] for a in attrs}) != len(attrs)):
        stop("metadata_unknown", "Require a complete unique deployed attribute list")
    return {a["name"]: a for a in attrs}


def subtype(entry, request, code, mapping, model_id):
    query = {"polymorphicType": POLYMORPHIC + ":" + code}
    ref = mapping.get(code, {}).get("$ref")
    if not ref:
        stop("unresolved_reference", "Selected context has no deployed subtype reference")
    reference(ref, request, DESCRIBE, query)
    schema, source = captured(entry, request, DESCRIBE, query)
    if schema.get("properties", {}).get("FND_ACFF_ModelID") != model_id:
        stop("metadata_mismatch", "Context subtype belongs to another deployed flexfield")
    attrs = attributes(schema)
    if attrs.get(CONTEXT, {}).get("defaultValue") != code:
        stop("metadata_mismatch", "Subtype discriminator differs from the resolved context code")
    return attrs, source


def segments(attrs):
    result = {}
    for name, attr in attrs.items():
        if name in KEYS | {CONTEXT, ALIAS}:
            continue
        props = attr.get("properties", {})
        if (not props.get("FND_ACFF_ColumnName") or attr.get("type") != "string"
                or attr.get("updatable") is not True or attr.get("allowChanges") != "always"
                or props.get("FND_ACFF_IsReadOnly") == "true" or type(attr.get("mandatory")) is not bool):
            stop("unsupported_segment", "Context profile requires explicit writable text segment metadata")
        result[name] = attr
    return result


def prepare_context(request, evidence):
    if not isinstance(request, dict) or not isinstance(evidence, dict):
        stop("invalid_input", "Request and captured evidence must be objects")
    allowed = {"environment", "target", "not_before", "code", "context", "fields"}
    if set(request) - allowed or not all(isinstance(request.get(k), str) and request[k].strip()
                                         for k in allowed - {"fields"}):
        stop("invalid_input", "Require target, freshness boundary, exact existing code and business context name")
    origin(request["target"])
    if request["code"] in {"INDIRECT COST", "OTHER"}:
        stop("protected_code", "Protected seeded codes cannot be changed")
    fields = request.get("fields", {})
    if not isinstance(fields, dict):
        stop("invalid_input", "Fields must map business labels to nonempty text values")
    metadata, metadata_ref = captured(evidence.get("metadata"), request, DESCRIBE)
    try:
        schema = metadata["Resources"]["standardLookups"]["children"]["lookupCodes"]["children"]["lookupsDFF"]
    except (KeyError, TypeError):
        stop("metadata_unknown", "Require deployed lookup DFF descriptor")
    base_attrs = attributes(schema)
    if not any(a.get("method") == "PATCH" and a.get("name") == "update"
               for a in schema.get("item", {}).get("actions", [])):
        stop("unsupported_operation", "Deployed DFF item does not expose PATCH")
    discriminator = base_attrs.get(CONTEXT, {})
    if (discriminator.get("updatable") is not True or discriminator.get("allowChanges") != "always"
            or discriminator.get("properties", {}).get("FND_ACFF_IsDiscriminator") != "true"):
        stop("metadata_unknown", "Require a writable context discriminator")
    lov = discriminator.get("lov", {})
    if lov.get("attributeMap") != [{"source": "ContextCode", "target": CONTEXT}]:
        stop("metadata_unknown", "Context LOV mapping differs from the released profile")
    paths = lov.get("lovResourcePath", [])
    if (len(paths) != 1 or paths[0].get("resource") != "FlexFndDffDescriptiveFlexfieldContexts"
            or parse_qs(paths[0].get("filter", "").removeprefix("?")) != {"finder": [FINDER]}):
        stop("metadata_unknown", "Require the exact deployed lookup-context finder")
    contexts, contexts_ref = captured(evidence.get("contexts"), request, LOV, {"finder": FINDER})
    rows = contexts.get("items")
    if (contexts.get("hasMore") is not False or type(contexts.get("offset")) is not int
            or contexts["offset"] != 0 or type(contexts.get("count")) is not int
            or not isinstance(rows, list) or any(not isinstance(r, dict) for r in rows)
            or contexts["count"] != len(rows)
            or len({r.get("ContextCode") for r in rows}) != len(rows)):
        stop("ambiguous_reference", "Require complete unique lookup-context collection")
    matches = [r for r in rows if request["context"] in (r.get("Name"), r.get("ContextCode"))]
    if len(matches) != 1:
        stop("unresolved_reference", "Business context must resolve to one exact deployed context")
    match = matches[0]
    code = match.get("ContextCode")
    if (match.get("ApplicationId") != 0 or match.get("DescriptiveFlexfieldCode") != "FND_LOOKUP_VALUES_B"
            or match.get("EnabledFlag") != "Y" or not isinstance(code, str) or not code
            or len(code) > int(discriminator.get("maxLength", 0))):
        stop("invalid_context", "Resolved context is disabled, incorrectly scoped or outside native limits")
    try:
        mapping_ref = schema["subtypes"]["mapping"]["$ref"]
    except (KeyError, TypeError):
        stop("metadata_unknown", "Require deployed polymorphic subtype mapping")
    reference(mapping_ref, request, DESCRIBE, {"polymorphicType": POLYMORPHIC})
    mapping, mapping_source = captured(evidence.get("polymorphic"), request, DESCRIBE,
                                       {"polymorphicType": POLYMORPHIC})
    model_id = schema.get("properties", {}).get("FND_ACFF_ModelID")
    if not model_id:
        stop("metadata_unknown", "Require deployed flexfield model identity")
    selected, selected_ref = subtype(evidence.get("subtype"), request, code, mapping, model_id)
    current_endpoint = COLLECTION + quote(request["code"], safe="") + "/child/lookupsDFF"
    current, current_ref = captured(evidence.get("current"), request, current_endpoint)
    row = one(current)
    if (row.get("LookupType") != PARENT or row.get("LookupCode") != request["code"]
            or row.get("ViewApplicationId") != 0 or row.get("SetId") != 0 or CONTEXT not in row):
        stop("invalid_identity", "Current DFF item differs from fixed lookup/code identity")
    links = {item_path(l.get("href", ""), request["target"], current_endpoint + "/")
             for l in row.get("links", []) if l.get("rel") in {"self", "canonical"}}
    if len(links) != 1:
        stop("ambiguous_reference", "Require one exact returned DFF child item link")
    old = row[CONTEXT]
    if old is not None and not isinstance(old, str):
        stop("metadata_mismatch", "Current context must be a native string or null")
    changing = old != code
    old_attrs = base_attrs
    previous_subtype_ref = None
    if old not in (None, "", code):
        old_attrs, previous_subtype_ref = subtype(evidence.get("previous_subtype"), request, old, mapping, model_id)
    elif old == code:
        old_attrs = selected
    old_segments = segments(old_attrs)
    new_segments = segments(selected)
    globals_before = {n: a for n, a in old_segments.items() if a.get("properties", {}).get("FND_ACFF_IsGlobal") == "true"}
    globals_after = {n: a for n, a in new_segments.items() if a.get("properties", {}).get("FND_ACFF_IsGlobal") == "true"}
    if globals_before != globals_after:
        stop("metadata_mismatch", "Global segment definitions differ across selected context metadata")
    if set(row) - set(old_attrs) - {"links"}:
        stop("metadata_mismatch", "Current row contains fields absent from its deployed subtype")
    missing_current = sorted(set(old_segments) - set(row))
    if missing_current:
        stop("missing_evidence", "Current DFF read omitted deployed old-context/global properties: " + ", ".join(missing_current))
    if changing:
        for name, attr in old_segments.items():
            if attr.get("properties", {}).get("FND_ACFF_IsGlobal") != "true" and row[name] not in (None, ""):
                preserve_and_hold("context_data_loss", "Switching away from populated contextual fields is unsupported; preserve the existing context and values. No discard option is accepted", request, row, current_ref)
    payload = {CONTEXT: code} if changing else {}
    mappings = [{"business_field": "Context Segment", "requested_input": request["context"],
                 "matched_reference": match, "native_property": CONTEXT, "native_value": code,
                 "lookup_authority": contexts_ref, "subtype_authority": selected_ref,
                 "default_provenance": "explicit context choice resolved through deployed LOV; not a default"}]
    bindings = {k: evidence[k]["receipt"] for k in ("metadata", "contexts", "polymorphic", "subtype", "current")}
    if previous_subtype_ref:
        bindings["previous_subtype"] = evidence["previous_subtype"]["receipt"]
    bindings["value_sets"] = {}
    supplied_native = set()
    for label, value in fields.items():
        found = [a for a in new_segments.values()
                 if label in (a.get("title"), a.get("properties", {}).get("FND_ACFF_SegmentName"))]
        if not isinstance(label, str) or not label.strip() or len(found) != 1:
            preserve_and_hold("unresolved_reference", "Each business label must resolve to exactly one selected-context/global text field; no match is not proof of absence", request, row, current_ref)
        attr = found[0]
        name = attr["name"]
        if name in supplied_native:
            stop("duplicate_segment", "Different business labels resolve to one native property")
        supplied_native.add(name)
        info = attr.get("properties", {}).get("FND_ACFF_ValueSetInfo", "").rsplit("#", 1)
        if len(info) != 2 or not info[0] or info[1] != "FORMAT_ONLY":
            stop("unsupported_value_set", "Only exact deployed FORMAT_ONLY text references are released")
        entry = evidence.get("value_sets", {}).get(info[0])
        definition, source = captured(entry, request, BASE + "/valueSets", {"q": "ValueSetCode='" + info[0] + "'"})
        definition = one(definition)
        if definition.get("ValueSetCode") != info[0]:
            stop("unresolved_reference", "Value-set definition does not match deployed segment")
        constraints = validate_text(value, definition, attr, source)
        if name not in row or row[name] != value:
            payload[name] = value
        bindings["value_sets"][info[0]] = entry["receipt"]
        mappings.append({"business_field": label, "requested_input": value, "native_property": name,
                         "native_value": value, "storage_column": attr["properties"]["FND_ACFF_ColumnName"],
                         "matched_reference": info[0], "constraints": constraints,
                         "metadata_authority": selected_ref, "default_provenance": "explicit input; no default"})
    expected = {}
    for name, attr in new_segments.items():
        if name in payload:
            expected[name] = payload[name]
            continue
        existing = row.get(name)
        if (changing and attr.get("properties", {}).get("FND_ACFF_IsGlobal") != "true"
                and ("defaultValue" in attr or attr.get("hasDefaultValueExpression"))):
            stop("defaults_unknown", "Omitted contextual default must be resolved explicitly before context switch")
        if attr["mandatory"] and existing in (None, ""):
            stop("missing_required", "Supply every required selected-context field before preview")
        expected[name] = existing
    return {"status": "prepared_local_only" if payload else "no_change_local_only", "environment": request["environment"],
            "target": request["target"], "code": request["code"], "method": "PATCH" if payload else None,
            "endpoint": links.pop() if payload else None,
            "payload": payload, "mappings": mappings, "evidence_bindings": bindings,
            "previous_context": old, "resolved_context": code, "expected_context": code,
            "expected_selected_values": expected, "current_authority": current_ref,
            "metadata_authority": metadata_ref, "polymorphic_authority": mapping_source,
            "previous_subtype_authority": previous_subtype_ref,
            "preserved_global_values": {name: row[name] for name, attr in old_segments.items()
                                        if attr.get("properties", {}).get("FND_ACFF_IsGlobal") == "true" and name not in payload},
            "submitted": False, "execution_authorized": False,
            "pending": ["fresh exact code and DFF read/drift check", "owning capability immutable preview and approval",
                                               "one core-client PATCH without retry", "own DFF GET and resolved context/global-value verification"] if payload else []}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    args = parser.parse_args()
    try:
        data = strict_json(args.input.read_text())
        print(json.dumps(prepare_context(data["request"], data.get("evidence", {})), indent=2))
        return 0
    except (DffError, KeyError, ValueError, TypeError, OSError) as exc:
        result = {"status": "blocked", "code": getattr(exc, "code", "invalid_input"), "message": str(exc)}
        if hasattr(exc, "handoff"):
            result["handoff"] = exc.handoff
        print(json.dumps(result))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
