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
SUCCESS_STATUS = "COMPLETED"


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
    """Create a new JSON artifact; preserve existing and linked destinations."""
    path = _cash_plain_path(path)
    content = json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        _cash_plain_path(path.parent)
        with path.open("x", encoding="utf-8") as handle:
            handle.write(content)
    except OSError as exc:
        raise AdapterError("Refusing unsafe or existing JSON output: " + str(path)) from exc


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


def _read_package(path: Path, contract: dict[str, Any], *, candidate: bool = False) -> PackageData:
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
        expected_headers = _cash_candidate_headers(contract, entity, has_rows=bool(actual_rows)) if candidate else entity["headers"]
        if actual_headers != expected_headers:
            raise AdapterError(
                f"{entity['member']} header order differs from the exact {'candidate' if candidate else 'source'} contract."
            )
        headers[entity["name"]] = actual_headers
        # Internal semantic view only: omitted WHO cells are never serialized.
        # This does not accept a sparse source or a populated audit value.
        if candidate and entity["name"] in {_CASH_OPTIONS, _CASH_TIME}:
            for row in actual_rows:
                row.update({field: "" for field in _CASH_IMPORT_OMITTED_WHO})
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
    if metadata["ProcessStatus"] != SUCCESS_STATUS:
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
            ) not in satisfied and not (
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
    output_path = _cash_plain_path(output_path)
    try:
        output_path.parent.mkdir(parents=True, exist_ok=True)
        _cash_plain_path(output_path.parent)
        with zipfile.ZipFile(output_path, "x") as archive:
            for member in template.member_names:
                if member in entity_by_member:
                    entity = entity_by_member[member]
                    content = _csv_bytes(_cash_candidate_headers(contract, entity, has_rows=bool(rows[entity["name"]])), rows[entity["name"]])
                    member_info = template.member_infos[member]
                elif member == metadata_member:
                    content = baseline.member_bytes[member]
                    member_info = baseline.member_infos[member]
                else:
                    content = template.member_bytes[member]
                    member_info = template.member_infos[member]
                archive.writestr(member_info, content)
    except OSError as exc:
        raise AdapterError("Cannot create candidate output: " + str(output_path)) from exc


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
    candidate = _read_package(candidate_path, contract, candidate=True)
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
        expected = (_cash_candidate_schema_fingerprint(contract, baseline, candidate.rows)
                    if label == "candidate" else expected_fingerprint)
        if fingerprint != expected:
            issues.append(
                {"code": "SCHEMA_FINGERPRINT", "message": f"{label} schema fingerprint {fingerprint} differs from {expected}."}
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
        "candidateSchemaFingerprint": fingerprints["candidate"],
        "candidateHeaders": candidate.headers,
        "omittedServiceOwnedAuditFields": list(_CASH_IMPORT_OMITTED_WHO),
        "omittedServiceOwnedAuditFieldsByEntity": {
            entity["name"]: (list(_CASH_IMPORT_OMITTED_WHO)
                if entity["name"] == _CASH_OPTIONS
                or (entity["name"] == _CASH_TIME and candidate.rows[entity["name"]]) else [])
            for entity in contract["package"]["entities"]
        },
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
        first_result = build_candidate(
            contract, template_path, baseline_path, blueprint_path, requirements_path, first
        )
        second_result = build_candidate(
            contract, template_path, baseline_path, blueprint_path, requirements_path, second
        )
        if first_result["status"] != second_result["status"]:
            raise AdapterError("Repeated builds returned inconsistent outcomes; refresh the baseline.")
        if first_result["status"] == "NO_OP":
            for field in ("baselineSha256", "designSha256"):
                if first_result[field] != second_result[field]:
                    raise AdapterError("No-op source/design changed between repeated builds.")
            return {"schemaVersion": SCHEMA_VERSION, "status": "NO_OP",
                    "task": contract["task"], "baselineSha256": first_result["baselineSha256"],
                    "designSha256": first_result["designSha256"], "candidateWritten": False,
                    "comparison": "not_applicable_no_candidate",
                    "reason": "Both builds are already satisfied; no candidate ZIP exists to compare."}
        if first_result["status"] != "PASS":
            raise AdapterError("Repeated candidate builds did not succeed.")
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
    candidate = _read_package(candidate_path, contract, candidate=True)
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
        return result.get("status") == SUCCESS_STATUS
    return result.get("status", "PASS") in {"PASS", "NO_OP"}


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    report_write_started = False
    try:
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
            report_write_started = True
            _write_json(args.report, result)
        print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))
        return 0 if _command_succeeded(args.command, result) else 2
    except AdapterError as exc:
        failure = {
            "schemaVersion": SCHEMA_VERSION,
            "status": "FAIL",
            "errors": [{"code": "ADAPTER_ERROR", "message": str(exc)}],
        }
        if getattr(args, "report", None) and not report_write_started:
            try:
                _write_json(args.report, failure)
            except (AdapterError, OSError) as report_error:
                failure["errors"].append({"code": "REPORT_WRITE_ERROR", "message": str(report_error)})
        print(json.dumps(failure, indent=2, sort_keys=True), file=sys.stderr)
        return 2


# Task-owned offline semantics. Sources: SRC-OPTIONS-AM, SRC-TIME-AM,
# SRC-BO-DEFINITIONS, SRC-OPTIONS-EO, SRC-TIME-EO and SRC-UI-AM.
# This code is appended to the generated runtime before its main entry point.
import copy as _cash_copy

_CASH_OPTIONS = "ORA_CE_CP_OPTION"
_CASH_TIME = "ORA_CE_CP_OPTION_TIME_DIM"
_CASH_KEYS = ("ExtractionDuration", "ReportingCurrency")
_cash_original_row_key = _row_key
_cash_original_target_tuple = _target_tuple
_cash_original_read_package = _read_package
_cash_original_row_index = _row_index
_cash_original_normalized_blueprint = _normalized_blueprint
_cash_original_validate_blueprint = _validate_blueprint
_cash_original_satisfied_prerequisites = _satisfied_prerequisites
_cash_original_candidate_rows = _candidate_rows
_cash_original_semantic_issues = _semantic_issues
_cash_original_build_candidate = build_candidate
_cash_original_validate_candidate = validate_candidate
_cash_original_reconcile = reconcile
_cash_original_requirements = _requirements


def _cash_singleton_rows(package, entity):
    rows = package.rows[entity["name"]]
    if len(rows) > 1:
        raise AdapterError("Options singleton contains multiple rows / duplicate key; clarify fresh setup before any candidate.")
    if rows and any(not isinstance(rows[0].get(k), str) or not rows[0][k] for k in _CASH_KEYS):
        raise AdapterError("Options singleton has a blank key component.")
    return rows


def _row_key(entity, row):
    if entity["name"] == _CASH_OPTIONS:
        return ("non-PCF-options-singleton",)
    return _cash_original_row_key(entity, row)


def _target_tuple(entity, target):
    if entity["name"] == _CASH_OPTIONS:
        return ("non-PCF-options-singleton",)
    return _cash_original_target_tuple(entity, target)


def _row_index(package, entity):
    if entity["name"] == _CASH_OPTIONS:
        _cash_singleton_rows(package, entity)
    return _cash_original_row_index(package, entity)


def _read_package(path, contract, *, candidate=False):
    package = _cash_original_read_package(path, contract, candidate=candidate)
    _cash_singleton_rows(package, _entity_map(contract)[_CASH_OPTIONS])
    return package


def _normalized_blueprint(contract, design):
    if not isinstance(design, dict):
        raise AdapterError("Normalized design input must be a JSON object.")
    if not isinstance(design.get("operations"), list) or not design["operations"]:
        raise AdapterError("Design must contain a nonempty operations array.")
    for op in design["operations"]:
        if not isinstance(op, dict) or not isinstance(op.get("values"), dict) or not isinstance(op.get("targetKey"), dict):
            raise AdapterError("Each operation requires an object targetKey and values; clarify missing inputs.")
        if isinstance(op, dict) and "action" not in op:
            raise AdapterError("Explicit create/update action is required; clarify business intent before a candidate.")
        if isinstance(op, dict) and "LockFlag" in (op.get("values") or {}):
            raise AdapterError("LockFlag is service-owned; no source-backed create contract; no source-backed update contract permits user lock/unlock.")
    result = _cash_original_normalized_blueprint(contract, design)
    entities = _entity_map(contract)
    for op in result["operations"]:
        replacement = op.get("replacementValues", {})
        if not isinstance(replacement, dict):
            raise AdapterError("replacementValues must be an object.")
        if replacement:
            if op.get("entity") != _CASH_OPTIONS or op.get("action") != "update" or not set(replacement) <= set(_CASH_KEYS):
                raise AdapterError("Only an exact-target options update may declare alternate-key replacementValues.")
            if set(replacement) & set(op["values"]):
                raise AdapterError("Declare each replacement field only once, in replacementValues.")
            normalized = {field: _normalize_field_value(entities[_CASH_OPTIONS], field, value, op["id"])
                          for field, value in replacement.items()}
            op["replacementValues"] = normalized
            op["values"].update(normalized)
    for name in ("cubeStateEvidence", "applicationValidationAcceptance"):
        if name in design:
            result[name] = _cash_copy.deepcopy(design[name])
    return result


def _cash_acceptance_map(contract, blueprint):
    receipts = blueprint.get("applicationValidationAcceptance", [])
    if not isinstance(receipts, list):
        raise AdapterError("applicationValidationAcceptance must be an array.")
    by_id = {op["id"]: op for op in blueprint["operations"]}
    accepted = {}
    for receipt in receipts:
        if not isinstance(receipt, dict):
            raise AdapterError("Application-validation acceptance must be an object.")
        op = by_id.get(receipt.get("operationId"))
        fields = receipt.get("fields")
        if (not op or op["action"] != "update" or op["entity"] != _CASH_OPTIONS
                or not isinstance(fields, list) or not fields or len(fields) != len(set(fields))
                or not set(fields) <= {"BalanceCode", "DefaultTransactionCalendar"}
                or not set(fields) <= set(op["values"])):
            raise AdapterError("Acceptance must bind exact eligible ordinary update fields; key, audit, lock, create and unsupported operations cannot be overridden.")
        if (receipt.get("accepted") is not True
                or receipt.get("baselineSha256") != blueprint.get("baselineSha256")
                or receipt.get("environment") != blueprint.get("environment")
                or not isinstance(receipt.get("acknowledgement"), str)
                or not receipt["acknowledgement"].strip()):
            raise AdapterError("Acceptance requires explicit acknowledgement bound to this exact baseline and environment; it is not import authorization.")
        for field in fields:
            key = (op["id"], field)
            if key in accepted:
                raise AdapterError("Duplicate application-validation acceptance.")
            accepted[key] = receipt
    return accepted


def _satisfied_prerequisites(blueprint, contract):
    satisfied = _cash_original_satisfied_prerequisites(blueprint, contract)
    accepted = _cash_acceptance_map(contract, blueprint)
    entities = _entity_map(contract)
    declared = {(entity["name"], item["field"], item["resolver"])
                for entity in entities.values()
                for item in entity.get("conditionallyBlockedFields", [])}
    for receipt in blueprint.get("prerequisites", []):
        if isinstance(receipt, dict) and receipt.get("status") == "verified":
            identity = (receipt.get("entity"), receipt.get("field"), receipt.get("resolver"))
            if identity in declared and receipt.get("evidence"):
                # Exact value/environment/baseline uniqueness is enforced below
                # before any candidate may be built.
                satisfied.add(identity)
    for op in blueprint["operations"]:
        for item in entities.get(op["entity"], {}).get("conditionallyBlockedFields", []):
            if (op["id"], item["field"]) in accepted:
                satisfied.add((op["entity"], item["field"], item["resolver"]))
    return satisfied


def _cash_bind_baseline(blueprint, baseline):
    if blueprint.get("baselineSha256") != baseline.archive_sha256:
        raise AdapterError("Stale baseline or missing baseline SHA binding; normalize again from the exact fresh export.")
    if (blueprint.get("environment") != baseline.metadata["ProcessEnv"]
            or blueprint.get("release") != baseline.metadata["ProcessRelease"]):
        raise AdapterError("Blueprint environment/release differs from the bound baseline.")


def _cash_reference_receipt(contract, blueprint, baseline, entity, field, value):
    resolvers = [item["resolver"] for item in _entity_map(contract)[entity].get("conditionallyBlockedFields", [])
                 if item["field"] == field]
    if len(resolvers) != 1:
        raise AdapterError("Reference field must declare exactly one source-backed resolver: " + entity + "." + field)
    matches = [receipt for receipt in blueprint.get("prerequisites", [])
        if isinstance(receipt, dict) and receipt.get("entity") == entity and receipt.get("field") == field
        and receipt.get("status") in {"satisfied", "verified"}
        and receipt.get("resolver") == resolvers[0]
        and str(receipt.get("value", "")) == str(value)
        and receipt.get("baselineSha256") == baseline.archive_sha256
        and receipt.get("environment") == baseline.metadata["ProcessEnv"]
        and isinstance(receipt.get("evidence"), str) and receipt["evidence"].strip()]
    if len(matches) != 1:
        raise AdapterError("Require exactly one current environment/value-bound reference receipt for " + entity + "." + field + "; clarify missing or ambiguous evidence before a candidate.")


def _validate_blueprint(contract, blueprint, baseline=None):
    entities = _entity_map(contract)
    if not isinstance(blueprint, dict) or not isinstance(blueprint.get("operations"), list) or not blueprint["operations"]:
        raise AdapterError("Blueprint must contain a nonempty operations array.")
    for op in blueprint["operations"]:
        if not isinstance(op, dict) or not isinstance(op.get("id"), str) or not op["id"]:
            raise AdapterError("Each blueprint operation requires a stable id.")
        if not isinstance(op.get("values"), dict):
            raise AdapterError("Operation values must be an object.")
        if op.get("entity") in entities:
            if not isinstance(op.get("targetKey"), dict) or set(op["targetKey"]) != set(entities[op["entity"]]["keyFields"]):
                raise AdapterError("Operation targetKey must contain exactly the complete source-backed key fields.")
    projected = _cash_copy.deepcopy(blueprint)
    projected_contract = _cash_copy.deepcopy(contract)
    projected_entities = _entity_map(projected_contract)
    if baseline is not None:
        rows = _cash_singleton_rows(baseline, entities[_CASH_OPTIONS])
        if "baselineSha256" in blueprint:
            _cash_bind_baseline(blueprint, baseline)
    else:
        rows = []
    accepted = _cash_acceptance_map(contract, blueprint)
    satisfied = _satisfied_prerequisites(blueprint, contract)
    sensitive = False
    for original, op in zip(blueprint["operations"], projected["operations"]):
        if original.get("preserveOtherValues") is False or original.get("preserveUnspecifiedRows") is False:
            raise AdapterError("Options replacement and package preservation cannot be disabled.")
        if original.get("entity") not in entities:
            continue  # Canonical validator reports unknown entity precisely.
        if original["entity"] == _CASH_TIME and original["action"] == "update":
            raise AdapterError("Time-dimension entity " + _CASH_TIME + " is not an implementor target for update; an override cannot bypass entity-operation ownership. A different calendar is a distinct create, not a key rename or lock update.")
        if "LockFlag" in original.get("values", {}):
            raise AdapterError("LockFlag is service-owned; no source-backed create contract; no source-backed update contract permits user lock/unlock.")
        if original["entity"] == _CASH_OPTIONS:
            replacement = original.get("replacementValues", {})
            if not isinstance(replacement, dict) or not set(replacement) <= set(_CASH_KEYS):
                raise AdapterError("Invalid singleton replacement fields.")
            if replacement and original["action"] != "update":
                raise AdapterError("replacementValues applies only to an exact-target singleton update.")
            key_changes = set(original.get("values", {})) & set(_CASH_KEYS)
            if key_changes != set(replacement) or any(original["values"][key] != replacement[key] for key in replacement):
                raise AdapterError("Operation " + original["id"] + " cannot change key/audit fields " + str(sorted(key_changes | set(replacement))) + " through ordinary values; explicitly declare replacementValues and retain the original exact target.")
            if baseline is not None and original["action"] == "update":
                if len(rows) != 1 or any(str(original["targetKey"].get(k, "")) != rows[0][k] for k in _CASH_KEYS):
                    raise AdapterError("Original singleton target does not exist exactly once in the fresh current export.")
            if original["action"] == "create":
                sensitive = True
                if baseline is not None and rows:
                    raise AdapterError("Options singleton already exists; a different alternate key is not a duplicate-create escape.")
                combined = {**original.get("targetKey", {}), **original.get("values", {})}
                if baseline is not None:
                    for field in ("ExtractionDuration", "ReportingCurrency", "BalanceCode"):
                        if not str(combined.get(field, "")).strip():
                            raise AdapterError("Options create requires explicit " + field + ".")
            for field in key_changes:
                _validate_field_value(entities[_CASH_OPTIONS], field, original["values"][field], original["id"])
                for item in entities[_CASH_OPTIONS].get("conditionallyBlockedFields", []):
                    if item["field"] == field and (_CASH_OPTIONS, field, item["resolver"]) not in satisfied:
                        raise AdapterError("Replacement reference requires verified evidence: " + field)
                del op["values"][field]
            if key_changes and not op["values"]:
                # Canonical validation expects a nonempty ordinary values map.
                # This internal unchanged field is only a validation projection;
                # the actual normalized request and candidate remain unchanged.
                if baseline is not None and rows:
                    op["values"] = {"BalanceDateThreshold": rows[0]["BalanceDateThreshold"]}
                else:
                    op["values"] = {"BalanceDateThreshold": "0"}
            sensitive = sensitive or bool(key_changes) or "DefaultTransactionCalendar" in original.get("values", {})
            if original.get("values", {}).get("BalanceCode") in {"ORA_OIBD", "ORA_CIBD", "ORA_RCLAV", "ORA_RCLBD", "ORA_ROPAV", "ORA_ROPBD"}:
                raise AdapterError("BalanceCode is excluded by the source-proven cash-position lookup; acceptance cannot override a known exclusion.")
            for field in ("BalanceDateThreshold", "DefaultTransactionCalendar"):
                value = original.get("values", {}).get(field)
                if value is not None and str(value) != "":
                    if isinstance(value, bool) or not re.fullmatch(r"[+-]?\d+", str(value)) or abs(int(value)) > 999999999999999999:
                        raise AdapterError(field + " expects a source-compatible integral NUMBER(18,0) value; do not truncate or invent a business range.")
            if baseline is not None:
                supplied = {**(original["targetKey"] if original["action"] == "create" else {}), **original.get("values", {})}
                for field in ("ExtractionDuration", "ReportingCurrency", "BalanceCode", "DefaultTransactionCalendar"):
                    if field not in supplied or (field == "DefaultTransactionCalendar" and str(supplied[field]) == ""):
                        continue
                    unchanged = original["action"] == "update" and rows and str(supplied[field]) == rows[0][field]
                    if unchanged:
                        projected_entities[_CASH_OPTIONS]["conditionallyBlockedFields"] = [item for item in projected_entities[_CASH_OPTIONS].get("conditionallyBlockedFields", []) if item["field"] != field]
                    elif (original["id"], field) not in accepted:
                        domain = entities[_CASH_OPTIONS].get("valueContracts", {}).get(field, {})
                        if (field == "ExtractionDuration"
                                and domain.get("constraintKind") == "seeded-enumeration"
                                and domain.get("extensible") is False
                                and domain.get("publicPreflightPolicy") == "not_applicable"):
                            _validate_field_value(entities[_CASH_OPTIONS], field, supplied[field], original["id"])
                        else:
                            _cash_reference_receipt(contract, blueprint, baseline, _CASH_OPTIONS, field, supplied[field])
        elif original["entity"] == _CASH_TIME and original["action"] == "create":
            sensitive = True
            if not original.get("values"):
                op["values"] = {"LockFlag": "N"}
                projected_entities[_CASH_TIME].setdefault("createFields", {})["LockFlag"] = {"sourceIds": ["SRC-UI-AM", "SRC-TIME-EO"]}
            if baseline is not None:
                _cash_reference_receipt(contract, blueprint, baseline, _CASH_TIME, "UserPeriodSetName", original.get("targetKey", {}).get("UserPeriodSetName", ""))
    if baseline is not None:
        creates_options = any(op["entity"] == _CASH_OPTIONS and op["action"] == "create" for op in blueprint["operations"])
        if any(op["entity"] == _CASH_TIME for op in blueprint["operations"]) and not rows and not creates_options:
            raise AdapterError("Time-dimension changes require an existing preserved options singleton or an explicit options create in the same design.")
        if sensitive:
            receipt = blueprint.get("cubeStateEvidence", {})
            if (not isinstance(receipt, dict) or receipt.get("state") != "unlocked"
                    or receipt.get("baselineSha256") != baseline.archive_sha256
                    or receipt.get("environment") != baseline.metadata["ProcessEnv"]
                    or not isinstance(receipt.get("evidence"), str) or not receipt["evidence"].strip()):
                raise AdapterError("Cube-sensitive change requires explicit current unlocked-state evidence bound to this baseline/environment; LockFlag alone is insufficient.")
    _cash_original_validate_blueprint(projected_contract, projected, baseline)
    # Acceptance is an explicit unresolved-business-validation choice only.
    # It never converts the reference into verified evidence or permits import.
    for op in blueprint["operations"]:
        fields = sorted(field for oid, field in accepted if oid == op["id"])
        if fields and not any(w.get("code") == "CASH_OPTIONS_APPLICATION_VALIDATION" and w.get("operationId") == op["id"] for w in blueprint.get("warnings", []) if isinstance(w, dict)):
            blueprint.setdefault("warnings", []).append({"code": "CASH_OPTIONS_APPLICATION_VALIDATION", "operationId": op["id"], "fields": fields, "message": "Reference evidence remains unresolved. Exact business-validation uncertainty was accepted for preview only; normal environment/candidate approval, one submission, diagnostics and fresh-export reconciliation remain required."})


def normalize_design(contract, baseline_path, request_path, design_path):
    baseline = _read_package(baseline_path, contract)
    blueprint = _normalized_blueprint(contract, _read_json(design_path))
    blueprint.update(baselineSha256=baseline.archive_sha256,
                     environment=baseline.metadata["ProcessEnv"], release=baseline.metadata["ProcessRelease"])
    _validate_blueprint(contract, blueprint, baseline)
    requirements = _requirements(contract, blueprint)
    preview = {"schemaVersion": SCHEMA_VERSION, "task": blueprint["task"],
        "requestSha256": _sha256_path(request_path), "designSha256": _sha256_bytes(_canonical_bytes(blueprint)),
        "baselineSha256": baseline.archive_sha256, "environment": blueprint["environment"], "release": blueprint["release"],
        "operations": [{"id": op["id"], "action": op["action"], "entity": op["entity"],
            "targetKey": op["targetKey"], "requestedValues": op["values"],
            "preserveOtherValues": True, "preserveUnspecifiedRows": True} for op in blueprint["operations"]],
        "explicitDefaults": blueprint["explicitDefaults"], "preservedValues": blueprint["preservedValues"], "prerequisites": blueprint["prerequisites"],
        "warnings": blueprint["warnings"], "evidenceUnresolvedUpdateOverrides": blueprint.get("evidenceUnresolvedUpdateOverrides", []),
        "requirementCount": len(requirements)}
    return blueprint, preview, requirements


def _candidate_rows(contract, baseline, blueprint):
    output = _cash_original_candidate_rows(contract, baseline, blueprint)
    entities = _entity_map(contract)
    if not output[_CASH_OPTIONS]:
        before = _cash_singleton_rows(baseline, entities[_CASH_OPTIONS])
        if len(before) != 1:
            raise AdapterError("A full preserved options dependency row is required; header-only preservation is not established.")
        row = dict(before[0])
        for field in entities[_CASH_OPTIONS]["auditFields"]:
            row[field] = ""
        output[_CASH_OPTIONS] = [row]
    for row in output[_CASH_TIME]:
        row["LockFlag"] = "N"
    return output


def _cash_expected_create_row(entity, operation):
    """Exact normalized create intent, including declared defaults/derived lock."""
    row = {field: "" for field in entity["headers"]}
    row.update({field: str(value) for field, value in operation["targetKey"].items()})
    row.update({field: str(value) for field, value in operation["values"].items()})
    if entity["name"] == _CASH_TIME:
        row["LockFlag"] = "N"
    return row


def _semantic_issues(contract, candidate, baseline, blueprint, requirements):
    view = _cash_copy.deepcopy(candidate)
    dependency = not any(op["entity"] == _CASH_OPTIONS for op in blueprint["operations"])
    issues = []
    if dependency:
        expected = baseline.rows[_CASH_OPTIONS]
        actual = candidate.rows[_CASH_OPTIONS]
        entity = _entity_map(contract)[_CASH_OPTIONS]
        if len(expected) != 1 or len(actual) != 1 or any(actual[0][field] != expected[0][field] for field in entity["headers"] if field not in entity["auditFields"]):
            issues.append({"code": "OPTIONS_DEPENDENCY_DRIFT", "message": "Candidate must contain the complete unchanged options singleton for a dimension-only design."})
        if actual and any(actual[0][field] != "" for field in entity["auditFields"]):
            issues.append({"code": "AUDIT_FIELD_POPULATED", "message": "Preserved options dependency audit fields must remain service-owned blanks."})
        view.rows[_CASH_OPTIONS] = []
    issues += _cash_original_semantic_issues(contract, view, baseline, blueprint, requirements)
    entities = _entity_map(contract)
    for operation in blueprint["operations"]:
        if operation["action"] != "create":
            continue
        entity = entities[operation["entity"]]
        expected = _cash_expected_create_row(entity, operation)
        actual = _row_index(candidate, entity).get(_target_tuple(entity, operation["targetKey"]))
        if actual is not None:
            for field in entity["headers"]:
                if field not in entity["auditFields"] and actual[field] != expected[field]:
                    issues.append({"code": "UNREQUESTED_CREATE_VALUE",
                        "message": "Created candidate differs from complete normalized intent: " + entity["name"] + "." + field})
    for op in blueprint["operations"]:
        if op["entity"] == _CASH_OPTIONS and op["action"] == "create":
            rows = candidate.rows[_CASH_OPTIONS]
            if len(rows) != 1 or any(rows[0][field] != str(op["targetKey"][field]) for field in _CASH_KEYS):
                issues.append({"code": "SINGLETON_CREATE_KEY_DRIFT", "message": "Created singleton must retain every explicitly requested alternate-key business value."})
    if any(row.get("LockFlag") != "N" for row in candidate.rows[_CASH_TIME]):
        issues.append({"code": "SERVICE_LOCK_DRIFT", "message": "A new time-dimension row must serialize technical LockFlag N; no user lock control exists."})
    return issues


def _requirements(contract, blueprint):
    result = _cash_original_requirements(contract, blueprint)
    for op in blueprint["operations"]:
        if op["entity"] == _CASH_OPTIONS and op["action"] == "create":
            for field in _CASH_KEYS:
                result.append({"id": "REQ-%03d" % (len(result) + 1), "kind": "value",
                    "operationId": op["id"], "entity": _CASH_OPTIONS, "targetKey": op["targetKey"],
                    "field": field, "requestedValue": str(op["targetKey"][field]),
                    "requirement": "Persist the explicitly requested singleton " + field})
    for op in blueprint["operations"]:
        if op["entity"] == _CASH_TIME and op["action"] == "create":
            result.append({"id": "REQ-%03d" % (len(result) + 1), "kind": "value",
                "operationId": op["id"], "entity": _CASH_TIME, "targetKey": op["targetKey"],
                "field": "LockFlag", "requestedValue": "N",
                "requirement": "Verify source-derived initial LockFlag N on the new time-dimension record; not a caller lock input"})
    # Existing value/key/derived-lock requirements remain stable. Add explicit
    # expectations for every omitted business field; no server default is inferred.
    covered = {(item.get("operationId"), item.get("field")) for item in result if item.get("kind") == "value"}
    entities = _entity_map(contract)
    for operation in blueprint["operations"]:
        if operation["action"] != "create":
            continue
        entity = entities[operation["entity"]]
        expected = _cash_expected_create_row(entity, operation)
        for field in entity["headers"]:
            if field in entity["auditFields"] or field in entity["keyFields"] or (operation["id"], field) in covered:
                continue
            result.append({"id": "REQ-%03d" % (len(result) + 1), "kind": "value",
                "operationId": operation["id"], "entity": entity["name"],
                "targetKey": operation["targetKey"], "field": field,
                "requestedValue": expected[field],
                "requirement": "Verify complete normalized create state for " + entity["name"] + "." + field})
    return result


def build_candidate(contract, template_path, baseline_path, blueprint_path, requirements_path, output_path):
    _cash_bind_baseline(_read_json(blueprint_path), _read_package(baseline_path, contract))
    return _cash_original_build_candidate(contract, template_path, baseline_path, blueprint_path, requirements_path, output_path)


def validate_candidate(contract, template_path, baseline_path, blueprint_path, requirements_path, candidate_path):
    _cash_bind_baseline(_read_json(blueprint_path), _read_package(baseline_path, contract))
    return _cash_original_validate_candidate(contract, template_path, baseline_path, blueprint_path, requirements_path, candidate_path)


def reconcile(contract, baseline_path, candidate_path, blueprint_path, requirements_path, export_path):
    baseline = _read_package(baseline_path, contract)
    _cash_bind_baseline(_read_json(blueprint_path), baseline)
    persisted = _read_package(export_path, contract)
    if any(persisted.metadata[k] != baseline.metadata[k] for k in ("ProcessEnv", "ProcessRelease")):
        raise AdapterError("Reconciliation export environment/release differs from the bound baseline.")
    candidate = _read_package(candidate_path, contract, candidate=True)
    blueprint = _read_json(blueprint_path)
    requirements = _read_json(requirements_path)
    _requirement_contract(contract, blueprint, requirements)
    issues = _semantic_issues(contract, candidate, baseline, blueprint, requirements)
    metadata = contract["package"]["metadataMember"]
    if candidate.member_bytes[metadata] != baseline.member_bytes[metadata]:
        issues.append({"code": "METADATA_PROVENANCE", "message": "Candidate metadata differs from baseline."})
    if _schema_fingerprint(contract, candidate) != _cash_candidate_schema_fingerprint(contract, baseline, candidate.rows):
        issues.append({"code": "SCHEMA_FINGERPRINT", "message": "Candidate schema differs from exact task."})
    if issues:
        raise AdapterError("Candidate integrity or preserved dependency validation failed before reconciliation.")
    return _cash_original_reconcile(contract, baseline_path, candidate_path, blueprint_path, requirements_path, export_path)


def make_rollback(contract, template_path, before_path, current_path, forward_blueprint_path,
                  rollback_blueprint_path, rollback_requirements_path, output_path):
    _validate_new_outputs([rollback_blueprint_path, rollback_requirements_path, output_path],
        [template_path, before_path, current_path, forward_blueprint_path])
    before = _read_package(before_path, contract)
    current = _read_package(current_path, contract)
    forward = _read_json(forward_blueprint_path)
    _cash_bind_baseline(forward, before)
    _validate_blueprint(contract, forward, before)
    if any(current.metadata[k] != before.metadata[k] for k in ("ProcessEnv", "ProcessRelease")):
        raise AdapterError("Before/current rollback exports differ in environment or release.")
    operations = []
    for number, op in enumerate(forward["operations"], 1):
        if op["action"] != "update" or op["entity"] != _CASH_OPTIONS:
            raise AdapterError("Automatic rollback supports options updates only; no CSV delete or association cleanup is established.")
        original = before.rows[_CASH_OPTIONS][0]
        fresh = current.rows[_CASH_OPTIONS][0] if current.rows[_CASH_OPTIONS] else None
        if fresh is None or any(fresh[field] != str(value) for field, value in op["values"].items()):
            raise AdapterError("Rollback requires fresh proof that every forward value still persists; do not overwrite concurrent edits.")
        change = {"id": "RB-OP-%03d" % number, "action": "update", "entity": _CASH_OPTIONS,
            "targetKey": {field: fresh[field] for field in _CASH_KEYS},
            "values": {field: original[field] for field in op["values"] if field not in _CASH_KEYS}}
        replacement = {field: original[field] for field in op["values"] if field in _CASH_KEYS}
        if replacement:
            change["replacementValues"] = replacement
        operations.append(change)
    # Reusing a prior cube/reference acceptance would misrepresent freshness.
    # The reverse design is retained, but source-sensitive reversal must obtain
    # its own current evidence through a new normalize/design/approval journey.
    design = {"operations": operations, "prerequisites": [], "warnings": [],
              "resolvedScope": forward.get("resolvedScope", {})}
    blueprint = _normalized_blueprint(contract, design)
    blueprint.update(baselineSha256=current.archive_sha256,
                     environment=current.metadata["ProcessEnv"], release=current.metadata["ProcessRelease"])
    _validate_blueprint(contract, blueprint, current)
    requirements = _requirements(contract, blueprint)
    _write_json(rollback_blueprint_path, blueprint)
    _write_json(rollback_requirements_path, requirements)
    result = build_candidate(contract, template_path, current_path, rollback_blueprint_path, rollback_requirements_path, output_path)
    result.update(rollbackOfDesignSha256=_sha256_bytes(_canonical_bytes(forward)),
                  rollbackScope="Restore only requested options fields from the before export; preserve fresh unrelated values.")
    return result


# Task-owned invocation safety: preserve explicit source artifacts and refuse
# linked or pre-existing destinations before evaluating any command.
_cash_original_validate_new_outputs = _validate_new_outputs
_cash_original_main = main


def _cash_plain_path(path):
    path = Path(path)
    if ".." in path.parts:
        raise AdapterError("Parent traversal is not permitted in artifact paths.")
    absolute = path.absolute()
    for component in (absolute, *absolute.parents):
        if component.is_symlink() or (hasattr(component, "is_junction") and component.is_junction()):
            raise AdapterError("Linked artifact path or parent is not permitted: " + str(path))
    return path


def _validate_new_outputs(outputs, inputs):
    for path in outputs:
        _cash_plain_path(path)
    _cash_original_validate_new_outputs(outputs, inputs)


def main(argv=None):
    args = parse_args(argv)
    inputs = [getattr(args, name) for name in
              ("contract", "package", "template", "baseline", "request", "design",
               "blueprint", "requirements", "before", "current", "forward_blueprint",
               "candidate", "export") if isinstance(getattr(args, name, None), Path)]
    outputs = [getattr(args, name) for name in
               ("output", "blueprint_output", "preview_output", "requirements_output", "report")
               if isinstance(getattr(args, name, None), Path)]
    # validate's --package is an input; all actual outputs are separately named.
    try:
        _validate_new_outputs(outputs, inputs)
        return _cash_original_main(argv)
    except (AdapterError, OSError) as exc:
        # The report destination may itself be unavailable. Never recursively
        # retry it, overwrite another artifact, or turn an I/O failure into a traceback.
        print(json.dumps({"schemaVersion": SCHEMA_VERSION, "status": "FAIL",
            "error": str(exc), "errors": [{"code": "ADAPTER_ERROR", "message": str(exc)}]}),
            file=sys.stderr)
        return 2


# Task-specific import representation proposal. Sources captured in private
# import-null-source-15: CSVXmlTransform processCsvColumns/getXmlRequestDataSql,
# ModelUtil XML_EXPLICIT_NULL, task CeCpOptionsEO history-column metadata.
# Full template/current/persisted exports remain exact and are never projected.
_CASH_IMPORT_OMITTED_WHO = (
    "CreatedBy", "CreationDate", "LastUpdateDate", "LastUpdateLogin", "LastUpdatedBy",
)
_CASH_IMPORT_BUSINESS_HEADERS = (
    "ExtractionDuration", "ReportingCurrency", "BalanceCode",
    "BalanceDateThreshold", "DefaultTransactionCalendar",
)


def _cash_candidate_headers(contract, entity, *, has_rows=False):
    # Preserve the already qualified header-only time-dimension representation
    # for options-only candidates. A populated association candidate has its
    # own exact two-column import role; full source exports are never sparse.
    if entity["name"] == _CASH_TIME and has_rows:
        expected = ["LockFlag", "UserPeriodSetName"]
        if (contract["task"]["code"] != "ORA_CE_SPECIFY_CASH_POSITIONING_AND_FORECASTING_OPTION"
                or set(entity["auditFields"]) != set(_CASH_IMPORT_OMITTED_WHO)
                or len(entity["headers"]) != 7
                or set(entity["headers"]) != set(_CASH_IMPORT_OMITTED_WHO) | set(expected)
                or [field for field in entity["headers"] if field not in _CASH_IMPORT_OMITTED_WHO] != expected):
            raise AdapterError("Time-dimension audit projection requires the exact source-backed field contract.")
        return expected
    if entity["name"] != _CASH_OPTIONS:
        return list(entity["headers"])
    if (contract["task"]["code"] != "ORA_CE_SPECIFY_CASH_POSITIONING_AND_FORECASTING_OPTION"
            or set(entity["auditFields"]) != set(_CASH_IMPORT_OMITTED_WHO)
            or len(entity["headers"]) != 10
            or set(entity["headers"]) != set(_CASH_IMPORT_OMITTED_WHO) | set(_CASH_IMPORT_BUSINESS_HEADERS)):
        raise AdapterError("Audit-column projection requires the exact qualified options field contract.")
    projected = [field for field in entity["headers"] if field not in _CASH_IMPORT_OMITTED_WHO]
    if projected != list(_CASH_IMPORT_BUSINESS_HEADERS):
        raise AdapterError("Options business-header order differs from the qualified source contract.")
    return projected


def _cash_candidate_schema_fingerprint(contract, baseline, candidate_rows=None):
    projected = _cash_copy.deepcopy(baseline)
    for entity in contract["package"]["entities"]:
        has_rows = bool((candidate_rows or {}).get(entity["name"], []))
        projected.headers[entity["name"]] = _cash_candidate_headers(contract, entity, has_rows=has_rows)
    return _schema_fingerprint(contract, projected)


if __name__ == "__main__":
    raise SystemExit(main())
