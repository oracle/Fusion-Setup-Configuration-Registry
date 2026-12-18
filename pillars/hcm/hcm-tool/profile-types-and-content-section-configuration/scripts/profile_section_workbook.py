#!/usr/bin/env python3
"""Create and read guided Excel intake bound to an empty native Profile Types ZIP.

Local only. Completed workbooks become request JSON, never import ZIPs or approval.
The existing candidate builder remains authoritative for metadata and packaging.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
from datetime import datetime
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from urllib.parse import urlsplit

import build_fsm_profile_type_section_zip as builder
import profile_section_metadata as metadata_helper
import profile_section_lovs as lov_helper
import profile_section_catalog_bindings as catalog_helper
import profile_section_workbook_writer as workbook_writer
from rebuild_fsm_zip_from_excel import REQUIRED_CSV_MEMBERS
from profile_section_xlsx_reader import ProfileWorkbookError, read_profile_section_rows

VERSION = "1"
POPULATED_VERSION = "8"
POPULATED_VERSIONS = {"2", "3", "4", "5", "6", "7", POPULATED_VERSION}
CONSOLIDATED_VERSIONS = {"4", "5", "6", "7", "8"}
INLINE_CATALOG_VERSIONS = {"5", "6", "7", "8"}
HIDDEN_RATING_COMPANION_VERSIONS = {"6", "7", "8"}
HEADER_ROW = 4
DEFAULT_SOURCE = "Local candidate-builder default; review before preparation."
# These are the existing builder's preparation defaults, not tenant defaults.
DEFAULTS = {
    "active": True, "approval_required": False, "default_section": False,
    "section_item_required": False, "linkedin_enabled": False,
    "skill_recommend_enabled": False, "section_layout": "TABLE", "source_language": "US",
}
# key, readable label, requirement, help. Do not infer requiredness from CSV headers.
FIELDS = (
    ("business_outcome", "Purpose", "Required for proposal", "What information should people record or view?"),
    ("population_context", "Who or what is this for?", "Required for proposal", "For example, employees or a job family. No individual worker data."),
    ("effective_date", "When should this take effect?", "Required for proposal", "State the intended date or timing. This is not the owning profile's start date."),
    ("constraints", "Constraints or exceptions", "Optional", "State any restrictions, or leave blank to discuss during review."),
    ("section_name", "Section name", "Required", "What should this section be called? For example, Professional awards."),
    ("description", "Section description", "Required", "Briefly describe what users will record here."),
    ("template_name", "Predefined template", "Resolve before preparation", "Tell me the information type; I can show supported templates and resolve the exact name."),
    ("section_context", "Section context (generated)", "Read only; leave blank", "Generated internally from the resolved template and section identity during FSM preparation. Do not supply or edit this value."),
    ("active", "Active", "Default available", "Yes makes the section active. " + DEFAULT_SOURCE),
    ("approval_required", "Approval required", "Default available", "No unless you require approval. " + DEFAULT_SOURCE),
    ("default_section", "Default section", "Default available", "No unless this should be a default section. " + DEFAULT_SOURCE),
    ("section_item_required", "Require a profile item", "Default available", "No unless a profile item must be entered. " + DEFAULT_SOURCE),
    ("display_order", "Display order", "Resolved from metadata", "Optional positive number. Blank uses the next order from complete target-section metadata."),
    ("section_layout", "Layout", "Default available", "TABLE or LIST. " + DEFAULT_SOURCE),
    ("source_language", "Source language", "Default available", "US is the existing preparation default, not a detected tenant language. Review or replace."),
    ("linkedin_enabled", "LinkedIn enabled", "Default available", "Off unless explicitly wanted and supported. " + DEFAULT_SOURCE),
    ("skill_recommend_enabled", "Skill recommendations enabled", "Default available", "Off unless explicitly wanted and supported. " + DEFAULT_SOURCE),
)
MODEL_FIELD = (
    "person_section_context", "Corresponding Person section", "Required for model preparation",
    "I will resolve one exact active Person section. If none exists, I will ask before adding a Person-first creation step.",
)
SUBSCRIBER_SYNC_FIELD = (
    "subscriber_sync", "Synchronize subscriber fields", "Optional; no default",
    "Choose Yes or No for all subscribers selected on the Subscribers sheet. Blank leaves this setting unset, not No. "
    "This applies only to this section's selected subscribers; it does not change global Job/Position synchronization.",
)
BUSINESS_FIELDS = {"business_outcome", "population_context", "effective_date", "constraints"}
REQUIRED = {"business_outcome", "population_context", "effective_date", "section_name", "description", "template_name"}
RESOLUTIONS = {
    "template_name": "Resolve the appropriate exact template through the declared metadata lookup; offer supported business choices when ambiguous.",
    "person_section_context": "Check for exactly one corresponding active Person section through the declared lookup. Only a confirmed zero match triggers the separate Person-first scope-approval question; an unknown or failed read is not absence.",
}
TABLES = {
    "Properties": (
        ["Field name", "Column name", "Display", "Require item value", "Custom label", "Default item value"],
        "Optional overrides. Blank keeps template settings. Required here refers to profile-item entry, not setup completeness.",
        [28, 28, 18, 22, 32, 32],
    ),
    "Subscribers": (["Subscriber name or code"],
        "Enter chosen subscriber names or codes after reviewing available choices. Leave blank for guided follow-up; "
        "enter None in A5, with no other entries, to explicitly choose no assignments.", [100]),
    "Translations": (["Language", "Source language", "Section name", "Description"], "Optional. Include the source language when adding translations. Blank keeps the source-language translation.", [20, 22, 35, 75]),
}
LEGACY_SUBSCRIBERS_HINT = "Optional. Use delivered choices resolved by the assistant; leave blank for no assignments."


def require(condition, message):
    builder.require(condition, message)


def fields(profile_type):
    # Subscribers belong only to Person sections. Model forms retain their
    # corresponding Person field but must not offer unsupported choices.
    return (*FIELDS, SUBSCRIBER_SYNC_FIELD) if profile_type == "PERSON" else (*FIELDS, MODEL_FIELD)


def table_payload(title):
    headers, hint, widths = TABLES[title]
    last_col = chr(ord("A") + len(headers) - 1)
    table = {"title": title, "rows": [[title], [hint], [], headers] + [[""] * len(headers) for _ in range(20)],
             "widths": widths, "headerRow": HEADER_ROW, "inputRanges": [f"A5:{last_col}24"]}
    if title == "Properties":
        table["listValidations"] = [{"range": "C5:C24", "values": ["Summary", "Detail", "Both", "Hide"]},
                                    {"range": "D5:D24", "values": ["Yes", "No"]}]
    return table


def literal(value):
    if value is None:
        return ""
    if isinstance(value, bool):
        return "Yes" if value else "No"
    return str(value)


def native_source(path):
    """Validate native empty structure without extracting or changing its bytes."""
    with builder._safe_zip(path) as archive:
        names = archive.namelist()
        require(len(names) <= 256 and sum(info.file_size for info in archive.infolist()) <= 20_000_000,
                "Native template exceeds the supported local size limit.")
        for name in names:
            require("\\" not in name and not re.match(r"^[A-Za-z]:", name), "Unsafe native archive member.")
        require(set(REQUIRED_CSV_MEMBERS) <= set(names), "Native template is missing required Profile Types CSV members.")
        marker = archive.read(builder.METADATA_MEMBER)
        require(b"<!DOCTYPE" not in marker.upper() and b"<!ENTITY" not in marker.upper(), "Unsafe metadata XML.")
        root = ET.fromstring(marker)
        task_names = [node.text.strip() for node in root.iter()
                      if node.tag.rsplit("}", 1)[-1] == "ObjectShortName" and node.text]
        require(task_names == ["HRT_MANAGE_PROFILE_TYPES"], "Native metadata must identify exactly the Profile Types task.")
        builder._validate_empty_native_template(archive)
        columns = []
        for name in sorted(n for n in names if n.lower().endswith(".csv")):
            header, _ = builder._read_csv(archive, name)
            require(all(str(value).strip() for value in header), "Native CSV contains a blank header.")
            columns.extend([[name, str(index), value] for index, value in enumerate(header, 1)])
    return {"archive": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "marker_sha256": hashlib.sha256(marker).hexdigest(), "columns": columns}


def create_payload(source_zip: Path, profile_type: str, metadata: dict | None = None, *,
                   populated_version: str = POPULATED_VERSION) -> dict:
    require(profile_type in builder.PROFILE_TYPES.values(), "Please choose a supported seeded profile type.")
    source = native_source(source_zip)
    rows = [[f"{profile_type.title()} section"],
            ["Fill amber cells; red blanks need an answer. Defaults are proposals. Return for validation, not direct import."],
            [], ["Field", "Your value", "Requirement", "Help / source"]]
    validations, required_ranges = [], []
    for index, (key, label, requirement, hint) in enumerate(fields(profile_type), 5):
        rows.append([label, literal(DEFAULTS.get(key)), requirement, hint])
        if (key in DEFAULTS and isinstance(DEFAULTS[key], bool)) or key == "subscriber_sync":
            validations.append({"range": f"B{index}", "values": ["Yes", "No"]})
        if key == "section_layout":
            validations.append({"range": f"B{index}", "values": ["TABLE", "LIST"]})
        if key in REQUIRED or key == "person_section_context":
            required_ranges.append(f"B{index}")
    sheets = [{"title": "Section", "rows": rows, "widths": [30, 35, 29, 74], "headerRow": HEADER_ROW,
               "inputRanges": [f"B{index}" for index, field in enumerate(fields(profile_type), 5)
                               if field[0] != "section_context"], "requiredRanges": required_ranges,
               "listValidations": validations}]
    for title in TABLES:
        if title != "Subscribers" or profile_type == "PERSON":
            sheets.append(table_payload(title))
    sheets.append({"title": "Native Columns", "rows": [["Native template columns"],
        ["Reference only. Headers do not prove requiredness. Keep this sheet unchanged; the original ZIP supplies import structure."],
        [], ["Archive member", "Position", "Column name"], *source["columns"]], "widths": [85, 12, 85], "headerRow": 4})
    sheets.append({"title": "Provenance", "rows": [["Template provenance"],
        ["Keep unchanged. This workbook captures requirements; it is not an Oracle import file or execution approval."], [], ["Key", "Value"],
        ["Workbook version", VERSION], ["Task", "HRT_MANAGE_PROFILE_TYPES"], ["Profile type", profile_type],
        ["Source archive", source["archive"]], ["Source SHA-256", source["sha256"]],
        ["Metadata SHA-256", source["marker_sha256"]]], "widths": [34, 100], "headerRow": 4})
    payload = {"sheets": sheets}
    return populate_metadata(payload, profile_type, metadata, populated_version) if metadata is not None else payload


def metadata_context(metadata, profile_type):
    """Bind independently supplied evidence; hashes do not establish freshness."""
    require(isinstance(metadata, dict), "Metadata evidence must be a JSON object supplied by the assistant.")
    allowed = {"profile_type", "template_name", "environment", "acquired_at", "templates", "properties", "subscribers",
               "person_sections", "person_properties", "person_section_context", "target_sections", "lov_catalogs", "state_dropdown_mode"}
    require(not set(metadata) - allowed, "Unsupported metadata-bundle fields. Use the documented local evidence contract.")
    require(metadata.get("profile_type") == profile_type, "Metadata profile type does not match this workbook.")
    if "state_dropdown_mode" in metadata:
        require(metadata["state_dropdown_mode"] == "dependent" and isinstance(metadata.get("lov_catalogs"), dict)
                and "states" in metadata["lov_catalogs"], "Dependent State dropdowns require the explicit dependent mode and State snapshot namespace.")
    environment = metadata.get("environment", "")
    require(isinstance(environment, str), "Metadata requires the verified environment HTTPS origin.")
    origin = urlsplit(environment)
    require(origin.scheme == "https" and origin.hostname and not origin.username and not origin.password
            and origin.path in {"", "/"} and not origin.query and not origin.fragment,
            "Metadata requires an HTTPS environment origin without credentials, query or path.")
    try:
        acquired = datetime.fromisoformat(metadata.get("acquired_at", "").replace("Z", "+00:00"))
        require(acquired.utcoffset() is not None, "Metadata acquisition time must include a timezone.")
    except (TypeError, ValueError, AttributeError) as error:
        raise builder.PreparationError("Metadata requires an ISO acquisition time with a timezone.") from error
    require(not builder.SECRET_TEXT.search(json.dumps(metadata)), "Remove authentication or cookie material from metadata evidence.")
    context = metadata_helper.build_context(profile_type, metadata.get("template_name"), metadata.get("templates"),
        metadata.get("properties"), person_sections_payload=metadata.get("person_sections"),
        person_properties_payload=metadata.get("person_properties"), person_section_context=metadata.get("person_section_context"),
        target_sections_payload=metadata.get("target_sections"), subscribers_payload=metadata.get("subscribers"))
    if "lov_catalogs" in metadata:
        catalogs = metadata["lov_catalogs"]
        require(isinstance(catalogs, dict) and not set(catalogs) - {
            "countries", "states", "lookups", "item_value_sets", "rating_models", "person_interest_display", "valueset_field_types", *catalog_helper.SCALAR_CONTRACTS},
                "Only supported property catalogs may be bound to this workbook.")
        context["lov_bindings"] = {}
        if "countries" in catalogs:
            country_metadata = {**metadata, "lov_catalogs": {"countries": catalogs["countries"]}}
            context["lov_bindings"].update(country_lov_bindings(country_metadata, context))
        if "lookups" in catalogs:
            context["lov_bindings"].update(property_lookup_bindings(metadata, context))
        for catalog in catalog_helper.SCALAR_CONTRACTS:
            if catalog in catalogs:
                context["lov_bindings"].update(catalog_helper.scalar_bindings(metadata, context, catalog))
        if "states" in catalogs:
            state_bindings, dependency = catalog_helper.state_bindings(metadata, context)
            context["lov_bindings"].update(state_bindings)
            context["state_dependency"] = dependency
            if metadata.get("state_dropdown_mode") == "dependent":
                dependency["dropdown_mode"] = "dependent"
                country_binding = context["lov_bindings"].get(dependency["country_key"])
                require(country_binding and country_binding["catalog"] == "countries",
                        "Dependent State dropdowns require a complete bound Country catalog.")
                require(set(dependency["available_countries"]) <= {choice["code"] for choice in country_binding["choices"]},
                        "State snapshots contain a country absent from the bound Country catalog.")
        for catalog in ("item_value_sets", "rating_models", "person_interest_display"):
            if catalog in catalogs:
                key = "display_bindings" if catalog == "person_interest_display" else "setting_bindings"
                context.setdefault(key, {}).update(catalog_helper.setting_bindings(metadata, context, catalog))
        if "valueset_field_types" in catalogs:
            context["field_type_bindings"] = catalog_helper.field_type_bindings(metadata, context)
        empty = []
        for catalog, evidence in catalogs.items():
            if catalog == "states" and metadata.get("state_dropdown_mode") == "dependent":
                continue  # A verified empty country scope is loaded successfully.
            entries = evidence.values() if catalog in {"lookups", "item_value_sets", "states"} else [evidence]
            if any(entry.get("collection", {}).get("items") == [] for entry in entries):
                empty.append({"catalog": catalog, "reason": "Verified complete catalog has no available choices; no binding was created for its empty scope."})
        if empty:
            context["catalog_issues"] = empty
    return context


def catalog_requirements(context, *, active_date=None, template_id=None, country_code=None):
    """Discover supported property contracts after profile/source selection.

    Returns planning inputs, never calls a provider. Existing country and
    lookup bundles retain their original schemas; scalar catalog bundles use
    the returned bindings assertions verbatim. Unknown mappings stay explicit.
    """
    requirements, covered = [], set()
    properties = context["properties"]
    if catalog_helper.valueset_properties(context):
        requirements.append({"catalog": "valueset_field_types", "plan_args": {},
                             "bindings": catalog_helper.field_type_assertions(context)})
    country = [item for item in properties if item["FieldName"] == "COUNTRY_CODE"
               and item["ColumnName"] == "COUNTRY_CODE" and item.get("InputType") == "LOV"
               and item.get("ValueSetName") == "CountryPVO" and item["WorkbookOverrideSafe"]]
    if len(country) == 1:
        requirements.append({"catalog": "countries", "plan_args": {}, "bindings": [{
            "FieldName": "COUNTRY_CODE", "ColumnName": "COUNTRY_CODE", "InputType": "LOV",
            "ValueSetName": "CountryPVO", "DefaultValueField": "TerritoryCode"}]})
        covered.add(country[0]["WorkbookKey"])
    pair = catalog_helper.state_pair(context)
    require(country_code is None or pair is not None,
            "A country selection for State acquisition requires an exact associated State/Country property pair.")
    effective_country = country_code
    if pair:
        if effective_country is None:
            effective_country = catalog_helper.property_default(pair[0]) or None
        if effective_country is not None:
            lov_helper.build_plan("states", country_code=effective_country)
            requirements.append({"catalog": "states", "plan_args": {"country_code": effective_country},
                "bindings": [catalog_helper.state_assertion(pair[1], effective_country)]})
            covered.add(pair[1]["WorkbookKey"])
    lookup_types = sorted({item["ValueSetName"] for item in properties if item.get("InputType") == "LOOKUP"
                           and isinstance(item.get("ValueSetName"), str) and item["ValueSetName"] != "ORA_HRT_DISPLAY_PROP_OPTS"})
    for lookup_type in lookup_types:
        matches = [item for item in properties if item.get("InputType") == "LOOKUP" and item.get("ValueSetName") == lookup_type]
        if active_date is not None and all(item["WorkbookOverrideSafe"] for item in matches):
            lov_helper.build_plan("property_lookups", lookup_type=lookup_type, active_date=active_date)
            requirements.append({"catalog": "property_lookups", "plan_args": {"lookup_type": lookup_type, "active_date": active_date},
                "bindings": [catalog_helper.assertion(item, "DefaultValue", "LookupCode") for item in matches]})
            covered.update(item["WorkbookKey"] for item in matches)
    for catalog, spec in catalog_helper.SCALAR_CONTRACTS.items():
        matches = catalog_helper.scalar_matches(context, catalog)
        if matches and all(item["WorkbookOverrideSafe"] for item in matches):
            requirements.append({"catalog": catalog, "plan_args": {},
                "bindings": [catalog_helper.assertion(item, "DefaultValue", spec["value_field"]) for item in matches]})
            covered.update(item["WorkbookKey"] for item in matches)
    grouped_settings, supported_settings = {}, {}
    for contract in catalog_helper.setting_contracts(context):
        if not contract["item"]["WorkbookOverrideSafe"]:
            continue
        group_key = (contract["catalog"], contract.get("template_id"))
        group = grouped_settings.setdefault(group_key, {"catalog": contract["catalog"],
            "plan_args": {"template_id": contract["template_id"]} if "template_id" in contract else {}, "bindings": []})
        group["bindings"].append(catalog_helper.setting_assertion(contract))
        supported_settings[contract["item"]["WorkbookKey"]] = contract["request_key"]
        if contract["request_key"] == "value_set_id":
            covered.add(contract["item"]["WorkbookKey"])
    requirements.extend(grouped_settings.values())
    unresolved = [{"field_name": item["FieldName"], "column_name": item["ColumnName"], "control": "default_item_value",
        "reason": unresolved_default_reason(item, supported_settings.get(item["WorkbookKey"]))}
        for item in properties if item["InputFieldTypeCode"] in {"LOV", "LOOKUP", "VALUESET"} and item["WorkbookKey"] not in covered]
    return {"requirements": requirements, "unresolved": unresolved, "state_dependency": bool(pair)}


def country_lov_bindings(metadata, context):
    """Bind complete CountryPVO evidence to one unambiguous portable field.

    Catalog evidence is independently supplied by the declared lookup workflow;
    this local check performs no lookup and does not establish freshness.
    """
    catalogs = metadata["lov_catalogs"]
    require(isinstance(catalogs, dict) and set(catalogs) == {"countries"},
            "Only the supported countries LOV catalog may be bound to this workbook.")
    evidence = catalogs["countries"]
    require(isinstance(evidence, dict) and set(evidence) == {"environment", "acquired_at", "plan", "binding", "collection"},
            "Country LOV evidence requires environment, acquired_at, plan, binding and collection.")
    require(evidence["environment"] == metadata["environment"], "Country LOV evidence belongs to a different environment.")
    try:
        acquired = datetime.fromisoformat(evidence["acquired_at"].replace("Z", "+00:00"))
        require(acquired.utcoffset() is not None, "Country LOV acquisition time must include a timezone.")
    except (TypeError, ValueError, AttributeError) as error:
        raise builder.PreparationError("Country LOV requires an ISO acquisition time with a timezone.") from error
    binding = {"FieldName": "COUNTRY_CODE", "ColumnName": "COUNTRY_CODE", "InputType": "LOV",
               "ValueSetName": "CountryPVO", "DefaultValueField": "TerritoryCode"}
    require(evidence["binding"] == binding, "Country LOV binding must identify COUNTRY_CODE, CountryPVO and TerritoryCode exactly.")
    plan = evidence["plan"]
    require(isinstance(plan, dict) and isinstance(plan.get("query"), dict), "Country LOV requires its original catalog plan.")
    limit = plan["query"].get("limit")
    require(isinstance(limit, str) and re.fullmatch(r"[1-9][0-9]{0,2}", limit) and int(limit) <= 500,
            "Country LOV plan has an unsupported page size.")
    require(plan == lov_helper.build_plan("countries", limit=int(limit), offset=0),
            "Country LOV plan must have the complete, unfiltered countries catalog scope from offset zero.")
    collection = evidence["collection"]
    require(isinstance(collection, dict) and collection.get("hasMore") is False and type(collection.get("offset")) is int
            and collection["offset"] == 0 and type(collection.get("count")) is int,
            "Country LOV evidence must contain every page from offset zero with an explicit complete count.")
    rows = metadata_helper._complete_items(collection, "Country LOV")
    require(collection["count"] == len(rows), "Country LOV count must match its complete collection.")
    matches = [item for item in context["properties"] if item["FieldName"] == "COUNTRY_CODE"
               and item["ColumnName"] == "COUNTRY_CODE"]
    require(len(matches) == 1 and matches[0]["WorkbookOverrideSafe"] and matches[0].get("InputType") == "LOV"
            and matches[0].get("ValueSetName") == "CountryPVO",
            "Country LOV requires one exact editable COUNTRY_CODE property with InputType LOV and ValueSetName CountryPVO.")
    by_code = {}
    for row in rows:
        code, name = row.get("TerritoryCode"), row.get("CountryName")
        require(isinstance(code, str) and code == code.strip() and bool(re.fullmatch(r"[A-Z0-9_\-]+", code))
                and isinstance(name, str) and name == name.strip() and name and not any(ord(char) < 32 for char in name),
                "Country LOV items require a literal CountryName and an exact portable TerritoryCode.")
        require(code not in by_code or by_code[code] == name, "Country LOV contains conflicting names for one TerritoryCode.")
        by_code[code] = name
    choices = [{"label": f"{name} [{code}]", "code": code, "name": name}
               for code, name in sorted(by_code.items(), key=lambda pair: (pair[1].casefold(), pair[0]))]
    require(len(choices) <= 9995, "The country catalog exceeds the supported intake size.")
    item = matches[0]
    default = literal(item.get("DefaultValue") if item.get("DefaultValue") is not None else item.get("DefaultListValue"))
    require(not default or default in by_code, "The Country default is absent from the supplied complete catalog; reconcile the evidence before regenerating.")
    if not choices:
        return {}
    return {item["WorkbookKey"]: {"catalog": "countries", "field_name": item["FieldName"],
        "column_name": item["ColumnName"], "value_set_name": "CountryPVO", "native_value_field": "TerritoryCode", "choices": choices}}


def property_lookup_bindings(metadata, context):
    """Resolve global LOOKUP defaults from exact, independently acquired types."""
    catalogs = metadata["lov_catalogs"]["lookups"]
    require(isinstance(catalogs, dict) and catalogs, "Property lookup evidence must be keyed by its exact lookup types.")
    bindings = {}
    for lookup_type, evidence in catalogs.items():
        require(isinstance(evidence, dict) and set(evidence) == {"environment", "acquired_at", "plan", "collection"},
                "Property lookup evidence requires environment, acquired_at, plan and collection.")
        require(evidence["environment"] == metadata["environment"], "Property lookup evidence belongs to a different environment.")
        try:
            acquired = datetime.fromisoformat(evidence["acquired_at"].replace("Z", "+00:00"))
            require(acquired.utcoffset() is not None, "Property lookup acquisition time must include a timezone.")
        except (TypeError, ValueError, AttributeError) as error:
            raise builder.PreparationError("Property lookup requires an ISO acquisition time with a timezone.") from error
        plan = evidence["plan"]
        require(isinstance(plan, dict) and isinstance(plan.get("query"), dict), "Property lookup requires its original catalog plan.")
        query = plan["query"]
        match = re.fullmatch(r"LookupTypeFinder;LookupType=([A-Z][A-Z0-9_]{0,29}),ActiveDate=([0-9]{4}-[0-9]{2}-[0-9]{2})",
                             literal(query.get("finder")))
        limit = query.get("limit")
        require(match and match[1] == lookup_type and isinstance(limit, str)
                and re.fullmatch(r"[1-9][0-9]{0,2}", limit) and int(limit) <= 500,
                "Property lookup plan requires its exact type, activity date and bounded page size.")
        try:
            expected = lov_helper.build_plan("property_lookups", lookup_type=lookup_type, active_date=match[2], limit=int(limit), offset=0)
        except lov_helper.LovError as error:
            raise builder.PreparationError(str(error)) from error
        require(plan == expected, "Property lookup plan must preserve its exact type, activity date and complete offset-zero scope.")
        collection = evidence["collection"]
        require(isinstance(collection, dict) and collection.get("hasMore") is False and type(collection.get("offset")) is int
                and collection["offset"] == 0 and type(collection.get("count")) is int,
                "Property lookup evidence must contain every page from offset zero with an explicit complete count.")
        rows = metadata_helper._complete_items(collection, "Property lookup")
        require(collection["count"] == len(rows), "Property lookup count must match its complete collection.")
        matches = [item for item in context["properties"] if item.get("InputType") == "LOOKUP"
                   and item.get("ValueSetName") == lookup_type]
        require(matches and all(item["WorkbookOverrideSafe"] for item in matches),
                "Property lookup requires exact editable LOOKUP properties with the supplied ValueSetName.")
        by_code = {}
        for row in rows:
            code, name = row.get("LookupCode"), row.get("Meaning")
            require(row.get("LookupType") == lookup_type and "LegislationCode" in row and row["LegislationCode"] in (None, ""),
                    "Property lookup contains a foreign type or unresolved legislation context.")
            require(isinstance(code, str) and code and code == code.strip() and len(code) <= 30
                    and not any(ord(char) < 32 for char in code)
                    and isinstance(name, str) and name and name == name.strip() and not any(ord(char) < 32 for char in name),
                    "Property lookup items require exact literal codes and meanings.")
            require(code not in by_code, "Property lookup contains duplicate or conflicting codes.")
            by_code[code] = name
        choices = [{"label": f"{name} [{code}]", "code": code, "name": name}
                   for code, name in sorted(by_code.items(), key=lambda pair: (pair[1].casefold(), pair[0]))]
        require(len({choice["label"] for choice in choices}) == len(choices), "Property lookup display labels are ambiguous.")
        for item in matches:
            default = literal(item.get("DefaultValue") if item.get("DefaultValue") is not None else item.get("DefaultListValue"))
            require(not default or default in by_code, "The existing lookup default is absent from its active catalog; reconcile the evidence before regenerating.")
            if not choices:
                continue
            bindings[item["WorkbookKey"]] = {"catalog": "property_lookups", "field_name": item["FieldName"],
                "column_name": item["ColumnName"], "value_set_name": lookup_type, "native_value_field": "LookupCode", "choices": choices}
    return bindings


DISPLAY_LABELS = {"S": "Summary", "D": "Detail", "B": "Both", "N": "Hide"}
INPUT_LABELS = {"TEXT": "Text", "NUMBER": "Number", "DATE": "Date", "VALUESET": "Catalog choice",
                "CHECKBOX": "Yes / No", "LOOKUP": "Lookup choice", "": "Free-text alternative"}


def technical_rating_companion(item):
    # The native selector has already proved the exact hidden companion pair.
    return not item["InputFieldTypeCode"] and item["FieldName"] in {
        "READING_MODEL_ID", "WRITING_MODEL_ID", "SPEAKING_MODEL_ID", "PROF_RATING_MODEL_ID", "PERF_RATING_MODEL_ID"}


def restricted_interest(item):
    return (item["FieldName"], item["ColumnName"], item["SourceProfileTypeCode"], item.get("InputType"), item.get("ValueSetName")) == (
        "INTEREST_LEVEL", "INTEREST_LEVEL", "P", "LOV", "1")


def unresolved_default_reason(item, available_setting=None):
    if item.get("ValueSetName") == "StateProvincePVO":
        return "Select country first; then retrieve its complete State snapshot and verify the returned state value contract."
    if available_setting == "rating_model_id":
        return "Rating model assignment is available; default rating-level catalog is not configured."
    if available_setting == "display":
        return "Restricted display choices are available; default interest-level catalog is not configured."
    return "No verified catalog and native mapping for this default item value, or the required lookup activity date is absent."


def lov_status(context):
    bindings = context.get("lov_bindings", {})
    settings = context.get("setting_bindings", {})
    not_applicable = {key for key, binding in settings.items() if binding["request_key"] == "value_set_id"}
    dependency = context.get("state_dependency", {})
    if dependency.get("dropdown_mode") == "dependent":
        countries = {choice["code"] for choice in bindings[dependency["country_key"]]["choices"]}
        if countries == set(dependency["available_countries"]):
            # Complete empty country scopes are successful results; the State
            # control is configured even when there are no selectable values.
            not_applicable.add(dependency["state_key"])
    result = {
        "lov_bindings": [{key: value for key, value in binding.items() if key not in {"choices", "baseline_label"}}
                         for binding in bindings.values()],
        "unresolved_lov_fields": [{"field_name": item["FieldName"], "column_name": item["ColumnName"],
            "value_set_name": literal(item.get("ValueSetName")), "input_type": item["InputFieldTypeCode"], "control": "default_item_value",
            "reason": unresolved_default_reason(item, settings.get(item["WorkbookKey"], {}).get("request_key")
                or ("display" if item["WorkbookKey"] in context.get("display_bindings", {}) else None))}
            for item in context["properties"] if item["InputFieldTypeCode"] in {"LOV", "LOOKUP", "VALUESET"}
            and item["WorkbookKey"] not in bindings and item["WorkbookKey"] not in not_applicable],
    }
    if settings or context.get("display_bindings"):
        result["catalog_setting_bindings"] = [{key: value for key, value in binding.items() if key not in {"choices", "baseline"}}
            for binding in [*settings.values(), *context.get("display_bindings", {}).values()]]
    if "field_type_bindings" in context:
        result["field_type_bindings"] = [{key: value for key, value in binding.items() if key != "choices"}
                                         for binding in context["field_type_bindings"].values()]
        result["unresolved_lov_fields"].extend({"field_name": item["FieldName"], "column_name": item["ColumnName"],
            "input_type": "VALUESET", "control": "field_type", "reason": "The current Field Type lookup has no available choice."}
            for item in catalog_helper.valueset_properties(context) if item["WorkbookKey"] not in context["field_type_bindings"])
    if context.get("catalog_issues"):
        result["catalog_issues"] = context["catalog_issues"]
    return result


def property_layout(context, version=POPULATED_VERSION):
    """Map each proven VALUESET/blank-input pair to one row, retaining native rows.

    Reuse the builder's metadata relationship check for any VALUESET property.
    Versions 6 and 7 keep verified hidden rating companions in references only.
    Earlier versions reconstruct their original layouts.
    """
    properties = context["properties"]
    companions, omitted = {}, set()
    if version in CONSOLIDATED_VERSIONS:
        for item in properties:
            if item["InputFieldTypeCode"]:
                continue
            if technical_rating_companion(item):
                if version not in HIDDEN_RATING_COMPANION_VERSIONS:
                    continue
                pair = builder.RATING_PROPERTY_PAIRS.get((item["FieldName"], item["ColumnName"]))
                matches = [candidate for candidate in properties
                           if (candidate["FieldName"], candidate["ColumnName"]) == pair
                           and candidate["SourceProfileTypeCode"] == item["SourceProfileTypeCode"]
                           and literal(candidate.get("SourceCode")) == literal(item.get("SourceCode"))
                           and literal(candidate.get("ContextName")) == literal(item.get("ContextName"))]
                require(item["DisplayFlag"] == "N" and len(matches) == 1
                        and matches[0]["InputFieldTypeCode"] == "LOV",
                        "A hidden rating-model companion requires its exact rating-level property.")
                primary = matches[0]
                companions.setdefault(primary["WorkbookKey"], []).append(item)
                omitted.add(item["WorkbookKey"])
                continue
            primary = builder.valueset_companion_primary(properties, item, allowed_types=("VALUESET", "TEXT"))
            # Native overrides identify only field/column. An ambiguous source
            # must not gain a seemingly independent merged control.
            if not item["WorkbookOverrideSafe"] or not primary["WorkbookOverrideSafe"]:
                continue
            companions.setdefault(primary["WorkbookKey"], []).append(item)
            omitted.add(item["WorkbookKey"])
    visible = [item for item in properties if item["WorkbookKey"] not in omitted]
    positions = {item["WorkbookKey"]: index for index, item in enumerate(visible, 5)}
    for key, rows in companions.items():
        for item in rows:
            positions[item["WorkbookKey"]] = positions[key]
    return visible, companions, positions


def inline_item_catalog(binding, version):
    return version in INLINE_CATALOG_VERSIONS and binding and binding["request_key"] == "value_set_id"


def inline_rating_catalog(binding, version):
    return version in {"7", "8"} and binding and binding["request_key"] == "rating_model_id"


def inline_catalog_setting(binding, version):
    return inline_item_catalog(binding, version) or inline_rating_catalog(binding, version)


def catalog_control_binding(binding, version):
    """Show returned catalog names; disambiguate repeated names with their IDs."""
    if not inline_catalog_setting(binding, version):
        return binding
    names = [choice["name"] for choice in binding["choices"]]
    return {**binding, "choices": [{**choice, "label": choice["name"] if names.count(choice["name"]) == 1 else choice["label"]}
                                   for choice in binding["choices"]]}


def catalog_selection_label(binding, *, propose_single=False):
    """Retain a source assignment, or propose the only available catalog."""
    if binding["baseline"]:
        return next(choice["label"] for choice in binding["choices"] if choice["code"] == binding["baseline"])
    return binding["choices"][0]["label"] if propose_single and len(binding["choices"]) == 1 else ""


def populate_metadata(payload, profile_type, metadata, version=POPULATED_VERSION):
    require(version in POPULATED_VERSIONS, "Unsupported populated workbook version.")
    context = metadata_context(metadata, profile_type)
    visible_properties, companions, positions = property_layout(context, version)
    companion_keys = {item["WorkbookKey"] for rows in companions.values() for item in rows}
    sheets = {sheet["title"]: sheet for sheet in payload["sheets"]}
    section = sheets["Section"]
    section["inputRanges"] = []
    for index, (key, *_rest) in enumerate(fields(profile_type), 5):
        if key in {"template_name", "person_section_context"}:
            section["rows"][index - 1][1] = (metadata["template_name"] if key == "template_name"
                else context["parent"]["SectionContext"])
        elif key != "section_context":
            section["inputRanges"].append(f"B{index}")
    properties = sheets["Properties"]
    properties.update(rows=[["Section fields"],
        ["Amber cells are optional changes. Blank retains the returned setting. Reference labels are checked on read-back."], [],
        ["Field", "Entry type", "Display", "Require item value", "Custom label", "Default item value"]],
        widths=[34, 25, 18, 23, 32, 32], inputRanges=[], listValidations=[])
    if version != "2":
        properties["rows"][3].extend(["Value Set Name" if version in INLINE_CATALOG_VERSIONS else "ValueSetName", "ValueSetDisplayName"])
        properties["widths"].extend([35, 35])
    dependent_states = metadata.get("state_dropdown_mode") == "dependent"
    if dependent_states:
        properties["rows"][1][0] = "Amber cells are optional. Blank keeps template settings. Choose Country, then State from its saved list. Reselect State after changing Country."
    elif "states" in metadata.get("lov_catalogs", {}):
        properties["rows"][1][0] += " State choices are a saved country snapshot. Return a changed Country for catalog refresh; Excel does not fetch new choices."
    if version in INLINE_CATALOG_VERSIONS:
        properties["rows"][1][0] += (
            " Choose a catalog or rating model in Value Set Name. Only a sole item catalog is proposed. "
            "Not applicable to Text. Source settings are in Property Reference."
            if version in {"7", "8"} else
            " Choose Value Set Name on this row. A sole available catalog is prefilled for review; "
            "clear it to retain the source. Value Set Name does not apply to Text. Source settings remain in Property Reference.")
    elif version != "2":
        properties["rows"][1][0] += " Value set columns show returned settings; supported assignments are edited in Catalog Settings."
    references = {"title": "Property Reference", "rows": [["Field identity reference"],
        ["Keep unchanged. Technical mappings are checked against the assistant's independent metadata; no identifiers need typing."], [],
        ["Row", "Identity", "Field name", "Column name", "Source profile", "Source code", "Context", "Changes supported"]],
        "widths": [10, 70, 35, 35, 18, 24, 35, 25], "headerRow": 4}
    if version in CONSOLIDATED_VERSIONS:
        references["rows"][3].extend(["InputType", "Display", "Require item value", "Custom label",
            "DefaultValue", "DefaultListValue", "ValueSetName", "ValueSetDisplayName"])
        references["widths"].extend([20, 18, 23, 32, 32, 32, 35, 35])
    lov_bindings = context.get("lov_bindings", {})
    setting_bindings = {key: catalog_control_binding(binding, version)
                        for key, binding in context.get("setting_bindings", {}).items()}
    display_bindings = context.get("display_bindings", {})
    field_types = context.get("field_type_bindings", {})
    all_bindings = {**lov_bindings, **setting_bindings, **display_bindings}
    all_bindings.update({"field_type:" + key: binding for key, binding in field_types.items()})
    if field_types:
        properties["rows"][3][1] = "Field Type"
    if dependent_states:
        all_bindings.pop(context["state_dependency"]["state_key"], None)
    extended_catalogs = bool(set(metadata.get("lov_catalogs", {})) - {"countries", "lookups"})
    lov_ranges = {}
    if all_bindings:
        lov_sheet = {"title": "LOV Choices", "rows": [["Available field choices"],
            ["Reference only. Make selections in Properties; only the selected code or ID enters the request." if version in {"7", "8"} else
             "Reference only. Make selections in Properties or Catalog Settings; only the selected code or ID enters the request."
             if extended_catalogs else "Reference only. Choose a label in the field's Default item value cell; only its verified native code enters the request."], [],
            ["Choice", "Native value" if extended_catalogs else "Native code", "Field name", "Value set"]],
            "widths": [65, 22, 32, 32], "headerRow": 4}
        shared_ranges = {}
        for key, binding in all_bindings.items():
            shared_key = (binding["catalog"], binding["value_set_name"], binding["native_value_field"],
                          json.dumps(binding["choices"], sort_keys=True))
            if extended_catalogs and shared_key in shared_ranges:
                lov_ranges[key] = shared_ranges[shared_key]
                continue
            start = len(lov_sheet["rows"]) + 1
            field_label = "Shared field choices" if extended_catalogs and sum(
                other["choices"] == binding["choices"] and other["catalog"] == binding["catalog"]
                for other in all_bindings.values()) > 1 else binding["field_name"]
            lov_sheet["rows"].extend([[choice["label"], choice["code"], field_label, binding["value_set_name"]]
                                      for choice in binding["choices"]])
            lov_ranges[key] = f"'LOV Choices'!$A${start}:$A${len(lov_sheet['rows'])}"
            shared_ranges[shared_key] = lov_ranges[key]
        require(len(lov_sheet["rows"]) <= 9999, "LOV choices exceed the supported intake size.")
        payload["sheets"].insert(payload["sheets"].index(properties) + 1, lov_sheet)
    require(len(context["properties"]) <= 9995, "The property catalog exceeds the supported intake size.")
    for index, item in enumerate(visible_properties, 5):
        binding = lov_bindings.get(item["WorkbookKey"])
        dependent_state = dependent_states and item["WorkbookKey"] == context["state_dependency"]["state_key"]
        setting = setting_bindings.get(item["WorkbookKey"])
        display_binding = display_bindings.get(item["WorkbookKey"])
        unresolved_display = "lov_catalogs" in metadata and restricted_interest(item) and not display_binding
        default = literal(item.get("DefaultValue") if item.get("DefaultValue") is not None else item.get("DefaultListValue"))
        if binding and default:
            default = (binding["baseline_label"] if binding["catalog"] == "states" else
                       next(choice["label"] for choice in binding["choices"] if choice["code"] == default))
        entry_type = INPUT_LABELS.get(item["InputFieldTypeCode"], item["InputFieldTypeCode"])
        technical = technical_rating_companion(item)
        if technical:
            entry_type = "Technical reference"
        if "lov_catalogs" in metadata and item["InputFieldTypeCode"] in {"LOV", "LOOKUP", "VALUESET"}:
            entry_type = "Dropdown" if binding else "Choices unavailable"
        if setting and not inline_catalog_setting(setting, version):
            entry_type = "See Catalog Settings"
        elif inline_rating_catalog(setting, version):
            entry_type = "LOV"
        if item["WorkbookKey"] in field_types:
            entry_type = next((choice["label"] for choice in field_types[item["WorkbookKey"]]["choices"]
                               if choice["code"] == item["InputFieldTypeCode"]), "")
        if dependent_state:
            entry_type = "Country-dependent choices"
        if unresolved_display:
            entry_type = "Display choices unavailable"
        if setting and setting["request_key"] == "value_set_id":
            # Catalog choices cannot set an individual item default. Retain a
            # returned default as read-only metadata instead of hiding it.
            default = default or "Not applicable"
        display = DISPLAY_LABELS[item["DisplayFlag"]]
        if display_binding:
            display = next(choice["label"] for choice in display_binding["choices"] if choice["code"] == item["DisplayFlag"])
        properties["rows"].append([item["WorkbookLabel"], entry_type,
            display, literal(item["WorkbookRequired"]),
            literal(item.get("CustomLabel")), default])
        if version != "2":
            selected_catalog = (catalog_selection_label(setting, propose_single=inline_item_catalog(setting, version))
                                if inline_catalog_setting(setting, version)
                                else literal(item.get("ValueSetName")))
            properties["rows"][-1].extend([selected_catalog, literal(item.get("ValueSetDisplayName"))])
        if item["WorkbookOverrideSafe"] and not technical:
            if inline_catalog_setting(setting, version):
                properties["inputRanges"].append(f"G{index}")
                properties["listValidations"].append({"range": f"G{index}", "sourceRange": lov_ranges[item["WorkbookKey"]]})
            if item["WorkbookKey"] in field_types:
                properties["inputRanges"].append(f"B{index}")
                properties["listValidations"].append({"range": f"B{index}", "sourceRange": lov_ranges["field_type:" + item["WorkbookKey"]]})
            end = "E" if setting and setting["request_key"] == "value_set_id" else "F"
            start = "D" if unresolved_display else "C"
            properties["inputRanges"].append(f"{start}{index}:{end}{index}")
            properties["listValidations"].extend([
                ({"range": f"C{index}", "sourceRange": lov_ranges[item["WorkbookKey"]]} if display_binding
                 else {"range": f"C{index}", "values": list(DISPLAY_LABELS.values())}),
                {"range": f"D{index}", "values": ["Yes", "No"]}])
            if unresolved_display:
                properties["listValidations"] = [validation for validation in properties["listValidations"] if validation["range"] != f"C{index}"]
            if dependent_state:
                country_index = positions[context["state_dependency"]["country_key"]]
                properties["listValidations"].append({"range": f"F{index}", "dependentState": {"countryCell": f"F{country_index}"}})
            elif binding:
                properties["listValidations"].append({"range": f"F{index}", "sourceRange": lov_ranges[item["WorkbookKey"]]})
    for item in context["properties"]:
        index = positions[item["WorkbookKey"]]
        technical = technical_rating_companion(item)
        references["rows"].append([str(index), item["WorkbookKey"], item["FieldName"], item["ColumnName"],
            item["SourceProfileTypeCode"], literal(item.get("SourceCode")), literal(item.get("ContextName")),
            f"Technical companion of row {index}; retained" if technical and version in HIDDEN_RATING_COMPANION_VERSIONS else
            f"Companion of row {index}; retained" if item["WorkbookKey"] in companion_keys else
            "Technical reference" if technical else "Yes" if item["WorkbookOverrideSafe"] else "Discuss ambiguous identity"])
        if version in CONSOLIDATED_VERSIONS:
            references["rows"][-1].extend([literal(item.get("InputType")), DISPLAY_LABELS[item["DisplayFlag"]],
                literal(item["WorkbookRequired"]), literal(item.get("CustomLabel")), literal(item.get("DefaultValue")),
                literal(item.get("DefaultListValue")), literal(item.get("ValueSetName")), literal(item.get("ValueSetDisplayName"))])
    if dependent_states:
        add_dependent_state_sources(payload, context)
    separate_settings = {key: binding for key, binding in setting_bindings.items() if not inline_catalog_setting(binding, version)}
    if separate_settings:
        settings_sheet = {"title": "Catalog Settings", "rows": [["Field catalog settings"],
            ["Optional assignments. Choose a value set or rating model; these selections do not set an individual profile-item value."], [],
            ["Field", "Setting", "Your choice"]], "widths": [38, 25, 85], "headerRow": 4, "inputRanges": [], "listValidations": []}
        for item in context["properties"]:
            setting = separate_settings.get(item["WorkbookKey"])
            if setting:
                index = len(settings_sheet["rows"]) + 1
                baseline = catalog_selection_label(setting)
                settings_sheet["rows"].append([item["WorkbookLabel"], setting["setting_label"], baseline])
                settings_sheet["inputRanges"].append(f"C{index}")
                settings_sheet["listValidations"].append({"range": f"C{index}", "sourceRange": lov_ranges[item["WorkbookKey"]]})
        payload["sheets"].insert(payload["sheets"].index(properties) + 1, settings_sheet)
    payload["sheets"].append(references)
    if profile_type == "PERSON":
        choices = context["subscriber_choices"]
        require(len(choices) <= 9994, "The subscriber catalog exceeds the supported intake size.")
        subscribers = sheets["Subscribers"]
        count = max(20, len(choices))
        subscribers.update(rows=[["Subscriber selection"],
            ["Choose one option per amber row. None in A5 declines assignments; blank means a pending choice. See Choices for all available options."], [],
            ["Include subscriber"]] + [[""] for _ in range(count)], inputRanges=[f"A5:A{count + 4}"],
            listValidations=[{"range": f"A5:A{count + 4}", "sourceRange": f"'Choices'!$A$5:$A${len(choices) + 5}"}])
        payload["sheets"].append({"title": "Choices", "rows": [["Available subscribers"],
            ["Reference only. Select labels on Subscribers; only chosen codes enter the request. This catalog is not an assignment."], [],
            ["Choice", "Fusion code", "Source ID", "Content type ID"], ["None", "", "", ""],
            *[[item["label"], item["code"], str(item["source_id"]), literal(item["content_type_id"])] for item in choices]],
            "widths": [80, 25, 22, 22], "headerRow": 4})
    provenance = sheets["Provenance"]["rows"]
    provenance[4][1] = version
    digest = lambda value: hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    provenance.extend([["Evidence SHA-256", digest(metadata)], ["Resolved context SHA-256", digest(context)],
        ["Environment", metadata["environment"]], ["Metadata acquired at", "Recorded: " + metadata["acquired_at"]]])
    return payload


def dependent_state_formula(country_cell):
    require(re.fullmatch(r"F[1-9][0-9]{0,3}", country_cell), "Dependent State driver must be one bounded local input cell.")
    absolute = f"${country_cell[0]}${country_cell[1:]}"
    return (f'INDIRECT(IFERROR(VLOOKUP(IF({absolute}="",FDOS_STATE_BASE_COUNTRY,{absolute}),'
            'FDOS_STATE_COUNTRY_MAP,2,FALSE),"FDOS_STATE_EMPTY"))')


def add_dependent_state_sources(payload, context):
    dependency = context["state_dependency"]
    countries = context["lov_bindings"][dependency["country_key"]]["choices"]
    grouped = {code: [] for code in dependency["available_countries"]}
    for choice in dependency["choices"]:
        grouped[choice["country_code"]].append(choice)
    country_ranges, sheets = {}, []
    current = None
    for code, choices in sorted(grouped.items()):
        if not choices:
            continue
        require(len(choices) <= 9995, "One country's complete State list exceeds the supported worksheet size; do not truncate it.")
        if current is None or len(current["rows"]) + len(choices) > 9999:
            title = "State Choices" if not sheets else f"State Choices {len(sheets) + 1}"
            current = {"title": title, "rows": [["Saved State choices"],
                ["Reference only. State dropdowns use these saved country lists; Excel makes no network requests."], [],
                ["State choice", "Native value", "Country"]], "widths": [65, 55, 15], "headerRow": 4}
            sheets.append(current)
        start = len(current["rows"]) + 1
        current["rows"].extend([[choice["label"], choice["code"], code] for choice in choices])
        country_ranges[code] = f"'{current['title']}'!$A${start}:$A${len(current['rows'])}"
    original = next((choice["label"] for choice in countries if choice["code"] == dependency["country_default"]), "")
    mapping = {"title": "State Map", "rows": [["Country and State availability"],
        ["Reference only. A blank Country retains its original setting. Change Country, then choose State again."], [],
        ["Country choice", "State list", "Availability", "Original Country", "Empty option"]],
        "widths": [65, 30, 28, 60, 15], "headerRow": 4}
    for index, choice in enumerate(countries):
        code = choice["code"]
        loaded = code in grouped
        mapping["rows"].append([choice["label"], f"FDOS_STATE_{code}" if grouped.get(code) else "FDOS_STATE_EMPTY",
            "Available" if grouped.get(code) else "No State choices" if loaded else "Not loaded",
            original if index == 0 else "", ""])
    require(len(mapping["rows"]) <= 9999, "Country map exceeds the supported worksheet size.")
    payload["sheets"].extend([mapping, *sheets])
    require(len(payload["sheets"]) <= 64, "State snapshots exceed the supported worksheet count.")
    payload["stateDropdown"] = {"countryRanges": country_ranges,
        "mapRange": f"'State Map'!$A$5:$B${len(mapping['rows'])}",
        "baselineRange": "'State Map'!$D$5:$D$5", "emptyRange": "'State Map'!$E$5:$E$5"}


def expected_state_names(payload):
    source = payload["stateDropdown"]
    return {"FDOS_STATE_COUNTRY_MAP": source["mapRange"], "FDOS_STATE_BASE_COUNTRY": source["baselineRange"],
        "FDOS_STATE_EMPTY": source["emptyRange"], **{f"FDOS_STATE_{code}": address for code, address in source["countryRanges"].items()}}


def validate_workbook_dropdown_xml(workbook, payload):
    """Bind saved dropdown formulas to generated rules, never formulas from input."""
    dependent = "stateDropdown" in payload
    ns = {"m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
    ns.update(x14="http://schemas.microsoft.com/office/spreadsheetml/2009/9/main",
              xm="http://schemas.microsoft.com/office/excel/2006/main")
    def canonical_formula(value):
        value = (value or "").removeprefix("=")
        # Excel removes optional quotes around simple sheet names on save.
        match = re.fullmatch(r"(?:'((?:[^']|'')+)'|([A-Za-z_][A-Za-z0-9_.]*))!(\$[A-T]\$[1-9][0-9]{0,3}:\$[A-T]\$[1-9][0-9]{0,3})", value)
        if match:
            title = match[1] if match[1] is not None else match[2]
            return f"'{title}'!{match[3]}"
        return value
    with zipfile.ZipFile(workbook) as archive:
        root = ET.fromstring(archive.read("xl/workbook.xml"))
        actual_names = {}
        for node in root.findall("m:definedNames/m:definedName", ns):
            require(set(node.attrib) == {"name"} and node.get("name") not in actual_names,
                    "Workbook contains an unsupported or duplicate defined name.")
            actual_names[node.get("name")] = canonical_formula(node.text)
        expected_names = expected_state_names(payload) if dependent else {}
        require(actual_names == expected_names, "The workbook named ranges changed; restore the matching workbook.")
        rels = ET.fromstring(archive.read("xl/_rels/workbook.xml.rels"))
        targets = {node.get("Id"): node.get("Target") for node in rels}
        by_title = {}
        for node in root.findall("m:sheets/m:sheet", ns):
            target = targets[node.get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")]
            require(isinstance(target, str) and ".." not in target and ":" not in target, "Unsupported worksheet target.")
            by_title[node.get("name")] = target.lstrip("/") if target.startswith("/") else "xl/" + target
        require(set(by_title) == {sheet["title"] for sheet in payload["sheets"]}
                and {name for name in archive.namelist() if name.startswith("xl/worksheets/") and name.endswith(".xml")}
                == set(by_title.values()), "Workbook contains an unbound worksheet.")
        def cells(address):
            for segment in (address or "").split():
                match = re.fullmatch(r"\$?([A-T])\$?([1-9][0-9]{0,3})(?::\$?([A-T])\$?([1-9][0-9]{0,3}))?", segment)
                require(match is not None, "Workbook dropdown addresses changed.")
                left, top, right, bottom = match.groups()
                right, bottom = right or left, bottom or top
                require(ord(left) <= ord(right) and int(top) <= int(bottom), "Reversed dropdown address.")
                for row in range(int(top), int(bottom) + 1):
                    for col in range(ord(left), ord(right) + 1):
                        yield f"{chr(col)}{row}"
        for sheet in payload["sheets"]:
            expected = {}
            for rule in sheet.get("listValidations", []):
                formula = (dependent_state_formula(rule["dependentState"]["countryCell"]) if "dependentState" in rule else
                           rule["sourceRange"] if "sourceRange" in rule else '"' + ",".join(rule["values"]) + '"')
                for address in cells(rule["range"]):
                    require(address not in expected, "Overlapping generated dropdown rules.")
                    expected[address] = formula
            actual = {}
            sheet_root = ET.fromstring(archive.read(by_title[sheet["title"]]))
            nodes = sheet_root.findall("m:dataValidations/m:dataValidation", ns)
            nodes.extend(sheet_root.findall("m:extLst/m:ext/x14:dataValidations/x14:dataValidation", ns))
            for node in nodes:
                extended = node.tag == f"{{{ns['x14']}}}dataValidation"
                formula = node.find("x14:formula1/xm:f" if extended else "m:formula1", ns)
                target = node.find("xm:sqref", ns) if extended else None
                sqref = target.text if target is not None else node.get("sqref")
                require(node.get("type") == "list" and sqref and formula is not None
                        and node.find("x14:formula2" if extended else "m:formula2", ns) is None,
                        "Workbook dropdown rules changed.")
                for address in cells(sqref):
                    require(address not in actual, "Overlapping workbook dropdown rules.")
                    actual[address] = canonical_formula(formula.text)
            # Ordinary workbooks may have missing dropdowns (for example after
            # a values-only edit); input values are checked independently below.
            # Every present rule must still match its generated target/source.
            # Dependent State workbooks require the complete generated map.
            require((actual == expected if dependent else
                     all(expected.get(address) == formula for address, formula in actual.items())),
                    "The workbook dropdown rules changed; restore the matching workbook.")


def normalize_metadata_sheets(sheets, source_zip, profile_type, metadata, version=POPULATED_VERSION):
    """Check populated references and translate only user choices to the v1 reader."""
    require(metadata is not None, "Return the independent metadata JSON used to create this populated workbook; workbook reference cells alone are not evidence.")
    expected = create_payload(source_zip, profile_type, metadata, populated_version=version)
    context = metadata_context(metadata, profile_type)
    visible_properties, companions, _positions = property_layout(context, version)
    require(set(sheets) == {sheet["title"] for sheet in expected["sheets"]}, "Please restore the original populated workbook sheets.")
    legacy = {sheet["title"]: sheet["rows"] for sheet in create_payload(source_zip, profile_type)["sheets"]}
    questions = []
    for template in expected["sheets"]:
        title = template["title"]
        actual = [list(row) for row in sheets[title]]
        baseline = [list(row) for row in template["rows"]]
        if title in {"Section", "Properties", "Subscribers", "Catalog Settings"}:
            # Only known input positions may differ; extra rows/columns cannot
            # smuggle mappings or selections around the source-bound contract.
            editable = set()
            for address in template.get("inputRanges", []):
                match = re.fullmatch(r"([A-T])([0-9]+)(?::([A-T])([0-9]+))?", address)
                require(match is not None, "Unsupported workbook input range.")
                start_col, start_row, end_col, end_row = match.groups()
                editable.update((row - 1, col - 65) for row in range(int(start_row), int(end_row or start_row) + 1)
                                for col in range(ord(start_col), ord(end_col or start_col) + 1))
            # Metadata-derived anchors may be shown but never changed in place.
            if title == "Section":
                for index, (key, *_rest) in enumerate(fields(profile_type), 5):
                    if key in {"template_name", "person_section_context", "section_context"}:
                        editable.discard((index - 1, 1))
            for rows in (actual, baseline):
                for row, col in editable:
                    if row < len(rows) and col < len(rows[row]):
                        rows[row][col] = ""
            require(rectangular(actual) == rectangular(baseline),
                    f"Please restore the reference labels, row order and resolved values on {title}; only amber input values may change. Regenerate the workbook to change its template or parent.")
        elif title == "Translations":
            require(rectangular(actual[:4]) == rectangular(baseline[:4]) and all(len(row) <= 4 for row in actual[4:]),
                    "Please restore the Translations headings and columns.")
        else:
            require(rectangular(actual) == rectangular(baseline), f"The read-only {title} reference or provenance changed. Please restore the original and its matching evidence.")
    legacy["Section"] = sheets["Section"]
    legacy["Translations"] = sheets["Translations"]
    property_rows, field_type_overrides, inline_catalog_overrides = [], [], []
    expected_properties = next(sheet["rows"] for sheet in expected["sheets"] if sheet["title"] == "Properties")
    state_questions, refresh_requests, state_override = inspect_state_defaults(context, sheets["Properties"], expected_properties,
                                                                              properties=visible_properties)
    questions.extend(state_questions)
    for index, item in enumerate(visible_properties, 5):
        actual = sheets["Properties"][index - 1]
        baseline = expected_properties[index - 1]
        binding = context.get("lov_bindings", {}).get(item["WorkbookKey"])
        display_binding = context.get("display_bindings", {}).get(item["WorkbookKey"])
        field_type = context.get("field_type_bindings", {}).get(item["WorkbookKey"])
        selected_type = item["InputFieldTypeCode"]
        if field_type:
            value = literal(actual[1]).strip() if len(actual) > 1 else ""
            lookup = {choice["label"]: choice["code"] for choice in field_type["choices"]}
            if value and value not in lookup:
                questions.append({"field": "property_overrides", "label": item["WorkbookLabel"],
                    "cell": f"Properties!B{index}",
                    "question": f"For {item['WorkbookLabel']}, choose the returned Field Type from the dropdown, or leave blank to retain VALUESET."})
            elif value and lookup[value] != item["InputFieldTypeCode"]:
                selected_type = lookup[value]
                field_type_overrides.append({"field_name": item["FieldName"], "column_name": item["ColumnName"],
                                             "field_type": lookup[value]})
        setting = catalog_control_binding(context.get("setting_bindings", {}).get(item["WorkbookKey"]), version)
        if inline_catalog_setting(setting, version):
            value = literal(actual[6]).strip() if len(actual) > 6 else ""
            lookup = {choice["label"]: choice["code"] for choice in setting["choices"]}
            if value and value not in lookup:
                questions.append({"field": "property_overrides", "label": item["WorkbookLabel"],
                    "cell": f"Properties!G{index}",
                    "question": f"For {item['WorkbookLabel']}, select Value Set Name from its dropdown, or clear it to retain the source assignment."})
            elif value:
                if inline_item_catalog(setting, version) and selected_type == "TEXT":
                    # An untouched prefill is a proposal or the source setting,
                    # not a simultaneous catalog assignment in Text mode.
                    if value != literal(baseline[6]).strip():
                        questions.append({"field": "property_overrides", "label": item["WorkbookLabel"],
                            "cell": f"Properties!G{index}",
                            "question": f"For {item['WorkbookLabel']}, Text and a changed Value Set Name conflict. Clear Value Set Name or choose Item Value Set."})
                elif lookup[value] != setting["baseline"]:
                    # A sole-choice proposal differs from the source even when
                    # the user leaves the generated cell unchanged.
                    inline_catalog_overrides.append({"field_name": item["FieldName"], "column_name": item["ColumnName"],
                                                     setting["request_key"]: lookup[value]})
        overrides = [item["FieldName"], item["ColumnName"], "", "", "", ""]
        for column in range(2, 6):
            value = literal(actual[column]).strip() if column < len(actual) else ""
            if value and value != literal(baseline[column]).strip():
                if column == 5 and item["WorkbookKey"] == context.get("state_dependency", {}).get("state_key"):
                    if state_override is not None:
                        overrides[column] = state_override
                    continue
                if column == 2 and display_binding:
                    lookup = {choice["label"]: choice["code"] for choice in display_binding["choices"]}
                    if value not in lookup:
                        questions.append({"field": "property_overrides", "label": item["WorkbookLabel"],
                            "cell": f"Properties!C{index}",
                            "question": f"For {item['WorkbookLabel']}, choose the available restricted display option from its dropdown, or leave the cell blank to retain the template setting."})
                    else:
                        overrides[column] = DISPLAY_LABELS[lookup[value]]
                    continue
                if column == 5 and binding:
                    lookup = {choice["label"]: choice["code"] for choice in binding["choices"]}
                    if value not in lookup:
                        questions.append({"field": "property_overrides", "label": item["WorkbookLabel"],
                            "cell": f"Properties!F{index}",
                            "question": f"For {item['WorkbookLabel']}, choose an exact label from the dropdown backed by LOV Choices, or leave the cell blank to retain the template setting."})
                    else:
                        overrides[column] = lookup[value]
                    continue
                if column == 5 and "lov_catalogs" in metadata and item["InputFieldTypeCode"] in {"LOV", "LOOKUP", "VALUESET"}:
                    questions.append({"field": "property_overrides", "label": item["WorkbookLabel"],
                        "cell": f"Properties!F{index}",
                        "question": f"The choices and native value mapping for {item['WorkbookLabel']} are unresolved. Preserve this answer for review; retrieve and verify its scoped catalog before applying a new default."})
                    continue
                choices = list(DISPLAY_LABELS.values()) if column == 2 else ["Yes", "No"] if column == 3 else None
                if choices and value not in choices:
                    questions.append({"field": "property_overrides", "label": item["WorkbookLabel"],
                        "cell": f"Properties!{chr(65 + column)}{index}",
                        "question": f"For {item['WorkbookLabel']}, please choose {', '.join(choices)}, or leave the cell blank to keep the template setting."})
                else:
                    overrides[column] = value
        if any(overrides[2:]):
            property_rows.append(overrides)
        if overrides[2]:
            for companion in companions.get(item["WorkbookKey"], []):
                # Mirror an explicit logical display edit only when both native
                # fields originally shared a visible placement. Hidden stays hidden.
                if companion["DisplayFlag"] in {"S", "D", "B"} and companion["DisplayFlag"] == item["DisplayFlag"]:
                    require(companion["WorkbookOverrideSafe"], "The companion display override has an ambiguous native identity.")
                    property_rows.append([companion["FieldName"], companion["ColumnName"], overrides[2], "", "", ""])
    legacy["Properties"] = legacy["Properties"][:4] + property_rows
    setting_overrides = field_type_overrides + inline_catalog_overrides
    separate_settings = {key: binding for key, binding in context.get("setting_bindings", {}).items()
                         if not inline_catalog_setting(binding, version)}
    if separate_settings:
        expected_settings = next(sheet["rows"] for sheet in expected["sheets"] if sheet["title"] == "Catalog Settings")
        index = 5
        for item in context["properties"]:
            binding = separate_settings.get(item["WorkbookKey"])
            if binding:
                actual = sheets["Catalog Settings"][index - 1]
                value = literal(actual[2]).strip() if len(actual) > 2 else ""
                if value and value != literal(expected_settings[index - 1][2]).strip():
                    lookup = {choice["label"]: choice["code"] for choice in binding["choices"]}
                    if value not in lookup:
                        questions.append({"field": "property_overrides", "label": item["WorkbookLabel"],
                            "cell": f"Catalog Settings!C{index}",
                            "question": f"For {item['WorkbookLabel']}, choose an exact {binding['setting_label'].lower()} label from its dropdown; a name or identifier typed separately cannot establish the assignment."})
                    else:
                        setting_overrides.append({"field_name": item["FieldName"], "column_name": item["ColumnName"],
                                                  binding["request_key"]: lookup[value]})
                index += 1
    if profile_type == "PERSON":
        lookup = {item["label"]: item["code"] for item in context["subscriber_choices"]}
        lookup["None"] = "None"
        selected, seen = [], set()
        for index, row in enumerate(sheets["Subscribers"][4:], 5):
            label = literal(row[0]).strip() if row else ""
            if label and (label not in lookup or label in seen):
                questions.append({"field": "subscribers", "label": "Subscriber choice", "cell": f"Subscribers!A{index}",
                    "question": f"Please choose one available subscriber from the dropdown in Subscribers!A{index}, without repeating a choice. Use only None in A5 to decline all assignments."})
            selected.append([lookup.get(label, "")])
            seen.add(label)
        legacy["Subscribers"] = legacy["Subscribers"][:4] + selected
    return legacy, questions, setting_overrides, refresh_requests


def inspect_state_defaults(context, actual_rows, baseline_rows, *, properties=None):
    """Validate effective Country/State even when State was blank or unchanged.

    Blank retains the original default. A changed Country cannot reinterpret a
    retained State under a different country; users must choose a scoped label.
    """
    dependency = context.get("state_dependency")
    if dependency is None:
        return [], [], None
    positions = {item["WorkbookKey"]: (index, item) for index, item in
                 enumerate(context["properties"] if properties is None else properties, 5)}
    country_index, country_item = positions[dependency["country_key"]]
    state_index, state_item = positions[dependency["state_key"]]
    cell = f"Properties!F{state_index}"
    def value_at(rows, index):
        row = rows[index - 1]
        return literal(row[5]).strip() if len(row) > 5 else ""
    country_value = value_at(actual_rows, country_index)
    country_changed = bool(country_value) and country_value != value_at(baseline_rows, country_index)
    effective_country = dependency["country_default"]
    if country_changed:
        country_binding = context.get("lov_bindings", {}).get(dependency["country_key"], {})
        effective_country = next((choice["code"] for choice in country_binding.get("choices", [])
                                  if choice["label"] == country_value), "")
    state_value = value_at(actual_rows, state_index)
    state_changed = bool(state_value) and state_value != value_at(baseline_rows, state_index)
    questions, refresh = [], []
    def ask(message):
        questions.append({"field": "property_overrides", "label": state_item["WorkbookLabel"], "cell": cell, "question": message})
    if not effective_country or not re.fullmatch(r"[A-Z0-9]{2}", effective_country):
        if state_value or dependency["state_default"]:
            ask(f"Select a Country in Properties!F{country_index} before choosing a State. Your existing answers are preserved.")
        return questions, refresh, None
    if effective_country not in dependency["available_countries"]:
        refresh.append({"catalog": "states", "country_code": effective_country, "field_name": state_item["FieldName"],
            "column_name": state_item["ColumnName"], "cell": cell})
        return questions, refresh, None
    if state_changed:
        choice = next((choice for choice in dependency["choices"] if choice["label"] == state_value), None)
        if choice is None:
            ask("Choose an exact State label from the saved choices for the selected Country; a separately typed value cannot establish the mapping.")
            return questions, refresh, None
        state_scalar, state_country = choice["code"], choice["country_code"]
    else:
        state_scalar, state_country = dependency["state_default"], dependency["country_default"]
    if not state_scalar:
        return questions, refresh, None
    if state_country != effective_country:
        ask("Country changed or the selected State belongs to another country. Choose a State for the current Country; blank retains the original State and cannot clear or reinterpret it.")
        return questions, refresh, None
    if not any(choice["country_code"] == effective_country and choice["code"] == state_scalar for choice in dependency["choices"]):
        ask("The retained State is absent from the complete snapshot for the current Country. Choose a supported State before continuing.")
        return questions, refresh, None
    if state_changed and len(state_scalar) > 30:
        ask("The selected State value exceeds the native 30-character DefaultValue limit. Resolve its supported native value before continuing; the value has not been truncated.")
        return questions, refresh, None
    return questions, refresh, state_scalar if state_changed else None


def safe_workbook(path, *, allow_validation_formulas=False):
    """Check the archive and XML before decoding the Profile intake cell matrix."""
    require(path.suffix.lower() == ".xlsx", "Please return an .xlsx workbook without macros.")
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        require(len(names) == len(set(names)), "Workbook contains duplicate archive members.")
        require(len(names) <= 256 and sum(info.file_size for info in archive.infolist()) <= 20_000_000,
                "Workbook exceeds the supported local size limit.")
        parts = {}
        for name in names:
            pure = PurePosixPath(name)
            require(not pure.is_absolute() and ".." not in pure.parts and "\\" not in name,
                    "Workbook contains an unsafe archive member.")
            lower = name.lower()
            require(not any(part in lower for part in ("vbaproject", "externallinks/", "embeddings/", "connections.xml", "querytables/")),
                    "Please remove macros, external data connections or embedded objects from the workbook.")
            if lower.endswith((".xml", ".rels")):
                content = archive.read(name)
                require(b"<!DOCTYPE" not in content.upper() and b"<!ENTITY" not in content.upper(), "Unsafe workbook XML.")
                root = ET.fromstring(content)
                parts[name] = root
                parents = {child: parent for parent in root.iter() for child in parent}
                seen_cells, seen_rows = set(), set()
                for node in root.iter():
                    tag = node.tag.rsplit("}", 1)[-1]
                    if tag == "f":
                        parent = parents.get(node)
                        grandparent = parents.get(parent)
                        container = parents.get(grandparent)
                        extension = parents.get(container)
                        extensions = parents.get(extension)
                        x14 = "http://schemas.microsoft.com/office/spreadsheetml/2009/9/main"
                        xm = "http://schemas.microsoft.com/office/excel/2006/main"
                        main = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
                        require(allow_validation_formulas and lower.startswith("xl/worksheets/")
                                and root.tag == f"{{{main}}}worksheet"
                                and node.tag == f"{{{xm}}}f" and parent is not None and parent.tag == f"{{{x14}}}formula1"
                                and grandparent is not None and grandparent.tag == f"{{{x14}}}dataValidation"
                                and grandparent.get("type") == "list" and list(parent) == [node] and not node.attrib and not list(node)
                                and sorted(child.tag for child in grandparent) == sorted([f"{{{x14}}}formula1", f"{{{xm}}}sqref"])
                                and container is not None and container.tag == f"{{{x14}}}dataValidations"
                                and extension is not None and extension.tag == f"{{{main}}}ext"
                                and extension.get("uri") == "{CCE6A557-97BC-4b89-ADB6-D9C93CAAB3DF}"
                                and extensions is not None and extensions.tag == f"{{{main}}}extLst"
                                and parents.get(extensions) is root,
                                "Please replace formulas with plain values before returning the workbook.")
                    if tag == "Relationship":
                        target = node.get("Target", "")
                        require(node.get("TargetMode") != "External" and ":" not in target and ".." not in PurePosixPath(target).parts,
                                "Please remove external or unsafe workbook relationships.")
                    if tag == "sheet":
                        require(node.get("state", "visible") == "visible", "Please keep intake worksheets visible.")
                    if tag == "row":
                        require(re.fullmatch(r"[1-9][0-9]{0,3}", node.get("r", "")) is not None,
                                "Workbook row index exceeds the supported intake limit.")
                        require(node.get("r") not in seen_rows, "Workbook contains an ambiguous duplicate row.")
                        seen_rows.add(node.get("r"))
                    if tag == "c":
                        require(re.fullmatch(r"[A-T][1-9][0-9]{0,3}", node.get("r", "")) is not None,
                                "Workbook cell is outside the supported intake area.")
                        require(node.get("r") not in seen_cells, "Workbook contains an ambiguous duplicate cell.")
                        seen_cells.add(node.get("r"))
        try:
            return read_profile_section_rows(parts)
        except ProfileWorkbookError as error:
            raise builder.PreparationError("Unable to read workbook values. Please correct unsupported cell types or dates and return the .xlsx again.") from error


def rectangular(rows):
    result = []
    for row in rows:
        cells = [literal(value) for value in row]
        while cells and cells[-1] == "":
            cells.pop()
        result.append(cells)
    while result and not result[-1]:
        result.pop()
    return result


def question(key, label, cell, hint):
    return {"field": key, "label": label, "cell": cell,
            "question": f"Please provide {label.lower()} in {cell}, or tell me here so I can continue. {hint}"}


def inspect_workbook(workbook: Path, source_zip: Path, metadata: dict | None = None) -> dict:
    # Excel rewrites ordinary cross-sheet lists as x14 formula1/xm:f too.
    # Permit only their inert XML shape here, then bind every dropdown to the
    # independently regenerated payload before interpreting workbook answers.
    sheets = safe_workbook(workbook, allow_validation_formulas=metadata is not None)
    provenance = sheets.get("Provenance", [])
    require(len(provenance) >= 7 and len(provenance[6]) >= 2, "Please use a generated section workbook with intact provenance.")
    version = provenance[4][1] if len(provenance[4]) > 1 else ""
    require(version in {"1", *POPULATED_VERSIONS}, "Unsupported workbook version. Please use a generated section workbook.")
    if metadata is not None:
        validate_workbook_dropdown_xml(workbook, create_payload(source_zip, provenance[6][1],
            metadata if version in POPULATED_VERSIONS else None, populated_version=version))
    if version in POPULATED_VERSIONS:
        sheets, questions, setting_overrides, refresh_requests = normalize_metadata_sheets(sheets, source_zip, provenance[6][1], metadata, version)
        context = metadata_context(metadata, provenance[6][1])
        result = inspect_sheets(sheets, workbook, source_zip)
        result.update(workbook_version=version, metadata_bound=True, metadata_freshness_verified=False)
        result.update(lov_status(context))
        type_selections = [dict(item) for item in setting_overrides if "field_type" in item]
        if type_selections:
            result["property_type_selections"] = type_selections
        type_resolution = None
        if "request" in result:
            result["request"].update(content_type_id=int(context["template"]["ContentTypeId"]),
                                     content_type_context_name=context["content_type_context_name"])
            if context["parent"]:
                result["request"]["person_section_id"] = int(context["parent"]["SectionId"])
            if setting_overrides:
                combined = result["request"].setdefault("property_overrides", [])
                for setting in setting_overrides:
                    match = next((entry for entry in combined if entry["field_name"] == setting["field_name"]
                                  and entry.get("column_name") == setting["column_name"]), None)
                    if match is None:
                        combined.append(setting)
                    else:
                        match.update(setting)
            if result["request"].get("property_overrides"):
                try:
                    result["request"] = builder.validate_request(result["request"])
                    builder.select_properties(context["properties"], result["request"])
                except builder.PreparationError as error:
                    if type_selections and error.failure_class == "catalog_or_metadata_mismatch":
                        type_resolution = {"field": "property_overrides", "owner": "assistant", "status": "unresolved",
                            "failure_class": error.failure_class, "action": str(error),
                            "selected_field_types": type_selections}
                        result["resolution_tasks"].append(type_resolution)
                        result.pop("request", None)
                    else:
                        affected = next((item["WorkbookLabel"] for item in context["properties"]
                                         if item["FieldName"] in str(error)), "the changed field")
                        questions.append({"field": "property_overrides", "label": affected, "cell": "Properties",
                            "question": f"Please review the selected settings for {affected}: {error}",
                            "validation_detail": str(error)})
        pending_subscribers = [task for task in result["resolution_tasks"] if task["field"] == "subscribers"]
        if pending_subscribers:
            result["resolution_tasks"] = [task for task in result["resolution_tasks"] if task["field"] != "subscribers"]
            questions.append({"field": "subscribers", "label": "Subscriber choices", "cell": "Subscribers!A5",
                "question": ("Which subscribers would you like to include? The available choices are listed on Choices; "
                    "select one per row on Subscribers, or choose only None in A5 for no assignments."
                    if context["subscriber_choices"] else
                    "The complete catalog has no eligible subscribers for this section. Would you like to continue without assignments? Choose None in Subscribers!A5 to confirm.")})
        if questions:
            result.pop("request", None)
            result.update(status="needs_input", questions=questions + result["questions"],
                next_action="Ask for the indicated dropdown correction; preserve the other answers.")
        if refresh_requests:
            result.pop("request", None)
            result["catalog_refresh_requests"] = refresh_requests
            result["resolution_tasks"].extend({"field": "property_overrides", "cell": item["cell"], "owner": "assistant", "status": "unresolved",
                "action": "Retrieve the complete State catalog for the selected country through the declared GET workflow, then regenerate the snapshot while preserving all user answers."}
                for item in refresh_requests)
            result.update(status="needs_input" if result["questions"] else "needs_resolution",
                next_action="Refresh the indicated State catalog and regenerate the workbook snapshot while preserving the selected Country and all other answers.")
        if type_resolution and not result["questions"]:
            result.update(status="needs_resolution",
                next_action="Preserve the selected Text field type and resolve its native backing-field mapping before packaging.")
        return result
    require(metadata is None, "This is a generic version-1 workbook, not a metadata-bound intake. Regenerate a populated workbook instead of attaching new evidence to its old rows.")
    return inspect_sheets(sheets, workbook, source_zip)


def inspect_sheets(sheets, workbook, source_zip):
    provenance = sheets["Provenance"]
    profile_type = provenance[6][1]
    expected = create_payload(source_zip, profile_type)
    section_fields = fields(profile_type)
    legacy_model = profile_type != "PERSON" and "Subscribers" in sheets
    if legacy_model:
        # Older model workbooks incorrectly offered subscribers. Preserve their
        # exact layout/provenance checks, but never accept unsupported settings.
        expected["sheets"].append(table_payload("Subscribers"))
    require(set(sheets) == {sheet["title"] for sheet in expected["sheets"]}, "Workbook sheets were added, removed or renamed. Please use the original layout.")
    for template in expected["sheets"]:
        title = template["title"]
        actual = [list(row) for row in sheets[title]]
        baseline = [list(row) for row in template["rows"]]
        if title == "Section":
            # Accept the unchanged older version-1 layout without the new
            # optional final row. Do not relax any other labels or provenance.
            if profile_type == "PERSON" and len(actual) == len(baseline) - 1:
                baseline.pop()
                section_fields = section_fields[:-1]
            elif legacy_model and len(actual) == len(baseline) + 1:
                _key, label, requirement, hint = SUBSCRIBER_SYNC_FIELD
                baseline.append([label, "", requirement, hint])
                section_fields = (*section_fields, SUBSCRIBER_SYNC_FIELD)
            require(len(actual) <= len(baseline), "Please enter additional requirements in chat, not extra Section rows.")
            for row in actual[4:]:
                if len(row) > 1:
                    row[1] = ""
            for row in baseline[4:]:
                row[1] = ""
        elif title in TABLES:
            # Previously downloaded version-1 workbooks remain readable, but an
            # unanswered blank now always means a pending choice, never None.
            if title == "Subscribers" and len(actual) > 1 and actual[1] == [LEGACY_SUBSCRIBERS_HINT]:
                actual[1] = baseline[1]
            require(rectangular(actual[:4]) == rectangular(baseline[:4]), f"Please restore the {title} headings and instructions.")
            require(all(len(row) <= len(TABLES[title][0]) for row in actual[4:]), f"Unexpected extra column in {title}.")
            continue
        require(rectangular(actual) == rectangular(baseline), f"The read-only {title} labels, native columns or source provenance changed. Please restore the original.")

    questions, resolutions, defaults, business = [], [], [], {}
    request = {"target_profile_type_code": profile_type,
               "target_profile_type_id": next(key for key, value in builder.PROFILE_TYPES.items() if value == profile_type)}
    for index, (key, label, requirement, hint) in enumerate(section_fields, 5):
        row = sheets["Section"][index - 1]
        value = row[1].strip() if len(row) > 1 else ""
        require(not builder.SECRET_TEXT.search(value), "Remove authentication or cookie material from the workbook.")
        if key == "section_context":
            require(value == "", "Section context is generated internally for new creation. "
                    "Clear the supplied context or regenerate an older workbook; migration/update "
                    "must use the native-archive workflow.")
            continue
        if value == "" and (key in REQUIRED or key == "person_section_context"):
            if key in RESOLUTIONS:
                resolutions.append({"field": key, "cell": f"Section!B{index}", "action": RESOLUTIONS[key],
                                    "owner": "assistant", "status": "unresolved"})
            else:
                questions.append(question(key, label, f"Section!B{index}", hint))
        if key in BUSINESS_FIELDS:
            if value:
                business[key] = value
            continue
        if key == "subscriber_sync":
            if value != "" and profile_type != "PERSON":
                questions.append({"field": key, "label": label, "cell": f"Section!B{index}",
                    "question": f"{profile_type.title()} is a model profile and does not support subscribers or subscriber synchronization. "
                                f"Please clear Section!B{index}; even No is not an applicable model setting."})
            elif value != "":
                try:
                    request[key] = builder._boolean(value, key)
                except builder.PreparationError:
                    questions.append({"field": key, "label": label, "cell": f"Section!B{index}",
                        "question": f"Please choose Yes or No in Section!B{index}, or leave it blank to keep synchronization unset. "
                                    "You can also tell me your choice here."})
            continue
        if key in DEFAULTS and (value == "" or value == literal(DEFAULTS[key])):
            defaults.append({"field": key, "value": DEFAULTS[key], "source": DEFAULT_SOURCE,
                             "review_status": "proposed", "applied_to_blank": value == ""})
            if value == "":
                value = DEFAULTS[key]
        if value != "":
            request[key] = value

    mappings = {
        "Properties": ("property_overrides", ("field_name", "column_name", "display", "required", "custom_label", "default_value")),
        "Translations": ("translations", ("language", "source_language", "name", "description")),
    }
    for title, (request_key, keys) in mappings.items():
        entries = []
        for index, row in enumerate(sheets[title][4:], 5):
            if not any(value.strip() for value in row):
                continue
            values = {key: row[col].strip() for col, key in enumerate(keys) if col < len(row) and row[col].strip()}
            if keys[0] not in values:
                questions.append(question(keys[0], TABLES[title][0][0], f"{title}!A{index}", "Choose a supported value; I can help resolve it."))
            require(not builder.SECRET_TEXT.search(json.dumps(values)), "Remove authentication or cookie material from the workbook.")
            entries.append(values)
        if entries:
            request[request_key] = entries
    subscriber_entries = [(index, row[0].strip()) for index, row in enumerate(sheets.get("Subscribers", [])[4:], 5)
                          if row and row[0].strip()]
    subscribers = [value for _index, value in subscriber_entries]
    require(not builder.SECRET_TEXT.search(json.dumps(subscribers)), "Remove authentication or cookie material from the workbook.")
    if profile_type != "PERSON":
        if not subscribers or (len(subscriber_entries) == 1 and subscriber_entries[0][0] == 5
                               and subscribers[0].casefold() == "none"):
            request["subscribers"] = []
        else:
            questions.append({"field": "subscribers", "label": "Subscriber choices", "cell": "Subscribers!A5",
                "question": f"{profile_type.title()} is a model profile and does not support subscribers. "
                            "Please clear the legacy Subscribers sheet; no subscriber selection or lookup is needed."})
    elif any(value.casefold() == "none" for value in subscribers):
        if len(subscriber_entries) == 1 and subscriber_entries[0][0] == 5:
            request["subscribers"] = []
        else:
            questions.append({"field": "subscribers", "label": "Subscriber choices", "cell": "Subscribers!A5",
                "question": "Please keep either your chosen subscriber names or codes, or only None in Subscribers!A5 "
                            "to explicitly choose no assignments. None cannot be combined with other entries."})
    elif subscribers:
        request["subscribers"] = subscribers
    else:
        resolutions.append({"field": "subscribers", "cell": "Subscribers!A5", "owner": "assistant", "status": "unresolved",
            "action": "Retrieve the complete available subscriber catalog through the declared metadata workflow, "
                      "show every available name and code with supported descriptions, and ask which subscribers the user "
                      "would like to include, or whether they want none. Do not invent choices, treat a failed or partial "
                      "catalog read as empty, or interpret this blank as approval for no assignments. Preserve all supplied "
                      "values and any previously approved selection; do not ask for that selection again."})
    if request.get("subscribers") == [] and "subscriber_sync" in request:
        sync_cell = next(f"Section!B{index}" for index, field in enumerate(section_fields, 5)
                         if field[0] == "subscriber_sync")
        questions.append({"field": "subscriber_sync", "label": "Synchronize subscriber fields", "cell": sync_cell,
            "question": "You chose no subscriber assignments, so subscriber synchronization does not apply. "
                        f"Please clear {sync_cell} to leave synchronization unset, or tell me here to clear it."})
    result = {"status": "needs_input" if questions else "needs_resolution" if resolutions else "ready_for_metadata_validation",
              "questions": questions, "resolution_tasks": resolutions,
              "proposed_defaults": defaults, "business_intent": business,
              "business_review_required": True,
              "business_intent_cells": {key: f"Section!B{index}" for index, (key, *_rest) in enumerate(section_fields, 5)
                                        if key in BUSINESS_FIELDS},
              "profile_type": profile_type, "source_sha256": hashlib.sha256(source_zip.read_bytes()).hexdigest(),
              "workbook_sha256": hashlib.sha256(workbook.read_bytes()).hexdigest(),
              "fusion_requests_performed": False, "fusion_writes_performed": False,
              "import_ready": False, "approval_granted": False,
              "next_action": "Ask the listed questions one related group at a time; preserve answers already supplied." if questions else
                  "Resolve the listed technical evidence through the declared workflow; do not ask the user to invent identifiers." if resolutions else
                  "Review intent and defaults, resolve required metadata, record advisory existing-record findings or unknown checks, then run the candidate builder and normal loader approval. Continuing with existing records or removing them is the user's choice."}
    if not questions and not resolutions:
        try:
            result["request"] = builder.validate_request(request)
        except builder.PreparationError as error:
            issue = {"field": "configuration", "question":
                     f"Please correct this value in the workbook or tell me the replacement so I can continue: {error}"}
            for index, (key, label, _requirement, hint) in enumerate(section_fields, 5):
                if re.search(r"\b" + re.escape(key) + r"\b", str(error)):
                    issue = question(key, label, f"Section!B{index}", hint)
                    issue["validation_detail"] = str(error)
                    break
            result.update(status="needs_input", questions=[issue],
                next_action="Ask for the invalid value's correction; do not substitute a default.")
    return result


def write_workbook(payload, output, preview_dir=None):
    request = dict(payload, outputPath=str(output.absolute()))
    if preview_dir is not None:
        request["previewDir"] = str(preview_dir.absolute())
    try:
        workbook_writer.write_payload(request)
    except workbook_writer.WriterError as error:
        raise builder.PreparationError(str(error), error.failure_class) from error


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("create", help="Export a guided empty Excel intake from a native header-only template.")
    create.add_argument("--profile-type", required=True, choices=list(builder.PROFILE_TYPES.values()))
    create.add_argument("--preview-dir", type=Path)
    read = commands.add_parser("read", help="Check a completed workbook and ask for outstanding required values.")
    read.add_argument("--workbook", type=Path, required=True)
    for command in (create, read):
        command.add_argument("--source-template-zip", type=Path, required=True)
        command.add_argument("--metadata-json", type=Path, help="Independent complete template/property/subscriber evidence for populated intake (new workbooks use version 7).")
        command.add_argument("--output", type=Path, required=command is create)
        command.add_argument("--dry-run", action="store_true")
    args = parser.parse_args(argv)
    try:
        metadata = None
        if args.metadata_json:
            require(args.metadata_json.stat().st_size <= 5_000_000, "Metadata evidence exceeds the supported local size limit.")
            metadata = json.loads(args.metadata_json.read_text(encoding="utf-8"))
        if args.output:
            require(not args.output.exists() and not args.output.is_symlink(), "Output already exists. Please choose a new versioned filename.")
            require(args.output.suffix.lower() == (".xlsx" if args.command == "create" else ".json"), "Output must use the expected .xlsx or .json extension.")
        if args.command == "create":
            payload = create_payload(args.source_template_zip, args.profile_type, metadata)
            result = {"status": "planned", "profile_type": args.profile_type, "output": str(args.output),
                      "worksheets": [sheet["title"] for sheet in payload["sheets"]],
                      "workbook_version": POPULATED_VERSION if metadata is not None else VERSION, "metadata_bound": metadata is not None,
                      "fusion_requests_performed": False, "fusion_writes_performed": False}
            if metadata is not None:
                result.update(lov_status(metadata_context(metadata, args.profile_type)))
            if not args.dry_run:
                write_workbook(payload, args.output, args.preview_dir)
                result.update(status="created", sha256=hashlib.sha256(args.output.read_bytes()).hexdigest())
        else:
            result = inspect_workbook(args.workbook, args.source_template_zip, metadata)
            request = result.pop("request", None)
            # Only the explicit request output contains supplied values. CLI diagnostics stay minimal.
            result.pop("business_intent", None)
            if request is not None and args.output and not args.dry_run:
                args.output.parent.mkdir(parents=True, exist_ok=True)
                fd = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                with os.fdopen(fd, "w", encoding="utf-8") as handle:
                    json.dump(request, handle, indent=2)
                    handle.write("\n")
                result["request_output"] = str(args.output)
        print(json.dumps(result, indent=2))
        return 2 if result["status"] in {"needs_input", "needs_resolution"} else 0
    except (builder.PreparationError, metadata_helper.MetadataError, OSError, ValueError, KeyError, zipfile.BadZipFile, ET.ParseError) as error:
        failure_class = getattr(error, "failure_class", "artifact_persistence" if isinstance(error, OSError) else "input_validation")
        print(json.dumps({"status": "blocked", "failure_class": failure_class,
                          "message": str(error) if isinstance(error, (builder.PreparationError, metadata_helper.MetadataError)) else
                              "Unable to read or write this artifact. Check its format, integrity and destination permissions.",
                          "fusion_requests_performed": False, "fusion_writes_performed": False}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
