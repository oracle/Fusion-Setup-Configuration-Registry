"""Validate proposed issue type inputs or inspect a header-only FSM template."""

import argparse
from datetime import date
import json
from pathlib import Path
import sys

from native_fsm_package import HEADERS, INVALID_XML_TEXT, TASK_CODE, read_package
from project_paths import ProjectPathError, project_archive, resolve_project_root


CREATE_FIELDS = {"name", "description", "from_date", "to_date"}
UPDATE_FIELDS = {"description", "from_date", "to_date"}


def issue(code, field, message):
    return {"code": f"PJE_ISSUE_TYPE.{code}", "field": field, "message": message}


def result(status, issues=(), **details):
    return {"task_code": TASK_CODE, "status": status, "issues": list(issues), **details}


def check_text(request, key, label, *, required):
    if key not in request:
        return issue("MISSING_INPUT", key, f"Supply {label}.") if required else None
    value = request[key]
    if not isinstance(value, str) or not value.strip():
        return issue("INVALID_INPUT", key, f"{label} must be nonblank text.")
    if INVALID_XML_TEXT.search(value):
        return issue("INVALID_INPUT", key, f"{label} contains text that cannot be used in FSM XML.")
    return None


def check_date(request, key, label, *, required=False, allow_clear=False):
    value = request.get(key)
    if required and (value is None or isinstance(value, str) and not value.strip()):
        return issue("MISSING_INPUT", key, "What From Date should I use? You can use today's date.")
    if key not in request or (allow_clear and value == ""):
        return None
    if isinstance(value, str):
        try:
            parsed = date.fromisoformat(value)
            if value == parsed.isoformat():
                return None
        except ValueError:
            pass
    return issue("INVALID_INPUT", key, f"{label} must be a real date in YYYY-MM-DD format.")


def validate_request(request):
    if not isinstance(request, dict):
        return result("VALIDATION_FAILED", [issue("INVALID_INPUT", "request", "Provide one JSON object.")])
    operation = request.get("operation")
    if operation is None or (isinstance(operation, str) and not operation.strip()):
        return result("VALIDATION_FAILED", [issue("MISSING_INPUT", "operation", "Supply a validation operation.")])
    if not isinstance(operation, str):
        return result("VALIDATION_FAILED", [issue("INVALID_INPUT", "operation", "Use text for the operation.")])
    if operation not in {"validate-create", "validate-update"}:
        return result(
            "BLOCKED",
            [issue("ROUTE_HELD", "operation", "This operation is not supported for Manage Issue Types.")],
            operation=operation,
        )

    updating = operation == "validate-update"
    accepted = {"name", *UPDATE_FIELDS} if updating else CREATE_FIELDS
    issues = [
        issue("INVALID_INPUT", field,
              "Enabling or disabling an issue type is not supported." if field == "disabled"
              else "This field is outside the selected validation scope.")
        for field in sorted(request.keys() - accepted - {"operation"})
    ]
    name_error = check_text(request, "name", "Name", required=True)
    if name_error:
        issues.append(name_error)
    elif request["name"].strip().casefold() == "general":
        issues.append(issue("PROTECTED_TYPE", "name", "General is a protected issue type."))
    if updating and len(request.keys() & UPDATE_FIELDS) != 1:
        issues.append(issue("INVALID_INPUT", "operation", "Supply one field to update: Description, From Date, or To Date."))
    description_error = None
    if not (updating and request.get("description") == ""):
        description_error = check_text(request, "description", "Description", required=False)
    field_errors = (
        description_error,
        check_date(request, "to_date", "To Date", allow_clear=updating),
        check_date(request, "from_date", "From Date", required=not updating),
    )
    issues.extend(error for error in field_errors if error)
    return result(
        "VALIDATION_FAILED" if issues else "VALIDATED",
        issues,
        operation=operation,
        unassessed=["identity", "enterprise", "language", "uniqueness", "fusion_business_rules", "saved_state"],
    )


def validate_template(path):
    try:
        package = read_package(path)
        if package.base or package.translations:
            raise ValueError("A template must contain only its CSV headers.")
    except ValueError as exc:
        return result("VALIDATION_FAILED", [issue("INVALID_TEMPLATE", "template", str(exc))])
    return result("VALIDATED", operation="validate-template", row_counts=dict.fromkeys(HEADERS, 0))


def unique_fields(pairs):
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("Duplicate JSON field")
    return fields


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("request", help="Validate one proposal supplied as JSON on standard input.")
    template = commands.add_parser("template", help="Inspect an existing header-only native template.")
    template.add_argument("--project-root", type=Path, required=True, help="Active FSCR project directory.")
    template.add_argument("path", type=Path)
    args = parser.parse_args()

    if args.command == "template":
        try:
            root = resolve_project_root(args.project_root)
            path = project_archive(root, args.path, "template")
        except ProjectPathError as exc:
            validation = result("VALIDATION_FAILED", [issue("INVALID_PROJECT_PATH", exc.field, str(exc))])
        else:
            validation = validate_template(path)
    else:
        try:
            request = json.load(sys.stdin, object_pairs_hook=unique_fields)
        except (ValueError, RecursionError):
            validation = result(
                "VALIDATION_FAILED",
                [issue("INVALID_INPUT", "request", "Provide valid JSON with unique field names.")],
            )
        else:
            validation = validate_request(request)
    print(json.dumps(validation))
    return 0 if validation["status"] == "VALIDATED" else 2


if __name__ == "__main__":
    raise SystemExit(main())
