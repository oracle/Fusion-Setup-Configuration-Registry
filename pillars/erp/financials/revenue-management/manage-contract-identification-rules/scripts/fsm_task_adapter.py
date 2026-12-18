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
from collections import Counter
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any
from xml.etree import ElementTree


SCHEMA_VERSION = "fscr-fsm-task-adapter-v1"
MAX_MEMBER_BYTES = 10 * 1024 * 1024
MAX_TOTAL_BYTES = 100 * 1024 * 1024
MAX_COMPRESSION_RATIO = 100
COMPLETED_EXPORT_STATUS = "COMPLETED"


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


def _write_json_outputs(outputs: list[tuple[Path, Any]]) -> None:
    _validate_new_outputs([path for path, _ in outputs], [])
    published = []
    try:
        for path, value in outputs:
            content = json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
            path.parent.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=path.parent, prefix=".cir-") as directory:
                staged = Path(directory) / "output.json"
                staged.write_text(content, encoding="utf-8")
                os.link(staged, path)
                published.append(path)
    except OSError as exc:
        retained = ", ".join(str(path) for path in published)
        detail = f" Previously published outputs: {retained}." if published else ""
        raise AdapterError(f"Cannot create JSON output: {exc}.{detail}") from exc


def _write_json(path: Path, value: Any) -> None:
    _write_json_outputs([(path, value)])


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
    if pure.is_absolute() or ".." in pure.parts or PureWindowsPath(name).drive:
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
    for field in ("ProcessStatus", "ProcessEnv", "ProcessRelease"):
        if sum(node.tag.rsplit("}", 1)[-1] == field for node in root.iter()) != 1:
            raise AdapterError(f"Package metadata must declare exactly one {field}.")
    if metadata["ProcessStatus"].upper() != COMPLETED_EXPORT_STATUS:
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


def _check_workspace_outputs(args: argparse.Namespace) -> None:
    paths = {name: path for name, path in vars(args).items()
             if isinstance(path, Path) and name != "workspace_root"}
    output_names = {"output", "report", "blueprint_output", "preview_output", "requirements_output"}
    outputs = [path for name, path in paths.items() if name in output_names]
    if not outputs:
        return
    inputs = [path for name, path in paths.items() if name not in output_names]
    _validate_new_outputs(outputs, inputs)
    source = next(paths[name] for name in ("baseline", "current", "package") if name in paths)
    source = source.resolve()
    root = args.workspace_root
    if root is None:
        root = next((p for p in source.parents if p.parent.name == "project"), source.parent)
    if not root.is_dir():
        raise AdapterError("Output workspace must be an existing directory.")
    root = root.resolve()
    artifact_paths = {path.resolve() for path in paths.values()}
    for path in outputs:
        destination = path.resolve()
        if root not in destination.parents:
            raise AdapterError(f"Output is outside the selected workspace: {path}.")
        if ".." in path.parts or any(p.is_symlink() or (hasattr(p, "is_junction") and p.is_junction())
                                     for p in (path.absolute(), *path.absolute().parents)):
            raise AdapterError(f"Output traverses a link or parent reference: {path}.")
        if any(parent in artifact_paths or (parent.exists() and not parent.is_dir())
               for parent in destination.parents):
            raise AdapterError(f"Output parent conflicts with an artifact or file: {path}.")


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
    if entity["name"] == RULE_HEADER and field == "FreezeDays" and int(value) < 0:
        raise AdapterError(f"Operation {operation_id} FreezeDays must be nonnegative.")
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


def _check_excluded_conditions(design: dict[str, Any]) -> None:
    """FSM task CSV has no member for Query Builder exclusion conditions."""
    operations = design.get("operations")
    scopes = [design]
    if isinstance(operations, list):
        scopes.extend(op for op in operations if isinstance(op, dict))
    if any("excludedConditions" in scope and scope["excludedConditions"] != [] for scope in scopes):
        raise AdapterError("Excluded conditions cannot be imported or verified through this task's FSM CSV "
                           "package. The complete rule requires a route that supports exclusion conditions.")


def _normalized_blueprint(
    contract: dict[str, Any], design: dict[str, Any]
) -> dict[str, Any]:
    if not isinstance(design, dict):
        raise AdapterError("Normalized design input must be a JSON object.")
    _check_excluded_conditions(design)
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
        source = contract.get("_create_source")
        if operation.get("createIdentity") == "package-local":
            if operation["action"] != "create" or operation.get("entity") != RULE_HEADER or source is not None:
                raise AdapterError("Package-local identity is for new headers without a source export.")
            if "ContractRuleId" in operation["values"]:
                raise AdapterError("Leave ContractRuleId unset for a package-local create.")
            operation["values"]["ContractRuleId"] = -index
        if isinstance(source, PackageData) and operation["action"] == "create" and operation.get("entity") == RULE_HEADER:
            row = _row_index(source, entity).get(_target_tuple(entity, operation["targetKey"]))
            if row is None or not re.fullmatch(r"[1-9][0-9]{0,17}", row["ContractRuleId"]):
                raise AdapterError("Create source must contain the named header with a positive exported ContractRuleId.")
            supplied = operation["values"].get("ContractRuleId", row["ContractRuleId"])
            if str(supplied) != row["ContractRuleId"]:
                raise AdapterError("Requested ContractRuleId differs from the source rule.")
            operation["values"]["ContractRuleId"] = int(row["ContractRuleId"])
            operation["createSourceSha256"] = source.archive_sha256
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


def _validate_blueprint(
    contract: dict[str, Any],
    blueprint: dict[str, Any],
    baseline: PackageData | None = None,
) -> None:
    _check_excluded_conditions(blueprint)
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
        for flag in ("preserveOtherValues", "preserveUnspecifiedRows"):
            if operation.get(flag, True) is not True:
                raise AdapterError(f"Operation {position} requires {flag} to be true.")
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
        if action == "create":
            create_fields = set(entity.get("createFields", {}))
            unproven = (set(target) | set(values)) - create_fields
            if unproven:
                raise AdapterError(
                    f"Operation {operation_id} has no source-backed create contract for "
                    f"fields: {sorted(unproven)}."
                )
        if entity_name == RULE_DETAIL and action == "create":
            if not isinstance(values.get("ObjectLevel"), str) or not values["ObjectLevel"].strip():
                raise AdapterError("Grouping create requires the source-backed ObjectLevel.")
            if values.get("ReferencePrefix") and values.get("CopyReferenceFlag") != "Y":
                raise AdapterError("A grouping ReferencePrefix requires CopyReferenceFlag Y.")
        if entity_name == RULE_DETAIL and action == "update" and baseline is not None:
            prior = _row_index(baseline, entity).get(target_tuple, {})
            effective = {**prior, **values}
            if {"ReferencePrefix", "CopyReferenceFlag"} & values.keys() and effective.get("ReferencePrefix") and effective.get("CopyReferenceFlag") != "Y":
                raise AdapterError("A grouping ReferencePrefix requires CopyReferenceFlag Y.")
        if action in {"update", "end-date"}:
            update_fields = set(entity.get("updateFields", {}))
            if entity_name == RULE_HEADER and baseline is not None:
                prior = _row_index(baseline, entity).get(target_tuple, {})
                if (prior.get("InUse") == "N" and prior.get("EnabledFlag") in {"Y", "N"}
                        and "EnabledFlag" not in evidence_overrides.get(operation_id, {}).get("fields", [])):
                    update_fields.add("EnabledFlag")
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
            ) not in satisfied and not (
                operation_id in evidence_overrides
                and field in set(evidence_overrides[operation_id].get("fields", []))
            ):
                raise AdapterError(
                    f"Operation {operation_id} changes conditionally blocked field "
                    f"{entity_name}.{field}: {blocked[field]['reason']}"
                )
        if "createIdentity" in operation:
            if (operation["createIdentity"] != "package-local" or action != "create" or entity_name != RULE_HEADER
                    or operation.get("createSourceSha256") or contract.get("_create_source") is not None
                    or values.get("ContractRuleId") != -position or baseline is None):
                raise AdapterError("Package-local identity requires a new header and its generated negative import ID.")
            if any(row["ContractRuleId"] == str(-position) for row in baseline.rows[RULE_HEADER]):
                raise AdapterError("Package-local import ID already exists in the target baseline.")
        elif action == "create" and entity_name == RULE_HEADER and "ContractRuleId" in values:
            source = contract.get("_create_source")
            if not isinstance(source, PackageData) or operation.get("createSourceSha256") != source.archive_sha256:
                raise AdapterError("Header create requires the original --create-source-export for its ContractRuleId.")
            if baseline is None or any(source.metadata[k] != baseline.metadata[k] for k in ("ProcessEnv", "ProcessRelease")):
                raise AdapterError("Create source and baseline must match on environment and release.")
            rule_id = str(values["ContractRuleId"])
            source_row = _row_index(source, entity).get(target_tuple)
            if (not re.fullmatch(r"[1-9][0-9]{0,17}", rule_id) or not source_row
                    or source_row["ContractRuleId"] != rule_id
                    or sum(row["ContractRuleId"] == rule_id for row in source.rows[RULE_HEADER]) != 1):
                raise AdapterError("ContractRuleId must uniquely identify the named rule in the source export.")
            if any(row["ContractRuleId"] == rule_id for row in baseline.rows[RULE_HEADER]):
                raise AdapterError("Source ContractRuleId is already present in the target baseline.")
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
    detail_changes = [{**op["targetKey"], **op["values"]} for op in operations if op["entity"] == RULE_DETAIL]
    issues = _copy_reference_issues(entities[RULE_DETAIL], baseline, detail_changes)
    if issues:
        raise AdapterError(issues[0]["message"])
    if baseline is not None:
        header_ops = [op for op in operations if op["entity"] == RULE_HEADER and "Priority" in op["values"]]
        existing_priorities = {int(row["Priority"]) for row in baseline.rows[RULE_HEADER] if row["Priority"]}
        requested = Counter(int(op["values"]["Priority"]) for op in header_ops)
        for op in header_ops:
            priority = int(op["values"]["Priority"])
            if op["action"] == "create" and (priority in existing_priorities or requested[priority] > 1):
                raise AdapterError(f"Operation {op['id']} requests duplicate priority {priority} for a new rule.")
        _grouping_parent_rows(blueprint, baseline)


RULE_HEADER = "ORA_VRM_CONTRACT_RULE"
RULE_TRANSLATION = "ORA_VRM_CONTRACT_RULE_TRANSLATION"
RULE_DETAIL = "ORA_VRM_CONTRACT_RULE_DETAIL"


def _copy_reference_issues(detail, baseline, changes):
    """Check the final selection in each edited matching group, including unchanged siblings."""
    if not changes:
        return []
    rows = _row_index(baseline, detail) if baseline is not None else {}
    groups = set()

    def matching_group(row):
        value = row["AttributeGroupId"]
        _validate_field_value(detail, "AttributeGroupId", value, "matching-group validation")
        return row[RULE_HEADER + ".Name"], int(value)

    for change in changes:
        key = _target_tuple(detail, change)
        rows[key] = {**rows.get(key, {}), **change}
        groups.add(matching_group(change))
    selected = Counter(matching_group(row) for row in rows.values() if row.get("CopyReferenceFlag") == "Y")
    return [{"code": "COPY_REFERENCE_CARDINALITY",
             "message": f"Rule {name!r}, matching group {group!r} permits only one Copy to Reference selection."}
            for name, group in sorted(groups) if selected[name, group] > 1]


def _grouping_parent_rows(blueprint, baseline):
    """Resolve the parent context FSM requires in the same CSV package."""
    headers = {op["targetKey"]["Name"]: op for op in blueprint["operations"]
               if op["entity"] == RULE_HEADER}
    existing = {}
    for row in baseline.rows[RULE_HEADER]:
        if row["Name"] in existing:
            raise AdapterError("Duplicate parent rule name in baseline.")
        existing[row["Name"]] = row
    context = {}
    for op in blueprint["operations"]:
        if op["entity"] != RULE_DETAIL:
            continue
        name = op["targetKey"][RULE_HEADER + ".Name"]
        source = existing.get(name, {})
        parent = headers.get(name)
        priority = parent["values"].get("Priority", source.get("Priority")) if parent else source.get("Priority")
        requested = op["values"].get(RULE_HEADER + ".Priority")
        if op["action"] == "update":
            key = op["targetKey"]
            matches = [row for row in baseline.rows[RULE_DETAIL]
                       if all(row[field] == str(value) for field, value in key.items())]
            if len(matches) != 1 or matches[0][RULE_HEADER + ".Priority"] != source.get("Priority"):
                raise AdapterError("Grouping update requires one detail with matching exported parent priority.")
            if requested is None:
                requested = priority
        if priority is None or not str(priority) or str(priority) != str(requested):
            raise AdapterError("Grouping detail requires a matching parent rule name and exported or requested priority.")
        if parent is None:
            context[name] = source
    return context


def _create_translation_expectation(op, baseline):
    """Resolve the target languages from the approved baseline, independent of the verification export."""
    sources = {}
    for row in baseline.rows[RULE_TRANSLATION]:
        sources.setdefault(row["Language"], set()).add(row["SourceLang"])
    source = op.get("createSourceLanguage")
    if source is None and sources:
        common = set.intersection(*sources.values()) & sources.keys()
        if len(common) == 1:
            source = common.pop()
    if not sources or "" in sources or not isinstance(source, str) or source not in sources:
        raise AdapterError("Header creation requires exported target languages and an unambiguous "
                           "createSourceLanguage from the approved target languages.")
    expected = {language: source for language in sorted(sources)}
    if "expectedCreateTranslations" in op and op["expectedCreateTranslations"] != expected:
        raise AdapterError("Expected create translations differ from the approved target language set.")
    return expected


def _description_impact(blueprint: dict, baseline: PackageData) -> dict:
    """Bind optional propagation to exact baseline rows before the live handoff."""
    changes = []
    holds = []
    create_translations = {}
    in_use_rules = {row["Name"] for row in baseline.rows[RULE_HEADER] if row["InUse"] == "Y"}
    for op in blueprint["operations"]:
        fields = op["values"]
        if (op["entity"] == RULE_DETAIL and op["action"] == "create"
                and op["targetKey"][RULE_HEADER + ".Name"] in in_use_rules):
            holds.append({"operationId": op["id"], "reason":
                          "Grouping creation on an in-use parent has no verified import path. "
                          "Fusion rejected the parent-inclusive detail insert with JBO-26041."})
        if op["entity"] == RULE_HEADER and op["action"] == "create" and "ContractRuleId" not in fields:
            holds.append({"operationId": op["id"], "reason":
                          "FSM parses ContractRuleId as a number. Supply a populated source export "
                          "containing the same named rule before submitting a header create."})
        if op["entity"] == RULE_HEADER and op["action"] == "create" and "ContractRuleId" in fields:
            if "Priority" not in fields:
                holds.append({"operationId": op["id"], "reason": "Provide an unused priority for the new rule."})
            try:
                create_translations[op["id"]] = _create_translation_expectation(op, baseline)
            except AdapterError as error:
                holds.append({"operationId": op["id"], "reason": str(error)})
        specified = "expectedTranslationChanges" in op
        if op["entity"] != RULE_HEADER or op["action"] != "update" or "Description" not in op["values"]:
            if specified:
                raise AdapterError("Translation expectations require a header description update.")
            continue
        name = op["targetKey"]["Name"]
        prior = next(row for row in baseline.rows[RULE_HEADER] if row["Name"] == name)
        after = op["values"]["Description"]
        expectations = op.get("expectedTranslationChanges", [])
        if not isinstance(expectations, list):
            raise AdapterError("expectedTranslationChanges must be an array.")
        translations = {row["Language"]: row for row in baseline.rows[RULE_TRANSLATION]
                        if row["ORA_VRM_CONTRACT_RULE.Name"] == name}
        if expectations and (op.get("preserveOtherValues", True) is not True
                             or op.get("preserveUnspecifiedRows", True) is not True):
            raise AdapterError("Translation propagation requires preservation of all unrelated fields and rows.")
        seen = set()
        source_languages = set()
        for expected in expectations:
            if not isinstance(expected, dict) or set(expected) != {"language", "sourceLanguage", "before", "after"}:
                raise AdapterError("Translation expectations require language, sourceLanguage, before and after.")
            lang = expected["language"]
            if not all(isinstance(value, str) for value in expected.values()) or not lang or lang in seen:
                raise AdapterError("A translation expectation has an invalid or duplicate language.")
            row = translations.get(lang)
            if (not row or not row["SourceLang"] or row["SourceLang"] != expected["sourceLanguage"]
                    or row["Description"] != expected["before"] or prior["Description"] != expected["before"]
                    or expected["after"] != after or expected["before"] == after):
                raise AdapterError("Translation expectation differs from the baseline or requested header change.")
            seen.add(lang)
            source_languages.add(row["SourceLang"])
            changes.append({"operationId": op["id"], "ruleName": name, **expected})
        if len(source_languages) > 1:
            raise AdapterError("A header update may bind one source-language group per rule.")
        if source_languages and not source_languages.issubset(translations):
            raise AdapterError("The selected source language is missing from the baseline.")
        if prior["Description"] == after:
            continue
        if after == "" and not (
            op.get("qualificationMode") == "disposable-description-clear"
            and baseline.metadata["ProcessEnv"].casefold() == "cptcxcsqy"
            and baseline.metadata["ProcessRelease"] == "11.13.27.01.0"
            and len(blueprint["operations"]) == 1
            and set(fields) == {"Description"}
            and name.startswith("FSCR_TEST_CIR_")
            and prior["EnabledFlag"] == "N"
            and (prior["InUse"] == "N" or (
                prior["InUse"] == "" and op.get("qualificationSetupReadback") == {
                    "source": "Manage Contract Identification Rules",
                    "Name": name, "InUse": "N", "EnabledFlag": "N",
                    "Priority": prior["Priority"], "Description": prior["Description"],
                    "ProcessEnv": baseline.metadata["ProcessEnv"],
                    "ProcessRelease": baseline.metadata["ProcessRelease"],
                }
            ))
            and set(translations) == seen == {"KO", "US"}
            and op.get("qualificationBaselineSha256") == baseline.archive_sha256
            and op.get("qualificationRuleId") == prior["ContractRuleId"]
            and re.fullmatch(r"[1-9][0-9]*", prior["ContractRuleId"])
        ):
            holds.append({"operationId": op["id"], "reason": "CSV description clearing requires the qualified pod, release, disposable rule and reviewed translation effects."})
        for lang, row in sorted(translations.items()):
            if row["Description"] == after or lang in seen:
                continue
            if not source_languages or row["SourceLang"] in source_languages:
                holds.append({"operationId": op["id"], "ruleName": name, "language": lang,
                              "sourceLanguage": row["SourceLang"], "before": row["Description"],
                              "reason": "Translation preservation or propagation requires review."})
    return {"status": "HOLD" if holds else "READY", "expectedTranslationChanges": changes,
            "expectedCreateTranslations": create_translations, "holds": holds}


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
                        else f"Import the named header with source ContractRuleId={value} and verify its destination ID"
                        if entity["name"] == RULE_HEADER and operation["action"] == "create" and field == "ContractRuleId"
                        else f"Persist {operation['entity']}.{field}={value}"
                    ),
                    "field": field,
                    "requestedValue": value,
                    **base,
                }
            )
            number += 1
        for change in operation.get("expectedTranslationChanges", []):
            result.append({
                **base, "id": f"REQ-{number:03d}", "kind": "translation_description",
                "requirement": "Verify the specified translated description and its source language",
                **change,
            })
            number += 1
        # A create has no pre-existing target row whose values can be preserved.
        # Unspecified fields are governed by the explicit create values and the
        # package schema; only updates need a target-level preservation check.
        if operation["action"] == "update":
            result.append(
                {
                    "id": f"REQ-{number:03d}",
                    "kind": "preserve_target",
                    "requirement": "Preserve every other non-audit value on the target record",
                    **base,
                }
            )
            number += 1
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
    impact = _description_impact(blueprint, baseline)
    for op in blueprint["operations"]:
        if op["id"] in impact["expectedCreateTranslations"]:
            op["expectedCreateTranslations"] = impact["expectedCreateTranslations"][op["id"]]
    requirements = _requirements(contract, blueprint)
    design_sha = _sha256_bytes(_canonical_bytes(blueprint))
    preview = {
        "schemaVersion": SCHEMA_VERSION,
        "task": blueprint["task"],
        "liveImportReadiness": impact,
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


def _updated_priorities(blueprint):
    return {op["targetKey"]["Name"]: str(op["values"]["Priority"])
            for op in blueprint["operations"] if op["entity"] == RULE_HEADER
            and op["action"] == "update" and "Priority" in op["values"]}


def _effective_values(operation, priorities):
    values = operation["values"]
    if operation["entity"] == RULE_DETAIL and operation["action"] == "update":
        parent = operation["targetKey"][RULE_HEADER + ".Name"]
        if parent in priorities:
            return {**values, RULE_HEADER + ".Priority": priorities[parent]}
    return values


def _candidate_rows(
    contract: dict[str, Any],
    baseline: PackageData,
    blueprint: dict[str, Any],
) -> dict[str, list[dict[str, str]]]:
    entities = _entity_map(contract)
    output: dict[str, list[dict[str, str]]] = {name: [] for name in entities}
    priorities = _updated_priorities(blueprint)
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
        row.update({field: str(value) for field, value in _effective_values(operation, priorities).items()})
        for field in entity["auditFields"]:
            row[field] = ""
        output[entity["name"]].append(row)
    for parent in _grouping_parent_rows(blueprint, baseline).values():
        output[RULE_HEADER].append({field: "" if field in entities[RULE_HEADER]["auditFields"] else value
                                    for field, value in parent.items()})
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
    output_path.parent.mkdir(parents=True, exist_ok=True)
    # Serialize before claiming the name, then publish only to a newly created file.
    archive_content = io.BytesIO()
    with zipfile.ZipFile(archive_content, "w") as archive:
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
    try:
        with output_path.open("xb") as destination:
            destination.write(archive_content.getbuffer())
    except FileExistsError as exc:
        raise AdapterError(f"Refusing to overwrite existing output: {output_path}.") from exc


def _semantic_issues(
    contract: dict[str, Any],
    candidate: PackageData,
    baseline: PackageData,
    blueprint: dict[str, Any],
    requirements: list[dict[str, Any]],
) -> list[dict[str, str]]:
    issues: list[dict[str, str]] = []
    entities = _entity_map(contract)
    issues.extend(_copy_reference_issues(entities[RULE_DETAIL], baseline, candidate.rows[RULE_DETAIL]))
    expected_targets: set[tuple[str, tuple[str, ...]]] = set()
    priorities = _updated_priorities(blueprint)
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
        effective = _effective_values(operation, priorities)
        for field, value in effective.items():
            if row[field] != str(value):
                issues.append(
                    {"code": "VALUE_MISMATCH", "message": f"{entity['name']} {key!r} {field} is {row[field]!r}, expected {str(value)!r}."}
                )
        if operation["action"] == "create":
            approved_fields = set(operation["targetKey"]) | set(operation["values"])
            for field in entity["headers"]:
                if row[field] and field not in approved_fields and field not in entity["auditFields"]:
                    issues.append({"code": "UNREQUESTED_CREATE_FIELD",
                                   "message": f"{entity['name']} {key!r} supplies unrequested field {field}."})
        if operation["action"] == "update":
            allowed = set(effective) | set(entity["auditFields"])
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
    header_rows = _row_index(candidate, entities[RULE_HEADER])
    for name, parent in _grouping_parent_rows(blueprint, baseline).items():
        expected_targets.add((RULE_HEADER, (name,)))
        expected = {field: "" if field in entities[RULE_HEADER]["auditFields"] else value
                    for field, value in parent.items()}
        if header_rows.get((name,)) != expected:
            issues.append({"code": "GROUPING_PARENT_MISMATCH",
                           "message": f"Grouping detail requires the unchanged exported parent {name!r}."})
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
    impact = _description_impact(blueprint, baseline)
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
        "liveImportReadiness": impact,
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
    _description_impact(blueprint, baseline)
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
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output_path.parent, prefix=".cir-") as directory:
        staged = Path(directory) / "c.zip"
        _write_candidate(template, baseline, contract, rows, staged)
        result = validate_candidate(
            contract, template_path, baseline_path, blueprint_path, requirements_path, staged
        )
        if result["status"] != "PASS":
            raise AdapterError("Generated candidate failed semantic validation: " + "; ".join(
                issue["message"] for issue in result["errors"]
            ))
        try:
            os.link(staged, output_path)
        except FileExistsError as exc:
            raise AdapterError(f"Refusing to overwrite existing output: {output_path}.") from exc
        except OSError as exc:
            raise AdapterError(f"Cannot publish the validated candidate: {exc}") from exc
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
    *,
    workspace_root: Path | None = None,
) -> dict[str, Any]:
    root = workspace_root if workspace_root is not None else baseline_path.parent
    if (".." in root.parts or not root.is_dir()
            or any(p.is_symlink() or (hasattr(p, "is_junction") and p.is_junction())
                   for p in (root.absolute(), *root.absolute().parents))):
        raise AdapterError("Determinism requires an existing, unlinked workspace directory.")
    with tempfile.TemporaryDirectory(prefix="fscr-adapter-", dir=root.resolve(strict=True)) as directory:
        first = Path(directory) / "candidate-a.zip"
        second = Path(directory) / "candidate-b.zip"
        first_result = build_candidate(
            contract, template_path, baseline_path, blueprint_path, requirements_path, first
        )
        second_result = build_candidate(
            contract, template_path, baseline_path, blueprint_path, requirements_path, second
        )
        if "NO_OP" in (first_result["status"], second_result["status"]):
            consistent = first_result["status"] == second_result["status"] and not (first.exists() or second.exists())
            return {"schemaVersion": SCHEMA_VERSION, "status": "NO_OP" if consistent else "FAIL"}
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
    *,
    expected_environment: str,
    expected_release: str,
) -> dict[str, Any]:
    if not expected_environment.strip() or not expected_release.strip():
        raise AdapterError("Reconciliation requires the approved ProcessEnv and ProcessRelease.")
    baseline = _read_package(baseline_path, contract)
    candidate = _read_package(candidate_path, contract)
    persisted = _read_package(export_path, contract)
    for label, package in (("baseline", baseline), ("candidate", candidate), ("verification export", persisted)):
        for field, expected in (("ProcessEnv", expected_environment), ("ProcessRelease", expected_release)):
            if package.metadata[field] != expected:
                raise AdapterError(f"The {label} {field} differs from the approved reconciliation target.")
    blueprint = _read_json(blueprint_path)
    requirements = _read_json(requirements_path)
    _validate_blueprint(contract, blueprint, baseline)
    if not isinstance(requirements, list):
        raise AdapterError("Requirements file must contain a JSON array.")
    impact = _description_impact(blueprint, baseline)
    _requirement_contract(contract, blueprint, requirements)
    expected_translations = {(change["ruleName"], change["language"]) for change in impact["expectedTranslationChanges"]}
    entities = _entity_map(contract)
    updated_priorities = _updated_priorities(blueprint)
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
            op = operation_map[requirement["operationId"]]
            if entity["name"] == RULE_HEADER and op["action"] == "create":
                translations = {lang: row["SourceLang"] for (name, lang), row
                                in indexes[RULE_TRANSLATION]["persisted"].items() if name == key[0]}
                try:
                    expected = _create_translation_expectation(op, baseline)
                except AdapterError as error:
                    passed = False
                    detail = str(error)
                else:
                    passed = passed and translations == expected
                    requested = {"header": "present", "translations": expected}
                    persisted_value = {"header": persisted_value, "translations": translations}
                    detail = "Checked the created header and its exact language and source-language set."
        elif (kind == "value" and entity["name"] == RULE_HEADER and requirement["field"] == "ContractRuleId"
              and operation_map[requirement["operationId"]]["action"] == "create"):
            requested = str(requirement["requestedValue"])
            candidate_value = candidate_row["ContractRuleId"] if candidate_row else ""
            persisted_value = persisted_row["ContractRuleId"] if persisted_row else ""
            passed = (candidate_value == requested and before is None
                      and bool(re.fullmatch(r"[1-9][0-9]{0,17}", persisted_value))
                      and all(row["ContractRuleId"] != persisted_value for row in rows["baseline"].values())
                      and sum(row["ContractRuleId"] == persisted_value for row in rows["persisted"].values()) == 1)
            detail = "Checked the source ID in the candidate and the unique destination ID on the created rule."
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
        elif kind == "translation_description":
            lang_key = (requirement["targetKey"]["Name"], requirement["language"])
            translated = indexes[RULE_TRANSLATION]["persisted"].get(lang_key)
            requested = requirement["after"]
            candidate_value = "header-only"
            persisted_value = translated["Description"] if translated else None
            passed = (lang_key not in indexes[RULE_TRANSLATION]["candidate"] and translated is not None
                      and translated["SourceLang"] == requirement["sourceLanguage"] and persisted_value == requested)
            detail = f"Checked language {lang_key[1]} and source language {requirement['sourceLanguage']}."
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
                    if (entity["name"] == RULE_DETAIL and field == RULE_HEADER + ".Priority"
                            and key[0] in updated_priorities):
                        if any(row[field] != updated_priorities[key[0]] for row in (candidate_row, persisted_row)):
                            differences.append(field)
                    elif field in aliases and field not in operation["values"]:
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
                        if entity_name in (RULE_TRANSLATION, RULE_DETAIL) and field == RULE_HEADER + ".Priority" and row_key[0] in updated_priorities:
                            old_priority = indexes[RULE_HEADER]["baseline"][(row_key[0],)]["Priority"]
                            if left[field] != old_priority or right[field] != updated_priorities[row_key[0]]:
                                differences.append(f"{entity_name}:{row_key}:{field}")
                            continue
                        if entity_name == RULE_TRANSLATION and row_key in expected_translations and field == "Description":
                            continue  # Checked by its own exact-value requirement.
                        if field not in current_entity["auditFields"] and left[field] != right[field]:
                            differences.append(f"{entity_name}:{row_key}:{field}")
            # A concurrent addition to an unrelated rule is allowed. A new language
            # on a rule with explicit translation scope was never part of the approved set.
            bound_rules = {rule_name for rule_name, _ in expected_translations} | updated_priorities.keys()
            translation_rows = indexes[RULE_TRANSLATION]
            for added in sorted(translation_rows["persisted"].keys() - translation_rows["baseline"].keys()):
                if added[0] in bound_rules:
                    differences.append(f"{RULE_TRANSLATION}:{added}:new language")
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
    candidate_errors = _semantic_issues(contract, candidate, baseline, blueprint, requirements)
    # Check the persisted state independently, including concurrent additions to the edited groups.
    persisted_details = indexes[RULE_DETAIL]["persisted"]
    verified_details = [persisted_details[key] for key in indexes[RULE_DETAIL]["candidate"] if key in persisted_details]
    export_errors = _copy_reference_issues(entities[RULE_DETAIL], persisted, verified_details)
    mismatches = len(candidate_errors) + len(export_errors) + sum(not row["passed"] for row in matrix)
    return {
        "schemaVersion": SCHEMA_VERSION,
        "status": "FAIL" if mismatches else "PASS",
        "task": contract["task"],
        "baselineSha256": baseline.archive_sha256,
        "candidateSha256": candidate.archive_sha256,
        "exportSha256": persisted.archive_sha256,
        "approvedTarget": {"ProcessEnv": expected_environment, "ProcessRelease": expected_release},
        "requirementMatrix": matrix,
        "mismatchCount": mismatches,
        "candidateErrors": candidate_errors,
        "exportErrors": export_errors,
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
        for field, target_value in operation["values"].items():
            if current_row[field] != str(target_value) and not _requested_value_equivalence(
                entity, field, str(target_value), str(target_value), current_row[field]
            ):
                raise AdapterError(f"Rollback conflict: {entity['name']}.{field} no longer has the forward value.")
        if entity["name"] == RULE_HEADER and values.get("Description") == "" and current_row["Description"]:
            raise AdapterError("Rollback to a blank description requires verified FSM clear semantics; retain the current value.")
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
    rollback_impact = _description_impact(rollback, current)
    if rollback_impact["status"] == "HOLD":
        raise AdapterError("Rollback affects translations. Prepare an explicit reverse design using the before and current exports.")
    requirements = _requirements(contract, rollback)
    _write_json_outputs([(rollback_blueprint_path, rollback), (rollback_requirements_path, requirements)])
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


def enabled_inventory(contract, package_path, evidence_path):
    """Compare exported enabled headers with an independently captured setup inventory."""
    package = _read_package(package_path, contract)
    fields = ("Name", "Priority", "FreezeDays", "ClassificationCode", "InUse")
    exported = _row_index(package, _entity_map(contract)[RULE_HEADER])
    enabled = {name: row for (name,), row in exported.items() if row["EnabledFlag"] == "Y"}
    report = {"status": "INCOMPLETE", "exportSha256": package.archive_sha256,
              "exportedEnabled": [{key: row[key] for key in fields} for _, row in sorted(enabled.items())]}
    if evidence_path is None:
        return report
    evidence = _read_json(evidence_path)
    if (not isinstance(evidence, dict) or evidence.get("scope") != "all-enabled"
            or evidence.get("complete") is not True or not isinstance(evidence.get("source"), str)
            or not evidence["source"].strip() or evidence.get("ProcessEnv") != package.metadata["ProcessEnv"]
            or evidence.get("ProcessRelease") != package.metadata["ProcessRelease"]
            or evidence.get("exportSha256") != package.archive_sha256 or not isinstance(evidence.get("rows"), list)):
        raise AdapterError("Supply complete all-enabled setup evidence bound to this export, environment and release.")
    observed = {}
    for row in evidence["rows"]:
        if (not isinstance(row, dict) or any(not isinstance(row.get(key), str) for key in fields)
                or not row["Name"].strip() or row["Name"] in observed):
            raise AdapterError("Inventory evidence requires distinct rule names and every comparison field.")
        observed[row["Name"]] = {key: row[key] for key in fields}
    differences = []
    for name in sorted(observed.keys() - enabled.keys()):
        if (name,) in exported:
            differences.append({"Name": name, "field": "EnabledFlag",
                                "export": exported[(name,)]["EnabledFlag"], "setup": "Y"})
    for name in sorted(enabled.keys() & observed.keys()):
        for field in fields:
            if enabled[name][field] != observed[name][field]:
                differences.append({"Name": name, "field": field, "export": enabled[name][field],
                                    "setup": observed[name][field]})
    missing = [observed[name] for name in sorted(observed.keys() - enabled.keys())]
    extra = sorted(enabled.keys() - observed.keys())
    report.update(source=evidence["source"], setupEnabledCount=len(observed),
                  setupEnabled=[observed[name] for name in sorted(observed)], missingFromEnabledExport=missing,
                  missingFromSetup=extra, fieldDifferences=differences)
    if not (missing or extra or differences):
        report["status"] = "PASS"
    return report


def setup_enabled_inventory(contract, package_path, evidence_path):
    """Answer the setup inventory question while retaining the strict export comparison."""
    comparison = enabled_inventory(contract, package_path, evidence_path)
    result = {"status": "INCOMPLETE", "exportComparison": comparison}
    if evidence_path is None or comparison["missingFromSetup"]:
        return result
    # A blank exported usage flag does not contradict an explicit setup No.
    # Other differences may reflect concurrent edits or a stale capture.
    for difference in comparison["fieldDifferences"]:
        if (difference["field"], difference["export"], difference["setup"]) != ("InUse", "", "N"):
            return result
    result.update(status="PASS", source=comparison["source"],
                  enabledCount=comparison["setupEnabledCount"], enabled=comparison["setupEnabled"])
    return result


def resolve_classification(contract, package_path, evidence_path, label):
    """Pair an observed saved label with the portable code of that exact exported header."""
    package = _read_package(package_path, contract)
    evidence = _read_json(evidence_path)
    fields = ("source", "Name", "Priority", "label")
    if (not isinstance(evidence, dict)
            or any(not isinstance(evidence.get(k), str) or not evidence[k].strip() for k in fields)
            or evidence["label"] != label
            or evidence.get("exportSha256") != package.archive_sha256
            or evidence.get("ProcessEnv") != package.metadata["ProcessEnv"]
            or evidence.get("ProcessRelease") != package.metadata["ProcessRelease"]):
        raise AdapterError("Supply a saved classification label and exact same-target export evidence.")
    headers = _row_index(package, _entity_map(contract)[RULE_HEADER])
    row = headers.get((evidence["Name"],))
    if (row is None or row["Priority"] != evidence["Priority"] or not row["ClassificationCode"].strip()
            or not row["ContractRuleId"].isdigit() or int(row["ContractRuleId"]) <= 0):
        raise AdapterError("The saved rule must match an exported header with a destination ID and classification.")
    return {"status": "PASS", "label": label, "ClassificationCode": row["ClassificationCode"],
            "Name": row["Name"], "ContractRuleId": row["ContractRuleId"],
            "source": evidence["source"], "exportSha256": package.archive_sha256,
            "ProcessEnv": package.metadata["ProcessEnv"], "ProcessRelease": package.metadata["ProcessRelease"]}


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
        "status": package.metadata["ProcessStatus"].upper(),
        "processEnvironment": package.metadata["ProcessEnv"],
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
    parser.add_argument("--workspace-root", type=Path, help="Existing workspace authorized for outputs.")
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

    inventory = sub.add_parser("enabled-inventory", help="Compare an export with independent setup evidence.")
    _add_common(inventory)
    inventory.add_argument("--package", type=Path, required=True)
    inventory.add_argument("--setup-evidence", type=Path)
    inventory.add_argument("--view", choices=("comparison", "setup"), default="comparison")

    classification = sub.add_parser("resolve-classification", help="Resolve a saved setup label against its exported rule.")
    _add_common(classification)
    classification.add_argument("--package", type=Path, required=True)
    classification.add_argument("--setup-evidence", type=Path, required=True)
    classification.add_argument("--label", required=True)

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
    reconcile_parser.add_argument("--expected-environment", required=True, help="Approved Fusion ProcessEnv identifier.")
    reconcile_parser.add_argument("--expected-release", required=True, help="Approved Fusion deployment ProcessRelease.")
    for command in ("normalize", "build", "validate", "determinism", "reconcile"):
        sub.choices[command].add_argument("--create-source-export", type=Path,
                                          help="Populated source export containing the header being created.")
    return parser.parse_args(argv)


def _command_succeeded(command: str, result: dict[str, Any]) -> bool:
    if command == "manifest":
        return result.get("status") == "COMPLETED"
    if command in {"build", "rollback", "determinism"} and result.get("status") == "NO_OP":
        return True
    return result.get("status", "PASS") == "PASS"


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    report = None
    try:
        _check_workspace_outputs(args)
        if args.report is not None:
            args.report.parent.mkdir(parents=True, exist_ok=True)
            report = args.report.open("x", encoding="utf-8")
        contract = _load_contract(args.contract)
        if getattr(args, "create_source_export", None):
            contract["_create_source"] = _read_package(args.create_source_export, contract)
        if args.command == "manifest":
            result = normalized_manifest(
                contract,
                args.package,
                args.environment,
                args.base_url,
                args.template_only,
            )
        elif args.command == "enabled-inventory":
            inventory = setup_enabled_inventory if args.view == "setup" else enabled_inventory
            result = inventory(contract, args.package, args.setup_evidence)
        elif args.command == "resolve-classification":
            result = resolve_classification(contract, args.package, args.setup_evidence, args.label)
        elif args.command == "normalize":
            blueprint, preview, requirements = normalize_design(
                contract, args.baseline, args.request, args.design
            )
            _write_json_outputs([
                (args.blueprint_output, blueprint),
                (args.preview_output, preview),
                (args.requirements_output, requirements),
            ])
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
                workspace_root=args.workspace_root,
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
                expected_environment=args.expected_environment,
                expected_release=args.expected_release,
            )
        else:
            raise AdapterError(f"Unknown command {args.command!r}.")
        if report is not None:
            json.dump(result, report, indent=2, sort_keys=True, ensure_ascii=False)
            report.write("\n")
        print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))
        return 0 if _command_succeeded(args.command, result) else 2
    except (AdapterError, OSError, RuntimeError) as exc:
        failure = {
            "schemaVersion": SCHEMA_VERSION,
            "status": "FAIL",
            "errors": [{"code": "ADAPTER_ERROR", "message": str(exc)}],
        }
        if report is not None:
            json.dump(failure, report, indent=2, sort_keys=True, ensure_ascii=False)
            report.write("\n")
        print(json.dumps(failure, indent=2, sort_keys=True), file=sys.stderr)
        return 2
    finally:
        if report is not None:
            report.close()


if __name__ == "__main__":
    raise SystemExit(main())
