#!/usr/bin/env python3
"""Offline native input preparation; no network or Data Loader session access.

All paths and receipts are supplied by the calling workflow. A completed receipt
attests the SHA-256 of each original artifact and the target/task/identity of the
read. This script validates the attestation's shape, not its authenticity.
"""
import argparse
import csv
import datetime as dt
import hashlib
import io
import json
import os
import re
from pathlib import Path
import sys
import zipfile
import xml.etree.ElementTree as ET
from urllib.parse import urlsplit

TASK = "PJF_MANAGE_PROJECT_UNIT_SET_ASSIGNMENTS"
ORG = "PJF_MANAGE_PROJECT_UNIT_ORGANIZATIONS"
OPTIONS = "PJF_MANAGE_PROJECT_UNITS"
CSV = "PJF_PROJECT_UNIT_REFERENCE_DATA_SET_ASSIGNMENT.csv"
META = "ASM_SETUP_CSV_METADATA.xml"
HEADER = ["SetCode", "Name", "VisibleGroupName", "ReferenceGroupName"]
GROUPS = {"PJF_DEFINITION": "Project Definition", "PJF_TRANSACTION_TYPES": "Project Transaction Types"}
ASSIGNMENT_RESOURCE = "/fscmRestApi/resources/11.13.18.05/setIdAssignmentsProjectUnit"
SETS_RESOURCE = "/fscmRestApi/resources/11.13.18.05/setIdSetsLOV"
NODES = {
    "PUSA.INPUT": ("ora_input_validation.md", "invalid"),
    "PUSA.LOOKUPS": ("ora_reference_lookups.md", "unresolved"),
    "PUSA.DEPENDENCIES": ("ora_dependency_readiness.md", "blocked"),
    "PUSA.DEFAULTS": ("ora_defaulting_rules.md", "failure"),
    "PUSA.DESIGN": ("ora_design_enforcement.md", "blocked"),
    "PUSA.GATE": ("ora_error_handling.md", "blocked"),
}


class Blocked(ValueError):
    def __init__(self, message, recommended_action=None):
        super().__init__(message)
        self.recommended_action = recommended_action


def require(condition, message, recommended_action=None):
    if not condition:
        raise Blocked(message, recommended_action)


def nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def validate_registry():
    skill = Path(__file__).resolve().parents[1]
    resources = skill / "ora-resource"
    # This task implements one reviewed graph, not a general registry compiler.
    # Bind that implementation to the exact reviewed resource/registry bytes.
    integrity = json.loads((resources / "ora_preparation_source_integrity.json").read_text())
    source_files = {name for name, _ in NODES.values()} | {"ora_rule_registry.json"}
    require(integrity.get("task_code") == TASK and integrity.get("format_version") == 1
            and isinstance(integrity.get("sha256"), dict)
            and set(integrity["sha256"]) == source_files, "Unsupported preparation source integrity contract")
    for name in sorted(source_files):
        require(hashlib.sha256((resources / name).read_bytes()).hexdigest() == integrity["sha256"][name],
                "Registry is stale or inconsistent with resources",
                "Stop preparation. Have the task maintainer review and recompile the task rules, then refresh the task-local source integrity record and rerun its tests.")
    registry = json.loads((resources / "ora_rule_registry.json").read_text())
    require(registry.get("schema_version") == "3.0" and registry.get("representation") == "nested", "Unsupported registry representation")
    task_name = "Manage Project Unit Set Assignments"
    manifest = (skill / "SKILL.md").read_text().split("---", 2)
    require(len(manifest) == 3 and manifest[0] == "", "Invalid task manifest")
    for field, value in (("task_code", TASK), ("task_name", task_name)):
        matches = re.findall(r'^' + field + r':\s*"([^"\n]+)"\s*$', manifest[1], re.MULTILINE)
        require(matches == [value], "Task manifest identity mismatch")
    tasks = registry.get("tasks")
    require(isinstance(tasks, list) and len(tasks) == 1 and isinstance(tasks[0], dict), "Unsupported registry task inventory")
    compiled = tasks[0]
    require(compiled.get("task_code") == TASK and compiled.get("task_name") == task_name
            and compiled.get("start_node") == "PUSA.INPUT", "Registry task identity mismatch")
    require(compiled.get("readiness", {}).get("status") == "ready", "Registry is not ready")
    expected = {
        "PUSA.INPUT": ("validate_input", [], {"valid": "PUSA.LOOKUPS", "invalid": "PUSA.ISSUES"}),
        "PUSA.LOOKUPS": ("reference_lookup", ["PUSA.INPUT"], {"resolved": "PUSA.DEPENDENCIES", "unresolved": "PUSA.ISSUES"}),
        "PUSA.DEPENDENCIES": ("resolve_dependency", ["PUSA.LOOKUPS"], {"satisfied": "PUSA.DEFAULTS", "blocked": "PUSA.ISSUES"}),
        "PUSA.DEFAULTS": ("apply_default", ["PUSA.DEPENDENCIES"], {"applied": "PUSA.DESIGN", "failure": "PUSA.ISSUES"}),
        "PUSA.DESIGN": ("design_enforcement", ["PUSA.DEFAULTS"], {"compliant": "PUSA.GATE", "blocked": "PUSA.ISSUES"}),
        "PUSA.GATE": ("execution_gate", ["PUSA.DESIGN"], {"ready": "PUSA.READY", "blocked": "PUSA.ISSUES"}),
        "PUSA.READY": ("terminal", ["PUSA.GATE"], {}),
        "PUSA.ISSUES": ("terminal", [], {}),
    }
    nodes = compiled["nodes"]
    require(len(nodes) == len(expected) and set(n["id"] for n in nodes) == set(expected), "Unsupported registry nodes")
    for n in nodes:
        action, prerequisites, transitions = expected[n["id"]]
        require(n["action_type"] == action and n["prerequisites"] == prerequisites and n["transitions"] == transitions and n["readiness"]["status"] == "ready", "Unsupported graph transition or prerequisite")


def timestamp(value):
    parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    require(parsed.tzinfo is not None and parsed.utcoffset() is not None, "Timestamp requires a timezone")
    return parsed


def read_artifact(spec, target, identity, task, run_id, run_started_at, kind):
    require(isinstance(spec, dict), "Missing artifact specification")
    receipt = spec.get("receipt", {})
    require(receipt.get("status") == "completed" and receipt.get("result") == "success", "Artifact receipt is not terminal successful")
    require(receipt.get("target") == target and receipt.get("identity") == identity and receipt.get("task") == task and receipt.get("run_id") == run_id, "Artifact receipt scope mismatch")
    require(receipt.get("kind") == kind, "Artifact receipt kind mismatch")
    require(timestamp(receipt["captured_at"]) >= timestamp(run_started_at), "Artifact predates validation run")
    if kind in ("data_export", "template_export"):
        require(nonblank(receipt.get("process_id")), "Export process ID is required")
        log = Path(receipt["process_log_path"]).read_bytes()
        require(hashlib.sha256(log).hexdigest() == receipt.get("process_log_sha256"), "Process log hash mismatch")
        text = log.decode("utf-8", errors="strict").lower().replace(",", "")
        request_id = receipt.get("request_id")
        require(isinstance(request_id, str) and request_id.isdecimal() and re.search(r"request id:\s*" + re.escape(request_id) + r"\b\.?\s*status:\s*completed successfully", text) is not None, "Missing matching successful process log receipt")
    path = Path(spec["path"])
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == receipt.get("sha256"), "Artifact receipt hash mismatch")
    return data


def native(data, required):
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            infos = archive.infolist()
            names = [i.filename for i in infos]
            require(len(names) == len(set(names)), "Duplicate ZIP member")
            require(all(not i.is_dir() and '/' not in i.filename and '\\' not in i.filename and not i.filename.startswith('.') and i.file_size <= 100_000_000 and (i.external_attr >> 16) & 0o170000 != 0o120000 for i in infos) and sum(i.file_size for i in infos) <= 200_000_000, "Unsafe ZIP member")
            require(set(required).issubset(names), "Missing native ZIP member")
            return {name: archive.read(name) for name in required}
    except (zipfile.BadZipFile, RuntimeError) as exc:
        raise Blocked("Invalid ZIP") from exc


def rows(data, columns):
    try:
        reader = csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""), strict=True)
        require(reader.fieldnames is not None and len(reader.fieldnames) == len(set(reader.fieldnames)), "Missing or duplicate CSV header")
        require(set(columns).issubset(reader.fieldnames), "Missing CSV columns")
        result = list(reader)
        require(all(None not in r and all(v is not None for v in r.values()) for r in result), "Malformed CSV row")
        return reader.fieldnames, result
    except (UnicodeError, csv.Error) as exc:
        raise Blocked("Invalid CSV") from exc


def source_export(data, names, task):
    members = native(data, names + [META])
    try:
        root = ET.fromstring(members[META])
    except ET.ParseError as exc:
        raise Blocked("Invalid export metadata") from exc
    require([x.text for x in root.iter("ObjectShortName")] == [task], "Export metadata task mismatch")
    return members


def effective(row, date):
    try:
        start = dt.date.fromisoformat(row["EffectiveStartDate"].replace('/', '-'))
        end = dt.date.fromisoformat(row["EffectiveEndDate"].replace('/', '-'))
        return start <= date <= end
    except (ValueError, KeyError, TypeError) as exc:
        raise Blocked("Invalid effective date") from exc


def validate_candidate(data, name, proposed):
    members = native(data, [CSV, META])
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        require(set(archive.namelist()) == {CSV, META}, "Unexpected native package member")
    header, items = rows(members[CSV], HEADER)
    require(header == HEADER, "Unexpected native package header")
    require(len(items) == 2, "Native package must contain exactly two rows")
    seen = set()
    for row in items:
        group = row["ReferenceGroupName"]
        require(group in GROUPS and group not in seen, "Invalid or duplicate native group")
        require(row["Name"] == name and row["VisibleGroupName"] == GROUPS[group] and row["SetCode"] == proposed[group] and nonblank(row["SetCode"]), "Native row does not match verified intent")
        seen.add(group)
    try:
        root = ET.fromstring(members[META])
    except ET.ParseError as exc:
        raise Blocked("Invalid native metadata") from exc
    require([x.text for x in root.iter("ObjectShortName")] == [TASK], "Native metadata task mismatch")
    require([x.text for x in root.iter("BusinessObjectShortName")] and all(x.text == "PJF_PROJECT_UNIT_REFERENCE_DATA_SET_ASSIGNMENT" for x in root.iter("BusinessObjectShortName")), "Native metadata business object mismatch")
    scopes = list(root.iter("MigrationProcessScopeValueCSVMetadataVORow"))
    require(len(scopes) == 1 and scopes[0].findtext("ScopeValueBoAttributeId") == "determinantType" and scopes[0].findtext("ScopeValueBoAttributeValue") == "PU" and scopes[0].findtext("ScopeValueBoAttributeValueCode") == "PU", "Native metadata scope mismatch")
    return members


def make_package(template, name, proposed):
    members = native(template, [CSV, META])
    with zipfile.ZipFile(io.BytesIO(template)) as archive:
        require(set(archive.namelist()) == {CSV, META}, "Unexpected template member")
    header, template_rows = rows(members[CSV], HEADER)
    require(header == HEADER and not template_rows, "Template must have the expected header and no rows")
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=header, quoting=csv.QUOTE_ALL, lineterminator="\n")
    writer.writeheader()
    for group, label in GROUPS.items():
        writer.writerow({"SetCode": proposed[group], "Name": name, "VisibleGroupName": label, "ReferenceGroupName": group})
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        for member_name, contents in ((META, members[META]), (CSV, stream.getvalue().encode("utf-8"))):
            info = zipfile.ZipInfo(member_name, (1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            archive.writestr(info, contents)
    data = output.getvalue()
    validate_candidate(data, name, proposed)
    return data


def pages(specs, target, identity, task, run_id, run_started_at, resource, finder):
    require(isinstance(specs, list) and specs, "Missing REST pages")
    result, offset = [], 0
    for index, spec in enumerate(specs):
        receipt = spec.get("receipt", {})
        require(receipt.get("method") == "GET" and receipt.get("http_status") == 200 and receipt.get("resource") == resource and receipt.get("finder") == finder and receipt.get("request_offset") == offset, "REST request provenance mismatch")
        page = json.loads(read_artifact(spec, target, identity, task, run_id, run_started_at, "rest"))
        require(isinstance(page.get("items"), list) and page.get("offset") == offset and type(page.get("limit")) is int and page["limit"] > 0 and len(page["items"]) <= page["limit"] and type(page.get("hasMore")) is bool, "Invalid REST pagination")
        require(not page["hasMore"] or len(page["items"]) == page["limit"], "Incomplete REST page")
        require(page["hasMore"] == (index < len(specs) - 1), "Incomplete or extra REST pages")
        result.extend(page["items"])
        offset += page["limit"]
    return result


def prepare(request, evidence, as_of, run_id, run_started_at):
    trace = []
    node = None
    def done(resource, outcome, facts):
        trace.append({"node": node, "source": "ora-resource/" + resource, "outcome": outcome, "facts": facts})
    try:
        validate_registry()
        node = "PUSA.INPUT"
        require(isinstance(request, dict) and nonblank(run_id), "Request and validation run ID are required")
        timestamp(run_started_at)
        target, identity, operation, code = (request.get(k) for k in ("target", "identity", "operation", "project_unit_code"))
        require(all(nonblank(v) for v in (target, identity, operation)), "target, identity and operation are required")
        require("project_unit_code" in request or "project_unit_name" in request, "project_unit_code or project_unit_name is required")
        if "project_unit_code" in request:
            require(nonblank(code), "Invalid project unit code")
        origin = urlsplit(target)
        require(origin.scheme == "https" and nonblank(origin.hostname) and not origin.username and not origin.password and origin.path in ("", "/") and not origin.query and not origin.fragment, "Target must be an HTTPS origin")
        require(operation in ("read", "export", "validate", "update", "import"), "Unsupported operation")
        require(set(request) <= {"target", "identity", "operation", "project_unit_code", "project_unit_name", "assignments", "expected_current"}, "Unknown request field")
        if "project_unit_name" in request:
            require(nonblank(request["project_unit_name"]), "Invalid project unit name")
        desired, guards = request.get("assignments", {}), request.get("expected_current", {})
        for label, mapping in (("assignments", desired), ("expected_current", guards)):
            require(isinstance(mapping, dict) and set(mapping) <= set(GROUPS), "Invalid " + label)
            for value in mapping.values():
                require(nonblank(value) and len(value) <= 30, "Invalid set code in " + label)
        date = dt.date.fromisoformat(as_of)
        query_kind = "code" if "project_unit_code" in request else "name"
        done("ora_input_validation.md#field-validation", "valid", {"operation": operation, "query_kind": query_kind, "project_unit_code": code, "project_unit_name": request.get("project_unit_name")})
        node = "PUSA.LOOKUPS"
        orgfiles = ["ORA_PROJECT_UNIT_ORGANIZATION.csv", "PRJ_PROJECT_UNIT_ORGANIZATION.csv", "ORA_PROJECT_UNIT_ORGANIZATION_CLASSIFICATION.csv"]
        org = source_export(read_artifact(evidence["organizations"], target, identity, ORG, run_id, run_started_at, "data_export"), orgfiles, ORG)
        _, units = rows(org[orgfiles[0]], ["OrganizationCode", "Name", "EffectiveStartDate", "EffectiveEndDate"])
        _, attrs = rows(org[orgfiles[1]], ["OrganizationCode", "OrganizationId", "OrgInformationContext", "OrgInformation1", "EffectiveStartDate", "EffectiveEndDate"])
        _, classes = rows(org[orgfiles[2]], ["OrganizationCode", "OrganizationId", "ClassificationCode", "Status", "EffectiveStartDate", "EffectiveEndDate"])
        active_units = [u for u in units if effective(u, date)]
        active_attrs = [a for a in attrs if a["OrgInformationContext"] == "PRJ_PU_ATTRIBUTES" and effective(a, date)]
        active_classes = [c for c in classes if c["ClassificationCode"] == "PRJ_PROJECT_UNIT" and c["Status"] == "A" and effective(c, date)]
        joined = [(a, u, c) for a in active_attrs for u in active_units if u["OrganizationCode"] == a["OrganizationCode"] for c in active_classes if c["OrganizationCode"] == a["OrganizationCode"] and c["OrganizationId"] == a["OrganizationId"]]
        matches = [(a, u, c) for a, u, c in joined if (a["OrgInformation1"] == code if query_kind == "code" else u["Name"] == request["project_unit_name"])]
        require(len(matches) == 1, "Missing or ambiguous active project unit")
        a, u, _ = matches[0]
        code = a["OrgInformation1"]
        name, orgid = u["Name"], a["OrganizationId"]
        require(nonblank(code) and nonblank(name) and nonblank(orgid), "Missing unit identity")
        require(sum(1 for candidate, _, _ in joined if candidate["OrgInformation1"] == code) == 1, "Missing or ambiguous stored project unit code")
        require("project_unit_name" not in request or request["project_unit_name"] == name, "Unit code/name mismatch")
        same_org = a["OrganizationCode"]
        require(sum(x["OrganizationCode"] == same_org for x in active_units) == 1 and sum(x["OrganizationCode"] == same_org for x in active_attrs) == 1 and sum(x["OrganizationCode"] == same_org for x in active_classes) == 1, "Duplicate or conflicting effective organization rows")
        same_name_units = [x for x in active_units if x["Name"] == name]
        for candidate in same_name_units:
            ac = [x for x in active_attrs if x["OrganizationCode"] == candidate["OrganizationCode"]]
            cc = [x for x in active_classes if x["OrganizationCode"] == candidate["OrganizationCode"]]
            if cc:
                require(len(ac) == len(cc) == 1 and ac[0]["OrganizationId"] == cc[0]["OrganizationId"], "Conflicting effective project unit identity")
        portable = [(x, y, z) for x in same_name_units for y in active_attrs if y["OrganizationCode"] == x["OrganizationCode"] for z in active_classes if z["OrganizationCode"] == x["OrganizationCode"] and z["OrganizationId"] == y["OrganizationId"]]
        require(len(portable) == 1, "Ambiguous portable project unit name")
        resolution = {"query_kind": query_kind, "matched_name": name, "matched_code": code, "source_sha256": evidence["organizations"]["receipt"]["sha256"]}
        trace.append({"node": node, "resolver": "find_project_unit_identity", "source": "ora-resource/ora_reference_lookups.md#lookup-operations", "outcome": "resolved", "evidence": evidence["organizations"]["receipt"]["sha256"], "resolution": resolution})
        assfiles = source_export(read_artifact(evidence["assignments_export"], target, identity, TASK, run_id, run_started_at, "data_export"), [CSV], TASK)
        assignment_header, exported = rows(assfiles[CSV], HEADER)
        require(assignment_header == HEADER, "Unexpected assignment export header")
        selected = [r for r in exported if r["Name"] == name]
        require(all(r["ReferenceGroupName"] in GROUPS and r["VisibleGroupName"] == GROUPS[r["ReferenceGroupName"]] and nonblank(r["SetCode"]) for r in selected), "Invalid exported assignment or label")
        current = {}
        for group in GROUPS:
            erows = [r for r in selected if r["ReferenceGroupName"] == group]
            rest = pages(evidence["assignment_rest"][group], target, identity, TASK, run_id, run_started_at, ASSIGNMENT_RESOURCE, {"DeterminantValue": orgid, "ReferenceGroupName": group})
            require(len(erows) <= 1 and len(rest) <= 1, "Duplicate assignment key")
            for r in rest:
                sid = r.get("SetId")
                valid_id = (type(sid) is int and sid >= 0) or (isinstance(sid, str) and sid.isdecimal())
                require(r.get("DeterminantType") == "PU" and str(r.get("DeterminantValue")) == orgid and r.get("OrganizationCode") == a["OrganizationCode"] and r.get("ReferenceGroupName") == group and nonblank(r.get("SetCode")) and valid_id, "Invalid REST assignment identity or SetId")
                links = r.get("@context", {}).get("links", [])
                self_links = [link.get("href") for link in links if isinstance(link, dict) and link.get("rel") == "self"]
                require(len(self_links) == 1 and nonblank(self_links[0]), "Missing or ambiguous REST self link")
                link = urlsplit(self_links[0])
                require(link.scheme == origin.scheme and link.hostname == origin.hostname and (link.port or 443) == (origin.port or 443) and not link.username and not link.password and link.path.startswith(ASSIGNMENT_RESOURCE + "/") and len(link.path) > len(ASSIGNMENT_RESOURCE) + 1 and not link.fragment, "REST self link outside target resource or item")
            require(bool(erows) == bool(rest) and (not rest or erows[0]["SetCode"] == rest[0]["SetCode"]), "REST/export assignment conflict")
            current[group] = {"exists": bool(rest), "set_code": rest[0]["SetCode"] if rest else None, "set_id": rest[0]["SetId"] if rest else None, "self_link": self_links[0] if rest else None}
            trace.append({"node": node, "resolver": "find_project_unit_assignments", "group": group, "source": "ora-resource/ora_reference_lookups.md#lookup-operations", "outcome": "resolved", "evidence": [evidence["assignments_export"]["receipt"]["sha256"]] + [p["receipt"]["sha256"] for p in evidence["assignment_rest"][group]]})
        needs_default = [g for g in GROUPS if not current[g]["exists"] and g not in desired]
        default = None
        default_baseline = None
        would_change = operation not in ("read", "export") and any(not current[g]["exists"] or (g in desired and desired[g] != current[g]["set_code"]) for g in GROUPS)
        if would_change:
            options = source_export(read_artifact(evidence["options"], target, identity, OPTIONS, run_id, run_started_at, "data_export"), ["PJF_PROJECT_UNIT.csv"], OPTIONS)
            _, option_rows = rows(options["PJF_PROJECT_UNIT.csv"], ["Name", "SetCode"])
            found = [r for r in option_rows if r["Name"] == name]
            default_action = "Establish the owning project unit’s default through Manage Project Unit Options, then request assignment initialization again."
            require(len(found) <= 1, "Ambiguous project-unit options", default_action if needs_default else None)
            default_baseline = {"exists": bool(found), "set_code": found[0]["SetCode"] if found else None}
            if needs_default:
                require(len(found) == 1 and nonblank(found[0]["SetCode"]), "Missing or ambiguous default", default_action)
                default = found[0]["SetCode"]
                require(len(default) <= 30, "Default set code exceeds 30 characters")
            trace.append({"node": node, "resolver": "find_project_unit_default_set", "source": "ora-resource/ora_reference_lookups.md#lookup-operations", "outcome": "resolved", "evidence": evidence["options"]["receipt"]["sha256"], "baseline": default_baseline})
        else:
            trace.append({"node": node, "resolver": "find_project_unit_default_set", "outcome": "skipped", "reason": "Read or no-op; no change baseline or default is needed"})
        proposal = {g: desired.get(g, current[g]["set_code"] if current[g]["exists"] else default) for g in GROUPS}
        selected_codes = set(desired.values()) | ({default} if default else set())
        if selected_codes:
            setrows = pages(evidence["sets_rest"], target, identity, TASK, run_id, run_started_at, SETS_RESOURCE, None)
            for setcode in selected_codes:
                require(len([r for r in setrows if r.get("SetCode") == setcode]) == 1, "Set code missing or ambiguous: " + setcode)
            trace.append({"node": node, "resolver": "resolve_project_unit_sets", "source": "ora-resource/ora_reference_lookups.md#lookup-operations", "outcome": "resolved", "evidence": [p["receipt"]["sha256"] for p in evidence["sets_rest"]]})
        else:
            trace.append({"node": node, "resolver": "resolve_project_unit_sets", "outcome": "skipped", "reason": "No supplied or defaulted set"})
        done("ora_reference_lookups.md#lookup-operations", "resolved", {"unit_name": name, "organization_id": orgid, "current": current})
        node = "PUSA.DEPENDENCIES"
        done("ora_dependency_readiness.md#dependency-rules", "satisfied", {"default_required_for": needs_default, "default": default})
        node = "PUSA.DEFAULTS"
        done("ora_defaulting_rules.md#standard-defaults", "applied", {"proposed": proposal})
        node = "PUSA.DESIGN"
        require(all(current[g]["exists"] and current[g]["set_code"] == v for g, v in guards.items()), "Expected current value mismatch", "Please provide refreshed intent based on the verified current assignments before a new change can be prepared.")
        no_op = all(current[g]["exists"] and current[g]["set_code"] == proposal[g] for g in GROUPS)
        disposition = "VERIFIED_STATE" if operation in ("read", "export") else "ALREADY_CONFIGURED" if no_op else "CHANGE_PREPARATION_REQUIRED"
        done("ora_design_enforcement.md#design-rules", "compliant", {"disposition": disposition})
        node = "PUSA.GATE"
        done("ora_error_handling.md#disclosure-rules", "ready", {"disposition": disposition})
        node = "PUSA.READY"
        done("ora_error_handling.md#task-nodes", "terminal", {})
        return {"status": disposition, "unit": {"code": code, "name": name, "organization_id": orgid, "resolution": resolution}, "current": current, "proposed": proposal, "default": default, "default_baseline": default_baseline, "trace": trace}
    except (Blocked, KeyError, ValueError, TypeError, OSError, UnicodeError, AttributeError) as exc:
        if node is None:
            trace.append({"stage": "registry_preflight", "outcome": "blocked", "issues": [str(exc)]})
        else:
            source, outcome = NODES[node]
            trace.append({"node": node, "source": "ora-resource/" + source + "#task-nodes", "outcome": outcome, "issues": [str(exc)]})
            trace.append({"node": "PUSA.ISSUES", "source": "ora-resource/ora_error_handling.md#task-nodes", "outcome": "terminal"})
        result = {"status": "BLOCKED", "issues": [str(exc)], "trace": trace}
        action = getattr(exc, "recommended_action", None)
        if action:
            result["recommended_action"] = action
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, help="JSON request, evidence and as_of")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--dry-run", action="store_true", help="Validate only, without writing a package")
    mode.add_argument("--output", type=Path, help="Create a new checksum-bound original input ZIP inside the selected project")
    parser.add_argument("--project-root", type=Path, help="Selected project root; required with --output or --result-output")
    parser.add_argument("--result-output", type=Path, help="Exclusively create a project JSON containing this producer's original result and trace; never Data Loader session objects")
    parser.add_argument("--candidate-zip", type=Path, help="Validate a candidate against resolved intent")
    args = parser.parse_args()
    try:
        require(args.input is not None, "--input is required")
        value = json.loads(args.input.read_text())
        require(isinstance(value, dict) and value.get("evidence_mode") in ("historical_offline", "current_run"), "Explicit evidence_mode is required")
        if args.output:
            require(value["evidence_mode"] == "current_run", "Historical evidence cannot produce an output package")
        if value["evidence_mode"] == "current_run":
            now = dt.datetime.now().astimezone()
            started = timestamp(value["run_started_at"])
            require(started <= now and started.astimezone().date() == now.date() and dt.date.fromisoformat(value["as_of"]) == now.date(), "Current-run evidence requires the current local business date and validation run")
            def receipts(item):
                if isinstance(item, dict):
                    if "receipt" in item:
                        yield item["receipt"]
                    else:
                        for child in item.values():
                            yield from receipts(child)
                elif isinstance(item, list):
                    for child in item:
                        yield from receipts(child)
            for receipt in receipts(value["evidence"]):
                captured = timestamp(receipt["captured_at"])
                require(started <= captured <= now and captured.astimezone().date() == now.date(), "Current-run evidence must be captured in the current run and local business date")
        result = prepare(value["request"], value["evidence"], value["as_of"], value["run_id"], value["run_started_at"])
        result["evidence_mode"] = value["evidence_mode"]
        if result["status"] == "CHANGE_PREPARATION_REQUIRED":
            template = read_artifact(value["evidence"]["template"], value["request"]["target"], value["request"]["identity"], TASK, value["run_id"], value["run_started_at"], "template_export")
            package = make_package(template, result["unit"]["name"], result["proposed"])
            if args.candidate_zip:
                candidate = validate_candidate(args.candidate_zip.read_bytes(), result["unit"]["name"], result["proposed"])
                original = native(template, [META])
                require(candidate[META] == original[META], "Candidate metadata differs from the current template")
            result["package_sha256"] = hashlib.sha256(package).hexdigest()
            if args.output:
                require(args.project_root is not None, "--project-root is required for output")
                project = args.project_root.resolve(strict=True)
                project_parent = (Path(__file__).resolve().parents[6] / "project").resolve()
                require(project.parent == project_parent and project.name != "_template", "Project root must be a selected implementation project")
                output = args.output.resolve()
                require(output.is_relative_to(project) and output.suffix == ".zip", "Output must be a ZIP inside the selected project")
                with os.fdopen(os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb") as handle:
                    handle.write(package)
                result["package_path"] = str(output)
                result["status"] = "ORIGINAL_INPUT_PREPARED"
            else:
                result["status"] = "PREPARATION_VALIDATED"
        elif args.candidate_zip:
            require(result["status"] == "BLOCKED", "Candidate validation requires a change")
    except (Blocked, OSError, KeyError, ValueError, TypeError, UnicodeError, AttributeError) as exc:
        if "result" not in locals():
            result = {"status": "BLOCKED", "issues": [str(exc)], "trace": [{"stage": "input_preflight", "outcome": "blocked", "issues": [str(exc)]}]}
            if isinstance(locals().get("value"), dict) and "evidence_mode" in value:
                result["evidence_mode"] = value["evidence_mode"]
        else:
            result["status"] = "BLOCKED"
            result.setdefault("issues", []).append(str(exc))
            result["trace"] = [entry for entry in result.get("trace", []) if entry.get("node") not in ("PUSA.GATE", "PUSA.READY")]
            result.setdefault("trace", []).append({"node": "PUSA.GATE", "source": "ora-resource/ora_error_handling.md#task-nodes", "outcome": "blocked", "issues": [str(exc)]})
            result["trace"].append({"node": "PUSA.ISSUES", "source": "ora-resource/ora_error_handling.md#task-nodes", "outcome": "terminal"})
    persistence_failed = False
    if args.result_output:
        created_result = False
        try:
            require(args.project_root is not None, "--project-root is required for result output")
            project = args.project_root.resolve(strict=True)
            project_parent = (Path(__file__).resolve().parents[6] / "project").resolve()
            require(project.parent == project_parent and project.name != "_template", "Project root must be a selected implementation project")
            destination = args.result_output.resolve()
            require(destination.is_relative_to(project) and destination.suffix == ".json", "Result output must be a JSON file inside the selected project")
            result["result_persistence"] = {"status": "persisted", "path": str(destination)}
            data = (json.dumps(result, indent=2) + "\n").encode("utf-8")
            flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
            fd = os.open(destination, flags, 0o600)
            created_result = True
            with os.fdopen(fd, "wb") as handle:
                handle.write(data)
        except (Blocked, OSError, ValueError, TypeError) as exc:
            if created_result:
                try:
                    destination.unlink()
                except OSError:
                    pass
            persistence_failed = True
            result["result_persistence"] = {"status": "failed", "failure_class": "artifact persistence", "message": str(exc)}
    print(json.dumps(result, indent=2))
    return 1 if result["status"] == "BLOCKED" or persistence_failed else 0


if __name__ == "__main__":
    sys.exit(main())
