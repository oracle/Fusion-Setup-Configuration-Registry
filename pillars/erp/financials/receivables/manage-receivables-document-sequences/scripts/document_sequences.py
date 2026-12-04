"""Offline Receivables document-sequence preparation; external execution is core-owned.

This task-owned helper has no authentication, network, import or retry capability.
Its JSON plans are customer work artifacts, not a generic testing protocol.
"""
from __future__ import annotations

import argparse
import copy
import csv
from datetime import datetime
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET
import zipfile

TASK = "ORA_AR_MANAGE_RECEIVABLES_DOCUMENT_SEQUENCES"
TASK_NAME = "Manage Receivables Document Sequences"
ROOT = "FND_APP_DOCSEQ"
CHILD = "ORA_FND_APP_DOCSEQ_ASSIGNMENT"
META = "ASM_SETUP_CSV_METADATA.xml"
AUDIT = {"CreatedBy", "CreationDate", "LastUpdatedBy", "LastUpdateDate", "LastUpdateLogin"}
KEYS = {ROOT: ("Name",), CHILD: ("FND_APP_DOCSEQ.Name", "ApplicationId", "CategoryCode", "DeterminantValue", "MethodCode", "StartDate")}
NULLABLE = {"DeterminantValue", "MethodCode"}
CREATE = {ROOT: {"Name", "ApplicationId", "InitialValue", "MessageFlag", "ModuleId", "StartDate", "EndDate", "Type", "ValidateTransactionDate"},
          CHILD: set(KEYS[CHILD]) | {"EndDate"}}
COLLECTIONS = ("assignments", "businessUnitAssignments", "ledgerAssignments", "legalEntityAssignments")
MAX_PACKAGE_BYTES = 64 * 1024 * 1024
RULE_FILES = tuple("ora-resource/ora_" + name + ".md" for name in
                   ("input_validation", "dependency_readiness", "reference_lookups", "defaulting_rules", "design_enforcement", "error_handling"))


class ContractError(ValueError):
    """A local contract or evidence check failed; no import was attempted."""


def require(condition, message):
    if not condition:
        raise ContractError(message)


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def environment_fingerprint(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def write_json_exclusive(path, value):
    with Path(path).open("x", encoding="utf-8") as stream:
        json.dump(value, stream, indent=2)
        stream.write("\n")


def read_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, "Duplicate JSON properties are ambiguous.")
            result[key] = value
        return result
    return json.loads(Path(path).read_text(encoding="utf-8"), object_pairs_hook=unique)


def date_value(value):
    require(isinstance(value, str), "Calendar dates must be explicit strings.")
    for pattern, shape in (("%Y/%m/%d", r"\d{4}/\d{2}/\d{2}"), ("%Y-%m-%d", r"\d{4}-\d{2}-\d{2}")):
        if re.fullmatch(shape, value):
            try:
                parsed = datetime.strptime(value, pattern).date()
            except ValueError:
                continue
            if parsed.strftime(pattern) == value:
                return parsed
    raise ContractError("Use an unambiguous, valid calendar date: YYYY/MM/DD or YYYY-MM-DD.")


def typed(value, field_type, *, nullable=False):
    require(isinstance(value, str), "Values must be explicit CSV strings; missing/null is not a blank.")
    if value == "" and nullable:
        return
    if field_type.lower() in {"long", "integer", "int"}:
        require(re.fullmatch(r"(?:0|-?[1-9][0-9]*)", value) is not None,
                "Use canonical ASCII decimal values, without plus signs, leading zeroes or Unicode digit alternatives.")
        if field_type.lower() == "long":
            require(-(2 ** 63) <= int(value) < 2 ** 63, "Value exceeds the declared signed-long range.")
    elif field_type == "date":
        date_value(value)


def package(path):
    path = Path(path).resolve(strict=True)
    with zipfile.ZipFile(path) as archive:
        names = archive.namelist()
        require(len(set(names)) == len(names), "Duplicate archive members are forbidden.")
        require(set(names) == {ROOT + ".csv", CHILD + ".csv", META}, "Expected only the exact task's two CSVs and metadata.")
        require(sum(info.file_size for info in archive.infolist()) <= MAX_PACKAGE_BYTES, "Package exceeds this helper's local processing limit.")
        require(all(not (info.flag_bits & 1) and ((info.external_attr >> 16) & 0o170000) in {0, 0o100000}
                    for info in archive.infolist()), "Encrypted or nonregular archive entries are not accepted.")
        raw = {name: archive.read(name) for name in names}
        infos = {name: archive.getinfo(name) for name in names}
    require(b"<!DOCTYPE" not in raw[META].upper() and b"<!ENTITY" not in raw[META].upper(), "XML declarations with entities are not accepted.")
    metadata = ET.fromstring(raw[META])
    require([node.text for node in metadata.findall(".//ObjectShortName")] == [TASK], "Metadata must identify exactly this setup task.")
    environment = metadata.findtext(".//ProcessEnv")
    release = metadata.findtext(".//ProcessRelease")
    require(environment and release, "Metadata must identify the source environment and release.")
    schemas = {}
    for node in metadata.findall(".//MigrationProcessBusinessObjectCSVMetadataVORow"):
        name = node.findtext("BusinessObjectShortName")
        require(name in KEYS and name not in schemas, "Unexpected or duplicate metadata entity.")
        attributes = (node.findtext("XmlAttributeList") or "").split(",")
        types = (node.findtext("XmlAttributeTypeList") or "").split(",")
        require(all(attributes) and all(types) and len(attributes) == len(types) and len(set(attributes)) == len(attributes), "Invalid attribute/type metadata.")
        sequence = node.findtext("NodeSequence") or ""
        require(re.fullmatch(r"[1-9][0-9]*", sequence), "Entity NodeSequence must be a positive canonical decimal number.")
        require(node.findtext("XmlNodePath"), "Entity node path is missing.")
        schemas[name] = {"types": dict(zip(attributes, types)), "node": node.findtext("XmlNodePath"), "sequence": sequence}
    require(set(schemas) == set(KEYS), "Both task entities must be present in metadata.")
    rows = {}
    for entity in KEYS:
        member = entity + ".csv"
        decoded = list(csv.reader(io.StringIO(raw[member].decode("utf-8-sig"), newline="")))
        require(decoded and decoded[0] and all(decoded[0]) and len(set(decoded[0])) == len(decoded[0]), "CSV needs a unique, nonempty header.")
        headers = decoded[0]
        expected = set(schemas[entity]["types"]) | ({"FND_APP_DOCSEQ.Name"} if entity == CHILD else set())
        require(set(headers) == expected and set(KEYS[entity]) | AUDIT <= set(headers), "CSV header and metadata attributes disagree.")
        require(all(len(row) == len(headers) for row in decoded[1:]), "CSV rows must retain all fields, including trailing blanks.")
        schemas[entity]["headers"] = headers
        rows[entity] = [dict(zip(headers, row)) for row in decoded[1:]]
    result = {"path": str(path), "sha256": digest(path), "raw": raw, "infos": infos, "members": names,
              "schemas": schemas, "rows": rows, "environment": environment, "release": release}
    for entity in KEYS:
        index(result, entity)
        for row in rows[entity]:
            if row.get("ApplicationId"):
                typed(row["ApplicationId"], "long")
    parent_keys = set(index(result, ROOT))
    require(all((row["FND_APP_DOCSEQ.Name"],) in parent_keys for row in rows[CHILD]), "An exported assignment has no parent in the selected baseline scope.")
    return result


def row_key(entity, row):
    require(set(KEYS[entity]) <= set(row), "An identity component is missing.")
    for field in KEYS[entity]:
        value = row[field]
        require(isinstance(value, str) and (value != "" or field in NULLABLE), "Identity values must be explicit; null/missing is not an optional blank.")
        if field in {"ApplicationId", "DeterminantValue"}:
            typed(value, "long", nullable=field in NULLABLE)
    return tuple(row[field] for field in KEYS[entity])


def index(data, entity):
    result = {}
    for row in data["rows"][entity]:
        key = row_key(entity, row)
        require(key not in result, "Duplicate complete entity identity in package.")
        result[key] = row
    return result


def same_schema(left, right):
    # Sequence numbers are validated within their own export, not treated as
    # a cross-export business identity or forced into a contiguous profile.
    shape = lambda value: {entity: {key: item for key, item in schema.items() if key != "sequence"}
                           for entity, schema in value["schemas"].items()}
    return shape(left) == shape(right)


def same_source(template, baseline):
    require((template["environment"], template["release"]) == (baseline["environment"], baseline["release"]), "Template and baseline need the same source environment/release.")
    require(same_schema(template, baseline), "Template and baseline schema differ.")
    require(not any(template["rows"].values()), "The selected template must be header-only.")


def complete_page(response):
    require(isinstance(response, dict) and isinstance(response.get("items"), list), "A complete REST collection response is required.")
    require(response.get("hasMore") is False and type(response.get("offset")) is int and response["offset"] == 0
            and type(response.get("count")) is int and response["count"] == len(response["items"]), "Incomplete REST pages cannot prove identity or absence.")
    require(response.get("totalResults", response["count"]) == response["count"], "REST result counts disagree.")
    require("totalResults" not in response or type(response["totalResults"]) is int, "REST totalResults must be an integer when advertised.")
    return response["items"]


def child_snapshot(parent):
    """Keep complete per-collection identity, values and placement evidence."""
    result = {}
    common = {}
    required = {"DocSequenceAssignmentId", "CategoryCode", "CategoryApplicationId", "MethodCode", "DeterminantValue", "StartDate", "EndDate"}
    for collection in COLLECTIONS:
        result[collection] = {}
        for row in complete_page(parent.get(collection)):
            require(isinstance(row, dict) and required <= set(row), "A child verification property is absent.")
            identifier = str(row["DocSequenceAssignmentId"])
            require(re.fullmatch(r"[1-9][0-9]*", identifier), "A child system identity is invalid.")
            require(identifier not in result[collection], "Duplicate child identities in a REST collection.")
            # Framework links/context carry transport identity/ETags, not
            # assignment business fields. Do not persist them in comparisons.
            value = {key: item for key, item in row.items() if key not in {"links", "@context"}}
            require(all(not isinstance(item, (list, dict)) for item in value.values()), "Unexpected nested child business data needs a qualified contract.")
            value["DocSequenceAssignmentId"] = identifier
            for field in ("CategoryApplicationId", "DeterminantValue"):
                value[field] = "" if row[field] is None else str(row[field])
                typed(value[field], "long", nullable=field == "DeterminantValue")
            value["MethodCode"] = "" if row["MethodCode"] is None else row["MethodCode"]
            require(isinstance(value["MethodCode"], str) and isinstance(value["CategoryCode"], str), "Child category/method types disagree.")
            value["StartDate"] = date_value(row["StartDate"]).isoformat()
            value["EndDate"] = None if row["EndDate"] in (None, "") else date_value(row["EndDate"]).isoformat()
            signature = {field: value[field] for field in required}
            require(identifier not in common or common[identifier] == signature, "The same child identity has conflicting values across collections.")
            common[identifier] = signature
            result[collection][identifier] = value
    return result


def rest_child_key(parent_name, row):
    return (parent_name, row["CategoryApplicationId"], row["CategoryCode"], row["DeterminantValue"],
            row["MethodCode"], date_value(row["StartDate"]).strftime("%Y/%m/%d"))


def evidence(intent, name, baseline):
    require(isinstance(intent.get("evidence"), dict), "Reference evidence must be an object.")
    ref = intent["evidence"].get(name)
    require(isinstance(ref, dict) and set(ref) == {"path", "sha256", "environmentFingerprint"}, "Supply the selected workflow's exact evidence file/hash/environment fingerprint for " + name + ".")
    require(ref["environmentFingerprint"] == environment_fingerprint(baseline["environment"]) and digest(ref["path"]) == ref["sha256"], "Reference evidence is stale or from another source environment.")
    return read_json(ref["path"])


def parent_readback(intent, baseline, *, absent=False):
    items = complete_page(evidence(intent, "parent", baseline))
    require(len(items) == (0 if absent else 1), "Expected exact parent absence or one exact parent; never select the first match.")
    if absent:
        return None
    row = items[0]
    require(isinstance(row, dict), "Parent readback must contain an object.")
    name = intent["key"].get("Name", intent["key"].get("FND_APP_DOCSEQ.Name"))
    require(row.get("Name") == name and re.fullmatch(r"[1-9][0-9]*", str(row.get("DocSequenceId", ""))), "Parent REST identity does not match the explicit request.")
    require("DeterminantType" in row and row["DeterminantType"] is None, "This helper requires explicit generic/null parent determinant scope; missing or alternate routes need separate qualification.")
    require({"CreatedBy", "CreationDate", "StartDate", "EndDate"} <= set(row), "Original parent dates and creation metadata must be present in readback.")
    require(set(baseline["schemas"][ROOT]["headers"]) - {"TableName"} <= set(row), "An advertised parent business/audit property is missing from readback.")
    parent = index(baseline, ROOT).get((name,))
    require(parent is not None, "REST parent has no matching exported parent.")
    require(date_value(row["StartDate"]) == date_value(parent["StartDate"]), "CSV and REST parent start dates differ.")
    require((row["EndDate"] in (None, "") and parent["EndDate"] == "") or
            (parent["EndDate"] != "" and date_value(row["EndDate"]) == date_value(parent["EndDate"])), "CSV and REST parent end dates differ.")
    snapshot = child_snapshot(row)
    csv_keys = {row_key(CHILD, child) for child in baseline["rows"][CHILD] if child["FND_APP_DOCSEQ.Name"] == name}
    rest_keys = {rest_child_key(name, child) for child in snapshot["assignments"].values()}
    require(csv_keys == rest_keys, "CSV and complete generic REST child identity sets disagree.")
    return row


def task_plan(task_root):
    """Validate this task's compiled v3 contract against its actual local rules.

    This independent customer gate does not execute authoring tools or declare
    that reference checks, approvals or external mutations have occurred.
    """
    resources = task_root / "ora-resource"
    require(resources.resolve(strict=True).parent == task_root.resolve(strict=True), "Rule resources must remain inside this task.")
    contract = read_json(resources / "document_sequence_contract.json")
    expected_files = set(RULE_FILES) | {"SKILL.md", "scripts/document_sequences.py", "ora-resource/ora_rule_registry.json"}
    require(isinstance(contract, dict) and contract.get("schema") == "receivables-document-sequence-contract-v1"
            and contract.get("task") == TASK and isinstance(contract.get("files"), dict) and set(contract["files"]) == expected_files,
            "The task-owned source contract is missing or incomplete.")
    for name, expected_hash in contract["files"].items():
        source_path = (task_root / name).resolve(strict=True)
        require(source_path.is_relative_to(task_root.resolve()) and digest(source_path) == expected_hash,
                "Task source digest changed; re-author and verify its compiled contract before use.")
    registry = read_json(resources / "ora_rule_registry.json")
    require(isinstance(registry, dict), "Compiled registry must be an object.")
    require(registry.get("schema_version") == "3.0" and registry.get("representation") == "nested", "Expected this task's compiled nested v3 contract.")
    tasks = registry.get("tasks")
    require(isinstance(tasks, list) and len(tasks) == 1 and isinstance(tasks[0], dict) and tasks[0].get("task_code") == TASK and tasks[0].get("task_name") == TASK_NAME, "The compiled contract identifies another task.")
    task = tasks[0]
    ready = {"status": "ready", "blocking_reasons": []}
    require(task.get("readiness") == ready, "The compiled task is not ready for evaluation.")
    nodes = task.get("nodes", [])
    require(isinstance(nodes, list) and nodes and all(isinstance(node, dict) and isinstance(node.get("id"), str)
            and type(node.get("sequence")) is int and isinstance(node.get("source"), dict) for node in nodes), "Malformed compiled task nodes.")
    require(len({node["id"] for node in nodes}) == len(nodes), "Compiled node identities must be unique.")
    by_id = {node["id"]: node for node in nodes}
    require(len({node["sequence"] for node in nodes}) == len(nodes), "Task node sequences must be unique.")
    actions = {"validate_input", "resolve_dependency", "reference_lookup", "apply_default", "design_enforcement", "execution_gate", "error_handler", "terminal", "evaluate_result"}
    sources = {"SKILL.md": digest(task_root / "SKILL.md"), "ora_rule_registry.json": digest(resources / "ora_rule_registry.json")}
    owned = set()
    for node in nodes:
        require(node.get("readiness") == ready and node.get("action_type") in actions and node.get("on_failure") == "stop", "A task node is unready or has an unsupported action/failure policy.")
        require(type(node.get("sequence")) is int and node["sequence"] > 0, "Task node sequence is invalid.")
        require(node.get("execution_route") == ("fusion-rest" if node["action_type"] == "reference_lookup" else "local"), "The graph cannot introduce an undeclared external route.")
        source = node.get("source", {})
        filename = source.get("file", "")
        require(re.fullmatch(r"ora_[a-z_]+\.md", filename), "Node sources must be task-local rule files.")
        path = (resources / filename).resolve(strict=True)
        require(path.parent == resources.resolve() and path.is_file(), "Rule source escapes this task.")
        lines = path.read_text(encoding="utf-8").splitlines()
        line = source.get("line")
        require(type(line) is int and 0 < line <= len(lines), "Compiled source line is missing.")
        heading = next((text.lstrip("#").strip().lower().replace(" ", "-") for text in reversed(lines[:line]) if text.startswith("#")), "")
        require(heading == source.get("anchor") and lines[line - 1].startswith("|"), "Compiled source anchor is stale.")
        cells = [value.strip() for value in lines[line - 1].strip().strip("|").split("|")]
        require(len(cells) == 8 and cells[:4] == [node["id"], node["node_type"], str(node["sequence"]), node["action_type"]], "Compiled node disagrees with its owning source row.")
        transitions = {} if cells[4].lower() == "none" else dict(part.strip().split("->") for part in cells[4].split(";"))
        prerequisites = [] if cells[5].lower() == "none" else [value.strip() for value in cells[5].split(",")]
        require(transitions == node.get("transitions") and prerequisites == node.get("prerequisites") and cells[6] == node.get("on_failure") and cells[7] == node.get("applies_when"), "Compiled transition/prerequisite policy is stale.")
        require(all(target in by_id and by_id[target]["sequence"] > node["sequence"] for target in transitions.values()), "A transition is missing or cyclic.")
        require(all(parent in by_id and by_id[parent]["sequence"] < node["sequence"] for parent in prerequisites), "A prerequisite is missing or cyclic.")
        terminal = node.get("node_type") == "terminal"
        require(node.get("node_type") in {"step", "decision", "terminal"} and terminal == (node["action_type"] == "terminal") and bool(transitions) != terminal, "Invalid terminal behavior.")
        sources[filename] = digest(path)
        owned.add(node["id"])
    start = task.get("start_node")
    require(start in by_id and not by_id[start]["prerequisites"], "A valid start node is required.")
    reached, pending = set(), [start]
    while pending:
        current = pending.pop()
        if current not in reached:
            reached.add(current)
            pending.extend(by_id[current]["transitions"].values())
    require(reached == owned, "Every compiled node must be reachable from the start.")
    return hashlib.sha256(canonical({"task": task, "sources": sources})).hexdigest()


def make_plan(template_path, baseline_path, intent, task_root):
    graph_sha = task_plan(task_root)
    template, baseline = package(template_path), package(baseline_path)
    same_source(template, baseline)
    observed_dates = [row[field] for entity in KEYS for row in baseline["rows"][entity]
                      for field, kind in baseline["schemas"][entity]["types"].items() if kind == "date" and row[field]]
    require(observed_dates and all(re.fullmatch(r"\d{4}/\d{2}/\d{2}", value) for value in observed_dates),
            "This preparation contract requires fresh export evidence for YYYY/MM/DD; another or unknown spelling needs qualification.")
    require(isinstance(intent, dict) and intent.get("action") in {"create-sequence", "update-sequence", "create-assignment"}, "Choose one supported preparation operation.")
    action = intent["action"]
    entity = CHILD if action == "create-assignment" else ROOT
    key, values = intent.get("key"), intent.get("values")
    require(isinstance(key, dict) and set(key) == set(KEYS[entity]) and isinstance(values, dict), "Supply the complete exact key and explicit field values.")
    normalized = copy.deepcopy(intent)
    require(not (set(values) & (AUDIT | set(KEYS[entity]))), "Caller values cannot change keys or system-managed audit fields.")
    allowed = {"EndDate"} if action == "update-sequence" else CREATE[entity] - set(KEYS[entity])
    require(set(values) <= allowed and values, "This helper's qualified preparation surface does not include the requested fields.")
    for group in ("key", "values"):
        for field, value in normalized[group].items():
            field_type = baseline["schemas"][entity]["types"].get(field, "string")
            typed(value, field_type, nullable=group == "key" and field in NULLABLE)
            if field_type == "date":
                normalized[group][field] = date_value(value).strftime("%Y/%m/%d")
    key, values = normalized["key"], normalized["values"]
    identity = row_key(entity, key)
    current = index(baseline, entity)
    require((identity in current) == (action == "update-sequence"), "Create must be absent and update must match one existing complete key.")
    before_rest = parent_readback(normalized, baseline, absent=action == "create-sequence")
    if action == "create-sequence":
        require({"ApplicationId", "Type", "StartDate"} <= set(values), "This helper requires explicit application, type and start date; it does not apply import defaults.")
        require(len(values["Type"]) == 1, "Supply the qualified one-character package type code; this helper does not map business labels.")
    else:
        name = key.get("Name", key.get("FND_APP_DOCSEQ.Name"))
        parent = index(baseline, ROOT).get((name,))
        require(parent is not None and str(before_rest.get("ApplicationId")) == parent["ApplicationId"], "Parent application and export identity disagree.")
    if "InitialValue" in values:
        require(len(values["InitialValue"].lstrip("+-")) <= 11, "The documented initial value limit is eleven digits.")
    dates = current.get(identity, {}) | values | key
    if dates.get("StartDate") and dates.get("EndDate"):
        require(date_value(dates["StartDate"]) <= date_value(dates["EndDate"]), "EndDate cannot precede StartDate in this preparation contract.")
    if action == "create-assignment":
        require(parent["ApplicationId"] == key["ApplicationId"],
                "This helper prepares same-application assignments only; cross-application mapping requires separate qualification.")
        category = complete_page(evidence(normalized, "category", baseline))
        require(len(category) == 1 and category[0].get("Code") == key["CategoryCode"] and str(category[0].get("ApplicationId")) == key["ApplicationId"], "Category must be an exact unique application/code match.")
        # The active workflow must establish scope completeness. The saved
        # receipt must name this exact complete task export, never a name-filtered export.
        scope = evidence(normalized, "assignment_scope", baseline)
        require(scope.get("complete") is True and scope.get("exportSha256") == baseline["sha256"], "Assignment conflict checks need a complete scope receipt bound to this exact export.")
        require(scope.get("applicationId") == key["ApplicationId"] and scope.get("categoryCode") == key["CategoryCode"], "Assignment scope receipt differs from the requested context.")
        require(scope.get("methodCode") == key["MethodCode"] and scope.get("determinantValue") == key["DeterminantValue"], "Method and determinant context must be resolved explicitly.")
        start = date_value(key["StartDate"])
        end = date_value(values["EndDate"]) if values.get("EndDate") else None
        for row in baseline["rows"][CHILD]:
            if all(row[field] == key[field] for field in ("ApplicationId", "CategoryCode", "MethodCode", "DeterminantValue")):
                other_start = date_value(row["StartDate"])
                other_end = date_value(row["EndDate"]) if row["EndDate"] else None
                require((end is not None and end < other_start) or (other_end is not None and other_end < start), "A relevant assignment overlaps, including a shared date boundary.")
    normalized["key"], normalized["values"] = key, values
    return {"schema": "receivables-document-sequence-plan-v1", "task": TASK, "action": action, "entity": entity,
            "intent": normalized, "sources": {"template": {"path": str(template_path), "sha256": template["sha256"]}, "baseline": {"path": str(baseline_path), "sha256": baseline["sha256"]}},
            "environmentFingerprint": environment_fingerprint(baseline["environment"]), "release": baseline["release"], "taskGraphSha256": graph_sha,
            "runtimeSha256": digest(__file__),
            "changeRequired": action != "update-sequence" or any(current[identity][field] != value for field, value in values.items()),
            "qualification": "Design review required. Field acceptance, blanks/defaults and target release require the scoped evidence/acceptance specified by the task; this plan is not approval.",
            "verification": "Fresh exact-task CSV plus complete REST identity, requested values, original creation metadata and all unrelated-row preservation."}


def source_pair(plan):
    for ref in plan["sources"].values():
        require(digest(ref["path"]) == ref["sha256"], "A bound source changed; regenerate and reconfirm the plan.")
    template = package(plan["sources"]["template"]["path"])
    baseline = package(plan["sources"]["baseline"]["path"])
    same_source(template, baseline)
    expected = make_plan(plan["sources"]["template"]["path"], plan["sources"]["baseline"]["path"],
                         plan["intent"], Path(__file__).resolve().parents[1])
    require(expected == plan, "The plan no longer agrees with current task rules, sources or normalized intent.")
    return template, baseline


def intended_rows(plan, baseline):
    entity, intent = plan["entity"], plan["intent"]
    key, values = intent["key"], intent["values"]
    rows = {ROOT: [], CHILD: []}
    if plan["action"] == "update-sequence":
        row = dict(index(baseline, ROOT)[row_key(ROOT, key)])
    else:
        row = {header: "" for header in baseline["schemas"][entity]["headers"]}
        row.update(key)
    row.update(values)
    for field in AUDIT:
        row[field] = ""
    rows[entity] = [row]
    if entity == CHILD:
        parent = dict(index(baseline, ROOT)[(key["FND_APP_DOCSEQ.Name"],)])
        for field in AUDIT:
            parent[field] = ""
        rows[ROOT] = [parent]
    return rows


def write_package(template, baseline, rows, path):
    require(not Path(path).exists(), "Never overwrite an existing archive.")
    with zipfile.ZipFile(path, "x") as archive:
        for member in template["members"]:
            if member == META:
                data, info = baseline["raw"][member], baseline["infos"][member]
            else:
                entity = member[:-4]
                newline = "\r\n" if b"\r\n" in template["raw"][member] else "\n"
                stream = io.StringIO(newline="")
                writer = csv.writer(stream, lineterminator=newline)
                headers = template["schemas"][entity]["headers"]
                writer.writerow(headers)
                writer.writerows([row[field] for field in headers] for row in rows[entity])
                data = stream.getvalue().encode("utf-8")
                if template["raw"][member].startswith(b"\xef\xbb\xbf"):
                    data = b"\xef\xbb\xbf" + data
                info = template["infos"][member]
            archive.writestr(copy.copy(info), data)


def validate_candidate(plan, candidate_path):
    template, baseline = source_pair(plan)
    candidate = package(candidate_path)
    require(candidate["schemas"] == baseline["schemas"] and candidate["raw"][META] == baseline["raw"][META], "Candidate schema or original metadata changed.")
    require(candidate["rows"] == intended_rows(plan, baseline), "Candidate differs from the exact reviewed changes, parent context or audit blanks.")
    return {"status": "PASS", "candidateSha256": candidate["sha256"], "planSha256": hashlib.sha256(canonical(plan)).hexdigest()}


def verify_rest(plan, before, after):
    items = complete_page(after)
    require(len(items) == 1, "Verification requires one exact REST parent.")
    root = items[0]
    require(isinstance(root, dict), "Persisted parent must be an object.")
    intent = plan["intent"]
    name = intent["key"].get("Name", intent["key"].get("FND_APP_DOCSEQ.Name"))
    require(root.get("Name") == name and re.fullmatch(r"[1-9][0-9]*", str(root.get("DocSequenceId", ""))), "Persisted parent identity is missing or different.")
    require("DeterminantType" in root and root["DeterminantType"] is None, "Persisted parent is not the qualified generic/null route.")
    after_children = child_snapshot(root)
    before_children = child_snapshot(before) if before is not None else {collection: {} for collection in COLLECTIONS}
    for collection in COLLECTIONS:
        for identifier, record in before_children[collection].items():
            require(after_children[collection].get(identifier) == record, "An existing REST child, its placement or its values changed.")
    child_rows = [child for records in after_children.values() for child in records.values()]
    if before is not None:
        require(str(root["DocSequenceId"]) == str(before["DocSequenceId"]), "An update/assignment replaced the parent identity.")
        for field in ("CreatedBy", "CreationDate"):
            require(field in before and field in root and root[field] == before[field], "Original creation metadata was not preserved.")
        allowed = {"links", "@context", "DocSequenceId", "LastUpdatedBy", "LastUpdateDate", "LastUpdateLogin"} | set(COLLECTIONS)
        if plan["entity"] == ROOT:
            allowed |= set(intent["values"])
        for field, value in before.items():
            if field not in allowed:
                require(field in root and root[field] == value, "An unrequested parent REST business field changed or disappeared.")
    if plan["entity"] == ROOT:
        for field, expected in intent["values"].items():
            require(field in root, "A requested REST field is absent; absence is not null.")
            actual = root[field]
            require((date_value(actual) == date_value(expected)) if field in {"StartDate", "EndDate"} else str(actual) == expected, "Requested REST value differs from intent.")
        if plan["action"] == "create-sequence":
            require(not child_rows, "Root-only create unexpectedly has assignments.")
            if "EndDate" not in intent["values"]:
                require("EndDate" in root and root["EndDate"] in (None, ""), "Expected an open-ended root; absent REST properties are not null.")
        else:
            require(after_children == before_children, "An update has an unexpected REST child addition/removal, including another route.")
    else:
        require(before is not None, "Assignment verification needs original parent readback.")
        for field in ("StartDate", "EndDate"):
            require(field in before and field in root and root[field] == before[field], "Assignment changed the parent dates.")
        key = intent["key"]
        matches = {}
        for child in child_rows:
            required = {"DocSequenceAssignmentId", "CategoryCode", "CategoryApplicationId", "MethodCode", "DeterminantValue", "StartDate", "EndDate"}
            require(required <= set(child), "A child verification property is absent.")
            scalar = lambda value: "" if value is None else str(value)
            if (child["CategoryCode"] == key["CategoryCode"] and scalar(child["CategoryApplicationId"]) == key["ApplicationId"]
                    and scalar(child["MethodCode"]) == key["MethodCode"] and scalar(child["DeterminantValue"]) == key["DeterminantValue"]
                    and date_value(child["StartDate"]) == date_value(key["StartDate"])):
                require(date_value(child["EndDate"]) == date_value(intent["values"]["EndDate"]), "Child persisted EndDate differs.")
                identifier = str(child["DocSequenceAssignmentId"])
                require(re.fullmatch(r"[1-9][0-9]*", identifier), "The new child lacks a system identity.")
                matches[identifier] = child
        prior = {str(item["DocSequenceAssignmentId"]) for collection in COLLECTIONS for item in complete_page(before[collection])}
        require(len(matches) == 1 and not (set(matches) & prior), "Expected one new exact child identity, never an existing or ambiguous match.")
        new_id = next(iter(matches))
        for collection in COLLECTIONS:
            expected_ids = set(before_children[collection]) | ({new_id} if collection == "assignments" else set())
            require(set(after_children[collection]) == expected_ids, "Unexpected new REST child or placement outside the qualified generic assignment route.")
    return root


def reconcile(plan, candidate_path, export_path, after_response):
    validate_candidate(plan, candidate_path)
    _, baseline = source_pair(plan)
    persisted = package(export_path)
    require((persisted["environment"], persisted["release"]) == (baseline["environment"], baseline["release"]), "Verification export is from another environment/release.")
    require(same_schema(persisted, baseline), "Verification schema differs; review the changed contract.")
    intent, entity = plan["intent"], plan["entity"]
    identity = row_key(entity, intent["key"])
    for name in KEYS:
        previous, current = index(baseline, name), index(persisted, name)
        addition = {identity} if name == entity and plan["action"] != "update-sequence" else set()
        require(set(current) == set(previous) | addition, "The fresh export has an unexpected entity key-set delta; stop and attribute/review every added or removed row.")
        for key, row in previous.items():
            require(key in current, "A baseline row disappeared.")
            target_update = name == entity and key == identity and plan["action"] == "update-sequence"
            parent_context = name == ROOT and entity == CHILD and key == (intent["key"]["FND_APP_DOCSEQ.Name"],)
            if target_update or parent_context:
                for field in row:
                    permitted = {"LastUpdatedBy", "LastUpdateDate", "LastUpdateLogin"} | (set(intent["values"]) if target_update else set())
                    if field not in permitted:
                        require(current[key][field] == row[field], "An unrequested target business field changed.")
            else:
                require(current[key] == row, "An unrelated baseline row changed.")
    target = index(persisted, entity).get(identity)
    require(target is not None, "The requested target is absent from the fresh export.")
    for field, value in intent["values"].items():
        require(target[field] == value, "Persisted CSV value differs from requested transport value.")
    parent_name = intent["key"].get("Name", intent["key"].get("FND_APP_DOCSEQ.Name"))
    before_children = {row_key(CHILD, row) for row in baseline["rows"][CHILD] if row["FND_APP_DOCSEQ.Name"] == parent_name}
    after_children = {row_key(CHILD, row) for row in persisted["rows"][CHILD] if row["FND_APP_DOCSEQ.Name"] == parent_name}
    require(after_children == before_children | ({identity} if entity == CHILD else set()), "The target parent has unrequested new or missing assignments.")
    if plan["action"] == "create-sequence" and "EndDate" not in intent["values"]:
        require(target["EndDate"] == "", "Expected open-ended sequence CSV state was not preserved.")
    before = parent_readback(intent, baseline, absent=plan["action"] == "create-sequence")
    root = verify_rest(plan, before, after_response)
    return {"status": "PASS", "task": TASK, "candidateSha256": digest(candidate_path), "exportSha256": digest(export_path),
            "verification": "CSV requested values, complete REST identity, original creation metadata and baseline preservation passed.",
            "observedTargetAudit": {field: {"csv": index(persisted, ROOT)[(root["Name"],)][field], "rest": root[field] if field in root else {"notAdvertised": True}} for field in sorted(AUDIT)},
            "observedOmittedRootFields": {field: {"csv": index(persisted, ROOT)[(root["Name"],)][field],
                 "rest": root[field] if field in root else {"notAdvertised": True}} for field in (set(baseline["schemas"][ROOT]["headers"]) - set(intent["values"]) - {"Name"})} if plan["action"] == "create-sequence" else {}}


def project_path(path, project, *, existing=False):
    root = Path(project).resolve(strict=True)
    repository = Path(__file__).resolve().parents[6]
    require(root.parent == (repository / "project").resolve(strict=True), "Select a project directly under this installation's project directory.")
    require(all((root / folder).is_dir() for folder in ("exports", "blueprints", "decisions", "state")) and root.name != "_template", "Select an existing implementation project workspace.")
    selected = Path(path).resolve(strict=existing)
    require(selected.is_relative_to(root), "Artifacts must stay inside the selected project workspace.")
    if not existing:
        require(not selected.exists(), "Never overwrite an existing project artifact.")
    return selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    for name in ("inspect", "plan", "build", "validate", "reconcile"):
        command = commands.add_parser(name)
        command.add_argument("--project", required=True)
        command.add_argument("--output", required=True)
        if name == "inspect":
            command.add_argument("--package", required=True)
        elif name == "plan":
            command.add_argument("--template", required=True)
            command.add_argument("--baseline", required=True)
            command.add_argument("--intent", required=True)
        else:
            command.add_argument("--plan", required=True)
        if name == "build":
            command.add_argument("--confirmation", required=True, help="Actual standalone confirmation record for this plan; does not authorize import")
        if name in {"validate", "reconcile"}:
            command.add_argument("--candidate", required=True)
        if name == "reconcile":
            command.add_argument("--export", required=True)
            command.add_argument("--after-readback", required=True)
    args = parser.parse_args()
    try:
        output = project_path(args.output, args.project)
        output.parent.mkdir(parents=True, exist_ok=True)
        if args.command == "inspect":
            value = package(project_path(args.package, args.project, existing=True))
            result = {"task": TASK, "sourceSha256": value["sha256"], "environmentFingerprint": environment_fingerprint(value["environment"]),
                      "release": value["release"], "rowCounts": {entity: len(rows) for entity, rows in value["rows"].items()}}
        elif args.command == "plan":
            template = project_path(args.template, args.project, existing=True)
            baseline = project_path(args.baseline, args.project, existing=True)
            intent = read_json(project_path(args.intent, args.project, existing=True))
            require(isinstance(intent, dict) and isinstance(intent.get("evidence"), dict), "The intent must include evidence references.")
            for ref in intent["evidence"].values():
                require(isinstance(ref, dict) and isinstance(ref.get("path"), str), "Evidence needs a project artifact path.")
                project_path(ref["path"], args.project, existing=True)
            result = make_plan(template, baseline, intent, Path(__file__).resolve().parents[1])
        else:
            plan = read_json(project_path(args.plan, args.project, existing=True))
            for ref in list(plan["sources"].values()) + list(plan["intent"]["evidence"].values()):
                project_path(ref["path"], args.project, existing=True)
            task_plan(Path(__file__).resolve().parents[1])
            if args.command == "build":
                require(plan.get("changeRequired") is True, "Requested values already match; no candidate or import is needed.")
                confirmation = read_json(project_path(args.confirmation, args.project, existing=True))
                require(confirmation.get("reply") == "confirm" and confirmation.get("planSha256") == hashlib.sha256(canonical(plan)).hexdigest()
                        and confirmation.get("source") == "actual-user-input" and confirmation.get("messageReference"), "Actual standalone confirmation must bind this exact plan; this is not import approval.")
                template, baseline = source_pair(plan)
                write_package(template, baseline, intended_rows(plan, baseline), output)
                validate_candidate(plan, output)
                print(json.dumps({"status": "BUILT_NOT_APPROVED_FOR_IMPORT", "sha256": digest(output)}))
                return 0
            candidate = project_path(args.candidate, args.project, existing=True)
            if args.command == "validate":
                result = validate_candidate(plan, candidate)
            else:
                exported = project_path(args.export, args.project, existing=True)
                response = read_json(project_path(args.after_readback, args.project, existing=True))
                result = reconcile(plan, candidate, exported, response)
        write_json_exclusive(output, result)
        print(json.dumps({"status": "COMPLETE", "artifactSha256": digest(output), "liveCalls": 0}))
        return 0
    except (OSError, ValueError, KeyError, TypeError, zipfile.BadZipFile, ET.ParseError) as exc:
        print(json.dumps({"status": "BLOCKED", "failureClass": "input_validation", "message": str(exc), "liveCalls": 0}))
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
