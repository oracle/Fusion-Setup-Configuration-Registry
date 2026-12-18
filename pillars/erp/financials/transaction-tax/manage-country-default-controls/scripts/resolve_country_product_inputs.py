"""Resolve Country Defaults inputs from retained read-only lookup evidence; no I/O to Fusion.

The workflow supplies fresh, complete REST results for reference matching. Catalog
codes are prepared for native FSM import validation, without claiming eligibility.
This helper checks binding and matches; the Task Hook still verifies evidence provenance
and freshness before using a receipt. It is not an authenticated lookup client.
"""

import argparse
from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path
import re


BASE = "/fscmRestApi/resources/11.13.18.05/"
COUNTRY_BOSS_ROUTE = "/api/boss/data/objects/ora/commonAppsInfra/objects/v1/territories"
INTENDED_USE_INVENTORY_ROUTE = BASE + "itemCategories"
PRODUCT_FINANCIALS_ROUTE = BASE + "taxProductCategories"
PRODUCT_ENABLED_ASSUMPTION_POLICY = "SRC-USER-PRODUCT-CATEGORY-ENABLED-ASSUMPTION"
CATALOG_IDENTITY_ROUTE = BASE + "itemCatalogs"
CATALOG_NATIVE_POLICY = "SRC-USER-CATALOG-NATIVE-FSM-VALIDATION"
CATALOG_PENDING_STATUS = "FSM_IMPORT_VALIDATION_PENDING"
ROUTES = {"country": BASE + "territoriesLOV",
          "product": BASE + "fiscalDocumentProductCategoriesLOV",
          "catalog": BASE + "productionSchedulingItemCatalogs",
          "intended_use": BASE + "taxIntendedUsesLOV",
          "rounding": None}  # Explicit user-confirmed local input domain.
FIELDS = {
    "country": ("CountryCode", "CountryName", 2, 80, "TerritoryCode", ("TerritoryCode",), ("TerritoryShortName",), "validate_country_identity"),
    "product": ("ProductCategDefault", "ProductCategDefaultName", 240, 255, "ClassificationCode", ("ClassificationCode", "ConcatLeafCode"), ("ClassificationName", "ConcatLeafName"), "resolve_product_category"),
    "catalog": ("CatalogCode", "CatalogName", 255, 255, "CatalogCode", ("CatalogCode",), ("CategorySetName",), "resolve_inventory_catalog"),
    "intended_use": ("IntendedUseDefault", "IntendedUseDefaultName", 240, 1000, "Code", ("Code",), ("Name",), "resolve_intended_use"),
    "rounding": ("RoundingRuleCode", "RoundingRuleName", 30, 80, "LookupCode", ("LookupCode",), ("Meaning",), "resolve_rounding_codes"),
}
ROUNDING_CODES = ("UP", "NEAREST", "DOWN")


class ReferenceValidationError(ValueError):
    def __init__(self, code, message, status="BLOCKED"):
        super().__init__(message)
        self.code, self.status = code, status


def _text(value, field, maximum=None):
    if value is None:
        return ""
    if not isinstance(value, str):
        raise ReferenceValidationError("INVALID_INPUT", field + " must be a string.", "FAIL")
    value = value.strip()
    if maximum and len(value) > maximum:
        raise ReferenceValidationError("INVALID_INPUT", field + " exceeds its maximum length; do not truncate.", "FAIL")
    return value


def _intended_use_owner(lookup, context):
    """Check request-bound owner provenance; the coordinator verifies its source."""
    owner = lookup.get("ownerConfiguration")
    if not isinstance(owner, dict) or "ownerTableCode" not in owner:
        raise ReferenceValidationError("MISSING_OWNER_CONFIGURATION", "Establish the configured INTENDED_USE owner; a missing field is not a known null.")
    if owner.get("context") != context:
        raise ReferenceValidationError("OWNER_CONFIGURATION_MISMATCH", "The intended-use owner evidence belongs to another execution context.")
    if (owner.get("status") != "verified" or owner.get("classificationTypeCode") != "INTENDED_USE"
            or owner.get("sourceType") not in ("REST", "USER_CONFIRMED")
            or not isinstance(owner.get("evidenceRef"), str) or not owner["evidenceRef"].strip()
            or (owner["ownerTableCode"] is not None and not isinstance(owner["ownerTableCode"], str))):
        raise ReferenceValidationError("INVALID_OWNER_CONFIGURATION", "Retain verified owner evidence for classification type INTENDED_USE and its explicit owner-table value.")
    if isinstance(owner["ownerTableCode"], str) and owner["ownerTableCode"].strip().casefold() in (
            "", "unknown", "unresolved", "tbd", "?", "null", "(null)"):
        raise ReferenceValidationError("INVALID_OWNER_CONFIGURATION", "Unknown owner markers are not verified configuration; use an actual null only when that null was established.")
    # A known explicit null follows the configured ELSE branch. Absence did not.
    branch = "ZX_FC_CODES_B" if owner["ownerTableCode"] == "ZX_FC_TYPES_B" else "EGP_CATEGORIES_VL"
    return owner, branch


def _positive_id(value):
    if isinstance(value, bool):
        return False
    return (isinstance(value, int) and value > 0) or (
        isinstance(value, str) and value.isdecimal() and int(value) > 0)


def _zx_intended_use_rows(items):
    selected = []
    for row in items:
        classification, category = row["ClassificationId"], row["CategoryId"]
        if _positive_id(classification) and category is None:
            selected.append(row)
        elif classification is None and _positive_id(category):
            continue  # A union result from the other owner branch is ineligible.
        else:
            raise ReferenceValidationError("INVALID_EVIDENCE", "Intended-use rows do not establish one unambiguous ZX or inventory origin.")
    return selected


def _inventory_intended_use_rows(items):
    # A category can repeat across catalog memberships without becoming a
    # second business identity. Distinct category IDs remain distinct choices.
    by_id = {}
    for row in items:
        if not _positive_id(row["CategoryId"]):
            raise ReferenceValidationError("INVALID_EVIDENCE", "Inventory intended-use rows require a real CategoryId.")
        identity = str(int(row["CategoryId"]))
        if identity in by_id:
            previous = by_id[identity]
            if (previous["CategoryCode"], previous["CategoryName"]) != (row["CategoryCode"], row["CategoryName"]):
                raise ReferenceValidationError("INVALID_EVIDENCE", "One CategoryId has conflicting category codes or names.")
        else:
            by_id[identity] = row
    return list(by_id.values())


def _product_enabled_assumption(lookup, context, country, row):
    """Bind the user's standing enabled-Y assumption without claiming API proof."""
    assumption = lookup.get("eligibilityAssumption")
    if not isinstance(assumption, dict):
        raise ReferenceValidationError("MISSING_ENABLED_ASSUMPTION", "Retain the explicit user-confirmed enabled-Y assumption for this product-category result.")
    if (assumption.get("status") != "user_confirmed"
            or assumption.get("sourceType") != "USER_CONFIRMED"
            or assumption.get("enabledFlag") != "Y"
            or assumption.get("classificationTypeCode") != "PRODUCT_CATEGORY"
            or not _positive_id(assumption.get("classificationId"))
            or assumption.get("policySourceId") != PRODUCT_ENABLED_ASSUMPTION_POLICY):
        raise ReferenceValidationError("INVALID_ENABLED_ASSUMPTION", "Product-category enabled-Y eligibility must be an explicit user-confirmed assumption under the standing task policy.")
    if (assumption.get("context") != context
            or assumption.get("countryCode") != country
            or assumption.get("classificationId") != row["ClassificationId"]
            or assumption.get("concatClassifCode") != row["ConcatClassifCode"]):
        raise ReferenceValidationError("ENABLED_ASSUMPTION_MISMATCH", "The enabled-Y assumption belongs to a different request, country or product-category identity/path.")
    if "EnabledFlag" in row and row["EnabledFlag"] != "Y":
        raise ReferenceValidationError("ENABLED_ASSUMPTION_CONFLICT", "A returned enabled status contradicts the enabled-Y assumption; do not override known disabled or unresolved source status.")
    return assumption


def _validate_context(context):
    if not isinstance(context, dict) or any(not context.get(k) for k in
            ("environment", "runId", "requestSha256")):
        raise ReferenceValidationError("MISSING_CONTEXT", "Supply the active environment, runId and requestSha256.")
    if not re.fullmatch(r"[0-9a-f]{64}", str(context["requestSha256"])):
        raise ReferenceValidationError("MISSING_CONTEXT", "requestSha256 must be the request's SHA-256 digest.")


def _lookup_items(stage, inputs, lookup, context):
    _validate_context(context)
    if not isinstance(lookup, dict) or lookup.get("status") != "ok":
        raise ReferenceValidationError("LOOKUP_UNAVAILABLE", "Lookup failed or is unavailable; do not report an invalid value.")
    if lookup.get("context") != context or lookup.get("requestedInputs") != inputs:
        raise ReferenceValidationError("EVIDENCE_MISMATCH", "Lookup evidence belongs to different inputs or execution context.")
    if lookup.get("complete") is not True:
        raise ReferenceValidationError("INCOMPLETE_LOOKUP", "Finish paging/searching before deciding uniqueness or absence.")
    source = lookup.get("source", {})
    required_source = ("evidenceRef", "retrievedAt", "search")
    if stage != "catalog":
        required_source += ("eligibilityEvidence",)
    if not isinstance(source, dict) or not all(source.get(k) for k in required_source):
        raise ReferenceValidationError("MISSING_EVIDENCE", "Retain source, time, search and contextual eligibility evidence.")
    try:
        timestamp = datetime.fromisoformat(source["retrievedAt"].replace("Z", "+00:00"))
        if timestamp.tzinfo is None:
            raise ValueError("timezone required")
    except (AttributeError, TypeError, ValueError):
        raise ReferenceValidationError("MISSING_EVIDENCE", "retrievedAt requires an ISO timestamp with timezone.")
    if source.get("type") != "REST":
        raise ReferenceValidationError("UNSUPPORTED_SOURCE", "Only REST reference evidence is accepted.")
    resource = source.get("resource")
    route_matches = resource == ROUTES[stage] or (
        stage == "country" and resource == COUNTRY_BOSS_ROUTE) or (
        stage == "product" and resource == PRODUCT_FINANCIALS_ROUTE) or (
        stage == "catalog" and resource == CATALOG_IDENTITY_ROUTE)
    if stage == "intended_use":
        _, branch = _intended_use_owner(lookup, context)
        route_matches = resource == (ROUTES[stage] if branch == "ZX_FC_CODES_B" else INTENDED_USE_INVENTORY_ROUTE)
        if branch == "EGP_CATEGORIES_VL" and (
                source.get("populationTable") != "EGP_CATEGORIES_VL"
                or not isinstance(source.get("populationEvidence"), str) or not source["populationEvidence"].strip()):
            raise ReferenceValidationError("UNPROVEN_EQUIVALENCE", "Verify the API's EGP_CATEGORIES_VL population before using inventory categories as intended uses.")
        if branch == "EGP_CATEGORIES_VL" and (
                not isinstance(source.get("countryScopeEvidence"), str) or not source["countryScopeEvidence"].strip()):
            raise ReferenceValidationError("UNPROVEN_EQUIVALENCE", "Verify inventory-category applicability to the requested country; a missing CountryCode is not global-scope evidence.")
    if not ROUTES[stage] or not route_matches or not source.get("equivalenceEvidence"):
        raise ReferenceValidationError("UNPROVEN_EQUIVALENCE", "Use the exact documented REST resource with retained field/context equivalence evidence.")
    items = lookup.get("items")
    if not isinstance(items, list) or any(not isinstance(row, dict) for row in items):
        raise ReferenceValidationError("INVALID_EVIDENCE", "Lookup items must be records.")
    # Identical repeats across pages do not create a second business identity.
    return list({json.dumps(row, sort_keys=True): row for row in items}.values())


def _native_catalog(inputs, original_inputs, code, name, lookup, context):
    """Prepare a catalog code; defer its eligibility to the real FSM import."""
    _validate_context(context)
    row = None
    source = {"type": "USER_INPUT", "field": "CatalogCode"}
    identity = "USER_SUPPLIED_CODE"
    if name:
        items = _lookup_items("catalog", inputs, lookup, context)
        name_key = "CatalogName" if lookup["source"]["resource"] == CATALOG_IDENTITY_ROUTE else "CategorySetName"
        if any("CatalogCode" not in item or name_key not in item for item in items):
            raise ReferenceValidationError("INVALID_EVIDENCE", "Catalog identity rows must contain the supported resource's code and name fields.")
        code_matches = [item for item in items if not code or item["CatalogCode"] == code]
        name_matches = [item for item in items if item[name_key] == name]
        matches = [item for item in code_matches if item in name_matches]
        if code and code_matches and name_matches and not matches:
            raise ReferenceValidationError("IDENTITY_CONFLICT", "The supplied catalog code and name identify different records.", "FAIL")
        if not matches:
            raise ReferenceValidationError("NO_MATCH", "No exact catalog name-to-code mapping was established; supply the canonical code or resolve the identity.")
        if len(matches) != 1:
            raise ReferenceValidationError("AMBIGUOUS", "Multiple catalog identities match; do not select the first.")
        row = matches[0]
        code = row["CatalogCode"]
        if not isinstance(code, str) or not code or len(code) > FIELDS["catalog"][2]:
            raise ReferenceValidationError("INVALID_CANONICAL_CODE", "Returned catalog code cannot fit the target field; do not truncate.")
        source = deepcopy(lookup["source"])
        identity = "EXACT_API_MATCH"
    output = {"CatalogCode": code}
    receipt = {"resolver": FIELDS["catalog"][-1], "context": deepcopy(context),
               "inputs": original_inputs, "lookupInputs": inputs, "output": output,
               "source": source, "identityVerification": identity,
               "validationStatus": CATALOG_PENDING_STATUS, "validationAuthority": "FSM_IMPORT",
               "policySourceId": CATALOG_NATIVE_POLICY}
    if row is not None:
        receipt.update(matchCount=1, matchedRecord=deepcopy(row),
                       fieldMapping={"code": "CatalogCode", "name": name_key})
    return {"status": CATALOG_PENDING_STATUS, "values": output, "receipt": receipt}


def _local_rounding(inputs, original_inputs, code, name, context):
    normalized_code = code.upper() if code else None
    normalized_name = name.upper() if name else None
    if any(value is not None and value not in ROUNDING_CODES for value in (normalized_code, normalized_name)):
        raise ReferenceValidationError("INVALID_ROUNDING_RULE", "Rounding Rule must be UP, NEAREST, DOWN or null.", "FAIL")
    if normalized_code and normalized_name and normalized_code != normalized_name:
        raise ReferenceValidationError("IDENTITY_CONFLICT", "The rounding code and name disagree.", "FAIL")
    # Absence stays out of the design; an explicit NEAREST remains a value.
    output = {"RoundingRuleCode": normalized_code or normalized_name} if normalized_code or normalized_name else {}
    receipt = {"resolver": "resolve_rounding_codes", "context": deepcopy(context),
               "inputs": original_inputs, "lookupInputs": inputs, "output": output,
               "matchCount": 1, "source": {"type": "LOCAL", "sourceIds": ["SRC-USER-ROUNDING-INPUT-DOMAIN"],
               "allowedCodes": list(ROUNDING_CODES), "nullBehavior": "omission; no local default"}}
    return {"status": "VALIDATED", "values": output, "receipt": receipt}


def resolve(stage, values, lookup, context):
    """Return canonical values and a receipt, or a classified validation error.

    Stages deliberately separate country resolution from setting validation so
    the controller can skip existing countries using the FSM baseline first.
    """
    if stage not in ROUTES or not isinstance(values, dict):
        raise ReferenceValidationError("INVALID_INPUT", "Choose a supported stage and supply input values.", "FAIL")
    code_field, name_field, maximum, name_maximum, result_field, code_keys, name_keys, resolver = FIELDS[stage]
    limits = {"CountryCode": 2, code_field: maximum, name_field: name_maximum}
    if set(values) - set(limits):
        raise ReferenceValidationError("INVALID_INPUT", "Pass only this stage's reference inputs.", "FAIL")
    inputs = {k: _text(v, k, limits[k]) for k, v in values.items()}
    inputs = {k: v for k, v in inputs.items() if v}
    original_inputs = deepcopy(inputs)
    if stage == "rounding":
        for field in (code_field, name_field):
            if inputs.get(field, "").casefold() in {"null", "(null)"}:
                inputs.pop(field)
    code, name = inputs.get(code_field), inputs.get(name_field)
    if not code and not name and stage != "rounding":
        raise ReferenceValidationError("MISSING_IDENTITY", "Supply " + code_field + " or " + name_field + ".", "FAIL")
    country = inputs.get("CountryCode")
    if country and len(country) != 2:
        raise ReferenceValidationError("INVALID_INPUT", "CountryCode must resolve to exactly two characters.", "FAIL")
    if stage != "country" and not country:
        raise ReferenceValidationError("MISSING_COUNTRY", "Resolve CountryCode before validating country settings.", "FAIL")
    if stage == "rounding":
        return _local_rounding(inputs, original_inputs, code, name, context)
    if stage == "catalog":
        return _native_catalog(inputs, original_inputs, code, name, lookup, context)
    items = _lookup_items(stage, inputs, lookup, context)
    owner_configuration, intended_branch = None, None
    financials_product = stage == "product" and lookup["source"].get("resource") == PRODUCT_FINANCIALS_ROUTE
    if financials_product:
        # This REST resource returns the raw leaf in ClassificationCode.
        # Country Defaults stores the returned concatenated path instead.
        result_field = "ConcatClassifCode"
        code_keys = ("ConcatClassifCode", "ClassificationCode")
        name_keys = ("ConcatClassifName", "ClassificationName")
    if stage == "intended_use":
        owner_configuration, intended_branch = _intended_use_owner(lookup, context)
        if intended_branch == "EGP_CATEGORIES_VL":
            result_field, code_keys, name_keys = "CategoryCode", ("CategoryCode",), ("CategoryName",)
    if stage == "country" and lookup["source"].get("resource") == COUNTRY_BOSS_ROUTE:
        result_field, code_keys, name_keys = "territoryCode", ("territoryCode",), ("territoryShortName",)
        for row in items:
            for raw_key, canonical_key in (("territoryCode", "TerritoryCode"),
                                           ("territoryShortName", "TerritoryShortName")):
                if canonical_key in row and (raw_key not in row or row[canonical_key] != row[raw_key]):
                    raise ReferenceValidationError("INVALID_EVIDENCE", "Country BOSS fields conflict with canonical aliases.")
    required = code_keys + name_keys
    if stage == "product" or intended_branch == "ZX_FC_CODES_B":
        required += ("CountryCode",)
    if financials_product:
        required += ("ClassificationTypeCode", "ClassificationId")
    if intended_branch == "ZX_FC_CODES_B":
        required += ("ClassificationId", "CategoryId")
    elif intended_branch == "EGP_CATEGORIES_VL":
        required += ("CategoryId",)
    if any(any(k not in row for k in required) for row in items):
        raise ReferenceValidationError("INVALID_EVIDENCE", "Lookup rows omit fields needed for matching or country/global scope.")
    if financials_product:
        items = [row for row in items if row["ClassificationTypeCode"] == "PRODUCT_CATEGORY"]
        if any(not _positive_id(row["ClassificationId"]) for row in items):
            raise ReferenceValidationError("INVALID_EVIDENCE", "Product-category rows require a real ClassificationId.")
    if intended_branch == "ZX_FC_CODES_B":
        items = _zx_intended_use_rows(items)
    elif intended_branch == "EGP_CATEGORIES_VL":
        items = _inventory_intended_use_rows(items)
    if stage == "product" or intended_branch == "ZX_FC_CODES_B":
        items = [row for row in items if row["CountryCode"] in (None, "", country)]
    code_matches = [row for row in items if not code or any(row.get(k) == code for k in code_keys)]
    name_matches = [row for row in items if not name or any(row.get(k) == name for k in name_keys)]
    matches = [row for row in code_matches if row in name_matches]
    if code and name and code_matches and name_matches and not matches:
        raise ReferenceValidationError("IDENTITY_CONFLICT", "The supplied code and name identify different records.", "FAIL")
    if not matches:
        raise ReferenceValidationError("NO_MATCH", "No eligible exact match exists for the supplied input in this context.", "FAIL")
    if len(matches) != 1:
        raise ReferenceValidationError("AMBIGUOUS", "Multiple matches: request a canonical code/path or distinguishing name; do not select the first.")
    row = matches[0]
    canonical = row[result_field]
    if not isinstance(canonical, str) or not canonical or len(canonical) > maximum or (
            stage == "country" and len(canonical) != 2):
        raise ReferenceValidationError("INVALID_CANONICAL_CODE", "Returned canonical code cannot fit the target field; do not truncate.")
    output = {code_field: canonical}
    receipt = {"resolver": resolver,
               "context": deepcopy(context), "inputs": original_inputs, "lookupInputs": inputs, "output": output,
               "matchCount": 1, "matchedRecord": deepcopy(row), "source": deepcopy(lookup["source"])}
    if financials_product:
        receipt["eligibilityAssumption"] = deepcopy(_product_enabled_assumption(lookup, context, country, row))
        receipt["enabledFlagVerification"] = "ASSUMED_USER_CONFIRMED"
        receipt["fieldMapping"] = {
            "canonicalCode": "ConcatClassifCode", "leafCode": "ClassificationCode",
            "canonicalName": "ConcatClassifName", "leafName": "ClassificationName",
            "classificationType": "PRODUCT_CATEGORY", "countryScope": "selected-country-or-global"}
    if stage == "intended_use":
        receipt.update(ownerConfiguration=deepcopy(owner_configuration), ownerBranch=intended_branch,
                       fieldMapping={"code": code_keys[0], "name": name_keys[0],
                                     "countryScope": "selected-country-or-global" if intended_branch == "ZX_FC_CODES_B" else "separate countryScopeEvidence; no CountryCode synthesized"})
    return {"status": "VALIDATED", "values": output, "receipt": receipt}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stage", required=True, choices=tuple(ROUTES))
    parser.add_argument("--input", required=True, type=Path,
                        help="JSON with values, lookup and context; evidence must come from the authorized workflow")
    args = parser.parse_args()
    try:
        payload = json.loads(args.input.read_text())
        result = resolve(args.stage, payload["values"], payload.get("lookup"), payload.get("context"))
    except ReferenceValidationError as error:
        print(json.dumps({"status": error.status, "code": error.code, "message": str(error)}))
        return 2
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(json.dumps({"status": "BLOCKED", "code": "INVALID_EVIDENCE_INPUT", "message": str(error)}))
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
