#!/usr/bin/env python3
"""Plan allowlisted profile-configuration LOV reads without authenticating.

Only resource-relative paths and decoded query parameters are retained. The
orchestrator owns target/provider confirmation, the shared Core GET transport,
pagination and field-to-native mapping. A plan neither fetches choices nor
authorizes a request, workbook change or import.
"""

from __future__ import annotations

import argparse
from copy import deepcopy
from datetime import date
import hashlib
import json
from pathlib import Path
import re


CATALOG_TEMPLATE_REGISTRY_REFERENCE = (
    "pillars/hcm/hcm-tool/profile-management-content-library-configuration/"
    "content-items/references/content-item-rest-provider-registry.json"
)
CATALOG_TEMPLATE_REGISTRY = Path(__file__).resolve().parents[5] / CATALOG_TEMPLATE_REGISTRY_REFERENCE


CATALOGS = {
    "countries": {
        "family": "hcmRestApi", "resource": "hcmCountriesLov",
        "query": {"fields": "TerritoryCode,CountryName", "orderBy": "CountryName"},
        "label_field": "CountryName", "identity_fields": ["TerritoryCode"],
        "selection_kind": "country_value",
    },
    "states": {
        "family": "hcmRestApi", "resource": "hcmAddressesLov",
        "query": {"fields": "CountryCode,GeographyType,GeographyElement2Val,IdentifierValue"},
        "label_field": "GeographyElement2Val", "identity_fields": ["CountryCode", "IdentifierValue"],
        "selection_kind": "state_value",
        "public_contract_status": "requires_independent_provider_confirmation",
    },
    "currencies": {
        "family": "fscmRestApi", "resource": "currenciesLOV",
        "query": {"fields": "CurrencyCode,Name", "orderBy": "Name"},
        "label_field": "Name", "identity_fields": ["CurrencyCode"],
        "selection_kind": "currency_value",
    },
    "job_families": {
        "family": "hcmRestApi", "resource": "jobFamiliesLov",
        "query": {
            "fields": "JobFamilyId,JobFamilyName,JobFamilyCode,ActiveStatus",
            "orderBy": "JobFamilyName", "q": "ActiveStatus='A'",
        },
        "label_field": "JobFamilyName", "identity_fields": ["JobFamilyId", "JobFamilyCode"],
        "selection_kind": "job_family_reference",
    },
    "preferred_regions": {
        "family": "hcmRestApi", "resource": "locationsLov",
        "query": {
            "fields": "LocationName,LocationCode,LocationId,CountryCode,EffectiveStartDate,EffectiveEndDate",
            "finder": "findByWord;Status=A", "orderBy": "LocationName",
        },
        "label_field": "LocationName", "identity_fields": ["LocationId", "LocationCode"],
        "selection_kind": "location_reference",
    },
    "item_value_sets": {
        "family": "hcmRestApi", "resource": "talentContentItemCatalogs",
        "query": {
            "fields": "ContentItemValueSetId,ContentItemValueSetCode,ContentItemValueSetName",
            "orderBy": "ContentItemValueSetName",
        },
        "label_field": "ContentItemValueSetName",
        "identity_fields": ["ContentItemValueSetId", "ContentItemValueSetCode"],
        "selection_kind": "item_value_set",
        "public_contract_status": "requires_independent_provider_confirmation",
    },
    "rating_models": {
        "family": "hcmRestApi", "resource": "ratingModelsLOV",
        "query": {"fields": "RatingDescription,RatingModelCode,RatingModelId,RatingName"},
        "label_field": "RatingName", "identity_fields": ["RatingModelId", "RatingModelCode"],
        "selection_kind": "rating_model", "default_limit": 25,
    },
    "person_interest_display": {
        "family": "fscmRestApi", "resource": "commonLookupsLOV",
        "query": {
            "finder": "LookupTypeFinder;LookupType=ORA_HRT_DISPLAY_PROP_OPTS",
            "orderBy": "Meaning", "q": "LookupCode = 'N'",
        },
        "label_field": "Meaning", "identity_fields": ["LookupCode"],
        "selection_kind": "display_option",
        "public_contract_status": "requires_independent_provider_confirmation",
    },
    "valueset_field_types": {
        "family": "fscmRestApi", "resource": "commonLookupsLOV",
        "query": {
            "fields": "Meaning,LookupCode,LookupType",
            "finder": "LookupTypeFinder;LookupType=ORA_HRT_TMPL_PROP_FIELD_TYPE",
            "orderBy": "Meaning",
            "q": "LookupCode IN ('VALUESET','TEXT')",
        },
        "label_field": "Meaning", "identity_fields": ["LookupCode"],
        "selection_kind": "field_type",
        "public_contract_status": "requires_independent_provider_confirmation",
    },
    "property_lookups": {
        "family": "fscmRestApi", "resource": "commonLookupsLOV",
        "query": {
            "fields": "LookupType,LookupCode,Meaning,LegislationCode",
            "orderBy": "Meaning",
        },
        "label_field": "Meaning", "identity_fields": ["LookupCode"],
        "selection_kind": "lookup_value",
        "public_contract_status": "requires_independent_provider_confirmation",
    },
}


class LovError(ValueError):
    """A local input cannot form a safe catalog read plan."""


def _integer(value, name, minimum, maximum=None):
    if type(value) is not int or value < minimum or (maximum is not None and value > maximum):
        bound = f" through {maximum}" if maximum is not None else " or greater"
        raise LovError(f"{name} must be an integer from {minimum}{bound}.")
    return value


def resolve_catalog_template(context_name):
    """Resolve one exact verified content context using the shared registry.

    Callers supply a context established by the selected template's metadata,
    or a separately verified field catalog mapping. This local function does
    not infer a context from a label or equate ContentTypeId with TemplateId.
    The registry receipt identifies the mapping source; it is not confirmation
    of the target environment or permission to perform a request.
    """
    if not isinstance(context_name, str) or not re.fullmatch(r"[A-Z][A-Z0-9_]{0,79}", context_name):
        raise LovError("context_name must be an exact verified uppercase content context, not a display name or ID.")
    try:
        raw = CATALOG_TEMPLATE_REGISTRY.read_bytes()
        registry = json.loads(raw)
    except (OSError, ValueError, UnicodeError) as exc:
        raise LovError("The shared catalog template registry is unavailable or invalid; no TemplateId was resolved.") from exc
    if not isinstance(registry, dict) or registry.get("provider") != "CATALOG_REST" or registry.get("resource_name") != "talentContentItemCatalogs":
        raise LovError("The shared registry does not identify the Talent Content Item Catalog provider.")
    contexts = registry.get("contexts")
    if not isinstance(contexts, list) or any(not isinstance(entry, dict) for entry in contexts):
        raise LovError("The shared catalog template registry has an invalid context collection.")
    matches = [entry for entry in contexts if entry.get("context_name") == context_name]
    if len(matches) != 1:
        raise LovError("The requested content context must have exactly one shared catalog template mapping.")
    selector = matches[0].get("catalog_selector")
    if not isinstance(selector, dict) or selector.get("status") != "registered":
        raise LovError("The requested content context does not have a registered catalog template mapping.")
    template_id = _integer(selector.get("template_id"), "registered template_id", 1)
    return {
        "context_name": context_name,
        "template_id": template_id,
        "source_registry": CATALOG_TEMPLATE_REGISTRY_REFERENCE,
        "source_registry_sha256": hashlib.sha256(raw).hexdigest(),
        "source_provider": registry["provider"],
        "resource_name": registry["resource_name"],
    }


def build_plan(catalog, *, template_id=None, lookup_type=None, active_date=None, country_code=None, limit=None, offset=0):
    """Return a GET-only plan; never infer TemplateId from another identifier.

    ``resource_path`` is relative to a separately resolved API collection root,
    not an executable endpoint. No hostname, runtime token or API version is
    retained. Confirm the target's provider contract and resolve its configured
    endpoint in the declared workflow before binding this to a Core call.
    Property lookup reads additionally require a resolved InputType=LOOKUP
    property whose exact ValueSetName matches lookup_type. This local planner
    cannot verify that metadata or authorize its acquisition. State reads need
    the explicitly selected country code; no country is inferred or defaulted.
    """
    if not isinstance(catalog, str) or catalog not in CATALOGS:
        raise LovError("Choose an allowlisted catalog; arbitrary paths and URLs are not accepted.")
    spec = deepcopy(CATALOGS[catalog])
    if catalog == "item_value_sets":
        _integer(template_id, "template_id", 1)
        spec["query"]["q"] = f"TemplateId = {template_id}"
    elif template_id is not None:
        raise LovError("template_id applies only to item_value_sets.")
    if catalog == "property_lookups":
        if not isinstance(lookup_type, str) or not re.fullmatch(r"[A-Z][A-Z0-9_]{0,29}", lookup_type):
            raise LovError("lookup_type must be an explicit uppercase identifier of 1-30 characters, beginning with a letter.")
        restricted_catalogs = {
            "ORA_HRT_DISPLAY_PROP_OPTS": "person_interest_display",
            "ORA_HRT_TMPL_PROP_FIELD_TYPE": "valueset_field_types",
        }
        if lookup_type in restricted_catalogs:
            raise LovError(f"Use {restricted_catalogs[lookup_type]} for {lookup_type}; its restricted filter must be preserved.")
        if not isinstance(active_date, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", active_date):
            raise LovError("active_date must be an explicit calendar date in YYYY-MM-DD format.")
        try:
            date.fromisoformat(active_date)
        except ValueError as exc:
            raise LovError("active_date must be a valid calendar date in YYYY-MM-DD format.") from exc
        spec["query"]["finder"] = f"LookupTypeFinder;LookupType={lookup_type},ActiveDate={active_date}"
    elif lookup_type is not None or active_date is not None:
        raise LovError("lookup_type and active_date apply only to property_lookups.")
    if catalog == "states":
        if not isinstance(country_code, str) or not re.fullmatch(r"[A-Z0-9]{2}", country_code):
            raise LovError("country_code must be an exact two-character uppercase alphanumeric TerritoryCode from the Country catalog.")
        spec["query"]["finder"] = f"findByWord;PrimaryFlag=Y,GeographyType=STATE,CountryCode={country_code}"
    elif country_code is not None:
        raise LovError("country_code applies only to states.")
    page_size = spec.get("default_limit", 500) if limit is None else limit
    _integer(page_size, "limit", 1, 500)
    _integer(offset, "offset", 0)
    query = {**spec["query"], "onlyData": "true", "limit": str(page_size), "offset": str(offset)}
    plan = {
        "status": "planned", "catalog": catalog,
        "method": "GET",
        "resource_path": f"/{spec['resource']}",
        "endpoint_resolution_required": True,
        "api_family": spec["family"], "resource": spec["resource"], "query": query,
        "selection_kind": spec["selection_kind"],
        "label_field": spec["label_field"], "identity_fields": spec["identity_fields"],
        "public_contract_status": spec.get("public_contract_status", "documented_resource"),
        "target_contract_verified": False,
        "native_destination_verified": False,
        "pagination_complete": False,
        "read_only": True, "network_requests_performed": 0,
        "live_execution_authorized": False,
        "next_action": "Confirm the target/provider and field contract, then resolve the configured endpoint in the declared metadata workflow before Core GET execution; collect every page before presenting choices.",
    }
    if catalog == "property_lookups":
        plan["required_property_match"] = {"InputType": "LOOKUP", "ValueSetName": lookup_type}
        plan["property_scope_verified"] = False
    elif catalog == "valueset_field_types":
        plan["required_property_match"] = {"InputType": "VALUESET"}
        plan["property_scope_verified"] = False
    return plan


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--catalog", required=True, choices=tuple(CATALOGS))
    parser.add_argument("--template-id", type=int,
                        help="Verified catalog TemplateId, required only for item_value_sets; no default")
    parser.add_argument("--lookup-type",
                        help="Exact ValueSetName of a resolved InputType=LOOKUP property; required only for property_lookups")
    parser.add_argument("--active-date",
                        help="Explicit YYYY-MM-DD lookup activity date; required only for property_lookups")
    parser.add_argument("--country-code",
                        help="Exact two-character uppercase alphanumeric Country TerritoryCode; required only for states; no default")
    parser.add_argument("--limit", type=int, help="Page size 1-500; rating models default 25, others 500")
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--dry-run", action="store_true", help="Explicit plan mode; this helper is always local-only")
    args = parser.parse_args(argv)
    try:
        plan = build_plan(args.catalog, template_id=args.template_id, lookup_type=args.lookup_type,
                          active_date=args.active_date, country_code=args.country_code, limit=args.limit, offset=args.offset)
    except LovError as exc:
        print(json.dumps({"status": "blocked", "stage": "lov_plan", "failure_class": "input_validation",
                          "message": str(exc), "network_requests_performed": 0,
                          "recommended_action": "Correct the catalog, verified template/property identity, selected country, active date or pagination inputs."}))
        return 2
    print(json.dumps(plan, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
