"""Prepare, validate or independently compare a Manage Issue Types FSM ZIP."""

import argparse
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import re
import sys
from tempfile import TemporaryDirectory

from native_fsm_package import INVALID_XML_TEXT, PARENT_NAME, build_package, read_package
from project_paths import ProjectPathError, project_archive, resolve_project_root
from validate_issue_types import issue, result, unique_fields, validate_request


BULK_MESSAGE = "Creating multiple issue types in one import is not supported. Supply exactly one issue type."
DESCRIPTION = "Description"
FROM_DATE = "StartDateActive"
TO_DATE = "EndDateActive"


@dataclass
class IssueTypes:
    enterprise: str
    base: dict[str, dict[str, str]]
    translations: dict[str, dict[str, dict[str, str]]]
    languages: set[str]


def identity(value):
    """Compare conservatively while leaving the source spelling intact."""
    return value.strip().casefold()


def index_rows(base_rows, translation_rows, label):
    enterprises = {row["EnterpriseId"] for row in base_rows}
    if len(enterprises) != 1:
        raise ValueError(f"{label} must have records in one verified enterprise.")
    enterprise = next(iter(enterprises))
    if not re.fullmatch(r"[1-9][0-9]{0,17}", enterprise):
        raise ValueError(f"{label} has an invalid enterprise identifier.")
    base = {row["Name"]: row for row in base_rows}
    if any(not name.strip() for name in base) or len(base) != len(base_rows):
        raise ValueError(f"{label} has a blank or repeated parent name.")

    groups = {name: {} for name in base}
    languages = set()
    for number, row in enumerate(translation_rows, 2):
        name, language, source = row[PARENT_NAME], row["Language"], row["SourceLang"]
        if name not in groups:
            raise ValueError(f"{label} translation record {number} has no exact parent.")
        if not all(code and code.strip() == code for code in (language, source)):
            raise ValueError(f"{label} translation record {number} has an invalid language code.")
        if language in groups[name]:
            raise ValueError(f"{label} translation record {number} repeats a parent and language.")
        if not row["Name"].strip():
            raise ValueError(f"{label} translation record {number} requires a localized Name.")
        groups[name][language] = row
        languages.add(language)
    if not all(groups.values()):
        raise ValueError(f"{label} is missing translations for at least one parent.")
    return IssueTypes(enterprise, base, groups, languages)


def checked_package(path, args, label):
    package = read_package(path, ignore_macos_metadata=True)
    context = (package.environment, package.release)
    if not all(context) or context != (args.target, args.release):
        raise ValueError(f"{label} must match the verified target environment and release.")
    return package, index_rows(package.base, package.translations, label)


def display_language(baseline, selected):
    candidates = set(baseline.languages)
    for name, row in baseline.base.items():
        candidates.intersection_update(
            language for language, child in baseline.translations[name].items()
            if child["Name"] == name and child["Description"] == row["Description"]
        )
    if selected in candidates:
        return selected
    if selected is None and len(candidates) == 1:
        return next(iter(candidates))
    raise ValueError("The baseline doesn't identify the intended display language. Confirm the export language.")


def make_rows(request, baseline, language, operation):
    if not isinstance(request, dict) or set(request) != {"issue_types"}:
        raise ValueError("Provide an object containing only an issue_types array.")
    inputs = request["issue_types"]
    if not isinstance(inputs, list) or not inputs:
        raise ValueError("Provide one issue type in the issue_types array.")
    if len(inputs) != 1:
        return [], [], [issue("BULK_NOT_SUPPORTED", "issue_types", BULK_MESSAGE)]

    row = inputs[0]
    if isinstance(row, dict) and "operation" in row:
        return [], [], [{**issue("INVALID_INPUT", "operation", "Select the operation with --operation."),
                         "issue_type": 1}]
    validation = validate_request({**row, "operation": f"validate-{operation}"} if isinstance(row, dict) else row)
    if validation["issues"]:
        return [], [], [{**finding, "issue_type": 1} for finding in validation["issues"]]
    name = row["name"]
    if operation == "update":
        saved = baseline.base.get(name)
        if saved is None:
            return [], [], [issue("EXISTING_TYPE_REQUIRED", "Name", "Supply the exact name of an existing issue type.")]
        parent = dict(saved)
        display = dict(baseline.translations[name][language])
        if "description" in row:
            parent[DESCRIPTION] = display[DESCRIPTION] = row["description"]
        elif "from_date" in row:
            parent[FROM_DATE] = row["from_date"].replace("-", "/")
        else:
            parent[TO_DATE] = row["to_date"].replace("-", "/")
        return [parent], [display], []
    description = row.get("description", "")
    base = [{
        "Name": name, "Description": description, "EnterpriseId": baseline.enterprise,
        FROM_DATE: row["from_date"].replace("-", "/"),
        TO_DATE: row.get("to_date", "").replace("-", "/"),
    }]
    translations = [{
        PARENT_NAME: name, "Name": name, "Description": description,
        "Language": language, "SourceLang": language,
    }]
    return base, translations, []


def update_issue(row, display, matches, baseline, language):
    name = row["Name"]
    if matches != [name]:
        return issue("EXISTING_TYPE_REQUIRED", "Name", "Supply the exact name of one existing issue type.")
    saved = baseline.base[name]
    changed = {field for field in saved if row[field] != saved[field]}
    if changed not in ({DESCRIPTION}, {FROM_DATE}, {TO_DATE}):
        return issue("UPDATE_SCOPE", "operation",
                     "Change or clear Description or To Date, or change From Date. Preserve the other fields.")
    previous = baseline.translations[name][language]
    if DESCRIPTION in changed and previous["SourceLang"] != language:
        return issue("UPDATE_SCOPE", "Description", "Use a baseline in the issue type's source language to change Description.")
    if display != {**previous, DESCRIPTION: row[DESCRIPTION]}:
        return issue("UPDATE_SCOPE", "translation", "Preserve the display-language row apart from the requested Description change.")
    return None


def check_records(proposal, baseline, language, *, operation, check_native_values):
    if proposal.enterprise != baseline.enterprise:
        raise ValueError("The import must use the enterprise resolved from the verified target baseline.")
    existing_base = {}
    for name in baseline.base:
        existing_base.setdefault(identity(name), []).append(name)
    issues, seen_base = [], set()
    for number, (name, row) in enumerate(proposal.base.items(), 1):
        if check_native_values:
            values = {"operation": "validate-create", "name": name}
            if row["Description"]:
                values["description"] = row["Description"]
            invalid_native_dates = set()
            for field, key in ((FROM_DATE, "from_date"), (TO_DATE, "to_date")):
                value = row[field]
                if value and not re.fullmatch(r"[0-9]{4}/[0-9]{2}/[0-9]{2}", value):
                    invalid_native_dates.add(key)
                    issues.append({**issue("INVALID_INPUT", key, "Supply a real FSM date in YYYY/MM/DD format."),
                                   "issue_type": number})
                elif value:
                    values[key] = value.replace("/", "-")
            validated = validate_request(values)
            for finding in validated["issues"]:
                if finding["field"] in invalid_native_dates:
                    continue
                if finding["field"] in {"from_date", "to_date"}:
                    finding["message"] = "Supply a real FSM date in YYYY/MM/DD format."
                issues.append({**finding, "issue_type": number})
        base_key = identity(name)
        if operation == "create" and (base_key in existing_base or base_key in seen_base):
            issues.append({**issue("NAME_CONFLICT", "Name", "Name already exists in the target or this batch."),
                           "issue_type": number})
        seen_base.add(base_key)

        children = proposal.translations[name]
        display = children.get(language)
        if operation == "update":
            finding = update_issue(row, display, existing_base.get(base_key, []), baseline, language)
            if finding:
                issues.append({**finding, "issue_type": number})
        if display is None or display["Name"] != name or display["Description"] != row["Description"]:
            issues.append({**issue("DISPLAY_TRANSLATION_MISMATCH", "Name",
                                   "Match the display-language Name and Description to their parent."),
                           "issue_type": number, "language": language})
        for locale, child in children.items():
            if any(INVALID_XML_TEXT.search(value) for value in child.values()):
                issues.append({**issue("INVALID_INPUT", "translation",
                                       "Localized Name and Description must be valid FSM XML text."),
                               "issue_type": number, "language": locale})
    return issues


def expected_update_translations(expected, baseline, name):
    supplied = expected.translations[name]
    language, = supplied
    before = baseline.base[name][DESCRIPTION]
    after = expected.base[name][DESCRIPTION]
    children = dict(baseline.translations[name])
    if before != after:
        for locale, child in children.items():
            if child["SourceLang"] == language and child["Name"] == name and child[DESCRIPTION] == before:
                children[locale] = {**child, DESCRIPTION: after}
    children.update(supplied)
    return children


def compare_readback(expected, saved, baseline, operation):
    if expected.enterprise != saved.enterprise:
        raise ValueError("The readback enterprise does not match the import.")
    matched, issues = 0, []
    for number, (name, row) in enumerate(expected.base.items(), 1):
        saved_translations = saved.translations.get(name, {})
        translations_match = (
            saved_translations == expected_update_translations(expected, baseline, name)
            if operation == "update" else
            all(saved_translations.get(lang) == child for lang, child in expected.translations[name].items())
        )
        if saved.base.get(name) == row and translations_match:
            matched += 1
        else:
            issues.append({**issue("READBACK_MISMATCH", "issue_type",
                                   "The saved base fields or supplied translations differ from the import."),
                           "issue_type": number})
    for number, (name, row) in enumerate(baseline.base.items(), 1):
        if operation == "update" and name in expected.base:
            continue
        if saved.base.get(name) != row or saved.translations.get(name) != baseline.translations[name]:
            issues.append({**issue("BASELINE_DRIFT", "issue_type",
                                   "A previously existing issue type differs from the baseline."),
                           "baseline_issue_type": number})
    if operation == "update" and saved.base.keys() - baseline.base.keys():
        issues.append(issue("BASELINE_DRIFT", "issue_type", "The update readback contains unexpected new issue types."))
    return result("MATCHED" if not issues else "RECONCILE", issues, matched_rows=matched)


def publish(path, contents):
    # Publish complete bytes without replacing a prior artifact.
    with TemporaryDirectory(dir=path.parent) as temp:
        staged = Path(temp) / "payload.zip"
        staged.write_bytes(contents)
        os.link(staged, path)


def execute(args):
    root = resolve_project_root(args.project_root)
    baseline_path = project_archive(root, args.baseline, "baseline")
    if args.command == "prepare":
        output_path = project_archive(root, args.output, "output", output=True)
    else:
        archive_path = project_archive(root, args.archive, "archive")
        if args.command == "readback":
            readback_path = project_archive(root, args.readback, "readback")

    reference, baseline = checked_package(baseline_path, args, "Target baseline")
    language = display_language(baseline, args.language)
    if args.command == "prepare":
        request = json.load(sys.stdin, object_pairs_hook=unique_fields)
        rows, translations, issues = make_rows(request, baseline, language, args.operation)
        if issues:
            return result("VALIDATION_FAILED", issues)
        proposal = index_rows(rows, translations, "Proposed import")
    else:
        archive, proposal = checked_package(archive_path, args, "Proposed import")
    if args.command == "check" or args.operation == "update":
        if len(proposal.base) != 1:
            return result("VALIDATION_FAILED", [issue("BULK_NOT_SUPPORTED", "package", BULK_MESSAGE)])
        if any(locale != language for group in proposal.translations.values() for locale in group):
            return result("VALIDATION_FAILED", [
                issue("TRANSLATION_NOT_SUPPORTED", "translation",
                      "Editing Korean or other additional translations is not supported. "
                      "Prepare a ZIP with only the display-language row.")
            ])
    issues = check_records(proposal, baseline, language, operation=args.operation,
                           check_native_values=args.command != "prepare")
    if args.command == "check" and args.operation == "create" and not issues:
        (name,) = proposal.base
        if proposal.translations[name][language]["SourceLang"] != language:
            issues.append(issue(
                "INVALID_INPUT", "SourceLang",
                "For a new issue type, SourceLang must match the verified display language.",
            ))
    if issues:
        return result("VALIDATION_FAILED", issues)

    if args.command == "readback":
        readback, saved = checked_package(readback_path, args, "Independent readback")
        if readback.sha256 in (reference.sha256, archive.sha256):
            raise ValueError("Use a separately completed export for independent readback.")
        return compare_readback(proposal, saved, baseline, args.operation)
    if args.command == "prepare":
        contents = build_package(reference.metadata, rows, translations)
        publish(output_path, contents)
        digest = hashlib.sha256(contents).hexdigest()
    else:
        digest = archive.sha256
    return result("VALIDATED", issue_type_count=len(proposal.base),
                  translation_count=sum(map(len, proposal.translations.values())), archive_sha256=digest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", type=Path, required=True, help="Active FSCR project directory.")
    parser.add_argument("--baseline", type=Path, required=True)
    parser.add_argument("--target", required=True)
    parser.add_argument("--release", required=True)
    parser.add_argument("--language", help="Verified display language if the baseline has more than one match.")
    parser.add_argument("--operation", choices=("create", "update"), default="create")
    subcommands = parser.add_subparsers(dest="command", required=True)
    prepare = subcommands.add_parser("prepare", help="Read one create or update as JSON on standard input.")
    prepare.add_argument("--output", type=Path, required=True)
    check = subcommands.add_parser("check", help="Check an existing task ZIP before Data Loader approval.")
    check.add_argument("archive", type=Path)
    readback = subcommands.add_parser("readback", help="Compare the planned rows with a fresh FSM export.")
    readback.add_argument("archive", type=Path)
    readback.add_argument("readback", type=Path)
    args = parser.parse_args()
    try:
        outcome = execute(args)
    except ProjectPathError as exc:
        outcome = result("VALIDATION_FAILED", [issue("INVALID_PROJECT_PATH", exc.field, str(exc))])
    except (ValueError, RecursionError) as exc:
        outcome = result("VALIDATION_FAILED", [issue("INVALID_FSM_INPUT", "package", str(exc))])
    except OSError:
        outcome = result("VALIDATION_FAILED", [issue("ARTIFACT_PERSISTENCE", "output",
                                                     "Choose a new writable import ZIP path.")])
    print(json.dumps(outcome))
    return 0 if outcome["status"] in ("VALIDATED", "MATCHED") else 2


if __name__ == "__main__":
    raise SystemExit(main())
