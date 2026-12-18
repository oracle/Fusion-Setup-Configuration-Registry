#!/usr/bin/env python3
"""Deterministic local FSM checks; no defaults, package rereads, network or submit."""
from __future__ import annotations
from bulk_contract import names, partition, intents

import argparse
import csv
from datetime import date
import hashlib
import io
import json
from pathlib import Path
import stat
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
import zipfile

from create_option_contract import (
    CREATE_DEFAULTS,
    FIXED,
    OPTION_FIELDS,
    MODES,
    TUPLE,
    ROLES,
    choice,
    validate_option,
    validate_copy_actions,
    validate_action_scope,
    classify_project_type,
    defaults as create_option_defaults,
    requested_combined_revenue_conversion_issues,
    qualified_raw_cost_total_exclusion,
)
from financial_references import EvidenceError, fingerprint, check as check_references
from financial_lovs import intent_choice, SelectionNotReady, LovError
from native_ui_defaults import (
    EXCEL_MEMBER, EXCEL_FIELDS, excel_row, deferred_generation_default,
    default_conversion_triplet,
)

TASK = "PJO_MANAGE_FINANCIAL_PLAN_TYPES"
PROFILE_TASK = "PJO_MANAGE_PERIOD_PROFILES"
META = "ASM_SETUP_CSV_METADATA.xml"
PARENT = "PJO_FINANCIAL_PLAN_TYPE.csv"
OPTION = "PJO_PLAN_OPTION_GEN_OPT.csv"
SET = "ORA_PJO_FIN_PLAN_TYPE_SET_ASMT.csv"
TRANSLATION = "PJO_FINANCIAL_PLAN_TYPE_TRANSLATION.csv"
XCC = "ORA_PJO_FIN_PLAN_TYPE_XCC_OPT.csv"
LINK = "PJO_FINANCIAL_PLAN_TYPE.Name"
OPTION_LINK = "PJO_PLAN_OPTION_GEN_OPT.PlannedForCode"
KEYS = {
    PARENT: ("Name",),
    OPTION: (LINK, "PlannedForCode"),
    SET: (LINK, "SetCode"),
    TRANSLATION: (LINK, "Language"),
    "PJO_PLAN_OPTION_RATE_SCH.csv": (LINK, "ShortCode"),
    "PJO_PLAN_OPTION_CUR_SETTING.csv": (LINK, OPTION_LINK, "TxnCurrencyCode"),
    "ORA_PJO_FIN_PLAN_TYPE_EXCEL_OPT.csv": (LINK, OPTION_LINK),
    XCC: (LINK, OPTION_LINK, "ControlBudgetCode"),
}
PARENT_DEFAULTS = dict(
    PlanTypeCode="FINANCIAL_PLAN",
    PlanClassCode="BUDGET",
    PlanOptionCode="COST_ONLY",
    ReportQuantityFromCode="COST",
    **{
        key: "N"
        for key in (
            "PlanInMultiCurrFlag",
            "DefaultFinPlanTypeFlag",
            "DefaultAwdFinPlanTypeFlag",
            "EnableWfFlag",
            "ApprovedCostPlanTypeFlag",
            "ApprovedRevPlanTypeFlag",
            "PrimaryCostForecastFlag",
            "PrimaryRevForecastFlag",
            "AutoSubmitForAppr",
            "AutoApproveFlag",
            "BudgetaryControlsFlag",
        )
    },
)
PARENT_CREATE = set(PARENT_DEFAULTS) | {"Name", "Description", "StartDate", "EndDate"}
OPTION_CREATE = OPTION_FIELDS
CURRENCY = "PJO_PLAN_OPTION_CUR_SETTING.csv"
CURRENCY_FIELDS = {LINK, OPTION_LINK, "TxnCurrencyCode", "TransCurrencyName"}
MAX_BYTES = 32 * 1024 * 1024
CONFIGURED_FLEXFIELD_FIELDS = frozenset(
    {"AttributeCategory"} | {"Attribute" + str(index) for index in range(1, 31)}
)
CONFIGURED_FLEXFIELD_HOLD = "TARGET_QUALIFICATION:CONFIGURED_FLEXFIELD_VALUE_LOADING"
DUPLICATE_OPERATION_HOLD = "TARGET_QUALIFICATION:DUPLICATE_NATIVE_OPERATION"


class ContractError(ValueError):
    """Only code/field locations are disclosed, never business values."""


def require(condition, code):
    if not condition:
        raise ContractError(code)


def require_supported_operation(operation, invalid_code="DECLARE_CREATE_OR_UPDATE"):
    """Recognize an unsupported operation without enabling or rewriting it."""
    require(operation != "duplicate", DUPLICATE_OPERATION_HOLD)
    require(operation in ("create", "update"), invalid_code)


def require_supported_option_columns(row):
    """Distinguish present DFF storage from qualified value-loading support."""
    require(not (set(row) & CONFIGURED_FLEXFIELD_FIELDS), CONFIGURED_FLEXFIELD_HOLD)
    require(set(row) <= OPTION_CREATE, "HELD_OPTION_COLUMN")


def explicit_retention_n_choice(row, intent):
    """Recognize retained business input, never a caller qualification flag."""
    if not isinstance(intent, dict) or not isinstance(intent.get("settings"), list):
        return False
    return any(
        isinstance(setting, dict)
        and setting.get("member") == OPTION
        and setting.get("field") == "RetOverRatesFrmSrcFlag"
        and setting.get("option") == row.get("PlannedForCode")
        and setting.get("value") == row.get("RetOverRatesFrmSrcFlag") == "N"
        and isinstance(setting.get("requested"), str)
        and bool(setting["requested"].strip())
        for setting in intent["settings"]
    )


def qualified_revenue_only_standard_export_lifecycle(parent, options, actions, intent, *, operation):
    """Exact source-qualified valid-token create branch, never a caller waiver.

    Revenue-only reuses the initial COST EO. Separate REVENUE creates a new EO
    and retains its independent qualification hold. No export is read here.
    """
    if (operation != "create" or not isinstance(intent, dict)
            or choice("projectType", intent.get("projectType", "nonsponsored")) != "nonsponsored"
            or actions != {"initializeStandardExportOptions": ["REVENUE"]}
            or len(options) != 1):
        return False
    header = {**PARENT_DEFAULTS, "PlanClassCode": "BUDGET",
              "PlanOptionCode": "REVENUE_ONLY", "ReportQuantityFromCode": "REVENUE",
              "PlanInMultiCurrFlag": "Y"}
    if any(parent.get(field) != value for field, value in header.items()):
        return False
    option = options[0]
    expected = create_option_defaults(parent, "REVENUE", "N")
    if explicit_retention_n_choice(option, intent):
        expected["RetOverRatesFrmSrcFlag"] = "N"
    return (
        all(option.get(field) == value for field, value in expected.items())
        and not any(value for field, value in option.items()
                    if field not in expected and field != LINK)
    )


def qualified_customer_selected_n_profile(parent, options, actions, intent, *, operation):
    """Explicit supported business profile, not an implicit lifecycle waiver.

    Reference resolution remains independent and mandatory after this local
    profile predicate. No customer artifact or comparison export is opened.
    """
    if (operation != "create" or not isinstance(intent, dict)
            or choice("projectType", intent.get("projectType", "nonsponsored")) != "nonsponsored"
            or not isinstance(actions, dict)
            or set(actions) != {"initializeStandardExportOptions", "applyCustomerSelectedNValues"}):
        return False
    cls, mode = parent.get("PlanClassCode"), parent.get("PlanOptionCode")
    if (cls, mode) not in {("FORECAST", "COST_ONLY"), ("BUDGET", "COST_AND_REV_SEP")}:
        return False
    sides = set(MODES[mode])
    for action in ("initializeStandardExportOptions", "applyCustomerSelectedNValues"):
        values = actions[action]
        if (not isinstance(values, list) or not all(isinstance(v, str) for v in values)
                or len(values) != len(sides) or set(values) != sides):
            return False
    if len(options) != len(sides) or {r.get("PlannedForCode") for r in options} != sides:
        return False
    header = {**PARENT_DEFAULTS, "PlanClassCode": cls, "PlanOptionCode": mode,
              "ReportQuantityFromCode": "COST", "PlanInMultiCurrFlag": "Y"}
    if any(parent.get(field) != value for field, value in header.items()):
        return False
    for row in options:
        expected = create_option_defaults(parent, row["PlannedForCode"], "N")
        if cls == "BUDGET":
            # Only this fully scoped explicit action profile selects N on both
            # Budget separate options. The source create initializer remains Y.
            expected["RetOverRatesFrmSrcFlag"] = "N"
        if row.get("Name4"):
            # Only the already supported named-source relationship is optional.
            # check_references must resolve its actual baseline class/version.
            expected["Name4"] = row["Name4"]
            if cls == "BUDGET":
                expected["GenSrcPlanVerCode"] = row.get("GenSrcPlanVerCode")
        if (any(row.get(field) != value for field, value in expected.items())
                or any(value for field, value in row.items() if field not in expected and field != LINK)):
            return False
    settings = intent.get("settings", [])
    if not isinstance(settings, list):
        return False
    for setting in settings:
        if not isinstance(setting, dict):
            return False
        if setting.get("member") == PARENT and setting.get("field") in {
                "Name", "Description", "StartDate", "EndDate", "PlanInMultiCurrFlag"}:
            continue
        if (setting.get("member") == OPTION and setting.get("option") in sides
                and setting.get("field") in {
                    "Name4", "GenSrcCode", "GenSrcPlanVerCode", "RetOverRatesFrmSrcFlag"}):
            continue
        return False
    return True


def failure_class(code):
    """Classify safe diagnostic codes without exposing source contents."""
    if code in {CONFIGURED_FLEXFIELD_HOLD, DUPLICATE_OPERATION_HOLD}:
        return "catalog_or_metadata_mismatch"
    catalog_terms = (
        "SCHEMA",
        "SCOPE",
        "METADATA",
        "TASK_IDENTITY",
        "ENVIRONMENT",
        "MEMBER_INVENTORY",
        "TASK_MEMBER",
        "EXPORT",
        "BASELINE",
        "TEMPLATE",
    )
    return (
        "catalog_or_metadata_mismatch"
        if any(term in code for term in catalog_terms)
        else "input_validation"
    )


def origin(value):
    require(isinstance(value, str), "ENVIRONMENT_REQUIRED")
    parsed = urlsplit(value)
    require(
        parsed.scheme == "https"
        and parsed.hostname
        and not parsed.username
        and not parsed.password
        and not parsed.query
        and not parsed.fragment
        and parsed.path in ("", "/")
        and parsed.port in (None, 443),
        "INVALID_ENVIRONMENT_ORIGIN",
    )
    return "https://" + parsed.hostname.lower()


def parsed_date(value):
    require(
        isinstance(value, str)
        and len(value) == 10
        and value[4] == "/"
        and value[7] == value[4],
        "INVALID_DATE",
    )
    try:
        return date.fromisoformat(value.replace("/", "-"))
    except ValueError:
        raise ContractError("INVALID_DATE") from None


def archive_sources(content):
    require(isinstance(content, bytes) and len(content) <= MAX_BYTES, "PACKAGE_LIMIT")
    sources = []
    try:
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            entries = archive.infolist()
            require(
                len(entries) <= 32 and sum(e.file_size for e in entries) <= MAX_BYTES,
                "PACKAGE_LIMIT",
            )
            require(
                len(entries) == len({e.filename for e in entries}), "DUPLICATE_MEMBER"
            )
            for entry in entries:
                require(
                    not entry.is_dir()
                    and "/" not in entry.filename
                    and "\\" not in entry.filename
                    and not (entry.flag_bits & 1)
                    and not stat.S_ISLNK(entry.external_attr >> 16),
                    "UNSAFE_MEMBER",
                )
                sources.append(
                    {
                        "member": entry.filename,
                        "text": archive.read(entry).decode("utf-8-sig"),
                    }
                )
    except (
        zipfile.BadZipFile,
        UnicodeError,
        RuntimeError,
        NotImplementedError,
        OSError,
    ):
        raise ContractError("INVALID_ZIP_OR_ENCODING") from None
    return sources


def check_export_scope(xml, task):
    """Accept unfiltered metadata or the task's built-in FINANCIAL_PLAN scope.

    Financial Plan Types exports natively carry this discriminator for seven
    components. It is not a caller-selected name/set criterion. Surrogate scope
    IDs are deliberately ignored; unfamiliar criteria require qualification.
    """
    containers = [
        element
        for element in xml.iter()
        if element.tag.rsplit("}", 1)[-1] == "MigrationProcessScopeValueCSVMetadata"
    ]
    require(len(containers) <= 1, "AMBIGUOUS_EXPORT_SCOPE")
    if not containers:
        return
    container = containers[0]
    require(not (container.text or "").strip(), "FILTERED_BASELINE_UNSUPPORTED")
    if not list(container):
        return
    require(task == TASK, "FILTERED_BASELINE_UNSUPPORTED")
    expected_objects = {member[:-4] for member in KEYS if member != TRANSLATION}
    seen = set()
    expected_fields = {
        "ProcessId",
        "MigScopeValueSetId",
        "BusinessObjectShortName",
        "ScopeValueBoAttributeId",
        "ScopeValueBoAttributeValue",
        "ScopeValueBoAttributeValueCode",
    }
    for row in container:
        require(
            row.tag.rsplit("}", 1)[-1] == "MigrationProcessScopeValueCSVMetadataVORow",
            "FILTERED_BASELINE_UNSUPPORTED",
        )
        fields = {item.tag.rsplit("}", 1)[-1]: item.text or "" for item in row}
        require(
            len(fields) == len(row) and set(fields) == expected_fields,
            "FILTERED_BASELINE_UNSUPPORTED",
        )
        business_object = fields["BusinessObjectShortName"]
        require(
            business_object in expected_objects
            and business_object not in seen
            and fields["ScopeValueBoAttributeId"].casefold() == "plantypecode"
            and fields["ScopeValueBoAttributeValue"] == "FINANCIAL_PLAN"
            and fields["ScopeValueBoAttributeValueCode"] == "FINANCIAL_PLAN",
            "FILTERED_BASELINE_UNSUPPORTED",
        )
        seen.add(business_object)
    require(seen == expected_objects, "INCOMPLETE_STANDARD_TASK_SCOPE")


def parse_sources(sources, *, task=TASK, full=False, environment=None):
    """Derive schema from native metadata; full=True requires complete export headers."""
    require(isinstance(sources, list) and sources, "MISSING_NATIVE_SOURCES")
    files = {}
    for source in sources:
        require(
            isinstance(source, dict)
            and isinstance(source.get("member"), str)
            and isinstance(source.get("text"), str),
            "INVALID_CAPTURED_SOURCE",
        )
        name = source["member"]
        require(
            "/" not in name and "\\" not in name and name not in files,
            "UNSAFE_OR_DUPLICATE_MEMBER",
        )
        files[name] = source["text"]
    require(
        sum(len(x.encode("utf-8")) for x in files.values()) <= MAX_BYTES,
        "PACKAGE_LIMIT",
    )
    require(META in files, "MISSING_METADATA")
    raw = files[META]
    require(
        "<!DOCTYPE" not in raw.upper() and "<!ENTITY" not in raw.upper(),
        "UNSAFE_METADATA",
    )
    try:
        xml = ET.fromstring(raw)
    except ET.ParseError:
        raise ContractError("INVALID_METADATA") from None

    check_export_scope(xml, task)

    def values(tag):
        return [(e.text or "") for e in xml.iter() if e.tag.rsplit("}", 1)[-1] == tag]

    require(
        values("ObjectShortName") == [task] and values("ObjectType") == ["TASK"],
        "TASK_IDENTITY",
    )
    require(
        values("ProcessStatus") == ["COMPLETED"]
        and values("ProcessType") == ["EXPORT"],
        "INCOMPLETE_EXPORT_METADATA",
    )
    env, release = values("ProcessEnv"), values("ProcessRelease")
    require(
        len(env) == 1 and env[0] and len(release) == 1 and release[0],
        "EXPORT_IDENTITY_MISSING",
    )
    if environment:
        require(
            urlsplit(origin(environment)).hostname.split(".")[0] == env[0].lower(),
            "ENVIRONMENT_MISMATCH",
        )
    schemas = {}
    types = {}
    paths = {}
    for row in xml.iter():
        if (
            row.tag.rsplit("}", 1)[-1]
            != "MigrationProcessBusinessObjectCSVMetadataVORow"
        ):
            continue
        fields = {e.tag.rsplit("}", 1)[-1]: (e.text or "") for e in row}
        name = fields.get("BusinessObjectShortName", "") + ".csv"
        attrs = fields.get("XmlAttributeList", "").split(",")
        kinds = fields.get("XmlAttributeTypeList", "").split(",")
        require(
            name not in schemas
            and attrs
            and all(attrs)
            and len(attrs) == len(set(attrs))
            and len(attrs) == len(kinds)
            and all(kinds)
            and fields.get("XmlNodePath"),
            "INVALID_NATIVE_SCHEMA",
        )
        schemas[name] = attrs
        types[name] = dict(zip(attrs, kinds))
        paths[name] = fields["XmlNodePath"]
    require(
        schemas and set(files) == set(schemas) | {META}, "MEMBER_INVENTORY_MISMATCH"
    )
    if task == TASK:
        require(set(schemas) == set(KEYS), "TASK_MEMBER_CONTRACT_CHANGED")
    tables = {}
    headers = {}
    for name, attrs in schemas.items():
        try:
            reader = csv.reader(io.StringIO(files[name], newline=""), strict=True)
            header = next(reader)
            require(
                header and len(header) == len(set(h.casefold() for h in header)),
                "DUPLICATE_OR_EMPTY_HEADER",
            )
            prefix = (
                []
                if name == PARENT
                else (
                    [LINK, OPTION_LINK]
                    if name in KEYS and OPTION_LINK in KEYS[name]
                    else [LINK]
                )
            )
            if task != TASK:
                # Other reference exports retain their own qualified parent keys.
                prefix = [h for h in header if "." in h]
            allowed = prefix + attrs
            require(set(header) <= set(allowed), "UNKNOWN_COLUMN:" + name)
            if task == TASK:
                require(
                    all(k in header for k in KEYS[name]), "MISSING_KEY_COLUMN:" + name
                )
            if full:
                require(
                    set(header) == set(allowed), "INCOMPLETE_EXPORT_HEADERS:" + name
                )
            rows = []
            for cells in reader:
                if not cells:
                    continue
                require(len(cells) == len(header), "CSV_ROW_WIDTH:" + name)
                rows.append(dict(zip(header, cells)))
            tables[name] = rows
            headers[name] = header
        except (csv.Error, StopIteration, UnicodeError):
            raise ContractError("INVALID_CSV:" + name) from None
    if task == TASK:
        parents = set()
        option_keys = set()
        for name, rows in tables.items():
            seen = set()
            for row in rows:
                identity = tuple(row[k] for k in KEYS[name])
                require(
                    all(v and v.strip() for v in identity), "BLANK_IDENTITY:" + name
                )
                require(identity not in seen, "DUPLICATE_IDENTITY:" + name)
                seen.add(identity)
                if name == PARENT:
                    if "PlanTypeCode" in row:
                        require(
                            row["PlanTypeCode"] == "FINANCIAL_PLAN",
                            "WRONG_PLAN_TYPE_DISCRIMINATOR",
                        )
                    parents.add(row["Name"])
                if name == OPTION:
                    option_keys.add((row[LINK], row["PlannedForCode"]))
        for name, rows in tables.items():
            if name == PARENT:
                continue
            for row in rows:
                require(row[LINK] in parents, "ORPHAN_PARENT:" + name)
                if OPTION_LINK in KEYS[name]:
                    require(
                        (row[LINK], row[OPTION_LINK]) in option_keys,
                        "ORPHAN_OPTION:" + name,
                    )
    return {
        "tables": tables,
        "headers": headers,
        "schema": schemas,
        "types": types,
        "paths": paths,
        "metadata": raw,
        "environment": env[0].lower(),
        "release": release[0],
    }


def check_intent(intent, parent, options, operation, context):
    """Reconcile retained original selections and every explicitly recorded request."""
    missing = []
    if not isinstance(intent, dict):
        return ["REQUEST_INTENT"]
    require(
        isinstance(intent.get("settings"), list)
        and isinstance(intent.get("unresolved"), list),
        "REQUEST_INTENT_DISPOSITIONS_REQUIRED",
    )
    require(
        not intent["unresolved"] and not intent.get("unsupported"),
        "UNRESOLVED_OR_UNSUPPORTED_REQUEST",
    )
    if operation == "create":
        lookup_parent = {**parent, "projectType": classify_project_type(options)}
        for kind, field in (
            ("planClass", "PlanClassCode"),
            ("planningAmounts", "PlanOptionCode"),
        ):
            require(
                intent_choice(context, kind, intent.get(kind), lookup_parent) == parent.get(field),
                "REQUEST_CHOICE_MISMATCH:" + field,
            )
        calendars = intent.get("calendars")
        require(
            isinstance(calendars, dict)
            and set(calendars) == {r["PlannedForCode"] for r in options},
            "REQUEST_CALENDAR_SELECTION_REQUIRED",
        )
        for row in options:
            require(
                intent_choice(context, "calendar", calendars[row["PlannedForCode"]], lookup_parent, row)
                == row["TimePhasedCode"],
                "REQUEST_CALENDAR_CHOICE_MISMATCH",
            )
    settings = intent.get("settings", [])
    require(isinstance(settings, list), "REQUEST_SETTINGS_INVALID")
    return missing


def canonical_setting_value(field, value):
    if (
        field.endswith("Date")
        and isinstance(value, str)
        and len(value) == 10
        and value[4:5] == "-"
    ):
        try:
            return date.fromisoformat(value).strftime("%Y/%m/%d")
        except ValueError:
            raise ContractError("INVALID_DATE") from None
    return value


def setting_row(setting, tables, parent):
    """Resolve a retained setting by native identity, never by a display value."""
    member = setting["member"]
    require(member in KEYS, "REQUEST_SETTING_MEMBER_INVALID")
    keys = KEYS[member]
    supplied = setting.get("identity", {})
    require(
        isinstance(supplied, dict)
        and set(supplied) <= set(keys)
        and all(isinstance(value, str) and bool(value) for value in supplied.values()),
        "REQUEST_SETTING_IDENTITY_INVALID",
    )
    identity = {"Name" if member == PARENT else LINK: parent["Name"]}
    option_key = "PlannedForCode" if member == OPTION else OPTION_LINK
    if setting["option"]:
        require(option_key in keys, "REQUEST_SETTING_IDENTITY_CONFLICT")
        identity[option_key] = setting["option"]
    if setting["field"] in keys:
        key = setting["field"]
        value = canonical_setting_value(key, setting["value"])
        require(
            key not in identity or identity[key] == value,
            "REQUEST_SETTING_IDENTITY_CONFLICT",
        )
        identity[key] = value
    for key, value in supplied.items():
        require(
            key not in identity or identity[key] == value,
            "REQUEST_SETTING_IDENTITY_CONFLICT",
        )
        identity[key] = value
    matches = [
        row
        for row in tables.get(member, [])
        if all(row.get(key) == value for key, value in identity.items())
    ]
    # Existing singleton settings remain valid. Multiple child rows need their
    # remaining native key (SetCode, Language or TxnCurrencyCode), not a row index.
    if set(identity) != set(keys) and len(matches) > 1:
        raise ContractError("REQUEST_SETTING_IDENTITY_REQUIRED")
    require(len(matches) == 1, "REQUEST_SETTING_OMITTED_OR_CHANGED")
    require(all(key in matches[0] for key in keys), "REQUEST_SETTING_IDENTITY_INVALID")
    return matches[0]


def input_origins(intent, parent, operation, context):
    """Check create dates/header overrides; evidence consistency is not user authentication."""
    if operation != "create" or not isinstance(intent, dict):
        return []
    defaults = {
        **PARENT_DEFAULTS,
        "PlanClassCode": parent.get("PlanClassCode"),
        "PlanOptionCode": parent.get("PlanOptionCode"),
        "ReportQuantityFromCode": (
            "REVENUE" if parent.get("PlanOptionCode") == "REVENUE_ONLY" else "COST"
        ),
    }
    fields = set(defaults) | {"StartDate", "EndDate"}
    output = []
    for field in sorted(fields):
        value = parent.get(field)
        if value is None or value == "":
            continue
        records = [
            r
            for r in intent.get("settings", [])
            if r.get("member") == PARENT
            and r.get("field") == field
            and r.get("option") == ""
        ]
        require(len(records) <= 1, "DUPLICATE_INPUT_ORIGIN:" + field)
        record = records[0] if records else None
        if record:
            require(
                canonical_setting_value(field, record["value"]) == value,
                "INPUT_ORIGIN_VALUE_MISMATCH:" + field,
            )
            origin = record.get("origin", "user_request")
            reference = record.get("reference", record["requested"])
            if origin == "project_decision":
                project_id = (context or {}).get("projectId")
                require(
                    isinstance(project_id, str)
                    and bool(project_id)
                    and "/" not in project_id
                    and project_id not in {".", ".."}
                    and reference.startswith("project/" + project_id + "/")
                    and not any(
                        part in {"", ".", ".."} for part in reference.split("/")
                    ),
                    "PROJECT_DECISION_SCOPE_MISMATCH:" + field,
                )
                decisions = (context or {}).get("projectDecisions", [])
                require(isinstance(decisions, list), "INVALID_PROJECT_DECISIONS")
                matches = [
                    d
                    for d in decisions
                    if isinstance(d, dict)
                    and d.get("reference") == reference
                    and d.get("status") == "confirmed"
                    and d.get("member") == PARENT
                    and d.get("field") == field
                    and d.get("option") == ""
                    and canonical_setting_value(field, d.get("value")) == value
                ]
                require(
                    len(matches) == 1, "PROJECT_DECISION_ORIGIN_UNRESOLVED:" + field
                )
        else:
            require(
                field in defaults and value == defaults[field],
                "INPUT_ORIGIN_REQUIRED:" + field,
            )
            derived = field in {
                "PlanClassCode",
                "PlanOptionCode",
                "ReportQuantityFromCode",
            }
            origin = "derived" if derived else "documented_default"
            reference = (
                "retained class/amount selection"
                if derived
                else "ora_defaulting_rules.md"
            )
        output.append(
            {
                "member": PARENT,
                "field": field,
                "value": value,
                "origin": origin,
                "reference": reference,
            }
        )
    return output


def validate_absolute_project_controls(tables, baseline, parent, project_type, intent):
    rows = tables[XCC]
    require(
        parent.get("BudgetaryControlsFlag") == "Y"
        and parent.get("PlanClassCode") == "BUDGET"
        and parent.get("PlanOptionCode") == "COST_ONLY"
        and project_type == "nonsponsored",
        "BUDGETARY_CONTROL_UPDATE_SCOPE_HELD",
    )
    before = baseline["tables"]
    require(
        not any(row[LINK] == parent["Name"] for row in before[XCC]),
        "EXISTING_BUDGETARY_CONTROL_SETTINGS_UPDATE_HELD",
    )
    mask = set(KEYS[XCC]) | {"ControlLevelCode", "DefaultRateType"}
    require(
        len(rows) == 2 and {row["ControlBudgetCode"] for row in rows} == {"P", "P_TT"}
        and all(set(row) == mask and row[OPTION_LINK] == "COST"
                and row["ControlLevelCode"] == "ABSOLUTE" and row["DefaultRateType"].strip()
                for row in rows),
        "BUDGETARY_CONTROL_ABSOLUTE_PAIR_REQUIRED",
    )
    origins = []
    for row in rows:
        identity = {"ControlBudgetCode": row["ControlBudgetCode"]}
        for field in ("ControlLevelCode", "DefaultRateType"):
            settings = [
                setting for setting in (intent or {}).get("settings", [])
                if setting["member"] == XCC and setting["option"] == "COST"
                and setting.get("identity") == identity and setting["field"] == field
                and setting["value"] == row[field]
                and setting.get("origin", "user_request") in {"user_request", "user_confirmation"}
            ]
            require(
                len(settings) == 1,
                "BUDGETARY_CONTROL_SETTING_INTENT_REQUIRED:" + field,
            )
            setting = settings[0]
            origins.append({
                "member": XCC, "option": "COST", "identity": identity, "field": field,
                "value": row[field], "origin": setting.get("origin", "user_request"),
                "reference": setting.get("reference", setting["requested"]),
            })
    return origins


def _validate_model(
    model, baseline, *, operation, environment, baseline_sources=None, context=None, intent=None
):
    """Check native values and separately supplied evidence; no mutation, network or file reads."""
    result = {
        "taskCode": TASK,
        "scope": "local_readiness",
        "status": "blocked",
        "issues": [],
        "missingDependencies": [],
        "deferredChecks": [],
        "serverValidation": "not_run",
        "metadataByteIdentity": "not_established_from_captured_text",
    }
    try:
        origin(environment)  # Required even when a capture omits its target.
        require_supported_operation(operation)
        require(
            context is None or isinstance(context, dict), "INVALID_REFERENCE_CONTEXT"
        )
        require(intent is None or isinstance(intent, dict), "INVALID_INTENT")
        t = model["tables"]
        require(len(t[PARENT]) == 1, "ONE_PARENT_REQUIRED")
        p = t[PARENT][0]
        require(bool(p["Name"].strip()) and len(p["Name"]) <= 240, "INVALID_NAME")
        if "Description" in p:
            require(len(p["Description"]) <= 2000, "DESCRIPTION_LENGTH")
        for field in ("StartDate", "EndDate"):
            if p.get(field):
                parsed_date(p[field])
            elif operation == "update" and field in p:
                raise ContractError("EXISTING_CLEAR_HELD")
        old = None
        if operation == "update" and baseline:
            matches = [r for r in baseline["tables"][PARENT] if r["Name"] == p["Name"]]
            require(
                len(matches) == 1
                and matches[0].get("PlanTypeCode") == "FINANCIAL_PLAN",
                "UPDATE_IDENTITY_UNRESOLVED",
            )
            old = matches[0]
            if any(field in p and p[field] != old.get(field, "")
                   for field in ("StartDate", "EndDate")):
                changed_dates = {**old, **p}
                require(
                    not changed_dates.get("EndDate")
                    or parsed_date(changed_dates["EndDate"]) > parsed_date(changed_dates["StartDate"]),
                    "DATE_ORDER",
                )
        if operation == "create":
            require(
                set(p) <= PARENT_CREATE and p.get("PlanTypeCode") == "FINANCIAL_PLAN",
                "HELD_HEADER_FIELD",
            )
            require(
                p.get("PlanClassCode") in {"BUDGET", "FORECAST"}
                and p.get("PlanOptionCode") in MODES,
                "INVALID_CLASS_OR_AMOUNT_MODE",
            )
            require(p.get("StartDate"), "START_DATE_REQUIRED")
            require(
                not p.get("EndDate")
                or parsed_date(p["EndDate"]) > parsed_date(p["StartDate"]),
                "DATE_ORDER",
            )
            require(
                all(
                    p.get(k) == "N"
                    for k in (
                        "DefaultFinPlanTypeFlag",
                        "DefaultAwdFinPlanTypeFlag",
                    )
                ),
                "DEFAULT_OR_CONTROL_TRANSITION_HELD",
            )
            for field in set(PARENT_DEFAULTS) - {
                "PlanTypeCode",
                "PlanClassCode",
                "PlanOptionCode",
                "ReportQuantityFromCode",
            }:
                require(p.get(field) in {"Y", "N"}, "INVALID_HEADER_FLAG:" + field)
            require(
                p.get("ReportQuantityFromCode")
                in (
                    {"COST"}
                    if p["PlanOptionCode"] == "COST_ONLY"
                    else (
                        {"REVENUE"}
                        if p["PlanOptionCode"] == "REVENUE_ONLY"
                        else (
                            {"COST"}
                            if p["PlanOptionCode"] == "COST_AND_REV_TOGETHER"
                            else {"COST", "REVENUE"}
                        )
                    )
                ),
                "INVALID_REPORT_QUANTITY_SOURCE",
            )
            if p["PlanClassCode"] == "BUDGET":
                require(
                    all(
                        p.get(k) == "N"
                        for k in (
                            "PrimaryCostForecastFlag",
                            "PrimaryRevForecastFlag",
                            "AutoSubmitForAppr",
                            "AutoApproveFlag",
                        )
                    ),
                    "FORECAST_FLAG_ON_BUDGET",
                )
            else:
                require(
                    p.get("ApprovedCostPlanTypeFlag")
                    == p.get("ApprovedRevPlanTypeFlag")
                    == "N",
                    "BUDGET_FLAG_ON_FORECAST",
                )
            require(
                p.get("AutoSubmitForAppr") != "Y"
                or p.get("PrimaryCostForecastFlag") == "Y",
                "AUTO_SUBMIT_REQUIRES_PRIMARY_COST",
            )
            require(
                not (p.get("EnableWfFlag") == p.get("AutoApproveFlag") == "Y"),
                "WORKFLOW_AUTO_APPROVE_CONFLICT",
            )
            cost = p["PlanOptionCode"] != "REVENUE_ONLY"
            rev = p["PlanOptionCode"] != "COST_ONLY"
            require(
                cost
                or p.get("ApprovedCostPlanTypeFlag")
                == p.get("PrimaryCostForecastFlag")
                == "N",
                "INAPPLICABLE_COST_DESIGNATION",
            )
            require(
                rev
                or p.get("ApprovedRevPlanTypeFlag")
                == p.get("PrimaryRevForecastFlag")
                == "N",
                "INAPPLICABLE_REVENUE_DESIGNATION",
            )
            require(
                {r["PlannedForCode"] for r in t[OPTION]}
                == set(MODES[p["PlanOptionCode"]])
                and len(t[OPTION]) == len(MODES[p["PlanOptionCode"]]),
                "OPTION_SHAPE_MISMATCH",
            )
        else:
            require(
                set(p) <= {"Name", "Description", "EndDate"}, "HEADER_TRANSITION_HELD"
            )
            require(
                set(p) != {"Name"} or any(t[m] for m in (OPTION, SET, CURRENCY, XCC)),
                "EMPTY_UPDATE",
            )
            require(
                "Description" not in p or bool(p["Description"].strip()),
                "EXISTING_CLEAR_HELD",
            )
        require(
            not any(
                t[m]
                for m in KEYS
                if m not in (PARENT, OPTION, SET, TRANSLATION, CURRENCY)
                and not (operation == "create" and m == EXCEL_MEMBER)
                and not (operation == "update" and m == XCC)
            ),
            "HELD_OPTIONAL_CHILD",
        )
        effective_parent = {**(old or {}), **p}
        actions = intent.get("actions", {}) if intent is not None else {}
        action_scope_issues = validate_action_scope(actions, t[OPTION], operation=operation)
        require(not action_scope_issues,
                action_scope_issues[0]["code"] if action_scope_issues else "INVALID_ACTION")
        initialized_exports = actions.get("initializeStandardExportOptions", [])
        excluded_raw_cost_total = qualified_raw_cost_total_exclusion(
            effective_parent, t[OPTION], actions, operation=operation)
        if "excludeRawCostTotal" in actions and not excluded_raw_cost_total:
            result["missingDependencies"].append(
                "TARGET_QUALIFICATION:RAW_COST_TOTAL_EXCLUSION_PROFILE")
        customer_selected_n = qualified_customer_selected_n_profile(
            effective_parent, t[OPTION], actions, intent, operation=operation)
        if "applyCustomerSelectedNValues" in actions and not customer_selected_n:
            result["missingDependencies"].append(
                "TARGET_QUALIFICATION:CUSTOMER_SELECTED_N_PROFILE")
        if (initialized_exports and effective_parent.get("PlanClassCode") == "FORECAST"
                and not customer_selected_n):
            result["missingDependencies"].append(
                "TARGET_QUALIFICATION:STANDARD_EXPORT_OPTIONS_FORECAST_LIFECYCLE")
        if ("REVENUE" in initialized_exports
                and not customer_selected_n
                and not qualified_revenue_only_standard_export_lifecycle(
                    effective_parent, t[OPTION], actions, intent, operation=operation)):
            result["missingDependencies"].append(
                "TARGET_QUALIFICATION:STANDARD_EXPORT_OPTIONS_REVENUE_LIFECYCLE")
        if operation == "create":
            require(
                set(model["schema"][EXCEL_MEMBER]) == EXCEL_FIELDS | {
                    "CreatedBy", "CreationDate", "LastUpdatedBy", "LastUpdateDate",
                    "LastUpdateLogin",
                },
                "STANDARD_EXCEL_NATIVE_SCHEMA_QUALIFICATION_REQUIRED",
            )
            expected_excel = {
                side: excel_row(effective_parent, side, calendar=next((
                    row.get("TimePhasedCode") for row in t[OPTION] if row.get("PlannedForCode") == side), None), initialize_standard_export_options=(
                    side in initialized_exports))
                for side in MODES[effective_parent["PlanOptionCode"]]
            }
            if excluded_raw_cost_total:
                expected_excel["COST"]["RcTotal"] = "N"
            require(
                len(t[EXCEL_MEMBER]) == len(expected_excel)
                and {r.get(OPTION_LINK) for r in t[EXCEL_MEMBER]} == set(expected_excel),
                "STANDARD_EXCEL_CHILD_COVERAGE_REQUIRED",
            )
            for child in t[EXCEL_MEMBER]:
                require(
                    child == expected_excel[child[OPTION_LINK]],
                    "STANDARD_EXCEL_CUSTOMIZATION_HELD",
                )
            require(
                not any(s.get("member") == EXCEL_MEMBER
                        for s in (intent or {}).get("settings", [])
                        if isinstance(s, dict)),
                "STANDARD_EXCEL_CUSTOMIZATION_HELD",
            )
        branch_options = (
            t[OPTION]
            if operation == "create"
            else (
                [r for r in baseline["tables"][OPTION] if r[LINK] == p["Name"]]
                if baseline
                else []
            )
        )
        project_type = classify_project_type(branch_options)
        if branch_options:
            require(project_type is not None, "MIXED_OR_INVALID_PROJECT_TYPE_CALENDARS")
            require(
                project_type != "sponsored"
                or effective_parent.get("PlanClassCode") == "BUDGET",
                "SPONSORED_REQUIRES_BUDGET",
            )
        if intent and "projectType" in intent:
            declared_type = choice("projectType", intent["projectType"])
            require(declared_type is not None, "INVALID_PROJECT_TYPE")
            require(
                project_type is None or declared_type == project_type,
                "PROJECT_TYPE_CONTEXT_TRANSITION_HELD",
            )
        elif operation == "create":
            require(project_type != "sponsored", "SPONSORED_INTENT_REQUIRED")
        enabling_budgetary_controls = operation == "create" and p.get("BudgetaryControlsFlag") == "Y"
        if enabling_budgetary_controls:
            require(
                project_type == "nonsponsored"
                and p["PlanClassCode"] == "BUDGET"
                and p["PlanOptionCode"] == "COST_ONLY",
                "BUDGETARY_CONTROL_CREATE_SCOPE_HELD",
            )
        actions = intent.get("actions", {}) if intent is not None else {}
        action_issues = validate_copy_actions(
            actions, effective_parent, t[OPTION], operation=operation
        )
        result["issues"].extend(action_issues)
        # Invalid action shapes must never drive membership checks below.
        validated_actions = actions if not action_issues else {}
        effective_options = []
        for row in t[OPTION]:
            require_supported_option_columns(row)
            require(
                {LINK, "PlannedForCode", "Name", "Name1", "Name4"} | TUPLE <= set(row),
                "OPTION_PREPROCESSING_FIELDS_REQUIRED",
            )
            effective = row
            retained_native_defaults = False
            retained_conversion_roles = set()
            if operation == "update":
                require(old is not None, "BASELINE_REQUIRED_FOR_OPTION_UPDATE")
                hits = [
                    r
                    for r in baseline["tables"][OPTION]
                    if r[LINK] == p["Name"]
                    and r["PlannedForCode"] == row["PlannedForCode"]
                ]
                require(len(hits) == 1, "OPTION_REKEY_OR_ADDITION_HELD")
                before = hits[0]
                require(
                    all(k not in row or row[k] == before.get(k)
                        for k in ("BudgetCreationMethod", "ExlDispPlanVerCompVal")),
                    "CREATE_DEFAULT_ONLY_OPTION_TRANSITION_HELD",
                )
                require(
                    "ExlDispCurConMultTra" not in row
                    or row["ExlDispCurConMultTra"] == before.get("ExlDispCurConMultTra"),
                    "CURRENCY_DISPLAY_UPDATE_HELD",
                )
                require(
                    before.get("TimePhasedCode") != "A"
                    or row.get("Name") == before.get("Name"),
                    "AWARD_PROFILE_EDIT_HELD",
                )
                require(
                    all(
                        k not in row or row[k] == before.get(k)
                        for k in set(FIXED) | {"UsePlanningRatesFlag"}
                    ),
                    "SETUP_READONLY_OR_PER_BU_TRANSITION_HELD",
                )
                combined = {**before, **row}
                retained_native_defaults = (
                    deferred_generation_default(before, effective_parent, historical=True)
                    and all(combined.get(k, "") == before.get(k, "") for k in (
                        "GenSrcCode", "Name4", "GenSrcPlanVerCode",
                        "RetOverRatesFrmSrcFlag", "RetainSourceSpreadFlag",
                        "GenRetManLineFlag", "GenInclBillEventFlag",
                    ))
                )
                retained_conversion_roles = {
                    role for role in ROLES
                    if default_conversion_triplet(before, effective_parent, role)
                    and all(combined.get(role + suffix, "") == before.get(role + suffix, "")
                            for suffix in ("RateType", "RateDateType", "RateDate"))
                }
                for role in ROLES:
                    active = role.startswith("RateSch") or (
                        effective_parent.get("PlanInMultiCurrFlag") == "Y"
                    )
                    deferred = (
                        not role.startswith("RateSch")
                        and combined.get("Spec" + role + "AtProjLevel") == "Y"
                    )
                    if not active or deferred:
                        require(
                            all(
                                role + suffix not in row
                                or row[role + suffix] == before.get(role + suffix)
                                for suffix in ("RateType", "RateDateType", "RateDate")
                            ),
                            "INACTIVE_OR_DEFERRED_CONVERSION_EDIT",
                        )
                require(
                    "ExlPeriodicLayout" not in row
                    or row["ExlPeriodicLayout"] == before.get("ExlPeriodicLayout"),
                    "EXCEL_LAYOUT_CUSTOMIZATION_HELD",
                )
                require(
                    all(
                        k not in row or row[k] == before.get(k)
                        for k in (
                            "TimePhasedCode",
                            "PlanOptionLevelCode",
                            "ObjectTypeCode",
                            "PlanTypeCode",
                            "PlannedForCode",
                            "PlanInMultiCurrFlag",
                        )
                    ),
                    "OPTION_CONTEXT_TRANSITION_HELD",
                )
                require(
                    all(
                        row.get(k) or not before.get(k)
                        for k in ("Name", "Name1", "Name4")
                    ),
                    "REFERENCE_UNLINK_HELD",
                )
                effective = {**before, **row}
                # Validate the selected writable contract, not unrequested advanced baseline columns.
                effective = {
                    k: v
                    for k, v in effective.items()
                    if k in OPTION_FIELDS
                    and (
                        v != ""
                        or k in set(CREATE_DEFAULTS) | {LINK, "Name", "Name1", "Name4"}
                    )
                }
                if (
                    effective_parent.get("PlanClassCode") == "BUDGET"
                    and "MapActSummaryFlag" not in row
                ):
                    effective.pop("MapActSummaryFlag", None)
            if operation == 'create':
                # Turning retention off without selecting a source is a business
                # choice, not a new implicit default or a source-reference waiver.
                # The shared tuple checker still requires every other source,
                # version and generation dependency to match its qualified state.
                native_values = create_option_defaults(
                    effective_parent, effective["PlannedForCode"],
                    effective["TimePhasedCode"],
                )
                if (not effective.get("Name4")
                        and effective.get("RetOverRatesFrmSrcFlag") == "N"
                        and native_values.get("RetOverRatesFrmSrcFlag") == "Y"):
                    require(explicit_retention_n_choice(effective, intent)
                            or customer_selected_n,
                            "EXPLICIT_RETENTION_CHOICE_REQUIRED")
                requested_conversions = {
                    setting['field']:setting['value']
                    for setting in (intent or {}).get('settings', [])
                    if isinstance(setting, dict) and setting.get('member') == OPTION
                    and setting.get('option') == effective['PlannedForCode']
                    and isinstance(setting.get('field'), str) and 'value' in setting
                }
                result['issues'].extend(requested_combined_revenue_conversion_issues(
                    requested_conversions, effective_parent, effective['PlannedForCode'],
                    effective['TimePhasedCode'], copy_conversion=(
                        effective['PlannedForCode'] in validated_actions.get('copyConversion', []))))
            result["issues"].extend(
                validate_option(
                    effective,
                    effective_parent,
                    creating=operation == "create",
                    project_type=project_type,
                    retained_native_defaults=retained_native_defaults,
                    retained_conversion_roles=retained_conversion_roles,
                    planning_currency_count=(sum(
                        1 for currency in t[CURRENCY]
                        if currency[LINK] == effective_parent["Name"]
                        and currency[OPTION_LINK] == effective["PlannedForCode"]
                    ) if operation == "create" else None),
                    explicit_conversion_roles={
                        role for role in ROLES
                        if any(
                            s.get("member") == OPTION
                            and s.get("option") == effective["PlannedForCode"]
                            and s.get("field") in {
                                role + suffix for suffix in ("RateType", "RateDateType", "RateDate")
                            }
                            for s in (intent or {}).get("settings", [])
                            if isinstance(s, dict)
                        )
                    },
                    copy_conversion=bool(
                        effective["PlannedForCode"]
                        in validated_actions.get("copyConversion", [])
                    ),
                )
            )
            for k, value in row.items():
                if (
                    k in {"NtpRateDate"} | {role + "RateDate" for role in ROLES}
                    and value
                ):
                    parsed_date(value)
                if (
                    operation == "update"
                    and value == ""
                    and k not in {"Name", "Name1", "Name4"}
                ):
                    raise ContractError("EXISTING_CLEAR_HELD")
            effective_options.append(effective)
        for row in t[SET]:
            require(set(row) == {LINK, "SetCode"}, "SET_ROW_MASK")
        require(
            len(t[TRANSLATION]) <= 1, "ADDED_LANGUAGE_RELATIONSHIP_QUALIFICATION_HELD"
        )
        for row in t[TRANSLATION]:
            require(operation == "create", "TRANSLATION_UPDATE_OR_RENAME_HELD")
            require(
                row.get("Language") == row.get("SourceLang"),
                "ADDED_LANGUAGE_RELATIONSHIP_QUALIFICATION_HELD",
            )
            require(
                set(row) <= {LINK, "Name", "Description", "Language", "SourceLang"}
                and bool(row.get("Name", "").strip())
                and len(row["Name"]) <= 240
                and 0 < len(row.get("Language", "")) <= 4
                and 0 < len(row.get("SourceLang", "")) <= 4
                and len(row.get("Description", "")) <= 2000,
                "INVALID_TRANSLATION",
            )
            source = [
                r
                for r in t[TRANSLATION]
                if r["Language"] == row["SourceLang"] == r["SourceLang"]
            ]
            require(len(source) == 1, "TRANSLATION_SELF_SOURCE_REQUIRED")
            if row["Language"] == row["SourceLang"]:
                require(
                    row["Name"] == p["Name"]
                    and row.get("Description", "") == p.get("Description", ""),
                    "SOURCE_TRANSLATION_HEADER_CONFLICT",
                )
        for row in t[CURRENCY]:
            require(
                set(row) <= CURRENCY_FIELDS
                and effective_parent.get("PlanInMultiCurrFlag") == "Y",
                "CURRENCY_CONFIGURATION_NOT_APPLICABLE",
            )
        for option in effective_options:
            has_currency = any(
                r[OPTION_LINK] == option["PlannedForCode"] for r in t[CURRENCY]
            )
            if operation == "update" and baseline:
                has_currency |= any(
                    r[LINK] == p["Name"] and r[OPTION_LINK] == option["PlannedForCode"]
                    for r in baseline["tables"][CURRENCY]
                )
            if has_currency:
                for role in ("PcCost", "PfcCost", "PcRev", "PfcRev"):
                    applicable = not (
                        role.endswith("Rev")
                        and option["PlannedForCode"] == "COST"
                        or role.endswith("Cost")
                        and option["PlannedForCode"] == "REVENUE"
                    )
                    if applicable and option.get("Spec" + role + "AtProjLevel") == "N":
                        require(
                            option.get(role + "RateType")
                            and option.get(role + "RateDateType"),
                            "SETUP_CONVERSION_ATTRIBUTES_REQUIRED:" + role,
                        )
        for option in effective_options:
            # Known setter interference is a qualification hold, not a guessed successful write.
            expected = "START_DATE_" + str(effective_parent.get("PlanClassCode"))
            if option.get("NtpRateDateType") not in (None, "", expected):
                result["missingDependencies"].append(
                    "TARGET_QUALIFICATION:CALENDAR_DERIVATION_SETTER_PRECEDENCE"
                )
        result["missingDependencies"].extend(
            check_intent(intent, effective_parent, effective_options, operation, context)
        )
        if intent:
            for setting in intent.get("settings", []):
                require(
                    isinstance(setting, dict)
                    and {"member", "field", "option", "value", "requested"}
                    <= set(setting)
                    <= {
                        "member",
                        "field",
                        "option",
                        "value",
                        "requested",
                        "origin",
                        "reference",
                        "identity",
                    }
                    and all(
                        isinstance(setting[k], str)
                        for k in ("member", "field", "option", "value")
                    )
                    and setting.get("origin", "user_request")
                    in {"user_request", "user_confirmation", "project_decision"}
                    and (
                        "reference" not in setting
                        or isinstance(setting["reference"], str)
                        and bool(setting["reference"].strip())
                    )
                    and (
                        setting.get("origin")
                        not in {"user_confirmation", "project_decision"}
                        or bool(setting.get("reference"))
                    )
                    and isinstance(setting["requested"], str)
                    and bool(setting["requested"].strip()),
                    "REQUEST_SETTING_DISPOSITION_REQUIRED",
                )
                row = setting_row(setting, t, effective_parent)
                expected = canonical_setting_value(setting["field"], setting["value"])
                from native_ui_defaults import inherited_award_profile_scope
                no_award_selection = (operation == "create" and setting["member"] == OPTION
                                      and setting["field"] == "Name" and expected == ""
                                      and inherited_award_profile_scope(effective_parent, row))
                require(
                    no_award_selection or row.get(setting["field"]) == expected,
                    "REQUEST_SETTING_OMITTED_OR_CHANGED",
                )
        result["inputOrigins"] = input_origins(
            intent, effective_parent, operation, context
        )
        if enabling_budgetary_controls:
            require(
                any(
                    record["field"] == "BudgetaryControlsFlag"
                    and record["origin"] in {"user_request", "user_confirmation"}
                    for record in result["inputOrigins"]
                ),
                "INPUT_ORIGIN_REQUIRED:BudgetaryControlsFlag",
            )
        qualified_context = {**(context or {}), "baselineSources": baseline_sources}
        if t[XCC]:
            result["inputOrigins"].extend(
                validate_absolute_project_controls(t, baseline, effective_parent, project_type, intent)
            )
        if context and context.get("environment"):
            require(
                origin(context["environment"]) == origin(environment),
                "REFERENCE_TARGET_MISMATCH",
            )
        # References see the effective option values; the captured payload remains unchanged.
        ref_model = {
            **model,
            "projectType": project_type or "nonsponsored",
            "tables": {**t, PARENT: [effective_parent], OPTION: effective_options},
        }
        issues, missing, checked = check_references(
            ref_model,
            operation,
            baseline,
            qualified_context,
            intent,
            parse=parse_sources,
            dateparse=parsed_date,
            origin=origin,
        )
        result["issues"].extend(issues)
        result["missingDependencies"].extend(missing)
        result["referencesChecked"] = checked
        result["projectType"] = project_type
        result["rowCounts"] = {m: len(r) for m, r in t.items()}
        result["metadataTextSha256"] = hashlib.sha256(
            model["metadata"].encode()
        ).hexdigest()
    except SelectionNotReady as error:
        result["missingDependencies"].extend(error.dependencies)
    except (ContractError, EvidenceError, LovError, KeyError, TypeError, ValueError) as error:
        result["issues"].append(
            {
                "code": (
                    str(error)
                    if isinstance(error, (ContractError, EvidenceError, LovError))
                    else "MALFORMED_INPUT"
                )
            }
        )
    result["missingDependencies"] = sorted(set(result["missingDependencies"]))
    result["status"] = (
        "blocked"
        if result["issues"]
        else "not_ready" if result["missingDependencies"] else "ready_for_preview"
    )
    result["failure_class"] = (
        failure_class(result["issues"][0]["code"]) if result["issues"] else None
    )
    return result


def validate_sources(
    sources, *, operation, environment, baseline_sources=None, context=None, intent=None
):
    """Parse the entire authoritative source before validating any parent partition."""

    try:
        origin(environment)
        require_supported_operation(operation)
        model = parse_sources(sources, environment=environment)
        baseline = (
            parse_sources(baseline_sources, full=True, environment=environment)
            if baseline_sources else None
        )
        parent_names = names(model, require)
        batch = len(parent_names) > 1 or isinstance(intent, dict) and "records" in intent
        if not batch:
            return _validate_model(
                model, baseline, operation=operation, environment=environment,
                baseline_sources=baseline_sources, context=context, intent=intent,
            )
        require(operation == "create", "BULK_CREATE_ONLY")
        selected = intents(intent, parent_names, require)
        # Existing per-record validation uses the same full, qualified baseline.
        # Peer records are never added to reference authority while validating.
        records = []
        for index, name in enumerate(parent_names, 1):
            result = _validate_model(
                partition(model, name), baseline,
                operation=operation, environment=environment,
                baseline_sources=baseline_sources, context=context, intent=selected[name],
            )
            records.append({"recordIndex": index, "name": name, **result})
        issues = [
            {**issue, "recordIndex": record["recordIndex"]}
            for record in records for issue in record["issues"]
        ]
        missing = sorted({
            value for record in records for value in record["missingDependencies"]
        })
        return {
            "taskCode": TASK, "scope": "local_readiness",
            "status": "blocked" if issues else "not_ready" if missing else "ready_for_preview",
            "issues": issues, "missingDependencies": missing,
            "deferredChecks": [x for record in records for x in record.get("deferredChecks", [])],
            "serverValidation": "not_run",
            "metadataByteIdentity": "not_established_from_captured_text",
            "failure_class": failure_class(issues[0]["code"]) if issues else None,
            "records": records,
            "rowCounts": {member: len(rows) for member, rows in model["tables"].items()},
            "inputOrigins": [
                {"recordIndex": record["recordIndex"], "name": record["name"],
                 "origins": record.get("inputOrigins", [])} for record in records
            ],
            "referencesChecked": sorted({
                value for record in records for value in record.get("referencesChecked", [])
            }),
            "metadataTextSha256": hashlib.sha256(model["metadata"].encode()).hexdigest(),
        }
    except (ContractError, EvidenceError, KeyError, TypeError, ValueError) as error:
        code = str(error) if isinstance(error, (ContractError, EvidenceError, LovError)) else "MALFORMED_INPUT"
        return {
            "taskCode": TASK, "scope": "local_readiness", "status": "blocked",
            "issues": [{"code": code}], "missingDependencies": [], "deferredChecks": [],
            "serverValidation": "not_run", "failure_class": failure_class(code),
            "metadataByteIdentity": "not_established_from_captured_text",
        }


def evaluate_capture(
    event, *, operation, environment, baseline_sources=None, context=None, intent=None
):
    """Compose a real owning capture and separate qualified evidence in memory only."""
    require(
        isinstance(event, dict)
        and event.get("state") == "awaiting_task_rules"
        and isinstance(event.get("taskValidation"), dict)
        and event["taskValidation"].get("taskCode") == TASK,
        "CAPTURED_SESSION_TASK_OR_STATE",
    )
    sources = event.get("nativeSources")
    require(
        isinstance(sources, list)
        and bool(sources)
        and all(
            isinstance(x, dict)
            and isinstance(x.get("source"), str)
            and bool(x["source"])
            for x in sources
        )
        and len({x["source"] for x in sources}) == 1,
        "CAPTURED_SESSION_SOURCE_GROUP",
    )
    result = validate_sources(
        sources,
        operation=operation,
        environment=environment,
        baseline_sources=baseline_sources,
        context=context,
        intent=intent,
    )
    plan = event["taskValidation"].get("ruleResources")
    if plan is not None:
        expected = {
            "ora_input_validation.md",
            "ora_reference_lookups.md",
            "ora_dependency_readiness.md",
            "ora_defaulting_rules.md",
            "ora_design_enforcement.md",
            "ora_error_handling.md",
        }
        require(
            isinstance(plan, list)
            and len(plan) == len(expected)
            and {x.get("file") for x in plan} == expected,
            "CAPTURED_RULE_RESOURCE_CONTRACT",
        )
        errors = [
            {"severity": "error", "message": (
                "Record " + str(x["recordIndex"]) + ": " + x["code"]
                if "recordIndex" in x else x["code"]
            )} for x in result["issues"]
        ]
        pending = [
            {"severity": "error", "message": "Required evidence unresolved: " + x}
            for x in result["missingDependencies"]
        ]
        result["ruleResults"] = []
        for resource in plan:
            source = resource["file"]
            findings = (
                errors
                if source in {"ora_input_validation.md", "ora_defaulting_rules.md"}
                else errors + pending
            )
            status = "blocked" if findings else "passed"
            result["ruleResults"].append(
                {"source": source, "status": status, "issues": findings, "changes": []}
            )
    return result


def validate_archive(
    content, *, operation, environment, baseline=None, context=None, intent=None
):
    try:
        result = validate_sources(
            archive_sources(content),
            operation=operation,
            environment=environment,
            baseline_sources=(
                archive_sources(baseline) if baseline is not None else None
            ),
            context=context,
            intent=intent,
        )
    except ContractError as error:
        result = {
            "taskCode": TASK,
            "scope": "deterministic_local_checks",
            "status": "blocked",
            "issues": [{"code": str(error)}],
            "serverValidation": "not_run",
        }
    result["failure_class"] = (
        failure_class(result["issues"][0]["code"]) if result["issues"] else None
    )
    result["archiveSha256"] = hashlib.sha256(content).hexdigest()
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", type=Path)
    parser.add_argument("--operation", choices=("create", "update"), required=True)
    parser.add_argument("--environment", required=True)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--context", type=Path)
    parser.add_argument("--intent", type=Path)
    args = parser.parse_args()
    try:
        if args.archive:
            result = validate_archive(
                args.archive.read_bytes(),
                operation=args.operation,
                environment=args.environment,
                baseline=args.baseline.read_bytes() if args.baseline else None,
                context=json.loads(args.context.read_text()) if args.context else None,
                intent=json.loads(args.intent.read_text()) if args.intent else None,
            )
        else:
            # Caller composes the live event plus already-qualified evidence; no file reopening.
            require(
                not args.baseline and not args.context and not args.intent,
                "CAPTURED_MODE_USES_IN_MEMORY_ENVELOPE",
            )
            import sys

            envelope = json.load(sys.stdin)
            require(
                isinstance(envelope, dict)
                and set(envelope) <= {"capture", "baselineSources", "context", "intent"}
                and "capture" in envelope,
                "CAPTURE_AND_SEPARATE_EVIDENCE_REQUIRED",
            )
            result = evaluate_capture(
                envelope["capture"],
                operation=args.operation,
                environment=args.environment,
                baseline_sources=envelope.get("baselineSources"),
                context=envelope.get("context"),
                intent=envelope.get("intent"),
            )
        print(json.dumps(result, indent=2))
        return 0 if result["status"] == "ready_for_preview" else 1
    except (OSError, ValueError, TypeError, KeyError) as error:
        print(
            json.dumps(
                {
                    "status": "blocked",
                    "scope": "local_readiness",
                    "failure_class": (
                        "artifact_persistence"
                        if isinstance(error, OSError)
                        else "input_validation"
                    ),
                    "issues": [
                        {
                            "code": (
                                str(error)
                                if isinstance(error, (ContractError, EvidenceError, LovError))
                                else "INVALID_LOCAL_INPUT"
                            )
                        }
                    ],
                    "serverValidation": "not_run",
                }
            )
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
