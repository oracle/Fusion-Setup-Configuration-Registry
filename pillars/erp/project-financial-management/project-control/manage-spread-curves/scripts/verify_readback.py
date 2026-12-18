#!/usr/bin/env python3
"""Compare a separately acquired populated export with requested and preserved state."""
import argparse
import json
from pathlib import Path
from artifact_io import PlanningEvidence, read_private_bytes, read_private_text

import validate_import as val


def compare_exports(before_bytes, after_bytes, proposal_bytes, context):
    val.context_objects(context)
    request = context.get("request", {})
    operation = context.get("operation", request.get("operation"))
    environment = context["environment"]
    validation = val.validate_archive(proposal_bytes, operation=operation, environment=environment,
                                      baseline=before_bytes, references=context.get("references"),
                                      requested_rows=request.get("rows"),
                                      parent_description_language=request.get("parentDescriptionLanguage"))
    if validation["status"] != "locally_valid" or not request.get("rows"):
        return dict(status="blocked", issues=validation["issues"] or [dict(code="ORIGINAL_REQUEST_REQUIRED", failureClass="input_validation", blocking=True, message="Provide the original request for independent comparison.")])
    before = val.read_package(before_bytes, environment=environment, full_headers=True)
    after = val.read_package(after_bytes, environment=environment, full_headers=True)
    if before["release"] != after["release"] or before["headers"] != after["headers"]:
        raise val.ContractError("Independent export release/schema must match the qualified baseline.", "catalog_mismatch")
    parents, children = val.index_baseline(before)
    observed, observed_children = val.index_baseline(after)
    delta, transformations, _ = val.normalize_request_rows(
        request["rows"], operation, baseline=before,
        references=context.get("references"), environment=environment,
        parent_description_language=request.get("parentDescriptionLanguage"))
    requested = {row["Name"]: row for row in delta[val.PARENT]}
    requested_children = {(row[val.LINK], row["Language"]): row for row in delta.get(val.TRANSLATION, [])}
    expected_children = {}
    for key in set(children) | set(requested_children):
        expected = dict(children.get(key, {}))
        expected.update(requested_children.get(key, {}))
        if key not in children:
            expected = {field: expected.get(field, "") for field in val.FIELDS[val.TRANSLATION]}
        expected_children[key] = expected
    issues = []

    def issue(code, member, parent_index=None, technical=False):
        item = dict(code=code, member=member, failureClass="input_validation", blocking=True)
        if parent_index is not None:
            item["parentRow"] = parent_index
        if technical:
            item.update(failureClass="catalog_mismatch", owner="implementation",
                        nextAction="Acquire a complete consistent same-target baseline whose parent text is represented by its exported translations; do not infer a locale.")
        issues.append(item)

    expected_names = set(parents) | set(requested)
    if set(observed) != expected_names:
        issue("READBACK_PARENT_IDENTITIES", val.PARENT)
    for name in expected_names:
        expected = dict(parents.get(name, {}))
        expected.update(requested.get(name, {}))
        if name not in parents:
            expected = {field: expected.get(field, "") for field in val.FIELDS[val.PARENT]}
        # The native import locale is not established. Retain only languages
        # consistent with this parent's baseline export view; an after-export
        # alias must equal one of their exact expected TL descriptions.
        alias_changed = name in parents and any(key[0] == name and "Description" in row
                            for key, row in requested_children.items())
        fields = set(expected)
        if alias_changed:
            fields.discard("Description")
        actual = observed.get(name, {})
        if any(actual.get(field) != expected[field] for field in fields):
            index = next((i for i, row in enumerate(delta[val.PARENT], 1) if row["Name"] == name), None)
            issue("READBACK_PARENT_VALUES", val.PARENT, index)
        if alias_changed:
            candidates = {key for key, row in children.items() if key[0] == name
                          and row.get("Description", "") == parents[name].get("Description", "")}
            allowed = {expected_children[key].get("Description", "") for key in candidates}
            if not candidates or actual.get("Description", "") not in allowed:
                index = next((i for i, row in enumerate(delta[val.PARENT], 1) if row["Name"] == name), None)
                issue("READBACK_PARENT_ALIAS" if candidates else "READBACK_PARENT_ALIAS_BASELINE",
                      val.PARENT, index, technical=not candidates)
    for key, expected in expected_children.items():
        actual = observed_children.get(key, {})
        if any(actual.get(field) != value for field, value in expected.items()):
            issue("READBACK_TRANSLATION_VALUES", val.TRANSLATION)
    # Fusion may initialize installed-language rows for new parents; these are
    # distinguished from an unauthorized relationship added to an existing parent.
    extra = set(observed_children) - set(children) - set(requested_children)
    if any(key[0] not in requested or operation != "create" for key in extra):
        issue("READBACK_UNREQUESTED_TRANSLATION", val.TRANSLATION)
    return dict(status="blocked" if issues else "matched_exported_state", issues=issues,
                parentCount=len(requested), additionalCreatedParentTranslationRows=len(extra),
                transformations=transformations,
                checks="Requested values and all exported existing state; parent Description constrained to baseline-compatible expected translation text",
                workflowOwnedChecks=["Terminal import success and row-error inspection before acquisition",
                                     "Fresh, complete, independent populated after-export acquisition and authenticity",
                                     "Qualify additional translation rows on newly created parents against the installed-language policy"],
                serverValidation="not_run")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("baseline", "after", "archive", "context"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--project-root", type=Path, required=True)
    args = parser.parse_args()
    try:
        with PlanningEvidence(args.project_root, "PJO_MANAGE_SPREAD_CURVES") as evidence:
            snapshots = evidence.snapshot({'after': args.after, 'archive': args.archive, 'baseline': args.baseline, 'context': args.context})
            result = compare_exports(snapshots['baseline'], snapshots['after'],
                                     snapshots['archive'], json.loads(snapshots['context'].decode('utf-8')))
    except (ValueError, OSError, KeyError, TypeError) as exc:
        result = dict(status="blocked", stage="independent-readback", issues=[dict(
            code="READBACK_INPUT", blocking=True,
            failureClass=getattr(exc, "failure_class", "artifact_persistence" if isinstance(exc, OSError) else "input_validation"),
            message="Provide qualified same-target native exports, proposal and original request context.")])
    print(json.dumps(result, indent=2))
    return 1 if result["status"] == "blocked" else 0


if __name__ == "__main__":
    raise SystemExit(main())
