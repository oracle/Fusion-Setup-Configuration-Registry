#!/usr/bin/env python3
"""Validate a proposed Payables lookup change using saved target evidence."""

from __future__ import annotations

import argparse
from datetime import date
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit


def _load_sibling(name):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


CONTEXT = _load_sibling("generic_lookup_context")
AUDIT = _load_sibling("lookup_code_audit")
FSM_CSV = _load_sibling("fsm_csv")
VIEW_ID = 200
COMMON_SET_ID = 0
COMMON_SET_CODE = "COMMON"
CODE_CREATE_CSV_DEFAULTS = {"ChangeSinceLastRefresh": "N"}
REFERENCE_SET_FIELDS = {"SetId", "SetCode", "SetName", "ReferenceDataSet", "ReferenceDataSetName"}
TYPE_FIELDS = {"Meaning", "Description"}
LIFECYCLE_FIELDS = {"EnabledFlag", "StartDateActive", "EndDateActive"}
CODE_FIELDS = TYPE_FIELDS | LIFECYCLE_FIELDS | {"DisplaySequence"}
LENGTHS = {"Meaning": 80, "Description": 240}
FORMAT = "ap-payables-lookup-context-v3"
GENERIC_ITEM = "/fscmRestApi/resources/11.13.18.05/genericLookups/"
PAYABLES_MODULE_TYPES = {
    "AP": "APPLICATION",
    "FinApInvCore": "LBA",
    "FinApInvSetupCore": "LBA",
    "FinApPmtCore": "LBA",
    "FinApPmtSetupCore": "LBA",
    "FinApReportsCore": "LBA",
    "FinApSharedCore": "LBA",
    "FinApSharedSetupCore": "LBA",
}



def _digest(value):
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True, allow_nan=False)
    return hashlib.sha256(encoded.encode()).hexdigest()


def code_update_changes(body, current):
    """Return requested code changes, treating both blank descriptions as a clear."""
    changes = {}
    for field, value in body.items():
        previous = current[field]
        if field == "Description":
            value = None if value == "" else value
            previous = None if previous == "" else previous
        if previous != value or type(previous) is not type(value):
            changes[field] = value
    return changes


def _calendar(value):
    if value is None:
        return None
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError("Invalid calendar date.")
    return date.fromisoformat(value)


def _matches_identity(row, target):
    return isinstance(row, dict) and all(
        (CONTEXT._response_application_id(row.get(key)) if key in {"ViewApplicationId", "SetId"}
         else row.get(key)) == value for key, value in target.items()
    )


def _nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def _check_uniqueness(evidence, query, target, *, type_update):
    """Check that a separately qualified search covers the exact requested value."""
    if (not isinstance(evidence, dict) or evidence.get("complete") is not True
            or evidence.get("query") != query or not isinstance(evidence.get("matches"), list)):
        return "UNIQUENESS_UNRESOLVED"
    matches = evidence["matches"]
    if not type_update:
        if any(not _matches_identity(row, target) for row in matches):
            return "UNIQUENESS_UNRESOLVED"
        return "DUPLICATE_CODE" if matches else None
    if any(not _matches_identity(row, {"ViewApplicationId": VIEW_ID, "Language": query["Language"]})
           or not _nonblank(row.get("LookupType")) for row in matches):
        return "UNIQUENESS_UNRESOLVED"
    return "DUPLICATE_MEANING" if any(row["LookupType"] != target["LookupType"] for row in matches) else None


def payables_module_issue(evidence, current):
    if not isinstance(evidence, dict):
        return ("I couldn't verify which Payables module this lookup belongs to in the selected Fusion environment. "
                "No changes were made.")
    key, module_type, module_id = (evidence.get(field) for field in ("ModuleKey", "ModuleType", "ModuleId"))
    if not isinstance(key, str) or key not in PAYABLES_MODULE_TYPES or module_type != PAYABLES_MODULE_TYPES[key]:
        return "This lookup is linked to a module that Payables Lookups doesn’t support. No changes were made."
    if (not isinstance(module_id, str) or not module_id or module_id != module_id.strip()
            or len(module_id) > 32 or not _nonblank(evidence.get("source"))):
        return (
            "I couldn't verify the Payables module for this lookup in the selected Fusion environment. No "
            "changes were made."
        )
    if (module_id != current.get("ModuleId")
            or any(field in current and current[field] != value
                   for field, value in (("ModuleKey", key), ("ModuleType", module_type)))):
        return (
            "The lookup's saved module differs from the module verified for this request. No changes were "
            "made."
        )
    return None


def _origin(value):
    try:
        url = urlsplit(value)
        port = 443 if url.port is None else url.port
    except (AttributeError, TypeError, ValueError):
        return None
    if (not isinstance(value, str) or url.scheme != "https" or not url.hostname
            or url.username is not None or url.password is not None or url.path not in ("", "/")
            or url.query or url.fragment or any(char.isspace() for char in value)):
        return None
    return url.hostname, port


def ui_access_issue(evidence, fields):
    """Check the same task UI access rule for both write routes."""
    if (not isinstance(evidence, dict) or evidence.get("operationAllowed") is not True
            or not isinstance(evidence.get("editableFields"), list)
            or not all(isinstance(field, str) for field in evidence["editableFields"])):
        return (
            "I couldn't confirm that your account can make this change in Manage Payables Lookups. No changes "
            "were made."
        )
    locked = fields - set(evidence["editableFields"])
    if locked:
        return (
            f"Your account can't edit these fields in Manage Payables Lookups: {', '.join(sorted(locked))}. No changes were "
            "made."
        )
    return None


def _parent_patch_request(preview, parent, body):
    origin = preview.get("origin")
    if not _origin(origin):
        return None
    links = parent.get("links")
    if not isinstance(links, list):
        return None
    item_links = [link.get("href") for link in links if isinstance(link, dict) and link.get("rel") == "self"]
    if len(item_links) != 1 or not isinstance(item_links[0], str):
        return None
    try:
        url = urlsplit(item_links[0])
        item_key = unquote(url.path.removeprefix(GENERIC_ITEM))
    except ValueError:
        return None
    if (_origin(f"{url.scheme}://{url.netloc}") != _origin(origin) or url.query or url.fragment
            or not url.path.startswith(GENERIC_ITEM) or not item_key or item_key in {".", "..", "describe"}
            or any(char in item_key for char in "/\\?#%") or any(ord(char) < 32 for char in item_key)):
        return None
    return {
        "method": "PATCH", "endpoint": url.path, "origin": origin, "body": body,
        "authenticatedUsername": preview["authenticatedUsername"],
    }


def check_configuration_context(preview, response_pages, *, lookup_type, view_application_id, code_export=None):
    """Validate one normalized change; the selected workflow owns approval and execution."""
    result = {
        "format": FORMAT,
        "task_code": "AP_MANAGE_PAYABLES_LOOKUPS",
        "status": "BLOCKED",
        "core_context": None,
        "operation_policy_validated": False,
        "live_execution_verified": False,
        "write_approved": False,
        "errors": [],
    }

    def fail(code, message, field=None):
        error = CONTEXT._error(code, message)
        if field is not None:
            error["field"] = field
        result["errors"].append(error)
        return result

    if not isinstance(preview, dict):
        return fail("INVALID_PREVIEW", "I couldn't prepare a preview for this lookup change. Please restate the change you want to make.")
    operation, resource = preview.get("operation"), preview.get("resource")
    if (operation, resource) == ("create", "type"):
        return fail("TYPE_CREATE_UNSUPPORTED", (
            "Payables Lookups can update existing Oracle-seeded lookup types. To create a custom Standard "
            "lookup type, use Manage Standard Lookups."
        ))
    if operation == "delete" and resource in ("type", "code"):
        return fail("UNSUPPORTED_OPERATION", f"Payables Lookups does not support deleting lookup {resource}s.")
    if (operation, resource) not in (("update", "type"), ("update", "code"), ("create", "code")):
        return fail("UNSUPPORTED_OPERATION", (
            "You can update an existing lookup type, update an existing lookup code, or add a new lookup "
            "code."
        ))
    if type(view_application_id) is not int or view_application_id != VIEW_ID:
        return fail("PAYABLES_VIEW_REQUIRED", "The Payables lookup task requires view application ID 200. No changes were made.")

    parent_key = {"LookupType": lookup_type, "ViewApplicationId": VIEW_ID}
    target = preview.get("targetKey")
    keys = set(parent_key) | ({"LookupCode", "SetId"} if resource == "code" else set())
    if (not isinstance(target, dict) or set(target) != keys or not _matches_identity(target, parent_key)
            or type(target["ViewApplicationId"]) is not int):
        return fail("OPERATION_SCOPE_MISMATCH", (
            "The requested change doesn't match the selected Payables lookup type and view. Confirm which "
            "lookup type you want to change."
        ))
    if resource == "code":
        code, set_id = target["LookupCode"], target["SetId"]
        if (not AUDIT._exact_code(code) or len(code) > 30
                or type(set_id) is not int or not 0 <= set_id < 10**18):
            return fail("INVALID_CODE_KEY", "Enter a lookup code of 1 to 30 characters and select its Reference Data Set.")

        if operation == "create" and set_id != COMMON_SET_ID:
            return fail("COMMON_SET_REQUIRED", "New Payables lookup codes must use Common Set.", "SetId")

    context = CONTEXT.check_generic_lookup_context(
        response_pages, lookup_type=lookup_type, view_application_id=VIEW_ID)
    result["core_context"] = context
    if context["status"] != "RESOLVED":
        return fail("CORE_CONTEXT_UNRESOLVED", "I couldn't find one exact match for this lookup type in Payables view 200. No changes were made.")
    parent = next(row for page in response_pages for row in page["items"])
    if (parent.get("ApplicationShortName") != "AP"
            or CONTEXT._response_application_id(parent.get("ApplicationId")) != VIEW_ID):
        return fail("PAYABLES_OWNER_REQUIRED", "I couldn't verify that this lookup type belongs to Payables. No changes were made.")
    if parent.get("CreatedBy") != AUDIT.SEED_DATA_USER:
        return fail("SEEDED_PARENT_REQUIRED", "I couldn't verify that Oracle seeded this Payables lookup type. No changes were made.")

    level = context["reference_context"]["CustomizationLevel"]
    if operation == "create" and level == "S":
        return fail("CREATE_POLICY_BLOCKED", "System lookup types do not allow adding codes.")

    body = preview.get("body")
    if not isinstance(body, dict) or not body:
        return fail("INVALID_BODY", "Which fields do you want to change on this lookup? No changes were made.")
    if resource == "code" and body.keys() & REFERENCE_SET_FIELDS:
        if operation == "update":
            return fail("CODE_REFERENCE_SET_IMMUTABLE",
                        "Reference Data Set is read-only on existing Payables lookup codes.", "SetId")
        return fail("COMMON_SET_REQUIRED", "Select Common Set as the Reference Data Set when adding a new Payables lookup code.", "SetId")
    unsupported_fields = body.keys() - (TYPE_FIELDS if resource == "type" else CODE_FIELDS)
    if unsupported_fields:
        names = ", ".join(json.dumps(field) for field in sorted(unsupported_fields))
        return fail("UNSUPPORTED_FIELD", f"The request cannot change {names}. No changes were prepared.")
    body = dict(body)
    defaults = {}
    if operation == "create":
        if "Meaning" not in body:
            return fail("MEANING_REQUIRED", "Enter a Meaning for the new lookup code.", "Meaning")
        if "EnabledFlag" not in body:
            body["EnabledFlag"] = defaults["EnabledFlag"] = "Y"

    reference_set_code = COMMON_SET_CODE
    current = preview.get("currentResource") if resource == "code" else parent
    if operation == "update":
        if not _matches_identity(current, target):
            message = "I couldn't verify the current values for this lookup. No changes were made."
            if resource == "code":
                message = ((
                    "I couldn't verify this lookup code and its Reference Data Set for import. You can make "
                    "the change in Manage Payables Lookups if the field is editable."
                ))
            return fail("CURRENT_RESOURCE_UNRESOLVED", message)
        if resource == "code":
            if set_id != COMMON_SET_ID:
                reference_set_code = current.get("SetCode")
                if (not _nonblank(reference_set_code) or reference_set_code != reference_set_code.strip()
                        or reference_set_code == COMMON_SET_CODE):
                    return fail("CURRENT_REFERENCE_SET_UNRESOLVED",
                                (
                                    "I couldn't verify the lookup code's current Reference Data Set. No "
                                    "changes were made."
                                ), "SetCode")
            elif current.get("SetCode", COMMON_SET_CODE) != COMMON_SET_CODE:
                return fail("CURRENT_REFERENCE_SET_UNRESOLVED",
                            (
                                "The lookup code's reference set details do not agree with Common Set. No "
                                "changes were made."
                            ), "SetCode")
            if code_export is None:
                return fail("FSM_DATA_EXPORT_REQUIRED",
                            (
                                "Provide the current Manage Payables Lookups FSM data export from this Fusion "
                                "environment so I can check whether the code can be updated."
                            ))
            export_key = (lookup_type, str(VIEW_ID), code, reference_set_code)
            exported_updaters = code_export.updaters.get(export_key, [])
            if not exported_updaters:
                return fail("FSM_CODE_NOT_EXPORTED",
                            (
                                "The current Manage Payables Lookups export doesn't include this exact code "
                                "and Reference Data Set. I can't update it by import. You can make the change "
                                "in Manage Payables Lookups if the field is editable."
                            ))
            if len(exported_updaters) != 1:
                return fail("FSM_CODE_EXPORT_AMBIGUOUS",
                            (
                                "The export contains more than one row for this lookup code and Reference "
                                "Data Set. I couldn't identify a unique row to update."
                            ))
            exported_updater = exported_updaters[0]
            if not _nonblank(exported_updater):
                return fail("FSM_CODE_EXPORT_UPDATER_MISSING",
                            (
                                "The FSM export is missing LastUpdatedBy for this lookup code. I can't update "
                                "it by import. You can make the change in Manage Payables Lookups if the "
                                "field is editable."
                            ), "LastUpdatedBy")
            last_updater = current.get("LastUpdatedBy")
            if not _nonblank(last_updater) or last_updater != last_updater.strip():
                return fail("CODE_LAST_UPDATER_UNRESOLVED",
                            (
                                "I couldn't verify who last updated this lookup code. I can't update it by "
                                "import. You can make the change in Manage Payables Lookups if the field is "
                                "editable."
                            ), "LastUpdatedBy")
            if last_updater == AUDIT.SEED_DATA_USER:
                return fail("FSM_SEED_CODE_UPDATE_BLOCKED",
                            (
                                "Oracle seed data last updated this lookup code, so it can't be updated by "
                                "import. You can make the change in Manage Payables Lookups if the field is "
                                "editable."
                            ), "LastUpdatedBy")
            if exported_updater == AUDIT.SEED_DATA_USER:
                return fail("FSM_SEED_CODE_UPDATE_BLOCKED",
                            (
                                "The export shows that Oracle seed data last updated this lookup code, so it "
                                "can't be updated by import. You can make the change in Manage Payables "
                                "Lookups if the field is editable."
                            ), "LastUpdatedBy")
            if exported_updater != last_updater:
                return fail("FSM_CODE_EXPORT_UPDATER_MISMATCH",
                            (
                                "The export and the saved lookup code show different values for "
                                "LastUpdatedBy. Get a fresh export before trying the update again."
                            ), "LastUpdatedBy")
            result["data_export_sha256"] = code_export.sha256
        missing_fields = body.keys() - current.keys()
        if missing_fields:
            for field in sorted(missing_fields):
                fail("CURRENT_RESOURCE_UNRESOLVED", f"I couldn't verify the current value of {field}. No changes were made.", field)
            return result
        if resource == "code":
            changed = code_update_changes(body, current)
        else:
            changed = {field: value for field, value in body.items() if current[field] != value
                       or type(current[field]) is not type(value)}
        text_fields = body.keys() & TYPE_FIELDS
        if resource == "code" and text_fields:
            label = " and ".join(field for field in ("Meaning", "Description") if field in text_fields)
            translations = code_export.translations.get(export_key)
            languages = sorted(translations) if translations else []
            if not languages:
                return fail("CODE_TEXT_LANGUAGES_UNVERIFIED", (
                    f"I couldn't verify the saved {label} languages for this code and Reference Data Set. "
                    "Get a fresh Manage Payables Lookups data export. No changes were made."
                ), label)
            result["text_languages"] = languages
            legacy_selection = preview.get("meaningLanguage")
            selection = preview.get("textLanguage", legacy_selection)
            if legacy_selection is not None and legacy_selection != selection:
                return fail("CODE_TEXT_LANGUAGE_CONFLICT", (
                    "Choose one language for the requested lookup text changes in this import. "
                    "No changes were made."
                ), label)
            options = ", ".join(languages)
            if len(languages) > 1 and selection is None:
                return fail("CODE_TEXT_LANGUAGE_REQUIRED", (
                    f"Which language should I change the {label} for? This code has {options}. "
                    f"Choose a language or confirm a shared {label} change across all languages. "
                    "No changes were made."
                ), label)
            if selection is not None and selection != "all" and selection not in languages:
                return fail("CODE_TEXT_LANGUAGE_INVALID", (
                    f"Choose one of the saved languages ({options}) or confirm a shared {label} change "
                    "across all languages. No changes were made."
                ), label)
            if selection not in (None, "all"):
                source = FSM_CSV.exported_text_source_language(code_export, export_key, text_fields)
                if source is None:
                    return fail("CODE_TEXT_SOURCE_UNVERIFIED", (
                        f"I couldn't verify which source language matches the exported {label}. Get a "
                        "fresh Manage Payables Lookups data export. No changes were made."
                    ), label)
                if selection != source:
                    return fail("CODE_TEXT_LANGUAGE_FSM_UNSUPPORTED", (
                        f"The exported {label} uses source language {source}. For a change just to "
                        f"{selection}, use the translation option in Manage Payables Lookups if your "
                        "account can edit it. No changes were made."
                    ), label)
                for field in sorted(text_fields):
                    saved = translations[selection][field]
                    if code_update_changes({field: saved}, current):
                        return fail("CODE_TEXT_BASELINE_MISMATCH", (
                            f"The current {field} doesn't match the {selection} row in the export. Review "
                            f"the code in {selection} before importing. No changes were made."
                        ), field)
                result["selected_text_language"] = selection
        if not changed:
            return fail("NO_CHANGES", "The requested values are already saved.")
    else:
        changed = body

    if operation == "update" and changed.keys() & LIFECYCLE_FIELDS:
        if level == "S":
            return fail("CODE_LIFECYCLE_BLOCKED", "System codes do not allow changes to Enabled or active dates.")
        if level == "E":
            permission_problem = ui_access_issue(preview.get("uiAccess"), changed.keys() & LIFECYCLE_FIELDS)
            if permission_problem:
                return fail("CODE_UI_ACCESS_BLOCKED", permission_problem)

    for field, value in body.items():
        if field in LENGTHS:
            if value is None and field == "Description":
                continue
            if field == "Meaning" and (value is None or (isinstance(value, str) and not value.strip())):
                return fail("INVALID_STRING", "Meaning is required. Enter a Meaning and try again.", field)
            if not isinstance(value, str):
                return fail("INVALID_STRING", f"{field} must be text. Enter a value and try again.", field)
            limit = LENGTHS[field]
            length = len(value)
            if length > limit:
                return fail("INVALID_STRING", f"{field} can be at most {limit} characters. You entered {length}. "
                            "Shorten it and try again. No changes were made.", field)
        elif field == "EnabledFlag" and value not in ("Y", "N"):
            return fail("INVALID_ENABLED_FLAG", "Choose Yes or No for Enabled.", field)
        elif field == "DisplaySequence" and value is not None and (type(value) is not int or abs(value) >= 10**18):
            return fail("INVALID_SEQUENCE", "Display Sequence must be a whole number of up to 18 digits or blank.", field)

    date_fields = ("StartDateActive", "EndDateActive")
    if operation == "create" or changed.keys() & set(date_fields):
        if operation == "update" and any(field not in changed and field not in current for field in date_fields):
            return fail("CURRENT_DATES_UNRESOLVED", (
                "I need both the current Start Date and End Date to check the new date range. No changes were "
                "made."
            ))
        try:
            start, end = (_calendar(changed.get(field, current.get(field) if operation == "update" else None))
                          for field in date_fields)
        except ValueError:
            return fail("INVALID_DATE", "Enter a valid date in YYYY-MM-DD format or explicitly ask to clear the date.")
        if start is not None and end is not None and start > end:
            return fail("DATE_ORDER", "End Date must be on or after Start Date.")

    type_meaning = resource == "type" and "Meaning" in changed
    if type_meaning or operation == "create":
        if type_meaning:
            language = preview.get("language")
            if not _nonblank(language) or language.strip() != language:
                return fail("LANGUAGE_REQUIRED", "Which language's Meaning do you want to change?")
            query = {"Meaning": changed["Meaning"], "ViewApplicationId": VIEW_ID, "Language": language}
        else:
            query = target
        problem = _check_uniqueness(preview.get("uniquenessEvidence"), query, target, type_update=type_meaning)
        if problem:
            if problem == "DUPLICATE_MEANING":
                return fail(problem, "Another lookup type already uses this Meaning in the selected view and language. "
                            "Choose a different Meaning. No changes were made.")
            if type_meaning:
                return fail(problem, "I couldn't confirm that this Meaning is available in the selected view and language. "
                            "No changes were made.")
            code = json.dumps(target["LookupCode"], ensure_ascii=False)
            location = f'in Common Set under {json.dumps(lookup_type, ensure_ascii=False)}'
            if problem == "DUPLICATE_CODE":
                return fail(problem, f"Lookup code {code} already exists {location}. No code was added.")
            return fail(problem, f"I couldn't verify whether lookup code {code} already exists {location}. "
                        "No code was added.")

    try:
        preview_sha256 = _digest(preview)
        prepared_body_sha256 = _digest(changed)
    except (ValueError, TypeError, RecursionError):
        return fail("INVALID_JSON_VALUE", "I couldn't prepare a valid preview for this change. Please restate the values you want to save.")
    if resource == "type":
        permission_problem = ui_access_issue(preview.get("uiAccess"), changed.keys())
        if permission_problem:
            return fail("PATCH_UI_ACCESS_BLOCKED", permission_problem)
        username = preview.get("authenticatedUsername")
        if not _nonblank(username) or username != username.strip():
            return fail("PATCH_ACTOR_REQUIRED", "I couldn't verify the Fusion account making this lookup type change. No changes were made.")
        module_problem = payables_module_issue(preview.get("moduleEvidence"), parent)
        if module_problem:
            return fail("PATCH_MODULE_UNRESOLVED", module_problem, "ModuleId")
        request = _parent_patch_request(preview, parent, changed)
        if request is None:
            return fail("PATCH_TARGET_UNRESOLVED", (
                "I couldn't verify that the selected lookup type link belongs to this Fusion environment. No "
                "changes were made."
            ))
        result["core_request"] = request
        result["required_route"] = "core.fusion-api.apps-common.lookups"
    else:
        result["required_route"] = "core.data-loader"
        result["reference_set_code"] = reference_set_code
        if operation == "create":
            result["csv_defaults"] = CODE_CREATE_CSV_DEFAULTS.copy()
    result["preview_sha256"] = preview_sha256
    result["prepared_body_sha256"] = prepared_body_sha256
    result["defaults_applied"] = defaults
    result["operation_policy_validated"] = True
    result["status"] = "PASSED"
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--preview", required=True, type=Path)
    parser.add_argument("--lookup-type", required=True)
    parser.add_argument("--view-application-id", required=True, type=int)
    parser.add_argument("--response-page", action="append", default=[], type=Path)
    parser.add_argument("--data-export", type=Path, help="Original Manage Payables Lookups data export for code updates")
    parser.add_argument("--target-context", type=Path, help="Verified Fusion environment and release for the data export")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--project-id", help="Selected implementation project, required with --output")
    args = parser.parse_args(argv)

    def read_json(value):
        return json.loads(value.decode("utf-8"), object_pairs_hook=CONTEXT._unique_json_object,
                          parse_constant=CONTEXT._invalid_json_constant)

    try:
        raw_preview = args.preview.read_bytes()
        preview = read_json(raw_preview)
        raw_pages = [path.read_bytes() for path in args.response_page]
        code_export = None
        export_error = None
        if args.data_export:
            target = read_json(args.target_context.read_bytes()) if args.target_context else None
            content = args.data_export.read_bytes()
            try:
                code_export = FSM_CSV.read_code_export(content, target)
            except ValueError as exc:
                export_error = CONTEXT._error("FSM_DATA_EXPORT_INVALID", str(exc))
        if export_error:
            result = {"format": FORMAT, "status": "BLOCKED", "live_execution_verified": False,
                      "write_approved": False, "errors": [export_error]}
        else:
            result = check_configuration_context(
                preview, [read_json(value) for value in raw_pages], lookup_type=args.lookup_type,
                view_application_id=args.view_application_id, code_export=code_export,
            )
        result["artifact_sha256"] = {"preview": hashlib.sha256(raw_preview).hexdigest(),
                                     "response_pages": [hashlib.sha256(value).hexdigest() for value in raw_pages]}
    except (OSError, UnicodeError, ValueError, TypeError, RecursionError) as exc:
        error = (CONTEXT._error("INPUT_ARTIFACT_UNREADABLE", "I couldn't open the saved preview or lookup details. Prepare a fresh preview before retrying.", "artifact_persistence")
                 if isinstance(exc, OSError) else
                 CONTEXT._error("INPUT_ARTIFACT_INVALID", (
                     "The saved preview or lookup details contain invalid JSON. Prepare a fresh preview "
                     "before retrying."
                 )))
        result = {"format": FORMAT, "status": "BLOCKED", "live_execution_verified": False,
                  "write_approved": False, "errors": [error]}

    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        try:
            CONTEXT.write_receipt(args.project_id, args.output, rendered)
        except (OSError, ValueError):
            result["status"] = "BLOCKED"
            result["errors"].append(CONTEXT._error("OUTPUT_WRITE_FAILED", (
                "I couldn't save the validation result. Select the project and a new file name in its "
                "artifacts folder."
            ), "artifact_persistence"))
            print(json.dumps(result, indent=2, sort_keys=True))
            return 1
    else:
        print(rendered, end="")
    return 0 if result["status"] == "PASSED" else 1


if __name__ == "__main__":
    sys.exit(main())
