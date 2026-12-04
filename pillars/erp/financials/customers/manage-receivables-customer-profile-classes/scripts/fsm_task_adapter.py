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
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path, PurePosixPath
from typing import Any
from xml.etree import ElementTree


SCHEMA_VERSION = "fscr-fsm-task-adapter-v1"
MAX_MEMBER_BYTES = 10 * 1024 * 1024
MAX_TOTAL_BYTES = 100 * 1024 * 1024
MAX_COMPRESSION_RATIO = 100
# Exact successful status observed in this task's genuine Fusion CSV packages.
# Substring matching also accepts INCOMPLETE, UNSUCCESSFUL and error outcomes.
SUCCESS_STATUS = frozenset({"COMPLETED"})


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


def _write_json(path: Path, value: Any) -> None:
    content = (json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n").encode("utf-8")
    with _open_new_output(path) as stream:
        stream.write(content)


def _output_path(path: Path) -> Path:
    """Validate the explicit caller-approved destination without following links."""
    if ".." in path.parts:
        raise AdapterError(f"Output path contains traversal: {path}.")
    absolute = path.absolute()
    for component in [absolute, *absolute.parents]:
        if component.is_symlink() or (hasattr(component, "is_junction") and component.is_junction()):
            raise AdapterError(f"Linked output path is not allowed; use a canonical destination: {path}.")
    if absolute.exists():
        raise AdapterError(f"Refusing to overwrite existing output: {absolute}.")
    return absolute


def _open_new_output(path: Path):
    """Create exclusively through no-follow directory handles, including parents.

    The workflow supplies explicit approved workspace paths; payloads never select
    destinations. Fail closed on hosts without secure directory-relative creation.
    """
    destination = _output_path(path)
    if (os.open not in os.supports_dir_fd or os.mkdir not in os.supports_dir_fd
            or not hasattr(os, "O_NOFOLLOW") or not hasattr(os, "O_DIRECTORY")):
        raise AdapterError("Secure output creation is unavailable on this host; use a host with no-follow directory-relative file creation.")
    directory = None
    try:
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        directory = os.open(destination.anchor, flags)
        for part in destination.parts[1:-1]:
            try:
                child = os.open(part, flags, dir_fd=directory)
            except FileNotFoundError:
                try:
                    os.mkdir(part, mode=0o700, dir_fd=directory)
                except FileExistsError:
                    pass  # Re-open with no-follow; a racing link still fails.
                child = os.open(part, flags, dir_fd=directory)
            os.close(directory)
            directory = child
        descriptor = os.open(destination.name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                             0o600, dir_fd=directory)
        return os.fdopen(descriptor, "wb")
    except OSError as exc:
        raise AdapterError(f"Cannot create new output safely: {destination}: {exc.strerror}.") from exc
    finally:
        if directory is not None:
            os.close(directory)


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
                if (info.external_attr >> 16) & 0o170000 == 0o120000:
                    raise AdapterError(f"Linked ZIP members are not allowed: {info.filename!r}.")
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
    if metadata["ProcessStatus"].strip().upper() not in SUCCESS_STATUS:
        raise AdapterError(
            f"Package process status is not successful: {metadata['ProcessStatus']!r}."
        )
    if not metadata["ProcessEnv"] or not metadata["ProcessRelease"]:
        raise AdapterError("Package metadata must declare ProcessEnv and ProcessRelease.")
    object_contracts = _metadata_object_contracts(root)
    sequence_groups = _node_sequence_policy(contract)
    if sequence_groups is not None:
        expected_objects = {entity["name"] for entity in contract["package"]["entities"]}
        object_rows = [node for node in root.iter()
                       if node.tag.rsplit("}", 1)[-1] == "MigrationProcessBusinessObjectCSVMetadataVORow"]
        if set(object_contracts) != expected_objects or len(object_rows) != len(expected_objects):
            raise AdapterError("Export-local metadata must contain exactly one contract for every task business object.")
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


def _validate_new_outputs(outputs: list[Path], inputs: list[Path]) -> None:
    resolved_outputs = [_output_path(path) for path in outputs]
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


def _validate_field_value(
    entity: dict[str, Any], field: str, value: Any, operation_id: str
) -> None:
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
        unresolved = entities[entity_name].get("unresolvedUpdateFields", {})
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


def _profile_class_semantics(entity_name, row, changed, creating=False, complete_context=True):
    """Task-owned EO rules, applied to the resulting row and requested groups.

    Evidence: SRC-CODE-CLASS-EO, SRC-CODE-AMOUNT-EO and their EOImpl files.
    Target lookup membership remains with the declared resolver prerequisites.
    """
    parent = entity_name == 'AR_CUSTOMER_PROFILE_CLASS'
    def present(field):
        return row.get(field) not in (None, '')
    def relevant(*fields):
        if len(fields) > 1 and not complete_context:
            return False  # Dependent update values are checked with the fresh baseline.
        return creating or bool(set(fields) & set(changed))
    def reject(message):
        raise AdapterError(f'{entity_name}: {message}')
    def number(field):
        try:
            value = Decimal(str(row[field]))
        except (InvalidOperation, ValueError, TypeError):
            reject(f'{field} must be a finite number.')
        if not value.is_finite():
            reject(f'{field} must be a finite number.')
        return value
    nonnegative = (
        ['DiscountGraceDays', 'PaymentGraceDays', 'CreditLimit', 'OffsetDays', 'OrderAmountLimit']
        if parent else
        ['AutoRecMinReceiptAmount', 'InterestFixedAmount', 'MaxInterestCharge',
         'MinDunningAmount', 'MinDunningInvoiceAmount', 'MinFcBalanceAmount',
         'MinFcInvoiceAmount', 'MinInterestCharge', 'MinStatementAmount',
         'OverallCreditLimit', 'PenaltyFixedAmount', 'TrxCreditLimit']
    )
    for field in nonnegative:
        if relevant(field) and present(field) and number(field) < 0:
            reject(f'{field} must be nonnegative.')
    for field in ([] if parent else ['InterestRate', 'PenaltyRate', 'MinFcBalancePercent', 'MinFcInvoicePercent']):
        if relevant(field) and present(field) and not 0 <= number(field) <= 100:
            reject(f'{field} must be between 0 and 100.')
    if parent:
        if creating and str(row.get('Name', '')).upper().startswith('ORA_'):
            reject('Name cannot use the reserved ORA_ prefix.')
        if creating:
            missing_collector = [field for field in ('CollectorName', 'CollectorSetCode')
                                 if not present(field) or not str(row[field]).strip()]
            if missing_collector:
                reject('Create requires CollectorName and CollectorSetCode; missing: '
                       + ', '.join(missing_collector) + '.')
        if relevant('Tolerance') and present('Tolerance') and not -100 <= number('Tolerance') <= 100:
            reject('Tolerance must be between -100 and 100.')
        if relevant('InterestPeriodDays') and present('InterestPeriodDays') and number('InterestPeriodDays') <= 0:
            reject('InterestPeriodDays must be positive.')
        if relevant('DiscountTerms', 'DiscountGraceDays') and row.get('DiscountTerms') in (None, '', 'N'):
            if present('DiscountGraceDays') and number('DiscountGraceDays') != 0:
                reject('DiscountTerms=N or blank requires zero or blank DiscountGraceDays.')
        if relevant('Statements', 'StatementCycleName', 'CreditBalanceStatements'):
            if row.get('Statements') == 'Y' and (not present('StatementCycleName') or not present('CreditBalanceStatements')):
                reject('Statements=Y requires StatementCycleName and CreditBalanceStatements.')
            if row.get('Statements') == 'N' and (present('StatementCycleName') or row.get('CreditBalanceStatements') != 'N'):
                reject('Statements=N requires no StatementCycleName and CreditBalanceStatements=N.')
        if relevant('ConsInvFlag', 'StandardTermName') and row.get('ConsInvFlag') == 'Y' and not present('StandardTermName'):
            reject('ConsInvFlag=Y requires StandardTermName and its target resolution.')
        if relevant('InterestCharges', 'LateChargeCalculationTrx', 'InterestPeriodDays') and row.get('InterestCharges') == 'Y':
            if not present('LateChargeCalculationTrx'):
                reject('InterestCharges=Y requires LateChargeCalculationTrx.')
            if row.get('LateChargeCalculationTrx') != 'AVG_DAILY_BALANCE' and not present('InterestPeriodDays'):
                reject('InterestCharges=Y requires InterestPeriodDays except AVG_DAILY_BALANCE.')
        if relevant('LateChargeType', 'LateChargeTermName', 'StandardTextName'):
            late = row.get('LateChargeType')
            if late in ('DM', 'INV') and not present('LateChargeTermName'):
                reject('LateChargeType DM/INV requires LateChargeTermName.')
            if late == 'ADJ' and (present('LateChargeTermName') or present('StandardTextName')):
                reject('LateChargeType ADJ requires no terms or standard message text.')
    else:
        if len(str(row.get('AR_CUSTOMER_PROFILE_CLASS.Name', ''))) > 30:
            reject('AR_CUSTOMER_PROFILE_CLASS.Name exceeds the parent Name maximum of 30 characters.')
        if relevant('OverallCreditLimit', 'TrxCreditLimit') and present('OverallCreditLimit') and present('TrxCreditLimit'):
            if number('OverallCreditLimit') < number('TrxCreditLimit'):
                reject('OverallCreditLimit must be at least TrxCreditLimit.')
        for prefix in ('Interest', 'Penalty'):
            selector = prefix + 'Type'
            choices = {'FIXED_RATE': prefix + 'Rate', 'FIXED_AMOUNT': prefix + 'FixedAmount', 'CHARGES_SCHEDULE': prefix + 'ScheduleName'}
            if relevant(selector, *choices.values()):
                selected = row.get(selector)
                populated = {field for field in choices.values() if present(field)}
                expected = {choices[selected]} if selected in choices else set()
                if selected not in (None, '', *choices) or populated != expected:
                    reject(f'{selector} requires exactly its matching rate, amount or schedule; all may be blank together.')
        for prefix in ('MinFcBalance', 'MinFcInvoice'):
            selector = prefix + 'OverdueType'
            choices = {'AMOUNT': prefix + 'Amount', 'PERCENT': prefix + 'Percent'}
            if relevant(selector, *choices.values()):
                selected = row.get(selector)
                populated = {field for field in choices.values() if present(field)}
                expected = {choices[selected]} if selected in choices else set()
                if selected not in (None, '', *choices) or populated != expected:
                    reject(f'{selector} requires exactly the matching amount or percent; all may be blank together.')


def _validate_profile_reference_evidence(blueprint, operation):
    """Check caller-supplied evidence binding; never perform a network lookup.

    The active workflow must establish provenance and bind its environment to
    the core session. This guard does not authenticate supplied evidence.
    """
    if operation['entity'] != 'AR_CUSTOMER_PROFILE_CLASS':
        return
    required = {
        'ExchangeRateType': 'RES-AR_CUSTOMER_PROFILE_CLASS-ExchangeRateType',
        'CreditCurrencyCode': 'RES-AR_CUSTOMER_PROFILE_CLASS-CreditCurrencyCode',
        'CreditReviewCycle': 'RES-AR_CUSTOMER_PROFILE_CLASS-CreditReviewCycle',
        'StmtDeliveryMethod': 'RES-AR_CUSTOMER_PROFILE_CLASS-StmtDeliveryMethod',
        'ConsBillLevel': 'RES-AR_CUSTOMER_PROFILE_CLASS-ConsBillLevel',
        'ConsInvType': 'RES-AR_CUSTOMER_PROFILE_CLASS-ConsInvType',
    }
    for field, resolver in required.items():
        value = operation['values'].get(field)
        if value in (None, ''):
            continue
        matches = [item for item in blueprint.get('prerequisites', [])
                   if isinstance(item, dict) and item.get('entity') == operation['entity']
                   and item.get('field') == field and item.get('resolver') == resolver
                   and item.get('operationId') == operation['id']]
        error = f"Operation {operation['id']} requires exact target evidence for {field}."
        if len(matches) != 1 or matches[0].get('status') != 'satisfied':
            raise AdapterError(error)
        evidence = matches[0].get('evidence')
        if (not isinstance(evidence, dict)
                or evidence.get('requestedValue') != value
                or type(evidence.get('matchCount')) is not int
                or evidence['matchCount'] != 1
                or evidence.get('paginationComplete') is not True
                or any(not isinstance(evidence.get(key), str) or not evidence[key].strip()
                       for key in ('environment', 'checkedAt', 'source', 'method'))):
            raise AdapterError(error)
        methods = {'GET', 'UI_READ', 'FSM_EXPORT'} if field in {'ConsBillLevel', 'ConsInvType'} else {'GET'}
        if evidence['method'] not in methods:
            raise AdapterError(error)
        try:
            checked = datetime.fromisoformat(evidence['checkedAt'].replace('Z', '+00:00'))
        except ValueError as exc:
            raise AdapterError(error) from exc
        if checked.tzinfo is None:
            raise AdapterError(error)


# Native import mappings are common to create/update (AMImpl 258-655), before
# key recovery/readXML (658-678). These are portable input groups, never IDs.
_PROFILE_REFERENCE_GROUPS = {
    "AR_CUSTOMER_PROFILE_CLASS": (
        ("RES-AUTOCASH", ("AutocashHierarchyName",), "AutoCashHierarchyVO.AltKey", "active"),
        ("RES-AUTOCASH", ("AutocashHierarchyNameForAdr",), "AutoCashHierarchyVO.AltKey", "active"),
        ("RES-AUTOMATCH", ("AutomatchRuleName",), "AutomatchRuleVO.AltKey", "exists"),
        ("RES-COLLECTOR", ("CollectorName", "CollectorSetCode"), "CollectorVO.CollectorVOCriteria", "active"),
        ("RES-EXCEPTION", ("ExceptionRuleName", "ExceptionRuleSetCode"), "ExceptionRuleVO.AltKey", "exists"),
        ("RES-TERMS", ("StandardTermName", "StandardTermSetCode"), "PaymentTermVO.AltKey", "standard_term"),
        ("RES-TERMS", ("LateChargeTermName", "LateChargeTermSetCode"), "PaymentTermVO.AltKey", "late_term"),
        ("RES-TEXT", ("StandardTextName",), "StandardTextVO.AltKey", "effective"),
        ("RES-CYCLE", ("StatementCycleName",), "StatementCycleVO.AltKey", "active"),
        ("RES-GROUPING", ("GroupingRuleName",), "TransactionRequestGroupingRuleVO.AltKey", "effective"),
        ("RES-ANALYST", ("CreditAnalyst",), "PersonPVO.findByNameEmailPhone", "analyst"),
        ("RES-CONSOLIDATED", ("ConsolidatedBillTermName",), "ConsolidatedBillingTermServiceVO.AltKey", "exists"),
    ),
    "AR_CUSTOMER_PROFILE_CLASS_AMT": (
        ("RES-CONVERSION", ("UserConversionType",), "DailyConversionTypeVO.DailyConversionTypeVOCriteria", "conversion"),
        ("RES-SCHEDULE", ("InterestScheduleName",), "ChargeScheduleVO.AltKey", "exists"),
        ("RES-SCHEDULE", ("PenaltyScheduleName",), "ChargeScheduleVO.AltKey", "exists"),
    ),
}


def _validate_profile_named_references(blueprint, operation, row, entity, baseline):
    """Validate offline resolution contracts, not the authenticity of receipts.

    The trusted workflow performs a supported read of the complete native
    reference domain, verifies target/principal and rechecks the captured
    candidate before preview. JSON and digests are not provenance or approval.
    Native max-one queries and existing profile exports cannot prove uniqueness.
    Live resolver/capture/approval records remain in the active session memory.
    """
    creating = operation['action'] == 'create'
    values = operation['values']
    qualified = set()
    for resolver, fields, domain, rule in _PROFILE_REFERENCE_GROUPS.get(entity['name'], ()):
        touched = set(fields) & set(values)
        dependency_changed = (rule in {'standard_term', 'late_term'}
                              and 'ConsInvFlag' in values and bool(row.get(fields[0])))
        # Collector has no portable import default and its FK is mandatory.
        if not touched and not dependency_changed and not (creating and resolver == 'RES-COLLECTOR'):
            continue
        error = f"Operation {operation['id']} requires exact reference evidence for {fields[0]}. "
        def reject(detail):
            raise AdapterError(error + detail)
        if not creating and any(values[f] in (None, '') for f in touched):
            reject('Explicit reference clear/null update has no supported native mapping.')
        selected = {field: row.get(field, '') or '' for field in fields}
        if creating and not any(selected.values()) and resolver != 'RES-COLLECTOR':
            qualified.update((field, resolver) for field in touched)
            continue
        if any(not isinstance(v, str) or not v.strip() for v in selected.values()):
            reject('The complete resulting business reference tuple is required.')
        matches = [p for p in blueprint.get('prerequisites', []) if isinstance(p, dict)
                   and p.get('resolver') == resolver and p.get('entity') == entity['name']
                   and p.get('field') == fields[0] and p.get('operationId') == operation['id']]
        if len(matches) != 1 or matches[0].get('status') != 'satisfied':
            reject('Missing, duplicate or waived prerequisite.')
        ev = matches[0].get('evidence')
        if not isinstance(ev, dict) or ev.get('schema') != 'fscr-profile-reference-evidence-v1':
            reject('Structured resolution evidence is required.')
        digest = lambda value: isinstance(value, str) and re.fullmatch(r'[0-9a-f]{64}', value) is not None
        op_hash = _sha256_bytes(_canonical_bytes({k: operation[k] for k in ('id', 'action', 'entity', 'targetKey', 'values')}))
        if (ev.get('operationSha256') != op_hash or ev.get('entity') != entity['name']
                or ev.get('targetKey') != operation['targetKey'] or ev.get('requestedTuple') != selected):
            reject('Operation, target or resulting tuple changed after resolution.')
        if any(not isinstance(ev.get(k), str) or not ev[k].strip()
               for k in ('environment', 'release', 'principal', 'baseUrl', 'checkedAt', 'source', 'targetIdentity')):
            reject('Target, principal, source, returned identity and checked time are mandatory.')
        if not ev['baseUrl'].startswith('https://') or not digest(ev.get('baselineSha256')):
            reject('Target origin and baseline binding are mandatory.')
        try:
            checked = datetime.fromisoformat(ev['checkedAt'].replace('Z', '+00:00'))
        except ValueError:
            reject('Invalid checked time.')
        if checked.tzinfo is None:
            reject('Checked time must include a timezone.')
        if baseline is not None and (ev['baselineSha256'] != baseline.archive_sha256
                or ev['environment'] != baseline.metadata['ProcessEnv']
                or ev['release'] != baseline.metadata['ProcessRelease']):
            reject('Evidence baseline, environment or release differs from the current export.')
        row_hash = _sha256_bytes(_canonical_bytes({f: row.get(f, '') for f in entity['headers']}))
        if not digest(ev.get('resultingRowSha256')) or ((creating or baseline is not None)
                and ev['resultingRowSha256'] != row_hash):
            reject('Resulting row and its conditional dependencies changed.')
        if (ev.get('method') not in {'GET', 'UI_READ', 'FSM_EXPORT'}
                or ev.get('sourceKind') != 'native-reference-domain'
                or ev.get('nativeDomain') != domain or ev.get('nativeDomainComplete') is not True
                or type(ev.get('matchCount')) is not int or ev['matchCount'] != 1
                or ev.get('paginationComplete') is not True):
            reject('One match in the complete native reference domain must be established independently of max-one import queries.')
        if len(fields) == 2:
            sc = ev.get('setResolution')
            if (not isinstance(sc, dict) or sc.get('setCode') != selected[fields[1]]
                    or type(sc.get('matchCount')) is not int or sc['matchCount'] != 1
                    or sc.get('paginationComplete') is not True
                    or not isinstance(sc.get('targetSetId'), str) or not sc['targetSetId'].strip()
                    or ev.get('resolvedSetId') != sc['targetSetId']):
                reject('SetCode must resolve uniquely to the same target SetId used by the native tuple.')
        eligible = ev.get('nativeEligibility')
        if not isinstance(eligible, dict) or eligible.get('targetExists') is not True:
            reject('Current target membership is not established.')
        # EOImpl 3657-3767; no invented active-status rule for other groups.
        if rule == 'active' and eligible.get('status') != 'A':
            reject('The native entity requires active status A.')
        if rule == 'analyst' and (type(ev.get('prefixMatchCount')) is not int
                or ev['prefixMatchCount'] != 1 or ev.get('exactDisplayName') != selected[fields[0]]):
            reject('The case-insensitive native display-name prefix domain must also be unambiguous.')
        if rule == 'conversion' and (not isinstance(eligible.get('conversionType'), str)
                or not eligible['conversionType'].strip() or eligible['conversionType'] == 'USER'):
            reject('The amount EO rejects missing conversion types and canonical USER.')
        flag = row.get('ConsInvFlag') or None
        if rule in {'standard_term', 'late_term'} and ev.get('conditionalContext') != {'ConsInvFlag': flag}:
            reject('Payment-term validation must bind the resulting ConsInvFlag.')
        # StandardTerms additionally has an unconditional non-null PaymentTermVA
        # membership validator (EO 1288-1306). Do not infer its domain from the
        # service lookup or assert undocumented filters on this UI accessor.
        if rule == 'standard_term' and (type(eligible.get('paymentTermAccessorMatchCount')) is not int
                or eligible['paymentTermAccessorMatchCount'] != 1
                or eligible.get('paymentTermAccessorComplete') is not True):
            reject('Standard term requires current exact PaymentTermVA membership.')
        timed = rule == 'effective' or (rule in {'standard_term', 'late_term'} and flag in {'Y', 'N'})
        if timed:
            now, start, end = (eligible.get(k) for k in ('databaseTimeMillis', 'startTimeMillis', 'endTimeMillis'))
            if type(now) is not int or type(start) is not int or start > now:
                reject('Native start date must be on or before target database time.')
            # Standard-term Java validation reads EndDate but does not check it.
            if rule != 'standard_term' and ('endTimeMillis' not in eligible
                    or (end is not None and (type(end) is not int or now > end))):
                reject('Native end-date condition is not satisfied.')
        if rule in {'standard_term', 'late_term'} and flag in {'Y', 'N'}:
            cycle = eligible.get('billingCyclePresent')
            if type(cycle) is not bool or (flag == 'Y' and not cycle) or (rule == 'late_term' and flag == 'N' and cycle):
                reject('Native payment-term billing-cycle condition is not satisfied.')
        qualified.update((field, resolver) for field in fields)
    return qualified


# Exact pools are declared by the task EOs and primary/secondary seed usages.
# They are not a prefix-based inference that every exported storage column is a DFF.
_PROFILE_FLEX_AR_FIELDS = tuple(["Attribute" + str(i) for i in range(1, 16)] + ["AttributeCategory"])
_PROFILE_FLEX_JG_FIELDS = tuple(["GlobalAttribute" + str(i) for i in range(1, 21)] + ["GlobalAttributeCategory"])
_PROFILE_FLEX_LEGACY_FIELDS = tuple(["JgzzAttribute" + str(i) for i in range(1, 16)] + ["JgzzAttributeCategory"])
_PROFILE_FLEX_COLUMNS = dict(zip(_PROFILE_FLEX_AR_FIELDS + _PROFILE_FLEX_JG_FIELDS,
    tuple(["ATTRIBUTE" + str(i) for i in range(1, 16)] + ["ATTRIBUTE_CATEGORY"])
    + tuple(["GLOBAL_ATTRIBUTE" + str(i) for i in range(1, 21)] + ["GLOBAL_ATTRIBUTE_CATEGORY"])))
_PROFILE_FLEX_USAGE = {
    "AR_CUSTOMER_PROFILE_CLASS": (
        {"applicationId": 222, "code": "AR_CUSTOMER_PROFILE_CLASSES_HZ",
         "usage": "AR_CUSTOMER_PROFILE_CLASSES_HZ", "table": "HZ_CUST_PROFILE_CLASSES",
         "contextField": "AttributeCategory", "fields": _PROFILE_FLEX_AR_FIELDS},
        {"applicationId": 7003, "code": "JG_HZ_CUSTOMER_PROFILES",
         "usage": "JG_HZ_CUST_PROFILE_CLASSES", "table": "HZ_CUST_PROFILE_CLASSES",
         "contextField": "GlobalAttributeCategory", "fields": _PROFILE_FLEX_JG_FIELDS},
    ),
    "AR_CUSTOMER_PROFILE_CLASS_AMT": (
        {"applicationId": 222, "code": "AR_CUST_PROF_CLASS_AMOUNTS_HZ",
         "usage": "AR_CUST_PROF_CLASS_AMOUNTS_HZ", "table": "HZ_CUST_PROF_CLASS_AMTS",
         "contextField": "AttributeCategory", "fields": _PROFILE_FLEX_AR_FIELDS},
    ),
}


def _profile_flex_operation_digest(operation):
    return _sha256_bytes(_canonical_bytes({
        key: operation[key] for key in ("id", "action", "entity", "targetKey", "values")
    }))


def _validate_profile_flexfield_evidence(blueprint, operation, row, entity, baseline):
    """Validate offline evidence bindings and constraint outcomes, not provenance.

    The workflow must actually read current deployed metadata and values, bind
    the target/principal, and recheck these results against the core capture
    before preview. Caller JSON, a digest or a PASS flag cannot authenticate that
    work. Live capture/approval evidence stays in the active session's memory.
    """
    usages = _PROFILE_FLEX_USAGE.get(entity["name"], ())
    if not usages:
        return
    values = operation["values"]
    supported = {f for usage in usages for f in usage["fields"]}
    all_storage = set(_PROFILE_FLEX_AR_FIELDS + _PROFILE_FLEX_JG_FIELDS + _PROFILE_FLEX_LEGACY_FIELDS)
    unsupported = set(values) & (all_storage - supported)
    if unsupported:
        raise AdapterError("Requested flexfield storage has no supported exact task registration: " + ", ".join(sorted(unsupported)))
    requested = set(values) & supported
    creating = operation["action"] == "create"
    if not creating and not requested:
        return
    needed = [u for u in usages if creating or set(u["fields"]) & requested]
    matches = [p for p in blueprint.get("prerequisites", [])
               if isinstance(p, dict) and p.get("entity") == entity["name"]
               and p.get("resolver") == "RES-FLEXFIELDS"
               and p.get("field") == "__CONFIGURATION__"
               and p.get("operationId") == operation["id"]]
    error = "Operation " + operation["id"] + " requires complete exact flexfield configuration evidence."
    def reject(detail):
        raise AdapterError(error + " " + detail)
    def digest(value):
        return isinstance(value, str) and re.fullmatch(r"[0-9a-f]{64}", value) is not None
    if len(matches) != 1 or matches[0].get("status") != "satisfied":
        reject("Missing, duplicate or waived prerequisite.")
    ev = matches[0].get("evidence")
    if not isinstance(ev, dict) or ev.get("schema") != "fscr-profile-flexfield-evidence-v1":
        reject("Structured source-bound evidence is required.")
    if ev.get("operationSha256") != _profile_flex_operation_digest(operation):
        reject("The operation changed after its evidence was checked.")
    if ev.get("targetKey") != operation["targetKey"] or ev.get("entity") != entity["name"]:
        reject("Wrong target identity.")
    if any(not isinstance(ev.get(k), str) or not ev[k].strip()
           for k in ("environment", "release", "principal", "baseUrl", "checkedAt", "source")):
        reject("Target, principal, source and checked time are mandatory.")
    if not ev["baseUrl"].startswith("https://") or not digest(ev.get("baselineSha256")):
        reject("Target origin and baseline binding are mandatory.")
    try:
        checked = datetime.fromisoformat(ev["checkedAt"].replace("Z", "+00:00"))
    except ValueError:
        reject("Invalid checked time.")
    if checked.tzinfo is None:
        reject("Checked time must include its timezone.")
    if baseline is not None:
        if ev["baselineSha256"] != baseline.archive_sha256:
            reject("Evidence is for a different baseline.")
        if ev["environment"] != baseline.metadata["ProcessEnv"] or ev["release"] != baseline.metadata["ProcessRelease"]:
            reject("Evidence target/release differs from the exported baseline.")
    complete_row = {field: row.get(field, "") for field in entity["headers"]}
    if not digest(ev.get("resultingRowSha256")) or ((baseline is not None or creating)
            and ev["resultingRowSha256"] != _sha256_bytes(_canonical_bytes(complete_row))):
        reject("Resulting row or dependencies changed after validation.")
    configs = ev.get("configurations")
    if not isinstance(configs, list) or len(configs) != len(needed):
        reject("Every required usage must have exactly one complete scope.")
    checked_values = ev.get("checkedValues")
    if not isinstance(checked_values, list) or any(not isinstance(v, dict) for v in checked_values):
        reject("Requested/dependent value checks must be structured.")
    for usage in needed:
        config_matches = [c for c in configs if isinstance(c, dict) and
                          all(c.get(k) == usage[k] for k in ("applicationId", "code", "usage", "table"))]
        if len(config_matches) != 1:
            reject("Missing or ambiguous application/code/usage/table join.")
        cfg = config_matches[0]
        if (type(cfg.get("applicationId")) is not int or not digest(cfg.get("metadataSha256"))
                or cfg.get("method") not in {"FLEXFIELD_ARCHIVE", "UI_READ", "GET"}
                or any(cfg.get(k) is not True for k in
                       ("deployed", "globalSegmentsComplete", "selectedContextSegmentsComplete", "constraintsComplete", "nativeValidatorsReviewed", "dependencyGraphComplete"))):
            reject("Current deployed definition, full scope and constraints are mandatory.")
        context_field = usage["contextField"]
        if usage["code"] == "JG_HZ_CUSTOMER_PROFILES" and (
                cfg.get("derivedParameters") != {"GLOBAL_COUNTRY_CODE": None}
                or cfg.get("parameterDerivationVerified") is not True):
            reject("The task-derived GLOBAL_COUNTRY_CODE must be verified; do not infer country from context spelling.")
        context = row.get(context_field, "") or ""
        if cfg.get("contextField") != context_field or cfg.get("contextValue") != context:
            reject("Wrong effective context.")
        if context:
            if type(cfg.get("contextMatchCount")) is not int or cfg["contextMatchCount"] != 1 or cfg.get("contextEnabled") is not True:
                reject("Context must have one enabled canonical match.")
        elif cfg.get("nullContextAllowed") is not True:
            reject("Blank context is not proved allowed.")
        segments = cfg.get("segments")
        if not isinstance(segments, list) or any(not isinstance(s, dict) for s in segments):
            reject("Complete current segment definitions are required.")
        effective = [s for s in segments if s.get("context") in (None, context)]
        if len(effective) != len(segments):
            reject("Segment evidence contains a different context.")
        fields = [s.get("field") for s in effective]
        if any(not isinstance(f, str) or not f for f in fields) or len(fields) != len(set(fields)):
            reject("Missing or ambiguous segment-to-field assignment.")
        for segment in effective:
            if (any(type(segment.get(k)) is not bool for k in ("enabled", "required", "readOnly"))
                    or not isinstance(segment.get("segmentCode"), str) or not segment["segmentCode"]
                    or not isinstance(segment.get("column"), str) or not segment["column"]
                    or segment.get("constraintsReviewed") is not True
                    or not isinstance(segment.get("dependencies"), list)
                    or any(not isinstance(f, str) or not f for f in segment["dependencies"])
                    or len(segment["dependencies"]) != len(set(segment["dependencies"]))):
                reject("Segment identity and all constraint dispositions are required.")
        required = {s["field"] for s in effective if s["enabled"] and s["required"]}
        context_changed = context_field in requested
        to_check = (requested & set(usage["fields"])) - {context_field}
        if creating or context_changed:
            to_check |= required
        if context_changed:
            to_check |= {s["field"] for s in effective if row.get(s["field"]) not in (None, "")}
        # Changing a driver invalidates its dependent checks; a selected field
        # also binds the driver values on which its membership depends.
        while True:
            expanded = set(to_check)
            for segment in effective:
                if segment["field"] in to_check:
                    expanded.update(segment["dependencies"])
                if set(segment["dependencies"]) & to_check:
                    expanded.add(segment["field"])
            if expanded == to_check:
                break
            to_check = expanded
        for field in required if creating or context_changed else (required & to_check):
            if field not in entity["headers"]:
                reject("Required field is absent from the task CSV: " + field)
            if row.get(field) in (None, ""):
                reject("Required field has no resulting value: " + field)
        for field in to_check:
            assignment = [s for s in effective if s["field"] == field]
            if len(assignment) != 1:
                reject("No unique current assignment for " + field)
            segment = assignment[0]
            if field not in usage["fields"] or not segment["enabled"] or segment["readOnly"]:
                reject("Unsupported, disabled or read-only assignment for " + field)
            expected_column = _PROFILE_FLEX_COLUMNS[field]
            # Context fields are checked above; segment columns use exact numbered pool.
            if segment["column"] != expected_column:
                reject("Column assignment differs from the source mapping for " + field)
            checks = [v for v in checked_values if v.get("field") == field and v.get("usage") == usage["usage"]]
            if len(checks) != 1:
                reject("Missing or duplicate value evidence for " + field)
            value = row.get(field, "")
            check = checks[0]
            if (check.get("value") != value or check.get("canonicalValue") != value
                    or any(check.get(k) is not True for k in ("typeValid", "constraintsValid"))
                    or check.get("valueSetCode") != segment.get("valueSetCode")
                    or check.get("dependentValues") != {f: row.get(f, "") for f in segment["dependencies"]}):
                reject("Value/type/constraint evidence mismatch for " + field)
            validation_type = segment.get("validationType")
            if "valueSetCode" not in segment or (validation_type != "NONE" and (
                    not isinstance(segment["valueSetCode"], str) or not segment["valueSetCode"].strip())):
                reject("The current value-set identity or explicit absence is required.")
            if validation_type not in {"NONE", "FORMAT", "FORMAT_ONLY", "INDEPENDENT", "DEPENDENT", "SUBSET", "TRANSLATED", "TABLE"}:
                reject("Unsupported value-set validation type.")
            if value in (None, ""):
                if segment["required"] or check.get("nullAllowed") is not True:
                    reject("Clear/null semantics are not proved for " + field)
            elif validation_type not in {"NONE", "FORMAT", "FORMAT_ONLY"}:
                if type(check.get("matchCount")) is not int or check["matchCount"] != 1 or check.get("paginationComplete") is not True:
                    reject("Canonical membership is missing or ambiguous for " + field)


def _validate_profile_operation(contract, blueprint, operation, baseline):
    # SRC-EDM-CLASS/AMOUNT: processing provenance is not authored business input.
    # SRC-SCOPE-PROPAGATION-EXCLUSION-V3: propagation is outside this task scope.
    # These are task capability boundaries, not claims of Oracle field rejection.
    excluded = {'ProgramApplicationId', 'ProgramId', 'ProgramUpdateDate', 'RequestId', 'WhUpdateDate'}
    if operation['entity'] == 'AR_CUSTOMER_PROFILE_CLASS':
        excluded.add('CopyMethod')
    requested = set(operation['values']) & excluded
    if requested:
        raise AdapterError(f"Operation {operation['id']} has no source-backed {operation['action']} contract for fields outside this task's authored-business-input scope: {sorted(requested)}. Preserve existing values; no uncertainty override applies.")
    _validate_profile_reference_evidence(blueprint, operation)
    entity = _entity_map(contract)[operation['entity']]
    row = {}
    if baseline is not None:
        row.update(_row_index(baseline, entity).get(_target_tuple(entity, operation['targetKey']), {}))
    row.update(operation['targetKey'])
    row.update(operation['values'])
    creating = operation['action'] == 'create'
    _profile_class_semantics(entity['name'], row, operation['values'], creating,
                             complete_context=creating or baseline is not None)
    qualified_references = _validate_profile_named_references(blueprint, operation, row, entity, baseline)
    _validate_profile_flexfield_evidence(blueprint, operation, row, entity, baseline)
    if entity['name'] == 'AR_CUSTOMER_PROFILE_CLASS_AMT' and baseline is not None:
        parent_entity = _entity_map(contract)['AR_CUSTOMER_PROFILE_CLASS']
        parents = {key[0] for key in _row_index(baseline, parent_entity)}
        parents.update(op['targetKey']['Name'] for op in blueprint['operations']
                       if op['entity'] == parent_entity['name'] and op['action'] == 'create')
        if str(operation['targetKey']['AR_CUSTOMER_PROFILE_CLASS.Name']) not in parents:
            raise AdapterError('Currency amount parent Name has no exact baseline or same-design create match.')
    return qualified_references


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
        qualified_references = _validate_profile_operation(contract, blueprint, operation, baseline)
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
            if field in blocked and (
                entity_name, field, blocked[field]["resolver"]
            ) not in satisfied and (field, blocked[field]["resolver"]) not in qualified_references and not (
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


def _profile_amount_parent_keys(blueprint: dict[str, Any]) -> set[tuple[str, ...]]:
    """Exact parent closure for this task's source-confirmed amount hierarchy.

    SRC-E2E-PROFILE-AMOUNT-PARENT-TRANSPORT-20261120: FSM skips a child CSV
    row without its parent CSV row, even when that parent exists in Fusion.
    The parent-root service readXML and ViewLink also apply to amount creates.
    These are transport dependencies, never additional business operations.
    """
    return {
        (str(operation["targetKey"]["AR_CUSTOMER_PROFILE_CLASS.Name"]),)
        for operation in blueprint["operations"]
        if operation["entity"] == "AR_CUSTOMER_PROFILE_CLASS_AMT"
    }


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
        row.update({field: str(value) for field, value in operation["values"].items()})
        for field in entity["auditFields"]:
            row[field] = ""
        output[entity["name"]].append(row)
    required_parents = _profile_amount_parent_keys(blueprint)
    if required_parents:
        parent = entities["AR_CUSTOMER_PROFILE_CLASS"]
        included = {_row_key(parent, row) for row in output[parent["name"]]}
        current = _row_index(baseline, parent)
        for key in sorted(required_parents - included):
            if key not in current:
                raise AdapterError(f"Amount transport parent {key!r} has no exact current row.")
            context = dict(current[key])
            for field in parent["auditFields"]:
                context[field] = ""
            output[parent["name"]].append(context)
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
            before[field] != str(value)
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
    with _open_new_output(output_path) as stream, zipfile.ZipFile(stream, "w") as archive:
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
    required_parents = _profile_amount_parent_keys(blueprint)
    if required_parents:
        parent = entities["AR_CUSTOMER_PROFILE_CLASS"]
        actual_parents = _row_index(candidate, parent)
        current_parents = _row_index(baseline, parent)
        for key in sorted(required_parents):
            identity = (parent["name"], key)
            row = actual_parents.get(key)
            if row is None:
                issues.append({"code": "MISSING_PARENT_CONTEXT", "message": f"Candidate lacks required amount transport parent {key!r}."})
                continue
            if identity in expected_targets:
                continue  # The explicit parent operation was validated above.
            expected_targets.add(identity)
            before = current_parents.get(key)
            if before is None:
                issues.append({"code": "UNKNOWN_PARENT_CONTEXT", "message": f"Transport parent {key!r} has no exact current row or explicit operation."})
                continue
            for field in parent["headers"]:
                expected = "" if field in parent["auditFields"] else before[field]
                if row[field] != expected:
                    issues.append({"code": "CHANGED_PARENT_CONTEXT", "message": f"Transport parent {key!r} changed preserved field {field}."})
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
    # This is verification of one target operation, not a cross-environment
    # migration policy. Caller-supplied environment aliases do not replace the
    # native context in the three packages. Export receipts establish origin.
    for role, package in (("candidate", candidate), ("persisted export", persisted)):
        for field in ("ProcessEnv", "ProcessRelease"):
            if package.metadata[field] != baseline.metadata[field]:
                raise AdapterError(
                    f"Reconciliation {role} {field} differs from the baseline."
                )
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
) -> dict[str, Any]:
    _validate_new_outputs(
        [rollback_blueprint_path, rollback_requirements_path, output_path],
        [template_path, before_path, current_path, forward_blueprint_path],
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
    design = {
        "operations": operations,
        "resolvedScope": forward.get("resolvedScope", {}),
        "explicitDefaults": [],
        "preservedValues": [],
        "prerequisites": forward.get("prerequisites", []),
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
    report_safe = False
    report_attempted = False
    try:
        inputs = [getattr(args, name) for name in (
            "contract", "package", "baseline", "request", "design", "template", "blueprint",
            "requirements", "before", "current", "forward_blueprint", "candidate", "export"
        ) if getattr(args, name, None) is not None]
        outputs = [getattr(args, name) for name in (
            "blueprint_output", "preview_output", "requirements_output", "output", "report"
        ) if getattr(args, name, None) is not None]
        _validate_new_outputs(outputs, inputs)
        report_safe = True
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
            report_attempted = True
            _write_json(args.report, result)
        print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))
        return 0 if _command_succeeded(args.command, result) else 2
    except AdapterError as exc:
        failure = {
            "schemaVersion": SCHEMA_VERSION,
            "status": "FAIL",
            "errors": [{"code": "ADAPTER_ERROR", "message": str(exc)}],
        }
        if report_safe and not report_attempted and getattr(args, "report", None):
            try:
                _write_json(args.report, failure)
            except AdapterError as report_error:
                failure["errors"].append({"code": "REPORT_PERSISTENCE_ERROR", "message": str(report_error)})
        print(json.dumps(failure, indent=2, sort_keys=True), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
