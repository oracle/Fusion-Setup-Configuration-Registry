#!/usr/bin/env python3
"""Portable, data-driven FSM task adapter runtime.

This file is copied into a generated Nested task skill.  Task semantics live in
the adjacent e2e-adapter.json descriptor and ora-resource rule plan.  The
runtime performs offline package work only; it never connects to Fusion.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import importlib.util
import json
import os
import re
import sys
import tempfile
import zipfile
from dataclasses import dataclass
from contextlib import contextmanager
from contextvars import ContextVar
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path, PurePosixPath
from typing import Any
from xml.etree import ElementTree


SCHEMA_VERSION = "fscr-fsm-task-adapter-v1"
MAX_MEMBER_BYTES = 10 * 1024 * 1024
MAX_TOTAL_BYTES = 100 * 1024 * 1024
MAX_COMPRESSION_RATIO = 100
SUCCESS_STATUS = re.compile(r"COMPLETE|SUCCESS|SUCCEED", re.IGNORECASE)


class AdapterError(ValueError):
    """A safe, user-correctable adapter failure."""


def _sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _sha256_path(path: Path) -> str:
    return _sha256_bytes(path.read_bytes())


def _canonical_bytes(value: Any) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


def _read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise AdapterError(f"Cannot read valid JSON from {path}: {exc}") from exc


_OUTPUT_CAPABILITY = ContextVar("ato_output_capability", default=None)


def _open_directory(path: Path, *, create: bool = False) -> int:
    """Pin each directory component; never traverse a replaced symlink."""
    if os.open not in os.supports_dir_fd or not hasattr(os, "O_NOFOLLOW") or not hasattr(os, "O_DIRECTORY"):
        raise AdapterError("Secure descriptor-relative artifact publication is unavailable on this platform.")
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    descriptor = os.open(path.anchor, flags)
    try:
        for part in path.parts[1:]:
            if create:
                try:
                    os.mkdir(part, mode=0o700, dir_fd=descriptor)
                except FileExistsError:
                    pass
            child = os.open(part, flags, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = child
        return descriptor
    except BaseException:
        os.close(descriptor)
        raise


@contextmanager
def _artifact_root(root: Path, *, create: bool = False):
    approved = root.expanduser().resolve(strict=not create)
    descriptor = _open_directory(approved, create=create)
    token = _OUTPUT_CAPABILITY.set((approved, descriptor))
    try:
        yield approved
    finally:
        _OUTPUT_CAPABILITY.reset(token)
        os.close(descriptor)


@contextmanager
def _new_artifact(path: Path):
    capability = _OUTPUT_CAPABILITY.get()
    if capability is None:
        # Trusted Python callers explicitly approve their supplied output parent.
        with _artifact_root(path.parent, create=True):
            with _new_artifact(path.parent.resolve() / path.name) as stream:
                yield stream
        return
    root, root_fd = capability
    try:
        relative = path.absolute().relative_to(root)
    except ValueError as exc:
        raise AdapterError("Artifact escapes the approved output root.") from exc
    if not relative.parts or any(part in {"..", "."} for part in relative.parts):
        raise AdapterError("Invalid artifact path.")
    parent_fd = os.dup(root_fd)
    try:
        for part in relative.parts[:-1]:
            try:
                os.mkdir(part, mode=0o700, dir_fd=parent_fd)
            except FileExistsError:
                pass
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent_fd)
            os.close(parent_fd)
            parent_fd = child
        descriptor = os.open(relative.name, os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                             0o600, dir_fd=parent_fd)
        with os.fdopen(descriptor, "w+b") as stream:
            yield stream
    except OSError as exc:
        raise AdapterError(f"Cannot safely publish artifact {path}: {exc}") from exc
    finally:
        os.close(parent_fd)


def _write_json(path: Path, value: Any, *, replace: bool = False) -> None:
    payload = (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")
    if replace:
        if _OUTPUT_CAPABILITY.get() is not None:
            raise AdapterError("CLI artifacts cannot replace existing files.")
        # Explicit private fixture editing is not exposed through CLI arguments.
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(payload)
        return
    with _new_artifact(path) as stream:
        stream.write(payload)


def _semantic_validator():
    """Load this task's fixed sibling implementation, without module-name searching."""
    scripts = Path(__file__).resolve().parent
    helper = scripts / "application_tax_semantics.py"
    if helper.is_symlink() or helper.resolve().parent != scripts:
        raise AdapterError("Task semantic helper must be a contained regular sibling file.")
    spec = importlib.util.spec_from_file_location("_ato_local_semantics", helper)
    if spec is None or spec.loader is None:
        raise AdapterError("Task semantic helper cannot be loaded.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.validate_effective_row


def _prepare_cli_paths(args) -> bool:
    """Bind writes to a caller-approved root before reading request/package data."""
    capability = _OUTPUT_CAPABILITY.get()
    root = capability[0] if capability is not None else args.output_root.expanduser().resolve(strict=True)
    if not root.is_dir():
        raise AdapterError("Output root must be an existing approved directory.")
    output_names = [name for name in ("output", "blueprint_output", "preview_output", "requirements_output", "report")
                    if getattr(args, name, None) is not None]
    inputs = [getattr(args, name) for name in ("contract", "package", "template", "baseline", "request", "design", "blueprint", "requirements", "export", "before", "current", "forward_blueprint")
              if getattr(args, name, None) is not None]
    outputs = []
    for name in output_names:
        original = getattr(args, name).expanduser()
        if original.is_symlink():
            raise AdapterError("Output must not be a symbolic link.")
        destination = original.resolve()
        if not destination.is_relative_to(root):
            raise AdapterError("Output escapes the approved output root.")
        setattr(args, name, destination)
        outputs.append(destination)
    _validate_new_outputs(outputs, inputs)
    return args.report is not None


def _default_contract_path() -> Path:
    return Path(__file__).resolve().parents[1] / "e2e-adapter.json"


def _load_contract(path: Path) -> dict[str, Any]:
    contract = _read_json(path)
    if not isinstance(contract, dict):
        raise AdapterError("Adapter contract must be a JSON object.")
    if contract.get("schemaVersion") != SCHEMA_VERSION:
        raise AdapterError(
            f"Unsupported adapter schema: {contract.get('schemaVersion')!r}."
        )
    task = contract.get("task")
    package = contract.get("package")
    if not isinstance(task, dict) or not task.get("name") or not task.get("code"):
        raise AdapterError("Adapter contract lacks exact task identity.")
    if not isinstance(package, dict) or not package.get("entities"):
        raise AdapterError("Adapter contract lacks package entities.")
    if contract.get("normalization", {}).get("supportedOperations") != ["create"] or contract["normalization"].get("existingRecordPolicy") != "skip":
        raise AdapterError("Application Tax Options requires a create-only contract with existing-record skip policy.")
    return contract


def _entity_map(contract: dict[str, Any]) -> dict[str, dict[str, Any]]:
    return {entity["name"]: entity for entity in contract["package"]["entities"]}


def _safe_member_name(name: str) -> None:
    normalized = name.replace("\\", "/")
    pure = PurePosixPath(normalized)
    if pure.is_absolute() or ".." in pure.parts or normalized.startswith("/"):
        raise AdapterError(f"Unsafe ZIP member name: {name!r}.")


def _decode_csv(raw: bytes, member: str) -> tuple[list[str], list[dict[str, str]]]:
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise AdapterError(f"{member} is not UTF-8 CSV: {exc}") from exc
    try:
        reader = csv.reader(io.StringIO(text, newline=""))
        headers = next(reader, [])
        if (
            not headers
            or any(not str(header).strip() for header in headers)
            or len(set(headers)) != len(headers)
        ):
            raise AdapterError(f"{member} has blank or duplicate headers.")
        rows = []
        for number, values in enumerate(reader, start=2):
            if len(values) != len(headers):
                raise AdapterError(
                    f"{member} row {number} has {len(values)} CSV fields but the "
                    f"template header has {len(headers)}. Every row must serialize "
                    "one field per exact template header; trailing blanks require "
                    "explicit empty CSV fields."
                )
            rows.append(dict(zip(headers, values)))
    except csv.Error as exc:
        raise AdapterError(f"{member} is not valid CSV: {exc}") from exc
    return headers, rows


def _csv_bytes(headers: list[str], rows: list[dict[str, str]]) -> bytes:
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(
        stream,
        fieldnames=headers,
        extrasaction="raise",
        quoting=csv.QUOTE_ALL,
        lineterminator="\n",
    )
    writer.writeheader()
    for row in rows:
        writer.writerow(
            {
                header: "" if row.get(header, "") is None else str(row.get(header, ""))
                for header in headers
            }
        )
    return stream.getvalue().encode("utf-8")


def _first_xml_text(root: ElementTree.Element, local_name: str) -> str:
    for node in root.iter():
        if node.tag.rsplit("}", 1)[-1] == local_name:
            return "" if node.text is None else node.text.strip()
    return ""


@dataclass
class PackageData:
    path: Path
    archive_sha256: str
    member_names: list[str]
    member_bytes: dict[str, bytes]
    member_infos: dict[str, zipfile.ZipInfo]
    headers: dict[str, list[str]]
    rows: dict[str, list[dict[str, str]]]
    metadata: dict[str, str]
    object_contracts: dict[str, dict[str, Any]]


def _metadata_object_contracts(root: ElementTree.Element) -> dict[str, dict[str, Any]]:
    result: dict[str, dict[str, Any]] = {}
    for node in root.iter():
        if node.tag.rsplit("}", 1)[-1] != "MigrationProcessBusinessObjectCSVMetadataVORow":
            continue
        name = _first_xml_text(node, "BusinessObjectShortName")
        if not name:
            continue
        if name in result:
            raise AdapterError(f"Metadata contains duplicate business object {name}.")
        attributes = [
            value.strip()
            for value in _first_xml_text(node, "XmlAttributeList").split(",")
            if value.strip()
        ]
        types = [
            value.strip()
            for value in _first_xml_text(node, "XmlAttributeTypeList").split(",")
        ]
        if len(attributes) != len(types):
            raise AdapterError(
                f"Metadata object {name} has {len(attributes)} attributes and {len(types)} types."
            )
        result[name] = {
            "nodePath": _first_xml_text(node, "XmlNodePath"),
            "nodeSequence": _first_xml_text(node, "NodeSequence"),
            "types": dict(zip(attributes, types)),
        }
    return result


def _read_archive(path: Path) -> tuple[bytes, dict[str, bytes], dict[str, zipfile.ZipInfo]]:
    """Read either supported source format with the same ZIP safety limits."""
    try:
        archive_bytes = path.read_bytes()
        with zipfile.ZipFile(io.BytesIO(archive_bytes), "r") as archive:
            infos = archive.infolist()
            names = [info.filename for info in infos]
            total_size = 0
            for info in infos:
                _safe_member_name(info.filename)
                if info.is_dir():
                    raise AdapterError(f"Directory ZIP members are not allowed: {info.filename!r}.")
                if info.flag_bits & 0x1:
                    raise AdapterError(f"Encrypted ZIP members are not allowed: {info.filename!r}.")
                if info.file_size > MAX_MEMBER_BYTES:
                    raise AdapterError(f"ZIP member is too large: {info.filename!r}.")
                total_size += info.file_size
                if total_size > MAX_TOTAL_BYTES:
                    raise AdapterError("FSM ZIP expands beyond the allowed total size.")
                if info.file_size and info.file_size / max(info.compress_size, 1) > MAX_COMPRESSION_RATIO:
                    raise AdapterError(f"ZIP member compression ratio is unsafe: {info.filename!r}.")
            if len(names) != len(set(names)):
                raise AdapterError(f"{path.name} contains duplicate ZIP members.")
            member_bytes = {name: archive.read(name) for name in names}
            member_infos = {info.filename: info for info in infos}
    except (OSError, zipfile.BadZipFile, RuntimeError) as exc:
        if isinstance(exc, AdapterError):
            raise
        raise AdapterError(f"Cannot read FSM ZIP {path}: {exc}") from exc

    return archive_bytes, member_bytes, member_infos


def _read_package(path: Path, contract: dict[str, Any]) -> PackageData:
    archive_bytes, member_bytes, member_infos = _read_archive(path)
    names = list(member_bytes)
    expected = [contract["package"]["metadataMember"]] + [
        entity["member"] for entity in contract["package"]["entities"]
    ]
    if sorted(names) != sorted(expected):
        raise AdapterError(
            f"{path.name} members differ from the exact task contract; "
            f"expected {sorted(expected)}, found {sorted(names)}."
        )

    headers: dict[str, list[str]] = {}
    rows: dict[str, list[dict[str, str]]] = {}
    for entity in contract["package"]["entities"]:
        actual_headers, actual_rows = _decode_csv(
            member_bytes[entity["member"]], entity["member"]
        )
        if actual_headers != entity["headers"]:
            raise AdapterError(
                f"{entity['member']} header order differs from e2e-adapter.json."
            )
        headers[entity["name"]] = actual_headers
        rows[entity["name"]] = actual_rows

    metadata_member = contract["package"]["metadataMember"]
    try:
        root = ElementTree.fromstring(member_bytes[metadata_member])
    except ElementTree.ParseError as exc:
        raise AdapterError(f"Invalid {metadata_member}: {exc}") from exc
    metadata = {
        name: _first_xml_text(root, name)
        for name in (
            "ProcessName",
            "ProcessStatus",
            "ProcessEnv",
            "ProcessRelease",
            "ESSRequestId",
            "ObjectShortName",
        )
    }
    if metadata["ObjectShortName"] != contract["package"]["objectShortName"]:
        raise AdapterError(
            "Package ObjectShortName does not match the adapter task identity: "
            f"{metadata['ObjectShortName']!r}."
        )
    if not SUCCESS_STATUS.search(metadata["ProcessStatus"]):
        raise AdapterError(
            f"Package process status is not successful: {metadata['ProcessStatus']!r}."
        )
    if not metadata["ProcessEnv"] or not metadata["ProcessRelease"]:
        raise AdapterError("Package metadata must declare ProcessEnv and ProcessRelease.")
    object_contracts = _metadata_object_contracts(root)
    for entity in contract["package"]["entities"]:
        actual = object_contracts.get(entity["name"])
        if actual is None:
            raise AdapterError(
                f"Metadata lacks business object contract for {entity['name']}."
            )
        if actual["nodePath"] != entity["nodePath"]:
            raise AdapterError(
                f"Metadata node path for {entity['name']} is {actual['nodePath']!r}, expected {entity['nodePath']!r}."
            )
        expected_node_sequence = str(entity["nodeSequence"]).strip()
        actual_node_sequence = str(actual["nodeSequence"]).strip()
        if not re.fullmatch(r"[1-9][0-9]*", expected_node_sequence):
            raise AdapterError(
                f"Adapter node sequence for {entity['name']} must be a positive integer; "
                f"found {expected_node_sequence!r}."
            )
        if not re.fullmatch(r"[1-9][0-9]*", actual_node_sequence):
            raise AdapterError(
                f"Metadata node sequence for {entity['name']} must be a positive integer; "
                f"found {actual_node_sequence!r}."
            )
        if actual_node_sequence != expected_node_sequence:
            raise AdapterError(
                f"Metadata node sequence for {entity['name']} is {actual_node_sequence!r}, "
                f"expected {expected_node_sequence!r} from e2e-adapter.json."
            )
        for field, actual_type in actual["types"].items():
            if field not in entity["headers"]:
                raise AdapterError(
                    f"Metadata object {entity['name']} contains non-CSV attribute {field}."
                )
            if entity["types"].get(field, "") != actual_type:
                raise AdapterError(
                    f"Metadata type for {entity['name']}.{field} is {actual_type!r}, expected {entity['types'].get(field, '')!r}."
                )
    return PackageData(
        path=path,
        archive_sha256=_sha256_bytes(archive_bytes),
        member_names=names,
        member_bytes=member_bytes,
        member_infos=member_infos,
        headers=headers,
        rows=rows,
        metadata=metadata,
        object_contracts=object_contracts,
    )


def _schema_fingerprint(contract: dict[str, Any], package: PackageData) -> str:
    normalized = {
        "taskCode": contract["task"]["code"],
        "objectShortName": contract["package"]["objectShortName"],
        "metadataMember": contract["package"]["metadataMember"],
        "entities": [
            {
                "name": entity["name"],
                "member": entity["member"],
                "nodePath": package.object_contracts[entity["name"]]["nodePath"],
                "headers": package.headers[entity["name"]],
                "types": [
                    package.object_contracts[entity["name"]]["types"].get(field, "")
                    for field in package.headers[entity["name"]]
                ],
            }
            for entity in sorted(
                contract["package"]["entities"], key=lambda item: item["member"]
            )
        ],
    }
    return _sha256_bytes(_canonical_bytes(normalized))


def _validate_new_outputs(outputs: list[Path], inputs: list[Path]) -> None:
    resolved_outputs = [path.resolve() for path in outputs]
    resolved_inputs = {path.resolve() for path in inputs}
    if len(resolved_outputs) != len(set(resolved_outputs)):
        raise AdapterError("Output paths must be distinct.")
    for path in resolved_outputs:
        if path in resolved_inputs:
            raise AdapterError(f"Output path overlaps an input: {path}.")
        if path.exists():
            raise AdapterError(f"Refusing to overwrite existing output: {path}.")


def _validate_source_pair(
    contract: dict[str, Any], template: PackageData, baseline: PackageData
) -> None:
    if any(template.rows[entity["name"]] for entity in contract["package"]["entities"]):
        raise AdapterError("Build template must be template-only and contain no data rows.")
    for field in ("ProcessEnv", "ProcessRelease"):
        if template.metadata[field] != baseline.metadata[field]:
            raise AdapterError(
                f"Template and baseline {field} differ: {template.metadata[field]!r} versus {baseline.metadata[field]!r}."
            )
    # evidenceRelease records authoring provenance. Runtime compatibility is
    # established by the exact task identity, matching live source releases,
    # and the stable member/path/header/type fingerprint below. A compatible
    # environment release must not require regenerating an otherwise identical
    # task adapter.


def _report_table_rows(payload: bytes, member: str) -> list[list[str]]:
    if re.search(br"<!\s*(?:DOCTYPE|ENTITY)\b", payload, re.IGNORECASE):
        raise AdapterError(f"{member} must not contain DTD/entity declarations.")
    try:
        root = ElementTree.fromstring(payload)
    except ElementTree.ParseError as exc:
        raise AdapterError(f"{member} is not a supported HTML template report: {exc}") from exc
    if root.tag.lower() != "html":
        raise AdapterError(f"{member} is not a supported HTML template report.")
    return [["".join(cell.itertext()).strip() for cell in row if cell.tag.lower() in {"td", "th"}]
            for row in root.iter() if row.tag.lower() == "tr"]


def _read_template_report(path: Path) -> dict[str, Any]:
    """Parse the genuine report ZIP without manufacturing a CSV export."""
    archive_bytes, members, _ = _read_archive(path)
    summary_member = "CSVTemplateSummary.xls"
    if summary_member not in members:
        raise AdapterError("CSV template report lacks CSVTemplateSummary.xls.")
    summary = _report_table_rows(members[summary_member], summary_member)
    process_rows = [i for i, row in enumerate(summary) if row == ["Process Name"]]
    headings = [i for i, row in enumerate(summary) if row == ["Task Name", "Business Object Name", "CSV File Name"]]
    if len(process_rows) != 1 or len(headings) != 1:
        raise AdapterError("Template summary has missing/ambiguous process or task headings.")
    position = process_rows[0] + 1
    if position >= len(summary) or len(summary[position]) != 1 or not summary[position][0]:
        raise AdapterError("Template summary lacks an exact process name.")
    process_name = summary[position][0]
    mappings = [row for row in summary[headings[0] + 1:] if any(row)]
    if not mappings or any(len(row) != 3 or not all(row) for row in mappings):
        raise AdapterError("Template summary task/entity mapping is incomplete or unsupported.")
    entities = {}
    required_heading = ["Column Name", "Label", "Alternate Key", "Required", "Type", "Length", "Additional Details"]
    for task_name, _, csv_member in mappings:
        _safe_member_name(csv_member)
        if not csv_member.endswith(".csv") or Path(csv_member).name != csv_member:
            raise AdapterError("Template summary contains an unsupported CSV member.")
        entity = csv_member[:-4]
        report_member = entity + ".xls"
        if entity in entities or report_member not in members:
            raise AdapterError("Template summary has duplicate entities or missing field reports.")
        rows = _report_table_rows(members[report_member], report_member)
        positions = [i for i, row in enumerate(rows) if row == required_heading]
        if len(positions) != 1:
            raise AdapterError(f"{report_member} has missing/ambiguous field headings.")
        definitions = [row for row in rows[positions[0] + 1:] if any(row)]
        if not definitions or any(len(row) != len(required_heading) for row in definitions):
            raise AdapterError(f"{report_member} has malformed field definitions.")
        columns = [dict(zip(required_heading, row)) for row in definitions]
        names = [row["Column Name"] for row in columns]
        if any(not name for name in names) or len(names) != len(set(names)):
            raise AdapterError(f"{report_member} has blank or duplicate columns.")
        for row in columns:
            if row["Alternate Key"] not in {"Y", "N"} or row["Required"] not in {"Y", "N"} or not row["Type"]:
                raise AdapterError(f"{report_member} has invalid field markers/type.")
            if row["Length"] and re.fullmatch(r"[0-9]+", row["Length"]) is None:
                raise AdapterError(f"{report_member} has invalid field length.")
        entities[entity] = {"taskName": task_name, "member": csv_member, "columns": columns}
    expected = {summary_member} | {name + ".xls" for name in entities}
    if set(members) != expected:
        raise AdapterError("Template report ZIP has unexpected or unmapped members.")
    return {"format": "csv-template-report", "sha256": _sha256_bytes(archive_bytes),
            "processName": process_name, "entities": entities, "members": list(members)}


def _match_template_report(contract: dict[str, Any], report: dict[str, Any], baseline: PackageData) -> dict[str, Any]:
    if report["processName"] != baseline.metadata["ProcessName"]:
        raise AdapterError("Template report and current export must bind to the same process name.")
    entities = _entity_map(contract)
    if set(report["entities"]) != set(entities):
        raise AdapterError("Template report entities differ from the exact task contract.")
    field_count = 0
    field_limits = {}
    for name, entity in entities.items():
        declared = report["entities"][name]
        if declared["taskName"] != contract["task"]["name"] or declared["member"] != entity["member"]:
            raise AdapterError("Template report task/CSV mapping differs from the selected task.")
        columns = declared["columns"]
        if [row["Column Name"] for row in columns] != baseline.headers[name]:
            raise AdapterError(f"{name} template report column order differs from the current export.")
        keys = [row["Column Name"] for row in columns if row["Alternate Key"] == "Y"]
        if set(keys) != {"Name"}:  # SRC-ATO-SEED: report identity is not the full portable key
            raise AdapterError(f"{name} template report alternate key differs from the declared identity.")
        for row in columns:
            field = row["Column Name"]
            if row["Type"] != baseline.object_contracts[name]["types"][field]:
                raise AdapterError(f"{name}.{field} template report type differs from current metadata.")
            maximum = row["Length"]
            constraint = entity.get("fieldConstraints", {}).get(field, {})
            if maximum and constraint.get("maxLength", 0) > int(maximum):
                raise AdapterError(f"{name}.{field} declared length exceeds the template report limit.")
            if row["Type"] == "string" and maximum and int(maximum) > 0:
                field_limits.setdefault(name, {})[field] = int(maximum)
        field_count += len(columns)
    # Requiredness and business defaults remain owned by the reviewed descriptor.
    return {"format": report["format"], "sha256": report["sha256"],
            "baselineSha256": baseline.archive_sha256, "processName": report["processName"],
            "binding": "same-export-process", "environmentReleaseSource": "current-export-metadata",
            "validatedFields": field_count, "fieldLimits": field_limits}


def _read_build_template(contract: dict[str, Any], path: Path, baseline: PackageData) -> tuple[PackageData, dict[str, Any]]:
    _, members, _ = _read_archive(path)
    formats = contract["package"].get("templateFormats", ["fsm-csv-zip"])
    if (not isinstance(formats, list) or not formats
            or any(not isinstance(value, str) or value not in {"fsm-csv-zip", "csv-template-report"} for value in formats)
            or len(set(formats)) != len(formats)):
        raise AdapterError("Invalid declared template formats.")
    if contract["package"]["metadataMember"] in members:
        if "fsm-csv-zip" not in formats:
            raise AdapterError("FSM CSV template format is not enabled in this descriptor.")
        template = _read_package(path, contract)
        _validate_source_pair(contract, template, baseline)
        return template, {"format": "fsm-csv-zip", "sha256": template.archive_sha256}
    if "csv-template-report" not in formats:
        raise AdapterError("CSV template report format is not enabled in this descriptor.")
    report = _read_template_report(path)
    evidence = _match_template_report(contract, report, baseline)
    # The report defines the schema; the real current export supplies ZIP layout
    # and metadata. It remains a populated baseline, never an alleged empty export.
    return baseline, evidence


def _validate_template_values(evidence: dict[str, Any], blueprint: dict[str, Any]) -> None:
    for operation in blueprint["operations"]:
        limits = evidence.get("fieldLimits", {}).get(operation["entity"], {})
        for field, value in {**operation["targetKey"], **operation["values"]}.items():
            if field in limits and len(str(value)) > limits[field]:
                raise AdapterError(f"{operation['entity']}.{field} exceeds the template report length limit.")


def _row_key(entity: dict[str, Any], row: dict[str, str]) -> tuple[str, ...]:
    return tuple(row.get(field, "") for field in entity["keyFields"])


def _target_tuple(entity: dict[str, Any], target: dict[str, Any]) -> tuple[str, ...]:
    return tuple(str(target.get(field, "")) for field in entity["keyFields"])


def _validate_field_value(
    entity: dict[str, Any], field: str, value: Any, operation_id: str
) -> None:
    # Explicit CSV blank is distinct from omitted input; required keys are checked separately.
    if value == "":
        return
    expected = entity["types"].get(field, "string") or "string"
    lowered = expected.lower()
    if lowered in {"datetime", "timestamp"} or "timestamp" in lowered:
        normalized_type = "dateTime"
    elif lowered == "date" or ("date" in lowered and "time" not in lowered):
        normalized_type = "date"
    elif lowered in {"integer", "short"}:
        normalized_type = "int"
    elif lowered in {"number", "float", "double", "bigdecimal"}:
        normalized_type = "decimal"
    else:
        normalized_type = expected
    valid = False
    if normalized_type == "string":
        valid = isinstance(value, str)
    elif normalized_type in {"int", "long"}:
        valid = (
            isinstance(value, int)
            and not isinstance(value, bool)
        ) or (
            isinstance(value, str)
            and re.fullmatch(r"[+-]?\d+", value.strip()) is not None
        )
    elif normalized_type == "decimal":
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            candidate = str(value)
        elif isinstance(value, str):
            candidate = value.strip()
        else:
            candidate = ""
        if candidate:
            try:
                valid = Decimal(candidate).is_finite()
            except InvalidOperation:
                valid = False
    elif normalized_type == "date":
        if isinstance(value, str) and value.strip():
            try:
                date.fromisoformat(value.strip())
                valid = True
            except ValueError:
                valid = False
    elif normalized_type == "dateTime":
        if isinstance(value, str) and value.strip():
            candidate = value.strip()
            if candidate.endswith("Z"):
                candidate = candidate[:-1] + "+00:00"
            try:
                datetime.fromisoformat(candidate)
                valid = True
            except ValueError:
                valid = False
    else:
        valid = isinstance(value, str)
    if not valid:
        raise AdapterError(
            f"Operation {operation_id} field {entity['name']}.{field} expects "
            f"a source-compatible {expected} value; received {type(value).__name__}."
        )
    length_constraint = entity.get("fieldConstraints", {}).get(field)
    if length_constraint and isinstance(value, str):
        maximum = int(length_constraint["maxLength"])
        unit = str(length_constraint["lengthUnit"])
        actual = len(value) if unit == "characters" else len(value.encode("utf-8"))
        if actual > maximum:
            raise AdapterError(
                f"Operation {operation_id} field {entity['name']}.{field} exceeds "
                f"the source-backed maximum length of {maximum} {unit}; received "
                f"{actual}. Shorten the business value and regenerate the preview."
            )
    value_contract = entity.get("valueContracts", {}).get(field)
    if (
        value_contract
        and value_contract.get("constraintKind")
        in {"fixed-enumeration", "seeded-enumeration"}
        and value_contract.get("extensible") is False
    ):
        allowed = {
            str(item.get("code", ""))
            for item in value_contract.get("allowedValues", [])
        }
        if str(value) not in allowed:
            choices = ", ".join(
                str(item.get("label", ""))
                for item in value_contract.get("allowedValues", [])
                if str(item.get("label", ""))
            )
            raise AdapterError(
                f"Operation {operation_id} field {entity['name']}.{field} has an "
                f"unsupported business value; choose one of: {choices}."
            )


def _normalize_field_value(
    entity: dict[str, Any], field: str, value: Any, operation_id: str
) -> Any:
    """Map a business label/synonym to its source-backed package value."""
    value_contract = entity.get("valueContracts", {}).get(field)
    if value == "":
        return value
    if not value_contract or not isinstance(value, str):
        return value
    stripped = value.strip()
    folded = stripped.casefold()
    matches: list[str] = []
    for item in value_contract.get("allowedValues", []):
        code = str(item.get("code", "")).strip()
        labels = [
            str(item.get("label", "")).strip(),
            *[
                str(candidate).strip()
                for candidate in item.get("synonyms", [])
                if str(candidate).strip()
            ],
        ]
        if folded == code.casefold() or folded in {
            label.casefold() for label in labels if label
        }:
            matches.append(code)
    matches = list(dict.fromkeys(matches))
    if len(matches) == 1:
        return matches[0]
    closed = (
        value_contract.get("constraintKind")
        in {"fixed-enumeration", "seeded-enumeration"}
        and value_contract.get("extensible") is False
    )
    if not matches and not closed:
        return stripped
    choices = ", ".join(
        str(item.get("label", ""))
        for item in value_contract.get("allowedValues", [])
        if str(item.get("label", ""))
    )
    if not matches:
        raise AdapterError(
            f"Operation {operation_id} field {entity['name']}.{field} has an "
            f"unsupported business value; choose one of: {choices}."
        )
    raise AdapterError(
        f"Operation {operation_id} field {entity['name']}.{field} is ambiguous; "
        f"choose one of: {choices}."
    )


def _row_index(
    package: PackageData, entity: dict[str, Any]
) -> dict[tuple[str, ...], dict[str, str]]:
    if not entity["keyFields"]:
        raise AdapterError(f"Entity {entity['name']} has no source-backed key.")
    result: dict[tuple[str, ...], dict[str, str]] = {}
    for number, row in enumerate(package.rows[entity["name"]], start=2):
        key = _row_key(entity, row)
        if any(row.get(field, "") == "" for field in ("Name", "EnterpriseId", "ApplicationShortName")):
            raise AdapterError(
                f"{entity['member']} row {number} has a blank key component."
            )
        if key in result:
            raise AdapterError(
                f"{entity['member']} contains duplicate key {key!r}."
            )
        result[key] = row
    return result


def _reference_binding(contract, operation, field, baseline):
    """Expected correspondence only; never authenticates or issues evidence."""
    if baseline is None:
        return None
    values = dict(operation["values"])
    if operation["action"] == "create":
        entity = _entity_map(contract)[operation["entity"]]
        for name, default in entity.get("createDefaults", {}).items():
            values.setdefault(name, default["value"])
    return {
        "taskCode": contract["task"]["code"],
        "environment": baseline.metadata["ProcessEnv"],
        "baselineSha256": baseline.archive_sha256,
        "operationId": operation["id"],
        "action": operation["action"],
        "targetKey": operation["targetKey"],
        "requestedValues": values,
        "value": values.get(field, operation["targetKey"].get(field)),
    }


def _satisfied_prerequisites(blueprint, contract, baseline=None):
    declared = {
        (entity["name"], blocker["field"]): blocker["resolver"]
        for entity in contract["package"]["entities"]
        for blocker in entity.get("conditionallyBlockedFields", [])
    }
    satisfied = set()
    receipts = blueprint.get("prerequisites", [])
    if not isinstance(receipts, list):
        raise AdapterError("prerequisites must be an array.")
    for item in receipts:
        # Overrides are not reference validation. They must use the separately
        # governed exception contract, never a prerequisite status shortcut.
        if not isinstance(item, dict) or item.get("status") != "satisfied":
            continue
        entity, field, resolver = (item.get(k) for k in ("entity", "field", "resolver"))
        if not all(isinstance(v, str) and v for v in (entity, field, resolver)):
            continue
        if declared.get((entity, field)) != resolver or not isinstance(item.get("evidence"), str) or not item["evidence"].strip():
            continue
        for operation in blueprint.get("operations", []):
            if not isinstance(operation, dict) or operation.get("entity") != entity:
                continue
            if not isinstance(operation.get("targetKey"), dict) or not isinstance(operation.get("values"), dict):
                continue
            if not isinstance(operation.get("id"), str) or not operation["id"] or not isinstance(operation.get("action"), str):
                continue
            expected = _reference_binding(contract, operation, field, baseline)
            # Canonical JSON comparison retains type distinctions (True != 1).
            if expected is not None and _canonical_bytes(item.get("binding")) == _canonical_bytes(expected):
                satisfied.add((operation["id"], entity, field, resolver))
    return satisfied


def _normalized_blueprint(
    contract: dict[str, Any], design: dict[str, Any], *, allow_empty: bool = False
) -> dict[str, Any]:
    if not isinstance(design, dict):
        raise AdapterError("Normalized design input must be a JSON object.")
    operations = design.get("operations")
    if not isinstance(operations, list) or (not operations and not allow_empty):
        raise AdapterError("Design must contain at least one operation.")
    entities = _entity_map(contract)
    normalized_ops = []
    applied_defaults = list(design.get("explicitDefaults", []))
    for index, raw in enumerate(operations, start=1):
        if not isinstance(raw, dict):
            raise AdapterError(f"Operation {index} must be an object.")
        operation = dict(raw)
        operation.setdefault("id", f"OP-{index:03d}")
        if operation.get("action") != "create":
            raise AdapterError("Create-only skill: unsupported action; explicitly request create. Updates, deletes and end-dating are not permitted.")
        operation.setdefault("preserveOtherValues", True)
        operation.setdefault("preserveUnspecifiedRows", True)
        entity = entities.get(operation.get("entity"))
        if entity is not None:
            target = dict(operation.get("targetKey") or {})
            operation["targetKey"] = {
                field: _normalize_field_value(
                    entity, field, value, operation["id"]
                )
                for field, value in target.items()
            }
            values = dict(operation.get("values") or {})
            operation["values"] = {
                field: _normalize_field_value(
                    entity, field, value, operation["id"]
                )
                for field, value in values.items()
            }
        if operation["action"] == "create" and operation.get("entity") in entities:
            entity = entities[operation["entity"]]
            values = dict(operation.get("values") or {})
            for field, default in entity.get("createDefaults", {}).items():
                if field in values:
                    continue
                values[field] = default["value"]
                applied_defaults.append(
                    {
                        "operationId": operation["id"],
                        "entity": entity["name"],
                        "field": field,
                        "value": default["value"],
                        "sourceIds": default["sourceIds"],
                    }
                )
            operation["values"] = values
        normalized_ops.append(operation)
    raw_evidence_overrides = design.get("evidenceUnresolvedUpdateOverrides", [])
    if not isinstance(raw_evidence_overrides, list):
        raise AdapterError("evidenceUnresolvedUpdateOverrides must be an array.")
    evidence_overrides = [
        dict(item) if isinstance(item, dict) else item
        for item in raw_evidence_overrides
    ]
    warnings = list(design.get("warnings", []))
    for item in evidence_overrides:
        if not isinstance(item, dict):
            continue
        operation_id = str(item.get("operationId", ""))
        if any(
            isinstance(warning, dict)
            and warning.get("code") == "EVIDENCE_UNRESOLVED_UPDATE_OVERRIDE"
            and warning.get("operationId") == operation_id
            for warning in warnings
        ):
            continue
        warnings.append(
            {
                "code": "EVIDENCE_UNRESOLVED_UPDATE_OVERRIDE",
                "operationId": operation_id,
                "entity": str(item.get("entity", "")),
                "fields": list(item.get("fields", []))
                if isinstance(item.get("fields"), list)
                else [],
                "message": str(item.get("uncertaintyAcknowledgement", "")),
            }
        )
    blueprint = {
        "task": {
            "name": contract["task"]["name"],
            "code": contract["task"]["code"],
        },
        "operations": normalized_ops,
        "resolvedScope": design.get("resolvedScope", {}),
        "explicitDefaults": applied_defaults,
        "preservedValues": design.get("preservedValues", []),
        "prerequisites": design.get("prerequisites", []),
        "warnings": warnings,
        "evidenceUnresolvedUpdateOverrides": evidence_overrides,
    }
    return blueprint


def _evidence_unresolved_update_override_map(contract, blueprint):
    if blueprint.get("evidenceUnresolvedUpdateOverrides"):
        raise AdapterError("Update overrides are unsupported by this create-only skill.")
    return {}


def _skip_existing_design(contract, design, baseline):
    """Always skip existing targets in this create-only task."""
    if design.get("resolvedScope", {}).get("createIfAbsent") is True:
        contract = json.loads(json.dumps(contract))
        contract["normalization"]["supportedOperations"] = ["create"]
        contract["normalization"]["existingRecordPolicy"] = "skip"
    if contract["normalization"].get("existingRecordPolicy") != "skip":
        return design, []
    if contract["normalization"]["supportedOperations"] != ["create"]:
        raise AdapterError("Existing-record skip policy requires create-only scope.")
    if not isinstance(design, dict) or not isinstance(design.get("operations"), list) or not design["operations"]:
        raise AdapterError("Design must contain at least one operation.")
    entities = _entity_map(contract)
    active, skipped, ids, targets = [], [], set(), set()
    for index, operation in enumerate(design["operations"], 1):
        if not isinstance(operation, dict):
            raise AdapterError("Operation must be an object.")
        identifier = operation.get("id", f"OP-{index:03d}")
        if not isinstance(identifier, str) or not identifier or identifier in ids:
            raise AdapterError("Missing or duplicate operation id.")
        ids.add(identifier)
        if operation.get("action", "update") != "create":
            raise AdapterError("Updates are not permitted: unsupported action in create-only scope.")
        entity = entities.get(operation.get("entity"))
        if entity is None:
            raise AdapterError("Operation names unknown entity.")
        ownership = entity.get("operationOwnership", {}).get("create")
        if ownership is not None and ownership.get("implementorTarget") is not True:
            raise AdapterError("Operation cannot target a package dependency or reconciliation target.")
        target = operation.get("targetKey")
        if not isinstance(target, dict) or set(target) != set(entity["keyFields"]):
            raise AdapterError("Invalid targetKey fields.")
        for field in entity["keyFields"]:
            _validate_field_value(entity, field, target[field], identifier)
        key = _target_tuple(entity, target)
        if any(str(target.get(field, "")) == "" for field in ("Name", "EnterpriseId", "ApplicationShortName")):
            raise AdapterError("Blank target key.")
        identity = (entity["name"], key)
        if identity in targets:
            raise AdapterError("More than one operation targets the same record.")
        targets.add(identity)
        if key in _row_index(baseline, entity):
            message = contract["normalization"].get("existingRecordMessage",
                f"{contract['task']['name']} already exists for {target}. Request skipped; no changes made.")
            for field, value in target.items():
                message = message.replace("{" + field + "}", str(value))
            skipped.append({"id": identifier, "entity": entity["name"], "targetKey": target,
                "status": "SKIPPED_EXISTING", "baselineSha256": baseline.archive_sha256,
                "message": message})
        else:
            active.append({**operation, "id": identifier})
    return {**design, "operations": active}, skipped


def _validated_skips(contract, blueprint, baseline):
    if blueprint.get("resolvedScope", {}).get("createIfAbsent") is True:
        if any(op.get("action") != "create" for op in blueprint.get("operations", [])):
            raise AdapterError("createIfAbsent scope cannot include updates")
        contract = json.loads(json.dumps(contract))
        contract["normalization"]["supportedOperations"] = ["create"]
        contract["normalization"]["existingRecordPolicy"] = "skip"
    skipped = blueprint.get("skippedOperations", [])
    if not isinstance(skipped, list):
        raise AdapterError("skippedOperations must be an array.")
    ids, targets = set(), set()
    if not skipped:
        return ids, targets
    if contract["normalization"].get("existingRecordPolicy") != "skip" or contract["normalization"]["supportedOperations"] != ["create"] or baseline is None:
        raise AdapterError("Skipped records require a create-only skip policy and exact baseline.")
    entities = _entity_map(contract)
    for item in skipped:
        if not isinstance(item, dict):
            raise AdapterError("Invalid skipped record.")
        entity = entities.get(item.get("entity"))
        target = item.get("targetKey")
        if entity is None or not isinstance(target, dict) or set(target) != set(entity["keyFields"]):
            raise AdapterError("Invalid skipped target.")
        identifier = item.get("id")
        if not isinstance(identifier, str) or not identifier or identifier in ids:
            raise AdapterError("Missing or duplicate skipped id.")
        for field in entity["keyFields"]:
            _validate_field_value(entity, field, target[field], identifier)
        identity = (entity["name"], _target_tuple(entity, target))
        if identity in targets or item.get("status") != "SKIPPED_EXISTING" or item.get("baselineSha256") != baseline.archive_sha256 or identity[1] not in _row_index(baseline, entity):
            raise AdapterError("Skipped record does not match the exact baseline.")
        ids.add(identifier)
        targets.add(identity)
    return ids, targets


def _validate_blueprint(
    contract: dict[str, Any],
    blueprint: dict[str, Any],
    baseline: PackageData | None = None,
) -> None:
    task = blueprint.get("task")
    if task != {"name": contract["task"]["name"], "code": contract["task"]["code"]}:
        raise AdapterError("Blueprint task identity differs from the adapter contract.")
    operations = blueprint.get("operations")
    skipped_ids, skipped_targets = _validated_skips(contract, blueprint, baseline)
    if not isinstance(operations, list) or (not operations and not skipped_ids):
        raise AdapterError("Blueprint must contain at least one operation.")
    entities = _entity_map(contract)
    allowed = {"create"}  # Immutable task scope, even for a supplied/stale descriptor.
    satisfied = _satisfied_prerequisites(blueprint, contract, baseline)
    evidence_overrides = _evidence_unresolved_update_override_map(
        contract, blueprint
    )
    seen_ids: set[str] = set(skipped_ids)
    seen_targets: set[tuple[str, tuple[str, ...]]] = set(skipped_targets)
    for position, operation in enumerate(operations, start=1):
        if not isinstance(operation, dict):
            raise AdapterError(f"Operation {position} must be an object.")
        operation_id = operation.get("id")
        if not isinstance(operation_id, str) or not operation_id:
            raise AdapterError(f"Operation {position} has no stable id.")
        if operation_id in seen_ids:
            raise AdapterError(f"Duplicate operation id {operation_id!r}.")
        seen_ids.add(operation_id)
        action = operation.get("action")
        if action not in allowed:
            raise AdapterError(f"Operation {operation_id} uses unsupported action {action!r}.")
        entity_name = operation.get("entity")
        if entity_name not in entities:
            raise AdapterError(f"Operation {operation_id} names unknown entity {entity_name!r}.")
        entity = entities[entity_name]
        ownership_operation = "update" if action == "end-date" else action
        ownership = entity.get("operationOwnership", {}).get(ownership_operation)
        if ownership is not None and ownership.get("implementorTarget") is not True:
            raise AdapterError(
                f"Operation {operation_id} cannot target {entity_name!r} for {action}; "
                "the evidence-backed entity-operation ownership contract classifies it "
                "as a package dependency or reconciliation target, not an implementor target."
            )
        blocked = {
            item["field"]: item
            for item in entity.get("conditionallyBlockedFields", [])
        }
        target = operation.get("targetKey")
        if not isinstance(target, dict) or set(target) != set(entity["keyFields"]):
            raise AdapterError(
                f"Operation {operation_id} targetKey must contain exactly "
                f"{entity['keyFields']}."
            )
        for field in entity["keyFields"]:
            _validate_field_value(entity, field, target[field], operation_id)
        target_tuple = _target_tuple(entity, target)
        if any(str(target.get(field, "")) == "" for field in ("Name", "EnterpriseId", "ApplicationShortName")):
            raise AdapterError(f"Operation {operation_id} has a blank target key.")
        target_identity = (entity_name, target_tuple)
        if target_identity in seen_targets:
            raise AdapterError(
                f"More than one operation targets {entity_name} {target_tuple!r}."
            )
        seen_targets.add(target_identity)
        values = operation.get("values")
        # Some creates need only their evidenced identity (for example a
        # Legal Entity profile). Do not require an invented non-key input.
        key_only_create = (
            action == "create"
            and set(entity.get("createFields", {})) == set(entity["keyFields"])
            and set(entity.get("requiredFields", [])) <= set(target)
        )
        if not isinstance(values, dict) or (not values and not key_only_create):
            raise AdapterError(f"Operation {operation_id} must supply values.")
        prohibited = set(entity["keyFields"]) | set(entity["auditFields"])
        unknown = set(values) - set(entity["headers"])
        if unknown:
            raise AdapterError(
                f"Operation {operation_id} supplies unknown fields: {sorted(unknown)}."
            )
        invalid = set(values) & prohibited
        if invalid:
            raise AdapterError(
                f"Operation {operation_id} cannot change key/audit fields: {sorted(invalid)}."
            )
        # Apply every concrete source-backed deterministic field rule before
        # evaluating whether unresolved operation evidence needs an override.
        for field in values:
            _validate_field_value(entity, field, values[field], operation_id)
        if action == "create":
            create_fields = set(entity.get("createFields", {}))
            unproven = (set(target) | set(values)) - create_fields
            if unproven:
                raise AdapterError(
                    f"Operation {operation_id} has no source-backed create contract for "
                    f"fields: {sorted(unproven)}."
                )
        if action in {"update", "end-date"}:
            update_fields = set(entity.get("updateFields", {}))
            unproven = set(values) - update_fields
            if unproven:
                override = evidence_overrides.get(operation_id)
                if override is None or set(override.get("fields", [])) != unproven:
                    raise AdapterError(
                        f"Operation {operation_id} has no source-backed update contract for "
                        f"fields: {sorted(unproven)}. A governed implementor "
                        "application-validation override must bind exactly to every "
                        "evidence-unresolved field."
                    )
            elif operation_id in evidence_overrides:
                raise AdapterError(
                    f"Operation {operation_id} declares an evidence override but has no "
                    "evidence-unresolved update field."
                )
        for field in values:
            if field in blocked and not (field == "TaxMethodCode" and values[field] == "EBTAX") and values[field] not in ("", None) and (
                operation_id, entity_name, field, blocked[field]["resolver"]
            ) not in satisfied and not (
                operation_id in evidence_overrides
                and field in set(evidence_overrides[operation_id].get("fields", []))
            ):
                raise AdapterError(
                    f"Operation {operation_id} changes conditionally blocked field "
                    f"{entity_name}.{field}: {blocked[field]['reason']}"
                )
        # Apply deterministic input/field rules before unresolved reference gates.
        for field in entity["keyFields"]:
            if (
                action == "create"
                and field in blocked
                and (operation_id, entity_name, field, blocked[field]["resolver"]) not in satisfied
            ):
                raise AdapterError(
                    f"Operation {operation_id} creates conditionally blocked key field "
                    f"{entity_name}.{field}: {blocked[field]['reason']}"
                )
        if baseline is not None:
            matches = _row_index(baseline, entity)
            if action == "update" and target_tuple not in matches:
                raise AdapterError(
                    f"Operation {operation_id} target {target_tuple!r} does not exist "
                    "exactly once in the fresh current export."
                )
            if action == "create" and target_tuple in matches:
                raise AdapterError(
                    f"Operation {operation_id} create target {target_tuple!r} already "
                    "exists in the fresh current export."
                )


def _requirements(
    contract: dict[str, Any], blueprint: dict[str, Any]
) -> list[dict[str, Any]]:
    result: list[dict[str, Any]] = []
    number = 1
    entities = _entity_map(contract) if contract.get("package") else {}
    for operation in blueprint["operations"]:
        entity = entities.get(operation["entity"], {})
        target_key_text = json.dumps(
            operation["targetKey"],
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
        )
        base = {
            "operationId": operation["id"],
            "entity": operation["entity"],
            "targetKey": operation["targetKey"],
        }
        result.append(
            {
                "id": f"REQ-{number:03d}",
                "kind": "target",
                "requirement": (
                    f"{operation['action']} exactly one {operation['entity']} record "
                    f"identified by {target_key_text}"
                ),
                **base,
            }
        )
        number += 1
        for field in sorted(operation["values"]):
            value = str(operation["values"][field])
            non_persisted = entity.get("nonPersistedFields", {}).get(field)
            result.append(
                {
                    "id": f"REQ-{number:03d}",
                    "kind": (
                        "candidate_context"
                        if operation["action"] == "create" and non_persisted
                        else "value"
                    ),
                    "requirement": (
                        f"Serialize {operation['entity']}.{field}={value} as derived create context; "
                        "the fresh export may leave it blank"
                        if operation["action"] == "create" and non_persisted
                        else f"Persist {operation['entity']}.{field}={value}"
                    ),
                    "field": field,
                    "requestedValue": value,
                    **base,
                }
            )
            number += 1
        # A create has no pre-existing target row whose values can be preserved.
        # Unspecified fields are governed by the explicit create values and the
        # package schema; only updates need a target-level preservation check.
        if (
            operation["action"] == "update"
            and operation.get("preserveOtherValues", True)
        ):
            result.append(
                {
                    "id": f"REQ-{number:03d}",
                    "kind": "preserve_target",
                    "requirement": "Preserve every other non-audit value on the target record",
                    **base,
                }
            )
            number += 1
        if operation.get("preserveUnspecifiedRows", True):
            result.append(
                {
                    "id": f"REQ-{number:03d}",
                    "kind": "preserve_rows",
                    "requirement": "Preserve every unspecified record and non-audit value",
                    **base,
                }
            )
            number += 1
    return result


def _requirement_contract(
    contract: dict[str, Any], blueprint: dict[str, Any], requirements: list[Any]
) -> list[dict[str, Any]]:
    expected = _requirements(contract, blueprint)
    if requirements != expected:
        raise AdapterError(
            "Requirements JSON is stale or differs from the deterministic blueprint requirements."
        )
    return expected


def normalize_design(
    contract: dict[str, Any],
    baseline_path: Path,
    request_path: Path,
    design_path: Path,
) -> tuple[dict[str, Any], dict[str, Any], list[dict[str, Any]]]:
    baseline = _read_package(baseline_path, contract)
    design = _read_json(design_path)
    design, skipped = _skip_existing_design(contract, design, baseline)
    blueprint = _normalized_blueprint(contract, design, allow_empty=bool(skipped))
    if skipped:
        blueprint["skippedOperations"] = skipped
    _validate_blueprint(contract, blueprint, baseline)
    requirements = _requirements(contract, blueprint)
    design_sha = _sha256_bytes(_canonical_bytes(blueprint))
    preview = {
        "schemaVersion": SCHEMA_VERSION,
        "task": blueprint["task"],
        "requestSha256": _sha256_path(request_path),
        "designSha256": design_sha,
        "baselineSha256": baseline.archive_sha256,
        "operations": [
            {
                "id": operation["id"],
                "action": operation["action"],
                "entity": operation["entity"],
                "targetKey": operation["targetKey"],
                "requestedValues": operation["values"],
                "preserveOtherValues": operation.get("preserveOtherValues", True),
                "preserveUnspecifiedRows": operation.get("preserveUnspecifiedRows", True),
            }
            for operation in blueprint["operations"]
        ],
        "explicitDefaults": blueprint["explicitDefaults"],
        "prerequisites": blueprint["prerequisites"],
        "warnings": blueprint["warnings"],
        "evidenceUnresolvedUpdateOverrides": blueprint.get(
            "evidenceUnresolvedUpdateOverrides", []
        ),
        "skippedOperations": blueprint.get("skippedOperations", []),
        "outcome": "REPORT_ONLY" if not blueprint["operations"] else "CANDIDATE_PREVIEW",
        "requirementCount": len(requirements),
    }
    return blueprint, preview, requirements


def _candidate_rows(
    contract: dict[str, Any],
    baseline: PackageData,
    blueprint: dict[str, Any],
) -> dict[str, list[dict[str, str]]]:
    entities = _entity_map(contract)
    output: dict[str, list[dict[str, str]]] = {name: [] for name in entities}
    for operation in blueprint["operations"]:
        entity = entities[operation["entity"]]
        key = _target_tuple(entity, operation["targetKey"])
        if operation["action"] == "create":
            row = {header: "" for header in entity["headers"]}
            row.update({field: str(value) for field, value in operation["targetKey"].items()})
        else:
            raise AdapterError(f"Unsupported action {operation['action']!r}.")
        row.update({field: str(value) for field, value in operation["values"].items()})
        for field in entity["auditFields"]:
            row[field] = ""
        try:
            _semantic_validator()(row, set(operation["values"]))
        except ValueError as exc:
            raise AdapterError(str(exc)) from exc
        output[entity["name"]].append(row)
    for entity_name, rows in output.items():
        entity = entities[entity_name]
        rows.sort(key=lambda row: _row_key(entity, row))
    return output


def _write_candidate(
    template: PackageData,
    baseline: PackageData,
    contract: dict[str, Any],
    rows: dict[str, list[dict[str, str]]],
    output_path: Path,
) -> None:
    entity_by_member = {
        entity["member"]: entity for entity in contract["package"]["entities"]
    }
    metadata_member = contract["package"]["metadataMember"]
    with _new_artifact(output_path) as stream:
        with zipfile.ZipFile(stream, "w") as archive:
            for member in template.member_names:
                if member in entity_by_member:
                    entity = entity_by_member[member]
                    content = _csv_bytes(entity["headers"], rows[entity["name"]])
                    member_info = template.member_infos[member]
                elif member == metadata_member:
                    content = baseline.member_bytes[member]
                    member_info = baseline.member_infos[member]
                else:
                    content = template.member_bytes[member]
                    member_info = template.member_infos[member]
                archive.writestr(member_info, content)


def _semantic_issues(
    contract: dict[str, Any],
    candidate: PackageData,
    baseline: PackageData,
    blueprint: dict[str, Any],
    requirements: list[dict[str, Any]],
) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    entities = _entity_map(contract)
    expected_targets: set[tuple[str, tuple[str, ...]]] = set()
    for operation in blueprint["operations"]:
        entity = entities[operation["entity"]]
        key = _target_tuple(entity, operation["targetKey"])
        expected_targets.add((entity["name"], key))
        candidate_rows = _row_index(candidate, entity)
        baseline_rows = _row_index(baseline, entity)
        row = candidate_rows.get(key)
        if row is None:
            issues.append(
                {"code": "MISSING_TARGET", "message": f"Candidate lacks {entity['name']} {key!r}."}
            )
            continue
        try:
            _semantic_validator()(row, set(operation["values"]))
        except ValueError as exc:
            issues.append({"code": "APPLICATION_TAX_SEMANTICS", "message": str(exc)})
        before = baseline_rows.get(key, {header: "" for header in entity["headers"]})
        for field, value in operation["values"].items():
            if row[field] != str(value):
                issues.append(
                    {"code": "VALUE_MISMATCH", "message": f"{entity['name']} {key!r} {field} is {row[field]!r}, expected {str(value)!r}."}
                )
        if operation.get("preserveOtherValues", True) and operation["action"] == "update":
            allowed = set(operation["values"]) | set(entity["auditFields"])
            for field in entity["headers"]:
                if field not in allowed and row[field] != before[field]:
                    issues.append(
                        {"code": "UNEXPECTED_CHANGE", "message": f"{entity['name']} {key!r} changed preserved field {field}."}
                    )
        for field in entity["auditFields"]:
            if row[field] != "":
                issues.append(
                    {"code": "AUDIT_FIELD_POPULATED", "message": f"{entity['name']} {key!r} audit field {field} is not blank."}
                )
    for entity in contract["package"]["entities"]:
        for row in candidate.rows[entity["name"]]:
            identity = (entity["name"], _row_key(entity, row))
            if identity not in expected_targets:
                issues.append(
                    {"code": "UNEXPECTED_ROW", "message": f"Candidate contains unrequested {entity['name']} row {identity[1]!r}."}
                )
    if {item["id"] for item in requirements} != {
        item["id"] for item in _requirements(contract, blueprint)
    }:
        issues.append(
            {"code": "REQUIREMENT_COVERAGE", "message": "Requirement IDs do not cover the normalized blueprint."}
        )
    return issues


def validate_candidate(
    contract: dict[str, Any],
    template_path: Path,
    baseline_path: Path,
    blueprint_path: Path,
    requirements_path: Path,
    candidate_path: Path,
) -> dict[str, Any]:
    baseline = _read_package(baseline_path, contract)
    template, template_evidence = _read_build_template(contract, template_path, baseline)
    candidate = _read_package(candidate_path, contract)
    blueprint = _read_json(blueprint_path)
    requirements = _read_json(requirements_path)
    _validate_blueprint(contract, blueprint, baseline)
    _validate_template_values(template_evidence, blueprint)
    if not isinstance(requirements, list):
        raise AdapterError("Requirements file must contain a JSON array.")
    _requirement_contract(contract, blueprint, requirements)
    expected_fingerprint = contract["package"]["schemaFingerprint"]
    fingerprints = {
        "template": _schema_fingerprint(contract, template),
        "baseline": _schema_fingerprint(contract, baseline),
        "candidate": _schema_fingerprint(contract, candidate),
    }
    issues = _semantic_issues(contract, candidate, baseline, blueprint, requirements)
    metadata_member = contract["package"]["metadataMember"]
    if candidate.member_bytes[metadata_member] != baseline.member_bytes[metadata_member]:
        issues.append(
            {
                "code": "METADATA_PROVENANCE",
                "message": (
                    f"{metadata_member} must be preserved byte-for-byte from the fresh "
                    "current-data baseline, not the template-only export."
                ),
            }
        )
    for label, fingerprint in fingerprints.items():
        if fingerprint != expected_fingerprint:
            issues.append(
                {"code": "SCHEMA_FINGERPRINT", "message": f"{label} schema fingerprint {fingerprint} differs from {expected_fingerprint}."}
            )
    return {
        "schemaVersion": SCHEMA_VERSION,
        "status": "PASS" if not issues else "FAIL",
        "task": contract["task"],
        "candidateSha256": candidate.archive_sha256,
        "templateSha256": template_evidence["sha256"],
        "templateFormat": template_evidence["format"],
        "templateEvidence": template_evidence,
        "baselineSha256": baseline.archive_sha256,
        "designSha256": _sha256_bytes(_canonical_bytes(blueprint)),
        "schemaFingerprint": expected_fingerprint,
        "memberInventory": candidate.member_names,
        "rowCounts": {
            entity["member"]: len(candidate.rows[entity["name"]])
            for entity in contract["package"]["entities"]
        },
        "requirementIds": [item["id"] for item in requirements],
        "errors": issues,
        "warnings": blueprint.get("warnings", []),
        "unresolvedWarnings": blueprint.get("warnings", []),
    }


def build_candidate(
    contract: dict[str, Any],
    template_path: Path,
    baseline_path: Path,
    blueprint_path: Path,
    requirements_path: Path,
    output_path: Path,
) -> dict[str, Any]:
    _validate_new_outputs(
        [output_path],
        [template_path, baseline_path, blueprint_path, requirements_path],
    )
    baseline = _read_package(baseline_path, contract)
    template, template_evidence = _read_build_template(contract, template_path, baseline)
    blueprint = _read_json(blueprint_path)
    requirements = _read_json(requirements_path)
    _validate_blueprint(contract, blueprint, baseline)
    _validate_template_values(template_evidence, blueprint)
    if not isinstance(requirements, list):
        raise AdapterError("Requirements file must contain a JSON array.")
    _requirement_contract(contract, blueprint, requirements)
    if not blueprint["operations"]:
        raise AdapterError("No create candidates remain; report only, do not invoke Data Loader.")
    rows = _candidate_rows(contract, baseline, blueprint)
    _write_candidate(template, baseline, contract, rows, output_path)
    result = validate_candidate(
        contract,
        template_path,
        baseline_path,
        blueprint_path,
        requirements_path,
        output_path,
    )
    if result["status"] != "PASS":
        raise AdapterError(
            "Generated candidate failed semantic validation: "
            + "; ".join(issue["message"] for issue in result["errors"])
        )
    result["businessSummary"] = [
        {
            "operationId": operation["id"],
            "action": operation["action"],
            "entity": operation["entity"],
            "targetKey": operation["targetKey"],
            "values": operation["values"],
        }
        for operation in blueprint["operations"]
    ]
    result["structuralValidator"] = "fsm_task_adapter.py exact-task package reader"
    result["semanticValidator"] = "fsm_task_adapter.py blueprint/baseline validator"
    result["notImported"] = True
    return result


def determinism_check(
    contract: dict[str, Any],
    template_path: Path,
    baseline_path: Path,
    blueprint_path: Path,
    requirements_path: Path,
) -> dict[str, Any]:
    with tempfile.TemporaryDirectory(prefix="fscr-adapter-") as directory:
        first = Path(directory) / "candidate-a.zip"
        second = Path(directory) / "candidate-b.zip"
        build_candidate(
            contract, template_path, baseline_path, blueprint_path, requirements_path, first
        )
        build_candidate(
            contract, template_path, baseline_path, blueprint_path, requirements_path, second
        )
        first_sha = _sha256_path(first)
        second_sha = _sha256_path(second)
    return {
        "schemaVersion": SCHEMA_VERSION,
        "status": "PASS" if first_sha == second_sha else "FAIL",
        "firstSha256": first_sha,
        "secondSha256": second_sha,
        "identicalBytes": first_sha == second_sha,
    }


def _requested_value_equivalence(
    entity: dict[str, Any],
    field: str,
    requested: str,
    candidate: str,
    persisted: str,
) -> dict[str, Any] | None:
    """Return strict type-driven equivalence for a declared calendar date."""
    declared_type = str(entity.get("types", {}).get(field, "")).strip()
    if declared_type.lower() != "date":
        return None
    if candidate != requested:
        return None
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", requested) is None:
        return None
    if re.fullmatch(r"\d{4}/\d{2}/\d{2}", persisted) is None:
        return None
    try:
        requested_date = datetime.strptime(requested, "%Y-%m-%d").date()
        persisted_date = datetime.strptime(persisted, "%Y/%m/%d").date()
    except ValueError:
        return None
    if requested_date != persisted_date:
        return None
    return {
        "ruleId": "FSCR.TYPE.DATE.STRICT_ISO_TO_SLASH",
        "entity": entity["name"],
        "field": field,
        "declaredType": declared_type,
        "rawValues": {
            "requested": requested,
            "candidate": candidate,
            "persisted": persisted,
        },
        "canonicalValue": requested_date.isoformat(),
        "semanticValue": "same Gregorian calendar date",
        "contractEvidence": [
            f"e2e-adapter.json package.entities[{entity['name']}].types[{field}]=date",
            "Exact ASM_SETUP_CSV_METADATA.xml XmlAttributeTypeList date contract",
        ],
    }


def reconcile(
    contract: dict[str, Any],
    baseline_path: Path,
    candidate_path: Path,
    blueprint_path: Path,
    requirements_path: Path,
    export_path: Path,
) -> dict[str, Any]:
    baseline = _read_package(baseline_path, contract)
    candidate = _read_package(candidate_path, contract)
    persisted = _read_package(export_path, contract)
    _validate_manifest_environment(candidate, baseline.metadata["ProcessEnv"])
    _validate_manifest_environment(persisted, baseline.metadata["ProcessEnv"])
    blueprint = _read_json(blueprint_path)
    requirements = _read_json(requirements_path)
    _validate_blueprint(contract, blueprint, baseline)
    if not isinstance(requirements, list):
        raise AdapterError("Requirements file must contain a JSON array.")
    _requirement_contract(contract, blueprint, requirements)
    entities = _entity_map(contract)
    operation_map = {operation["id"]: operation for operation in blueprint["operations"]}
    indexes = {
        name: {
            "baseline": _row_index(baseline, entity),
            "candidate": _row_index(candidate, entity),
            "persisted": _row_index(persisted, entity),
        }
        for name, entity in entities.items()
    }
    matrix = []
    for requirement in requirements:
        entity = entities[requirement["entity"]]
        key = _target_tuple(entity, requirement["targetKey"])
        rows = indexes[entity["name"]]
        before = rows["baseline"].get(key)
        candidate_row = rows["candidate"].get(key)
        persisted_row = rows["persisted"].get(key)
        kind = requirement["kind"]
        passed = True
        requested: Any = requirement.get("requestedValue", "record present")
        candidate_value: Any = "present" if candidate_row is not None else "missing"
        persisted_value: Any = "present" if persisted_row is not None else "missing"
        detail = ""
        raw_differences: list[dict[str, Any]] = []
        semantic_equivalences: list[dict[str, Any]] = []
        if kind == "target":
            passed = candidate_row is not None and persisted_row is not None
        elif kind == "value":
            field = requirement["field"]
            requested = str(requirement["requestedValue"])
            candidate_value = "" if candidate_row is None else candidate_row[field]
            persisted_value = "" if persisted_row is None else persisted_row[field]
            passed = candidate_value == requested and persisted_value == requested
            if not passed and candidate_value == requested:
                equivalence = _requested_value_equivalence(
                    entity, field, requested, candidate_value, persisted_value
                )
                if equivalence is not None:
                    passed = True
                    raw_differences.append(
                        {
                            "field": field,
                            "requested": requested,
                            "candidate": candidate_value,
                            "persisted": persisted_value,
                        }
                    )
                    semantic_equivalences.append(equivalence)
                    detail = (
                        "Retained the raw declared-date format difference under "
                        f"{equivalence['ruleId']}."
                    )
        elif kind == "candidate_context":
            field = requirement["field"]
            requested = str(requirement["requestedValue"])
            candidate_value = "" if candidate_row is None else candidate_row[field]
            persisted_value = "" if persisted_row is None else persisted_row[field]
            field_contract = entity.get("nonPersistedFields", {}).get(field, {})
            passed = (
                candidate_value == requested
                and persisted_row is not None
                and (
                    persisted_value == requested
                    or (
                        field_contract.get("classification") == "derived-transient"
                        and field_contract.get("persistedExpectation") == "blank-or-omitted"
                        and persisted_value == ""
                    )
                )
            )
            detail = (
                "Candidate carried source-backed derived context; the fresh export omitted "
                "the transient value as allowed by the field contract."
                if passed and persisted_value == ""
                else "Derived create context did not satisfy the candidate/export contract."
            )
        elif kind == "preserve_target":
            operation = operation_map[requirement["operationId"]]
            allowed = set(operation["values"]) | set(entity["auditFields"])
            differences = []
            if before is None or candidate_row is None or persisted_row is None:
                differences.append("target row unavailable")
            else:
                for field in entity["headers"]:
                    if field not in allowed and (
                        candidate_row[field] != before[field]
                        or persisted_row[field] != before[field]
                    ):
                        differences.append(field)
            requested = "unchanged"
            candidate_value = "unchanged" if not differences else differences
            persisted_value = "unchanged" if not differences else differences
            passed = not differences
            detail = "Preserved all non-requested, non-audit target fields."
        elif kind == "preserve_rows":
            touched = {
                (
                    op["entity"],
                    _target_tuple(entities[op["entity"]], op["targetKey"]),
                )
                for op in blueprint["operations"]
            }
            differences = []
            for entity_name, current_entity in entities.items():
                baseline_rows = indexes[entity_name]["baseline"]
                persisted_rows = indexes[entity_name]["persisted"]
                # Protect every confirmed baseline row, but do not fail solely
                # because another actor created an unrelated row after this
                # campaign's baseline. Requested targets remain covered by the
                # target/value requirements above and duplicate keys are
                # rejected while indexing the package.
                for row_key in sorted(baseline_rows):
                    if (entity_name, row_key) in touched:
                        continue
                    left = baseline_rows.get(row_key)
                    right = persisted_rows.get(row_key)
                    if right is None:
                        differences.append(f"{entity_name}:{row_key}:row")
                        continue
                    for field in current_entity["headers"]:
                        if field not in current_entity["auditFields"] and left[field] != right[field]:
                            differences.append(f"{entity_name}:{row_key}:{field}")
            requested = "unchanged"
            candidate_value = "not populated by design"
            persisted_value = "unchanged" if not differences else differences[:25]
            passed = not differences
            detail = f"Unexpected difference count: {len(differences)}."
        matrix_row = {
                "requirementId": requirement["id"],
                "requirement": requirement["requirement"],
                "requested": requested,
                "candidate": candidate_value,
                "persisted": persisted_value,
                "passed": passed,
                "detail": detail,
            }
        if raw_differences:
            matrix_row["rawDifferences"] = raw_differences
        if semantic_equivalences:
            matrix_row["semanticEquivalences"] = semantic_equivalences
        matrix.append(matrix_row)
    return {
        "schemaVersion": SCHEMA_VERSION,
        "status": "PASS" if all(row["passed"] for row in matrix) else "FAIL",
        "task": contract["task"],
        "baselineSha256": baseline.archive_sha256,
        "candidateSha256": candidate.archive_sha256,
        "exportSha256": persisted.archive_sha256,
        "requirementMatrix": matrix,
        "mismatchCount": sum(not row["passed"] for row in matrix),
    }


def make_rollback(
    contract: dict[str, Any],
    template_path: Path,
    before_path: Path,
    current_path: Path,
    forward_blueprint_path: Path,
    rollback_blueprint_path: Path,
    rollback_requirements_path: Path,
    output_path: Path,
) -> dict[str, Any]:
    raise AdapterError("Rollback is unsupported: this skill is create-only and cannot update, delete or end-date existing setups.")


def _validate_manifest_environment(package: PackageData, environment: str) -> None:
    """Compare independently selected context with native package provenance."""
    if not isinstance(environment, str) or not environment.strip():
        raise AdapterError("Selected environment is required.")
    if package.metadata["ProcessEnv"].strip().casefold() != environment.strip().casefold():
        raise AdapterError("Native package environment differs from selected environment; refresh matching source evidence.")


def normalized_manifest(
    contract: dict[str, Any],
    package_path: Path,
    environment: str,
    base_url: str,
    template_only: bool,
    baseline_path: Path | None = None,
) -> dict[str, Any]:
    if template_only and baseline_path is None:
        _, members, _ = _read_archive(package_path)
        if "CSVTemplateSummary.xls" in members:
            raise AdapterError("A CSV Template Report manifest requires --baseline with its matching current export.")
    if template_only and baseline_path is not None:
        baseline = _read_package(baseline_path, contract)
        _validate_manifest_environment(baseline, environment)
        layout, evidence = _read_build_template(contract, package_path, baseline)
        if evidence["format"] == "csv-template-report":
            report = _read_template_report(package_path)
            return {"environment": environment, "nativeEnvironment": baseline.metadata["ProcessEnv"], "baseUrl": base_url,
                    "taskName": contract["task"]["name"], "taskCode": contract["task"]["code"],
                    "status": baseline.metadata["ProcessStatus"], "templateOnly": True,
                    "release": baseline.metadata["ProcessRelease"], "processId": baseline.metadata["ESSRequestId"],
                    "schemaFingerprint": _schema_fingerprint(contract, layout),
                    "selectedTaskCodes": [contract["task"]["code"]], "definedTaskCodes": [contract["task"]["code"]],
                    "members": report["members"], "headers": {entity["member"]: layout.headers[entity["name"]]
                         for entity in contract["package"]["entities"]},
                    "populatedMembers": [], "unrelatedPopulatedMembers": [],
                    "sourceFormat": evidence["format"], "templateEvidence": evidence}
    package = _read_package(package_path, contract)
    _validate_manifest_environment(package, environment)
    populated = [
        entity["member"]
        for entity in contract["package"]["entities"]
        if package.rows[entity["name"]]
    ]
    return {
        "environment": environment,
        "nativeEnvironment": package.metadata["ProcessEnv"],
        "baseUrl": base_url,
        "taskName": contract["task"]["name"],
        "taskCode": contract["task"]["code"],
        "status": package.metadata["ProcessStatus"],
        "templateOnly": template_only,
        "release": package.metadata["ProcessRelease"],
        "processId": package.metadata["ESSRequestId"],
        "schemaFingerprint": _schema_fingerprint(contract, package),
        "selectedTaskCodes": [contract["task"]["code"]],
        "definedTaskCodes": [contract["task"]["code"]],
        "members": package.member_names,
        "headers": {
            entity["member"]: package.headers[entity["name"]]
            for entity in contract["package"]["entities"]
        },
        "populatedMembers": populated,
        "unrelatedPopulatedMembers": [],
    }


def _bool_arg(value: str) -> bool:
    lowered = value.lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    raise argparse.ArgumentTypeError("Expected true or false.")


def _add_common(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--contract", type=Path, default=_default_contract_path())
    parser.add_argument("--report", type=Path)
    parser.add_argument("--output-root", type=Path, default=Path.cwd(),
                        help="Approved artifact root; defaults to the current working directory.")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    manifest = sub.add_parser("manifest", help="Normalize one exact-task source ZIP.")
    _add_common(manifest)
    manifest.add_argument("--package", type=Path, required=True)
    manifest.add_argument("--environment", required=True)
    manifest.add_argument("--base-url", required=True)
    manifest.add_argument("--template-only", type=_bool_arg, required=True)
    manifest.add_argument("--baseline", type=Path, help="Matching current export required to bind a CSV Template Report.")

    normalize = sub.add_parser("normalize", help="Validate a Codex-normalized business design.")
    _add_common(normalize)
    normalize.add_argument("--baseline", type=Path, required=True)
    normalize.add_argument("--request", type=Path, required=True)
    normalize.add_argument("--design", type=Path, required=True)
    normalize.add_argument("--blueprint-output", type=Path, required=True)
    normalize.add_argument("--preview-output", type=Path, required=True)
    normalize.add_argument("--requirements-output", type=Path, required=True)

    for name in ("build", "validate", "determinism"):
        command = sub.add_parser(name)
        _add_common(command)
        command.add_argument("--template", type=Path, required=True)
        command.add_argument("--baseline", type=Path, required=True)
        command.add_argument("--blueprint", type=Path, required=True)
        command.add_argument("--requirements", type=Path, required=True)
        if name == "build":
            command.add_argument("--output", type=Path, required=True)
        elif name == "validate":
            command.add_argument("--package", type=Path, required=True)

    rollback = sub.add_parser("rollback", help="Unsupported for this create-only task; exits without reading or writing files.")
    _add_common(rollback)
    rollback.add_argument("--template", type=Path, required=True)
    rollback.add_argument("--before", type=Path, required=True)
    rollback.add_argument("--current", type=Path, required=True)
    rollback.add_argument("--forward-blueprint", type=Path, required=True)
    rollback.add_argument("--blueprint-output", type=Path, required=True)
    rollback.add_argument("--requirements-output", type=Path, required=True)
    rollback.add_argument("--output", type=Path, required=True)

    reconcile_parser = sub.add_parser("reconcile")
    _add_common(reconcile_parser)
    reconcile_parser.add_argument("--baseline", type=Path, required=True)
    reconcile_parser.add_argument("--candidate", type=Path, required=True)
    reconcile_parser.add_argument("--blueprint", type=Path, required=True)
    reconcile_parser.add_argument("--requirements", type=Path, required=True)
    reconcile_parser.add_argument("--export", type=Path, required=True)
    return parser.parse_args(argv)


def _command_succeeded(command: str, result: dict[str, Any]) -> bool:
    if command == "manifest":
        return result.get("status") == "COMPLETED"
    return result.get("status", "PASS") == "PASS"


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        with _artifact_root(args.output_root):
            return _run_command(args)
    except (AdapterError, OSError) as exc:
        failure = {"schemaVersion": SCHEMA_VERSION, "status": "FAIL",
                   "errors": [{"code": "ARTIFACT_ROOT_ERROR", "message": str(exc)}]}
        print(json.dumps(failure, indent=2, sort_keys=True), file=sys.stderr)
        return 2


def _run_command(args) -> int:
    report_allowed = False
    try:
        report_allowed = _prepare_cli_paths(args)
        contract = _load_contract(args.contract)
        if args.command == "manifest":
            result = normalized_manifest(
                contract,
                args.package,
                args.environment,
                args.base_url,
                args.template_only,
                args.baseline,
            )
        elif args.command == "normalize":
            blueprint, preview, requirements = normalize_design(
                contract, args.baseline, args.request, args.design
            )
            _write_json(args.blueprint_output, blueprint)
            _write_json(args.preview_output, preview)
            _write_json(args.requirements_output, requirements)
            result = preview
        elif args.command == "build":
            result = build_candidate(
                contract,
                args.template,
                args.baseline,
                args.blueprint,
                args.requirements,
                args.output,
            )
        elif args.command == "validate":
            result = validate_candidate(
                contract,
                args.template,
                args.baseline,
                args.blueprint,
                args.requirements,
                args.package,
            )
        elif args.command == "determinism":
            result = determinism_check(
                contract,
                args.template,
                args.baseline,
                args.blueprint,
                args.requirements,
            )
        elif args.command == "rollback":
            result = make_rollback(
                contract,
                args.template,
                args.before,
                args.current,
                args.forward_blueprint,
                args.blueprint_output,
                args.requirements_output,
                args.output,
            )
        elif args.command == "reconcile":
            result = reconcile(
                contract,
                args.baseline,
                args.candidate,
                args.blueprint,
                args.requirements,
                args.export,
            )
        else:
            raise AdapterError(f"Unknown command {args.command!r}.")
        if args.report:
            _write_json(args.report, result)
        print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))
        return 0 if _command_succeeded(args.command, result) else 2
    except (AdapterError, OSError) as exc:
        failure = {
            "schemaVersion": SCHEMA_VERSION,
            "status": "FAIL",
            "errors": [{"code": "ADAPTER_ERROR", "message": str(exc)}],
        }
        if report_allowed and not args.report.exists() and not args.report.is_symlink():
            try:
                _write_json(args.report, failure)
            except AdapterError:
                pass  # Preserve the original failure; never overwrite a raced output.
        print(json.dumps(failure, indent=2, sort_keys=True), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
