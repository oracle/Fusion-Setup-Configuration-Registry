"""Compare a captured administrator result with an entire batch in memory."""

from __future__ import annotations

from collections import defaultdict
from hashlib import sha256

from record_evidence import (
    ExportObservation,
    match_fields,
    normalized,
    relevant_cycle,
    require_export_chain,
    validate_coverage,
    validate_observation_time,
)
from record_input import attachment_snapshot, visible_tables
from record_stages import NeedsInput, need, next_steps, resolve
import processing_limits

# Qualified result sets can be selected by a union of these exact native values.
SELECTION = {
    "LearningRecord": {
        "LearningItemNumber",
        "LearnerNumber",
        "LearningRecordNumber",
        "AssignmentNumber",
        "ParentLearningItemNumber",
    },
    "LearningRecordActivityAttemptV3": {"LearningRecordNumber"},
    "LearningAssignmentProfile": {"AssignmentNumber", "name", "item"},
    "LegacyLearningItem": {"LearningItemNumber", "Title"},
    "NoncatalogLearningItem": {"LearningItemNumber", "Title"},
}


def generated_cycle(stage, progress):
    if "GeneratedCount" not in stage["expected"]:
        return None
    (parent,) = stage["depends"]
    expected = stage["expected"]
    return {
        "AssignmentNumber": expected["AssignmentNumber"],
        "LearningItemNumber": expected["LearningItemNumber"],
        "processingBinding": progress[parent]["binding"],
    }


def lookup_selections(plan, observations):
    """Group outstanding pre-load and post-load reads by object and purpose."""
    progress = next_steps(plan, observations)
    groups = {}
    for key, stage in plan["steps"].items():
        status = progress[key]["status"]
        if status == "Awaiting baseline":
            state = "baseline"
        elif status == "Awaiting readback" or (status == "Pending" and stage["action"] == "verify"):
            state = "readback"
        elif status == "Pending" and observations.get(key, {}).get("request"):
            # The original job still has to confirm the row loaded before comparison.
            state = "loaded"
        else:
            continue
        bound = resolve(stage, progress)
        obj, expected = stage["object"], bound["expected"]
        if obj == "LearningRecord":
            if state == "baseline" and stage["action"] == "create-or-reuse":
                # A learner-wide selection also returns the relevant child offerings.
                field = (
                    "LearnerNumber" if expected.get("Status") == "Active" else "LearningItemNumber"
                )
            elif "LearningRecordNumber" in expected:
                field = "LearningRecordNumber"
            else:
                field = "AssignmentNumber" if "GeneratedCount" in expected else "LearningItemNumber"
            fields = [field]
            if (
                state == "baseline"
                and stage["action"] == "create-or-reuse"
                and "LearningRecordNumber" not in stage.get("generatedIdentity", ())
            ):
                fields.append("LearningRecordNumber")
        elif obj == "LearningRecordActivityAttemptV3":
            fields = ["LearningRecordNumber"]
        elif obj == "LearningAssignmentProfile":
            fields = ["AssignmentNumber" if "AssignmentNumber" in expected else "name"]
        else:
            fields = (
                ["LearningItemNumber", "Title"] if state == "baseline" else ["LearningItemNumber"]
            )
        cycle = generated_cycle(bound, progress)
        group = groups.setdefault(
            (obj, state, cycle["processingBinding"] if cycle else None),
            {"object": obj, "state": state, "stageIds": [], "selection": {}},
        )
        if cycle:
            group["cycle"] = cycle
        group["stageIds"].append(key)
        for field in fields:
            group["selection"].setdefault(field, set()).add(need(expected, field))
    for group in groups.values():
        group["selection"] = {field: sorted(values) for field, values in group["selection"].items()}
    return list(groups.values())


class CapturedRows:
    """Check the original bytes and applied filters once, then index by business identity."""

    def __init__(self, source, definition, receipt, plan):
        source = attachment_snapshot(source)
        self.obj = need(definition, "object")
        if self.obj not in SELECTION or source.suffix.lower() not in {".csv", ".xlsx"}:
            raise NeedsInput(
                "Use a supported native object and an administrator XLSX or CSV capture."
            )
        scope = {"target": plan["target"], **plan["scope"]}
        if not scope["principal"] or any(receipt.get(k) != v for k, v in scope.items()):
            raise NeedsInput("Use evidence from the selected target, principal and business date.")
        if (
            definition.get("qualifiedFor") != {k: scope[k] for k in ("target", "principal")}
            or not definition.get("qualificationReference")
            or receipt.get("object") != self.obj
            or need(definition, "provider") != receipt.get("provider")
            or need(definition, "revision") != receipt.get("revision")
            or receipt.get("sha256") != sha256(source.content).hexdigest()
            or receipt.get("exportStatus") != "Complete"
            or not receipt.get("exportId")
        ):
            raise NeedsInput(
                "Verify the source, approved mapping, original bytes and completion receipt."
            )
        selected = need(receipt, "selection")
        if not isinstance(selected, dict) or not selected or set(selected) - SELECTION[self.obj]:
            raise NeedsInput("Supply the complete applied selection for this object.")
        self.scope = {}
        for key, values in selected.items():
            if (
                not isinstance(values, list)
                or not values
                or not all(isinstance(v, str) and v.strip() for v in values)
            ):
                raise NeedsInput("Supply exact nonblank values for each selected field.")
            self.scope[key] = set(values)
        if receipt.get("selectionMode") != "union" or receipt.get("additionalFilters") != {}:
            raise NeedsInput("Reconcile any additional filters that could hide matching rows.")
        if source.suffix.lower() == ".xlsx":
            sheet_name = need(definition, "worksheet")
            sheets = [rows for title, rows in visible_tables(source) if title == sheet_name]
            if len(sheets) != 1:
                raise NeedsInput(
                    "Identify the qualified data worksheet in the administrator export."
                )
            rows = iter(sheets[0])
        else:
            rows = iter(processing_limits.csv_rows(source.content, source.name))
        header = tuple(next(rows, ()))
        columns = need(definition, "columns")
        if not header or len(set(header)) != len(header) or set(columns) - set(header):
            raise NeedsInput("Resolve missing or ambiguous administrator column headings.")
        mapping = [(header.index(k), v) for k, v in columns.items()]
        self.fields = {v["field"] for _, v in mapping}
        if len(self.fields) != len(mapping) or not self.scope.keys() <= self.fields:
            raise NeedsInput("Map the selected fields and each native value unambiguously.")
        if any(
            field["type"] != "text" for _, field in mapping if field["field"] in SELECTION[self.obj]
        ):
            raise NeedsInput("Map native identity and selection fields as text.")
        self.rows = []
        self.indexes = {}
        self._request_signatures = None
        for row in rows:
            if not any(v not in ("", None) for v in row):
                continue
            if len(row) > len(header):
                raise NeedsInput("The administrator result contains cells outside its headings.")
            record = {}
            for index, field in mapping:
                name = field["field"]
                if index >= len(row) or row[index] in ("", None):
                    record[name] = ""
                    continue
                try:
                    record[name] = normalized(str(row[index]), field)
                except (NeedsInput, ValueError) as error:
                    if name in SELECTION[self.obj] or name in {
                        "ChildLearningRecordNumber",
                        "TaskOwner",
                        "ActivityNumber",
                        "ActivityAttemptNumber",
                    }:
                        raise NeedsInput(
                            "Resolve the ambiguous identity in the administrator result."
                        ) from error
                    # Keep the record discoverable. A stage depending on the omitted
                    # field will ask for that field without discarding independent rows.
            required_keys = {
                "LearningRecord": ("LearnerNumber", "LearningItemNumber", "LearningRecordNumber"),
                "LearningRecordActivityAttemptV3": ("LearningRecordNumber",),
                "LearningAssignmentProfile": ("AssignmentNumber",),
                "LegacyLearningItem": ("LearningItemNumber", "Title"),
                "NoncatalogLearningItem": ("LearningItemNumber", "Title"),
            }[self.obj]
            if any(not record.get(k) for k in required_keys):
                raise NeedsInput(
                    "A captured record is missing a native identity needed to establish scope."
                )
            if not any(record[k] in values for k, values in self.scope.items()):
                raise NeedsInput("An administrator row falls outside the recorded selection.")
            self.rows.append(record)
        if type(receipt.get("rowCount")) is not int or len(self.rows) != receipt["rowCount"]:
            raise NeedsInput("Reconcile the complete source result count with the captured rows.")

    def covers(self, criteria):
        return any(v in self.scope.get(k, ()) for k, v in criteria.items())

    def request_signatures(self, fields):
        if self._request_signatures is None:
            signatures = defaultdict(set)
            for record in self.rows:
                signatures[record["AssignmentNumber"]].add(tuple(record.get(f) for f in fields))
            self._request_signatures = signatures
        return self._request_signatures

    def find(self, criteria):
        keys = tuple(criteria)
        if not keys or not set(keys) <= self.fields:
            raise NeedsInput("Map the native fields needed to identify the affected records.")
        if keys not in self.indexes:
            index = defaultdict(list)
            for record in self.rows:
                index[tuple(record[k] for k in keys)].append(record)
            self.indexes[keys] = index
        return self.indexes[keys].get(tuple(criteria.values()), [])


def stage_matches(data, bound, state, check_children, population, coverage):
    obj, action = bound["object"], bound["action"]
    expected = bound["expected"]
    criteria = match_fields(bound, bound)
    if obj in {"LegacyLearningItem", "NoncatalogLearningItem"}:
        number = {"LearningItemNumber": expected["LearningItemNumber"]}
        title = {"Title": expected["Title"]}
        if state == "baseline" and not (data.covers(number) and data.covers(title)):
            raise NeedsInput("Include existing items by both number and title before creating one.")
        criteria = number
        matches = data.find(number)
        if state == "baseline" and any(
            r["LearningItemNumber"] != number["LearningItemNumber"] for r in data.find(title)
        ):
            raise NeedsInput("Resolve the existing item with the requested title.")
    else:
        if obj == "LearningRecord" and state == "loaded":
            criteria["LearningRecordNumber"] = need(expected, "LearningRecordNumber")
        if obj == "LearningAssignmentProfile" and action == "ensure-profile":
            criteria = {"name": need(expected, "name")}
        matches = data.find(criteria)
    if not data.covers(criteria):
        raise NeedsInput("The selected administrator data does not cover this stage's identity.")
    if obj == "LearningRecord" and action == "create-or-reuse" and state == "baseline":
        number = expected["LearningRecordNumber"]
        if (
            "LearningRecordNumber" not in bound.get("generatedIdentity", ())
            and not data.covers({"LearningRecordNumber": number})
            and not any(row.get("LearningRecordNumber") == number for row in matches)
        ):
            raise NeedsInput("Include the supplied record number in the batch identity lookup.")
        # HDL performs final native key validation during load. Surface a collision
        # already visible in this batch and avoid treating it as a new assignment.
        if "LearningRecordNumber" in data.fields and any(
            any(r[k] != v for k, v in criteria.items())
            for r in data.find({"LearningRecordNumber": number})
        ):
            raise NeedsInput("The proposed record number identifies a different assignment.")
        invariants = (
            "LearningItemNumber",
            "AssignmentType",
            "AssignmentSubType",
            "AssignmentAttributionNumber",
        )
        if {"AssignmentNumber", *invariants} <= data.fields and set(invariants) <= expected.keys():
            signature = tuple(expected[field] for field in invariants)
            known = data.request_signatures(invariants).get(expected["AssignmentNumber"], set())
            if known - {signature}:
                raise NeedsInput(
                    "The proposed assignment number belongs to an incompatible request."
                )
        if coverage.get("cycleIdentity"):
            matches = [r for r in matches if relevant_cycle(r, expected)]
        if check_children and not matches:
            child = {
                "LearnerNumber": expected["LearnerNumber"],
                "ParentLearningItemNumber": expected["LearningItemNumber"],
            }
            if not data.covers(child) or not {"Status", "AssignmentType"} <= data.fields:
                raise NeedsInput(
                    "Include the learner's existing child offering assignments and statuses."
                )
            for record in data.find(child):
                if not record.get("Status") or not record.get("AssignmentType"):
                    raise NeedsInput("Resolve the child offering status and assignment type.")
                if record["Status"] in {"Active", "Preactive"} and record["AssignmentType"] in {
                    "ORA_REQUIRE_ASSIGNMENT",
                    "ORA_JOIN_ASSIGNMENT",
                }:
                    raise NeedsInput("Reconcile the existing Active or Preactive child offering.")
    if population:
        numbers = [need(row, "LearningRecordNumber") for row in matches]
        if len(set(numbers)) != len(numbers):
            raise NeedsInput("Resolve duplicate native record numbers in the generated cycle.")
        learners = sorted(need(row, "LearnerNumber") for row in matches)
        return [{**criteria, "GeneratedLearners": learners, "GeneratedCount": len(numbers)}]
    if obj == "LearningRecord" and action == "verify" and "GeneratedCount" in expected:
        return [{**r, "GeneratedCount": len(matches)} for r in matches]
    return matches


def batch_observations(
    plan,
    stage_ids,
    observations,
    source,
    *,
    definition,
    receipt,
    state,
    fresh_since,
    now,
    jobs=None,
):
    """Return the updated observations and row-specific issues for one independent wave.

    The host provides the independent Core SourceSnapshot and capture receipt.
    A selection includes all rows matching any listed value (OR across fields).
    No lookup, submission or report-catalog call is made by this adapter.
    """
    if (
        not stage_ids
        or len(set(stage_ids)) != len(stage_ids)
        or set(stage_ids) - plan["steps"].keys()
    ):
        raise NeedsInput("Select distinct known stages from the reviewed plan.")
    data = CapturedRows(source, definition, receipt, plan)
    progress = next_steps(plan, observations)
    results, issues = dict(observations), {}
    for key in stage_ids:
        try:
            stage = plan["steps"][key]
            if data.obj != stage["object"]:
                raise NeedsInput("Select the administrator source for this business object.")
            require_export_chain(plan, stage["depends"], observations)
            binding = need(progress[key], "binding")
            if (state == "readback") != (stage["action"] == "verify"):
                raise NeedsInput(
                    "Use readback for verification steps and the original job for a load."
                )
            children, population = validate_coverage(
                stage, state, definition, receipt, native_collision_check=False
            )
            job = (jobs or {}).get(key)
            validate_observation_time(
                stage, key, observations, state, binding, receipt, fresh_since, now, job
            )
            bound = resolve(stage, progress)
            cycle = generated_cycle(bound, progress)
            if receipt.get("cycle") != cycle or bool(
                receipt.get("cycleSelectionReference")
            ) != bool(cycle):
                raise NeedsInput(
                    "Match the captured renewal cycle to the selected initiative and processing step."
                )
            matches = stage_matches(
                data, bound, state, children, population, definition["coverage"]
            )
            required = set(bound["expected"]) | set(bound["outputs"]) | set(bound.get("before", {}))
            if any(not required <= row.keys() for row in matches):
                raise NeedsInput(
                    "The administrator data lacks fields needed to compare this record."
                )
            values = dict(state=state, binding=binding, complete=True, matches=matches)
            if state == "loaded":
                values.update(
                    terminal="Succeeded", batchTerminal=job["terminal"], request=job["request"]
                )
            results[key] = ExportObservation(values, receipt)
        except NeedsInput as exc:
            issues[key] = str(exc)
            previous = observations.get(key, {})
            if previous.get("state") == "loaded" and previous.get("request"):
                results[key] = {
                    "state": "uncertain",
                    "request": previous["request"],
                    "binding": previous["binding"],
                }
            elif not previous.get("request"):
                results.pop(key, None)
    return results, issues
