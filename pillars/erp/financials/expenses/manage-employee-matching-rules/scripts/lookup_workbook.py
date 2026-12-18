#!/usr/bin/env python3
"""Generate and preflight employee matching workbooks with a fresh Fusion lookup."""

import argparse
import base64
from datetime import date, datetime, time
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit
from xml.etree import ElementTree
from xml.parsers.expat import ExpatError
from zipfile import BadZipFile

ROOT = Path(__file__).resolve().parents[1]
REPO = ROOT.parents[4]
sys.path.insert(0, str(ROOT.parent / "scripts"))
sys.path.insert(0, str(REPO / "core/auth/fusion-oauth-authentication/scripts"))
sys.path.insert(0, str(REPO / "core/fusion-api/rest-api-client/scripts"))
from artifact_publication import publish_files
import fusion_auth as auth
import rest_client_common as rest
from workbook_runtime import read_package

SHEET = "Employee Matching Rules"
REFERENCE = "Lookup Values"
HEADERS = ("Existing Lookup Code", "Meaning", "Description", "Display Sequence")
LEGACY_HEADERS = ("New Lookup Code", *HEADERS, "Enabled", "Start Date", "End Date", "Tag")
FIELDS = (
    "LookupCode", "Meaning", "Description", "DisplaySequence",
    "EnabledFlag", "StartDateActive", "EndDateActive", "Tag",
)
LOOKUP_TYPE = "EXM_EMP_MATCH_RULE"
LOOKUP = f"/fscmRestApi/resources/11.13.18.05/standardLookups/{LOOKUP_TYPE}"
TASK = "EXM_MANAGE_EMPLOYEE_MATCHING_RULES"
LAST_ROW = 504
TEMPLATE = ROOT / "assets" / "ManageEmployeeMatchingRules_Input.xlsx"


def environment_id(props, environment):
    target = urlsplit(props.get("restBaseUrl", ""))
    if (props.get("environment") != environment or target.scheme != "https" or not target.hostname
            or target.username or target.password or target.port not in (None, 443)
            or target.path not in ("", "/") or target.query or target.fragment):
        raise ValueError("The selected environment and Fusion HTTPS profile must match.")
    return sha256(f"{target.hostname}:{target.port or 443}".encode()).hexdigest()


def text_value(value, label, limit):
    if not isinstance(value, str) or len(value) > limit or not value.strip():
        raise ValueError(f"{label} must be nonblank text of up to {limit} characters.")
    if any(ord(char) < 32 and char not in "\t\n\r" for char in value):
        raise ValueError(f"{label} contains a control character.")
    return value


def code_value(value):
    value = text_value(value, "Lookup code", 30)
    if value != value.strip() or any(char.isspace() for char in value):
        raise ValueError("Enter the exact lookup code as text without spaces.")
    return value


def date_value(value):
    if isinstance(value, datetime):
        if value.time() != time.min or value.tzinfo:
            raise ValueError("Enter a date without a time.")
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    if isinstance(value, str):
        try:
            if date.fromisoformat(value).isoformat() == value:
                return value
        except ValueError:
            pass
    raise ValueError("Enter an Excel date or YYYY-MM-DD.")


def validate_interval(start, end):
    if start and end and end < start:
        raise ValueError("End Date must be on or after Start Date.")


def index_inventory(get_page):
    inventory, offset = {}, 0
    while True:
        page = get_page(offset)
        if not isinstance(page, dict):
            raise ValueError("Invalid lookup collection response.")
        items, count, more = (page.get(name) for name in ("items", "count", "hasMore"))
        if (not isinstance(items, list) or type(count) is not int or count != len(items)
                or type(page.get("offset")) is not int or page["offset"] != offset
                or not isinstance(more, bool) or (more and not count)):
            raise ValueError("Lookup pagination is incomplete or malformed.")
        for item in items:
            if not isinstance(item, dict) or any(field not in item for field in FIELDS):
                raise ValueError("Lookup response omitted required fields.")
            code = code_value(item["LookupCode"])
            if code in inventory:
                raise ValueError("The target lookup returned a duplicate code.")
            text_value(item["Meaning"], "Meaning", 80)
            if item["EnabledFlag"] not in ("Y", "N"):
                raise ValueError("Lookup response returned an invalid enabled flag.")
            start, end = (date_value(item[f]) if item[f] is not None else None
                          for f in ("StartDateActive", "EndDateActive"))
            validate_interval(start, end)
            inventory[code] = {field: item[field] for field in FIELDS}
        if not more:
            return inventory
        offset += count
        if offset >= 100_000:
            raise ValueError("Lookup collection exceeds the workbook capacity.")


def live_inventory(props):
    try:
        token = auth.load_cached_access_token(props, auth.token_cache_path(props, "auto"))
        if not token:
            raise ValueError("No current session.")
        bound = auth.BoundAccessToken(token, auth.request_context(props))
    except (OSError, RuntimeError, ValueError):
        raise ValueError("Resolve the selected project's approved Fusion session before reading lookups.") from None

    def read(endpoint, fields, **parameters):
        query = {"onlyData": "true", "fields": ",".join(fields), **parameters}
        try:
            content, _, status = rest.request_bytes(
                props, rest.build_url(props, endpoint, query), method="GET",
                access_token=bound, headers={"REST-Framework-Version": "9"}, json_body=None, timeout=30,
            )
            if status != 200:
                raise ValueError("Unexpected lookup status.")
            return json.loads(content)
        except (OSError, RuntimeError, ValueError):
            raise ValueError("Fusion lookup is unavailable. Check the selected connection and lookup privileges.") from None

    lookup = read(LOOKUP, ("LookupType", "CustomizationLevel"))
    if (not isinstance(lookup, dict) or lookup.get("LookupType") != LOOKUP_TYPE
            or lookup.get("CustomizationLevel") not in ("S", "E", "U")):
        raise ValueError("Fusion did not return the exact lookup and a recognized configuration level.")
    inventory = index_inventory(lambda offset: read(
        LOOKUP + "/child/lookupCodes", FIELDS, limit="100", offset=str(offset)))
    return lookup["CustomizationLevel"], inventory


def load_workbook(path):
    if path.suffix.lower() != ".xlsx" or path.stat().st_size > 25_000_000:
        raise ValueError("Use an XLSX workbook under 25 MB.")
    payload = path.read_bytes()
    try:
        workbook = read_package(base64.b64encode(payload), reject_external=True)
    except (BadZipFile, KeyError, ExpatError, ElementTree.ParseError, OSError) as exc:
        raise ValueError("The XLSX package is incomplete or invalid.") from exc
    if workbook.sheetnames != [SHEET, REFERENCE]:
        raise ValueError("Use the Employee Matching Rules workbook with its Lookup Values sheet.")
    return workbook


def present(value):
    return value is not None and (not isinstance(value, str) or bool(value.strip()))


def parse_workbook(workbook, inventory, level):
    if level not in ("S", "E", "U"):
        raise ValueError("The lookup configuration level could not be verified.")
    sheet = workbook[SHEET]
    headers = tuple(cell.value for cell in sheet[4])
    if sheet.max_row > LAST_ROW or headers not in (HEADERS, LEGACY_HEADERS):
        raise ValueError("Use the unchanged workbook headers and enter values in rows 5 through 504.")
    legacy = headers == LEGACY_HEADERS
    issues, rows, seen = [], [], set()
    for row in sheet.iter_rows(min_row=5, max_col=len(headers)):
        row_number = row[0].row
        try:
            if any(cell.data_type in {"f", "e"} for cell in row):
                raise ValueError("Replace formulas and Excel errors with literal values.")
            values = [cell.value for cell in row]
            if not any(present(value) for value in values):
                continue
            if not legacy:
                if not present(values[0]):
                    raise ValueError("Select an Existing Lookup Code.")
                values = (None, *values, None, None, None, None)
            new, existing, meaning, description, sequence, enabled, start, end, tag = values
            if present(new):
                raise ValueError("This task only updates existing codes. Select an Existing Lookup Code.")
            if any(present(value) for value in (enabled, start, end, tag)):
                raise ValueError("Leave Enabled, Start Date, End Date, and Tag blank.")
            code = code_value(existing)
            if code in seen:
                raise ValueError("This lookup code appears more than once in the workbook.")
            seen.add(code)
            if code not in inventory:
                raise ValueError("This existing code is missing from the target lookup.")
            changes = {}
            for field, value, limit in (("Meaning", meaning, 80), ("Description", description, 240)):
                if present(value):
                    changes[field] = text_value(value, field, limit)
            if present(sequence):
                if type(sequence) is not int or abs(sequence) >= 10**15:
                    raise ValueError("Display Sequence must be a whole Excel number of up to 15 digits.")
                changes["DisplaySequence"] = sequence
            if not changes:
                raise ValueError("Enter at least one value to update.")
            rows.append({"row": row_number, "operation": "update",
                         "lookupCode": code, "fields": changes})
        except (TypeError, ValueError) as exc:
            issues.append({"row": row_number, "message": str(exc)})
    return rows, issues


def render_template(inventory, target_id):
    from openpyxl.workbook.defined_name import DefinedName
    from openpyxl.worksheet.datavalidation import DataValidation

    workbook = load_workbook(TEMPLATE)
    sheet, reference = workbook[SHEET], workbook[REFERENCE]
    reference["D1"] = "Environment identity"
    reference["D2"] = target_id
    reference.column_dimensions["D"].hidden = True
    sheet["A3"] = "Leave any field blank to preserve its current value."
    reference["A3"] = "Use the code in Existing Lookup Code." if inventory else "The target lookup currently has no entries."
    for number, (code, item) in enumerate(sorted(inventory.items()), 5):
        for col, value in ((1, code), (2, item["Meaning"])):
            cell = reference.cell(number, col, value)
            cell.data_type = "s"
    if inventory:
        workbook.defined_names.add(
            DefinedName("EmployeeMatchingRuleCodes", attr_text=f"'{REFERENCE}'!$A$5:$A${4 + len(inventory)}")
        )
        validation = DataValidation(type="list", formula1="EmployeeMatchingRuleCodes", allow_blank=True,
                                    showErrorMessage=True, errorStyle="stop", error="Select an existing code from the list.")
        sheet.add_data_validation(validation)
        validation.add(f"A5:A{LAST_ROW}")
    payload = BytesIO()
    workbook.save(payload)
    return payload.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    template = commands.add_parser("template", help="Refresh dropdowns for the selected target.")
    template.add_argument("--project", required=True, type=Path)
    template.add_argument("--output", required=True, type=Path)
    validate = commands.add_parser("validate", help="Check an input workbook against a fresh inventory.")
    validate.add_argument("workbook", type=Path)
    for command in (template, validate):
        command.add_argument("--properties", required=True, type=Path)
        command.add_argument("--environment", required=True)
    args = parser.parse_args()
    try:
        props = auth.read_properties(args.properties)
        target_id = environment_id(props, args.environment)
        if args.command == "validate":
            workbook = load_workbook(args.workbook)
            if workbook[REFERENCE]["D2"].value != target_id:
                raise ValueError("Generate the workbook for the selected Fusion environment before entering changes.")
        else:
            sys.path.insert(0, str(REPO / "core/project-mgmt/artifact-registry-manager/scripts"))
            from project_artifact_paths import validate_artifact_path

            if args.output.suffix.lower() != ".xlsx":
                raise ValueError("Choose a new XLSX output filename.")
            output = validate_artifact_path(args.output, args.project)
        level, inventory = live_inventory(props)
        if args.command == "template":
            payload = render_template(inventory, target_id)
            validate_artifact_path(output, args.project)
            publish_files({output: payload})
            print(json.dumps({"status": "generated", "configurationLevel": level, "lookupCount": len(inventory)}))
            return 0
        rows, issues = parse_workbook(workbook, inventory, level)
    except (OSError, ValueError, TypeError, BadZipFile, ElementTree.ParseError) as exc:
        print(json.dumps({"status": "blocked", "taskCode": TASK, "message": str(exc)}))
        return 2
    status = "invalid" if issues else "ready_for_review" if rows else "needs_input"
    print(json.dumps({"status": status, "taskCode": TASK, "rows": [] if issues else rows, "issues": issues}))
    return 2 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
