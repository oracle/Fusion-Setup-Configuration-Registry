"""Exact local workbook bindings for verified section catalog controls.

No network operations. Catalog identities never choose their own native
destination: only the observed property contracts below can create bindings.
"""
from __future__ import annotations

from datetime import datetime
import re

import build_fsm_profile_type_section_zip as builder
import profile_section_lovs as planner
import profile_section_metadata as metadata_helper


SCALAR_CONTRACTS = {
    "currencies": {
        "value_set": "CurrencyPVO", "value_field": "CurrencyCode", "label_field": "Name",
        "properties": {("CURRENCY_CODE", "ITEM_TEXT30_10", "P")},
    },
    "job_families": {
        "value_set": "JobFamilyPVO", "value_field": "JobFamilyId", "label_field": "JobFamilyName",
        "properties": {("NEXT_MOVE_JOB_FAMILY", "ITEM_NUMBER_1", "P"), ("JOB_FAMILY_ID", "ITEM_NUMBER_8", "P")},
    },
    "preferred_regions": {
        "value_set": "LocationPVO", "value_field": "LocationId", "label_field": "LocationName",
        "properties": {("NEXT_MOVE_LOCATION", "ITEM_NUMBER_3", "P")}
            | {(f"PREFERRED_LOCATION_ID{index}", f"ITEM_NUMBER_{index}", "P") for index in range(1, 5)}
            | {(f"EXCLUDED_LOCATION_ID{index}", f"ITEM_NUMBER_{index + 4}", "P") for index in range(1, 5)},
    },
}

RATING_PROPERTIES = {
    ("READING_LEVEL_ID", "RATING_LEVEL_ID1", "B"),
    ("WRITING_LEVEL_ID", "RATING_LEVEL_ID2", "B"),
    ("SPEAKING_LEVEL_ID", "RATING_LEVEL_ID3", "B"),
    ("PROF_RATING_LEVEL_ID", "RATING_LEVEL_ID1", "P"),
    ("PERF_RATING_LEVEL_ID", "RATING_LEVEL_ID2", "P"),
}

# Only for reading evidence produced before generic VALUESET acquisition.
LEGACY_VALUESET_IDENTITIES = {("CONTENT_ITEM_ID", "CONTENT_ITEM_ID", "B"),
                             ("EDUCATIONAL_ESTABLISHMENT_ID", "ITEM_NUMBER_9", "B")}
LEGACY_FIELD_TYPE_QUERY = "LookupCode IN ('VALUESET','TEXT') AND LookupCode = 'VALUESET'"


def setting_contracts(context, *, generic_valuesets=True):
    """Return verified Person assignment/display controls, never model overrides."""
    if context["target_profile_type_code"] != "PERSON":
        return []
    result = []
    for item in context["properties"]:
        if item.get("SourceCode") not in (None, "") or item.get("ContentValueSetCode") not in (None, ""):
            continue
        identity = (item["FieldName"], item["ColumnName"], item["SourceProfileTypeCode"])
        if item.get("InputType") == "VALUESET":
            if not generic_valuesets and identity not in LEGACY_VALUESET_IDENTITIES:
                continue
            # The generic provider uses the requested template's registered
            # catalog. Preserve the verified cross-template establishment field.
            catalog_context = ("EDUCATIONAL_ESTABLISHMENT"
                               if identity == ("EDUCATIONAL_ESTABLISHMENT_ID", "ITEM_NUMBER_9", "B")
                               else context["content_type_context_name"])
            mapping = planner.resolve_catalog_template(catalog_context)
            result.append({"item": item, "catalog": "item_value_sets", "template_id": mapping["template_id"],
                "catalog_context": catalog_context, "value_field": "ContentItemValueSetId", "request_key": "value_set_id",
                "destination": "ValueSetName", "setting_label": "Item value set"})
        elif item.get("InputType") == "LOV" and identity in RATING_PROPERTIES:
            result.append({"item": item, "catalog": "rating_models", "value_field": "RatingModelId", "request_key": "rating_model_id",
                "destination": "ValueSetName", "setting_label": "Rating model"})
        elif identity == ("INTEREST_LEVEL", "INTEREST_LEVEL", "P") and item.get("InputType") == "LOV" and item.get("ValueSetName") == "1":
            result.append({"item": item, "catalog": "person_interest_display", "value_field": "LookupCode", "request_key": "display",
                "destination": "DisplayFlag", "setting_label": "Display"})
    return result


def valueset_properties(context):
    return [item for item in context["properties"] if item.get("InputType") == "VALUESET"]


def field_type_assertions(context):
    return [assertion(item, "InputFieldTypeCode", "LookupCode") for item in valueset_properties(context)]


def field_type_bindings(metadata, context):
    """Bind each returned allowed Field Type code to every VALUESET row.

    Retained evidence from the former VALUESET-only query remains readable,
    without granting it a TEXT choice that its original scope excluded.
    """
    evidence = metadata["lov_catalogs"]["valueset_field_types"]
    rows = validate_evidence(metadata, "valueset_field_types", evidence, field_type_assertions(context))
    allowed_codes = ({"VALUESET"} if evidence["plan"]["query"]["q"] == LEGACY_FIELD_TYPE_QUERY
                     else {"VALUESET", "TEXT"})
    choices = []
    seen = set()
    for row in rows:
        code = row.get("LookupCode")
        builder.require(row.get("LookupType") == "ORA_HRT_TMPL_PROP_FIELD_TYPE" and isinstance(code, str)
                        and code in allowed_codes, "Field Type evidence must preserve its allowed lookup type and codes.")
        builder.require(code not in seen, "Field Type lookup contains duplicate or conflicting choice codes.")
        seen.add(code)
        name = _display_text(row.get("Meaning"), "Field Type meaning")
        choices.append({"label": f"{name} [{code}]", "code": code, "name": name})
    return {item["WorkbookKey"]: {"catalog": "valueset_field_types", "field_name": item["FieldName"],
        "column_name": item["ColumnName"], "value_set_name": "ORA_HRT_TMPL_PROP_FIELD_TYPE",
        "native_value_field": "LookupCode", "destination": "InputFieldTypeCode", "choices": choices}
        for item in valueset_properties(context) if choices}


def setting_assertion(contract):
    result = assertion(contract["item"], contract["destination"], contract["value_field"])
    if "catalog_context" in contract:
        result["CatalogContext"] = contract["catalog_context"]
    return result


def scalar_matches(context, catalog):
    spec = SCALAR_CONTRACTS[catalog]
    return [item for item in context["properties"]
            if (item["FieldName"], item["ColumnName"], item["SourceProfileTypeCode"]) in spec["properties"]
            and item.get("InputType") == "LOV" and item.get("ValueSetName") == spec["value_set"]]


def assertion(item, destination, value_field):
    return {key: item.get(key) for key in ("FieldName", "ColumnName", "InputType", "ValueSetName", "SourceProfileTypeCode")} | {
        "Destination": destination, "ValueField": value_field}


def validate_evidence(metadata, catalog, evidence, assertions, *, template_id=None, country_code=None):
    require = builder.require
    require(isinstance(evidence, dict) and set(evidence) == {"environment", "acquired_at", "plan", "collection", "bindings"},
            f"{catalog} evidence requires environment, acquired_at, plan, collection and bindings.")
    require(evidence["environment"] == metadata["environment"], f"{catalog} evidence belongs to a different environment.")
    try:
        acquired = datetime.fromisoformat(evidence["acquired_at"].replace("Z", "+00:00"))
        require(acquired.utcoffset() is not None, f"{catalog} acquisition time must include a timezone.")
    except (TypeError, ValueError, AttributeError) as error:
        raise builder.PreparationError(f"{catalog} requires an ISO acquisition time with a timezone.") from error
    require(assertions and evidence["bindings"] == assertions,
            f"{catalog} bindings must match every exact supported property and its fixed native destination.")
    plan = evidence["plan"]
    require(isinstance(plan, dict) and isinstance(plan.get("query"), dict), f"{catalog} requires its original catalog plan.")
    limit = plan["query"].get("limit")
    require(isinstance(limit, str) and re.fullmatch(r"[1-9][0-9]{0,2}", limit) and int(limit) <= 500,
            f"{catalog} plan has an unsupported page size.")
    expected = planner.build_plan(catalog, template_id=template_id, country_code=country_code, limit=int(limit), offset=0)
    # Compatibility is for exact retained evidence only. Fresh acquisition uses
    # the planner's current query and cannot execute this previous scope.
    legacy = ({**expected, "query": {**expected["query"], "q": LEGACY_FIELD_TYPE_QUERY}}
              if catalog == "valueset_field_types" else None)
    require(plan == expected or (legacy is not None and plan == legacy),
            f"{catalog} plan must preserve the exact catalog projection and filter from offset zero.")
    collection = evidence["collection"]
    require(isinstance(collection, dict) and collection.get("hasMore") is False and type(collection.get("offset")) is int
            and collection["offset"] == 0 and type(collection.get("count")) is int,
            f"{catalog} must include all pages from offset zero with a complete count.")
    rows = metadata_helper._complete_items(collection, catalog)
    require(collection["count"] == len(rows), f"{catalog} count must match its complete collection.")
    return rows


def property_default(item):
    value = item.get("DefaultValue") if item.get("DefaultValue") is not None else item.get("DefaultListValue")
    return "" if value is None else str(value)


def state_pair(context, *, required=False):
    """Resolve the exact portable State/Country pair in one selected scope."""
    properties = context.get("properties", [])
    def matches(field, provider):
        return [item for item in properties if item.get("FieldName") == field and item.get("ColumnName") == field
                and item.get("InputType") == "LOV" and item.get("ValueSetName") == provider]
    countries, states = matches("COUNTRY_CODE", "CountryPVO"), matches("STATE_PROVINCE_CODE", "StateProvincePVO")
    valid = len(countries) == len(states) == 1
    if valid:
        country, state = countries[0], states[0]
        valid = country.get("WorkbookOverrideSafe") and state.get("WorkbookOverrideSafe") and all(
            (country.get(key) or "") == (state.get(key) or "")
            for key in ("SourceProfileTypeCode", "SourceCode", "ContextName"))
    if required:
        builder.require(valid, "State choices require one exact editable STATE_PROVINCE_CODE and COUNTRY_CODE pair with the same source and context.")
    return (countries[0], states[0]) if valid else None


def state_assertion(state, country_code):
    return assertion(state, "DefaultValue", "IdentifierValue") | {"CountryCode": country_code}


def state_bindings(metadata, context):
    """Validate saved country-specific snapshots without inferring a selection."""
    country, state = state_pair(context, required=True)
    evidence_by_country = metadata["lov_catalogs"]["states"]
    builder.require(isinstance(evidence_by_country, dict), "State evidence must be keyed by its exact country codes.")
    choices = []
    for country_code, evidence in sorted(evidence_by_country.items()):
        builder.require(isinstance(country_code, str) and re.fullmatch(r"[A-Z0-9]{2}", country_code),
                        "State evidence requires exact uppercase two-character alphanumeric country keys.")
        rows = validate_evidence(metadata, "states", evidence, [state_assertion(state, country_code)], country_code=country_code)
        seen = set()
        for row in rows:
            builder.require(row.get("CountryCode") == country_code and row.get("GeographyType") == "STATE",
                            "State evidence contains a foreign country or geography type.")
            name = _text(row.get("GeographyElement2Val"), "State GeographyElement2Val")
            value = _text(row.get("IdentifierValue"), "State IdentifierValue")
            builder.require(value == name,
                            "State IdentifierValue and GeographyElement2Val differ; a native conversion contract is not established.")
            builder.require(value not in seen, "State evidence contains repeated or ambiguous identities in one country.")
            seen.add(value)
            choices.append({"label": f"{name} [{country_code}]", "code": value, "name": name, "country_code": country_code})
    choices.sort(key=lambda item: (item["country_code"], item["name"]))
    original_country, original_state = property_default(country), property_default(state)
    dependency = {"country_key": country["WorkbookKey"], "state_key": state["WorkbookKey"],
        "country_default": original_country, "state_default": original_state,
        "available_countries": sorted(evidence_by_country), "choices": choices}
    bindings = {}
    if choices:
        bindings[state["WorkbookKey"]] = {"catalog": "states", "field_name": state["FieldName"], "column_name": state["ColumnName"],
            "value_set_name": "StateProvincePVO", "native_value_field": "IdentifierValue", "choices": choices,
            "baseline_label": f"{original_state} [{original_country or 'country required'}]" if original_state else ""}
    return bindings, dependency


def _text(value, label):
    builder.require(isinstance(value, str) and value and value == value.strip()
                    and not any(ord(char) < 32 for char in value), f"{label} must be an exact nonblank literal string.")
    return value


def _display_text(value, label):
    # Outer label whitespace is harmless; preserve raw evidence and identities.
    builder.require(isinstance(value, str) and value.strip() and not any(ord(char) < 32 for char in value),
                    f"{label} must be a nonblank literal display name.")
    return value.strip()


def scalar_choices(catalog, rows):
    spec = SCALAR_CONTRACTS[catalog]
    by_value = {}
    for row in rows:
        name = _display_text(row.get(spec["label_field"]), f"{catalog} label")
        if catalog == "currencies":
            value = _text(row.get("CurrencyCode"), "CurrencyCode")
            identity = value
        else:
            raw = row.get(spec["value_field"])
            builder.require(type(raw) is int and raw > 0 or isinstance(raw, str) and re.fullmatch(r"[1-9][0-9]*", raw),
                            f"{catalog} requires exact positive {spec['value_field']} values.")
            value = str(raw)
            code_key = "JobFamilyCode" if catalog == "job_families" else "LocationCode"
            code = _text(row.get(code_key), code_key)
            identity = f"{code}; {value}"
            if catalog == "job_families":
                builder.require(row.get("ActiveStatus") == "A", "Job family catalog contains an inactive or unresolved row.")
            else:
                builder.require("CountryCode" in row and (row["CountryCode"] is None or isinstance(row["CountryCode"], str)),
                                "Location CountryCode context must be retained.")
                for date_key in ("EffectiveStartDate", "EffectiveEndDate"):
                    date_value = row.get(date_key)
                    builder.require(date_value is None or isinstance(date_value, str)
                                    and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", date_value),
                                    f"Location {date_key} must retain the returned date or null.")
        builder.require(value not in by_value, f"{catalog} contains repeated or conflicting native identities.")
        by_value[value] = {"label": f"{name} [{identity}]", "code": value, "name": name}
    choices = sorted(by_value.values(), key=lambda choice: (choice["name"].casefold(), choice["code"]))
    builder.require(len({choice["label"] for choice in choices}) == len(choices), f"{catalog} labels are ambiguous.")
    return choices


def scalar_bindings(metadata, context, catalog):
    spec = SCALAR_CONTRACTS[catalog]
    matches = scalar_matches(context, catalog)
    builder.require(matches and all(item["WorkbookOverrideSafe"] for item in matches),
                    f"{catalog} requires exact, unambiguous editable properties in the selected profile scope.")
    assertions = [assertion(item, "DefaultValue", spec["value_field"]) for item in matches]
    rows = validate_evidence(metadata, catalog, metadata["lov_catalogs"][catalog], assertions)
    choices = scalar_choices(catalog, rows)
    values = {choice["code"] for choice in choices}
    result = {}
    for item in matches:
        default = item.get("DefaultValue") if item.get("DefaultValue") is not None else item.get("DefaultListValue")
        if not choices:
            continue
        builder.require(default in (None, "") or str(default) in values,
                        f"Existing {catalog} default is absent from the supplied complete catalog.")
        result[item["WorkbookKey"]] = {"catalog": catalog, "field_name": item["FieldName"], "column_name": item["ColumnName"],
            "value_set_name": spec["value_set"], "native_value_field": spec["value_field"], "choices": choices}
    return result


def assignment_choices(catalog, rows):
    if catalog == "person_interest_display":
        builder.require(len(rows) <= 1, "Restricted interest display contains duplicate or conflicting choices.")
        choices = []
        for row in rows:
            builder.require(row.get("LookupType") == "ORA_HRT_DISPLAY_PROP_OPTS" and row.get("LookupCode") == "N"
                            and "LegislationCode" in row and row["LegislationCode"] in (None, ""),
                            "Interest display evidence must retain its exact restricted global lookup scope.")
            name = _display_text(row.get("Meaning"), "Interest display meaning")
            choices.append({"label": f"{name} [N]", "code": "N", "name": name})
        return choices
    id_field, code_field, name_field = (("ContentItemValueSetId", "ContentItemValueSetCode", "ContentItemValueSetName")
        if catalog == "item_value_sets" else ("RatingModelId", "RatingModelCode", "RatingName"))
    choices, seen = [], set()
    for row in rows:
        raw = row.get(id_field)
        builder.require(type(raw) is int and raw > 0 or isinstance(raw, str) and re.fullmatch(r"[1-9][0-9]*", raw),
                        f"{catalog} requires exact positive {id_field} values.")
        value = str(raw)
        builder.require(value not in seen, f"{catalog} contains repeated or conflicting native IDs.")
        seen.add(value)
        code, name = _text(row.get(code_field), code_field), _display_text(row.get(name_field), name_field)
        choices.append({"label": f"{name} [{code}; {value}]", "code": value, "name": name})
    return sorted(choices, key=lambda item: (item["name"].casefold(), item["code"]))


def setting_bindings(metadata, context, catalog):
    generic_valuesets = True
    entries = metadata["lov_catalogs"][catalog]
    if catalog == "item_value_sets" and "valueset_field_types" not in metadata["lov_catalogs"] and isinstance(entries, dict):
        # Old bundles intentionally asserted only the two original B fields.
        # Reconstruct that contract so their context/provenance stays readable.
        # New generic assertions still work if the independent Field Type GET
        # failed; acquisition reports that failure without losing other reads.
        generic_valuesets = any(
            (binding.get("FieldName"), binding.get("ColumnName"), binding.get("SourceProfileTypeCode"))
            not in LEGACY_VALUESET_IDENTITIES
            for evidence in entries.values() if isinstance(evidence, dict)
            for binding in (evidence.get("bindings") if isinstance(evidence.get("bindings"), list) else [])
            if isinstance(binding, dict))
    contracts = [contract for contract in setting_contracts(context, generic_valuesets=generic_valuesets) if contract["catalog"] == catalog]
    builder.require(contracts and all(contract["item"]["WorkbookOverrideSafe"] for contract in contracts),
                    f"{catalog} requires exact unambiguous Person properties with supported native assignment contracts.")
    if catalog == "item_value_sets":
        groups = {str(contract["template_id"]) for contract in contracts}
        builder.require(isinstance(entries, dict) and entries and set(entries) <= groups,
                        "Item value-set evidence must match independently registered template contexts.")
    else:
        entries = {None: entries}
    bindings = {}
    for key, evidence in entries.items():
        group = [contract for contract in contracts if key is None or str(contract.get("template_id")) == key]
        rows = validate_evidence(metadata, catalog, evidence, [setting_assertion(contract) for contract in group],
                                 template_id=int(key) if key is not None else None)
        choices = assignment_choices(catalog, rows)
        values = {choice["code"] for choice in choices}
        for contract in group:
            item = contract["item"]
            baseline = item.get(contract["destination"])
            if not choices:
                continue
            builder.require(baseline in (None, "") or str(baseline) in values,
                            f"Existing {catalog} setting is absent from the supplied complete catalog.")
            bindings[item["WorkbookKey"]] = {"catalog": catalog, "field_name": item["FieldName"], "column_name": item["ColumnName"],
                "value_set_name": "Item value sets" if catalog == "item_value_sets" else "Rating models" if catalog == "rating_models" else "Interest display",
                "native_value_field": contract["value_field"], "destination": contract["destination"],
                "request_key": contract["request_key"], "setting_label": contract["setting_label"],
                "baseline": "" if baseline is None else str(baseline), "choices": choices}
    return bindings
