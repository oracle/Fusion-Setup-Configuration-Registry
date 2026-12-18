"""Read qualified assignment FSM packages; no writes, network or import approval.

Native structures are in references/*contract*.json. An exported
snapshot is filtered by the source service and never certifies complete history.
"""
from __future__ import annotations

import csv
from datetime import datetime
import hashlib
import io
import json
import os
from pathlib import Path
import stat
import xml.etree.ElementTree as ET
import zipfile

from assignment_semantics import AssignmentError, identity, validate_assignment


class PackageError(ValueError):
    """Package/evidence failure, not a classification of a Fusion API failure."""


CONTRACT = Path(__file__).resolve().parents[1] / "references/package-contract.json"
PARENT = "EXM_RCPT_MANAGEMENT_RULE.csv"
CHILD = "ORA_EXM_RCPT_MANAGEMENT_RULE_ASSIGN.csv"
MAX_PACKAGE_BYTES = 20 * 1024 * 1024


def _read_native_export(path):
    """Read one explicit native export, bounded before allocating its contents.

    The workflow selects approved project exports. Reject linked/traversing
    paths and special files here as well; never extract an archive to disk.
    Parent-directory concurrency remains a trusted-workspace assumption.
    """
    source = Path(path).absolute()
    if ".." in source.parts or any(p.is_symlink() for p in (source, *source.parents)):
        raise PackageError("Use native export paths without symlinks or traversal.")
    try:
        fd = os.open(source, os.O_RDONLY | os.O_NONBLOCK | getattr(os, "O_NOFOLLOW", 0))
        with os.fdopen(fd, "rb") as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode):
                raise PackageError("Native export must be a regular file.")
            if info.st_size > MAX_PACKAGE_BYTES:
                raise PackageError("Package exceeds the 20 MB local inspection limit.")
            raw = stream.read(MAX_PACKAGE_BYTES + 1)
            if len(raw) > MAX_PACKAGE_BYTES:
                raise PackageError("Package exceeds the 20 MB local inspection limit.")
            return raw
    except OSError as exc:
        raise PackageError("Native export could not be read as a regular file.") from exc


def _date(value, field):
    if not value:
        return ""
    try:
        parsed = datetime.strptime(value, "%Y/%m/%d").date()
    except ValueError as exc:
        raise PackageError(f"{field} must use native YYYY/MM/DD dates.") from exc
    if parsed.strftime("%Y/%m/%d") != value:
        raise PackageError(f"{field} must use native YYYY/MM/DD dates.")
    return parsed.isoformat()


def _rows(content, filename, expected_headers):
    try:
        reader = csv.reader(io.StringIO(content.decode("utf-8-sig"), newline=""), strict=True)
        headers = next(reader)
        if headers != expected_headers:
            raise PackageError(f"{filename}: headers differ from the qualified template.")
        rows = []
        for values in reader:
            if len(values) != len(headers):
                raise PackageError(f"{filename}: record has a different field count.")
            rows.append(dict(zip(headers, values)))
        return rows
    except (UnicodeError, csv.Error, StopIteration) as exc:
        raise PackageError(f"{filename}: unreadable UTF-8 CSV or missing header.") from exc


def read_package(path, *, environment, template=False, family="RECEIPT"):
    """Validate a completed same-environment export and retain original values.

    Caller chooses the target explicitly. Template mode requires header-only
    CSVs. Neither successful validation nor metadata is an import receipt.
    """
    return _inspect_package(_read_native_export(path), environment=environment,
                            template=template, family=family)


def _inspect_package(raw, *, environment, template=False, family="RECEIPT"):
    """Inspect the same immutable bytes later used for candidate preservation."""
    if not isinstance(environment, str) or not environment.strip():
        raise PackageError("The selected environment is required.")
    if type(template) is not bool:
        raise PackageError("Template mode must be a Boolean.")
    if family == "RECEIPT":
        contract = json.loads(CONTRACT.read_text(encoding="utf-8"))
    else:
        contracts = json.loads((CONTRACT.parent / "assignment-family-contracts.json").read_text(encoding="utf-8"))
        if not isinstance(family, str) or family not in contracts["families"]:
            raise PackageError("Unsupported assignment family.")
        contract = dict(contracts["families"][family], metadata_file="ASM_SETUP_CSV_METADATA.xml")
    try:
        if len(raw) > MAX_PACKAGE_BYTES:
            raise PackageError("Package exceeds the 20 MB local inspection limit.")
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            entries = archive.infolist()
            expected = {*contract["files"], contract["metadata_file"]}
            names = [item.filename for item in entries]
            if len(names) != len(set(names)) or set(names) != expected:
                raise PackageError("Package must contain exactly the qualified native CSVs and metadata at its root.")
            if sum(item.file_size for item in entries) > 20 * 1024 * 1024:
                raise PackageError("Expanded package exceeds the 20 MB local inspection limit.")
            for item in entries:
                if item.flag_bits & 1 or stat.S_ISLNK(item.external_attr >> 16):
                    raise PackageError("Encrypted or symbolic-link archive members are unsupported.")
                if item.file_size > 20 * 1024 * 1024:
                    raise PackageError("Archive member exceeds the 20 MB local inspection limit.")
            contents = {name: archive.read(name) for name in names}
    except (OSError, zipfile.BadZipFile, RuntimeError) as exc:
        raise PackageError("Package could not be read as a supported ZIP.") from exc
    xml = contents[contract["metadata_file"]]
    if b"\x00" in xml or b"<!DOCTYPE" in xml.upper() or b"<!ENTITY" in xml.upper():
        raise PackageError("Metadata declarations with external entities are unsupported.")
    try:
        root = ET.fromstring(xml)
    except ET.ParseError as exc:
        raise PackageError("Package metadata is malformed XML.") from exc
    metadata_rows = root.findall("MigrationProcessCSVMetadataVORow")
    if root.tag != "MigrationProcessCSVMetadataVO" or len(metadata_rows) != 1:
        raise PackageError("Package requires one native process metadata row.")
    metadata = metadata_rows[0]
    required = {"ObjectShortName": contract["task_code"], "ObjectType": "TASK",
                "ProcessEnv": environment, "ProcessStatus": "COMPLETED", "ProcessType": "EXPORT"}
    if any(metadata.findtext(key) != value for key, value in required.items()):
        raise PackageError("Metadata task, environment, operation or completion status does not match.")
    for field in ("ProcessRelease", "ProcessDate", "ProcessStartDate", "ProcessEndDate"):
        if not (metadata.findtext(field) or "").strip():
            raise PackageError(f"Metadata {field} is required.")
    objects = metadata.findall(".//MigrationProcessBusinessObjectCSVMetadataVORow")
    if len(objects) != len(contract["files"]):
        raise PackageError("Metadata business object count does not match the template.")
    object_map = {row.findtext("BusinessObjectShortName"): row for row in objects}
    if len(object_map) != len(objects):
        raise PackageError("Metadata has ambiguous business object identities.")
    # Fusion can renumber this metadata inventory on a fresh export. The
    # qualified XML path and parent headers define relationships; a sequence
    # number is not a stable per-object key. Preserve the original metadata.
    sequences = [row.findtext("NodeSequence") for row in objects]
    if set(sequences) != {str(n) for n in range(1, len(objects) + 1)}:
        raise PackageError("Metadata node sequences must be unique consecutive positive integers.")
    rows = {}
    for name, spec in contract["files"].items():
        obj = object_map.get(name[:-4])
        if obj is None or any(obj.findtext(key) != value for key, value in {
            "XmlNodePath": spec["xml_node_path"],
            "XmlAttributeList": ",".join(spec["xml_attributes"]),
            "XmlAttributeTypeList": ",".join(spec["xml_types"]),
        }.items()):
            raise PackageError(f"{name}: metadata fields or parent/child path differ from the template.")
        rows[name] = _rows(contents[name], name, spec["headers"])
        if template and rows[name]:
            raise PackageError("Template CSVs must contain headers only.")
    if family != "RECEIPT":
        assignments = _family_assignments(rows, contract)
        return {"task_code": contract["task_code"], "environment": environment,
                "release": metadata.findtext("ProcessRelease"),
                "exported_at": metadata.findtext("ProcessEndDate"),
                "sha256": hashlib.sha256(raw).hexdigest(), "template": template,
                "rows": rows, "assignments": assignments, "complete_history": False}
    parents = {}
    for row in rows[PARENT]:
        name = row["Name"]
        if not name.strip() or name in parents:
            raise PackageError("Receipt rule parent names must be nonblank and unique.")
        parents[name] = row
    assignments = []
    seen = set()
    for row in rows[CHILD]:
        if row["RuleSetType"] != "RECEIPT":
            raise PackageError("The receipt task package cannot contain another assignment family.")
        parent_name = row[contract["parent_reference_field"]]
        if parent_name not in parents or row["RuleName"] != parent_name:
            raise PackageError("Assignment must resolve its exact receipt-rule parent.")
        normalized = {field: row[field] for field in ("BuName", "RuleName", "RuleSetType")}
        for field in ("EffectiveStartDate", "EffectiveEndDate"):
            normalized[field] = _date(row[field], field)
        try:
            validate_assignment(normalized)
            key = identity(normalized)
        except AssignmentError as exc:
            raise PackageError(str(exc)) from exc
        if key in seen:
            raise PackageError("Duplicate assignment identities make the baseline ambiguous.")
        seen.add(key)
        assignments.append(normalized)
    return {"task_code": contract["task_code"], "environment": environment,
            "release": metadata.findtext("ProcessRelease"),
            "exported_at": metadata.findtext("ProcessEndDate"),
            "sha256": hashlib.sha256(raw).hexdigest(), "template": template,
            "rows": rows, "assignments": assignments, "complete_history": False}


def _family_assignments(rows, contract):
    """Inspect all retained families/parents in a service package, without writes.

    Related objects stay preservation evidence. Presence does not add mutation
    scope. Blank AUDIT_RULE BuName is a source-qualified all-BU baseline value,
    not an intake default or authorization to create a global assignment.
    """
    for filename, spec in contract["files"].items():
        parent_fields = {}
        for header in spec["headers"]:
            if "." in header:
                parent, field = header.rsplit(".", 1)
                parent_fields.setdefault(parent + ".csv", []).append((header, field))
        for parent, fields in parent_fields.items():
            if parent not in rows:
                raise PackageError("Native parent reference names an absent object.")
            keys = {}
            for row in rows[parent]:
                key = tuple(row[field] for _, field in fields)
                if any(field == "Name" and not row[field].strip() for _, field in fields) or key in keys:
                    raise PackageError("Native rule parent identities must be nonblank and unique.")
                keys[key] = row
            for row in rows[filename]:
                key = tuple(row[header] for header, _ in fields)
                if key not in keys:
                    raise PackageError("Assignment or rule child must resolve its exact native parent.")
    contracts = json.loads((CONTRACT.parent / "assignment-family-contracts.json").read_text(encoding="utf-8"))["families"]
    assignments, seen = [], set()
    for kind, spec in contracts.items():
        filename = spec["assignment_object"] + ".csv"
        if filename not in rows:
            continue
        for row in rows[filename]:
            name = row[spec["rule_field"]]
            parent_header = spec["parent_object"] + ".Name"
            if row["RuleSetType"] != kind or not name.strip() or row[parent_header] != name:
                raise PackageError("Assignment type or rule name conflicts with its native parent contract.")
            bu = row["BuName"]
            if not bu.strip() and kind != "AUDIT_RULE":
                raise PackageError("This assignment family requires an exact Business Unit.")
            start = _date(row["EffectiveStartDate"], "EffectiveStartDate")
            end = _date(row["EffectiveEndDate"], "EffectiveEndDate")
            if not start or (end and end < start):
                raise PackageError("Assignment requires a start date and an end date on or after it.")
            key = bu, kind, start
            if key in seen:
                raise PackageError("Duplicate assignment identities make the baseline ambiguous.")
            seen.add(key)
            assignments.append({"BuName": bu, "RuleName": name, "RuleSetType": kind,
                                "EffectiveStartDate": start, "EffectiveEndDate": end})
    return assignments


def read_snapshot(template_path, baseline_path, *, environment, family="RECEIPT",
                  include_baseline_bytes=False):
    """Read the exact template and baseline together without elevating readiness."""
    if type(include_baseline_bytes) is not bool:
        raise PackageError("Baseline byte retention must be a Boolean.")
    template = read_package(template_path, environment=environment, template=True, family=family)
    raw = _read_native_export(baseline_path)
    baseline = _inspect_package(raw, environment=environment, family=family)
    if template["release"] != baseline["release"]:
        raise PackageError("Template and baseline releases differ; obtain compatible evidence.")
    result = {"template": template, "baseline": baseline, "import_ready": False}
    if include_baseline_bytes:
        result["baseline_bytes"] = raw
    return result
