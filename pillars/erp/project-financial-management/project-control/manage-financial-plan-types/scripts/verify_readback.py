#!/usr/bin/env python3
"""Compare an independently acquired complete FSM readback with the approved delta."""
from bulk_contract import names
import argparse
import hashlib
import json
from pathlib import Path
from validate_import import (
    KEYS,
    PARENT,
    OPTION,
    TRANSLATION,
    CURRENCY,
    MODES,
    LINK,
    ContractError,
    archive_sources,
    origin,
    parse_sources,
    require,
)


DESCRIPTION_PROPAGATION_PROFILE = "pjo-inherited-description-cptcxcsqy-27a-20261201"
DESCRIPTION_END_DATE_PROFILE = "pjo-inherited-description-end-date-27d-20261202"
DESCRIPTION_PROPAGATION_AUTHORITY = "references/inherited-description-readback.md"


def inherited_description_expectations(before, submitted, after, *, operation):
    """Qualified expected values, never an exemption based on actual text.

    Only the documented blank-to-nonblank header-only branches are qualified.
    Every existing field/key is still checked by the ordinary comparison loop.
    No request or CLI flag enables this qualification on another target/release.
    """
    qualified_target = (before["environment"], before["release"])
    if (operation != "update" or qualified_target not in {
                ("cptcxcsqy", "11.13.27.01.0"),
                ("cpteehgqy", "11.13.27.04.0")}
            or before["paths"][TRANSLATION]
                != "/PlanTypeVO/PlanTypeVORow/PlanTypeTranslation/PlanTypeTranslationVORow"
            or set(before["schema"][TRANSLATION])
                != {"Description", "Language", "Name", "SourceLang"}
            or set(before["types"][TRANSLATION].values()) != {"string"}):
        return {}
    proposed = submitted["tables"]
    if (len(proposed[PARENT]) != 1
            or any(rows for member, rows in proposed.items() if member != PARENT)):
        return {}
    delta = proposed[PARENT][0]
    name = delta["Name"]
    retained = [row for row in before["tables"][PARENT] if row["Name"] == name]
    if len(retained) != 1:
        return {}
    parent = retained[0]
    options = [row for row in before["tables"][OPTION] if row[LINK] == name]
    if (parent.get("PlanTypeCode") != "FINANCIAL_PLAN"
            or parent.get("PlanClassCode") != "BUDGET"
            or parent.get("PlanOptionCode") != "COST_ONLY"
            or len(options) != 1 or options[0].get("PlannedForCode") != "COST"
            or options[0].get("TimePhasedCode") != "P"):
        return {}
    changed_fields = {field for field, value in delta.items()
                      if parent.get(field) != value}
    if qualified_target == ("cptcxcsqy", "11.13.27.01.0"):
        if parent.get("PlanInMultiCurrFlag") != "Y" or changed_fields != {"Description"}:
            return {}
        profile = DESCRIPTION_PROPAGATION_PROFILE
    else:
        # Qualification is deliberately bounded to the independently witnessed
        # lifecycle. No arbitrary extra edit, old end date or other currency
        # branch gains a derived-field exception.
        from datetime import datetime
        if (parent.get("PlanInMultiCurrFlag") != "N"
                or parent.get("EndDate") != ""
                or changed_fields != {"Description", "EndDate"}):
            return {}
        try:
            if datetime.strptime(delta["EndDate"], "%Y/%m/%d").date() <= datetime.strptime(
                    parent["StartDate"], "%Y/%m/%d").date():
                return {}
        except (KeyError, TypeError, ValueError):
            return {}
        profile = DESCRIPTION_END_DATE_PROFILE
    description = delta.get("Description", "")
    if (parent.get("Description") != ""
            or not description.strip() or len(description) > 2000):
        return {}
    old_rows, actual_rows = (model["tables"][TRANSLATION]
                            for model in (before, after))
    old_keys, actual_keys = ([tuple(row[field] for field in KEYS[TRANSLATION])
                             for row in rows] for rows in (old_rows, actual_rows))
    if (len(old_keys) != len(set(old_keys))
            or len(actual_keys) != len(set(actual_keys))
            or set(old_keys) != set(actual_keys)):
        return {}
    sources = [row for row in old_rows if row[LINK] == name
               and row["Language"] == row["SourceLang"]]
    if (len(sources) != 1 or sources[0]["Language"] != "US"
            or sources[0]["Name"] != name
            or sources[0]["Description"] != ""):
        return {}
    source_language = sources[0]["Language"]
    return {
        tuple(row[field] for field in KEYS[TRANSLATION]): {
            "value": description, "sourceLanguage": source_language,
            "qualificationProfile": profile,
        }
        for row in old_rows
        if row[LINK] == name and row["SourceLang"] == source_language
        and row["Name"] == name and row["Description"] == ""
    }


def compare(before, submitted, after, *, environment, operation):
    """Pure comparison. The owning workflow proves terminal status and readback provenance."""
    origin(environment)
    require(operation in {"create", "update"}, "DECLARE_CREATE_OR_UPDATE")
    bm = parse_sources(archive_sources(before), full=True, environment=environment)
    pm = parse_sources(archive_sources(submitted), environment=environment)
    am = parse_sources(archive_sources(after), full=True, environment=environment)
    require(
        all(
            bm[k] == pm[k] == am[k]
            for k in ("schema", "types", "paths", "environment", "release")
        ),
        "READBACK_CONTRACT_MISMATCH",
    )
    parent_names = names(pm, require)
    require(operation == "create" or len(parent_names) == 1, "BULK_CREATE_ONLY")
    issues, changes, derived_display_fields, derived_translation_fields = [], [], [], []
    description_expectations = inherited_description_expectations(
        bm, pm, am, operation=operation)
    generated_count = 0
    expected_parents, source_languages = {}, {}
    for name in parent_names:
        requested_parent = next(row for row in pm["tables"][PARENT] if row["Name"] == name)
        retained_parent = next((row for row in bm["tables"][PARENT] if row["Name"] == name), {})
        require(bool(retained_parent) == (operation == "update"),
                "READBACK_OPERATION_BASELINE_IDENTITY_MISMATCH")
        expected_parent = {**retained_parent, **requested_parent}
        expected_parents[name] = expected_parent
        expected_sides = MODES.get(expected_parent.get("PlanOptionCode"), ())
        actual_sides = [row["PlannedForCode"] for row in am["tables"][OPTION] if row[LINK] == name]
        if (not expected_sides or len(actual_sides) != len(expected_sides)
                or set(actual_sides) != set(expected_sides)):
            issues.append({"code": "READBACK_OPTION_SHAPE_MISMATCH", "member": OPTION, "parentName": name})
        source_languages[name] = {
            row["Language"] for row in pm["tables"][TRANSLATION]
            if row[LINK] == name and row.get("Language") == row.get("SourceLang")
        }

    language_pairs = {(row["Language"], row["SourceLang"]) for row in bm["tables"][TRANSLATION]}

    def generated_translation(member, row):
        name = row.get(LINK)
        if operation != "create" or member != TRANSLATION or name not in expected_parents:
            return False
        expected = expected_parents[name]
        submitted_sources = source_languages[name]
        permitted_pairs = language_pairs | {(language, language) for language in submitted_sources}
        return (
            (row["Language"], row["SourceLang"]) in permitted_pairs
            and (not submitted_sources or row["SourceLang"] in submitted_sources)
            and row["Name"] == expected["Name"]
            and row["Description"] == expected.get("Description", "")
        )

    def indexed(model, member):
        return {tuple(r[k] for k in KEYS[member]): r for r in model["tables"][member]}

    for member in KEYS:
        old, proposed, actual = (indexed(m, member) for m in (bm, pm, am))
        for key, row in old.items():
            if key not in actual:
                issues.append({"code": "RETAINED_ROW_MISSING", "member": member, "parentName": row["Name" if member == PARENT else LINK]})
                continue
            # Preserve every baseline export field exactly. A submitted display
            # label does not replace a retained value in the persistence contract.
            delta = {field: value for field, value in proposed.get(key, {}).items()
                     if (member, field) != (CURRENCY, "TransCurrencyName")}
            expected = {**row, **delta}
            if member == TRANSLATION and key in description_expectations:
                derived = description_expectations[key]
                expected["Description"] = derived["value"]
                derived_translation_fields.append({
                    "member": member, "parentName": row[LINK],
                    "identity": {field: row[field] for field in KEYS[member]},
                    "field": "Description", "baselineValue": row["Description"],
                    "approvedHeaderValue": derived["value"],
                    "expectedValue": derived["value"],
                    "exportedValue": actual[key].get("Description"),
                    "sourceLanguage": derived["sourceLanguage"],
                    "classification": "inherited_translatable_description",
                    "qualificationProfile": derived["qualificationProfile"],
                    "authority": DESCRIPTION_PROPAGATION_AUTHORITY,
                    "matched": actual[key].get("Description") == derived["value"],
                })
            for field, value in expected.items():
                if actual[key].get(field) != value:
                    issues.append(
                        {
                            "code": "REQUESTED_OR_RETAINED_VALUE_MISMATCH",
                            "member": member,
                            "parentName": row["Name" if member == PARENT else LINK],
                            "field": field,
                        }
                    )
        for key, row in proposed.items():
            if key not in actual:
                issues.append({"code": "REQUESTED_ROW_MISSING", "member": member, "parentName": row["Name" if member == PARENT else LINK]})
                continue
            for field, value in row.items():
                if (member, field) == (CURRENCY, "TransCurrencyName"):
                    derived_display_fields.append({
                        "member": member, "parentName": row[LINK],
                        "identity": {part: row[part] for part in KEYS[member]},
                        "field": field, "submittedValue": value,
                        "exportedValue": actual[key].get(field),
                        "baselineValue": old.get(key, {}).get(field),
                        "classification": "derived_display_field",
                        "persistenceEqualityExpected": False,
                        "source": "PlanningCurrencyEO.xml and PlanTypeService/PlanningOptionCurrencyVO.xml: TransCurrencyName IsPersistent=false",
                        "referenceValidation": "not_established_by_this_comparison; owning preparation and captured validation require qualified currenciesLOV evidence",
                    })
                    continue
                if actual[key].get(field) != value:
                    issues.append(
                        {
                            "code": "REQUESTED_VALUE_MISMATCH",
                            "member": member,
                            "parentName": row["Name" if member == PARENT else LINK],
                            "field": field,
                        }
                    )
                elif key not in old or old[key].get(field) != value:
                    changes.append({"member": member, "field": field,
                                    "parentName": row["Name" if member == PARENT else LINK]})
        for key, row in actual.items():
            if key in old or key in proposed:
                continue
            if generated_translation(member, row):
                generated_count += 1
            else:
                issues.append(
                    {
                        "code": "UNEXPECTED_ADDITION_REQUIRES_RECONCILIATION",
                        "member": member,
                            "parentName": row["Name" if member == PARENT else LINK],
                    }
                )
    return {
        "status": (
            "verification_failed"
            if issues
            else "matched_requested_delta" if changes else "already_matches"
        ),
        "issues": issues if len(parent_names) > 1 else [
            {key: value for key, value in issue.items() if key != "parentName"}
            for issue in issues
        ],
        "matchedChangedFields": len(changes),
        "derivedDisplayFields": derived_display_fields,
        "derivedTranslationFields": derived_translation_fields,
        "requiresOwningWorkflowReferenceValidationEvidence": True,
        "permittedGeneratedTranslationCount": generated_count,
        "records": [
            {"name": name,
             "status": "verification_failed" if any(i.get("parentName") == name for i in issues)
                       else "matched_requested_delta" if any(c.get("parentName") == name for c in changes)
                       else "already_matches",
             "matchedChangedFields": sum(c.get("parentName") == name for c in changes),
             "derivedDisplayFields": [item for item in derived_display_fields if item["parentName"] == name],
             "derivedTranslationFields": [item for item in derived_translation_fields if item["parentName"] == name],
             "issues": [i for i in issues if i.get("parentName") == name]}
            for name in parent_names
        ],
        "preservationIssues": [i for i in issues if i.get("parentName") not in parent_names],
        "comparisonOnly": True,
        "requiresOwningWorkflowTerminalAndIndependentAcquisitionEvidence": True,
        "beforeSha256": hashlib.sha256(before).hexdigest(),
        "submittedSha256": hashlib.sha256(submitted).hexdigest(),
        "afterSha256": hashlib.sha256(after).hexdigest(),
    }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    for field in ("before", "submitted", "after"):
        p.add_argument("--" + field, type=Path, required=True)
    p.add_argument("--environment", required=True)
    p.add_argument("--operation", choices=("create", "update"), required=True)
    a = p.parse_args()
    try:
        require(
            a.after.resolve() not in {a.before.resolve(), a.submitted.resolve()},
            "INDEPENDENT_READBACK_PATH_REQUIRED",
        )
        result = compare(
            a.before.read_bytes(),
            a.submitted.read_bytes(),
            a.after.read_bytes(),
            environment=a.environment,
            operation=a.operation,
        )
        print(json.dumps(result, indent=2))
        return int(bool(result["issues"]))
    except (OSError, ValueError, KeyError, TypeError) as e:
        print(
            json.dumps(
                {
                    "status": "blocked",
                    "issues": [
                        {
                            "code": (
                                str(e)
                                if isinstance(e, ContractError)
                                else "INVALID_COMPARISON_INPUT"
                            )
                        }
                    ],
                }
            )
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
