#!/usr/bin/env python3
"""Validate a Payables REST preview against saved Generic lookup context.

No HTTP calls or approval decisions occur here. The invoking workflow owns
current environment, privilege, response provenance and resource-link checks.
"""

from __future__ import annotations

import argparse
from datetime import date
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import sys


CONTEXT_PATH = Path(__file__).with_name("generic_lookup_context.py")
spec = importlib.util.spec_from_file_location("payables_generic_lookup_context", CONTEXT_PATH)
if spec is None or spec.loader is None:
    raise RuntimeError("Payables Generic lookup context provider is unavailable.")
CONTEXT = importlib.util.module_from_spec(spec)
spec.loader.exec_module(CONTEXT)

CODE_FIELDS = {"Meaning", "Description", "EnabledFlag", "StartDateActive",
               "EndDateActive", "DisplaySequence", "Tag"}
TYPE_FIELDS = {"Meaning", "Description", "ModuleId"}
NULLABLE = {"Description", "Tag", "StartDateActive", "EndDateActive", "DisplaySequence"}
LENGTHS = {"Meaning": 80, "Description": 240, "Tag": 150, "LookupCode": 30,
           "LookupType": 30, "ModuleId": 32}


def _error(code, message, failure_class="input_validation"):
    return {"code": code, "message": message, "failure_class": failure_class}


def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(",", ":"),
                                     ensure_ascii=True, allow_nan=False).encode()).hexdigest()


def _calendar(value):
    if value is None:
        return None
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise ValueError("Invalid calendar date.")
    return date.fromisoformat(value)


def check_configuration_context(preview, response_pages, *, lookup_type, view_application_id):
    """Return policy results, without asserting live eligibility or approval."""
    result = {
        "format": "ap-payables-lookup-rest-context-v2",
        "task_code": "AP_MANAGE_PAYABLES_LOOKUPS",
        "status": "BLOCKED",
        "core_context": None,
        "operation_policy_validated": False,
        "live_execution_verified": False,
        "write_approved": False,
        "errors": [],
        "remaining_workflow_checks": [],
    }

    def fail(code, message, field=None):
        error = _error(code, message)
        if field is not None:
            error["field"] = field
        result["errors"].append(error)
        return result

    if not isinstance(preview, dict):
        return fail("INVALID_PREVIEW", "A JSON REST preview object is required.")
    operation, resource = preview.get("operation"), preview.get("resource")
    if operation == "update" and resource == "code":
        return fail("CODE_UPDATE_UNSUPPORTED", "Lookup-code updates are not supported by this Payables skill.")
    if operation not in ("create", "update") or resource not in ("type", "code"):
        return fail("UNSUPPORTED_OPERATION", "Select lookup type/code creation or an existing lookup-type update.")
    try:
        preview_digest = _digest(preview)
    except (ValueError, TypeError, RecursionError):
        return fail("INVALID_JSON_VALUE", "The preview must contain only valid JSON values.")
    type_create = operation == "create" and resource == "type"
    context_check = CONTEXT.check_generic_lookup_absence if type_create else CONTEXT.check_generic_lookup_context
    context = context_check(
        response_pages, lookup_type=lookup_type, view_application_id=view_application_id)
    result["core_context"] = context
    result["remaining_workflow_checks"] = [
        "Current environment, privileges and response provenance/freshness",
        "Payables application/module eligibility and exact returned resource links",
        ("Exact type/view absence query and current Payables taxonomy module provenance"
         if type_create else "Resource association with the selected parent"
         + (" and current create collision check"
            if operation == "create" and resource == "code" and view_application_id != 200 else "")),
        "Authoritative provenance of any module evidence",
        "Exact request preview, mutation approval and fresh GET verification",
    ]
    if type_create and context["status"] != "ABSENT":
        return fail("TYPE_ABSENCE_UNRESOLVED", "Require a complete empty exact type/view query; resolve collisions or evidence errors before create.")
    if not type_create and context["status"] != "RESOLVED":
        return fail("CORE_CONTEXT_UNRESOLVED", "Resolve one exact known parent configuration with the task context helper.")
    target = preview.get("targetKey")
    keys = {"LookupType", "ViewApplicationId"} | ({"LookupCode"} if resource == "code" else set())
    if (not isinstance(target, dict) or set(target) != keys
            or target.get("LookupType") != lookup_type
            or type(target.get("ViewApplicationId")) is not int
            or target["ViewApplicationId"] != view_application_id
            or (resource == "code" and (not isinstance(target.get("LookupCode"), str)
                                       or not target["LookupCode"]))):
        return fail("OPERATION_SCOPE_MISMATCH", "Use the exact type/view and code identity for this REST resource.")
    if operation == "create" and resource == "code" and view_application_id == 200:
        result["required_route"] = "core.data-loader"
        return fail(
            "FSM_IMPORT_REQUIRED",
            "Lookup-code creation in view 200 requires Core Data Loader's approved FSM task CSV import workflow; direct lookup REST creation is prohibited.",
            "ViewApplicationId",
        )
    body = preview.get("body")
    if not isinstance(body, dict) or not body:
        return fail("INVALID_BODY", "A nonempty proposed REST body is required.")
    allowed = CODE_FIELDS if resource == "code" else TYPE_FIELDS
    if operation == "create":
        allowed = allowed | ({"LookupType", "ViewApplicationId", "CustomizationLevel"}
                             if type_create else {"LookupCode", "ViewApplicationId"})
    if set(body) - allowed:
        return fail("UNSUPPORTED_FIELD", "The body contains an unselected, immutable or unsupported field.")
    body = dict(body)
    defaults = {}
    if operation == "create":
        identity_field = "LookupType" if type_create else "LookupCode"
        if body.get(identity_field) != target[identity_field] or type(body.get("ViewApplicationId")) is not int or body["ViewApplicationId"] != view_application_id:
            return fail("CREATE_IDENTITY_MISMATCH", "Create body identity must match the selected target.")
        if "Meaning" not in body:
            return fail("MEANING_REQUIRED", "Supply Meaning for a new lookup type or code.")
        if type_create:
            if abs(body["ViewApplicationId"]) >= 10**18:
                return fail("INVALID_VIEW_APPLICATION_ID", "ViewApplicationId must fit the documented precision 18.", "ViewApplicationId")
            if "ModuleId" not in body:
                return fail("MODULE_REQUIRED", "Supply the validated Payables ModuleId for type creation.", "ModuleId")
            if "CustomizationLevel" not in body:
                body["CustomizationLevel"] = "U"
                defaults["CustomizationLevel"] = "U"
            if body["CustomizationLevel"] != "U":
                return fail("TYPE_CREATE_POLICY_BLOCKED", "This task creates customer User types; Extensible/System type authoring is not selected.", "CustomizationLevel")
        elif "EnabledFlag" not in body:
            body["EnabledFlag"] = "Y"
            defaults["EnabledFlag"] = "Y"

    for field, value in body.items():
        if value is None:
            if field not in NULLABLE:
                return fail("REQUIRED_VALUE", "A nonnullable field cannot be cleared.", field)
            continue
        if field in LENGTHS:
            if not isinstance(value, str) or len(value) > LENGTHS[field] or (field in {"Meaning", "LookupCode", "LookupType", "ModuleId"} and not value):
                return fail("INVALID_STRING", "A string field fails its requiredness or REST length contract.", field)
        elif field == "EnabledFlag":
            if value not in ("Y", "N"):
                return fail("INVALID_ENABLED_FLAG", "EnabledFlag must be the exact string Y or N.", field)
        elif field == "DisplaySequence":
            if type(value) is not int or abs(value) >= 10**18:
                return fail("INVALID_SEQUENCE", "DisplaySequence must be an integer within its documented precision.", field)
        elif field in {"StartDateActive", "EndDateActive"}:
            try:
                _calendar(value)
            except ValueError:
                return fail("INVALID_DATE", "Use a valid ISO calendar date or an explicit nullable clear.", field)

    current = {}
    if operation == "update":
        current = preview.get("currentResource")
        if (not isinstance(current, dict)
                or type(current.get("ViewApplicationId")) is not int
                or current["ViewApplicationId"] != view_application_id
                or current.get("LookupType") != target["LookupType"]):
            return fail("CURRENT_RESOURCE_MISMATCH", "Supply the exact current lookup-type resource.")
        if any(field not in current for field in body):
            return fail("CURRENT_VALUES_MISSING", "Read every requested field before computing the change.")
    changed = set(body) if operation == "create" else {
        field for field in body if body[field] != current[field]}
    level = body["CustomizationLevel"] if type_create else context["reference_context"]["CustomizationLevel"]
    if resource == "type" and operation == "update" and current.get("CustomizationLevel") != level:
        return fail("CONFIGURATION_CONFLICT", "Current resource and resolved parent context must agree on configuration.")
    if operation == "create" and level not in ("U", "E"):
        return fail("CREATE_POLICY_BLOCKED", "Code creation requires a User or Extensible parent.")
    if "ModuleId" in changed and level != "U":
        return fail("CONFIGURATION_POLICY_BLOCKED", "A ModuleId change requires User configuration.")
    if "ModuleId" in changed:
        receipt = preview.get("moduleEvidence")
        if (not isinstance(receipt, dict) or receipt.get("ModuleId") != body["ModuleId"]
                or not isinstance(receipt.get("evidence"), str) or not receipt["evidence"].strip()):
            return fail("MODULE_EVIDENCE_MISSING", "Bind current authoritative module evidence to the exact new ModuleId.")
        if type_create and (receipt.get("moduleName") != "AP"
                            or receipt.get("moduleKey") != "AP"
                            or receipt.get("moduleType") != "APPLICATION"
                            or receipt.get("alternativeId") != "200"):
            return fail("PAYABLES_MODULE_REQUIRED", "Type creation requires the authoritative AP application taxonomy node, separately from the selected view.")
    if resource == "code":
        start, end = (_calendar(body.get(field)) for field in ("StartDateActive", "EndDateActive"))
        if start is not None and end is not None and start > end:
            return fail("DATE_ORDER", "StartDateActive must not exceed EndDateActive.")
    try:
        result["preview_sha256"] = preview_digest
        result["prepared_body_sha256"] = _digest(body)
    except (ValueError, TypeError):
        return fail("INVALID_JSON_VALUE", "The preview must contain only valid JSON values.")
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
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        def read_json(value):
            return json.loads(value.decode("utf-8"), object_pairs_hook=CONTEXT._unique_json_object,
                              parse_constant=CONTEXT._invalid_json_constant)

        raw_preview = args.preview.read_bytes()
        preview = read_json(raw_preview)
        code_update = isinstance(preview, dict) and preview.get("operation") == "update" and preview.get("resource") == "code"
        raw_pages = [] if code_update else [path.read_bytes() for path in args.response_page]
        response_pages = [read_json(value) for value in raw_pages]
        result = check_configuration_context(preview, response_pages, lookup_type=args.lookup_type,
                                             view_application_id=args.view_application_id)
        result["artifact_sha256"] = {"preview": hashlib.sha256(raw_preview).hexdigest(),
                                    "response_pages": [hashlib.sha256(value).hexdigest() for value in raw_pages]}
    except OSError:
        result = {"format": "ap-payables-lookup-rest-context-v2", "status": "BLOCKED",
                  "live_execution_verified": False, "write_approved": False,
                  "errors": [_error("INPUT_ARTIFACT_UNREADABLE", "Use readable preview and response-page files.", "artifact_persistence")]}
    except (UnicodeError, ValueError, TypeError, RecursionError):
        result = {"format": "ap-payables-lookup-rest-context-v2", "status": "BLOCKED",
                  "live_execution_verified": False, "write_approved": False,
                  "errors": [_error("INPUT_ARTIFACT_INVALID", "Read a valid REST preview and unambiguous JSON response pages.")]}
    rendered = json.dumps(result, indent=2, sort_keys=True) + "\n"
    if args.output:
        try:
            with args.output.open("x", encoding="utf-8") as output:
                output.write(rendered)
        except OSError:
            result["status"] = "BLOCKED"
            result["errors"].append(_error("OUTPUT_WRITE_FAILED", "Use a new writable evidence destination.", "artifact_persistence"))
            print(json.dumps(result, indent=2, sort_keys=True))
            return 1
    else:
        print(rendered, end="")
    return 0 if result["status"] == "PASSED" else 1


if __name__ == "__main__":
    sys.exit(main())
