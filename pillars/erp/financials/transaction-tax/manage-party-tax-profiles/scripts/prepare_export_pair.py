#!/usr/bin/env python3
"""Prepare task-owned inputs from an FSM data ZIP and HTML .xls spec reports.

Offline only: no target lookup, candidate creation, upload, or Fusion mutation.
"""
from __future__ import annotations

import argparse
import copy
import hashlib
from html.parser import HTMLParser
import io
import json
from pathlib import Path, PurePosixPath
import sys
from typing import Any
from xml.etree import ElementTree as ET
import zipfile

import fsm_task_adapter as adapter


TASK = "ORA_ZX_MANAGE_PARTY_TAX_PROFILES"
METADATA = "ASM_SETUP_CSV_METADATA.xml"
ENTITIES = {"BU": "ZX_BUSINESS_UNIT_TAX_PROFILE", "LE": "ZX_LEGAL_ENTITY_TAX_PROFILE"}
REPORT_COLUMNS = ["Column Name", "Label", "Alternate Key", "Required", "Type", "Length", "Additional Details"]
PRIMITIVES = {"string", "date", "datetime", "timestamp", "long", "integer", "int", "short", "byte", "decimal", "number", "double", "float", "boolean"}


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _json(path: Path, value: Any) -> None:
    adapter._write_json(path, value)


class _ReportRows(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.rows: list[list[str]] = []
        self.row: list[str] | None = None
        self.cell: list[str] | None = None
        self.ignored = 0

    def handle_starttag(self, tag: str, attrs: Any) -> None:
        if tag in {"script", "style"}:
            self.ignored += 1
        elif not self.ignored and tag == "tr":
            self.row = []
        elif not self.ignored and tag in {"td", "th"} and self.row is not None:
            self.cell = []

    def handle_data(self, value: str) -> None:
        if self.cell is not None and not self.ignored:
            self.cell.append(value)

    def handle_endtag(self, tag: str) -> None:
        if tag in {"script", "style"} and self.ignored:
            self.ignored -= 1
        elif not self.ignored and tag in {"td", "th"} and self.cell is not None:
            assert self.row is not None
            self.row.append(" ".join("".join(self.cell).split()))
            self.cell = None
        elif not self.ignored and tag == "tr" and self.row is not None:
            if self.row:
                self.rows.append(self.row)
            self.row = None


class _Source:
    def __init__(self, path: Path) -> None:
        self.path = path.resolve()
        if path.stat().st_size > adapter.MAX_TOTAL_BYTES:
            raise adapter.AdapterError(f"Input ZIP is too large: {path.name}.")
        self.raw = adapter._read_bytes(path)
        if len(self.raw) > adapter.MAX_TOTAL_BYTES:
            raise adapter.AdapterError(f"Input ZIP is too large: {path.name}.")
        self.archive = zipfile.ZipFile(io.BytesIO(self.raw))
        self.members: dict[str, list[zipfile.ZipInfo]] = {}
        seen: set[str] = set()
        self.read_total = 0
        for info in adapter._safe_zip_infos(self.archive, allow_directories=True):
            if info.filename in seen:
                raise adapter.AdapterError(f"Duplicate ZIP member in {path.name}: {info.filename}.")
            seen.add(info.filename)
            parts = PurePosixPath(info.filename).parts
            if info.is_dir() or any(part.casefold() in {"__macosx", "_macosx"} for part in parts):
                continue
            self.members.setdefault(PurePosixPath(info.filename).name.casefold(), []).append(info)

    def read(self, member: str) -> tuple[bytes, zipfile.ZipInfo]:
        matches = self.members.get(member.casefold(), [])
        if len(matches) != 1 or PurePosixPath(matches[0].filename).name != member:
            raise adapter.AdapterError(f"Expected one exact {member} member in {self.path.name}.")
        info = matches[0]
        if info.flag_bits & 1 or info.file_size > adapter.MAX_MEMBER_BYTES:
            raise adapter.AdapterError(f"Encrypted or oversized member: {member}.")
        if info.file_size / max(1, info.compress_size) > adapter.MAX_COMPRESSION_RATIO:
            raise adapter.AdapterError(f"Unsafe compression ratio for {member}.")
        self.read_total += info.file_size
        if self.read_total > adapter.MAX_TOTAL_BYTES:
            raise adapter.AdapterError("Selected ZIP members exceed the adapter size limit.")
        raw = self.archive.read(info)
        clone = copy.copy(info)
        clone.filename = member
        return raw, clone


def _report_columns(raw: bytes, member: str) -> list[dict[str, str]]:
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeError as error:
        raise adapter.AdapterError(f"{member} must be the FSM HTML .xls report, not a binary workbook.") from error
    parser = _ReportRows()
    parser.feed(text)
    header_positions = [i for i, row in enumerate(parser.rows) if row == REPORT_COLUMNS]
    if len(header_positions) != 1:
        raise adapter.AdapterError(f"{member} lacks one unambiguous FSM column-specification table.")
    start = header_positions[0]
    expected_csv = member.removesuffix(".xls") + ".csv"
    if not any(expected_csv in row for row in parser.rows[:start]):
        raise adapter.AdapterError(f"{member} does not identify {expected_csv}.")
    rows = parser.rows[start + 1:]
    if not rows or any(len(row) != len(REPORT_COLUMNS) for row in rows):
        raise adapter.AdapterError(f"{member} has malformed column-specification rows.")
    return [dict(zip(REPORT_COLUMNS, row)) for row in rows]


def prepare_pair(
    data_export: Path, template_report: Path, environment: str, work_dir: Path,
    *, entities: list[str] | None = None, expected_release: str | None = None,
    contract_path: Path | None = None,
) -> dict[str, Any]:
    """Validate both sources, then publish immutable derived inputs in a new directory."""
    if work_dir.exists() or work_dir.is_symlink():
        raise adapter.AdapterError("Use a new work directory; existing run evidence is never overwritten.")
    if not environment.strip():
        raise adapter.AdapterError("Expected ProcessEnv is required.")
    source_contract = adapter._load_contract(contract_path or adapter._default_contract_path())
    if source_contract["task"]["code"] != TASK:
        raise adapter.AdapterError("This helper supports only Manage Party Tax Profiles.")
    requested = entities or list(ENTITIES)
    if len(requested) != len(set(requested)) or any(value not in ENTITIES for value in requested):
        raise adapter.AdapterError("Select BU, LE, or both once each.")
    names = {ENTITIES[value] for value in requested}
    contract = copy.deepcopy(source_contract)
    contract["package"]["entities"] = [e for e in contract["package"]["entities"] if e["name"] in names]
    if {e["name"] for e in contract["package"]["entities"]} != names:
        raise adapter.AdapterError("Task contract does not define the selected BU/LE scope.")
    data, report = _Source(data_export), _Source(template_report)
    metadata, metadata_info = data.read(METADATA)
    root = ET.fromstring(metadata)
    identity = {field: adapter._first_xml_text(root, field) for field in
                ("ObjectShortName", "ProcessEnv", "ProcessRelease", "ProcessType", "ProcessStatus", "ProcessName", "ESSRequestId")}
    if identity["ObjectShortName"] != TASK or identity["ProcessEnv"] != environment.strip():
        raise adapter.AdapterError("Data export task or target ProcessEnv does not match the requested context.")
    if not identity["ProcessRelease"] or (expected_release and identity["ProcessRelease"] != expected_release):
        raise adapter.AdapterError("Data export release is missing or differs from the expected release.")
    if identity["ProcessType"].upper() != "EXPORT":
        raise adapter.AdapterError("The data ZIP must identify an FSM EXPORT process.")
    if identity["ProcessStatus"].upper() not in {"COMPLETED", "SUCCESS", "SUCCEEDED", "COMPLETED_SUCCESSFULLY"}:
        raise adapter.AdapterError("A clean completed data export is required; assess partial/warning exports through Scoped export readiness and their ProcessLog.")
    object_contracts = adapter._metadata_object_contracts(root, names)
    members: dict[str, tuple[bytes, bytes, zipfile.ZipInfo]] = {}
    bindings, checks = [], []
    for entity in contract["package"]["entities"]:
        member = entity["member"]
        raw, info = data.read(member)
        headers, rows = adapter._decode_csv(raw, member)
        if headers != entity["headers"]:
            raise adapter.AdapterError(f"Unsupported CSV header/order change in {member}.")
        report_member = member.removesuffix(".csv") + ".xls"
        definitions = _report_columns(report.read(report_member)[0], report_member)
        if [r["Column Name"] for r in definitions] != headers:
            raise adapter.AdapterError(f"Template report/header order differs for {member}.")
        actual = object_contracts.get(entity["name"])
        if actual is None or actual["nodePath"] != entity["nodePath"] or actual["nodeSequence"] != str(entity["nodeSequence"]):
            raise adapter.AdapterError(f"Metadata object/path/sequence differs for {member}.")
        nodes = [e for e in root.iter() if e.tag.rsplit("}", 1)[-1] == "MigrationProcessBusinessObjectCSVMetadataVORow"
                 and adapter._first_xml_text(e, "BusinessObjectShortName") == entity["name"]]
        attributes = [s.strip() for s in adapter._first_xml_text(nodes[0], "XmlAttributeList").split(",")]
        if len(attributes) != len(set(attributes)) or set(attributes) != set(headers):
            raise adapter.AdapterError(f"Metadata attributes differ from the CSV fields for {member}.")
        specs = {r["Column Name"]: r for r in definitions}
        for field in headers:
            actual_type = actual["types"].get(field, "")
            if not actual_type:
                raise adapter.AdapterError(f"{member} has missing metadata types. Retain this export as evidence; obtain a populated same-task export or use the existing verified-zero-row workflow without inventing metadata.")
            if actual_type != specs[field]["Type"] or actual_type.casefold() not in PRIMITIVES:
                raise adapter.AdapterError(f"Template report/metadata type mismatch for {member}.{field}.")
            previous = entity["types"].get(field, "")
            if previous and previous != actual_type:
                raise adapter.AdapterError(f"Source-reviewed concrete type changed for {member}.{field}.")
            if not previous and field in entity.get("createFields", {}) and actual_type != "string":
                raise adapter.AdapterError(f"Unknown create-field type requires source review: {member}.{field}.")
            constraint = entity.get("fieldConstraints", {}).get(field, {})
            if field in entity.get("createFields", {}) and "maxLength" in constraint:
                if specs[field]["Length"] != str(constraint["maxLength"]):
                    raise adapter.AdapterError(f"Source-reviewed create-field length changed for {member}.{field}.")
            if not previous:
                entity["types"][field] = actual_type
                bindings.append({"entity": entity["name"], "field": field, "before": previous, "after": actual_type})
        header = raw.splitlines(keepends=True)[0]
        if adapter._decode_csv(header, member) != (headers, []):
            raise adapter.AdapterError(f"Cannot preserve an exact header-only schema for {member}.")
        members[member] = raw, header, info
        checks.append({"member": member, "headerCount": len(headers), "rowCount": len(rows),
                       "reportMember": report_member, "reportMatches": True, "metadataMatches": True})
    scopes = [
        {"businessObject": adapter._first_xml_text(e, "BusinessObjectShortName"),
         "attribute": adapter._first_xml_text(e, "ScopeValueBoAttributeId"),
         "value": adapter._first_xml_text(e, "ScopeValueBoAttributeValue")}
        for e in root.iter() if e.tag.rsplit("}", 1)[-1] == "MigrationProcessScopeValueCSVMetadataVORow"
    ]
    data.archive.close()
    report.archive.close()
    work_dir = adapter._new_run_directory(work_dir)
    staging = work_dir
    try:
        for filename, header_only in (("scoped-current.zip", False), ("report-confirmed-schema.zip", True)):
            buffer = io.BytesIO()
            with zipfile.ZipFile(buffer, "w") as output:
                output.writestr(copy.copy(metadata_info), metadata)
                for member, (raw, header, info) in members.items():
                    # ZipFile mutates ZipInfo CRC and sizes; each archive needs its own copy.
                    output.writestr(copy.copy(info), header if header_only else raw)
            adapter._write_new_bytes(staging / filename, buffer.getvalue())
        schema = adapter._read_package(staging / "report-confirmed-schema.zip", contract)
        baseline = adapter._read_package(staging / "scoped-current.zip", contract)
        adapter._validate_source_pair(contract, schema, baseline)
        contract["package"]["schemaFingerprint"] = adapter._schema_fingerprint(contract, schema)
        _json(staging / "runtime-contract.json", contract)
        # Preserve the read bytes, not a second possibly changed read of the source files.
        adapter._write_new_bytes(staging / "source-data.zip", data.raw)
        adapter._write_new_bytes(staging / "source-template-report.zip", report.raw)
        result = {
            "status": "READY_FOR_TASK_VALIDATION", "taskCode": TASK, "metadata": identity,
            "sources": {role: {"path": str(source.path), "sha256": _sha(source.raw)}
                        for role, source in (("data", data), ("templateReport", report))},
            "scopeCriteria": scopes, "absenceEvaluated": False,
            "selectedEntities": [e["name"] for e in contract["package"]["entities"]],
            "schemaChecks": checks, "typeBindings": bindings,
            "schemaFingerprint": contract["package"]["schemaFingerprint"],
            "metadataSha256": _sha(metadata), "metadataPreserved": True,
            "businessRulesChanged": False,
            "outputs": {key: str(work_dir / filename) for key, filename in
                        (("baseline", "scoped-current.zip"), ("schema", "report-confirmed-schema.zip"),
                         ("contract", "runtime-contract.json"), ("provenance", "provenance.json"))},
            "nextAction": "Resolve identity and compatible export scope, check target absence, then use the normal task adapter and Data Loader Task Hook/approval. This preparation does not create or import a PTP.",
        }
        for filename in ("scoped-current.zip", "report-confirmed-schema.zip"):
            with zipfile.ZipFile(io.BytesIO(adapter._read_bytes(staging / filename))) as check:
                if check.testzip() is not None:
                    raise adapter.AdapterError(f"Derived archive integrity failed: {filename}.")
        # Publish READY only after every derived file passes. On failure retain
        # the private run directory for diagnosis; it has no ready provenance.
        _json(staging / "provenance.json", result)
        return result
    except BaseException:
        raise


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-export", type=Path, required=True)
    parser.add_argument("--template-report", type=Path, required=True)
    parser.add_argument("--environment", required=True, help="Exact target ProcessEnv code, not a login alias.")
    parser.add_argument("--work-dir", type=Path, required=True, help="New directory for derived run inputs.")
    parser.add_argument("--entity", choices=sorted(ENTITIES), action="append", dest="entities")
    parser.add_argument("--expected-release")
    parser.add_argument("--contract", type=Path, dest="contract_path")
    parser.add_argument('--workspace-root', type=Path, help='Constrain generated files to the selected project workspace.')
    args = parser.parse_args()
    workspace_root = vars(args).pop('workspace_root')
    with adapter.output_boundary(workspace_root):
        return execute_command(args)


def execute_command(args):
    try:
        result = prepare_pair(**vars(args))
    except (adapter.AdapterError, OSError, ValueError, ET.ParseError, zipfile.BadZipFile, RuntimeError) as error:
        print(json.dumps({"status": "BLOCKED", "stage": "prepare-export-pair", "message": str(error)}), file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
