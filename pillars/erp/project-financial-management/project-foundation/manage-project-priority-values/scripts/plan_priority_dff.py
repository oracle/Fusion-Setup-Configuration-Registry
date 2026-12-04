"""Offline deployed-DFF planner; emits proposals only, never calls Fusion."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from urllib.parse import unquote, urlsplit

from prepare_priority_request import LOOKUP, normalize, read_request

PROTECTED = {"LookupType", "LookupCode", "ViewApplicationId", "SetId", "__FLEX_Context_DisplayValue"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def bind(document, environment):
    require(isinstance(document, dict) and document.get("environment") == environment, "Target-bound DFF evidence required")
    require(isinstance(document.get("captured_at"), str), "Evidence capture timestamp required")
    captured = datetime.fromisoformat(document["captured_at"].replace("Z", "+00:00"))
    require(captured.tzinfo is not None and captured <= datetime.now(timezone.utc), "Aware nonfuture evidence capture required")


def validate_values(values, current, evidence):
    context = values.get("__FLEX_Context", current.get("__FLEX_Context"))
    require(current.get("__FLEX_Context") in (None, context), "Existing nonblank context switching is unsupported")
    if context is not None:
        options = evidence.get("contexts", {})
        require(options.get("hasMore") is False, "Complete context options required")
        matches = [r for r in options.get("items", []) if r.get("ContextCode") == context]
        require(len(matches) == 1 and matches[0].get("EnabledFlag") == "Y" and matches[0].get("DescriptiveFlexfieldCode") == "FND_LOOKUP_VALUES_B", "One enabled lookup DFF context required")
    schema = evidence.get("base") if context is None else evidence.get("by_context", {}).get(context)
    require(isinstance(schema, dict) and isinstance(schema.get("attributes"), list), "Deployed DFF describe required")
    attrs = {r["name"]: r for r in schema["attributes"]}
    require(len(attrs) == len(schema["attributes"]), "Ambiguous DFF attributes")
    if context is not None:
        require(attrs.get("__FLEX_Context", {}).get("defaultValue") == context, "Describe/context mismatch")
    for name, value in values.items():
        attr = attrs.get(name, {})
        props = attr.get("properties", {})
        require(name not in PROTECTED and attr.get("updatable") is True and (name == "__FLEX_Context" or props.get("FND_ACFF_SegmentName")), "Unknown or protected DFF field: " + name)
        require(attr.get("type") == "string" and isinstance(value, str) and bool(value.strip()) and not any(ord(c) < 32 for c in value), "Only nonblank text DFF values supported")
        limits = [int(v) for v in (attr.get("maxLength"), props.get("FND_ACFF_MaximumLength")) if v is not None]
        require(bool(limits) and min(limits) > 0 and len(value) <= min(limits), "DFF value exceeds deployed length: " + name)
        if name != "__FLEX_Context":
            require(str(props.get("FND_ACFF_ValueSetInfo", "")).endswith("#FORMAT_ONLY"), "Unsupported DFF value-set contract: " + name)
            require(context is not None or props.get("FND_ACFF_IsGlobal") == "true", "Context-specific segment needs a resolved context")
    changing_context = "__FLEX_Context" in values and context != current.get("__FLEX_Context")
    for name, attr in attrs.items():
        if name in PROTECTED or not attr.get("mandatory"):
            continue
        existing = current.get(name) if not changing_context or attr.get("properties", {}).get("FND_ACFF_IsGlobal") == "true" else None
        require(values.get(name, existing) not in (None, ""), "Required DFF field missing: " + name)


def item_link(item, code, origin):
    approved = urlsplit(origin)
    require(approved.scheme == "https" and approved.hostname and not approved.username and not approved.password and approved.path in ("", "/") and not approved.query and not approved.fragment, "Configured HTTPS origin required")
    links = item.get("@context", {}).get("links", item.get("links", []))
    matches = [r.get("href") for r in links if r.get("rel") == "self"]
    require(len(matches) == 1 and isinstance(matches[0], str), "Exact returned DFF item link required")
    url = urlsplit(matches[0])
    prefix = "/fscmRestApi/resources/11.13.18.05/standardLookups/" + LOOKUP + "/child/lookupCodes/" + code + "/child/lookupsDFF/"
    path = unquote(url.path)
    require(url.scheme == "https" and url.hostname == approved.hostname and (url.port or 443) == (approved.port or 443) and not url.username and not url.password and not url.query and not url.fragment, "DFF item link outside configured origin")
    require(path.startswith(prefix) and bool(path[len(prefix):]) and "/" not in path[len(prefix):] and path[len(prefix):] not in (".", ".."), "DFF item identity mismatch")
    return matches[0]


def plan(request, snapshot, evidence, environment, origin):
    normalized = normalize(request)
    require(normalized["operation"] == "update_dff", "DFF execution planning requires explicit update_dff after verified base")
    bind(snapshot, environment)
    bind(evidence, environment)
    require(snapshot.get("hasMore") is False and isinstance(snapshot.get("items"), list), "Complete current lookup snapshot required")
    parent = snapshot.get("parent", {})
    require(parent.get("LookupType") == LOOKUP and parent.get("CustomizationLevel") == "E", "Existing extensible Priority parent required")
    current = {r["LookupCode"]: r for r in snapshot["items"]}
    require(len(current) == len(snapshot["items"]), "Duplicate current identities")
    operations = []
    for intent in normalized["pending_dff"]:
        code = intent["identity"]
        row = current.get(code)
        require(row is not None and row.get("CreatedBy") != "SEED_DATA_FROM_APPLICATION" and row.get("LastUpdatedBy") != "SEED_DATA_FROM_APPLICATION", "Existing unprotected customer code required")
        require(all(isinstance(row.get(f), str) and row[f] for f in ("CreatedBy", "LastUpdatedBy")), "Ownership evidence missing")
        children = row.get("lookupsDFF", {})
        require(isinstance(children, dict) and children.get("hasMore") is False and isinstance(children.get("items"), list) and len(children["items"]) == 1 and isinstance(children["items"][0], dict), "Exactly one completely read DFF item required")
        child = children["items"][0]
        validate_values(intent["desired"], child, evidence)
        delta = {k: v for k, v in intent["desired"].items() if child.get(k) != v}
        if delta:
            operations.append({"identity": code, "returned_item_link": item_link(child, code, origin), "body": delta})
    return {"status": "prepared_not_approved" if operations else "already_configured", "owner": "core.fusion-api.rest-api-client public workflow", "operations": operations, "mutation_allowed": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("request", "snapshot", "dff-evidence", "environment", "origin"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    result = plan(read_request(args.request), read_request(args.snapshot), read_request(args.dff_evidence), args.environment, args.origin)
    print(json.dumps(result, ensure_ascii=False, allow_nan=False))


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, KeyError, TypeError) as error:
        raise SystemExit("DFF planning blocked: " + str(error) + ". No submission occurred.")
