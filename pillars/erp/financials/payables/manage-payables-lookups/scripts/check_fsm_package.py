#!/usr/bin/env python3
"""Check every Payables FSM CSV row against the reviewed request and target evidence."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import sys
from zipfile import BadZipFile

import check_configuration_context as policy
from fsm_csv import (
    CODE_CSV, CODE_KEY_COLUMNS, CODE_TRANSLATION, CSV_MEMBERS, METADATA, PARENT_MEMBERS, TASK_CODE,
    TRANSLATION_KEY_COLUMNS, TRANSLATION_PARENT_KEY_COLUMNS, TYPE_CSV, TYPE_TRANSLATION,
    _archive, _metadata_identity, blank_key_columns, read_code_export, text_translation_rows,
)


FORMAT = "ap-payables-lookup-fsm-package-v14"
TEXT_FIELDS = {"Meaning", "Description"}
DATE_FIELDS = {"StartDateActive", "EndDateActive"}
AUDIT_FIELDS = {"CreatedBy", "CreationDate", "LastUpdatedBy", "LastUpdateDate", "LastUpdateLogin"}
IDENTITY_FIELDS = {"LookupType", "ViewApplicationId", "LookupCode", "SetCode", "Language"}
MODULE_FIELDS = {"ModuleId", "ModuleId1", "ModuleKey", "ModuleType"}
DUPLICATE_CODE_MESSAGE = (
    (
        "This lookup code already exists in Common Set. If you want to change it, request an update and name "
        "the fields to change. No code was added."
    )
)


def _csv_value(field, value):
    if value is None:
        return ""
    if field in DATE_FIELDS:
        return value.replace("-", "/")
    return str(value)


def _cell_issues(row, member, header, review, change, *, operation):
    allowed = TEXT_FIELDS if member == CODE_TRANSLATION else set(header)
    submitted = {field: value for field, value in change.items() if field in allowed}
    if member != CODE_TRANSLATION and submitted.keys() != change.keys():
        return [(
            f"The Payables CSV template is missing the {field} column. Get a current template and "
            "rebuild the ZIP."
        )
                for field in sorted(change.keys() - submitted.keys())]

    # All other serialized cells need an intentional, qualified value. For an
    # update these are the current target row, including verified blank cells.
    retained_fields = set(header) - submitted.keys()
    retained = review.get("retainedCells")
    if not isinstance(retained, dict):
        retained = {}
    value_kind = "current" if operation == "update" else "default"
    issues = [(
        f"I couldn't verify the {value_kind} value for {field}. Leave the cell empty only if the value "
        "is confirmed blank."
    )
              for field in sorted(retained_fields) if not isinstance(retained.get(field), str)]
    if retained.keys() - retained_fields:
        issues.append((
            "The review lists a requested change as a value to preserve. List only fields that should stay as "
            "they are."
        ))
    if issues:
        return issues
    clear_fields = review.get("verifiedClearFields", [])
    if not isinstance(clear_fields, list) or not all(isinstance(field, str) for field in clear_fields):
        return [(
            "I couldn't verify which fields the import can safely clear. Review the requested clears before "
            "importing."
        )]
    for field, value in submitted.items():
        description_clear = operation == "update" and field == "Description"
        if value is None and not description_clear and field not in clear_fields:
            issues.append((
                f"I couldn't verify that importing a blank cell will clear {field}. No import was "
                "prepared for this row."
            ))
        if row.get(field) != _csv_value(field, value):
            issues.append((
                f"The CSV value for {field} doesn't match the value you reviewed. Correct the ZIP and "
                "review it again."
            ))
    for field, value in retained.items():
        if row[field] != value:
            issues.append((
                f"The CSV would change {field}, which wasn't part of the request. Restore its current or "
                "verified default value."
            ))
    return issues


def _preservation_issues(row, baseline, change):
    """Use current data for retained content, independently of proposed retained cells."""
    excluded = AUDIT_FIELDS | IDENTITY_FIELDS | MODULE_FIELDS | change.keys()
    for field in sorted(row.keys() - excluded):
        if field.startswith("FUN_APP_GENERIC_LOOKUP.") and field.split(".", 1)[1] in IDENTITY_FIELDS:
            continue
        value = baseline.get(field)
        if (field not in baseline or (value is not None and type(value) not in (str, int))
                or (field in DATE_FIELDS and value is not None and not isinstance(value, str))):
            yield f"I couldn't verify the current value of {field}. I can't import a blank in its place."
        elif row[field] != _csv_value(field, value):
            yield (
                f"The import would change {field}, which wasn't part of the request. Keep the current "
                "value."
            )


def _module_issue(row, evidence, current):
    problem = policy.payables_module_issue(evidence, current)
    if problem:
        return problem
    key, module_type, module_id = (evidence[field] for field in ("ModuleKey", "ModuleType", "ModuleId"))
    if (row.get("ModuleKey") != key or row.get("ModuleType") != module_type
            or row.get("ModuleId") != module_id
            or row.get("ModuleId1") not in (None, "", module_id)):
        return (
            "The module information in the ZIP differs from the module verified for this lookup. Correct the "
            "ZIP before importing."
        )
    return None


def _check_translation_readback(expected_codes, readback, target, prior_hashes, issue):
    if not expected_codes:
        issue("There are no reviewed single-language lookup text changes to verify.", CODE_TRANSLATION)
        return
    try:
        saved = read_code_export(readback, target)
    except ValueError as exc:
        issue(str(exc), CODE_TRANSLATION)
        return
    if saved.sha256 in prior_hashes:
        issue("Use a fresh export taken after the import completed. The original export and import ZIP "
              "can't verify the saved translations.", CODE_TRANSLATION)
        return
    for identity, translations in expected_codes.values():
        lookup_type, _, lookup_code, set_code = identity
        key_label = f"{lookup_type} / {lookup_code} / {set_code}"
        if len(saved.updaters.get(identity, [])) != 1:
            issue(f"I couldn't verify the saved lookup code and set for {key_label}.", CODE_CSV)
        actual = saved.translations.get(identity, {})
        for language in sorted(translations.keys() - actual.keys()):
            issue(f"I couldn't verify the saved {language} translation for {key_label}.", CODE_TRANSLATION)
        for language in sorted(actual.keys() - translations.keys()):
            issue(f"Unexpected {language} translation in the readback for {key_label}.", CODE_TRANSLATION)
        for language in sorted(actual.keys() & translations.keys()):
            wanted, row = translations[language], actual[language]
            different = sorted(
                field for field in (row.keys() | wanted.keys()) - AUDIT_FIELDS
                if row.get(field) != wanted.get(field)
            )
            if different:
                issue(f"The saved {language} translation for {key_label} differs in "
                      f"{', '.join(different)}.", CODE_TRANSLATION)


def check_package(candidate, template, plan, *, target_context=None, data_export=None, readback=None):
    """Return every validation issue without editing or filtering either ZIP."""
    environment_context = target_context if isinstance(target_context, dict) else {}
    result = {
        "format": FORMAT, "taskCode": TASK_CODE, "status": "BLOCKED",
        "archiveSha256": hashlib.sha256(candidate).hexdigest(),
        "templateSha256": hashlib.sha256(template).hexdigest(),
        "rowsReviewed": 0, "issues": [],
        "environment": environment_context.get("environment"), "release": environment_context.get("release"),
    }

    def issue(message, member=None, row=None):
        result["issues"].append({"file": member, "record": row, "message": message})

    try:
        expected, template_xml = _archive(template)
        members, candidate_xml = _archive(candidate)
    except (BadZipFile, UnicodeError, csv.Error, ValueError, OSError, RuntimeError) as exc:
        detail = str(exc) if type(exc) is ValueError else "I couldn't open the Payables ZIP or a CSV inside it. Check the file and try again."
        issue(detail)
        return result
    environment, release = result["environment"], result["release"]
    if not isinstance(environment, str) or not environment.strip() or environment.strip() != environment:
        issue((
            "I couldn't verify which Fusion environment to use for this ZIP. Select the intended environment "
            "before reviewing it."
        ), METADATA)
    if (not isinstance(release, str) or not release.strip() or release.strip() != release
            or release.casefold() == "unknown"):
        issue((
            "I couldn't verify the selected Fusion environment's release. Verify the current release before "
            "reviewing the ZIP."
        ), METADATA)
    for label, xml in (("Template", template_xml), ("Candidate ZIP", candidate_xml)):
        try:
            identity = _metadata_identity(xml)
        except ValueError as exc:
            issue(f"{label}: {exc}", METADATA)
            continue
        if identity["ProcessEnv"] != environment:
            issue((
                f"The {label} comes from a different Fusion environment. Use files from the selected "
                "environment."
            ), METADATA)
        if identity["ProcessRelease"] != release:
            issue((
                f"The {label} uses a different Fusion release than the selected environment. Get a "
                "current template and rebuild the ZIP."
            ), METADATA)
    if any(rows for _, rows in expected.values()):
        issue("The Payables template must contain column headings only. Use an empty template to check the ZIP.")
    code_export = None
    if data_export is not None:
        try:
            code_export = read_code_export(data_export, environment_context)
            result["dataExportSha256"] = code_export.sha256
            if result["dataExportSha256"] == result["archiveSha256"]:
                code_export = None
                issue((
                    "Provide the original FSM data export as a separate file so I can compare it with the "
                    "proposed import."
                ), METADATA)
        except ValueError as exc:
            issue(str(exc), METADATA)
    plan_rows = plan.get("rows") if isinstance(plan, dict) else None
    if not isinstance(plan_rows, list) or not plan_rows:
        issue("I need the complete list of rows you reviewed before I can check the ZIP.")
        plan_rows = []
    reviews = {}
    policies = {}
    module_contexts = {}
    single_language_changes = {}
    reviewed_translations = {}
    rejected_parent_reviews = set()
    for review in plan_rows:
        member = review.get("file") if isinstance(review, dict) else None
        record = review.get("record") if isinstance(review, dict) else None
        if not isinstance(member, str) or member not in CSV_MEMBERS or type(record) is not int or record < 1:
            issue("A review entry is missing its Payables CSV file name or a valid data row number.")
            continue
        location = member, record
        if member in PARENT_MEMBERS:
            rejected_parent_reviews.add(location)
            issue((
                "Use the lookup type update workflow to change Meaning or Description. Leave both lookup-type "
                "CSVs empty except for their headings."
            ), *location)
            continue
        if location in reviews:
            issue("The same CSV row appears twice in the review. Keep one review entry for the row.", *location)
            continue
        reviews[location] = review
        if member == CODE_TRANSLATION:
            continue
        preview = review.get("preview")
        target = preview.get("targetKey", {}) if isinstance(preview, dict) else {}
        if (not isinstance(target, dict) or not isinstance(preview, dict)
                or preview.get("resource") != "code"):
            issue("The review doesn't say whether to add or update the lookup code in this CSV row.", *location)
            continue
        parents = review.get("parentPages")
        validation = policy.check_configuration_context(
            {**preview, "uiAccess": review.get("uiAccess")}, parents, lookup_type=target.get("LookupType"),
            view_application_id=target.get("ViewApplicationId"), code_export=code_export)
        if validation["status"] != "PASSED":
            for error in validation["errors"]:
                message = DUPLICATE_CODE_MESSAGE if error["code"] == "DUPLICATE_CODE" else error["message"]
                issue(message, *location)
            continue
        if validation.get("required_route") != "core.data-loader":
            issue("I can include only reviewed lookup-code changes in this import.", *location)
            continue
        if preview["operation"] == "create" and code_export is not None:
            key = (target["LookupType"], str(target["ViewApplicationId"]),
                   target["LookupCode"], validation["reference_set_code"])
            if key in code_export.updaters:
                issue(DUPLICATE_CODE_MESSAGE, *location)
                continue
        body = {**preview["body"], **validation["defaults_applied"]}
        parent = next(item for page in parents for item in page["items"])
        module_contexts[location] = parent
        if preview["operation"] == "update":
            current = preview["currentResource"]
            if "ModuleId" in current:
                module_contexts[location] = current
            body = policy.code_update_changes(body, current)
        permission_problem = policy.ui_access_issue(
            review.get("uiAccess"), body.keys() - validation["defaults_applied"].keys())
        if permission_problem:
            issue(permission_problem, *location)
            continue
        if body.keys() & TEXT_FIELDS and (not isinstance(preview.get("language"), str)
                                          or not preview["language"].strip()):
            issue("Which language should the lookup text be saved in?", *location)
            continue
        text_languages = validation.get("text_languages")
        if body.keys() & TEXT_FIELDS and text_languages and preview["language"] not in text_languages:
            issue("Use one of the saved languages for the reviewed lookup code.", *location)
            continue
        set_code = validation["reference_set_code"]
        selected_language = validation.get("selected_text_language")
        if selected_language and body.keys() & TEXT_FIELDS:
            if preview["language"] != selected_language:
                issue(f"Review this lookup text change in {selected_language} before importing.", *location)
                continue
            key = (target["LookupType"], str(target["ViewApplicationId"]), target["LookupCode"], set_code)
            single_language_changes[location] = (
                key, text_translation_rows(code_export, key, selected_language, preview["body"])
            )
            reviewed_translations[location] = set()
        policies[location] = preview, body, set_code

    seen_keys = set()
    for member, (header, rows) in members.items():
        if header != expected[member][0]:
            issue((
                "The CSV headings or their order don't match the current Payables template. Rebuild the CSV "
                "using that template."
            ), member)
        for record, row in enumerate(rows, 1):
            location = member, record
            result["rowsReviewed"] += 1
            if member in PARENT_MEMBERS:
                if location not in rejected_parent_reviews:
                    issue((
                        "Use the lookup type update workflow to change Meaning or Description. Leave both "
                        "lookup-type CSVs empty except for their headings."
                    ), *location)
                continue
            if row is None:
                issue((
                    "This CSV row has a different number of cells than the header. Correct the row before "
                    "importing."
                ), *location)
                continue
            columns = TRANSLATION_KEY_COLUMNS if member == CODE_TRANSLATION else CODE_KEY_COLUMNS
            required_keys = (columns + TRANSLATION_PARENT_KEY_COLUMNS[:-1]
                             if member == CODE_TRANSLATION else columns)
            missing = blank_key_columns(row, required_keys)
            if missing:
                issue(f"{member} data row {record} (header excluded) has missing key values. "
                      f"Columns: {', '.join(missing)}.", *location)
            else:
                key = tuple(row[column] for column in columns)
                if (member, key) in seen_keys:
                    issue((
                        "Another row in this CSV already uses the same lookup identity. Resolve the duplicate "
                        "before importing."
                    ), *location)
                seen_keys.add((member, key))
            review = reviews.get(location)
            if review is None:
                issue((
                    "This CSV row wasn't included in the review. The ZIP is on hold until you decide whether "
                    "to include or exclude it."
                ), *location)
                continue
            if missing:
                continue
            primary = location
            if member == CODE_TRANSLATION:
                primary_record = review.get("primaryRecord")
                if type(primary_record) is not int or primary_record < 1:
                    issue("This translation doesn't identify the reviewed lookup-code row it belongs to.", *location)
                    continue
                primary = CODE_CSV, primary_record
            if primary not in policies:
                if member == CODE_TRANSLATION:
                    issue((
                        "I couldn't find a reviewed lookup-code change for this translation. The translation "
                        "can't be imported on its own."
                    ), *location)
                continue
            preview, body, set_code = policies[primary]
            target = preview["targetKey"]
            csv_set_field = "FUN_APP_GENERIC_LOOKUP.SetCode" if member == CODE_TRANSLATION else "SetCode"
            if reviews[primary].get("setCode") != set_code or row.get(csv_set_field) != set_code:
                message = ("New Payables lookup codes must use Common Set (COMMON) in the review and CSV."
                           if preview["operation"] == "create" else
                           "Reference Data Set is read-only on existing Payables lookup codes. "
                           "Use the exact current set code in the review and CSV.")
                issue(message, *location)
                continue
            base_key = (target["LookupType"], str(target["ViewApplicationId"]), target["LookupCode"], set_code)
            if member == CODE_TRANSLATION:
                parent_key = tuple(row.get(column) for column in TRANSLATION_PARENT_KEY_COLUMNS)
                if primary in single_language_changes:
                    language = row["Language"]
                    _, translations = single_language_changes[primary]
                    saved_row = translations.get(language)
                    if parent_key != base_key or key != base_key + (language,) or saved_row is None:
                        issue("This translation doesn't match a saved language for the reviewed lookup code "
                              "and Reference Data Set.", *location)
                        continue
                    reviewed_translations[primary].add(language)
                    different = sorted(
                        column for column in row.keys() | saved_row.keys()
                        if row.get(column) != saved_row.get(column)
                    )
                    if different:
                        issue(f"The {language} translation differs from the expected row in "
                              f"{', '.join(different)}. Apply the requested text changes only in the selected "
                              "language and keep the other saved values from the export.", *location)
                    continue
                language = preview.get("language")
                if (parent_key != base_key or not isinstance(language, str)
                        or key != base_key + (language,)):
                    issue((
                        "The translation's lookup type, code, reference set or language differs from the "
                        "reviewed change."
                    ), *location)
                    continue
            elif key != base_key:
                issue((
                    "The lookup type, code, view or reference set in the CSV differs from the row you "
                    "reviewed."
                ), *location)
                continue
            if primary == location:
                module_problem = _module_issue(row, review.get("moduleEvidence"), module_contexts[location])
                if module_problem:
                    issue(module_problem, *location)
            if preview["operation"] == "update":
                baseline = preview["currentResource"]
                if member == CODE_TRANSLATION:
                    baseline = review.get("currentTranslation")
                    if not policy._matches_identity(baseline, {**target, "Language": language}):
                        issue((
                            "I couldn't verify the saved translation for this exact code, reference set and "
                            "language. The translation can't be imported."
                        ), *location)
                        continue
                for message in _preservation_issues(row, baseline, body):
                    issue(message, *location)
            elif member == CODE_CSV:
                for field, value in policy.CODE_CREATE_CSV_DEFAULTS.items():
                    if row.get(field) != value:
                        issue(f"New lookup codes require {field} = {value} in {member}.", *location)
            if member == CODE_TRANSLATION and not body.keys() & TEXT_FIELDS:
                issue("The review doesn't include a text change for this translation.", *location)
            for message in _cell_issues(row, member, header, review, body, operation=preview["operation"]):
                issue(message, *location)

    for file, record in reviews:
        if record > len(members[file][1]):
            issue((
                "A requested row is missing from the ZIP. Restore it or approve its exclusion before "
                "importing."
            ), file, record)
    for primary, (_, translations) in single_language_changes.items():
        missing = sorted(translations.keys() - reviewed_translations[primary])
        if missing:
            issue(f"Add the {', '.join(missing)} translation rows for this lookup text change. "
                  "Keep the other saved translations unchanged.", *primary)
    if not result["rowsReviewed"]:
        issue("The ZIP has no requested rows to import.")
    if not result["issues"]:
        result["status"] = "PASSED"
        if readback is not None:
            prior_hashes = (result.get("dataExportSha256"), result["archiveSha256"])
            _check_translation_readback(single_language_changes, readback, environment_context, prior_hashes, issue)
            result["readbackStatus"] = "UNVERIFIED" if result["issues"] else "VERIFIED"
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", required=True, type=Path)
    parser.add_argument("--template", required=True, type=Path)
    parser.add_argument("--review", required=True, type=Path)
    parser.add_argument("--target-context", required=True, type=Path,
                        help="JSON with the independently verified Fusion environment and release")
    parser.add_argument("--data-export", type=Path, help="Original Manage Payables Lookups data export for code updates")
    parser.add_argument("--readback", type=Path, help="Fresh completed Payables data export after the approved import")
    args = parser.parse_args(argv)
    try:
        review = json.loads(args.review.read_text(encoding="utf-8-sig"),
                            object_pairs_hook=policy.CONTEXT._unique_json_object,
                            parse_constant=policy.CONTEXT._invalid_json_constant)
        target = json.loads(args.target_context.read_text(encoding="utf-8-sig"),
                            object_pairs_hook=policy.CONTEXT._unique_json_object,
                            parse_constant=policy.CONTEXT._invalid_json_constant)
        result = check_package(
            args.archive.read_bytes(), args.template.read_bytes(), review, target_context=target,
            data_export=args.data_export.read_bytes() if args.data_export else None,
            readback=args.readback.read_bytes() if args.readback else None,
        )
    except (OSError, ValueError, RecursionError):
        result = {"format": FORMAT, "status": "BLOCKED",
                  "issues": [{"message": (
                      "I couldn't read the import ZIP, template or review details. Check the files and "
                      "include the original data export for updates."
                  )}]}
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "PASSED" and not result["issues"] else 1


if __name__ == "__main__":
    sys.exit(main())
