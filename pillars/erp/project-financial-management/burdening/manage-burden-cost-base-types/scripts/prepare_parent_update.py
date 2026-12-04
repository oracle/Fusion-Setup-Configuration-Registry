"""Prepare a fixed lookup parent's explicit business metadata delta, offline.

This helper never authenticates, calls Fusion, approves or submits. Identity,
and configuration-level changes are excluded. Module/security need their own
reference authority and security approval; this helper cannot execute a write.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import importlib.util
import json
from pathlib import Path
from urllib.parse import quote

_spec = importlib.util.spec_from_file_location("pjf_parent_evidence", Path(__file__).with_name("prepare_update.py"))
_update = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_update)
_evidence = _update._evidence
ParentUpdateError = _update.UpdateError
stop = _evidence.stop
PARENT = _update.PARENT
ENDPOINT = _update.PARENT_PATH
FIELDS = {"name": ("Meaning", 80), "description": ("Description", 240),
          "module": ("ModuleId", 32), "rest_access_secured": ("RestAccessSecured", 8)}
TAXONOMY = "/api/boss/data/objects/ora/commonAppsInfra/objects/v1/taxonomyNodes"
SECURITY = {"Anonymous": "ANON", "Authenticated": "AUTH", "Secure": "SECURE"}


def module_response_language(receipt):
    headers = receipt.get('response_headers', {})
    if not isinstance(headers, dict):
        stop('invalid_evidence', 'Supplied response headers must be a structured object')
    has_language = any(isinstance(k, str) and k.lower() == 'content-language' for k in headers)
    if not has_language and not any(key in receipt for key in ('response_language', 'response_language_source')):
        return None
    try:
        return _update._meaning.response_language(receipt)
    except _update._meaning.ev.DffError:
        stop("invalid_evidence",
             "Supplied Module response-language evidence must bind an actual Content-Language header; requested language alone is insufficient")


def taxonomy_identity(row, request):
    if not isinstance(row, dict):
        stop("invalid_evidence", "Taxonomy row must be an object")
    key = row.get("$id")
    if not isinstance(key, str) or not key or len(key) > 32:
        stop("invalid_identity", "Require the returned taxonomy item key")
    try:
        href = row["$context"]["links"]["$self"]["href"]
    except (KeyError, TypeError):
        stop("invalid_identity", "Require the returned taxonomy self link")
    if not isinstance(href, str):
        stop("invalid_identity", "Taxonomy self link must be text")
    path = _evidence.item_path(href, request["target"], TAXONOMY + "/")
    if path != TAXONOMY + "/" + quote(key, safe=""):
        stop("invalid_identity", "Taxonomy key and item link disagree")
    # Deployed BOSS versions expose moduleId or moduleGUID. Never infer a key
    # from a label, alternate numeric ID or the shape of an identifier.
    explicit = [row[k] for k in ("moduleId", "moduleGUID") if k in row]
    if not explicit or any(value != key for value in explicit):
        stop("invalid_identity", "Taxonomy module identifier must agree with its returned item key")
    return key


def resolve_module(supplied, request, evidence, current):
    choice = {"name": supplied} if isinstance(supplied, str) else supplied
    if (not isinstance(choice, dict) or not choice.get("name") or set(choice) - {"name", "type", "key"}
            or any(not isinstance(v, str) or not v.strip() for v in choice.values())):
        stop("invalid_value", "Module requires a business name and optional type/key; never a native ID")
    pages = evidence.get("modules")
    if not isinstance(pages, list) or len(pages) != 1:
        stop("missing_evidence", "Require one complete unfiltered taxonomy response; unstable pagination is not released")
    rows, refs, offset = [], [], 0
    language = None
    for index, capture in enumerate(pages):
        page, ref = _evidence.bound(capture, request, TAXONOMY)
        receipt = capture["receipt"]
        query = receipt.get("query", {})
        if (not isinstance(query, dict) or set(query) != {"$limit", "$offset"}
                or str(query["$offset"]) != str(offset)
                or not str(query["$limit"]).isdigit() or int(query["$limit"]) < 1):
            stop("invalid_evidence", "Require unfiltered consecutive taxonomy pages from offset zero")
        lang = module_response_language(receipt)
        if lang is not None and (not isinstance(lang, str) or not lang or language not in (None, lang)):
            stop("invalid_evidence", "Bind one response language for Module name resolution")
        language = lang
        items = page.get("items")
        if not isinstance(items, list) or type(page.get("hasMore")) is not bool:
            stop("invalid_evidence", "Require explicit taxonomy items and hasMore")
        if page["hasMore"] != (index < len(pages)-1) or (page["hasMore"] and not items):
            stop("incomplete_reference", "Taxonomy pagination is incomplete")
        if len(items) > int(query["$limit"]):
            stop("invalid_evidence", "Taxonomy page exceeds the requested limit")
        rows.extend(items); refs.append(ref); offset += len(items)
    keys = [taxonomy_identity(row, request) for row in rows]
    if len(keys) != len(set(keys)):
        stop("ambiguous_reference", "Duplicate taxonomy identities across pages")
    if current.get("ModuleId") not in keys:
        stop("invalid_identity", "Current parent ModuleId must independently match a taxonomy identity")
    matches = [row for row in rows if choice["name"] in (row.get("moduleName"), row.get("userModuleName"))
               and ("type" not in choice or row.get("moduleType") == choice["type"])
               and ("key" not in choice or row.get("moduleKey") == choice["key"])]
    if len(matches) != 1:
        stop("unresolved_reference" if not matches else "ambiguous_reference", "Module name must match one taxonomy node; use type/key to disambiguate")
    matched = matches[0]
    key = taxonomy_identity(matched, request)
    item, item_ref = _evidence.bound(evidence.get("module_item"), request, TAXONOMY + "/" + quote(key, safe=""))
    if taxonomy_identity(item, request) != key or any(item.get(k) != matched.get(k) for k in ("moduleName", "userModuleName", "moduleType", "moduleKey")):
        stop("reference_drift", "Resolved Module differs from its independent item read")
    if (module_response_language(evidence["module_item"]["receipt"]) != language
            or _evidence.instant(evidence["module_item"]["receipt"]["captured_at"]) < max(_evidence.instant(x["receipt"]["captured_at"]) for x in pages)):
        stop("invalid_evidence", "Module item GET must follow all pages in the same language")
    return key, {"authority": refs, "matched_reference": {k:matched.get(k) for k in ("moduleName", "userModuleName", "moduleType", "moduleKey")},
                 "resolved_native_value": key, "item_authority": item_ref, "response_language": language,
                 "resolution_authority": "complete_returned_taxonomy_body", "locale_inferred": False}


def prepare_parent_update(request, evidence):
    if not isinstance(request, dict) or set(request) != {"operation", "environment", "target", "not_before", "fields"}:
        stop("invalid_request", "Require parent-update operation, environment, target, not_before and explicit business fields")
    if request["operation"] != "parent-update":
        stop("unsupported_operation", "This helper prepares only parent-update")
    if not isinstance(request["environment"], str) or not request["environment"]:
        stop("invalid_request", "Require the selected environment")
    if not isinstance(request["target"], str):
        stop("invalid_request", "Require a text Fusion target origin")
    _evidence.origin(request["target"])
    if _evidence.instant(request["not_before"]) > datetime.now(timezone.utc):
        stop("invalid_request", "Request start cannot be future-dated")
    fields = request["fields"]
    if not isinstance(fields, dict) or not fields or set(fields) - FIELDS.keys():
        stop("invalid_input", "Only parent name, description, module and rest_access_secured are released; identity/configuration changes are excluded")
    if not isinstance(evidence, dict):
        stop("missing_evidence", "Require fresh fixed parent and deployed metadata evidence")
    current, current_ref = _evidence.bound(evidence.get("current"), request, ENDPOINT)
    metadata, metadata_ref = _evidence.bound(evidence.get("metadata"), request, _evidence.DESCRIBE)
    if current.get("LookupType") != PARENT:
        stop("invalid_identity", "Returned parent is not PJF_COST_BASE_TYPE")
    links = current.get("links")
    if not isinstance(links, list) or not all(isinstance(link, dict) for link in links):
        stop("invalid_identity", "Require structured parent item links")
    paths = {_evidence.item_path(link.get("href", ""), request["target"], _evidence.BASE + "/standardLookups/")
             for link in links if link.get("rel") in {"self", "canonical"}}
    if paths != {ENDPOINT}:
        stop("invalid_identity", "Require this fixed parent's exact same-target canonical identity")
    try:
        schema = metadata["Resources"]["standardLookups"]
        attributes, actions = schema["attributes"], schema["item"]["actions"]
    except (KeyError, TypeError):
        stop("metadata_unknown", "Missing deployed parent attributes or item operations")
    if (not isinstance(attributes, list) or not all(isinstance(a, dict) for a in attributes)
            or not isinstance(actions, list) or not all(isinstance(a, dict) for a in actions)):
        stop("metadata_unknown", "Require complete parent attribute and operation collections")
    if not any(a.get("name") == "update" and a.get("method") == "PATCH" for a in actions):
        stop("unsupported_operation", "Deployed parent item does not advertise update PATCH")
    payload, mappings = {}, []
    for business, supplied in fields.items():
        native, limit = FIELDS[business]
        matches = [a for a in attributes if a.get("name") == native]
        if len(matches) != 1 or matches[0].get("updatable") is not True or matches[0].get("allowChanges") not in (None, "always"):
            stop("unsupported_field", "Requested parent field is not uniquely writable: " + native)
        if native not in current:
            stop("missing_evidence", "Parent read omits requested field: " + native)
        try:
            maximum = int(matches[0]["maxLength"])
            if maximum < 1 or matches[0].get("type") != "string":
                raise ValueError()
        except (KeyError, ValueError, TypeError):
            stop("metadata_unknown", "Require the deployed parent text length")
        provenance = {}
        if business == "module":
            value, provenance = resolve_module(supplied, request, evidence, current)
        elif business == "rest_access_secured":
            if not isinstance(supplied, str) or supplied not in SECURITY:
                stop("invalid_value", "REST access must be Anonymous, Authenticated or Secure; native codes/null are not business choices")
            value = SECURITY[supplied]
            provenance = {"authority": "ora-resource/ora_input_validation.md#parent-rest-access-choices", "access_impact": "Changing REST access can expose data or prevent subsequent generic REST readback"}
        else:
            value = supplied
        if not isinstance(value, str) or not value.strip() or len(value) > min(limit, maximum):
            stop("invalid_value", "Parent " + business + " must be nonblank text within its task and deployed length limits; clears are not released")
        mappings.append({"business_field": business, "requested_input": supplied, "presence": "supplied",
                         "native_property": native, "native_value": value, "current_native_value": current[native],
                         "metadata_authority": metadata_ref, "default_provenance": "No parent update defaults",
                         "changed": current[native] != value, "reference_resolution": provenance})
        if current[native] != value:
            payload[native] = value
    return {"status": "prepared_local_only" if payload else "no_change_local_only", "operation": "parent-update",
            "environment": request["environment"], "target": request["target"], "lookup_type": PARENT,
            "method": "PATCH" if payload else None, "endpoint": ENDPOINT if payload else None,
            "execution_authorized":False, "payload": payload, "mappings": mappings,
            "preserved_omitted_parent_values": {k: v for k, v in current.items() if k not in payload and k != "links"},
            "evidence_bindings": {"current": current_ref, "metadata": metadata_ref}, "submitted": False,
            "security_approval_required": "RestAccessSecured" in payload,
            "pending": ["task graph and active project gates", "explicit parent-maintenance scope and exact intended business values",
                        "fresh exact parent drift check", "owning capability preview and exact parent approval",
                        "single core PATCH only when payload is nonempty", "exact parent GET and child/native-export preservation verification"] if payload else []}


def verify_parent_update(request, evidence, after):
    """Verify an actual parent GET; exports and child preservation remain separate."""
    prepared = prepare_parent_update(request, evidence)
    saved, ref = _evidence.bound(after, request, ENDPOINT)
    before, _ = _evidence.bound(evidence["current"], request, ENDPOINT)
    links = saved.get('links')
    if not isinstance(links,list) or not all(isinstance(x,dict) for x in links):
        stop('invalid_identity','Verified parent requires structured item links')
    paths = {_evidence.item_path(x.get('href',''),request['target'],_evidence.BASE+'/standardLookups/')
             for x in links if x.get('rel') in {'self','canonical'}}
    if paths != {ENDPOINT}:
        stop('invalid_identity','Verified parent canonical identity differs')
    if _evidence.instant(after["receipt"]["captured_at"]) < _evidence.instant(evidence["current"]["receipt"]["captured_at"]):
        stop("stale_evidence", "Verification must follow the prepared current read")
    ignored = {"LastUpdatedBy", "LastUpdateDate", "LastUpdateLogin", "links"}
    expected = {**before, **prepared["payload"]}
    if set(saved) != set(before) or any(saved[k] != v for k,v in expected.items() if k not in ignored):
        stop("verification_mismatch", "Saved parent differs from the requested delta or omitted values")
    return {"status": "verified_parent_get_only", "payload": prepared["payload"], "after_ref": ref,
            "omitted_parent_values_preserved": True, "execution_authorized": False,
            "pending": ["complete child no-change comparison", "independent native export comparison"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--after", type=Path, help="Actual post-operation parent GET capture; child/export comparisons remain separate")
    args = parser.parse_args()
    try:
        data = _evidence.strict_json(args.input.read_text())
        result = (verify_parent_update(data["request"], data["evidence"], _evidence.strict_json(args.after.read_text()))
                  if args.after else prepare_parent_update(data["request"], data["evidence"]))
        print(json.dumps(result, indent=2))
        return 0
    except (ParentUpdateError, ValueError, KeyError, TypeError, OSError) as exc:
        print(json.dumps({"status": "blocked", "code": getattr(exc, "code", "invalid_input"), "message": str(exc)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
