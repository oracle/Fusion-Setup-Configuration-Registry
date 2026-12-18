"""Dependency-ordered Learning Records proposals and independent result comparison."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
import profile_values

QUANTITIES = {
    "ActualScore",
    "LearningRecordTotalActualEffort",
    "CPEPoints",
    "ActivityAttemptActualScore",
    "ActivityAttemptActualEffort",
}


def same_field(name, actual, expected):
    if name in QUANTITIES and expected is not None:
        return profile_values.numeric_equal(expected, actual)
    return actual == expected


class NeedsInput(ValueError):
    """Business input or an independently resolved fact is missing."""


def digest(value):
    canonical = json.dumps(
        value, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False
    )
    return hashlib.sha256(canonical.encode()).hexdigest()


def need(data, key):
    if not isinstance(data, dict):
        raise NeedsInput(f"Supply named fields for {key}.")
    value = data.get(key)
    if value is None or value == "" or value == []:
        raise NeedsInput(f"Supply or resolve {key}.")
    return value


def reference(stage, field):
    return {"fromStage": stage, "field": field}


class Proposal:
    def __init__(self, target, business_date, principal=None):
        self.target = target
        self.scope = {"businessDate": business_date, "principal": principal}
        self.steps = {}
        self.rows = {}

    def add(
        self,
        identity,
        action,
        object_name,
        values,
        expected,
        depends=(),
        *,
        outputs=(),
        before=None,
        notes=None,
    ):
        key = "LR" + digest([self.target, identity])[:24]
        step = dict(
            action=action,
            object=object_name,
            values=values,
            expected=expected,
            depends=list(dict.fromkeys(depends)),
            outputs=list(outputs),
        )
        if before:
            step["before"] = before
        if notes:
            step["notes"] = notes
        if key in self.steps and self.steps[key] != step:
            raise NeedsInput("The same record or prerequisite has conflicting instructions.")
        self.steps[key] = step
        return key

    def result(self):
        body = dict(target=self.target, scope=self.scope, steps=self.steps, rows=self.rows)
        return dict(**body, revision=digest(body))


def resolve(value, results):
    if isinstance(value, dict):
        if set(value) == {"fromStage", "field"}:
            actual = results[value["fromStage"]]["record"]
            return need(actual, value["field"])
        return {k: resolve(v, results) for k, v in value.items()}
    if isinstance(value, list):
        return [resolve(item, results) for item in value]
    return value


def next_steps(plan, observations):
    """Evaluate operator/adapter observations. No submit/approval capability here.

    A verified earlier stage can survive a corrected proposal only if its target,
    stable identity, bound inputs, dependencies and expected outcome still match.
    """
    if digest({key: plan[key] for key in ("target", "scope", "steps", "rows")}) != plan["revision"]:
        raise ValueError("Proposal changed. Prepare a new revision.")
    results = {}
    for key, stage in plan["steps"].items():
        parents = stage["depends"]
        if any(
            results[parent]["status"] not in {"Verified success", "Existing match"}
            for parent in parents
        ):
            results[key] = {"status": "Not attempted", "dependencies": parents}
            continue
        bound = resolve(stage, results)
        binding = digest([plan["target"], plan["scope"], key, bound])
        evidence = observations.get(key)
        result = {"binding": binding}
        missing_expectations = [
            f for f in stage.get("requiredExpectations", []) if f not in bound["expected"]
        ]
        if missing_expectations:
            result.update(
                status="Blocked",
                reason="Resolve expected schedule against the execution date and profile policy.",
                fields=missing_expectations,
            )
        elif evidence is None:
            result.update(
                status="Awaiting baseline" if stage["action"] != "verify" else "Awaiting readback"
            )
        elif evidence.get("binding") != binding:
            result.update(status="Blocked", reason="Reconcile evidence against this target and stage.")
        else:
            state = evidence.get("state")
            records = evidence.get("matches")
            if state in {"submitted", "uncertain", "running"}:
                result.update(status="Pending", request=evidence.get("request"))
            elif state in {"failed", "denied", "incomplete"}:
                result.update(status="Failed" if state == "failed" else "Blocked", reason=state)
            elif state == "readback" and stage["action"] != "verify":
                result.update(
                    status="Pending",
                    reason="Match the original write to its successful terminal receipt.",
                )
            elif state == "loaded" and (
                evidence.get("terminal") != "Succeeded" or not evidence.get("request")
            ):
                result.update(status="Pending", reason="Reconcile the original loader receipt.")
            elif (
                state not in {"baseline", "loaded", "readback"}
                or not isinstance(records, list)
                or evidence.get("complete") is not True
            ):
                result.update(status="Blocked", reason="A complete independent lookup is required.")
            elif len(records) > 1:
                result.update(
                    status="Blocked", reason="Multiple records matched the intended operation."
                )
            elif not records:
                if state == "baseline" and stage["action"] in {
                    "create-or-reuse",
                    "ensure-profile",
                    "process",
                }:
                    result.update(status="Needs approved execution", values=bound["values"])
                else:
                    result.update(
                        status="Pending" if state != "baseline" else "Blocked",
                        reason="Expected record was absent. Check the existing operation.",
                    )
            else:
                record = records[0]
                if not isinstance(record, dict):
                    raise ValueError("Readback must contain named fields.")
                mismatches = [
                    f
                    for f, v in bound["expected"].items()
                    if f not in record or not same_field(f, record[f], v)
                ]
                if state == "baseline" and stage["action"] == "create-or-reuse":
                    # The scoped lookup may find a prior assignment with Oracle's own
                    # keys. Match all business facts and carry its actual identity forward.
                    generated = set(stage.get("generatedIdentity", []))
                    mismatches = [f for f in mismatches if f not in generated or not record.get(f)]
                absent = [f for f in stage["outputs"] if record.get(f) in (None, "")]
                identity_fields = {
                    "LearningRecordNumber",
                    "LearningItemNumber",
                    "LearnerNumber",
                    "ActivityNumber",
                    "ActivityAttemptNumber",
                    "TaskOwner",
                    "AssignmentSubType",
                    "AssignmentType",
                    "AssignmentAttributionNumber",
                }
                identity_errors = identity_fields.intersection(mismatches)
                if absent:
                    result.update(status="Blocked", fields=absent)
                elif mismatches:
                    terminal_attempt = stage[
                        "object"
                    ] == "LearningRecordActivityAttemptV3" and record.get("ActivityAttemptStatus") in {
                        "ORA_ASSN_TASK_COMPLETED",
                        "ORA_ASSN_TASK_EXEMPTED",
                        "ORA_ASSN_TASK_NOT_PASSED",
                    }
                    changed_baseline = (
                        any(
                            f not in record or not same_field(f, record[f], v)
                            for f, v in bound.get("before", {}).items()
                        )
                        or stage["object"] == "LearningRecordActivityAttemptV3"
                        and not record.get("ActivityAttemptStatus")
                    )
                    if (
                        state == "baseline"
                        and stage["action"] == "update"
                        and not identity_errors
                        and not terminal_attempt
                        and not changed_baseline
                    ):
                        result.update(
                            status="Needs approved execution", values=bound["values"], fields=mismatches
                        )
                    else:
                        result.update(
                            status="Pending" if stage["action"] == "verify" else "Blocked",
                            fields=mismatches,
                        )
                else:
                    result.update(
                        status="Existing match" if state == "baseline" else "Verified success",
                        record={f: record[f] for f in stage["outputs"]},
                    )
        results[key] = result
    return results


def result_report(plan, observations):
    """Build the host's per-row outcome and original-request recovery summary."""
    progress = next_steps(plan, observations)
    actions = {
        "Verified success": "Keep the verified result.",
        "Existing match": "Reuse the verified existing record.",
        "Awaiting baseline": "Check the existing record and duplicates.",
        "Awaiting readback": "Read the saved result in Fusion.",
        "Needs approved execution": "Present the eligible operation through its owning workflow.",
        "Not attempted": "Resolve the prerequisite shown below.",
        "Pending": "Check the original request and saved state before retrying.",
        "Failed": "Review the original errors and correct the affected row.",
        "Blocked": "Resolve the missing evidence or conflicting values.",
    }
    fields = (
        "LearnerNumber",
        "LearningItemNumber",
        "LearningRecordNumber",
        "AssignmentNumber",
        "Status",
        "ActivityAttemptStatus",
        "LearningRecordCompletionDate",
        "ProcessingStatus",
        "StartDate",
        "DueDate",
        "GeneratedCount",
        "GeneratedLearners",
        "RequiredSectionsCompleted",
        "ParentLearningItemNumber",
        "ChildLearningRecordNumber",
    )
    stages = {}
    for key, stage in plan["steps"].items():
        result = progress[key]
        status = result["status"]
        evidence = observations.get(key, {})
        bound = resolve(stage["expected"], progress) if "binding" in result else {}
        actual = evidence.get("matches")
        actual = (
            actual[0]
            if (
                result.get("binding")
                and evidence.get("binding") == result["binding"]
                and isinstance(actual, list)
                and len(actual) == 1
                and isinstance(actual[0], dict)
            )
            else {}
        )
        display_fields = (*fields, *result.get("fields", ()))
        report = dict(
            operation=stage["action"],
            object=stage["object"],
            status=status,
            nextAction=actions[status],
            expected={k: bound[k] for k in display_fields if k in bound},
            actual={k: actual[k] for k in display_fields if k in actual},
        )
        if (
            "binding" in result
            and result["binding"] == evidence.get("binding")
            and evidence.get("request")
        ):
            report["request"] = evidence["request"]
            if evidence.get("batchTerminal"):
                report["batchStatus"] = evidence["batchTerminal"]
        for name in ("reason", "fields", "dependencies"):
            if name in result:
                report[name] = result[name]
        if "GeneratedLearners" in bound and isinstance(actual.get("GeneratedLearners"), list):
            from collections import Counter

            counts = Counter(actual["GeneratedLearners"])
            approved = set(bound["GeneratedLearners"])
            report["missingLearners"] = sorted(approved - counts.keys())
            report["unexpectedLearners"] = sorted(counts.keys() - approved)
            report["duplicateLearners"] = sorted(
                person for person, count in counts.items() if count > 1
            )
        if stage.get("notes", {}).get("sourceRowKey"):
            report["sourceKey"] = stage["notes"]["sourceRowKey"]
        stages[key] = report
    rows = {}
    for key, row in plan["rows"].items():
        if "issue" in row:
            rows[key] = {**row, "status": "Blocked", "nextAction": "Correct the input for this row."}
        elif "stage" in row:
            rows[key] = {**row, "status": stages[row["stage"]]["status"]}
        else:
            rows[key] = {
                "profile": row["profile"],
                "processing": row["processing"],
                "generated": row["generated"],
                "profileStatus": stages[row["profile"]]["status"],
                "processingStatus": stages[row["processing"]]["status"],
                "generatedStatuses": [stages[k]["status"] for k in row["generated"]],
            }
            if "populationCheck" in row:
                rows[key]["populationCheck"] = row["populationCheck"]
                rows[key]["populationStatus"] = stages[row["populationCheck"]]["status"]
    return {
        "target": plan["target"],
        "businessDate": plan["scope"]["businessDate"],
        "revision": plan["revision"],
        "rows": rows,
        "stages": stages,
    }
