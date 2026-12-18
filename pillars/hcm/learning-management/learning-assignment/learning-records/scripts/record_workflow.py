"""Host entry point for natural-language, table and workbook Learning Records requests."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from copy import deepcopy
import json
import os
import sys

from record_dates import (
    day,
    expand_pattern,
    expiry_recommendation,
    hdl_date,
    next_schedule,
    validate_policy,
)
from record_learning import (
    DATES,
    FAMILIES,
    OPTIONAL,
    SOURCE_FIELDS,
    STATUS,
    child_attempts,
    completion,
    item_for,
    load_assignment,
    native_key,
    person_for,
    profile_step,
    indexed_context,
    unique_match,
)
from record_stages import NeedsInput, Proposal, digest, need, next_steps, reference, result_report

MAINTENANCE = {"Correct", "Complete", "Reopen", "Withdraw", "Delete"}


def resolve_item(context, row):
    number = need(row, "LearningReference")

    spec = row.get("prerequisite", {})
    family = row.get("LearningType")
    if not isinstance(spec, dict):
        raise NeedsInput("Supply named fields for the prerequisite.")
    found = [
        item_for(context, ref)
        for ref in (number, spec.get("number"), spec.get("title"))
        if ref and str(ref).casefold() in context["itemsIndex"]
    ]
    if found:
        item = found[0]
        if (
            any(it["number"] != item["number"] for it in found)
            or family
            and family != item["type"]
            or spec.get("number")
            and str(spec["number"]).casefold() != str(item["number"]).casefold()
            or spec.get("title")
            and str(spec["title"]).casefold() != str(item.get("title", "")).casefold()
        ):
            raise NeedsInput("Resolve the conflicting learning item number, title or type.")
        return item, None
    if family not in ("Legacy", "Noncatalog") or not spec:
        raise NeedsInput(
            "Resolve the learning item or supply the missing legacy/noncatalog prerequisite."
        )
    title = need(spec, "title")
    supplied = set(spec) - {
        "title",
        "number",
        "owner",
        "effectiveStart",
        "effectiveEnd",
        "description",
        "SourceType",
        "SourceId",
        "SourceInfo",
        "SourceSystemOwner",
        "SourceSystemId",
    }
    if supplied:
        raise NeedsInput("Map the requested prerequisite attributes: " + ", ".join(sorted(supplied)))
    effective = hdl_date(need(spec, "effectiveStart"))
    identity = spec.get("number") or native_key("ITEM", family, number)
    if (
        not isinstance(identity, str)
        or identity.upper().startswith("OLC")
        or family == "Legacy"
        and not identity.isalnum()
    ):
        raise NeedsInput(
            "Use an external item number without the reserved OLC prefix. A legacy number must be alphanumeric."
        )
    values = dict(Title=title, LearningItemNumber=identity, EffectiveStartDate=effective)
    if spec.get("effectiveEnd"):
        end = hdl_date(spec["effectiveEnd"])
        if day(end) < day(effective):
            raise NeedsInput("The item's effective end date must be on or after its start date.")
        values["EffectiveEndDate"] = end
    if spec.get("description"):
        field = "ShortDescription" if family == "Legacy" else "Description"
        values[field] = spec["description"]
    if family == "Legacy" or spec.get("owner"):
        values["OwnedByPersonNumber"] = person_for(context, need(spec, "owner"))["number"]
    for key in ("SourceType", "SourceId", "SourceInfo", "SourceSystemOwner", "SourceSystemId"):
        if key in spec:
            values[key] = spec[key]
    item = dict(
        number=identity,
        type=family,
        hdlType="ORA_LEGACY" if family == "Legacy" else "ORA_NON_CATALOG",
        EffectiveStartDate=effective,
        EffectiveEndDate=values.get("EffectiveEndDate", "4712/12/31"),
        renewalConfigured=False,
    )
    return item, values


def request_items(context, rows, first_row):
    """Resolve a shared prerequisite once, even when its details appear after a learner row."""
    resolved = {}
    aliases = defaultdict(set)
    definitions = {}
    conflicts = set()
    for row in rows:
        if (
            not row.get("prerequisite")
            or row.get("inputIssues")
            or first_row[row["SourceRowKey"]] != row["_index"]
        ):
            continue
        index = row["_index"]
        try:
            item, values = resolve_item(context, row)
        except NeedsInput as error:
            resolved[index] = error
            continue
        key = (item["type"], item["number"])
        for ref in (row["LearningReference"], item["number"], row["prerequisite"].get("title")):
            if ref:
                aliases[str(ref).casefold()].add(key)
        if key not in definitions:
            definitions[key] = (item, values)
        elif values is not None:
            original_item, original = definitions[key]
            if original is None or any(k in original and original[k] != v for k, v in values.items()):
                conflicts.add(key)
            else:
                original.update(values)
                if "EffectiveEndDate" in values:
                    original_item["EffectiveEndDate"] = values["EffectiveEndDate"]
    for keys in aliases.values():
        # A number or title shared by different proposed items of the same type
        # must be resolved before either dependent create can be offered.
        families = Counter(family for family, _ in keys)
        conflicts.update(
            key for key in keys if definitions[key][1] is not None and families[key[0]] > 1
        )
    for row in rows:
        index = row["_index"]
        if index in resolved:
            continue
        family = row.get("LearningType")
        candidates = [
            key
            for key in aliases.get(str(row.get("LearningReference")).casefold(), ())
            if not family or key[0] == family
        ]
        if len(candidates) > 1 or any(key in conflicts for key in candidates):
            resolved[index] = NeedsInput(
                "Resolve the conflicting definitions for this shared prerequisite."
            )
        elif candidates:
            resolved[index] = definitions[candidates[0]]
        else:
            try:
                resolved[index] = resolve_item(context, row)
            except NeedsInput as error:
                resolved[index] = error
    return resolved


def maintain(plan, context, row, item):
    number = need(row, "LearningRecordNumber")
    rec = unique_match(context["recordsIndex"].get(str(number).casefold(), ()), number, "existing assignment")
    if (
        rec.get("LearnerNumber") != row["LearnerNumber"]
        or rec.get("LearningItemNumber") != item["number"]
    ):
        raise NeedsInput("The current assignment belongs to a different learner or item.")
    op = row["CycleState"]
    family = item["type"]
    old = need(rec, "Status")
    native_status = need(rec, "LearningRecordStatus")
    if old in STATUS and native_status != STATUS[old]:
        raise NeedsInput("Reconcile the current display status with its native value.")
    if old == "Bypass Completed" and native_status != "ORA_ASSN_REC_BYPASSCOMPLETE":
        raise NeedsInput("Reconcile the existing bypass history with its saved native status.")
    manager = rec.get("AssignmentSubType") == "ORA_EVT_SUBT_MANAGER"
    if op == "Reopen":
        if not (
            manager
            and family in {"Course", "Learning Path"}
            and old in {"Completed", "Bypass Completed"}
        ):
            raise NeedsInput("Only an eligible manager-origin course or path can reopen to Active.")
        target = "Active"
    elif op in {"Withdraw", "Delete"}:
        allowed = {"Withdraw"} if old == "Active" and family in {"Course", "Learning Path"} else set()
        if family in {"Course", "Learning Path"} and old in {
            "Active",
            "Withdrawn",
            "Completed",
            "Bypass Completed",
        }:
            allowed.add("Delete")
        if family == "Legacy" and old in {"Completed", "Withdrawn", "Bypass Completed"}:
            allowed.add("Delete")
        if family == "Noncatalog" and old != "Deleted":
            allowed.add("Delete")
        if family in {"Self-Paced Learning", "Event"}:
            allowed = set(rec.get("allowedOperations", []))
        if op not in allowed:
            raise NeedsInput(
                "This transition is unsupported for the record type, origin or current status."
            )
        target = "Withdrawn" if op == "Withdraw" else "Deleted"
    elif op == "Complete":
        if family in {"Legacy", "Noncatalog"}:
            raise NeedsInput(
                "An existing assignment of this type has no qualified completion transition."
            )
        if old != "Active":
            raise NeedsInput("Resolve the current state before completing this assignment.")
        if family in {"Course", "Learning Path", "Self-Paced Learning", "Event"}:
            if rec.get("renewalConfigured") and row.get("CompletionMode") == "Parent history":
                raise NeedsInput("A renewing Active assignment needs completion through its children.")
            # A course-level number is never the child's enrollment number.
            if (
                family in {"Course", "Learning Path"}
                and row.get("CompletionMode") == "Parent history"
                and rec.get("renewalConfigured") is False
            ):
                return load_assignment(plan, context, row, item, "Bypass Completed", existing=rec)
            if (
                family in {"Self-Paced Learning", "Event"}
                and len(need(item, "activities")) == 1
                and not row.get("attempts")
                and rec.get("renewalConfigured") is False
            ):
                return load_assignment(plan, context, row, item, "Completed", existing=rec)
            row = dict(row, _existing=rec)
            if family in {"Self-Paced Learning", "Event"} and rec.get("renewalConfigured") is True:
                return child_attempts(
                    plan,
                    context,
                    row,
                    item,
                    [],
                    rec.get("AssignmentNumber"),
                    None,
                    row.get("attempts", []),
                    True,
                )
            return completion(plan, context, row, item, [], rec.get("AssignmentNumber"))
        target = "Completed"
    else:
        if old == "Deleted":
            raise NeedsInput("A logically deleted assignment cannot be corrected.")
        if family in {
            "Legacy",
            "Noncatalog",
            "Event",
            "Self-Paced Learning",
        } and "Correct" not in rec.get("allowedOperations", []):
            raise NeedsInput("Verify correction support for the selected type, origin and status.")
        if not any(k in row for k in (*DATES, *OPTIONAL)):
            raise NeedsInput("Identify the attribute or date to correct.")
        target = None
    return load_assignment(plan, context, row, item, target, existing=rec)


def prepare_row(plan, context, row, resolution, previous=()):
    fields = (
        set(DATES)
        | set(OPTIONAL)
        | SOURCE_FIELDS
        | {
            "_index",
            "SourceRowKey",
            "CycleState",
            "LearnerNumber",
            "LearningReference",
            "LearningType",
            "prerequisite",
            "LearningRecordNumber",
            "AssignmentNumber",
            "AssignmentType",
            "AssignmentSubType",
            "AssignmentAttributionType",
            "AssignmentAttributionNumber",
            "AssignmentAttributionCode",
            "AssignedByPersonNumber",
            "RenewalGroup",
            "InitiativeNumber",
            "InitiativeName",
            "createInitiative",
            "CompletionMode",
            "ChildReference",
            "children",
            "confirmAttemptDates",
            "attempts",
            "inputIssues",
            "provenance",
        }
    )
    unmapped = set(row) - fields
    if unmapped:
        raise NeedsInput(
            "Map the supplied fields or confirm their omission: " + ", ".join(sorted(unmapped))
        )
    for key, value in row.items():
        if key in {"children", "prerequisite"} and not isinstance(value, dict):
            raise NeedsInput("Supply named fields for " + key + ".")
        if key in {"attempts", "inputIssues"} and not isinstance(value, list):
            raise NeedsInput("Supply rows for " + key + ".")
        if key not in {"children", "prerequisite", "attempts", "inputIssues"} and isinstance(
            value, (dict, list)
        ):
            raise NeedsInput("Supply a single value for " + key + ".")
    if not all(isinstance(a, dict) for a in row.get("attempts", [])):
        raise NeedsInput("Map each attempt to a row of named activity fields.")
    op = need(row, "CycleState")
    if op not in MAINTENANCE | {"PastCompleted", "Active"}:
        raise NeedsInput(
            "Choose historical completion, Active enrollment or supported record maintenance. Purge and recommendations are outside scope."
        )
    person = person_for(context, need(row, "LearnerNumber"))
    row["LearnerNumber"] = person["number"]
    if isinstance(resolution, NeedsInput):
        raise resolution
    item, item_values = resolution
    deps = []
    if item_values is not None:
        deps.append(
            plan.add(
                ["prerequisite", item["type"], item["number"]],
                "create-or-reuse",
                item["type"] + "LearningItem",
                item_values,
                item_values,
            )
        )
    if item.get("type") not in FAMILIES or (
        row.get("LearningType") and row["LearningType"] != item["type"]
    ):
        raise NeedsInput("Resolve the learning type against the selected item.")
    if op in {"Active", "Reopen"} and person.get("active") is not True:
        raise NeedsInput("Verify active-enrollment eligibility for this learner.")
    if op in MAINTENANCE:
        return maintain(plan, context, row, item)
    if op == "PastCompleted":
        completion_date = day(hdl_date(need(row, "CompletionDate")).split()[0])
        if (
            not day(need(item, "EffectiveStartDate"))
            <= completion_date
            <= day(need(item, "EffectiveEndDate"))
        ):
            raise NeedsInput("Historical completion falls outside the learning item's effective dates.")
        if completion_date > day(need(context, "businessDate")):
            raise NeedsInput("A historical completion is in the future.")
    if "children" in row and (
        not isinstance(row["children"], dict)
        or not all(isinstance(a, dict) for a in row["children"].values())
    ):
        raise NeedsInput("Map child details to the corresponding learning item number.")
    if row.get("RenewalGroup") and (
        op != "PastCompleted"
        or item["type"] != "Course"
        or row.get("InitiativeNumber")
        or row.get("InitiativeName")
    ):
        raise NeedsInput(
            "Renewal history must be standalone course history before the initiative generates the next assignment."
        )
    profile_deps, assignment = profile_step(plan, context, row, item)
    deps.extend([*previous, *profile_deps])
    if op == "Active":
        if item["type"] in {"Legacy", "Noncatalog"}:
            raise NeedsInput("Legacy and noncatalog migration supports historical learning.")
        if any(k in row for k in ("CompletionDate", "attempts")):
            raise NeedsInput("Resolve the conflict between Active enrollment and completion details.")
        # At baseline the qualified batch lookup checks active children when a
        # new course assignment is needed. An existing matching parent can be reused.
        return load_assignment(plan, context, row, item, "Active", deps, assignment)
    return completion(plan, context, row, item, deps, assignment)


def add_renewal(plan, context, group, rows, spec):
    name, rules = need(spec, "name"), need(spec, "policy")
    validate_policy(rules)
    members = need(spec, "roster")
    if not isinstance(members, list):
        raise NeedsInput("Supply the roster as a list of learners.")
    conditions = spec.get("criteria", {})
    if not isinstance(conditions, dict):
        raise NeedsInput("Identify the audience conditions that must all match.")
    people = [person_for(context, p) for p in members]
    for p in people:
        if any(key not in p for key in conditions):
            raise NeedsInput("Resolve roster member attributes before evaluating the audience.")
    audience = sorted({p["number"] for p in people if all(p[k] == v for k, v in conditions.items())})
    if not audience:
        raise NeedsInput(
            "No roster member meets all conditions. Confirm the intended renewal population."
        )
    histories = []
    latest = {}
    items = set()
    for row in rows:
        outcome = plan.rows[row["_index"]]
        if "stage" not in outcome:
            raise NeedsInput("The agreed history is incomplete for this initiative's population.")
        histories.append(outcome["stage"])
        items.add(item_for(context, row["LearningReference"])["number"])
        learner = person_for(context, row["LearnerNumber"])["number"]
        completed = day(hdl_date(row["CompletionDate"]).split()[0])
        if learner not in latest or completed > latest[learner][0]:
            latest[learner] = completed, row.get("DueDate")
    if len(items) != 1:
        raise NeedsInput("Each initiative needs one resolved course.")
    course = items.pop()
    config = dict(
        name=name,
        item=course,
        assignmentType="Required",
        renewals=True,
        policy=rules,
        priorCompletionRule="Reassign regardless of prior completion date",
        priorCompletionDates="Calculate from renewal values",
        roster=sorted({p["number"] for p in people}),
        criteria=conditions,
        expectedAudience=audience,
    )
    if "profileSettings" in spec:
        config["profileSettings"] = spec["profileSettings"]
    if "audienceReference" in spec:
        config["audienceReference"] = spec["audienceReference"]
    # Reuse a compatible existing profile only after its settings and audience match.
    profile = plan.add(
        ["renewal", group, course],
        "ensure-profile",
        "LearningAssignmentProfile",
        config,
        config,
        histories,
        outputs=["AssignmentNumber"],
    )
    assignment = reference(profile, "AssignmentNumber")
    process = plan.add(
        ["process", group, course],
        "process",
        "LearningAssignmentProfile",
        {"AssignmentNumber": assignment},
        {"AssignmentNumber": assignment, "ProcessingStatus": "Succeeded"},
        [profile],
    )
    outputs = []
    for learner in audience:
        expected = dict(
            AssignmentNumber=assignment,
            LearnerNumber=learner,
            LearningItemNumber=course,
            GeneratedCount=1,
        )
        schedule = {"basis": "Initial assignment policy"}
        if learner in latest:
            opened, due = next_schedule(
                rules, *latest[learner], calendar_anchor=spec.get("calendarAnchor")
            )
            schedule = dict(
                basis="Prior completion",
                anchor=latest[learner][0].isoformat(),
                proposedStart=opened.isoformat(),
                proposedDue=due.isoformat(),
            )
            if opened >= day(context["businessDate"]):
                expected.update(StartDate=opened.isoformat(), DueDate=due.isoformat())
        # Capture the deployed rule's expected status and any execution-date
        # fallback independently of the assignment being checked.
        qualified = context.get("renewalExpectations", {}).get(group, {}).get(learner, {})
        if "status" in qualified:
            expected["Status"] = qualified["status"]
        if "StartDate" not in expected and {"start", "due"} <= qualified.keys():
            expected.update(
                StartDate=day(qualified["start"]).isoformat(), DueDate=day(qualified["due"]).isoformat()
            )
        stage = plan.add(
            ["generated", group, learner, course],
            "verify",
            "LearningRecord",
            {},
            expected,
            [process],
            notes=schedule,
        )
        plan.steps[stage]["requiredExpectations"] = ["Status", "StartDate", "DueDate"]
        outputs.append(stage)
    population = plan.add(
        ["generated-population", group, course],
        "verify",
        "LearningRecord",
        {},
        dict(
            AssignmentNumber=assignment,
            LearningItemNumber=course,
            GeneratedLearners=audience,
            GeneratedCount=len(audience),
        ),
        [process],
    )
    return {
        "profile": profile,
        "processing": process,
        "generated": outputs,
        "populationCheck": population,
        "audience": audience,
    }


def prepare(request, context):
    context = indexed_context(context)
    plan = Proposal(need(context, "target"), need(context, "businessDate"), context.get("principal"))
    day(need(context, "businessDate"))
    inputs = list(request.get("rows", []))
    for i, pattern in enumerate(request.get("patterns", []), 1):
        try:
            inputs.extend(expand_pattern(pattern))
        except (NeedsInput, KeyError, TypeError, OverflowError) as error:
            plan.rows[f"pattern:{i}"] = {"issue": str(error)}
            group = pattern.get("defaults", {}).get(
                "RenewalGroup", request.get("defaults", {}).get("RenewalGroup")
            )
            if group:
                inputs.append(
                    {"RenewalGroup": group, "inputIssues": ["Resolve the incomplete history pattern."]}
                )
    rows = []
    for index, raw in enumerate(inputs, 1):
        if not isinstance(raw, dict):
            plan.rows[str(index)] = {"issue": "Supply a table row with named fields."}
            continue
        row = dict(request.get("defaults", {}), **{k: v for k, v in raw.items() if v not in ("", None)})
        if raw.get("_index") or "_existing" in row:
            row["inputIssues"] = ["Use business input fields only."]
        if isinstance(row.get("CycleState"), str) and row["CycleState"] in MAINTENANCE:
            clears = [
                key for key, value in raw.items() if key in {*DATES, *OPTIONAL} and value in (None, "")
            ]
            if clears:
                row["inputIssues"] = [
                    "Confirm the supported clearing operation for " + ", ".join(sorted(clears)) + "."
                ]
        row["_index"] = str(index)
        if not row.get("SourceRowKey"):
            facts = [
                row.get(k)
                for k in (
                    "LearnerNumber",
                    "LearningReference",
                    "LearningRecordNumber",
                    "CycleState",
                    "CompletionDate",
                    "StartDate",
                    "RenewalGroup",
                )
            ]
            row["SourceRowKey"] = native_key("ROW", facts)
        if not isinstance(row["SourceRowKey"], (int, str)) or not isinstance(
            row.get("RenewalGroup", ""), str
        ):
            plan.rows[str(index)] = {"issue": "Use a text source row key and initiative group."}
            continue
        row["SourceRowKey"] = str(row["SourceRowKey"])
        if "retryOf" in request and row["SourceRowKey"] not in request["retryOf"]:
            row["inputIssues"] = ["Identify this correction using its original source row key."]
        rows.append(row)
    first_row = {}
    for row in rows:
        first_row.setdefault(row["SourceRowKey"], row["_index"])
    intents = {}
    cycle_keys = {}
    resolved_items = request_items(context, rows, first_row)
    for row in rows:
        try:
            person = person_for(context, need(row, "LearnerNumber"))["number"]
            resolution = resolved_items[row["_index"]]
            if isinstance(resolution, NeedsInput):
                continue
            item = resolution[0]["number"]
            cycle_keys[row["_index"]] = (row.get("RenewalGroup"), person, item)
            if row.get("LearningRecordNumber"):
                identity = ["existing", row["LearningRecordNumber"]]
            else:
                date_field = (
                    "CompletionDate" if row.get("CycleState") == "PastCompleted" else "StartDate"
                )
                identity = [
                    row.get("CycleState"),
                    person,
                    item,
                    row.get("InitiativeNumber") or row.get("InitiativeName"),
                    hdl_date(need(row, date_field)),
                ]
            intents[row["_index"]] = digest(identity)
        except NeedsInput:
            continue
    repeated = Counter(
        intents[r["_index"]]
        for r in rows
        if r["_index"] in intents and first_row[r["SourceRowKey"]] == r["_index"]
    )
    groups = defaultdict(list)
    chains = {}

    def sort_key(row):
        if not row.get("RenewalGroup"):
            return (0, "")
        try:
            return (1, hdl_date(row.get("CompletionDate")))
        except NeedsInput:
            return (1, "")

    for row in sorted(rows, key=sort_key):
        index = row["_index"]
        key = row["SourceRowKey"]
        group = row.get("RenewalGroup")
        if group:
            groups[group].append(row)
        if first_row[key] != index:
            plan.rows[index] = dict(
                sourceKey=key,
                issue="Correct or remove this duplicate SourceRowKey from row " + first_row[key] + ".",
            )
            continue
        before = len(plan.steps)
        chain = cycle_keys.get(index)
        try:
            if index in intents and repeated[intents[index]] > 1:
                raise NeedsInput(
                    "Reconcile multiple source rows for the same learner, item and cycle or native record."
                )
            if row.get("inputIssues"):
                if not isinstance(row["inputIssues"], list) or not all(
                    isinstance(v, str) for v in row["inputIssues"]
                ):
                    raise NeedsInput("Resolve the source row's input issues.")
                raise NeedsInput("; ".join(row["inputIssues"]))
            if group and chain and chains.get(chain) == "blocked":
                raise NeedsInput("An earlier cycle for this learner requires correction.")
            previous = [chains[chain]] if group and chain in chains else []
            end = prepare_row(plan, context, deepcopy(row), resolved_items[index], previous)
            plan.rows[index] = dict(
                sourceKey=key,
                stage=end,
                historySource=row.get("provenance", "Supplied"),
                learner={
                    "supplied": row["LearnerNumber"],
                    "resolved": plan.steps[end]["expected"]["LearnerNumber"],
                },
                item={
                    "supplied": row["LearningReference"],
                    "resolved": plan.steps[end]["expected"]["LearningItemNumber"],
                },
                requestedOutcome=row["CycleState"],
            )
            if group and chain:
                chains[chain] = end
        except NeedsInput as exc:
            while len(plan.steps) > before:
                plan.steps.popitem()
            plan.rows[index] = dict(sourceKey=key, issue=str(exc))
            if group and chain:
                chains[chain] = "blocked"
    for group in request.get("renewals", {}):
        if group not in groups:
            plan.rows["renewal:" + group] = {
                "issue": "Identify the agreed historical rows or confirmed historical pattern for this initiative."
            }
    for group, batch in groups.items():
        before = len(plan.steps)
        try:
            spec = need(request.get("renewals", {}), group)
            plan.rows["renewal:" + group] = add_renewal(plan, context, group, batch, spec)
        except NeedsInput as exc:
            while len(plan.steps) > before:
                plan.steps.popitem()
            plan.rows["renewal:" + group] = {"issue": str(exc)}
            spec = request.get("renewals", {}).get(group, {})
            if isinstance(spec, dict):
                suggestion = expiry_recommendation(
                    [r for r in batch if "stage" in plan.rows[r["_index"]]], spec.get("policy", {})
                )
                if suggestion:
                    plan.rows["renewal:" + group]["recommendation"] = suggestion
    if not rows:
        plan.rows["intake"] = {
            "issue": "Supply a learner, learning item and desired outcome, or attach a source table."
        }
    return plan.result()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("plan", "next", "report", "sample", "lookups"))
    parser.add_argument(
        "--scenario",
        choices=("history", "active", "maintenance", "attempts", "renewals"),
        default="history",
    )
    parser.add_argument(
        "--source", help="CSV or XLSX under the host's FSCR_LEARNING_RECORDS_INPUT_ROOT"
    )
    args = parser.parse_args()
    try:
        if args.operation == "sample":
            from record_input import sample_tables

            json.dump(
                {"illustrative": True, "tables": dict(sample_tables(args.scenario))},
                sys.stdout,
                indent=2,
            )
            print()
            return
        data = json.load(sys.stdin)
        if args.operation == "plan":
            request = data["request"]
            if args.source:
                from record_input import add_source, processing_limits

                try:
                    request = add_source(
                        request, args.source, input_root=os.getenv("FSCR_LEARNING_RECORDS_INPUT_ROOT")
                    )
                except processing_limits.Error as error:
                    raise NeedsInput(str(error)) from error
            result = prepare(request, data["context"])
        elif args.operation == "lookups":
            from record_bulk import lookup_selections

            result = lookup_selections(data["plan"], data.get("observations", {}))
        elif args.operation == "report":
            result = result_report(data["plan"], data.get("observations", {}))
        else:
            result = next_steps(data["plan"], data.get("observations", {}))
        json.dump(result, sys.stdout, ensure_ascii=False, indent=2)
        print()
    except (ValueError, KeyError, TypeError, OSError) as error:
        parser.exit(2, "Learning Records could not read this request: " + str(error) + "\n")


if __name__ == "__main__":
    main()
