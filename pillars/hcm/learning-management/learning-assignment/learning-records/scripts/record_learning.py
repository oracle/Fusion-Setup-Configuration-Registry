"""Prepare native Learning Record stages from resolved business requests (LR-03/04/07/08)."""

from __future__ import annotations

import math
from record_dates import day, hdl_date
import assignment_policy
import profile_values
from record_stages import NeedsInput, digest, need, reference

STATUS = {
    "Active": "ORA_ASSN_REC_ACTIVE",
    "Completed": "ORA_ASSN_REC_COMPLETE",
    "Withdrawn": "ORA_ASSN_REC_WITHDRAWN",
    "Deleted": "ORA_ASSN_REC_DELETED",
}
TYPES = {"Required": "ORA_REQUIRE_ASSIGNMENT", "Voluntary": "ORA_JOIN_ASSIGNMENT"}
FAMILIES = {"Course", "Learning Path", "Self-Paced Learning", "Event", "Legacy", "Noncatalog"}
DATES = {
    "StartDate": "LearningRecordStartDate",
    "DueDate": "LearningRecordDueDate",
    "EffectiveEndDate": "LearningRecordEffectiveEndDate",
    "ApprovedDate": "LearningRecordRequestApprovedDate",
    "ValidFrom": "LearningRecordValidFromDate",
    "ExpiryDate": "LearningRecordExpiryDate",
    "CompletionDate": "LearningRecordCompletionDate",
    "WithdrawnDate": "LearningRecordWithdrawnDate",
    "DeletedDate": "LearningRecordDeletedDate",
    "EffectiveStartDate": "LearningRecordEffectiveStartDate",
}
OPTIONAL = {
    "Score": "ActualScore",
    "Effort": "LearningRecordTotalActualEffort",
    "EffortUnit": "LearningRecordTotalActualEffortUOM",
    "Reason": "LearningRecordReasonCode",
    "Comments": "LearningRecordComments",
    "CPEPoints": "CPEPoints",
    "CPEType": "CPEType",
}
MODES = {"Parent history", "Child completion"}
SOURCE_FIELDS = {
    "AssignmentSourceType",
    "AssignmentSourceId",
    "AssignmentSourceInfo",
    "LearningRecordSourceType",
    "LearningRecordSourceId",
    "LearningRecordSourceInfo",
}


def unique_match(matches, ref, label):
    if ref is None or str(ref).strip() == "":
        raise NeedsInput(f"Supply {label}.")
    if len(matches) != 1:
        raise NeedsInput(f"Resolve {label} to one accessible match ({len(matches)} found).")
    return matches[0]


def unique(records, ref, keys, label):
    matches = [r for r in records if any(
        r.get(k) is not None and str(r[k]).casefold() == str(ref).casefold() for k in keys
    )]
    return unique_match(matches, ref, label)


def indexed_context(context):
    """Index independently resolved reference rows once for a bulk proposal."""
    result = dict(context)
    for collection, keys in (("people", ("number", "name", "email")), ("items", ("number", "title")),
                             ("records", ("LearningRecordNumber",))):
        index = {}
        for record in context.get(collection, ()):
            for ref in {str(record[k]).casefold() for k in keys if record.get(k) is not None}:
                index.setdefault(ref, []).append(record)
        result[collection + "Index"] = index
    return result


def item_for(context, ref):
    if "itemsIndex" not in context:
        return unique(context.get("items", []), ref, ("number", "title"), "learning item")
    return unique_match(context["itemsIndex"].get(str(ref).casefold(), ()), ref, "learning item")


def person_for(context, ref):
    if "peopleIndex" not in context:
        return unique(context.get("people", []), ref, ("number", "name", "email"), "person")
    return unique_match(context["peopleIndex"].get(str(ref).casefold(), ()), ref, "person")


def native_key(kind, *parts):
    return kind + digest(parts)[:24].upper()


def check_attempt_details(attempt, activity):
    for field in ("Score", "ActualEffort"):
        if field in attempt:
            try:
                value = float(attempt[field])
            except (ValueError, TypeError):
                raise NeedsInput(f"Correct the supplied attempt {field}.") from None
            if isinstance(attempt[field], bool) or not math.isfinite(value) or value < 0:
                raise NeedsInput(f"Correct the supplied attempt {field}.")
            if field == "Score" and not activity.get("owner"):
                if value < float(activity.get("minimumScore", 0)) or value > float(
                    activity.get("maximumScore", math.inf)
                ):
                    raise NeedsInput("The supplied score is outside the activity's configured range.")


def load_assignment(
    plan, context, row, item, state, depends=(), assignment=None, parent=None, existing=None
):
    learner = need(row, "LearnerNumber")
    operation = row["CycleState"]
    for name in ("Score", "Effort", "CPEPoints"):
        if name in row:
            value = profile_values.number(row[name])
            if value is None or value < 0:
                raise NeedsInput("Correct the supplied " + name + " or explicitly omit it.")
    baseline = row.get("_existing", {})
    if existing is None and baseline.get("LearningItemNumber") == item["number"]:
        existing = baseline
    number = (
        (existing or {}).get("LearningRecordNumber")
        or row.get("LearningRecordNumber")
        or native_key("LR", row["SourceRowKey"], learner, item["number"])
    )
    values = {
        "LearningRecordNumber": number,
        "LearningItemNumber": item["number"],
        "LearnerNumber": learner,
    }
    for name in (
        "AssignmentSubType",
        "AssignmentAttributionType",
        "AssignmentAttributionNumber",
        "AssignmentAttributionCode",
        "AssignedByPersonNumber",
        *sorted(SOURCE_FIELDS),
    ):
        if name in row:
            values[name] = row[name]
    for name, field in DATES.items():
        if name in row:
            values[field] = hdl_date(row[name])
    for name, field in OPTIONAL.items():
        if name in row:
            values[field] = row[name]
    if state == "Active" and operation in {"PastCompleted", "Complete"}:
        for field in (
            "LearningRecordCompletionDate",
            "LearningRecordValidFromDate",
            "LearningRecordExpiryDate",
            "ActualScore",
            "LearningRecordReasonCode",
            "LearningRecordComments",
        ):
            values.pop(field, None)
    if existing is None:
        values.update(
            LearningItemType=need(item, "hdlType"),
            AssignmentNumber=assignment or row.get("AssignmentNumber") or native_key("ASN", number),
            AssignmentType=TYPES.get(row.get("AssignmentType")),
        )
        if not values["AssignmentType"]:
            raise NeedsInput("Supply Required or Voluntary assignment type.")
    else:
        if existing.get("LearningRecordNumber") != number or existing.get("LearnerNumber") != learner:
            raise NeedsInput("Verify the existing learner and record number before updating.")
        if "AssignmentType" in row and TYPES.get(row["AssignmentType"]) != existing.get(
            "AssignmentType"
        ):
            raise NeedsInput("The existing AssignmentType must be preserved.")
        if "AssignmentNumber" in row and row["AssignmentNumber"] != existing.get("AssignmentNumber"):
            raise NeedsInput("The existing AssignmentNumber must be preserved.")
        values["AssignmentNumber"] = need(existing, "AssignmentNumber")
        for field in (
            "AssignmentSubType",
            "AssignmentType",
            "AssignmentAttributionNumber",
            "AssignmentAttributionType",
            "AssignedByPersonNumber",
            "LearningRecordDueDate",
        ):
            if field in existing:
                values.setdefault(field, existing[field])
        for field in assignment_policy.RECORD_INVARIANTS:
            if field in values and values[field] != existing.get(field):
                raise NeedsInput(f"The existing {field} must be preserved.")
            values[field] = need(existing, field)
    if state:
        values["LearningRecordStatus"] = (
            STATUS[state] if state != "Bypass Completed" else STATUS["Completed"]
        )
    # The parent policy validates scalar native fields. A profile creation dependency
    # is bound to its returned number immediately before Core source preparation.
    validation_row = dict(values)
    if isinstance(validation_row.get("AssignmentNumber"), dict):
        validation_row["AssignmentNumber"] = "PENDING_PROFILE_BINDING"
    policy_current = existing or {"renewalConfigured": item.get("renewalConfigured")}
    policy_op = {"Withdraw": "withdraw", "Delete": "delete"}.get(
        operation, "update" if existing else "create"
    )
    checks = assignment_policy.validate_record(
        policy_op,
        validation_row,
        policy_current,
        as_of=day(need(context, "businessDate")),
        learning_item=item,
    )
    if checks:
        raise NeedsInput(
            "Resolve "
            + ", ".join(dict.fromkeys(e["field"] + " (" + e["code"] + ")" for e in checks))
            + "."
        )
    expected = dict(values)
    before = {}
    if existing:
        for field in (
            "LearningRecordNumber",
            "AssignmentNumber",
            "LearnerNumber",
            *assignment_policy.RECORD_INVARIANTS,
            "Status",
            "renewalConfigured",
        ):
            before[field] = need(existing, field)
        for field in (*OPTIONAL.values(), *DATES.values()):
            if field in existing:
                expected.setdefault(field, existing[field])
                if field in values:
                    before[field] = existing[field]
    if state:
        expected.pop("LearningRecordStatus")
        expected["Status"] = state
    if parent:
        expected["ParentLearningItemNumber"] = parent
    if (
        state == "Completed"
        and item["type"] in {"Self-Paced Learning", "Event"}
        and len(item.get("activities", [])) == 1
    ):
        expected["CompletedActivityNumber"] = need(item["activities"][0], "number")
    stage = plan.add(
        [row["SourceRowKey"], "record", item["number"]],
        "update" if existing else "create-or-reuse",
        "LearningRecord",
        values,
        expected,
        depends,
        outputs=["LearningRecordNumber"],
        before=before,
    )
    if existing is None:
        generated = []
        if not row.get("LearningRecordNumber"):
            generated.append("LearningRecordNumber")
        if not assignment and not row.get("AssignmentNumber"):
            generated.append("AssignmentNumber")
        plan.steps[stage]["generatedIdentity"] = generated
    return stage


def profile_step(plan, context, row, item):
    ref = row.get("InitiativeNumber") or row.get("InitiativeName")
    if not ref:
        return [], None
    keys = {
        "item": item["number"],
        "AssignmentType": TYPES.get(need(row, "AssignmentType")),
        "AssignmentSubType": need(row, "AssignmentSubType"),
        "AssignmentAttributionNumber": need(row, "AssignmentAttributionNumber"),
    }
    if not keys["AssignmentType"]:
        raise NeedsInput("Resolve the assignment type before linking an initiative.")
    matches = [p for p in context.get("profiles", []) if ref in (p.get("number"), p.get("name"))]
    if len(matches) > 1:
        raise NeedsInput("Choose one matching initiative.")
    if matches:
        profile = matches[0]
        if (
            profile.get("item") != item["number"]
            or profile.get("renewals") is not False
            or any(k in profile and profile[k] != v for k, v in keys.items())
        ):
            raise NeedsInput("Resolve the incompatible existing initiative.")
        number = need(profile, "number")
        verify = plan.add(
            ["existing-profile", number],
            "verify",
            "LearningAssignmentProfile",
            {},
            dict(keys, AssignmentNumber=number, renewals=False),
        )
        return [verify], number
    if (
        row.get("InitiativeNumber")
        or row.get("createInitiative") is not True
        or item["type"] == "Event"
    ):
        raise NeedsInput(
            "Resolve a compatible initiative or authorize creation of a supported nonrenewing initiative."
        )
    values = dict(keys, name=ref, renewals=False)
    step = plan.add(
        ["nonrenewing", ref, item["number"]],
        "ensure-profile",
        "LearningAssignmentProfile",
        values,
        values,
        outputs=["AssignmentNumber"],
    )
    return [step], reference(step, "AssignmentNumber")


def activities_for(item, attempts):
    activities = need(item, "activities")
    keys = [(a["number"], a.get("owner")) for a in activities]
    if len(keys) != len(set(keys)):
        raise NeedsInput("Resolve duplicate activity/task references in the item structure.")
    supplied = {}
    for attempt in attempts:
        matches = [
            a
            for a in activities
            if any(attempt.get(k) for k in ("ActivityNumber", "ActivityAttemptNumber"))
            and (not attempt.get("ActivityNumber") or attempt["ActivityNumber"] == a["number"])
            and (
                not attempt.get("ActivityAttemptNumber")
                or attempt["ActivityAttemptNumber"] == a.get("attemptNumber")
            )
            and (not attempt.get("TaskOwner") or a.get("owner") == attempt["TaskOwner"])
        ]
        if len(matches) != 1:
            raise NeedsInput(
                "Resolve the supplied attempt to a unique activity and task on the selected child."
            )
        key = (matches[0]["number"], matches[0].get("owner"))
        if key in supplied:
            raise NeedsInput("Resolve duplicate attempt input for the same activity and task.")
        supplied[key] = attempt
    return [
        (a, supplied.get((a["number"], a.get("owner")), {}))
        for a in activities
        if a.get("required", True) or (a["number"], a.get("owner")) in supplied
    ]


def child_attempts(plan, context, row, item, deps, assignment, parent, attempts, force):
    if (
        not force
        and not attempts
        and len(need(item, "activities")) == 1
        and not item["activities"][0].get("owner")
    ):
        return load_assignment(plan, context, row, item, "Completed", deps, assignment, parent)
    if context.get("activitySequencing") is not True:
        raise NeedsInput("V3 attempts require enabled Activity Sequencing on the target.")
    selected = activities_for(item, attempts)
    if not selected:
        raise NeedsInput("Resolve the activities required for completion.")
    active = load_assignment(plan, context, row, item, "Active", deps, assignment, parent)
    enrollment = reference(active, "LearningRecordNumber")
    last = active
    # Stable order across activities. Learner checklist task must precede its observer.
    selected.sort(
        key=lambda entry: (
            entry[0].get("order", 0),
            entry[0]["number"],
            entry[0].get("owner") == "ORA_OBSERVER",
        )
    )
    for activity, attempt in selected:
        unknown = set(attempt) - {
            "ActivityNumber",
            "ActivityAttemptNumber",
            "TaskOwner",
            "Score",
            "ActualEffort",
            "Note",
            "AttemptDate",
            "AttemptStatus",
            "EnrollmentSourceRowKey",
            "SourceRowKey",
        }
        if unknown:
            raise NeedsInput("Map the supplied attempt fields: " + ", ".join(sorted(unknown)))
        check_attempt_details(attempt, activity)
        source_date = attempt.get("AttemptDate")
        date_source = "Supplied" if source_date else "Confirmed completion date"
        if not source_date:
            if row.get("confirmAttemptDates") is not True:
                raise NeedsInput(
                    "Supply attempt dates or confirm the completion-date mapping for the identified activities."
                )
            source_date = need(row, "CompletionDate")
        when = hdl_date(source_date)
        if day(when.split(" ")[0]) > day(need(context, "businessDate")):
            raise NeedsInput("Historical attempt dates must not be in the future.")
        status = attempt.get("AttemptStatus", "Completed")
        if status not in ("Completed", "ORA_ASSN_TASK_COMPLETED"):
            raise NeedsInput("Resolve the supplied attempt outcome against the requested completion.")
        values = dict(
            LearningRecordNumber=enrollment,
            ActivityNumber=activity["number"],
            ActivityAttemptStatus="ORA_ASSN_TASK_COMPLETED",
            ActivityAttemptDate=when,
        )
        if attempt.get("ActivityAttemptNumber"):
            del values["ActivityNumber"]
            values["ActivityAttemptNumber"] = attempt["ActivityAttemptNumber"]
        if activity.get("owner"):
            values["TaskOwner"] = activity["owner"]
        for field, hdl in (
            ("Score", "ActivityAttemptActualScore"),
            ("ActualEffort", "ActivityAttemptActualEffort"),
            ("Note", "ActivityAttemptNote"),
        ):
            if field in attempt and not (field == "Score" and activity.get("owner")):
                values[hdl] = attempt[field]
        notes = {"attemptDateSource": date_source}
        if attempt.get("SourceRowKey"):
            notes["sourceRowKey"] = attempt["SourceRowKey"]
        if "Score" in attempt and activity.get("owner"):
            notes["scoreHandling"] = "Fusion ignores a score for an observation checklist."
        last = plan.add(
            [row["SourceRowKey"], item["number"], activity["number"], activity.get("owner")],
            "update",
            "LearningRecordActivityAttemptV3",
            values,
            values,
            [last],
            notes=notes,
        )
    expected = dict(
        LearningRecordNumber=enrollment,
        LearningItemNumber=item["number"],
        LearnerNumber=row["LearnerNumber"],
        Status="Completed",
        LearningRecordCompletionDate=hdl_date(row["CompletionDate"]),
    )
    if parent:
        expected["ParentLearningItemNumber"] = parent
    return plan.add(
        [row["SourceRowKey"], item["number"], "rollup"],
        "verify",
        "LearningRecord",
        {},
        expected,
        [last],
        outputs=["LearningRecordNumber"],
    )


def completion(plan, context, row, item, deps, assignment, parent=None, ancestry=()):
    kind, number = item["type"], item["number"]
    if number in ancestry:
        raise NeedsInput("Resolve the cycle in the learning structure.")
    if kind in {"Self-Paced Learning", "Event"}:
        return child_attempts(
            plan, context, row, item, deps, assignment, parent, row.get("attempts", []), False
        )
    if kind in {"Legacy", "Noncatalog"}:
        expected = "Bypass Completed" if kind == "Legacy" else "Completed"
        return load_assignment(plan, context, row, item, expected, deps, assignment, parent)
    if kind not in {"Course", "Learning Path"}:
        raise NeedsInput("Resolve the supported learning type.")
    mode = row.get("CompletionMode")
    if row.get("attempts") or row.get("ChildReference") or row.get("children"):
        if mode == "Parent history":
            raise NeedsInput(
                "Resolve the conflict between parent-only history and supplied child details."
            )
        mode = "Child completion"
    if mode not in MODES:
        raise NeedsInput(
            "Is parent history sufficient, or must underlying child completions be recorded?"
        )
    if mode == "Parent history":
        return load_assignment(plan, context, row, item, "Bypass Completed", deps, assignment, parent)
    references = need(item, "children")
    if kind == "Learning Path":
        # The structure provider supplies the required completion set, including
        # the configured order for sections with choice/minimum rules.
        if item.get("hasAlternativeChildren") and not item.get("requiredChildOrder"):
            raise NeedsInput(
                "Resolve the required activities and section choices for this learning path."
            )
        references = item.get("requiredChildOrder", references)
        if not set(references) <= set(item["children"]) or len(references) != len(set(references)):
            raise NeedsInput("Resolve the required child order against the learning path structure.")
        if set(row.get("children", {})) - set(references):
            raise NeedsInput(
                "Reconcile the requested children with the selected path completion rules."
            )
    children = [item_for(context, ref) for ref in references]
    if kind == "Course":
        eligible = [c for c in children if c["type"] in {"Self-Paced Learning", "Event"}]
        child_ref = row.get("ChildReference")
        if child_ref:
            eligible = [unique(eligible, child_ref, ("number", "title"), "completed course child")]
        elif row.get("attempts"):
            refs = {a.get("ActivityNumber") for a in row["attempts"] if a.get("ActivityNumber")}
            attempt_refs = {
                a["ActivityAttemptNumber"] for a in row["attempts"] if a.get("ActivityAttemptNumber")
            }
            eligible = [
                c
                for c in eligible
                if refs <= {a["number"] for a in c.get("activities", [])}
                and attempt_refs <= {a.get("attemptNumber") for a in c.get("activities", [])}
            ]
        if len(eligible) != 1:
            raise NeedsInput(
                "Select the completed course child: "
                + ", ".join(
                    f"{c.get('title', c['number'])} ({c['number']}, {c['type']})" for c in eligible
                )
            )
        leaf = eligible[0]
        child_row = dict(row)
        child_row.pop("LearningRecordNumber", None)
        child_row.pop("AssignmentNumber", None)
        related = leaf.get("relatedCourseNumber")
        if related is not None and related != number:
            raise NeedsInput("The catalog child belongs to a different source course.")
        # The loader compares the request's item with the enrollment item. An
        # initiative for the course cannot be written as the child's request key.
        child_stage = child_attempts(
            plan, context, child_row, leaf, deps, None, number, row.get("attempts", []), True
        )
        completed = [child_stage]
        links = {"ChildLearningRecordNumber": reference(child_stage, "LearningRecordNumber")}
    else:
        path = load_assignment(plan, context, row, item, "Active", deps, assignment, parent)
        completed = [path]
        for child in children:
            overrides = row.get("children", {}).get(child["number"], {})
            if not isinstance(overrides, dict) or set(overrides) - {
                "attempts",
                "ChildReference",
                "children",
                "confirmAttemptDates",
                "CompletionDate",
                "CompletionMode",
            }:
                raise NeedsInput("Map only the completion details belonging to this path child.")
            if (
                not isinstance(overrides.get("attempts", []), list)
                or not all(isinstance(a, dict) for a in overrides.get("attempts", []))
                or not isinstance(overrides.get("children", {}), dict)
            ):
                raise NeedsInput("Resolve the child activity rows for this path.")
            child_row = dict(row)
            for field in (
                "attempts",
                "ChildReference",
                "children",
                "LearningRecordNumber",
                "AssignmentNumber",
            ):
                child_row.pop(field, None)
            child_row.update(overrides)
            completed = [
                completion(
                    plan, context, child_row, child, completed, None, number, ancestry + (number,)
                )
            ]
        links = {
            "LearningRecordNumber": reference(path, "LearningRecordNumber"),
            "RequiredSectionsCompleted": True,
        }
    expected = dict(
        links,
        LearnerNumber=row["LearnerNumber"],
        LearningItemNumber=number,
        Status="Completed",
        LearningRecordCompletionDate=hdl_date(row["CompletionDate"]),
    )
    if parent:
        expected["ParentLearningItemNumber"] = parent
    if assignment:
        expected["AssignmentNumber"] = assignment
    if row.get("_existing", {}).get("LearningItemNumber") == number:
        expected["LearningRecordNumber"] = need(row["_existing"], "LearningRecordNumber")
    return plan.add(
        [row["SourceRowKey"], number, "parent-rollup"],
        "verify",
        "LearningRecord",
        {},
        expected,
        completed,
        outputs=["LearningRecordNumber"],
    )
