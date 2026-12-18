"""Compare an independently qualified administrator export with a plan stage.

The host supplies the pinned report definition and extraction receipt through
its trusted operator channel. A customer's source workbook is never a receipt.
"""

from __future__ import annotations

from datetime import datetime
from hashlib import sha256
from pathlib import Path
import io
import json
import sys

from record_stages import NeedsInput, digest, need, next_steps, resolve

sys.path.insert(0, str(Path(__file__).resolve().parents[6] / "core/data-loader/scripts"))
import processing_limits


class ExportObservation(dict):
    """In-memory result from the reviewed export adapter and its exact bytes."""

    def __init__(self, values, receipt):
        super().__init__(values)
        self.export_id = receipt["exportId"]
        self.export_digest = receipt["sha256"]
        self.observed_at = instant(receipt["observedAt"])
        self._original = digest(values)

    def unchanged(self):
        return digest(self) == self._original


def instant(value):
    try:
        stamp = datetime.fromisoformat(str(value).replace("Z", "+00:00"))
        if stamp.utcoffset() is not None:
            return stamp
    except ValueError:
        pass
    raise NeedsInput("Supply an independently dated observation with its time zone.")


def normalized(value, field):
    kind = field["type"]
    if "valueMap" in field:
        mapping = field["valueMap"]
        if value not in mapping:
            raise NeedsInput("Qualify this code in the deployed report column mapping.")
        mapped = mapping[value]
        if (
            kind in {"record-status", "text"}
            and isinstance(mapped, str)
            and mapped.strip()
            or kind == "boolean"
            and type(mapped) is bool
        ):
            return mapped
        raise NeedsInput("Verify the report column's qualified code translation.")
    if kind == "record-status":
        states = {
            "ORA_ASSN_REC_ACTIVE": "Active",
            "ORA_ASSN_REC_COMPLETE": "Completed",
            "ORA_ASSN_REC_BYPASSCOMPLETE": "Bypass Completed",
            "ORA_ASSN_REC_DELETED": "Deleted",
            "ORA_ASSN_REC_WITHDRAWN": "Withdrawn",
        }
        if value not in states:
            raise NeedsInput("Qualify the reported Learning Record status before proceeding.")
        return states[value]
    if kind in {"hdl-date", "iso-date"}:
        from record_dates import day, hdl_date

        return hdl_date(value) if kind == "hdl-date" else day(value).isoformat()
    if kind == "text":
        return value
    if kind == "boolean" and value.lower() in {"true", "false"}:
        return value.lower() == "true"
    if kind == "count" and value.isascii() and value.isdigit():
        return int(value)
    if kind in {"list", "object"}:
        result = json.loads(value)
        if kind == "object" and isinstance(result, dict):
            return result
        if kind == "list" and isinstance(result, list) and all(isinstance(v, str) for v in result):
            return sorted(result)
    raise NeedsInput("A report column does not match its qualified data type.")


def default_hdl_fields(line):
    """Read the documented escaped delimiter and newline in a default HDL data line."""
    if "\\" not in line:
        return line.split("|")
    cells = []
    field = io.StringIO()
    characters = iter(line)
    for ch in characters:
        if ch == "|":
            cells.append(field.getvalue())
            field = io.StringIO()
        elif ch == "\\":
            escaped = next(characters, None)
            if escaped not in ("|", "n"):
                raise NeedsInput(
                    "Verify the export's escape settings or use a qualified CSV projection."
                )
            field.write("|" if escaped == "|" else "\n")
        else:
            field.write(ch)
    cells.append(field.getvalue())
    return cells


def report_rows(content, definition):
    fmt = definition.get("format", "CSV")
    if fmt == "CSV":
        yield from processing_limits.csv_rows(content, "qualified Learning report.csv")
        return
    if fmt != "HDL" or definition["object"] != "LearningRecord":
        raise NeedsInput("Select the qualified CSV or native LearningRecord report format.")
    limits = processing_limits.current_limits()
    name = "qualified LearningRecord report"
    limits.check("file.maxBytes", len(content), name)
    header_seen = False
    for index, raw in enumerate(io.BytesIO(content), 1):
        limits.check("csv.maxRecordsPerFile", index, name)
        limits.check("csv.maxRecordBytes", len(raw), name)
        line = raw.rstrip(b"\r\n").decode("utf-8-sig" if index == 1 else "utf-8")
        if not line.strip():
            continue
        if not header_seen and "\\" in line:
            raise NeedsInput("Resolve the qualified native LearningRecord header.")
        limits.check("csv.maxFieldsPerRecord", line.count("|") - line.count(r"\|") + 1, name)
        cells = default_hdl_fields(line)
        for cell in cells:
            limits.check("csv.maxFieldBytes", len(cell.encode()), name)
        if cells[:2] != ["MERGE" if header_seen else "METADATA", "LearningRecord"] or len(cells) < 3:
            raise NeedsInput(
                "Expected one LearningRecord report section with its original header and data rows."
            )
        header_seen = True
        yield cells[2:]


def native_selector(definition, stage, bound, state, receipt):
    """Map the installed report parameter to the native identity it actually selects."""
    selector = definition.get("nativeSelection")
    if selector is None:
        return {}
    if not isinstance(selector, dict) or stage["object"] != "LearningRecord":
        raise NeedsInput("Qualify the native report parameter for this Learning Record operation.")
    field = need(selector, "field")
    if field not in {
        "LearningRecordNumber",
        "LearningItemNumber",
        "AssignmentNumber",
    } or not selector.get("mappingReference"):
        raise NeedsInput("Verify which native number the installed report parameter selects.")
    value = need(bound["expected"], field)
    if state == "baseline" and stage["action"] == "create-or-reuse":
        if field != "LearningItemNumber":
            raise NeedsInput(
                "A number-specific report cannot establish all duplicates for a new assignment."
            )
        check = receipt.get("nativeKeyCheck", {})
        if not check.get("reference") or any(
            check.get(k) != bound["values"][k] for k in ("AssignmentNumber", "LearningRecordNumber")
        ):
            raise NeedsInput("Verify both proposed native numbers independently across items.")
    return {field: value}


def relevant_cycle(record, expected):
    """Retain conflicts on identity and unfinished enrollments for review."""
    if record.get("LearningRecordNumber") == expected.get("LearningRecordNumber"):
        return True
    if record.get("Status") not in {"Completed", "Bypass Completed"}:
        return True
    completed = record.get("LearningRecordCompletionDate")
    if not completed:
        return True
    requested = expected.get("LearningRecordCompletionDate")
    from record_dates import day

    try:
        saved_day = day(str(completed).replace("T", " ").split()[0])
        return bool(requested and saved_day == day(str(requested).replace("T", " ").split()[0]))
    except (NeedsInput, IndexError):
        return True


def require_export_chain(plan, stage_ids, observations):
    """A planner simulation is useful for review. An executable handoff needs original evidence."""
    pending = list(stage_ids)
    checked = set()
    while pending:
        key = pending.pop()
        if key in checked:
            continue
        observation = observations.get(key)
        if not isinstance(observation, ExportObservation) or not observation.unchanged():
            raise NeedsInput("Obtain a qualified observation for this stage and each prerequisite.")
        checked.add(key)
        pending.extend(plan["steps"][key]["depends"])


def job_row_outcome(job, binding):
    if job.get("terminal") == "Succeeded":
        return "Loaded" if job.get("binding") == binding else None
    if job.get("terminal") not in {"Completed with errors", "Failed"} or not job.get("dataSetId"):
        return None
    # The host correlates Core's complete, object-specific outcome details with
    # the approved batch crosswalk. Aggregate counts cannot identify a learner.
    submitted, outcomes = job.get("submittedBindings"), job.get("rowOutcomes")
    if not isinstance(submitted, (list, tuple)) or not isinstance(outcomes, dict):
        return None
    if (
        len(submitted) != len(set(submitted))
        or set(submitted) != set(outcomes)
        or binding not in outcomes
        or any(v not in {"Loaded", "Failed"} for v in outcomes.values())
    ):
        return None
    counts = [sum(v == label for v in outcomes.values()) for label in ("Loaded", "Failed")]
    if (
        all(type(job.get(k)) is int for k in ("loadedCount", "failedCount"))
        and counts == [job["loadedCount"], job["failedCount"]]
        and counts[1] > 0
        and (job["terminal"] == "Completed with errors" or outcomes[binding] == "Failed")
    ):
        return outcomes[binding]
    return None


def validate_coverage(stage, state, definition, receipt, *, native_collision_check=True):
    coverage = {"nativeIdentity", "positiveControl", "effectiveDateScope", "principalVisibility"}
    if state == "baseline" and stage["action"] in {"create-or-reuse", "ensure-profile"}:
        coverage.add("duplicates")
    if stage["object"] == "LearningRecord":
        coverage.add("assignmentAndItemScope")
        if native_collision_check and state == "baseline" and stage["action"] == "create-or-reuse":
            coverage.add("nativeKeyCollisions")
    if stage["object"] in {"LegacyLearningItem", "NoncatalogLearningItem"}:
        coverage.add("numberAndTitle")
    if stage.get("expected", {}).get("Status") == "Deleted":
        coverage.add("deletedControl")
    check_children = (
        stage["action"] == "create-or-reuse"
        and stage["values"].get("LearningItemType") == "ORA_COURSE"
        and stage["expected"].get("Status") == "Active"
    )
    if state == "baseline" and check_children:
        coverage.add("activeAndPreactiveChildren")
    if stage["object"] == "LearningRecord" and stage["action"] == "update":
        coverage.add("renewalState")
    if "GeneratedCount" in stage["expected"]:
        coverage.add("generatedCycles")
    population = "GeneratedLearners" in stage["expected"]
    if population:
        coverage.add("completeGeneratedPopulation")
        if (
            state != "readback"
            or not isinstance(receipt.get("cycleSelectionReference"), str)
            or not receipt["cycleSelectionReference"].strip()
        ):
            raise NeedsInput("Identify the full set of generated assignments for the approved cycle.")
    if (
        "ParentLearningItemNumber" in stage["expected"]
        or "ChildLearningRecordNumber" in stage["expected"]
    ):
        coverage.add("parentChildLinks")
    qualified = definition.get("coverage", {})
    if not isinstance(qualified, dict) or any(
        not isinstance(qualified.get(k), str) or not qualified[k].strip() for k in coverage
    ):
        raise NeedsInput("The selected source lacks coverage for this operation.")
    return check_children, population


def validate_observation_time(stage, stage_id, observations, state, binding, receipt, fresh_since, now, job):
    observed = instant(need(receipt, "observedAt"))
    if not instant(fresh_since) <= observed <= instant(now):
        raise NeedsInput("Obtain current evidence within the verification window.")
    if any(observed < observations[key].observed_at for key in stage["depends"]):
        raise NeedsInput("Check the saved result after its prerequisite was verified.")
    previous = observations.get(stage_id, {})
    if stage["action"] != "verify" and previous.get("state") in {
        "submitted",
        "uncertain",
        "running",
        "failed",
        "loaded",
    }:
        if (
            not job
            or not previous.get("request")
            or previous["request"] != job.get("request")
            or observed < instant(need(job, "finishedAt"))
        ):
            raise NeedsInput("Reconcile the original request before replacing this stage's evidence.")
        if state != "loaded" and (
            state != "baseline" or job_row_outcome(job, previous.get("binding")) != "Failed"
        ):
            raise NeedsInput(
                "Follow the original request. Only a confirmed failed row can enter retry preparation."
            )
    if state == "loaded":
        if (
            not job
            or job_row_outcome(job, binding) != "Loaded"
            or not job.get("request")
            or observed < instant(need(job, "finishedAt"))
        ):
            raise NeedsInput("Obtain the original successful receipt and a newer independent observation.")
    elif state not in {"baseline", "readback"}:
        raise NeedsInput("Choose baseline, readback or loaded.")


def match_fields(stage, bound):
    criteria = {
        k: bound["expected"][k]
        for k in (
            "LearnerNumber",
            "LearningItemNumber",
            "ActivityNumber",
            "ActivityAttemptNumber",
            "TaskOwner",
        )
        if k in bound["expected"]
    }
    if stage["action"] == "update" or stage["object"] == "LearningRecordActivityAttemptV3":
        criteria["LearningRecordNumber"] = need(bound["values"], "LearningRecordNumber")
    if stage["action"] == "verify" and stage["object"] == "LearningRecord":
        criteria.update(
            {
                key: bound["expected"][key]
                for key in ("AssignmentNumber", "LearningRecordNumber", "ChildLearningRecordNumber")
                if key in bound["expected"]
            }
        )
    if stage["object"] == "LearningAssignmentProfile":
        criteria = {
            k: bound["expected"][k]
            for k in ("AssignmentNumber", "item", "name")
            if k in bound["expected"]
        }
    return criteria


def export_observation(
    plan, stage_id, observations, content, *, definition, receipt, state, fresh_since, now, job=None
):
    """Accept one complete, narrowly parameterized report result including zero rows."""
    if not isinstance(content, bytes):
        raise NeedsInput("Use the original captured report export.")
    stage = plan["steps"][stage_id]
    require_export_chain(plan, stage["depends"], observations)
    progress = next_steps(plan, observations)
    binding = need(progress[stage_id], "binding")
    if not plan["scope"].get("principal"):
        raise NeedsInput("Bind this run to the exporting principal.")
    identities = dict(
        target=plan["target"],
        principal=plan["scope"]["principal"],
        businessDate=plan["scope"]["businessDate"],
        stageBinding=binding,
    )
    if any(receipt.get(k) != v for k, v in identities.items()):
        raise NeedsInput("The export is for another target, principal, date or stage.")
    if (
        need(definition, "reportRevision") != receipt.get("reportRevision")
        or need(definition, "catalogPath") != receipt.get("catalogPath")
        or receipt.get("sha256") != sha256(content).hexdigest()
        or receipt.get("exportStatus") != "Complete"
        or not receipt.get("exportId")
    ):
        raise NeedsInput("Verify the report revision, export receipt, completeness and original bytes.")
    scope = {k: identities[k] for k in ("target", "principal")}
    if (
        definition.get("object") != stage["object"]
        or not definition.get("qualificationReference")
        or definition.get("qualifiedFor") != scope
    ):
        raise NeedsInput("The target report definition has no qualification for this object.")
    check_children, population = validate_coverage(stage, state, definition, receipt)
    qualified = definition["coverage"]
    validate_observation_time(stage, stage_id, observations, state, binding, receipt, fresh_since, now, job)
    bound = resolve(stage, progress)
    parameters = need(receipt, "parameters")
    # Even a zero-result report must select the complete intended business scope.
    criteria = match_fields(stage, bound)
    query = dict(criteria)
    if stage["object"] == "LearningRecord" and stage["action"] == "create-or-reuse":
        for key in ("LearningRecordNumber", "AssignmentNumber"):
            query[key] = need(bound["values"], key)
        if state == "baseline":
            count = receipt.get("conflictingNativeKeyCount")
            if type(count) is not int or count != 0:
                raise NeedsInput(
                    "Reconcile existing record numbers and incompatible assignment numbers."
                )
    if stage["object"] in {"LegacyLearningItem", "NoncatalogLearningItem"}:
        query["Title"] = need(bound["values"], "Title")
    selector = native_selector(definition, stage, bound, state, receipt)
    if selector:
        query = {need(definition["nativeSelection"], "parameter"): next(iter(selector.values()))}
        if state == "loaded" and "LearningRecordNumber" in bound["expected"]:
            criteria["LearningRecordNumber"] = bound["expected"]["LearningRecordNumber"]
    if not query or any(parameters.get(k) != v for k, v in query.items()):
        raise NeedsInput("The extraction parameters do not cover the intended identity.")
    if set(parameters) != set(need(definition, "parameterNames")):
        raise NeedsInput("Resolve the complete report parameters, including any additional filters.")
    for name in set(parameters) - set(query):
        if (
            name not in definition.get("fixedParameters", {})
            or parameters[name] != definition["fixedParameters"][name]
        ):
            raise NeedsInput("An extra report filter could hide an existing record.")
    columns = need(definition, "columns")
    rows = report_rows(content, definition)
    header = next(rows, ())
    physical = {name: field.get("sourceColumn", name) for name, field in columns.items()}
    if not header or len(header) != len(set(header)) or set(physical.values()) - set(header):
        raise NeedsInput("The export is missing its qualified, uniquely named columns.")
    field_names = [field["field"] for field in columns.values()]
    if len(field_names) != len(set(field_names)):
        raise NeedsInput("Map each comparison field to one report column.")
    required = (
        set(bound["expected"])
        | set(bound["outputs"])
        | set(bound.get("before", {}))
        | set(criteria)
        | set(selector)
    )
    if population:
        required.difference_update({"GeneratedLearners", "GeneratedCount"})
        required.update({"LearnerNumber", "LearningRecordNumber"})
    if not required <= {field["field"] for field in columns.values()}:
        raise NeedsInput("The report omits fields needed to verify this operation.")
    matches = []
    exported_count = 0
    identity = set(criteria) | set(selector)
    if selector and "LearningRecordNumber" in bound["expected"]:
        identity.add("LearningRecordNumber")
    request_fields = set()
    if (
        selector
        and state == "baseline"
        and stage["action"] == "create-or-reuse"
        and stage["object"] == "LearningRecord"
    ):
        request_fields = {
            "LearningItemNumber",
            "AssignmentType",
            "AssignmentSubType",
            "AssignmentAttributionNumber",
        } & set(bound["expected"])
        identity.update({"AssignmentNumber"} | request_fields)
    for row in rows:
        if not row or all(value == "" for value in row):
            continue
        if len(row) != len(header):
            raise NeedsInput("An exported row has a different shape from the report header.")
        data = dict(zip(header, row))
        exported_count += 1
        returned = {
            col["field"]: normalized(data[physical[name]], col)
            for name, col in columns.items()
            if col["field"] in identity
        }
        if any(returned.get(k) != v for k, v in selector.items()):
            raise NeedsInput(
                "The export contains a row outside the installed report's selected number."
            )
        if (
            request_fields
            and returned["AssignmentNumber"] == bound["expected"]["AssignmentNumber"]
            and any(returned[k] != bound["expected"][k] for k in request_fields)
        ):
            raise NeedsInput("This assignment number already belongs to an incompatible assignment.")
        if any(returned.get(k) != v for k, v in criteria.items()):
            same_number = returned.get("LearningRecordNumber") and returned[
                "LearningRecordNumber"
            ] == bound["expected"].get("LearningRecordNumber")
            if selector and not same_number:
                continue
            raise NeedsInput("The report returned a record outside its qualified scope.")
        record = {col["field"]: normalized(data[physical[name]], col) for name, col in columns.items()}
        matches.append(record)
    if type(receipt.get("rowCount")) is not int or receipt["rowCount"] != exported_count:
        raise NeedsInput("Reconcile the report total with all exported rows.")
    if population:
        learners = [need(record, "LearnerNumber") for record in matches]
        numbers = [need(record, "LearningRecordNumber") for record in matches]
        if not all(isinstance(value, str) and value.strip() for value in [*numbers, *learners]) or len(
            set(numbers)
        ) != len(numbers):
            raise NeedsInput(
                "Resolve the native learner and unique assignment record in each generated row."
            )
        matches = [{**criteria, "GeneratedLearners": sorted(learners), "GeneratedCount": len(numbers)}]
    if (
        stage["object"] == "LearningRecord"
        and stage["action"] == "create-or-reuse"
        and isinstance(qualified.get("cycleIdentity"), str)
        and qualified["cycleIdentity"].strip()
    ):
        matches = [record for record in matches if relevant_cycle(record, bound["expected"])]
    if check_children and state == "baseline" and not matches:
        count = receipt.get("activeOrPreactiveChildCount")
        if type(count) is not int or count != 0:
            raise NeedsInput(
                "Reconcile Active or Preactive child enrollments before creating the course assignment."
            )
    observation = dict(state=state, binding=binding, complete=True, matches=matches)
    if job and state == "loaded":
        observation.update(terminal="Succeeded", batchTerminal=job["terminal"], request=job["request"])
    return ExportObservation(observation, receipt)
