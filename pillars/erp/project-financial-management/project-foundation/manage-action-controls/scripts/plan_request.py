#!/usr/bin/env python3
"""Offline Action Controls planning, native preparation and readback; never submits."""

import argparse
from contextlib import ExitStack, contextmanager
import csv
from datetime import date, datetime
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import sys
import xml.etree.ElementTree as ET
import zipfile
from urllib.parse import urlsplit


PROFILE = json.loads((Path(__file__).resolve().parents[1] / "references/native-contract.json").read_text())
DELIVERED_ACTIONS = [{"code": row["code"], "description": row["description"]} for row in PROFILE["actions"]]


OPERATIONS = {"add_restriction", "set_to_date", "change_from_date"}
ROW_FIELDS = {"source_application", "action", "from_date", "to_date", "original_from_date"}
OVERLAP_MESSAGE = (
    "The selected action is already associated with the source for an overlapping "
    "date range. Select another action or change the date range"
)


class Finding(Exception):
    def __init__(self, code, message, fields, owner="implementation"):
        self.issue = dict(code=code, message=message, fields=fields, owner=owner)


def iso_day(value, field, *, optional=False):
    if optional and (value is None or value == ""):
        return None
    if not isinstance(value, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
        raise Finding("MAC.INVALID_DATE", "Supply an explicit calendar date as YYYY-MM-DD.", [field], "business")
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise Finding("MAC.INVALID_DATE", "The supplied calendar date does not exist.", [field], "business") from exc


def identity(row):
    return row["source_application"], row["action"], row["from_date"]


def interval_intersects(left, right):
    return left["from_date"] <= (right["to_date"] or date.max) and right["from_date"] <= (left["to_date"] or date.max)


def reference(value, items, label, field):
    if not isinstance(value, str) or not value.strip():
        raise Finding("MAC.MISSING_INPUT", "Supply the intended " + field.replace("_", " ") + ".", [field], "business")
    matches = [item for item in items if item["code"] == value]
    if not matches:
        matches = [item for item in items if item[label] == value]
    by_code = {}
    for item in matches:
        code = item["code"]
        if code in by_code and by_code[code] != item:
            raise Finding("MAC.LOOKUP_INCOMPLETE", "Reference observations contradict one another.", [field])
        by_code[code] = item
    if not by_code:
        raise Finding("MAC.REFERENCE_NOT_FOUND", "No exact reference matches in the supplied complete scope.", [field])
    if len(by_code) != 1:
        raise Finding("MAC.REFERENCE_AMBIGUOUS", "The label matches multiple distinct references; select the intended code.", [field], "business")
    item = next(iter(by_code.values()))
    if len(item["code"]) > 30:
        raise Finding("MAC.LOOKUP_INCOMPLETE", "The reference code exceeds the task contract.", [field])
    return item


def checked_snapshot(snapshot, environment):
    if not isinstance(snapshot, dict) or snapshot.get("environment") != environment:
        raise Finding("MAC.LOOKUP_INCOMPLETE", "Snapshot target does not match the request environment.", ["environment"])
    if snapshot.get("complete") is not True:
        raise Finding("MAC.LOOKUP_INCOMPLETE", "Complete reference and rule observations are required.", ["snapshot"])
    try:
        if not isinstance(snapshot.get("captured_at"), str):
            raise ValueError("capture time required")
        stamp = datetime.fromisoformat(snapshot["captured_at"].replace("Z", "+00:00"))
        if stamp.utcoffset() is None:
            raise ValueError("timezone required")
        for key, label in (("source_applications", "meaning"),):
            if not isinstance(snapshot[key], list):
                raise ValueError("collection required")
            seen = {}
            for item in snapshot[key]:
                if not isinstance(item, dict) or any(not isinstance(item.get(k), str) or not item[k].strip() for k in ("code", label)):
                    raise ValueError("reference fields required")
                if item["code"] in seen and seen[item["code"]] != item:
                    raise ValueError("contradictory reference identity")
                seen[item["code"]] = item
        if "actions" in snapshot:
            allowed = {item["code"]: item["description"] for item in DELIVERED_ACTIONS}
            if not isinstance(snapshot["actions"], list) or any(not isinstance(item, dict) or allowed.get(item.get("code")) != item.get("description") for item in snapshot["actions"]):
                raise ValueError("unrecognized delivered action profile")
        if not isinstance(snapshot["rules"], list):
            raise ValueError("rules collection required")
        rules = []
        seen_keys = set()
        for item in snapshot["rules"]:
            if not isinstance(item, dict) or any(not isinstance(item.get(k), str) or not item[k] for k in ("source_application", "action")) or "to_date" not in item:
                raise ValueError("complete saved rule required")
            # Missing saved To Date is unknown, not a known open-ended interval.
            row = {k: item[k] for k in ("source_application", "action")}
            row["from_date"] = iso_day(item["from_date"], "snapshot.from_date")
            row["to_date"] = iso_day(item["to_date"], "snapshot.to_date", optional=True)
            if row["to_date"] is not None and row["from_date"] > row["to_date"]:
                raise ValueError("contradictory saved interval")
            if identity(row) in seen_keys:
                raise ValueError("duplicate saved identity")
            seen_keys.add(identity(row))
            rules.append(row)
        return rules
    except (KeyError, TypeError, ValueError, Finding) as exc:
        raise Finding("MAC.LOOKUP_INCOMPLETE", "Snapshot fields, identities, dates or completeness are inconsistent.", ["snapshot"]) from exc


def plan_request(request, snapshot):
    """Validate supplied observations only; authority/freshness remain host checks."""
    result = dict(task_code="PJF_MANAGE_ACTION_CONTROLS", status="BLOCKED", rows=[], errors=[],
                  payload_prepared=False, execution_status="NOT_SUBMITTED", runtime_readiness="NOT_ASSESSED")
    if not isinstance(request, dict):
        result["errors"].append(dict(code="MAC.MISSING_INPUT", message="Supply a business request object.", fields=["request"], owner="business"))
        return result
    result["environment"] = request.get("environment")
    if set(request) - {"environment", "operation", "records"}:
        result["errors"].append(dict(code="MAC.EXECUTION_UNSUPPORTED", message="The request contains fields outside this task's scope.", fields=sorted(set(request) - {"environment", "operation", "records"}), owner="implementation"))
    if not isinstance(request.get("environment"), str) or not request["environment"].strip():
        result["errors"].append(dict(code="MAC.MISSING_INPUT", message="Select the target environment.", fields=["environment"], owner="business"))
    if not isinstance(request.get("operation"), str) or request["operation"] not in OPERATIONS:
        result["errors"].append(dict(code="MAC.EXECUTION_UNSUPPORTED", message="This operation is outside the supported action-control surface.", fields=["operation"], owner="implementation"))
    records = request.get("records")
    if not isinstance(records, list) or not records:
        result["errors"].append(dict(code="MAC.MISSING_INPUT", message="Supply at least one restriction.", fields=["records"], owner="business"))
    if result["errors"]:
        return result
    syntax_failed = set()
    for index, item in enumerate(records, 1):
        if not isinstance(item, dict):
            syntax_failed.add(index)
            result["errors"].append(dict(code="MAC.MISSING_INPUT", message="Supply a restriction object.", fields=["records"], owner="business", affected_rows=[index]))
            continue
        # Syntactic checks are independent of reference/baseline availability.
        if set(item) - ROW_FIELDS:
            syntax_failed.add(index)
            result["errors"].append(dict(code="MAC.EXECUTION_UNSUPPORTED", message="The restriction contains fields outside the supported surface.", fields=sorted(set(item) - ROW_FIELDS), owner="implementation", affected_rows=[index]))
        for field in ("source_application", "action", "from_date", "to_date", "original_from_date"):
            try:
                if field in ("source_application", "action"):
                    if not isinstance(item.get(field), str) or not item[field].strip():
                        raise Finding("MAC.MISSING_INPUT", "Supply the intended " + field.replace("_", " ") + ".", [field], "business")
                elif field == "from_date" or field == "original_from_date" and request["operation"] == "change_from_date":
                    iso_day(item.get(field), field)
                elif field == "to_date" and field in item:
                    iso_day(item[field], field, optional=True)
            except Finding as exc:
                syntax_failed.add(index)
                result["errors"].append(dict(exc.issue, affected_rows=[index]))
    try:
        rules = checked_snapshot(snapshot, request["environment"])
    except Finding as exc:
        result["errors"].append(dict(exc.issue, affected_rows=list(range(1, len(records) + 1)),
                                     dependent_checks="Not assessed: reference resolution, identity and overlap"))
        return result
    proposed = []
    requested_keys = {}
    for index, item in enumerate(records, 1):
        if index in syntax_failed:
            result["rows"].append(dict(row=index, status="BLOCKED"))
            continue
        try:
            source = reference(item.get("source_application"), snapshot["source_applications"], "meaning", "source_application")
            action = reference(item.get("action"), DELIVERED_ACTIONS, "description", "action")
            row = dict(source_application=source["code"], action=action["code"],
                       from_date=iso_day(item.get("from_date"), "from_date"))
            key = identity(row)
            if key in requested_keys:
                raise Finding("MAC.DUPLICATE_REQUEST", "The same source, action and From Date appears more than once.", ["source_application", "action", "from_date"], "business")
            requested_keys[key] = index
            saved = next((r for r in rules if identity(r) == key), None)
            operation = request["operation"]
            if operation == "change_from_date":
                original = iso_day(item.get("original_from_date"), "original_from_date")
                saved_original = next((r for r in rules if identity(r) == (row["source_application"], row["action"], original)), None)
                if saved_original is None:
                    raise Finding("MAC.REFERENCE_NOT_FOUND", "The original restriction is not present in the supplied complete scope.", ["original_from_date"])
                if original == row["from_date"]:
                    raise Finding("MAC.MISSING_INPUT", "Supply the intended additional From Date.", ["from_date"], "business")
                if saved is not None:
                    raise Finding("MAC.IDENTITY_CONFLICT", "The additional period already has a saved identity.", ["from_date"])
                carry = saved_original
            else:
                if "original_from_date" in item:
                    raise Finding("MAC.EXECUTION_UNSUPPORTED", "Original From Date belongs only to change_from_date intent.", ["original_from_date"])
                carry = saved
            if operation == "set_to_date" and saved is None:
                raise Finding("MAC.REFERENCE_NOT_FOUND", "The restriction to change is not present in the supplied complete scope.", ["source_application", "action", "from_date"])
            row["to_date"] = iso_day(item["to_date"], "to_date", optional=True) if "to_date" in item else (carry["to_date"] if carry else None)
            if row["to_date"] is not None and row["from_date"] > row["to_date"]:
                raise Finding("MAC.DATE_ORDER", "You must enter a from date that's on or before the to date.", ["from_date", "to_date"], "business")
            if saved is not None and operation == "add_restriction" and saved["to_date"] != row["to_date"]:
                raise Finding("MAC.IDENTITY_CONFLICT", "The identity exists with another To Date; specify the intended To Date change.", ["to_date"], "business")
            outcome = "ALREADY_MATCHES" if saved == row else ("PROPOSED_TO_DATE_CHANGE" if operation == "set_to_date" else "PROPOSED_CREATE")
            # Check against the unchanged baseline as well as every proposed row.
            # Do not assume another row will commit first to make this row valid.
            peers = [r for r in rules if identity(r) != key] + [r for _, r in proposed]
            if any(r["source_application"] == row["source_application"] and r["action"] == row["action"] and interval_intersects(row, r) for r in peers):
                raise Finding("MAC.OVERLAP", OVERLAP_MESSAGE, ["source_application", "action", "from_date", "to_date"], "business")
            proposed.append((index, row))
            display = {k: (v.isoformat() if isinstance(v, date) else v) for k, v in row.items()}
            notes = []
            if source.get("enabled") is False or source.get("enabled") == "N":
                notes.append("Source Application is disabled; no active-only membership rule is inferred.")
            result["rows"].append(dict(row=index, status=outcome, proposed_values=display,
                to_date_effect=("clear" if "to_date" in item and item["to_date"] in (None, "") else "set" if "to_date" in item else "carry_saved" if carry else "open_new"),
                preserve_original_rule=operation == "change_from_date",
                source_status={k: source[k] for k in ("enabled", "start_date", "end_date") if k in source},
                action_identity_validation="deferred_to_native_fsm", warnings=notes))
        except Finding as exc:
            result["errors"].append(dict(exc.issue, affected_rows=[index]))
            result["rows"].append(dict(row=index, status="BLOCKED"))
    if not result["errors"]:
        result["status"] = "BUSINESS_RULES_PASSED"
    else:
        # Nothing in a partially valid proposal is eligible for native handoff.
        result["dependent_checks"] = "Not assessed: native schema, serialization, Task Hook and execution"
    return result


def digest(blob):
    return hashlib.sha256(blob).hexdigest()


def native_day(value, field):
    if value == "" and field == "EndDateActive":
        return None
    if not re.fullmatch(r"\d{4}/\d{2}/\d{2}", value):
        raise Finding("MAC.NATIVE_SCHEMA_MISMATCH", "Native dates must retain the documented YYYY/MM/DD representation.", [field])
    return iso_day(value.replace("/", "-"), field)


def inspect_package(blob, environment):
    """Inspect only this task's original native contract; performs no acquisition."""
    try:
        with zipfile.ZipFile(io.BytesIO(blob)) as archive:
            members = archive.infolist()
            expected = {PROFILE["csv_file"], PROFILE["metadata_file"]}
            if len(members) != 2 or {item.filename for item in members} != expected:
                raise ValueError("native members")
            if any(item.file_size > 10 * 1024 * 1024 or item.flag_bits & 1 or item.external_attr >> 16 & 0o170000 == 0o120000 for item in members):
                raise ValueError("unsafe member")
            raw = {item.filename: archive.read(item) for item in members}
        metadata = raw[PROFILE["metadata_file"]]
        if b"<!DOCTYPE" in metadata.upper() or b"<!ENTITY" in metadata.upper():
            raise ValueError("external XML declaration")
        root = ET.fromstring(metadata)
        process = root.find("MigrationProcessCSVMetadataVORow")
        if process is None or len(root.findall("MigrationProcessCSVMetadataVORow")) != 1 or len(process.findall("ProcessStatus")) != 1:
            raise ValueError("native process")
        for name, value in {"ObjectShortName": PROFILE["task_code"], "ObjectType": "TASK", "CreatedByFlow": "TASK_CSV_SERVICE", "ProcessType": "EXPORT", "ProcessStatus": "COMPLETED"}.items():
            if process.findtext(name) != value:
                raise ValueError("task/process context")
        if process.findtext("ProcessEnv", "").casefold() != environment.casefold():
            raise ValueError("target context")
        release = process.findtext("ProcessRelease", "")
        if not re.fullmatch(r"11\.13\.\d{2}\.\d{2}\.0", release):
            raise ValueError("release identity")
        objects = process.findall(".//MigrationProcessBusinessObjectCSVMetadataVORow")
        if len(objects) != 1 or objects[0].findtext("BusinessObjectShortName") != "PJF_CONTROL_ACTION_RULES" or objects[0].findtext("XmlNodePath") != PROFILE["xml_node_path"]:
            raise ValueError("native row ownership")
        attrs = objects[0].findtext("XmlAttributeList", "").split(",")
        types = objects[0].findtext("XmlAttributeTypeList", "").split(",")
        if len(attrs) != len(set(attrs)) or len(attrs) != len(types):
            raise ValueError("attribute inventory")
        expected_types = {column: "date" if column in PROFILE["date_columns"] else "string" for column in PROFILE["header"]}
        if dict(zip(attrs, types)) != expected_types:
            raise ValueError("native type contract")
        migrations = process.findall(".//MigrationProcessMigrationObjectCSVMetadataVORow")
        if {row.findtext("BusinessObjectShortName") for row in migrations} != {"PJF_CONTROL_ACTION", "PJF_CONTROL_ACTION_RULES"} or any(row.findtext("MigrateFlag") != "Y" or row.findtext("IncludeExternalDataFlag") != "Y" for row in migrations):
            raise ValueError("migration ownership")
        csv_raw = raw[PROFILE["csv_file"]]
        table = list(csv.reader(io.StringIO(csv_raw.decode("utf-8-sig"), newline=""), strict=True))
        if not table or table[0] != PROFILE["header"] or any(len(row) != len(table[0]) for row in table[1:]):
            raise ValueError("physical native header/row shape")
        rows = [dict(zip(table[0], row)) for row in table[1:] if any(row)]
        rules = []
        for row in rows:
            if not row["PmProductCode"] or not row["Action"]:
                raise ValueError("native rule identity")
            start, end = native_day(row["StartDateActive"], "StartDateActive"), native_day(row["EndDateActive"], "EndDateActive")
            for field in ("StartDate", "EndDate"):
                if row[field]:
                    native_day(row[field], field)
            if row["Action"] in {item["code"] for item in DELIVERED_ACTIONS} and row["FieldValueAllowedFlag"] not in ("", "N"):
                raise ValueError("delivered field-value profile changed")
            if end is not None and start > end:
                raise ValueError("native interval")
            rules.append(dict(source_application=row["PmProductCode"], action=row["Action"], from_date=start.isoformat(), to_date=end.isoformat() if end else None))
        keys = [(row["source_application"], row["action"], row["from_date"]) for row in rules]
        if len(keys) != len(set(keys)):
            raise ValueError("duplicate native identity")
        return dict(raw=raw, rows=rows, rules=rules, release=release, process_status=process.findtext("ProcessStatus"), sha256=digest(blob), bom=csv_raw.startswith(b"\xef\xbb\xbf"), newline="\r\n" if b"\r\n" in csv_raw else "\n")
    except (Finding, ValueError, KeyError, TypeError, AttributeError, ET.ParseError, zipfile.BadZipFile, UnicodeError, csv.Error) as exc:
        raise Finding("MAC.NATIVE_SCHEMA_MISMATCH", "Native task, target, release, members, headers, types or values do not match the supported profile.", ["native_package"]) from exc


def rule_key(row):
    return row["source_application"], row["action"], row["from_date"]


def validate_acquisition_evidence(snapshot, environment, baseline):
    """Validate the owner-read evidence required by this task before preparation."""
    export = snapshot.get("baseline_export")
    if not isinstance(export, dict):
        raise Finding("MAC.LOOKUP_INCOMPLETE", "Retain the baseline's data-export result evidence.", ["snapshot.baseline_export"])
    process_id = export.get("process_id")
    process_response = export.get("process_response")
    results = export.get("result_items")
    if (export.get("environment") != environment or export.get("task_code") != PROFILE["task_code"]
            or export.get("export_kind") != "data"
            or not isinstance(process_id, str) or not re.fullmatch(r"[1-9][0-9]*", process_id)
            or export.get("archive_sha256") != baseline["sha256"]
            or not isinstance(process_response, dict)
            or str(process_response.get("ProcessId")) != process_id
            or process_response.get("TaskCode") not in (None, PROFILE["task_code"])
            or process_response.get("ProcessCompletedFlag") is not True
            or not isinstance(results, list) or export.get("result_has_more") is not False
            or baseline["process_status"] != "COMPLETED"
            or any(not isinstance(row, dict) or row.get("StatusCode") not in
                   {"COMPLETED", "COMPLETED_WARNINGS"} for row in results)):
        raise Finding("MAC.LOOKUP_INCOMPLETE", "The baseline requires a completed data-export process, a complete result collection and successful native metadata bound to this task, target, process and ZIP. Every returned result must explicitly succeed.", ["snapshot.baseline_export"])

    evidence = snapshot.get("framework_evidence")
    if not isinstance(evidence, dict):
        raise Finding("MAC.LOOKUP_INCOMPLETE", "Retain the context-root discovery and GET header evidence.", ["snapshot.framework_evidence"])
    base_url = evidence.get("fusion_base_url", "")
    base = urlsplit(base_url)
    context_root = base_url.rstrip("/") + "/fscmRestApi/resources"
    metadata = evidence.get("context_response", {})
    items = metadata.get("items", []) if isinstance(metadata, dict) else []
    versions = [row for row in items if isinstance(row, dict) and row.get("version") == "11.13.18.05"]
    extension = versions[0].get("adf:extension", {}) if len(versions) == 1 else {}
    allowed = extension.get("allowedFrameworkVersions", []) if isinstance(extension, dict) else []
    observed = datetime.fromisoformat(evidence.get("observed_at", "").replace("Z", "+00:00"))
    if (base.scheme != "https" or not base.hostname or base.username or base.password
            or base.path not in ("", "/") or base.query or base.fragment
            or evidence.get("environment") != environment
            or evidence.get("context_root") != context_root
            or not isinstance(allowed, list) or "9" not in allowed
            or evidence.get("selected_version") != "9" or observed.utcoffset() is None):
        raise Finding("MAC.LOOKUP_INCOMPLETE", "Verify compatible framework version 9 at the selected target's FSCM context root.", ["snapshot.framework_evidence"])

    root = "/fscmRestApi/resources/11.13.18.05"
    source = root + "/standardLookups/PJF_PM_PRODUCT_CODE"
    process = root + "/setupTaskCSVExports/" + PROFILE["task_code"] + "/child/SetupTaskCSVExportProcess/" + process_id
    result = process + "/child/SetupTaskCSVExportProcessResult"
    required = {source, source + "/child/lookupCodes", process, result,
                result + "/" + process_id + "/enclosure/FileContent"}
    requests = evidence.get("requests")
    if not isinstance(requests, list) or any(
        not isinstance(row, dict) or row.get("framework_version") != "9"
        or not isinstance(row.get("resource_path"), str)
        or not row["resource_path"].startswith("/") or row["resource_path"].startswith("//")
        for row in requests
    ):
        raise Finding("MAC.LOOKUP_INCOMPLETE", "Retain the selected framework header for every task GET.", ["snapshot.framework_evidence.requests"])
    recorded = {urlsplit(row["resource_path"]).path for row in requests}
    if not required.issubset(recorded):
        raise Finding("MAC.LOOKUP_INCOMPLETE", "Retain the parent, complete source pages, export process, result and baseline download GET evidence.", ["snapshot.framework_evidence.requests"])
    return "result_status" if results else "completed_process_and_native_metadata"


def prepare_package(template_blob, baseline_blob, request, snapshot):
    """Prepare an original FSM input; approval and submission belong to Data Loader."""
    report = dict(task_code=PROFILE["task_code"], environment=request.get("environment") if isinstance(request, dict) else None, status="BLOCKED", errors=[], payload_prepared=False, execution_status="NOT_SUBMITTED")
    try:
        if not isinstance(request, dict):
            raise Finding("MAC.MISSING_INPUT", "Supply a business request object.", ["request"], "business")
        environment = request.get("environment")
        if not isinstance(environment, str) or not environment:
            raise Finding("MAC.MISSING_INPUT", "Select the target environment.", ["environment"], "business")
        template, baseline = (inspect_package(blob, environment) for blob in (template_blob, baseline_blob))
        if template["rows"] or template["release"] != baseline["release"]:
            raise Finding("MAC.NATIVE_SCHEMA_MISMATCH", "Use an empty current template and complete baseline from the same target release.", ["template", "baseline"])
        if snapshot.get("native_template_sha256") != digest(template_blob) or snapshot.get("native_baseline_sha256") != digest(baseline_blob):
            raise Finding("MAC.LOOKUP_INCOMPLETE", "Snapshot evidence is not bound to these exact native originals.", ["snapshot"])
        completion_source = validate_acquisition_evidence(snapshot, environment, baseline)
        if sorted(snapshot.get("rules", []), key=rule_key) != sorted(baseline["rules"], key=rule_key):
            raise Finding("MAC.LOOKUP_INCOMPLETE", "The business snapshot does not match the complete native baseline.", ["snapshot.rules"])
        report = plan_request(request, snapshot)
        if report["status"] != "BUSINESS_RULES_PASSED":
            return None, report
        report.update(native_template_sha256=digest(template_blob), native_baseline_sha256=digest(baseline_blob), native_release=template["release"], baseline_completion_source=completion_source)
        by_key = {rule_key(rule): row for rule, row in zip(baseline["rules"], baseline["rows"])}
        descriptions = {item["code"]: item["description"] for item in DELIVERED_ACTIONS}
        prepared = []
        for outcome in report["rows"]:
            if outcome["status"] == "ALREADY_MATCHES":
                continue
            values = outcome["proposed_values"]
            key = rule_key(values)
            if key in by_key:
                row = dict(by_key[key])  # All 19 reference cells are carried verbatim.
            else:
                row = dict.fromkeys(PROFILE["header"], "")
                row.update(Description=descriptions[values["action"]], FieldValueAllowedFlag="N")
                # The 17 plan-reference cells have no FieldValueId for these N actions.
            row.update(PmProductCode=values["source_application"], Action=values["action"],
                       StartDateActive=iso_day(values["from_date"], "from_date").isoformat().replace("-", "/"),
                       EndDateActive=iso_day(values["to_date"], "to_date", optional=True).isoformat().replace("-", "/") if values["to_date"] else "")
            prepared.append(row)
        if not prepared:
            report["status"] = "ALREADY_MATCHES"
            return None, report
        text = io.StringIO(newline="")
        writer = csv.writer(text, quoting=csv.QUOTE_ALL, lineterminator=template["newline"])
        writer.writerow(PROFILE["header"])
        writer.writerows([[row[column] for column in PROFILE["header"]] for row in prepared])
        csv_bytes = text.getvalue().encode("utf-8-sig" if template["bom"] else "utf-8")
        out = io.BytesIO()
        with zipfile.ZipFile(io.BytesIO(template_blob)) as original, zipfile.ZipFile(out, "w") as archive:
            for member in original.infolist():
                archive.writestr(member, csv_bytes if member.filename == PROFILE["csv_file"] else template["raw"][member.filename])
        blob = out.getvalue()
        inspect_package(blob, environment)
        report.update(status="PREPARED_FOR_DATA_LOADER", payload_prepared=True, archive_sha256=digest(blob), runtime_readiness="REQUIRES_OWNER_TASK_HOOK_AND_APPROVAL")
        return blob, report
    except Finding as exc:
        report.update(status="BLOCKED", payload_prepared=False, runtime_readiness="NOT_ASSESSED")
        report["errors"].append(exc.issue)
        return None, report
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        report["errors"].append(dict(code="MAC.LOOKUP_INCOMPLETE", message="The supplied request or observations are inconsistent.", fields=["request", "snapshot"], owner="implementation"))
        return None, report


def reconcile_package(baseline_blob, after_blob, proposal, environment):
    """Classify every row from independent saved state without assuming atomicity."""
    result = dict(task_code=PROFILE["task_code"], environment=environment, status="UNKNOWN", rows=[], preservation_status="UNKNOWN", errors=[], execution_status="NO_SUBMISSION")
    try:
        if proposal.get("environment") != environment or proposal.get("native_baseline_sha256") != digest(baseline_blob):
            raise Finding("MAC.LOOKUP_INCOMPLETE", "Verification context does not match the original proposal and baseline.", ["proposal", "baseline"])
        before, after = (inspect_package(blob, environment) for blob in (baseline_blob, after_blob))
        if before["release"] != after["release"]:
            raise Finding("MAC.NATIVE_SCHEMA_MISMATCH", "Requalify artifacts after a target release change.", ["release"])
        observed = {rule_key(row): row for row in after["rules"]}
        expected = {}
        for outcome in proposal["rows"]:
            values = outcome["proposed_values"]
            expected[rule_key(values)] = values
            actual = observed.get(rule_key(values))
            result["rows"].append(dict(row=outcome["row"], status="VERIFIED" if actual == values else "MISSING" if actual is None else "MISMATCH", expected_values=values, observed_values=actual))
        before_cells = {rule_key(rule): cells for rule, cells in zip(before["rules"], before["rows"])}
        after_cells = {rule_key(rule): cells for rule, cells in zip(after["rules"], after["rows"])}
        differences = []
        for key, cells in before_cells.items():
            preserved = dict(cells)
            if key in expected:
                end = expected[key]["to_date"]
                preserved["EndDateActive"] = iso_day(end, "to_date").isoformat().replace("-", "/") if end else ""
            # A failed intended update is a row mismatch, not an unrelated-state change.
            if after_cells.get(key) not in (cells, preserved):
                differences.append(list(key))
        extras = set(after_cells) - set(before_cells) - set(expected)
        differences.extend(list(key) for key in sorted(extras))
        result["preservation_status"] = "MISMATCH" if differences else "PRESERVED"
        result["unexpected_keys"] = differences
        verified = sum(row["status"] == "VERIFIED" for row in result["rows"])
        result["status"] = "VERIFIED" if result["rows"] and verified == len(result["rows"]) and not differences else "PARTIAL" if verified else "MISMATCH"
    except (Finding, KeyError, TypeError, ValueError, AttributeError) as exc:
        result["errors"].append(exc.issue if isinstance(exc, Finding) else dict(code="MAC.LOOKUP_INCOMPLETE", message="Verification observations are inconsistent.", fields=["proposal"], owner="implementation"))
    return result


PROJECT_STATUSES = {"initialized", "in_progress", "blocked", "ready_for_review"}
INPUT_DIRECTORIES = {"artifacts", "exports", "baselines"}
STATE_LIMIT = 1024 * 1024


class ProjectBoundaryError(ValueError):
    """Safe diagnostic for a rejected project or artifact boundary."""


def require_safe_file_api():
    if (os.name != "posix" or not all(hasattr(os, flag) for flag in ("O_DIRECTORY", "O_NOFOLLOW", "O_NONBLOCK"))
            or os.open not in os.supports_dir_fd or os.stat not in os.supports_dir_fd
            or os.stat not in os.supports_follow_symlinks):
        raise ProjectBoundaryError("This platform does not support secure project artifact access.")


@contextmanager
def open_directories(parts, *, parent=None, project_owned=False):
    """Walk one component at a time without following links."""
    with ExitStack() as handles:
        for part in parts:
            parent = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
            handles.callback(os.close, parent)
            info = os.fstat(parent)
            if project_owned:
                if info.st_uid != os.geteuid() or info.st_mode & 0o022:
                    raise ProjectBoundaryError("Project directories must be user-owned and not writable by group or others.")
            elif info.st_uid not in (0, os.geteuid()) or (
                info.st_mode & 0o022 and not info.st_mode & stat.S_ISVTX
            ):
                raise ProjectBoundaryError("The project path has an untrusted ancestor directory.")
        yield parent


class ProjectArtifacts:
    """Use the selected project's open directory handles for all artifact I/O."""

    def __init__(self, root, descriptor, handles):
        self.root = root
        self.descriptor = descriptor
        self.handles = handles

    @classmethod
    @contextmanager
    def open(cls, root):
        if ".." in root.parts or (root.anchor and not root.is_absolute()):
            raise ProjectBoundaryError("Project path must not contain traversal.")
        root = root.absolute()
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", root.name) or root.name == "_template":
            raise ProjectBoundaryError("Select an initialized project.")
        if os.name == "nt":
            with WindowsProjectArtifacts.open(root) as project:
                project.check_state()
                yield project
            return
        require_safe_file_api()
        with ExitStack() as handles:
            ancestor = handles.enter_context(open_directories(root.parent.parts))
            descriptor = handles.enter_context(open_directories((root.name,), parent=ancestor, project_owned=True))
            project = cls(root, descriptor, handles)
            project.check_state()
            yield project

    def check_state(self):
        state = json.loads(self.read_relative(Path("state/project-state.json"), limit=STATE_LIMIT))
        status = state.get("status") if isinstance(state, dict) else None
        if not isinstance(status, str) or status not in PROJECT_STATUSES or state.get("project_id") != self.root.name:
            raise ProjectBoundaryError("Select an initialized project with matching project state.")

    def artifact_path(self, path, *, output=False):
        if ".." in path.parts or (path.anchor and not path.is_absolute()):
            raise ProjectBoundaryError("Artifact paths must not contain traversal.")
        try:
            relative = path.absolute().relative_to(self.root)
        except ValueError:
            raise ProjectBoundaryError("Artifact path is outside the selected project.") from None
        allowed = {"artifacts"} if output else INPUT_DIRECTORIES
        if len(relative.parts) < 2 or relative.parts[0] not in allowed:
            raise ProjectBoundaryError("Artifact path is outside the approved project folders.")
        return relative

    def open_parent(self, relative):
        return open_directories(relative.parent.parts, parent=self.descriptor, project_owned=True)

    def verify_location(self, relative, parent):
        # Rewalk the names just before use and compare directory identities.
        # Access through the original handles even after this verification.
        with open_directories(self.root.parent.parts) as ancestor:
            with open_directories((self.root.name,), parent=ancestor, project_owned=True) as named_root:
                if not os.path.samestat(os.fstat(self.descriptor), os.fstat(named_root)):
                    raise ProjectBoundaryError("The selected project directory changed.")
                with open_directories(relative.parent.parts, parent=named_root, project_owned=True) as named_parent:
                    if not os.path.samestat(os.fstat(parent), os.fstat(named_parent)):
                        raise ProjectBoundaryError("The selected artifact directory changed.")

    def read_relative(self, relative, *, limit=None):
        with self.open_parent(relative) as parent:
            self.verify_location(relative, parent)
            flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
            descriptor = os.open(relative.name, flags, dir_fd=parent)
            with os.fdopen(descriptor, "rb") as stream:
                info = os.fstat(stream.fileno())
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                    raise ProjectBoundaryError("Artifact inputs must be single-link regular files.")
                content = stream.read() if limit is None else stream.read(limit + 1)
                if limit is not None and len(content) > limit:
                    raise ProjectBoundaryError("Project state exceeds the supported size.")
                return content

    def read(self, path):
        return self.read_relative(self.artifact_path(path))

    def new_output(self, relative):
        parent = self.handles.enter_context(self.open_parent(relative))
        try:
            os.stat(relative.name, dir_fd=parent, follow_symlinks=False)
        except FileNotFoundError:
            return parent
        raise FileExistsError("Output artifacts must be distinct new files.")

    def write(self, relative, parent, content):
        self.verify_location(relative, parent)
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
        descriptor = os.open(relative.name, flags, 0o600, dir_fd=parent)
        with os.fdopen(descriptor, "wb") as stream:
            stream.write(content)


class WindowsProjectArtifacts(ProjectArtifacts):
    """Pin the project and artifact directories for the full operation."""

    def __init__(self, root, handles, io):
        super().__init__(root, None, handles)
        self.io = io

    @classmethod
    @contextmanager
    def open(cls, root):
        from windows_artifact_io import WindowsArtifactIO

        try:
            with ExitStack() as handles:
                native_io = WindowsArtifactIO(root)
                for directory in reversed(root.parents):
                    handles.enter_context(native_io.open(directory, directory=True, project_owned=False))
                handles.enter_context(native_io.open(root, directory=True))
                yield cls(root, handles, native_io)
        except OSError as exc:
            code = getattr(exc, "winerror", None)
            if code is None:
                raise
            raise ProjectBoundaryError(f"Secure Windows artifact access failed (Win32 error {code}).") from exc

    def open_relative_parent(self, handles, relative):
        from windows_artifact_io import check_path

        parent = self.root
        for part in relative.parent.parts:
            parent /= part
            handles.enter_context(self.io.open(parent, directory=True))
        check_path(parent / relative.name)
        return parent

    def read_relative(self, relative, *, limit=None):
        with ExitStack() as handles:
            parent = self.open_relative_parent(handles, relative)
            with self.io.open(parent / relative.name) as stream:
                content = stream.read() if limit is None else stream.read(limit + 1)
        if limit is not None and len(content) > limit:
            raise ProjectBoundaryError("Project state exceeds the supported size.")
        return content

    def new_output(self, relative):
        parent = self.open_relative_parent(self.handles, relative)
        try:
            (parent / relative.name).lstat()
        except FileNotFoundError:
            return parent
        raise FileExistsError("Output artifacts must be distinct new files.")

    def write(self, relative, parent, content):
        with self.io.open(parent / relative.name, create=True) as stream:
            stream.write(content)


def run_project(args, parser, project):
    output_paths = {}
    for path in (args.output, args.package_output):
        if path is not None:
            relative = project.artifact_path(path, output=True)
            if relative in output_paths:
                raise ProjectBoundaryError("Output artifacts must be distinct new files.")
            output_paths[relative] = project.new_output(relative)

    blob = None
    if args.reconcile:
        if not all((args.baseline, args.after, args.environment)) or any((args.request, args.snapshot, args.template, args.package_output)):
            parser.error("Reconciliation requires --baseline, --after and --environment.")
        result = reconcile_package(project.read(args.baseline), project.read(args.after),
                                   json.loads(project.read(args.reconcile)), args.environment)
    else:
        if not args.request or not args.snapshot:
            parser.error("Planning/preparation requires --request and --snapshot.")
        if args.after or args.environment:
            parser.error("--after and --environment are for reconciliation.")
        request, snapshot = json.loads(project.read(args.request)), json.loads(project.read(args.snapshot))
        if any((args.template, args.baseline, args.package_output)):
            if not all((args.template, args.baseline, args.package_output)):
                parser.error("Native preparation requires --template, --baseline and --package-output.")
            blob, result = prepare_package(project.read(args.template), project.read(args.baseline), request, snapshot)
        else:
            result = plan_request(request, snapshot)

    outputs = []
    if blob is not None:
        outputs.append((project.artifact_path(args.package_output, output=True), blob))
    receipt = json.dumps(result, indent=2, ensure_ascii=False) + "\n"
    outputs.append((project.artifact_path(args.output, output=True), receipt.encode("utf-8")))

    completed = []
    for relative, content in outputs:
        name = json.dumps(relative.as_posix())
        try:
            project.write(relative, output_paths[relative], content)
        except (OSError, ValueError) as exc:
            winerror = getattr(exc, "winerror", None)
            reason = f"Win32 error {winerror}" if isinstance(winerror, int) else type(exc).__name__
            code = "MAC.ARTIFACT_PERSISTENCE"
            raise ProjectBoundaryError(
                f"{code}. Output {name} may be present and incomplete ({reason}). "
                f"Completed outputs from this run: {', '.join(completed) or 'none'}. "
                "Hold any package from this failed run. Leave existing files in place and retry "
                "with fresh filenames for every requested output."
            ) from exc
        completed.append(name)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request", type=Path)
    parser.add_argument("--snapshot", type=Path)
    parser.add_argument("--output", type=Path, required=True, help="New private proposal or verification file under project artifacts")
    parser.add_argument("--template", type=Path)
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--package-output", type=Path)
    parser.add_argument("--reconcile", type=Path, help="Existing proposal receipt for independent saved-state comparison")
    parser.add_argument("--after", type=Path)
    parser.add_argument("--environment")
    parser.add_argument("--project-root", type=Path, required=True, help="Selected initialized FSCR project directory")
    args = parser.parse_args()
    try:
        with ProjectArtifacts.open(args.project_root) as project:
            result = run_project(args, parser, project)
    except ProjectBoundaryError as exc:
        parser.exit(2, "Project input or artifact access failed: " + str(exc) + "\n")
    except (OSError, ValueError) as exc:
        parser.exit(2, "Project input or artifact access failed: " + type(exc).__name__ + "\n")
    return 0 if result["status"] in {"BUSINESS_RULES_PASSED", "PREPARED_FOR_DATA_LOADER", "ALREADY_MATCHES", "VERIFIED"} else 1


if __name__ == "__main__":
    sys.exit(main())
