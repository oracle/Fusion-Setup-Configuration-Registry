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


def _write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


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
    if not SUCCESS_STATUS.search(metadata["ProcessStatus"]):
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
    """Opt-in empty CSV strings only; preserve declared scalar types otherwise."""
    rules = entity.get("nullableKeyFields", {})
    if not isinstance(rules, dict):
        raise AdapterError("nullableKeyFields must be a source-backed mapping.")
    keys = set(entity.get("keyFields", []))
    if rules and (not set(rules) < keys or set(rules) & set(entity.get("auditFields", []))):
        raise AdapterError("Nullable keys must be a proper subset of non-audit keyFields.")
    for field, rule in rules.items():
        if (str(entity.get("types", {}).get(field) or "string").strip().lower()
                not in {"string", "int", "integer", "short", "long", "decimal", "number",
                        "float", "double", "bigdecimal", "date", "datetime", "timestamp"}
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
    # CSV has one explicit empty-string representation for a source-proven
    # optional key, including date/numeric metadata. Never coerce null/missing
    # or relax validation of any nonblank value or ordinary non-key field.
    if (isinstance(value, str) and value == ""
            and field in entity.get("nullableKeyFields", {})):
        _nullable_key_fields(entity)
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
        # Empty entities have no records to match. Never infer an identity for
        # a populated entity or allow an operation to target a keyless entity.
        if not package.rows[entity["name"]]:
            return {}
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
        if not entity["keyFields"]:
            raise AdapterError(f"Entity {entity_name} has no source-backed key.")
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
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output_path, "w") as archive:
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
            _write_json(args.report, result)
        print(json.dumps(result, indent=2, sort_keys=True, ensure_ascii=False))
        return 0 if _command_succeeded(args.command, result) else 2
    except AdapterError as exc:
        failure = {
            "schemaVersion": SCHEMA_VERSION,
            "status": "FAIL",
            "errors": [{"code": "ADAPTER_ERROR", "message": str(exc)}],
        }
        if getattr(args, "report", None):
            _write_json(args.report, failure)
        print(json.dumps(failure, indent=2, sort_keys=True), file=sys.stderr)
        return 2


# Task-specific source contract: declared FSM keys and actual import selection
# are separate. Source IDs are recorded in ora_design_enforcement.md.
_SEQUENCE_CONTEXTS = ('ORA_GL_ACCOUNTING_SEQ_PARENT', 'GL_ACCOUNTING_SEQ_OPT')
_SEQUENCE_PARENT = 'ORA_GL_ACC_SEQ_ASSIGN_PARENT'
_SEQUENCE_CHILD = 'ORA_GL_SEQ_ASSIGNMENT'
_SEQUENCE_PARENTS = {
    'ORA_GL_SEQUENCE_VERSION': ('ORA_GL_ACCOUNTING_SEQ_HDR', 'ORA_GL_ACCOUNTING_SEQ_HDR.HeaderName', 'HeaderName', 'Description'),
    'ORA_GL_ACC_SEQ_ASSIGN_PARENT': ('ORA_GL_ACCOUNTING_SEQ_PARENT', 'ORA_GL_ACCOUNTING_SEQ_PARENT.Name', 'Name', 'DateType'),
    'ORA_GL_SEQ_ASSIGNMENT': ('GL_ACCOUNTING_SEQ_OPT', 'GL_ACCOUNTING_SEQ_OPT.Name', 'Name', 'DateType'),
}


def _sequence_operation_row(entity, operation, baseline_rows):
    target = operation.get('targetKey', {})
    key = _sequence_target_tuple(entity, target)
    matches = [r for r in baseline_rows.get(entity['name'], []) if _sequence_row_key(entity,r) == key]
    if len(matches) > 1:raise AdapterError('Duplicate declared package key in parent/child source.')
    row = dict(matches[0]) if matches else {f:'' for f in entity['headers']}
    row.update({f:str(v) for f,v in target.items()});row.update({f:str(v) for f,v in operation.get('values',{}).items()})
    return row


def _sequence_materialize_parents(contract, design, baseline_rows):
    """Materialize only declared parents, preserving fresh baseline business values."""
    value = json.loads(json.dumps(design)); operations = value.get('operations')
    if not isinstance(operations,list):return value,[]
    entities = _entity_map(contract); added=[]; ids={o.get('id') for o in operations if isinstance(o,dict)}
    for operation in list(operations):
        if not isinstance(operation,dict) or operation.get('entity') not in _SEQUENCE_PARENTS:continue
        entity=entities[operation['entity']]
        if not isinstance(operation.get('targetKey'),dict) or not isinstance(operation.get('values'),dict):continue
        row=_sequence_operation_row(entity,operation,baseline_rows)
        parent_name,reference,key_field,preserve_field=_SEQUENCE_PARENTS[entity['name']]
        if entity['name']=='ORA_GL_SEQUENCE_VERSION':
            declared=row.get(reference) or row.get('HeaderName')
            if not declared or declared!=row.get('HeaderName'):raise AdapterError('Version header and qualified parent reference disagree.')
            if not row.get(reference):operation['values'][reference]=declared
        else:declared=row.get(reference)
        if not declared:raise AdapterError('Missing declared CSV parent-reference value.')
        present=[o for o in operations if isinstance(o,dict) and o.get('entity')==parent_name and o.get('targetKey',{}).get(key_field)==declared]
        if present:continue
        matches=[r for r in baseline_rows.get(parent_name,[]) if r.get(key_field)==declared]
        peer=[]
        if not matches and parent_name in _SEQUENCE_CONTEXTS:
            peer=[o for o in operations if o.get('entity') in _SEQUENCE_CONTEXTS and o.get('entity')!=parent_name and o.get('action')=='create' and o.get('targetKey',{}).get('Name')==declared]
        if len(matches)!=1 and len(peer)!=1:raise AdapterError('Referenced parent must exist exactly once in the fresh target export or be explicitly designed in this package.')
        number=len(added)+1
        while 'SEQUENCE-CARRIER-'+str(number) in ids:number+=1
        identifier='SEQUENCE-CARRIER-'+str(number);ids.add(identifier)
        if matches:
            action='update';values={preserve_field:matches[0][preserve_field]}
        else:
            action='create';supplied={**peer[0]['targetKey'],**peer[0]['values']}
            values={f:v for f,v in supplied.items() if f in entities[parent_name]['createFields'] and f!=key_field}
        carrier={'id':identifier,'action':action,'entity':parent_name,'targetKey':{key_field:declared},'values':values,'preserveOtherValues':True,'preserveUnspecifiedRows':True}
        operations.append(carrier);added.append({'operationId':identifier,'entity':parent_name,'action':action,'targetKey':{key_field:declared},'sourceIds':['SRC-CODE-BO-SEED','SRC-CODE-REFERENCE-SEED'],'businessChange':'No extra business change beyond the explicitly designed parent/context; existing values are preserved.'})
    # Both XML groups may carry the same context. Carry the union of explicit
    # changes in each representation so a later group cannot restore old values.
    context_values={};carrier_ids={a['operationId'] for a in added}
    for operation in operations:
        if not isinstance(operation,dict) or operation.get('entity') not in _SEQUENCE_CONTEXTS:continue
        if operation.get('id') in carrier_ids:continue
        name=operation.get('targetKey',{}).get('Name'); merged=context_values.setdefault(name,{})
        for f,v in operation.get('values',{}).items():
            if f in merged and str(merged[f])!=str(v):raise AdapterError('Conflicting explicit values for the same context aliases.')
            merged[f]=v
    for operation in operations:
        if isinstance(operation,dict) and operation.get('entity') in _SEQUENCE_CONTEXTS:
            operation['values'].update(context_values.get(operation.get('targetKey',{}).get('Name'),{}))
    return value,added


def _sequence_require_parents(contract,blueprint,baseline_rows):
    entities=_entity_map(contract)
    for operation in blueprint.get('operations',[]):
        if operation['entity'] not in _SEQUENCE_PARENTS:continue
        row=_sequence_operation_row(entities[operation['entity']],operation,baseline_rows)
        parent,reference,key,_=_SEQUENCE_PARENTS[operation['entity']]
        if operation['entity']=='ORA_GL_SEQUENCE_VERSION' and row.get(reference)!=row.get('HeaderName'):
            raise AdapterError('Version header and qualified parent reference disagree.')
        if not any(o['entity']==parent and str(o['targetKey'].get(key,''))==row.get(reference,'') for o in blueprint['operations']):
            raise AdapterError('Nested child package is missing its declared full parent carrier.')


def _sequence_key_value(entity, field, value):
    if value == '':
        return ''
    kind = str(entity.get('types', {}).get(field, 'string')).lower()
    text = str(value)
    if kind == 'date':
        for pattern, shape in (('%Y-%m-%d', r'\d{4}-\d{2}-\d{2}'),
                               ('%Y/%m/%d', r'\d{4}/\d{2}/\d{2}')):
            if re.fullmatch(shape, text):
                try:
                    return datetime.strptime(text, pattern).date().isoformat()
                except ValueError:
                    break
        raise AdapterError('Unsupported or invalid exported sequence date key; no locale inference.')
    if kind in {'long', 'int', 'integer'}:
        if re.fullmatch(r'[+-]?\d+', text):
            return str(int(text))
        raise AdapterError('Invalid nonblank numeric sequence key.')
    return text


def _sequence_row_key(entity, row):
    return tuple(_sequence_key_value(entity, f, row.get(f, '')) for f in entity['keyFields'])


def _sequence_target_tuple(entity, target):
    return tuple(_sequence_key_value(entity, f, target.get(f, '')) for f in entity['keyFields'])


def _sequence_date(value):
    return _sequence_key_value({'types': {'date': 'date'}}, 'date', value) if value else '1900-01-01'


def _sequence_context_key(row):
    return tuple(row.get(f, '') for f in ('TableName', 'EventCode', 'LedgerName', 'LegalEntityIdentifier'))


def _sequence_parent_match(row, link=False):
    prefix = 'Link' if link else ''
    return (row.get(prefix+'HeaderName', '') or '-1',
            _sequence_date(row.get(prefix+'StartDate', '')),
            _sequence_date(row.get(prefix+'EndDate', '')),
            row.get(prefix+'JeSourceKey', '') or '-1',
            row.get(prefix+'JeCategoryKey', '') or '-1', row.get('TableName', ''))


def _sequence_same_row(entity, left, right):
    return _sequence_row_key(entity, left) == _sequence_row_key(entity, right)


def _sequence_context_rule(row):
    # Current source SeqEntitySeedSD GL/SLA tuples, not values inferred from exports.
    table = row.get('TableName'); event = row.get('EventCode')
    rule = (row.get('DateType'), row.get('SortOption'))
    common = {('GL_DATE','GL_DATE'), ('GL_DATE','COMPLETION_OR_POSTING_DATE'),
              ('REFERENCE_DATE','REFERENCE_DATE')}
    valid = ((table == 'GL_JE_HEADERS' and row.get('ApplicationShortName') == 'GL'
              and ((event == 'POSTING' and rule == ('GL_DATE','GL_DATE'))
                   or (event == 'PERIOD_CLOSE' and rule in common)))
             or (table == 'XLA_AE_HEADERS' and row.get('ApplicationShortName') == 'XLA'
                 and ((event == 'COMPLETION' and rule == ('GL_DATE','GL_DATE'))
                      or (event == 'PERIOD_CLOSE' and rule in common))))
    if not valid or row.get('ContextType') != 'LEDGER_AND_CURRENCY':
        raise AdapterError('No reviewed GL/SLA table/application/context/event/date/sort rule tuple.')
    if row.get('ObsoleteFlag') != 'N':
        raise AdapterError('Context retirement/reactivation is outside the supported reconciliation path.')


def _sequence_import_identity(contract, blueprint, baseline_rows):
    entities = _entity_map(contract)
    rows = {n: [dict(r) for r in values] for n, values in baseline_rows.items()}
    # Simultaneous create parents are visible to the later XML group. A source
    # matcher collision is rejected even when the declared CSV keys differ.
    pending = []
    for op in blueprint.get('operations', []):
        entity = entities[op['entity']]; key = _sequence_target_tuple(entity, op['targetKey'])
        found = [r for r in rows[op['entity']] if _sequence_row_key(entity, r) == key]
        row = dict(found[0]) if found else {f: '' for f in entity['headers']}
        if not found: row.update({f: str(v) for f,v in op['targetKey'].items()})
        row.update({f: str(v) for f,v in op['values'].items()})
        pending.append((op, row, found[0] if found else None))
    context_names = {}
    for n in _SEQUENCE_CONTEXTS:
        for row in rows[n]:
            old = context_names.get(row['Name'])
            if old is not None and _sequence_context_key(old) != _sequence_context_key(row):
                raise AdapterError('Context aliases disagree on the fresh target business identity.')
            context_names[row['Name']] = row
    original_context_names=dict(context_names)
    context_changes = {}
    context_targets={}
    for op,row,_ in pending:
        if op['entity'] not in _SEQUENCE_CONTEXTS:continue
        compared={f:v for f,v in row.items() if f not in entities[op['entity']]['auditFields']}
        if row['Name'] in context_targets and context_targets[row['Name']]!=compared:
            raise AdapterError('Conflicting same-context CSV alias rows could overwrite each other.')
        context_targets[row['Name']]=compared
    for op,row,before in pending:
        if op['entity'] not in _SEQUENCE_CONTEXTS: continue
        _sequence_context_rule(row)
        matches = [r for r in context_names.values()
                   if r.get('ObsoleteFlag') == 'N' and _sequence_context_key(r) == _sequence_context_key(row)]
        original_matches=[r for r in original_context_names.values() if r.get('ObsoleteFlag')=='N' and _sequence_context_key(r)==_sequence_context_key(row)]
        if ((op['action'] == 'create' and (original_matches or any(r['Name']!=row['Name'] for r in matches)))
                or (op['action'] == 'update' and (len(matches) != 1 or matches[0]['Name'] != row['Name']))):
            raise AdapterError('Context actual import matcher is not uniquely bound to the declared target.')
        for f,v in op['values'].items():
            k = (row['Name'],f)
            if k in context_changes and context_changes[k] != str(v):
                raise AdapterError('Conflicting changes to two CSV aliases of the same context.')
            context_changes[k] = str(v)
        context_names[row['Name']] = row
    parents = list(rows[_SEQUENCE_PARENT])
    for op,row,before in pending:
        if op['entity'] != _SEQUENCE_PARENT: continue
        ctx = context_names.get(row.get('ORA_GL_ACCOUNTING_SEQ_PARENT.Name'))
        if ctx is None or _sequence_context_key(ctx) != _sequence_context_key(row):
            raise AdapterError('Assignment package parent and business context disagree.')
        if row.get('Type') != 'Association' or row.get('Priority') != '':
            raise AdapterError('Parent assignment requires Association with a blank source-defined Priority.')
        matches = [r for r in parents if _sequence_parent_match(r) == _sequence_parent_match(row)]
        if ((op['action'] == 'create' and matches)
                or (op['action'] == 'update' and (len(matches) != 1 or not _sequence_same_row(entities[_SEQUENCE_PARENT],matches[0],row)))):
            raise AdapterError('Unsafe parent import selection: zero, multiple or different declared-key matches.')
        if op['action'] == 'create': parents.append(row)
    def resolve_parent(child):
        matches = [r for r in parents if _sequence_parent_match(r) == _sequence_parent_match(child, True)]
        if len(matches) != 1:
            raise AdapterError('Child parent reference does not have exactly one actual import match.')
        parent = matches[0]
        if (parent.get('ORA_GL_ACCOUNTING_SEQ_PARENT.Name') != child.get('GL_ACCOUNTING_SEQ_OPT.Name')
                or parent.get('UseStatusCode') == 'OBSOLETE'):
            raise AdapterError('Child parent reference selects another context or an obsolete association.')
        return parent
    def child_match(child):
        parent = resolve_parent(child)
        return (_sequence_row_key(entities[_SEQUENCE_PARENT],parent),
                _sequence_key_value(entities[_SEQUENCE_CHILD],'Priority',child.get('Priority','')),
                _sequence_parent_match(child)[:-1])
    for op,row,before in pending:
        if op['entity'] != _SEQUENCE_CHILD: continue
        ctx = context_names.get(row.get('GL_ACCOUNTING_SEQ_OPT.Name'))
        if (ctx is None or any(row.get(f,'') != ctx.get(f,'') for f in ('TableName','EventCode','LedgerName'))
                or row.get('LinkContextType') != 'LEDGER_AND_CURRENCY'):
            raise AdapterError('Child assignment context/reference does not match the owning target context.')
        wanted = 'Exception' if row.get('HeaderName') else 'Exclusion'
        if not row.get('Priority') or row.get('Type') != wanted:
            raise AdapterError('Child Type must agree with nonblank Priority and header presence.')
        signature = child_match(row)
        matches = [r for r in rows[_SEQUENCE_CHILD] if child_match(r) == signature]
        if ((op['action'] == 'create' and matches)
                or (op['action'] == 'update' and (len(matches) != 1 or not _sequence_same_row(entities[_SEQUENCE_CHILD],matches[0],row)))):
            raise AdapterError('Unsafe child import selection: zero, multiple or different declared-key matches.')


def _sequence_project_mirrors(blueprint, before_rows, persisted_rows):
    projected = {n: [dict(r) for r in values] for n,values in persisted_rows.items()}
    proofs = []; touched = {(op['entity'],op['targetKey'].get('Name')) for op in blueprint['operations']}
    for op in blueprint['operations']:
        if op['entity'] not in _SEQUENCE_CONTEXTS: continue
        counterpart = _SEQUENCE_CONTEXTS[1] if op['entity'] == _SEQUENCE_CONTEXTS[0] else _SEQUENCE_CONTEXTS[0]
        name = op['targetKey']['Name']; matches = [r for r in projected[counterpart] if r['Name'] == name]
        requested = {**op['targetKey'],**op['values']}; valid = len(matches) == 1 and all(matches[0].get(f) == str(v) for f,v in requested.items())
        proofs.append({'ruleId':'SEQ.CONTEXT.EO_ALIAS','entity':counterpart,'key':{'Name':name},'passed':valid,
                       'sourceIds':['SRC-CODE-IMPORT-AM','SRC-CODE-IMPORT-SEQCONTEXT'],
                       'fields':sorted(requested),'detail':'Fresh counterpart must expose the same requested values; no other field is projected.'})
        if valid and (counterpart,name) not in touched:
            old = [r for r in before_rows[counterpart] if r['Name'] == name]
            if op['action'] == 'update' and len(old) == 1:
                for f in op['values']:matches[0][f] = old[0][f]
    return projected,proofs


_sequence_base_validate = _validate_blueprint
def _sequence_validate(contract, blueprint, baseline=None):
    _sequence_base_validate(contract,blueprint,baseline)
    if baseline is not None:
        _sequence_require_parents(contract,blueprint,baseline.rows)
        _sequence_import_identity(contract,blueprint,baseline.rows)


_sequence_base_normalize = normalize_design
def _sequence_normalize(contract,baseline_path,request_path,design_path):
    baseline=_read_package(baseline_path,contract)
    design,carriers=_sequence_materialize_parents(contract,_read_json(design_path),baseline.rows)
    blueprint=_normalized_blueprint(contract,design);_validate_blueprint(contract,blueprint,baseline)
    # Preserve the canonical preview protocol by supplying the prepared design
    # through a memory-only reader. No caller input file or baseline is edited.
    reader=globals()['_read_json']
    def read_design(path):return design if Path(path).resolve()==Path(design_path).resolve() else reader(path)
    globals()['_read_json']=read_design
    try:result=_sequence_base_normalize(contract,baseline_path,request_path,design_path)
    finally:globals()['_read_json']=reader
    result[1]['packageCarriers']=carriers
    return result


_sequence_base_reconcile = reconcile
def _sequence_reconcile(contract, baseline_path, candidate_path, blueprint_path, requirements_path, export_path):
    # Projections apply solely to the explicitly checked alias fields, retaining
    # original hashes and reporting the raw comparison boundary. Other changes
    # continue through the unmodified generic preservation checks.
    baseline = _read_package(baseline_path,contract); actual = _read_package(export_path,contract)
    blueprint = _read_json(blueprint_path)
    projected,proofs = _sequence_project_mirrors(blueprint,baseline.rows,actual.rows)
    reader = globals()['_read_package']
    def read_for_comparison(path,declared):
        value = reader(path,declared)
        if Path(path).resolve() == Path(export_path).resolve():
            value.rows = {n:[dict(r) for r in values] for n,values in projected.items()}
        return value
    globals()['_read_package'] = read_for_comparison
    try:
        result = _sequence_base_reconcile(contract,baseline_path,candidate_path,blueprint_path,requirements_path,export_path)
    finally:
        globals()['_read_package'] = reader
    result['sourceContractChecks'] = proofs
    result['sourceContractBoundary'] = 'Expected same-EO alias changes checked independently; all other baseline values retain strict preservation.'
    if not all(p['passed'] for p in proofs):
        result['status'] = 'FAIL'; result['mismatchCount'] += sum(not p['passed'] for p in proofs)
    return result


_row_key = _sequence_row_key
_target_tuple = _sequence_target_tuple
_validate_blueprint = _sequence_validate
normalize_design = _sequence_normalize
reconcile = _sequence_reconcile


# Task-owned, offline REST response interpretation. The active workflow owns
# actual GET calls through the public core.fusion-api.rest-api-client service.
_SEQUENCE_NAME_RESOURCES = {
    'ledger': ('ledgersLOV', 'Name', 'LedgerId', None),
    'legalEntity': ('legalEntitiesLOV', 'Name', 'LegalEntityId', None),
    'journalSource': ('journalSourcesLOV', 'UserJeSourceName', 'JeSourceName', 'JeSourceKey'),
    'journalCategory': ('journalCategoriesLOV', 'UserJeCategoryName', 'JeCategoryName', 'JeCategoryKey'),
}
_SEQUENCE_NAME_FIELDS = {
    'LedgerName': ('ledger', 'LedgerName'),
    'LegalEntityName': ('legalEntity', 'LegalEntityIdentifier'),
    'JournalSourceName': ('journalSource', 'JeSourceKey'),
    'JournalCategoryName': ('journalCategory', 'JeCategoryKey'),
    'LinkJournalSourceName': ('journalSource', 'LinkJeSourceKey'),
    'LinkJournalCategoryName': ('journalCategory', 'LinkJeCategoryKey'),
}


def _sequence_reference_context(environment, base_url, locale):
    from urllib.parse import urlsplit
    if not isinstance(environment, str) or not environment.strip():
        raise AdapterError('An explicit selected reference environment is required.')
    if not isinstance(locale, str) or not re.fullmatch(r'[A-Za-z]{2,8}(?:-[A-Za-z0-9]{1,8})*', locale):
        raise AdapterError('An explicit language context is required for reference names.')
    try:
        url = urlsplit(base_url)
        valid = (url.scheme == 'https' and url.hostname and not url.username and not url.password
                 and url.path in ('', '/') and not url.query and not url.fragment)
        port = url.port
    except (ValueError, TypeError):
        valid = False
    if not valid:
        raise AdapterError('Reference base URL must be the selected HTTPS origin without credentials, query or path.')
    return {'environment': environment, 'baseUrl': url._replace(path='', netloc=url.netloc.lower()).geturl(), 'locale': locale}


def reference_name_plan(contract, baseline_path, design_path, environment, base_url, locale):
    """Return GET intents for the governed REST client; never perform HTTP."""
    context = _sequence_reference_context(environment, base_url, locale)
    baseline = _read_package(baseline_path, contract)
    design = _read_json(design_path)
    if not isinstance(design, dict) or not isinstance(design.get('operations'), list):
        raise AdapterError('Name resolution requires a design with operations.')
    needs = []; seen = set(); entities = _entity_map(contract)
    for number, op in enumerate(design['operations'], 1):
        if not isinstance(op, dict) or op.get('entity') not in entities:
            raise AdapterError('Reference operation must identify an exact task entity.')
        if (op.get('action','update') not in {'create','update'}
                or not isinstance(op.get('targetKey',{}),dict) or not isinstance(op.get('values',{}),dict)):
            raise AdapterError('Reference operation requires create/update and object-shaped targetKey/values.')
        op_id = op.get('id', f'OP-{number:03d}')
        if not isinstance(op_id, str) or not op_id or op_id in seen:
            raise AdapterError('Reference operations require unique operation IDs.')
        seen.add(op_id)
        names = op.get('referenceNames', {})
        if not isinstance(names, dict) or set(names) - set(_SEQUENCE_NAME_FIELDS):
            raise AdapterError('Unknown reference-name input; use the declared name fields only.')
        for field, name in names.items():
            kind, target = _SEQUENCE_NAME_FIELDS[field]
            if not isinstance(name, str) or not name.strip():
                raise AdapterError('Reference names must be explicit nonblank strings.')
            if target not in entities[op['entity']]['headers']:
                raise AdapterError('Reference name does not belong to the requested entity.')
            needs.append({'operationId': op_id, 'inputField': field, 'requestedName': name,
                          'kind': kind, 'targetField': target})
    if not needs:
        raise AdapterError('No referenceNames were supplied; canonical FSM designs use the existing normalize command.')
    requests = []
    for kind in sorted({n['kind'] for n in needs}):
        resource, display, identity, key = _SEQUENCE_NAME_RESOURCES[kind]
        query = {'onlyData': 'true', 'limit': '100', 'offset': '0'}
        if key:
            query['fields'] = identity + ',' + display + ',Description'
        requests.append({'kind': kind, 'owner': 'core.fusion-api.rest-api-client', 'method': 'GET',
                         'endpoint': '/fscmRestApi/resources/11.13.18.05/' + resource,
                         'query': query, 'headers': {'Accept-Language': locale},
                         'pagination': 'Advance offset by actual returned count until hasMore=false; preserve every page. Do not follow response links as new destinations.'})
    result = {'schemaVersion': 'sequence-reference-name-plan-v1', 'status': 'PASS',
              'context': context, 'baselineSha256': baseline.archive_sha256,
              'designSha256': _sha256_path(design_path),
              'sourceProcessEnv': baseline.metadata['ProcessEnv'], 'requests': requests, 'names': needs,
              'requiredFsmKeyExports': sorted({n['kind'] for n in needs if n['kind'].startswith('journal')})}
    result['requestPlanSha256'] = _sha256_bytes(_canonical_bytes(result))
    return result


def _sequence_reference_pages(capture, endpoint):
    if not isinstance(capture, dict) or capture.get('status') != 'success':
        raise AdapterError('Reference lookup unavailable; do not classify availability failure as a zero-match result.')
    if capture.get('method') != 'GET' or capture.get('endpoint') != endpoint:
        raise AdapterError('Reference response is not bound to the planned GET resource.')
    pages = capture.get('pages')
    if not isinstance(pages, list) or not pages:
        raise AdapterError('Reference capture requires complete paged response bodies.')
    rows = []; expected_offset = 0
    for i, page in enumerate(pages):
        if not isinstance(page, dict) or not isinstance(page.get('items'), list):
            raise AdapterError('Malformed reference page items.')
        count = page.get('count'); offset = page.get('offset'); more = page.get('hasMore')
        if (type(count) is not int or count != len(page['items']) or type(offset) is not int
                or offset != expected_offset or type(more) is not bool
                or more != (i < len(pages)-1) or (more and count == 0)):
            raise AdapterError('Incomplete or non-advancing reference pagination.')
        if any(not isinstance(row, dict) for row in page['items']):
            raise AdapterError('Malformed reference response row.')
        rows.extend(page['items']); expected_offset += count
    return rows


def _sequence_reference_key_export(kind, binding, baseline):
    """Read a same-target setup export; a display label is never an FSM key."""
    if not isinstance(binding, dict) or not isinstance(binding.get('path'), str):
        raise AdapterError('A fresh journal setup FSM export is required to preserve the key mapping.')
    path = Path(binding['path'])
    if any(p.is_symlink() for p in [path, *path.parents]) or not path.is_file():
        raise AdapterError('FSM key export must be an explicitly selected regular non-linked file.')
    data = path.read_bytes()
    if binding.get('sha256') != _sha256_bytes(data):
        raise AdapterError('FSM key export hash does not match the approved source binding.')
    source = kind == 'journalSource'
    stem = 'GL_JOURNAL_SOURCE_DEF' if source else 'GL_JOURNAL_CATEGORY_DEF'
    task = 'GL_MANAGE_JOURNAL_SOURCES' if source else 'GL_MANAGE_JOURNAL_CATEGORIES'
    identity = 'JeSourceName' if source else 'JeCategoryName'
    key = 'JeSourceKey' if source else 'JeCategoryKey'
    expected = {stem+'.csv', stem+'_TRANSLATION.csv', 'ASM_SETUP_CSV_METADATA.xml'}
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            infos = z.infolist(); total = 0
            if len(infos) != len(expected) or {i.filename for i in infos} != expected:
                raise AdapterError('Journal key export members do not match the exact source/category task.')
            for info in infos:
                _safe_member_name(info.filename); total += info.file_size
                if (info.is_dir() or info.flag_bits & 1 or info.file_size > MAX_MEMBER_BYTES
                        or total > MAX_TOTAL_BYTES or (info.external_attr >> 16) & 0o170000 == 0o120000
                        or (info.file_size and info.file_size/max(1,info.compress_size)>MAX_COMPRESSION_RATIO)):
                    raise AdapterError('Unsafe or oversized journal key export.')
            members = {i.filename:z.read(i) for i in infos}
        xml = ElementTree.fromstring(members['ASM_SETUP_CSV_METADATA.xml'])
        if (_first_xml_text(xml,'ObjectShortName') != task or _first_xml_text(xml,'ObjectType') != 'TASK'
                or _first_xml_text(xml,'ProcessType') != 'EXPORT'
                or not SUCCESS_STATUS.search(_first_xml_text(xml,'ProcessStatus'))):
            raise AdapterError('Journal key export has the wrong task or is not a completed export.')
        for field in ['ProcessEnv','ProcessRelease']:
            if _first_xml_text(xml,field) != baseline.metadata[field]:
                raise AdapterError('Journal key export environment/release differs from the sequencing baseline.')
        metadata = _metadata_object_contracts(xml)
        if set(metadata) != {stem,stem+'_TRANSLATION'}:
            raise AdapterError('Journal key export business-object metadata is incomplete.')
        headers, rows = _decode_csv(members[stem+'.csv'],stem+'.csv')
        declared = metadata[stem]['types']
        if headers != list(declared) or not {identity,key}.issubset(declared):
            raise AdapterError('Journal key export headers disagree with declared exact metadata.')
        if any(declared[f] != 'string' for f in [identity,key]):
            raise AdapterError('Journal identity/key metadata must remain string typed.')
        # Translation rows are structurally checked but never supply the key bridge.
        child_headers,children=_decode_csv(members[stem+'_TRANSLATION.csv'],stem+'_TRANSLATION.csv')
        child_declared=metadata[stem+'_TRANSLATION']['types']
        link=stem+'.'+identity
        if child_headers != [link,*child_declared]:
            raise AdapterError('Journal translation headers disagree with exact parent-link metadata.')
        ids = [r[identity] for r in rows]; keys = [r[key] for r in rows]
        if (any(not v for v in ids+keys) or len(ids)!=len(set(ids)) or len(keys)!=len(set(keys))):
            raise AdapterError('Journal key export has blank or duplicate internal identities/keys.')
        if any(c.get(link) not in set(ids) or c.get(identity)!=c.get(link) for c in children):
            raise AdapterError('Journal translation refers to a different or absent parent identity.')
        return {r[identity]:r[key] for r in rows}, _sha256_bytes(data)
    except (OSError,zipfile.BadZipFile,ElementTree.ParseError,KeyError,RuntimeError) as exc:
        if isinstance(exc,AdapterError): raise
        raise AdapterError('Cannot validate the selected journal key export.') from exc


def resolve_reference_names(contract, baseline_path, design_path, evidence_path, environment, base_url, locale):
    """Interpret captured core-client responses and emit a canonical FSM design."""
    import copy
    plan = reference_name_plan(contract,baseline_path,design_path,environment,base_url,locale)
    evidence = _read_json(evidence_path)
    if (not isinstance(evidence,dict) or evidence.get('schemaVersion')!='sequence-reference-name-evidence-v1'
            or evidence.get('context')!=plan['context'] or evidence.get('baselineSha256')!=plan['baselineSha256']
            or evidence.get('requestPlanSha256')!=plan['requestPlanSha256']):
        raise AdapterError('Reference evidence does not match the selected environment, locale, baseline and request plan.')
    try:
        captured = datetime.fromisoformat(evidence['capturedAt'].replace('Z','+00:00'))
        if captured.tzinfo is None: raise ValueError()
    except (KeyError,ValueError,AttributeError,TypeError):
        raise AdapterError('Reference evidence requires its actual timezone-aware capture timestamp.')
    captures = evidence.get('responses',{})
    if not isinstance(captures,dict) or set(captures)!={r['kind'] for r in plan['requests']}:
        raise AdapterError('Reference evidence must contain exactly the requested resources.')
    datasets = {r['kind']:_sequence_reference_pages(captures[r['kind']],r['endpoint']) for r in plan['requests']}
    for kind,rows in datasets.items():
        identity=_SEQUENCE_NAME_RESOURCES[kind][2];ids=[r.get(identity) for r in rows]
        if (any(isinstance(v,bool) or not isinstance(v,(str,int)) or not str(v) for v in ids)
                or len({str(v) for v in ids})!=len(ids)):
            raise AdapterError('Reference pages contain missing or duplicate canonical identities.')
    baseline = _read_package(baseline_path,contract);maps = {};source_hashes = {}
    exports=evidence.get('keyExports',{})
    if not isinstance(exports,dict):raise AdapterError('Reference keyExports must be an object.')
    for kind in plan['requiredFsmKeyExports']:
        maps[kind],source_hashes[kind]=_sequence_reference_key_export(kind,exports.get(kind),baseline)
    design = copy.deepcopy(_read_json(design_path));entities = _entity_map(contract);proofs=[]
    operations={op.get('id',f'OP-{n:03d}'):op for n,op in enumerate(design['operations'],1)}
    for need in plan['names']:
        kind=need['kind'];resource,display,identity,key=_SEQUENCE_NAME_RESOURCES[kind]
        matches=[r for r in datasets[kind] if r.get(display)==need['requestedName']]
        if len(matches)!=1:
            raise AdapterError('Reference name has zero or multiple exact matches; use an explicit unique canonical identity.')
        row=matches[0];rest_id=row.get(identity)
        if rest_id is None or isinstance(rest_id,bool) or not isinstance(rest_id,(str,int)) or not str(rest_id):
            raise AdapterError('Matched reference lacks its canonical REST identity.')
        if kind=='ledger':
            if row.get('LedgerTypeCode')!='L':raise AdapterError('Selected ledger name identifies a ledger set or has unverified ledger type.')
            value=row['Name']
        elif kind=='legalEntity':
            value=row.get('LegalEntityIdentifier')
            if not isinstance(value,str) or not value:raise AdapterError('Legal entity lacks its FSM LegalEntityIdentifier.')
        else:
            if not isinstance(rest_id,str) or rest_id not in maps[kind]:
                raise AdapterError('REST internal identity has no exact FSM key mapping in the selected journal export.')
            value=maps[kind][rest_id]
        op=operations[need['operationId']];entity=entities[op['entity']];field=need['targetField'];target=op.setdefault('targetKey',{});values=op.setdefault('values',{})
        for existing in [target,values]:
            if field in existing and existing[field]!=value:
                raise AdapterError('Resolved reference conflicts with an explicitly supplied FSM key/value; no retarget or overwrite is allowed.')
        if op.get('action','update')=='update' and field not in entity.get('updateFields',{}):
            wanted=_sequence_target_tuple(entity,target)
            current=[r for r in baseline.rows[entity['name']] if _sequence_row_key(entity,r)==wanted]
            if len(current)!=1 or current[0].get(field)!=value:
                raise AdapterError('Reference name would retarget an existing row; preserve its current FSM identity.')
        elif field in entity['keyFields']:
            target[field]=value
        else:
            values[field]=value
        proofs.append({**need,'restIdentity':rest_id,'resolvedFsmValue':value})
    for op in design['operations']:op.pop('referenceNames',None)
    proof={'context':plan['context'],'capturedAt':evidence['capturedAt'],'baselineSha256':plan['baselineSha256'],
           'requestPlanSha256':plan['requestPlanSha256'],'designSha256':plan['designSha256'],'captureSha256':_sha256_path(evidence_path),
           'keyExportSha256':source_hashes,'mappings':proofs,
           'boundary':'Name identity only. Application eligibility and the final immutable candidate approvals remain independently required.'}
    design.setdefault('warnings',[]).append({'code':'REFERENCE_NAMES_RESOLVED','referenceResolution':proof})
    return {'status':'PASS','design':design,'referenceResolution':proof}


_sequence_reference_base_main = main
def main(argv=None):
    args_list=list(sys.argv[1:] if argv is None else argv)
    if not args_list or args_list[0] not in {'plan-reference-names','resolve-reference-names'}:
        return _sequence_reference_base_main(argv)
    parser=argparse.ArgumentParser(description='Plan governed GET lookups or interpret captured name-resolution evidence; no HTTP/authentication is performed here.')
    parser.add_argument('command',choices=['plan-reference-names','resolve-reference-names'])
    parser.add_argument('--contract',type=Path,default=_default_contract_path())
    parser.add_argument('--baseline',type=Path,required=True);parser.add_argument('--design',type=Path,required=True)
    parser.add_argument('--environment',required=True);parser.add_argument('--base-url',required=True);parser.add_argument('--locale',required=True)
    parser.add_argument('--evidence',type=Path)
    args=parser.parse_args(args_list)
    try:
        contract=_load_contract(args.contract)
        if args.command=='plan-reference-names':result=reference_name_plan(contract,args.baseline,args.design,args.environment,args.base_url,args.locale)
        else:
            if args.evidence is None:raise AdapterError('Captured reference evidence is required; no name or key may be invented.')
            result=resolve_reference_names(contract,args.baseline,args.design,args.evidence,args.environment,args.base_url,args.locale)
        print(json.dumps(result,indent=2,ensure_ascii=False));return 0
    except (AdapterError,OSError) as exc:
        print(json.dumps({'status':'FAIL','errors':[{'code':'REFERENCE_RESOLUTION','message':str(exc)}]}),file=sys.stderr);return 2


if __name__ == "__main__":
    raise SystemExit(main())
