"""Reconcile CAP registration with live loader schema and probe its item path.

Inspection only. An accepted GET never certifies PATCH, SQL execution, queued
eligibility, privileges or loader acceptance. Uses the declared shared GET.
"""
from datetime import date
import re
from urllib.parse import quote

import cap_update_inspection as inspection
import cap_workflow as workflow

ROOT = "learningCatalogProfiles"
NUMBER = "learningCatalogProfileNumber"


def assess(schema, registration):
    """Consume current schema and an attributed metadata_override export."""
    def require(value, message):
        if not value:
            raise ValueError("CAP loader registration: " + message)
    require(schema.get("discriminator") == ROOT, "wrong business object")
    require(registration.get("SurrogateId") == NUMBER, "surrogate changed")
    sections = {s["discriminator"]: s for s in schema["sections"]}
    require(ROOT in sections, "root template missing")
    fields = {a["name"] for a in sections[ROOT]["attributes"]}
    require({NUMBER, "RestAction", "effectiveOf"} <= fields,
            "root identity, PATCH control or effectiveOf missing")
    require(registration.get("EffectiveDated") == "Y", "effective context not registered")
    path = registration.get("PatchUrl")
    require(isinstance(path, str) and path.startswith("/learningCatalogProfiles/"),
            "published PATCH URL missing or unsupported")
    result = {"status": "metadata_consistent", "write_eligible": False,
              "runtime_mapping_verified": False, "effectiveOf": "RangeMode=UPDATE",
              "mapping": "number_only", "date_field": None}
    if path != "/learningCatalogProfiles/<learningCatalogProfileNumber>":
        match = re.fullmatch(r"/learningCatalogProfiles/<([A-Za-z][A-Za-z0-9_]*)>,<learningCatalogProfileNumber>", path)
        require(match is not None, "unsupported PATCH URL")
        helper = match[1]
        require(helper != NUMBER and helper in fields, "date helper absent or conflicts with surrogate")
        attrs = [a for a in schema["attributes"][ROOT] if a.get("AttributeName") == helper]
        require(len(attrs) == 1 and attrs[0].get("DataType") == "String"
                and attrs[0].get("AttributeType") == "ORA_USER_KEY",
                "date helper must be an unambiguous String user key")
        excluded = {v.strip() for v in registration.get("ExcludeInPayload", "").split(",") if v.strip()}
        require(helper in excluded, "date helper is not excluded from business payload")
        keys = registration.get("ObjectUserKeys", [])
        require(any(set(k.get("UserKeyAttributes", "").split(",")) == {NUMBER, helper}
                    and k.get("UserKeyQuery", "").strip() for k in keys),
                "composite user-key derivation missing")
        result.update(mapping="registered_composite", date_field=helper)
    result["patch_url"] = path
    child = schema.get("attributes", {}).get("contributorCriteria", [])
    parent = [a for a in child if a.get("AttributeName") == NUMBER]
    result["contributor_parent_keys"] = (
        [v.strip() for v in (parent[0].get("UserKeyAttrNames") or "").split(",") if v.strip()]
        if len(parent) == 1 else [])
    if result["mapping"] == "number_only":
        # A number-only PatchUrl alongside the old date user-key registration is
        # an internally inconsistent publication, even when an item GET works.
        # Do not let that GET qualify a sparse PATCH or inherited child key.
        require(registration.get("ObjectUserKeys") == [],
                "number-only PATCH retains root user-key derivation")
        excluded = {v.strip() for v in registration.get("ExcludeInPayload", "").split(",") if v.strip()}
        require("dateValue" not in excluded and "dateValue" not in fields
                and "dateValue" not in result["contributor_parent_keys"],
                "number-only PATCH retains the dateValue helper")
    result["contributor_regression_required"] = bool(result["date_field"] in result["contributor_parent_keys"])
    return result


def inspect_item_path(request, schema, registration, *, key_date, get=None):
    """Explicit, read-only registered-path probe after standard CAP inspection.

    key_date is an explicit qualification date, never inferred as the canonical
    key date. Do not upgrade a number-only canonical key to a composite identity.
    """
    mapping = assess(schema, registration)
    if not isinstance(key_date, str) or date.fromisoformat(key_date).isoformat() != key_date:
        raise ValueError("An explicit ISO qualification date is required")
    number = request.get("number", "")
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,29}", number):
        raise ValueError("An unchanged safe CAP number is required")
    observed = inspection.inspect_update(request, get=get)
    if observed.get("status") != "matched":
        return {**mapping, "status": "baseline_unverified", "observation": observed}
    key = key_date + "," + number if mapping["mapping"] == "registered_composite" else number
    path = workflow.ROOT_PATH + "/" + quote(key, safe="")
    result = {**mapping, "observation": observed, "qualification_date": key_date,
              "registered_item_key": key, "registered_item_read": "unverified"}
    try:
        row = (get or workflow.shared_get)(request, path,
            {"onlyData": "true", "fields": ",".join(sorted(observed["baseline"]))}, 60)
    except workflow.SharedReadFailure:
        return {**result, "status": "registered_item_read_failed"}
    baseline = observed["baseline"]
    if not isinstance(row, dict) or any(row.get(k) != v or k not in row for k, v in baseline.items()):
        return {**result, "status": "registered_item_baseline_mismatch"}
    result.update(registered_item_read="matched", status="registered_item_read_verified",
                  canonical_date_matches=observed.get("effective_date") == key_date)
    return result
