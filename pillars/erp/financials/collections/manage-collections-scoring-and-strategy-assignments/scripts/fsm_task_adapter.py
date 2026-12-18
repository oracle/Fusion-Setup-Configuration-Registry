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
import json
import os
import re
import sys
import tempfile
import zipfile
from dataclasses import dataclass
from contextlib import contextmanager
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path, PurePosixPath
from typing import Any
from xml.etree import ElementTree


SCHEMA_VERSION = "fscr-fsm-task-adapter-v1"
MAX_MEMBER_BYTES = 10 * 1024 * 1024
MAX_TOTAL_BYTES = 100 * 1024 * 1024
MAX_COMPRESSION_RATIO = 100
SUCCESS_STATUS_CODES = frozenset({"COMPLETED", "COMPLETED_WARNINGS"})


class AdapterError(ValueError):
    """A safe, user-correctable adapter failure."""


def _sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _sha256_path(path: Path) -> str:
    return _sha256_bytes(path.read_bytes())


def _canonical_bytes(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode('utf-8')


def _read_json(path: Path) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise AdapterError(f"Cannot read valid JSON from {path}: {exc}") from exc


def _write_json(path: Path, value: Any) -> None:
    content = (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + '\n').encode('utf-8')
    with _new_output(path) as stream:
        stream.write(content)


def _default_contract_path() -> Path:
    return Path(__file__).resolve().parents[1] / "e2e-adapter.json"


def _load_contract(path: Path) -> dict[str, Any]:
    contract = _read_json(path)
    if not isinstance(contract, dict):
        raise AdapterError("Adapter contract must be a JSON object.")
    if contract.get("schemaVersion") not in (SCHEMA_VERSION, "fscr-fsm-task-adapter-v2"):
        raise AdapterError(
            f"Unsupported adapter schema: {contract.get('schemaVersion')!r}."
        )
    task = contract.get("task")
    package = contract.get("package")
    if not isinstance(task, dict) or not task.get("name") or not task.get("code"):
        raise AdapterError("Adapter contract lacks exact task identity.")
    if not isinstance(package, dict) or not package.get("entities"):
        raise AdapterError("Adapter contract lacks package entities.")
    for entity in package["entities"]:
        _nullable_key_fields(entity)
        _derived_date_aliases(entity)
    return contract


def _derived_date_aliases(entity: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Accept only explicit same-entity date aliases, never name heuristics."""
    aliases = entity.get("derivedDateAliases", {})
    if not isinstance(aliases, dict):
        raise AdapterError("derivedDateAliases must be an object.")
    protected = set(entity.get("keyFields", [])) | set(entity.get("auditFields", []))
    for field, rule in aliases.items():
        if not isinstance(rule, dict):
            raise AdapterError("Derived date alias requires a source-backed rule.")
        source = rule.get("sourceField")
        evidence = rule.get("sourceIds")
        sentinel = rule.get("blankWhenSourceEquals")
        if (field == source or field not in entity["headers"] or source not in entity["headers"]
                or field in protected or source in aliases
                or entity.get("types", {}).get(field) != "date"
                or entity.get("types", {}).get(source) != "date"
                or not isinstance(evidence, list) or not evidence
                or any(not isinstance(s, str) or not s.strip() for s in evidence)
                or not isinstance(sentinel, str)):
            raise AdapterError("Invalid source-backed derived date alias contract.")
        try:
            if date.fromisoformat(sentinel).isoformat() != sentinel:
                raise ValueError()
        except ValueError as exc:
            raise AdapterError("Derived date alias requires a strict ISO sentinel.") from exc
    return aliases


def _derived_date_value(rule: dict[str, Any], row: dict[str, str]) -> str:
    raw = row[rule["sourceField"]]
    if raw == "":
        return ""
    for pattern in ("%Y-%m-%d", "%Y/%m/%d"):
        try:
            value = datetime.strptime(raw, pattern).date().isoformat()
            if datetime.strptime(raw, pattern).strftime(pattern) != raw:
                continue
            return "" if value == rule["blankWhenSourceEquals"] else value
        except ValueError:
            continue
    raise AdapterError("Derived date alias source is not a supported calendar date.")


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


def _node_sequence_policy(contract: dict[str, Any]) -> dict[str, str] | None:
    policy = contract["package"].get("nodeSequencePolicy")
    if policy is None:
        return None  # Legacy descriptors retain exact entity-bound checks.
    if not isinstance(policy, dict) or set(policy) != {"mode", "sourceEvidence", "xmlFileByEntity"}:
        raise AdapterError("Invalid nodeSequencePolicy contract.")
    evidence = policy["sourceEvidence"]
    groups = policy["xmlFileByEntity"]
    names = {entity["name"] for entity in contract["package"]["entities"]}
    if (policy["mode"] != "export-local"
            or not isinstance(evidence, list) or not evidence
            or any(not isinstance(item, str) or not item.strip() for item in evidence)
            or not isinstance(groups, dict) or set(groups) != names
            or any(not isinstance(value, str) or not value.strip() for value in groups.values())):
        raise AdapterError("Export-local sequencing requires source evidence and exact XML-file mapping for every entity.")
    return groups


def _read_package(path: Path, contract: dict[str, Any]) -> PackageData:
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
    if metadata["ProcessStatus"].strip().upper() not in SUCCESS_STATUS_CODES:
        raise AdapterError(
            f"Package process status is not successful: {metadata['ProcessStatus']!r}."
        )
    if not metadata["ProcessEnv"] or not metadata["ProcessRelease"]:
        raise AdapterError("Package metadata must declare ProcessEnv and ProcessRelease.")
    object_contracts = _metadata_object_contracts(root)
    sequence_groups = _node_sequence_policy(contract)
    sequence_slots: dict[tuple[str, int, int], str] = {}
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
        if sequence_groups is None and actual_node_sequence != expected_node_sequence:
            raise AdapterError(
                f"Metadata node sequence for {entity['name']} is {actual_node_sequence!r}, "
                f"expected {expected_node_sequence!r} from e2e-adapter.json."
            )
        if sequence_groups is not None:
            path_parts = actual["nodePath"].split("/")
            if not actual["nodePath"].startswith("/") or not all(path_parts[1:]) or len(path_parts) % 2 != 1:
                raise AdapterError(f"Invalid paired XML node path for {entity['name']}.")
            # XmlCSVAMImpl scopes its TreeMap by XML file and hierarchy level.
            slot = (sequence_groups[entity["name"]], len(path_parts) // 2, int(actual_node_sequence))
            if slot in sequence_slots:
                raise AdapterError(f"NodeSequence collision in XML file/level: {sequence_slots[slot]} and {entity['name']}.")
            sequence_slots[slot] = entity["name"]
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


def _validate_new_outputs(outputs, inputs):
    if outputs:
        _require_safe_output_support()
    resolved_outputs = [_checked_output_path(path) for path in outputs]
    resolved_inputs = {path.resolve() for path in inputs}
    if len(resolved_outputs) != len(set(resolved_outputs)):
        raise AdapterError('Output paths must be distinct.')
    for path in resolved_outputs:
        if path in resolved_inputs:
            raise AdapterError(f'Output path overlaps an input: {path}.')
        if any((other in path.parents for other in resolved_outputs)):
            raise AdapterError('An output file cannot be another output parent directory.')
        if any((parent.exists() and (not parent.is_dir()) for parent in path.parents)):
            raise AdapterError(f'Output parent is not a directory: {path}.')


def _checked_output_path(path: Path) -> Path:
    """The CLI selects the destination; package/design data never selects it."""
    path = Path(path).expanduser()
    if '..' in path.parts:
        raise AdapterError('Output paths cannot contain parent traversal.')
    path = Path(os.path.abspath(path))
    for part in (path, *path.parents):
        if part.is_symlink() or (hasattr(part, 'is_junction') and part.is_junction()):
            raise AdapterError(f'Linked output paths are not allowed: {part}.')
    if path.exists():
        raise AdapterError(f'Output path already exists; refusing to overwrite: {path}.')
    return path


def _require_safe_output_support():
    if not (os.open in os.supports_dir_fd and os.mkdir in os.supports_dir_fd and hasattr(os, 'O_DIRECTORY') and hasattr(os, 'O_NOFOLLOW')):
        raise AdapterError('Safe output creation is unsupported on this platform.')


@contextmanager
def _new_output(path: Path):
    """Create exactly the caller-selected new file, without following links."""
    _require_safe_output_support()
    path = _checked_output_path(path)
    parent_fd = None
    try:
        if os.open in os.supports_dir_fd and hasattr(os, 'O_NOFOLLOW'):
            parent_fd = os.open(path.anchor, os.O_RDONLY | os.O_DIRECTORY)
            for part in path.parent.parts[1:]:
                try:
                    os.mkdir(part, mode=448, dir_fd=parent_fd)
                except FileExistsError:
                    pass
                child_fd = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent_fd)
                os.close(parent_fd)
                parent_fd = child_fd
            fd = os.open(path.name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 384, dir_fd=parent_fd)
            stream = os.fdopen(fd, 'wb')
        else:
            raise AdapterError('Safe output creation became unavailable.')
        with stream:
            yield stream
    except OSError as exc:
        raise AdapterError(f'Cannot create safe new output {path}: {exc}') from exc
    finally:
        if parent_fd is not None:
            os.close(parent_fd)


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


def _nullable_key_fields(entity: dict[str, Any]) -> set[str]:
    """Opt-in blank strings only; missing components and null values stay invalid."""
    rules = entity.get("nullableKeyFields", {})
    if not isinstance(rules, dict):
        raise AdapterError("nullableKeyFields must be a source-backed mapping.")
    keys = set(entity.get("keyFields", []))
    if rules and (not set(rules) < keys or set(rules) & set(entity.get("auditFields", []))):
        raise AdapterError("Nullable keys must be a proper subset of non-audit keyFields.")
    for field, rule in rules.items():
        if (str(entity.get("types", {}).get(field) or "string") != "string"
                or not isinstance(rule, dict) or set(rule) != {"sourceIds", "boundary"}
                or not isinstance(rule.get("sourceIds"), list) or not rule["sourceIds"]
                or any(not isinstance(s, str) or not s.strip() for s in rule["sourceIds"])
                or not isinstance(rule.get("boundary"), str) or not rule["boundary"].strip()
                or field in entity.get("requiredFields", [])
                or field in entity.get("createDefaults", {})):
            raise AdapterError("Invalid source-backed nullable key contract for " + field)
        domain = entity.get("valueContracts", {}).get(field, {})
        if (domain.get("constraintKind") in {"fixed-enumeration", "seeded-enumeration"}
                and domain.get("extensible") is False
                and "" not in {str(item.get("code")) for item in domain.get("allowedValues", [])}):
            raise AdapterError("Nullable key conflicts with closed value domain for " + field)

    return set(rules)


def _row_key(entity: dict[str, Any], row: dict[str, str]) -> tuple[str, ...]:
    return tuple(row.get(field, "") for field in entity["keyFields"])


def _target_tuple(entity: dict[str, Any], target: dict[str, Any]) -> tuple[str, ...]:
    return tuple(str(target.get(field, "")) for field in entity["keyFields"])


def _strict_assignment_date(raw: str) -> date:
    """Read only the complete canonical or evidenced CSV calendar form."""
    if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", raw):
        return date.fromisoformat(raw)
    if re.fullmatch(r"[0-9]{4}/[0-9]{2}/[0-9]{2}", raw):
        return datetime.strptime(raw, "%Y/%m/%d").date()
    raise ValueError("Expected a complete YYYY-MM-DD or YYYY/MM/DD calendar date.")


def _assignment_transport_date(entity: dict[str, Any], field: str) -> bool:
    return field in {"StartDate", "EndDate"} and entity.get("types", {}).get(field) == "date"


def _transport_requested_value(entity: dict[str, Any], field: str, value: Any) -> str:
    """Preserve ISO intent; emit the exact task's evidenced slash CSV dates.

    SRC-ORACLE-FSM-CSV-DATE-FORMAT-26D and selected task current export:
    only declared StartDate/EndDate date columns, never strings/dateTime.
    """
    raw = str(value)
    if _assignment_transport_date(entity, field):
        if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", raw) is None:
            raise AdapterError("Requested assignment dates require strict YYYY-MM-DD intent.")
        return date.fromisoformat(raw).isoformat().replace("-", "/")
    return raw


def _validate_field_value(entity: dict[str, Any], field: str, value: Any, operation_id: str) -> None:
    expected = entity['types'].get(field, 'string') or 'string'
    lowered = expected.lower()
    if lowered in {'datetime', 'timestamp'} or 'timestamp' in lowered:
        normalized_type = 'dateTime'
    elif lowered == 'date' or ('date' in lowered and 'time' not in lowered):
        normalized_type = 'date'
    elif lowered in {'integer', 'short'}:
        normalized_type = 'int'
    elif lowered in {'number', 'float', 'double', 'bigdecimal'}:
        normalized_type = 'decimal'
    else:
        normalized_type = expected
    valid = False
    if normalized_type == 'string':
        valid = isinstance(value, str)
    elif normalized_type in {'int', 'long'}:
        valid = isinstance(value, int) and (not isinstance(value, bool)) or (isinstance(value, str) and re.fullmatch('[+-]?\\d+', value.strip()) is not None)
    elif normalized_type == 'decimal':
        if isinstance(value, (int, float)) and (not isinstance(value, bool)):
            candidate = str(value)
        elif isinstance(value, str):
            candidate = value.strip()
        else:
            candidate = ''
        if candidate:
            try:
                valid = Decimal(candidate).is_finite()
            except InvalidOperation:
                valid = False
    elif normalized_type == 'date':
        if isinstance(value, str) and value.strip():
            try:
                if re.fullmatch('[0-9]{4}-[0-9]{2}-[0-9]{2}', value) is None:
                    raise ValueError('Canonical date must be YYYY-MM-DD.')
                date.fromisoformat(value)
                valid = True
            except ValueError:
                valid = False
    elif normalized_type == 'dateTime':
        if isinstance(value, str) and value.strip():
            candidate = value.strip()
            if candidate.endswith('Z'):
                candidate = candidate[:-1] + '+00:00'
            try:
                datetime.fromisoformat(candidate)
                valid = True
            except ValueError:
                valid = False
    else:
        valid = isinstance(value, str)
    if not valid:
        raise AdapterError(f"Operation {operation_id} field {entity['name']}.{field} expects a source-compatible {expected} value; received {type(value).__name__}.")
    length_constraint = entity.get('fieldConstraints', {}).get(field)
    if length_constraint and isinstance(value, str):
        maximum = int(length_constraint['maxLength'])
        unit = str(length_constraint['lengthUnit'])
        actual = len(value) if unit == 'characters' else len(value.encode('utf-8'))
        if actual > maximum:
            raise AdapterError(f"Operation {operation_id} field {entity['name']}.{field} exceeds the source-backed maximum length of {maximum} {unit}; received {actual}. Shorten the business value and regenerate the preview.")
    value_contract = entity.get('valueContracts', {}).get(field)
    if value_contract and value_contract.get('constraintKind') in {'fixed-enumeration', 'seeded-enumeration'} and (value_contract.get('extensible') is False):
        allowed = {str(item.get('code', '')) for item in value_contract.get('allowedValues', [])}
        if str(value) not in allowed:
            choices = ', '.join((str(item.get('label', '')) for item in value_contract.get('allowedValues', []) if str(item.get('label', ''))))
            raise AdapterError(f"Operation {operation_id} field {entity['name']}.{field} has an unsupported business value; choose one of: {choices}.")


def _normalize_field_value(
    entity: dict[str, Any], field: str, value: Any, operation_id: str
) -> Any:
    """Map a business label/synonym to its source-backed package value."""
    value_contract = entity.get("valueContracts", {}).get(field)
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
    nullable = _nullable_key_fields(entity)
    result: dict[tuple[str, ...], dict[str, str]] = {}
    for number, row in enumerate(package.rows[entity["name"]], start=2):
        key = _row_key(entity, row)
        if any(field not in row or row[field] is None or (value == "" and field not in nullable)
               for field, value in zip(entity["keyFields"], key)):
            raise AdapterError(
                f"{entity['member']} row {number} has a blank key component."
            )
        if key in result:
            raise AdapterError(
                f"{entity['member']} contains duplicate key {key!r}."
            )
        result[key] = row
    return result


DFF_CONTEXT = "AttributeCategory"
DFF_SEGMENTS = tuple(f"Attribute{i}" for i in range(1, 16))
DFF_FIELDS = frozenset((DFF_CONTEXT, *DFF_SEGMENTS))


def _assignment_dff_prerequisites(blueprint, entity, operation, baseline=None,
                                  override_fields=(), actual_row=None):
    """Check request-scoped context/column evidence, not target configuration.

    The workflow supplies evidence from its supported target reader. This local
    check does not authenticate that reader, infer deployment/value-set rules,
    or turn synthetic fixture evidence into a live qualification.
    """
    values = operation.get("values", {})
    requested = set(values) & DFF_FIELDS
    if not requested:
        return set()
    if operation.get("action") == "update" and baseline is None:
        raise AdapterError(f"conditionally blocked field {entity['name']} {sorted(requested)}: DFF_BASELINE_REQUIRED: DFF updates require the current row for effective-context and preservation checks.")
    records = [item for item in blueprint.get("prerequisites", [])
              if isinstance(item, dict) and item.get("entity") == entity["name"]
              and item.get("field") in requested
              and item.get("resolver") == "RESOLVER-ASSIGNMENTS-DFF"
              and item.get("operationId") == operation["id"]
              and item.get("status") == "satisfied"]
    proofs = [item.get("evidence") for item in records]
    # Preserve the existing explicitly approved FSM-validation route for an
    # evidence gap. It is not accepted as verified context/segment evidence.
    if requested <= set(override_fields) and not proofs:
        return {(entity["name"], field, "RESOLVER-ASSIGNMENTS-DFF")
                for field in requested}
    if (not proofs or requested - {item["field"] for item in records}
            or any(not isinstance(p, dict) for p in proofs)):
        raise AdapterError(f"conditionally blocked field {entity['name']} {sorted(requested)}: DFF_CONTEXT_EVIDENCE_REQUIRED: supply operation-scoped target context/segment evidence for each requested DFF field.")
    proof = proofs[0]
    if any(p != proof for p in proofs[1:]):
        raise AdapterError("DFF_EVIDENCE_AMBIGUOUS: conflicting evidence for one operation.")
    environment = blueprint.get("resolvedScope", {}).get("environment")
    if (proof.get("schemaVersion") != "assignment-dff-context-evidence-v1"
            or type(proof.get("applicationId")) is not int
            or proof.get("applicationId") != 695
            or proof.get("flexfieldCode") != "IEX_STRATEGY_ASSIGNMENT_MATRIX"
            or not isinstance(environment, str) or not environment.strip()
            or proof.get("environment") != environment
            or not isinstance(proof.get("sourceReference"), str)
            or not proof["sourceReference"].strip()
            or not isinstance(proof.get("sourceSha256"), str)
            or re.fullmatch(r"[0-9a-f]{64}", proof["sourceSha256"]) is None):
        raise AdapterError("DFF_EVIDENCE_IDENTITY: require exact DFF, environment and source reference/hash.")
    contexts = proof.get("contexts")
    globals_ = proof.get("globalSegments", [])

    def columns_valid(columns):
        return (isinstance(columns, list)
                and all(isinstance(c, str) and c in DFF_SEGMENTS for c in columns)
                and len(columns) == len(set(columns)))

    if (not isinstance(contexts, dict) or not columns_valid(globals_)
            or any(not isinstance(context, str) or not context.strip()
                   or not columns_valid(columns) for context, columns in contexts.items())):
        raise AdapterError("DFF_SEGMENT_EVIDENCE: require exact context-to-Attribute-column arrays; context names alone are insufficient.")
    before = {}
    if operation["action"] == "update" and baseline is not None:
        before = _row_index(baseline, entity).get(_target_tuple(entity, operation["targetKey"]), {})
    row = {**before, **values} if actual_row is None else actual_row
    if any(values[field] is None or not str(values[field]).strip() for field in requested):
        raise AdapterError("DFF_CLEAR_UNVERIFIED: blank/null DFF intent needs the existing governed application-validation route; omission preserves values.")
    context = row.get(DFF_CONTEXT, "")
    if context is None:
        context = ""
    context_changed = context != before.get(DFF_CONTEXT, "")
    context_required = (DFF_CONTEXT in requested or context_changed
                        or bool((requested & set(DFF_SEGMENTS)) - set(globals_)))
    if (not isinstance(context, str)
            or (context_required and context and context not in contexts)):
        raise AdapterError("DFF_CONTEXT_NOT_VERIFIED: effective AttributeCategory is not in the target context evidence.")
    selected = set(contexts.get(context, []))
    if selected & set(globals_):
        raise AdapterError("DFF_SEGMENT_EVIDENCE: a selected column is ambiguous between global and context mappings.")
    # A context switch changes the meaning of retained populated segments too.
    checked = set(DFF_SEGMENTS) if context_changed else requested & set(DFF_SEGMENTS)
    populated = {field for field in checked if row.get(field) is not None and str(row.get(field, "")).strip()}
    unmapped = populated - selected - set(globals_)
    if unmapped:
        code = "DFF_CONTEXT_REQUIRED" if not context else "DFF_SEGMENT_NOT_VERIFIED"
        raise AdapterError(f"{code}: no effective context/global column evidence for {sorted(unmapped)}.")
    return {(entity["name"], field, "RESOLVER-ASSIGNMENTS-DFF")
            for field in requested}


ASSIGNMENT_REFERENCE_RESOLVERS = {
    "Name": "RESOLVER-ASSIGNMENTS-BU",
    "Name1": "RESOLVER-ASSIGNMENTS-PROFILE",
    "ScoreName": "RESOLVER-ASSIGNMENTS-SCORE",
    **{field: "RESOLVER-ASSIGNMENTS-GROUP" for field in
       ("GroupName", "GroupName1", "GroupName2", "GroupName3")},
    **{field: "RESOLVER-ASSIGNMENTS-BU-CURRENCY" for field in
       ("LowSegmentCurrencyCode", "HighSegmentCurrencyCode", "PredelinqCurrencyCode")},
}
ASSIGNMENT_CONTEXT_FIELDS = ("Name", "Name1", "BusinessLevelCode",
                             "StartDate", "EndDate", "PredelinqFlag")
ASSIGNMENT_CONTEXT_TRIGGERS = frozenset(("Name", "Name1", "BusinessLevelCode",
                                       "StartDate", "EndDate", "PredelinqFlag"))


def assignment_dependency_context(row):
    """Canonical request context, not an inferred reference eligibility rule."""
    context = {field: "" if row.get(field) is None else str(row.get(field, ""))
               for field in ASSIGNMENT_CONTEXT_FIELDS}
    for field in ("StartDate", "EndDate"):
        if context[field]:
            try:
                context[field] = _strict_assignment_date(context[field]).isoformat()
            except ValueError as error:
                raise AdapterError(f"DEPENDENCY_CONTEXT_DATE: invalid effective {field}.") from error
    return context


def _assignment_dependency_prerequisites(blueprint, entity, operation,
                                        baseline=None, actual_row=None):
    """Require field/value/effective-context-bound reviewed lookup evidence.

    The owner verifies actual source contents, freshness, predicate results and
    privileges. This task validates the returned evidence contract, not a live
    lookup, an approval, a helper implementation or a self-asserted pod state.
    """
    values = operation.get("values", {})
    action = operation.get("action")
    references = set(ASSIGNMENT_REFERENCE_RESOLVERS) & set(values)
    if action != "create" and not references and not (set(values) & ASSIGNMENT_CONTEXT_TRIGGERS):
        return
    if baseline is None:
        raise AdapterError("DEPENDENCY_BASELINE_REQUIRED: reference/context changes require the current exact-task export.")
    before = (_row_index(baseline, entity).get(_target_tuple(entity, operation["targetKey"]), {})
              if action == "update" else {})
    row = {**before, **values} if actual_row is None else actual_row
    old_context = assignment_dependency_context(before)
    context = assignment_dependency_context(row)
    changed_context = {field for field in ASSIGNMENT_CONTEXT_TRIGGERS
                       if context[field] != old_context[field]}
    # Retained blank/default references on an update are not populated or
    # guessed. The owner must verify their exact current-row meaning if the
    # request changes the context that determines eligibility.
    if action == "create" or changed_context:
        references |= {"Name", "Name1", "ScoreName", "GroupName"}
        references |= {field for field in ("GroupName1", "GroupName2", "GroupName3")
                       if row.get(field) not in (None, "")}
        for amount, currency in (("LowSegmentAmount", "LowSegmentCurrencyCode"),
                                 ("HighSegmentAmount", "HighSegmentCurrencyCode"),
                                 ("PredelinqAmount", "PredelinqCurrencyCode")):
            if row.get(amount) not in (None, ""):
                if not str(row.get(currency, "")).strip():
                    raise AdapterError(f"DEPENDENCY_CURRENCY_REQUIRED: provide explicit verified {currency} for {amount}; no FSM derivation is assumed.")
                references.add(currency)
    for field in sorted(references):
        if field in values and (values[field] is None or not str(values[field]).strip()
                                or str(values[field]) == "-1"):
            raise AdapterError(f"DEPENDENCY_REFERENCE_UNVERIFIED: {entity['name']}.{field} blank/clear or synthetic sentinel intent has no proven import mapping.")
        records = [item for item in blueprint.get("prerequisites", [])
                   if isinstance(item, dict) and item.get("entity") == entity["name"]
                   and item.get("field") == field
                   and item.get("resolver") == ASSIGNMENT_REFERENCE_RESOLVERS[field]
                   and item.get("operationId") == operation["id"]]
        if len(records) != 1 or records[0].get("status") != "satisfied":
            raise AdapterError(f"conditionally blocked field {entity['name']}.{field}: DEPENDENCY_EVIDENCE_REQUIRED: supply one satisfied operation-bound verification for the effective reference and context.")
        proof = records[0].get("evidence")
        environment = blueprint.get("resolvedScope", {}).get("environment")
        if (not isinstance(proof, dict)
                or proof.get("schemaVersion") != "assignment-reference-evidence-v1"
                or not isinstance(environment, str) or not environment.strip()
                or proof.get("environment") != environment
                or proof.get("baselineSha256") != baseline.archive_sha256
                or proof.get("targetKey") != operation["targetKey"]
                or proof.get("referenceValue") != str(row.get(field, ""))
                or proof.get("context") != context
                or not isinstance(proof.get("sourceReference"), str)
                or not proof["sourceReference"].strip()
                or not isinstance(proof.get("sourceSha256"), str)
                or re.fullmatch(r"[0-9a-f]{64}", proof["sourceSha256"]) is None):
            raise AdapterError(f"DEPENDENCY_EVIDENCE_IDENTITY: {entity['name']}.{field} evidence must match this operation's exact target, value, selected environment, current baseline and effective context.")
        if (proof.get("scopeComplete") is not True
                or type(proof.get("matchCount")) is not int
                or proof.get("matchCount") != 1
                or proof.get("eligible") is not True):
            raise AdapterError(f"DEPENDENCY_REFERENCE_NOT_READY: {entity['name']}.{field} needs one eligible match from a complete authorized read; absence, ambiguity, ineligibility or incomplete scope cannot pass.")


def _satisfied_prerequisites(
    blueprint: dict[str, Any], contract: dict[str, Any]
) -> set[tuple[str, str, str]]:
    declared = {
        (entity["name"], blocker["field"]): blocker["resolver"]
        for entity in contract["package"]["entities"]
        for blocker in entity.get("conditionallyBlockedFields", [])
    }
    satisfied: set[tuple[str, str, str]] = set()
    for item in blueprint.get("prerequisites", []):
        if not isinstance(item, dict) or item.get("status") not in {
            "satisfied",
            "developer_override",
            "implementor_override",
        }:
            continue
        entity = str(item.get("entity", ""))
        field = str(item.get("field", ""))
        resolver = str(item.get("resolver", ""))
        if (
            entity
            and field
            and resolver
            and item.get("evidence")
            and declared.get((entity, field)) == resolver
            and field not in DFF_FIELDS
        ):
            satisfied.add((entity, field, resolver))
    return satisfied


def _normalized_blueprint(
    contract: dict[str, Any], design: dict[str, Any]
) -> dict[str, Any]:
    if not isinstance(design, dict):
        raise AdapterError("Normalized design input must be a JSON object.")
    operations = design.get("operations")
    if not isinstance(operations, list) or not operations:
        raise AdapterError("Design must contain at least one operation.")
    entities = _entity_map(contract)
    normalized_ops = []
    applied_defaults = list(design.get("explicitDefaults", []))
    for index, raw in enumerate(operations, start=1):
        if not isinstance(raw, dict):
            raise AdapterError(f"Operation {index} must be an object.")
        operation = dict(raw)
        operation.setdefault("id", f"OP-{index:03d}")
        operation.setdefault("action", "update")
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
    # The UI BU LOV derives this value; the FSM service has no proven default.
    # Consume only an explicit, operation-bound resolver result. Full reference
    # identity/environment/baseline/context checks still run below.
    for operation in normalized_ops:
        values = operation.get("values", {})
        if (operation.get("action") == "create" and values.get("PredelinqFlag") == "Y"
                and values.get("PredelinqAmount") not in (None, "")
                and "PredelinqCurrencyCode" not in values):
            records = design.get("prerequisites", [])
            proofs = [item for item in (records if isinstance(records, list) else [])
                      if isinstance(item, dict) and item.get("operationId") == operation["id"]
                      and item.get("field") == "PredelinqCurrencyCode"
                      and item.get("resolver") == "RESOLVER-ASSIGNMENTS-BU-CURRENCY"
                      and item.get("status") == "satisfied"]
            if len(proofs) == 1 and isinstance(proofs[0].get("evidence"), dict):
                value = proofs[0]["evidence"].get("referenceValue")
                if isinstance(value, str) and value.strip():
                    values["PredelinqCurrencyCode"] = value
                    applied_defaults.append({"operationId":operation["id"], "entity":operation["entity"],
                                             "field":"PredelinqCurrencyCode", "value":value,
                                             "sourceIds":["SRC-UI-PREDELINQ-CURRENCY-LOV"]})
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


def _evidence_unresolved_update_override_map(
    contract: dict[str, Any], blueprint: dict[str, Any]
) -> dict[str, dict[str, Any]]:
    """Validate and index narrowly scoped governed implementor overrides."""
    raw_overrides = blueprint.get("evidenceUnresolvedUpdateOverrides", [])
    if not isinstance(raw_overrides, list):
        raise AdapterError("evidenceUnresolvedUpdateOverrides must be an array.")
    if not raw_overrides:
        return {}
    policy = contract.get("normalization", {}).get(
        "evidenceUnresolvedUpdateOverridePolicy", {}
    )
    expected_policy = {
        "mode": "governed-application-validation",
        "operation": "update",
        "requiresExplicitImplementorApproval": True,
        "requiresEnvironmentAuthorization": True,
        "requiresExactOperationBinding": True,
        "requiresExactFieldBinding": True,
        "requiresImmutablePreview": True,
        "requiresCandidateSpecificApproval": True,
        "requiresPreserveOtherValues": True,
        "requiresPreserveUnspecifiedRows": True,
        "singleSubmissionOnly": True,
        "automaticRetryAllowed": False,
        "authoritativeValidator": "FSM",
        "executionOwner": "runbook-and-core.data-loader",
    }
    if policy != expected_policy:
        raise AdapterError(
            "Adapter does not declare the complete governed evidence-unresolved update override policy."
        )
    operations = {
        str(item.get("id", "")): item
        for item in blueprint.get("operations", [])
        if isinstance(item, dict) and str(item.get("id", ""))
    }
    entities = _entity_map(contract)
    indexed: dict[str, dict[str, Any]] = {}
    seen_ids: set[str] = set()
    for position, item in enumerate(raw_overrides, start=1):
        if not isinstance(item, dict):
            raise AdapterError(
                f"Evidence-unresolved update override {position} must be an object."
            )
        override_id = item.get("id")
        operation_id = item.get("operationId")
        entity_name = item.get("entity")
        fields = item.get("fields")
        if not isinstance(override_id, str) or not override_id:
            raise AdapterError(
                f"Evidence-unresolved update override {position} requires a stable id."
            )
        if override_id in seen_ids:
            raise AdapterError(f"Duplicate evidence override id {override_id!r}.")
        seen_ids.add(override_id)
        if not isinstance(operation_id, str) or operation_id not in operations:
            raise AdapterError(
                f"Evidence override {override_id} must bind to one exact operation id."
            )
        if operation_id in indexed:
            raise AdapterError(
                f"Operation {operation_id} has more than one evidence-unresolved override."
            )
        operation = operations[operation_id]
        if operation.get("action") != "update":
            raise AdapterError(
                f"Evidence override {override_id} may apply only to an update operation."
            )
        if entity_name != operation.get("entity") or entity_name not in entities:
            raise AdapterError(
                f"Evidence override {override_id} must bind to the operation's exact entity."
            )
        ownership = entities[entity_name].get("operationOwnership", {}).get(
            "update"
        )
        if ownership is not None and ownership.get("implementorTarget") is not True:
            raise AdapterError(
                f"Evidence override {override_id} cannot bypass entity-operation ownership; "
                f"{entity_name!r} is not an implementor target for update."
            )
        if (
            not isinstance(fields, list)
            or not fields
            or any(not isinstance(field, str) or not field for field in fields)
            or len(fields) != len(set(fields))
        ):
            raise AdapterError(
                f"Evidence override {override_id} requires unique exact field names."
            )
        unresolved = dict(entities[entity_name].get("unresolvedUpdateFields", {}))
        # DFF lifecycle columns are mapped; deployed metadata/clear semantics
        # can still be unresolved for this request. Preserve the existing exact
        # field-bound informed FSM-validation option for those evidence gaps.
        for blocker in entities[entity_name].get("conditionallyBlockedFields", []):
            if blocker["field"] in DFF_FIELDS and blocker["resolver"] == "RESOLVER-ASSIGNMENTS-DFF":
                unresolved[blocker["field"]] = {"overrideEligible": True}
        ineligible = [
            field
            for field in fields
            if field not in unresolved or unresolved[field].get("overrideEligible") is not True
        ]
        if ineligible:
            raise AdapterError(
                f"Evidence override {override_id} includes ineligible fields: {sorted(ineligible)}."
            )
        if item.get("implementorApproval") != "accept-evidence-uncertainty":
            raise AdapterError(
                f"Evidence override {override_id} requires explicit informed implementor approval."
            )
        acknowledgement = item.get("uncertaintyAcknowledgement")
        if not isinstance(acknowledgement, str) or not acknowledgement.strip():
            raise AdapterError(
                f"Evidence override {override_id} requires an uncertainty acknowledgement."
            )
        if item.get("singleSubmissionOnly") is not True:
            raise AdapterError(
                f"Evidence override {override_id} must be limited to one submission."
            )
        if item.get("automaticRetryAllowed") is not False:
            raise AdapterError(
                f"Evidence override {override_id} must prohibit automatic retry."
            )
        if operation.get("preserveOtherValues", True) is not True or operation.get(
            "preserveUnspecifiedRows", True
        ) is not True:
            raise AdapterError(
                f"Evidence override {override_id} requires full value and row preservation."
            )
        warning_matches = [
            warning
            for warning in blueprint.get("warnings", [])
            if isinstance(warning, dict)
            and warning.get("code") == "EVIDENCE_UNRESOLVED_UPDATE_OVERRIDE"
            and warning.get("operationId") == operation_id
            and warning.get("entity") == entity_name
            and set(warning.get("fields", [])) == set(fields)
            and str(warning.get("message", "")).strip()
        ]
        if len(warning_matches) != 1:
            raise AdapterError(
                f"Evidence override {override_id} requires one matching immutable-preview warning."
            )
        indexed[operation_id] = item
    return indexed


def _missing_required_create_fields(
    entity: dict[str, Any], row: dict[str, Any]
) -> list[str]:
    """Apply the declared non-null create contract without requiring update fields."""
    return [
        field
        for field in entity.get("requiredFields", [])
        if row.get(field) is None
        or (isinstance(row.get(field), str) and not row[field].strip())
    ]


def _validate_blueprint(
    contract: dict[str, Any],
    blueprint: dict[str, Any],
    baseline: PackageData | None = None,
) -> None:
    task = blueprint.get("task")
    if task != {"name": contract["task"]["name"], "code": contract["task"]["code"]}:
        raise AdapterError("Blueprint task identity differs from the adapter contract.")
    operations = blueprint.get("operations")
    if not isinstance(operations, list) or not operations:
        raise AdapterError("Blueprint must contain at least one operation.")
    entities = _entity_map(contract)
    allowed = set(contract["normalization"]["supportedOperations"])
    satisfied = _satisfied_prerequisites(blueprint, contract)
    evidence_overrides = _evidence_unresolved_update_override_map(
        contract, blueprint
    )
    seen_ids: set[str] = set()
    seen_targets: set[tuple[str, tuple[str, ...]]] = set()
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
            if (
                action == "create"
                and field in blocked
                and (entity_name, field, blocked[field]["resolver"]) not in satisfied
            ):
                raise AdapterError(
                    f"Operation {operation_id} creates conditionally blocked key field "
                    f"{entity_name}.{field}: {blocked[field]['reason']}"
                )
        target_tuple = _target_tuple(entity, target)
        nullable = _nullable_key_fields(entity)
        if any(value == "" and field not in nullable
               for field, value in zip(entity["keyFields"], target_tuple)):
            raise AdapterError(f"Operation {operation_id} has a blank target key.")
        target_identity = (entity_name, target_tuple)
        if target_identity in seen_targets:
            raise AdapterError(
                f"More than one operation targets {entity_name} {target_tuple!r}."
            )
        seen_targets.add(target_identity)
        values = operation.get("values")
        if not isinstance(values, dict) or not values:
            raise AdapterError(f"Operation {operation_id} must supply values.")
        for field, rule in _derived_date_aliases(entity).items():
            if field in values and rule["sourceField"] in values:
                expected = _derived_date_value(rule, values)
                actual = values[field]
                if actual != expected and not (expected and _requested_value_equivalence(entity, field, expected, expected, actual)):
                    raise AdapterError(f"Operation {operation_id} supplies contradictory source and derived dates.")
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
        override_fields = set(evidence_overrides.get(operation_id, {}).get("fields", []))
        operation_satisfied = satisfied | _assignment_dff_prerequisites(
            blueprint, entity, operation, baseline, override_fields)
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
            unproven = (set(values) - update_fields) | (override_fields & DFF_FIELDS)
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
            if field in blocked and (
                entity_name, field, blocked[field]["resolver"]
            ) not in operation_satisfied and not (
                operation_id in evidence_overrides
                and field in set(evidence_overrides[operation_id].get("fields", []))
            ):
                raise AdapterError(
                    f"Operation {operation_id} changes conditionally blocked field "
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
        if action == "create":
            missing = _missing_required_create_fields(entity, {**target, **values})
            if missing:
                raise AdapterError(
                    f"Operation {operation_id} create requires nonblank required "
                    f"fields: {missing}. Supply the explicit business values "
                    "before generating a candidate."
                )
        _assignment_dependency_prerequisites(blueprint, entity, operation, baseline)
    if baseline is not None:
        _validate_assignment_set(contract, baseline, blueprint)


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
    blueprint = _normalized_blueprint(contract, design)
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
        "requirementCount": len(requirements),
    }
    return blueprint, preview, requirements


def _validate_assignment_set(contract, baseline, blueprint, actual_rows=None):
    """UI predicates on the effective baseline plus complete proposed batch.

    Literal finite-end OR is intentional (ManageSegmentMatrixBean:855/1122).
    Predelinquent scope omits ProfileClassId in that source. No sentinel/ID
    mapping is inferred from blank exported display values.
    """
    for entity in contract["package"]["entities"]:
        name = entity["name"]
        original = _row_index(baseline, entity)
        effective = {key:dict(row) for key,row in original.items()}
        touched = set()
        for op in blueprint["operations"]:
            if op["entity"] != name:
                continue
            key = _target_tuple(entity, op["targetKey"])
            before = original.get(key, {})
            row = {**before, **op["targetKey"], **op["values"]}
            if actual_rows is not None:
                row = next((r for r in actual_rows[name] if _row_key(entity,r)==key), row)
            effective[key] = row
            end = row.get("EndDate", "")
            old_end = before.get("EndDate", "")
            if end and (not old_end or _strict_assignment_date(end) != _strict_assignment_date(old_end)):
                raw_today = blueprint.get("resolvedScope", {}).get("validationDate")
                try:
                    today = date.fromisoformat(raw_today)
                    if raw_today != today.isoformat():
                        raise ValueError()
                except (TypeError, ValueError):
                    raise AdapterError("ASSIGN_VALIDATION_DATE_REQUIRED: supply explicit target UI calendar day as resolvedScope.validationDate (YYYY-MM-DD); no workstation-date default.")
                if _strict_assignment_date(end) < today:
                    raise AdapterError("ASSIGN_END_BEFORE_TODAY: changed EndDate must not precede the target UI calendar day.")
            if op["action"] == "create" or any(
                    field in op["values"] and str(row.get(field,"")) != str(before.get(field,""))
                    for field in ("EnabledFlag","BusinessLevelCode","Name","Name1","PredelinqFlag","StartDate","EndDate")):
                touched.add(key)
        def scope(row):
            if row.get("PredelinqFlag", "") not in ("", "N", "Y", None):
                return None
            pre = row.get("PredelinqFlag") == "Y"
            fields = ("BusinessLevelCode","Name") if pre else ("BusinessLevelCode","Name","Name1")
            return (pre, *(row.get(f,"") for f in fields))
        def conflict(left, right):
            start, other_start = left.get("StartDate"), right.get("StartDate")
            if not start or not other_start:
                raise AdapterError("ASSIGN_SCOPE_DATE_UNRESOLVED: enabled matching scope requires both start dates.")
            start, other_start = _strict_assignment_date(start), _strict_assignment_date(other_start)
            end, other_end = left.get("EndDate"), right.get("EndDate")
            end = _strict_assignment_date(end) if end else None
            other_end = _strict_assignment_date(other_end) if other_end else None
            return ((end is None and other_end is None)
                    or (end is None and other_end is not None and other_end >= start)
                    or (other_end is None and end is not None and other_start <= end)
                    or (end is not None and other_end is not None and (other_end >= start or other_start <= end)))
        for key in touched:
            row = effective[key]
            if row.get("EnabledFlag") != "Y":
                continue
            if scope(row) is None:
                raise AdapterError("ASSIGN_BRANCH_UNRESOLVED: selected enabled row has an unqualified PredelinqFlag.")
            for other_key, other in effective.items():
                if other_key != key and other.get("EnabledFlag") == "Y" and scope(row) == scope(other) and conflict(row,other):
                    raise AdapterError("ASSIGN_DUPLICATE_SCOPE: enabled assignments violate the inspected UI scope/date predicate; names alone do not establish uniqueness.")


def assignment_rule_issues(row: dict[str, str]) -> list[dict[str, str]]:
    """Reviewed EO predicates; does not infer UI duplicate or sentinel behavior.

    Source: SRC-VIEW-STRATEGYASSIGNMENTMATRIXEOIMPL-JAVA.
    Decimal days are intentional. No prerequisite master data is created here.
    """
    from decimal import Decimal, InvalidOperation
    from datetime import date
    issues = []

    def fail(code, message):
        issues.append({'code': code, 'message': message})

    def amount(field):
        raw = row.get(field, '')
        if raw == '':
            return None
        try:
            value = Decimal(str(raw))
            if not value.is_finite() or value <= 0:
                fail('ASSIGN_POSITIVE', field+' must be a finite positive number.')
            return value if value.is_finite() else None
        except InvalidOperation:
            fail('ASSIGN_NUMBER', field+' must be decimal.')
            return None

    low = amount('LowSegmentAmount')
    high = amount('HighSegmentAmount')
    for field, group in [('LowSegmentAmount','GroupName1'),('HighSegmentAmount','GroupName2')]:
        if bool(row.get(field, '')) != bool(row.get(group, '')):
            fail('ASSIGN_PAIR', field+' and '+group+' must be supplied together.')
    if low is not None and high is not None and high <= low:
        fail('ASSIGN_ORDER', 'High segment amount must exceed low segment amount.')
    if row.get('StartDate') and row.get('EndDate'):
        try:
            if _strict_assignment_date(str(row['StartDate'])) > _strict_assignment_date(str(row['EndDate'])):
                fail('ASSIGN_DATES', 'StartDate must not exceed EndDate.')
        except ValueError:
            fail('ASSIGN_DATES', 'Assignment dates must be valid calendar dates.')
    if row.get('PredelinqFlag') == 'Y':
        for field in ['Name','GroupName3','PredelinqAmount','PredelinqDays']:
            if not row.get(field):
                fail('ASSIGN_PREDELINQ_REQUIRED', field+' is required for predelinquent intent.')
        if row.get('Name') == '-1':
            fail('ASSIGN_PREDELINQ_BU', 'Predelinquent BU cannot be the synthetic sentinel.')
        amount('PredelinqAmount')
        amount('PredelinqDays')
    return issues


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
        if operation["action"] == "update":
            row = dict(_row_index(baseline, entity)[key])
        elif operation["action"] == "create":
            row = {header: "" for header in entity["headers"]}
            row.update({field: str(value) for field, value in operation["targetKey"].items()})
        else:
            raise AdapterError(f"Unsupported action {operation['action']!r}.")
        row.update({field: _transport_requested_value(entity, field, value)
                    for field, value in operation["values"].items()})
        issues = assignment_rule_issues(row)
        if issues:
            raise AdapterError('; '.join(issue['message'] for issue in issues))
        for field in entity["auditFields"]:
            row[field] = ""
        output[entity["name"]].append(row)
    for entity_name, rows in output.items():
        entity = entities[entity_name]
        rows.sort(key=lambda row: _row_key(entity, row))
    return output


def _all_updates_already_satisfied(
    contract: dict[str, Any],
    baseline: PackageData,
    blueprint: dict[str, Any],
) -> bool:
    """Suppress a whole request only when every requested value already persists."""
    entities = _entity_map(contract)
    for operation in blueprint["operations"]:
        if operation["action"] != "update":
            return False
        entity = entities[operation["entity"]]
        key = _target_tuple(entity, operation["targetKey"])
        before = _row_index(baseline, entity).get(key)
        if before is None or any(
            before[field] != _transport_requested_value(entity, field, value)
            for field, value in operation["values"].items()
        ):
            return False
    return True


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
    with _new_output(output_path) as stream, zipfile.ZipFile(stream, "w") as archive:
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
    try:
        _validate_assignment_set(contract, baseline, blueprint, actual_rows=candidate.rows)
    except (AdapterError, ValueError) as error:
        issues.append({"code":"ASSIGN_SET_INVALID", "message":str(error)})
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
        before = baseline_rows.get(key, {header: "" for header in entity["headers"]})
        if operation["action"] == "create":
            issues.extend(
                {
                    "code": "REQUIRED_CREATE_FIELD",
                    "field": field,
                    "message": (
                        f"{entity['name']} {key!r} required create field "
                        f"{field} is blank in the candidate."
                    ),
                }
                for field in _missing_required_create_fields(entity, row)
            )
        issues.extend(assignment_rule_issues(row))
        try:
            _assignment_dependency_prerequisites(blueprint, entity, operation,
                                                baseline, actual_row=row)
        except AdapterError as error:
            issues.append({"code": "DEPENDENCY_CONTEXT_INVALID", "message": str(error)})
        try:
            override_fields = set(_evidence_unresolved_update_override_map(
                contract, blueprint).get(operation["id"], {}).get("fields", []))
            _assignment_dff_prerequisites(blueprint, entity, operation, baseline,
                                          override_fields, actual_row=row)
        except AdapterError as error:
            issues.append({"code": "DFF_CONTEXT_SEGMENT_INVALID", "message": str(error)})
        for field, value in operation["values"].items():
            expected = _transport_requested_value(entity, field, value)
            if row[field] != expected:
                issues.append(
                    {"code": "VALUE_MISMATCH", "message": f"{entity['name']} {key!r} {field} is {row[field]!r}, expected transport {expected!r} for canonical intent {str(value)!r}."}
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
    template = _read_package(template_path, contract)
    baseline = _read_package(baseline_path, contract)
    candidate = _read_package(candidate_path, contract)
    _validate_source_pair(contract, template, baseline)
    blueprint = _read_json(blueprint_path)
    requirements = _read_json(requirements_path)
    _validate_blueprint(contract, blueprint, baseline)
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
        "templateSha256": template.archive_sha256,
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
    template = _read_package(template_path, contract)
    baseline = _read_package(baseline_path, contract)
    _validate_source_pair(contract, template, baseline)
    blueprint = _read_json(blueprint_path)
    requirements = _read_json(requirements_path)
    _validate_blueprint(contract, blueprint, baseline)
    if not isinstance(requirements, list):
        raise AdapterError("Requirements file must contain a JSON array.")
    _requirement_contract(contract, blueprint, requirements)
    if _all_updates_already_satisfied(contract, baseline, blueprint):
        return {
            "schemaVersion": SCHEMA_VERSION,
            "status": "NO_OP",
            "task": contract["task"],
            "baselineSha256": baseline.archive_sha256,
            "designSha256": _sha256_bytes(_canonical_bytes(blueprint)),
            "reason": "All requested update values already match the current-data baseline; no candidate ZIP was written.",
        }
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


def determinism_check(contract: dict[str, Any], template_path: Path, baseline_path: Path, blueprint_path: Path, requirements_path: Path) -> dict[str, Any]:
    with tempfile.TemporaryDirectory(prefix='fscr-adapter-') as directory:
        first = Path(directory) / 'candidate-a.zip'
        second = Path(directory) / 'candidate-b.zip'
        first_result = build_candidate(contract, template_path, baseline_path, blueprint_path, requirements_path, first)
        second_result = build_candidate(contract, template_path, baseline_path, blueprint_path, requirements_path, second)
        if first_result['status'] == 'NO_OP' or second_result['status'] == 'NO_OP':
            if first_result['status'] != second_result['status'] or first.exists() or second.exists():
                raise AdapterError('No-op determinism produced inconsistent candidate state.')
            return {'schemaVersion': SCHEMA_VERSION, 'status': 'NO_OP', 'identicalBytes': True, 'firstSha256': None, 'secondSha256': None, 'candidateWritten': False, 'reason': 'Both builds are already satisfied; neither writes a candidate.'}
        first_sha = _sha256_path(first)
        second_sha = _sha256_path(second)
    return {'schemaVersion': SCHEMA_VERSION, 'status': 'PASS' if first_sha == second_sha else 'FAIL', 'firstSha256': first_sha, 'secondSha256': second_sha, 'identicalBytes': first_sha == second_sha}


def _requested_value_equivalence(
    entity: dict[str, Any],
    field: str,
    requested: str,
    candidate: str,
    persisted: str,
) -> dict[str, Any] | None:
    """Bind canonical intent, required CSV transport and exported calendar day."""
    declared_type = str(entity.get("types", {}).get(field, "")).strip()
    if not _assignment_transport_date(entity, field):
        return None
    if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", requested) is None:
        return None
    if re.fullmatch(r"[0-9]{4}/[0-9]{2}/[0-9]{2}", persisted) is None:
        return None
    try:
        requested_date = datetime.strptime(requested, "%Y-%m-%d").date()
        persisted_date = datetime.strptime(persisted, "%Y/%m/%d").date()
        if candidate != requested_date.isoformat().replace("-", "/"):
            return None
    except ValueError:
        return None
    if requested_date != persisted_date:
        return None
    return {
        "ruleId": "FSCR.ASSIGNMENTS.DATE.STRICT_SLASH_TRANSPORT",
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
            "SRC-ORACLE-FSM-CSV-DATE-FORMAT-26D; selected task exported YYYY/MM/DD dates",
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
            passed = (not _assignment_transport_date(entity, field)
                      and candidate_value == requested and persisted_value == requested)
            if not passed:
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
            aliases = {field: rule for field, rule in _derived_date_aliases(entity).items()
                       if rule["sourceField"] in operation["values"]}
            differences = []
            if before is None or candidate_row is None or persisted_row is None:
                differences.append("target row unavailable")
            else:
                for field in entity["headers"]:
                    if field in aliases and field not in operation["values"]:
                        expected = _derived_date_value(aliases[field], persisted_row)
                        actual = persisted_row[field]
                        candidate_display = candidate_row[field]
                        candidate_expected = _derived_date_value(aliases[field], candidate_row)
                        candidate_valid = candidate_display == before[field] or candidate_display == candidate_expected or (
                            candidate_expected and _requested_value_equivalence(entity, field, candidate_expected, candidate_expected, candidate_display))
                        persisted_valid = actual == expected or (
                            expected and _requested_value_equivalence(entity, field, expected, expected, actual))
                        if not candidate_valid or not persisted_valid:
                            differences.append(field)
                        semantic_equivalences.append({
                            "ruleId": "FSCR.DERIVED.DATE_ALIAS", "field": field,
                            "sourceField": aliases[field]["sourceField"],
                            "sourceIds": aliases[field]["sourceIds"],
                            "expected": expected, "persisted": actual,
                            "candidate": candidate_display, "passed": bool(candidate_valid and persisted_valid),
                        })
                    elif field not in allowed and (
                        candidate_row[field] != before[field]
                        or persisted_row[field] != before[field]
                    ):
                        differences.append(field)
            requested = "unchanged"
            candidate_value = "unchanged" if not differences else differences
            persisted_value = "unchanged" if not differences else differences
            passed = not differences
            detail = "Checked preservation and explicitly declared derived date relationships." if aliases else "Preserved all non-requested, non-audit target fields."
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


def _rollback_field_value(entity: dict[str, Any], field: str, raw: str) -> str:
    """Convert a declared exported date to the rollback blueprint's ISO form.

    This is an internal FSM export boundary, not customer-input or locale
    inference. Keep other field types and the original export evidence intact.
    """
    lowered = (entity.get("types", {}).get(field, "string") or "string").lower()
    if "time" in lowered or not (lowered == "date" or "date" in lowered):
        return raw
    for pattern, shape in (("%Y-%m-%d", r"\d{4}-\d{2}-\d{2}"),
                           ("%Y/%m/%d", r"\d{4}/\d{2}/\d{2}")):
        if not isinstance(raw, str) or re.fullmatch(shape, raw) is None:
            continue
        try:
            parsed = datetime.strptime(raw, pattern).date()
        except ValueError:
            break
        return parsed.isoformat()
    raise AdapterError(
        f"Rollback source field {entity['name']}.{field} has an invalid or "
        "unsupported exported date; require YYYY-MM-DD or YYYY/MM/DD. "
        "Do not infer a locale or ambiguous month/day order."
    )


def make_rollback(
    contract: dict[str, Any],
    template_path: Path,
    before_path: Path,
    current_path: Path,
    forward_blueprint_path: Path,
    rollback_blueprint_path: Path,
    rollback_requirements_path: Path,
    output_path: Path,
    dependency_evidence_path: Path | None = None,
) -> dict[str, Any]:
    _validate_new_outputs(
        [rollback_blueprint_path, rollback_requirements_path, output_path],
        [template_path, before_path, current_path, forward_blueprint_path]
        + ([dependency_evidence_path] if dependency_evidence_path is not None else []),
    )
    before = _read_package(before_path, contract)
    current = _read_package(current_path, contract)
    if before.metadata["ProcessEnv"] != current.metadata["ProcessEnv"]:
        raise AdapterError("Before and current rollback exports come from different environments.")
    if before.metadata["ProcessRelease"] != current.metadata["ProcessRelease"]:
        raise AdapterError("Before and current rollback exports come from different releases.")
    forward = _read_json(forward_blueprint_path)
    _validate_blueprint(contract, forward, before)
    entities = _entity_map(contract)
    operations = []
    for index, operation in enumerate(forward["operations"], start=1):
        if operation["action"] != "update":
            raise AdapterError("Automatic rollback currently supports update operations only.")
        entity = entities[operation["entity"]]
        key = _target_tuple(entity, operation["targetKey"])
        original_row = _row_index(before, entity).get(key)
        current_row = _row_index(current, entity).get(key)
        if original_row is None or current_row is None:
            raise AdapterError(f"Rollback target {entity['name']} {key!r} is missing.")
        # An unknown/failed forward result is not authority to overwrite state.
        # Preserve the original attempt and require an exact fresh readback.
        expected = {**original_row, **{field:_transport_requested_value(entity, field, value)
                                      for field,value in operation["values"].items()}}
        for field in entity["headers"]:
            if field in entity["auditFields"]:
                continue
            if current_row[field] != expected[field] and not (
                    entity.get("types", {}).get(field) == "date"
                    and current_row[field] and expected[field]
                    and _strict_assignment_date(current_row[field]) == _strict_assignment_date(expected[field])):
                raise AdapterError("ASSIGN_ROLLBACK_STATE_UNVERIFIED: current selected row differs from the confirmed forward result; do not overwrite or retry.")
        values = {
            field: _rollback_field_value(entity, field, original_row[field])
            for field in operation["values"]
        }
        operations.append(
            {
                "id": f"RB-OP-{index:03d}",
                "action": "update",
                "entity": entity["name"],
                "targetKey": operation["targetKey"],
                "values": values,
                "preserveOtherValues": True,
                "preserveUnspecifiedRows": True,
            }
        )
    inverse_ids = {operation["id"]: f"RB-OP-{index:03d}"
                   for index, operation in enumerate(forward["operations"], start=1)}
    rollback_prerequisites = []
    for item in forward.get("prerequisites", []):
        if (isinstance(item, dict) and item.get("field") in DFF_FIELDS
                and item.get("operationId") in inverse_ids):
            item = {**item, "operationId": inverse_ids[item["operationId"]]}
        rollback_prerequisites.append(item)
    if dependency_evidence_path is not None:
        fresh = _read_json(dependency_evidence_path)
        if not isinstance(fresh, dict) or set(fresh) != {"prerequisites"} or not isinstance(fresh["prerequisites"], list):
            raise AdapterError("Rollback dependency evidence must contain only a prerequisites array.")
        rollback_prerequisites = [item for item in rollback_prerequisites
                                  if not isinstance(item, dict)
                                  or item.get("field") not in ASSIGNMENT_REFERENCE_RESOLVERS]
        rollback_prerequisites.extend(fresh["prerequisites"])
    design = {
        "operations": operations,
        "resolvedScope": forward.get("resolvedScope", {}),
        "explicitDefaults": [],
        "preservedValues": [],
        "prerequisites": rollback_prerequisites,
        "warnings": [],
    }
    rollback = _normalized_blueprint(contract, design)
    _validate_blueprint(contract, rollback, current)
    requirements = _requirements(contract, rollback)
    _write_json(rollback_blueprint_path, rollback)
    _write_json(rollback_requirements_path, requirements)
    report = build_candidate(
        contract,
        template_path,
        current_path,
        rollback_blueprint_path,
        rollback_requirements_path,
        output_path,
    )
    report["rollbackOfDesignSha256"] = _sha256_bytes(_canonical_bytes(forward))
    report["rollbackScope"] = "Restore only fields changed by the forward blueprint."
    return report


def normalized_manifest(
    contract: dict[str, Any],
    package_path: Path,
    environment: str,
    base_url: str,
    template_only: bool,
) -> dict[str, Any]:
    package = _read_package(package_path, contract)
    populated = [
        entity["member"]
        for entity in contract["package"]["entities"]
        if package.rows[entity["name"]]
    ]
    return {
        "environment": environment,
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


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    manifest = sub.add_parser("manifest", help="Normalize one exact-task source ZIP.")
    _add_common(manifest)
    manifest.add_argument("--package", type=Path, required=True)
    manifest.add_argument("--environment", required=True)
    manifest.add_argument("--base-url", required=True)
    manifest.add_argument("--template-only", type=_bool_arg, required=True)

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

    rollback = sub.add_parser("rollback", help="Build a narrow rollback for a validated update.")
    _add_common(rollback)
    rollback.add_argument("--template", type=Path, required=True)
    rollback.add_argument("--before", type=Path, required=True)
    rollback.add_argument("--current", type=Path, required=True)
    rollback.add_argument("--forward-blueprint", type=Path, required=True)
    rollback.add_argument("--blueprint-output", type=Path, required=True)
    rollback.add_argument("--requirements-output", type=Path, required=True)
    rollback.add_argument("--output", type=Path, required=True)
    rollback.add_argument("--dependency-evidence", type=Path,
                          help="Fresh inverse-operation reference proofs when rollback changes references or eligibility context.")

    reconcile_parser = sub.add_parser("reconcile")
    _add_common(reconcile_parser)
    reconcile_parser.add_argument("--baseline", type=Path, required=True)
    reconcile_parser.add_argument("--candidate", type=Path, required=True)
    reconcile_parser.add_argument("--blueprint", type=Path, required=True)
    reconcile_parser.add_argument("--requirements", type=Path, required=True)
    reconcile_parser.add_argument("--export", type=Path, required=True)
    return parser.parse_args(argv)


def _command_succeeded(command: str, result: dict[str, Any]) -> bool:
    if command == 'manifest':
        return result.get('status') == 'COMPLETED'
    if command in {'build', 'determinism'} and result.get('status') == 'NO_OP':
        return True
    return result.get('status', 'PASS') == 'PASS'


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    outputs_validated = False
    try:
        inputs = [getattr(args, name) for name in
                  ("contract", "package", "template", "baseline", "request", "design",
                   "blueprint", "requirements", "before", "current", "forward_blueprint",
                   "dependency_evidence", "candidate", "export")
                  if getattr(args, name, None) is not None]
        outputs = [getattr(args, name) for name in
                   ("report", "output", "blueprint_output", "preview_output", "requirements_output")
                   if getattr(args, name, None) is not None]
        _validate_new_outputs(outputs, inputs)
        outputs_validated = True
        contract = _load_contract(args.contract)
        if args.command == "manifest":
            result = normalized_manifest(
                contract,
                args.package,
                args.environment,
                args.base_url,
                args.template_only,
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
                args.dependency_evidence,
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
    except AdapterError as exc:
        failure = {
            "schemaVersion": SCHEMA_VERSION,
            "status": "FAIL",
            "errors": [{"code": "ADAPTER_ERROR", "message": str(exc)}],
        }
        if outputs_validated and getattr(args, "report", None):
            try:
                _write_json(args.report, failure)
            except AdapterError:
                # Keep the primary failure when the diagnostic destination races
                # or becomes unwritable; never overwrite a successful report.
                pass
        print(json.dumps(failure, indent=2, sort_keys=True), file=sys.stderr)
        return 2




if __name__ == "__main__":
    raise SystemExit(main())
