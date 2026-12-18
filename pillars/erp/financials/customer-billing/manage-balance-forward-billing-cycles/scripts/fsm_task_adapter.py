#!/usr/bin/env python3
"""Inspect and compare Balance Forward Billing Cycles setup exports. Output is written to stdout."""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import sys
import zipfile
from collections import defaultdict
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path, PurePosixPath
from typing import Any
from urllib.parse import urlsplit
from xml.etree import ElementTree

MAX_MEMBER_BYTES = 10 * 1024 * 1024


MAX_TOTAL_BYTES = 100 * 1024 * 1024


MAX_COMPRESSION_RATIO = 100


class AdapterError(ValueError):
    """A safe, user-correctable adapter failure."""


def _sha256_bytes(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


def _canonical_bytes(value: Any) -> bytes:
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False
    ).encode("utf-8")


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
                f"{entity['member']} header order differs from the billing-cycle package schema."
            )
        headers[entity["name"]] = actual_headers
        rows[entity["name"]] = actual_rows

    metadata_member = contract["package"]["metadataMember"]
    try:
        root = ElementTree.fromstring(member_bytes[metadata_member])
    except ElementTree.ParseError as exc:
        raise AdapterError(f"Invalid {metadata_member}: {exc}") from exc
    process_rows = root.findall("./MigrationProcessCSVMetadataVORow")
    if root.tag != "MigrationProcessCSVMetadataVO" or len(process_rows) != 1:
        raise AdapterError("Expected exactly one task export process in the XML metadata.")
    process = process_rows[0]
    metadata = {}
    for name in ("ProcessName", "ProcessStatus", "ProcessType", "ObjectType", "ProcessEnv",
                 "ProcessRelease", "ESSRequestId", "ObjectShortName"):
        fields = process.findall(name)
        if len(fields) != 1 or not (fields[0].text or "").strip():
            raise AdapterError(f"Expected one nonblank {name} in the task export metadata.")
        metadata[name] = fields[0].text.strip()
    if metadata["ObjectType"] != "TASK" or metadata["ProcessType"] != "EXPORT":
        raise AdapterError("The billing-cycle reader requires an exported setup task.")
    if metadata["ObjectShortName"] != contract["package"]["objectShortName"]:
        raise AdapterError(
            "Package ObjectShortName does not match the adapter task identity: "
            f"{metadata['ObjectShortName']!r}."
        )
    if metadata["ProcessStatus"].upper() not in {"COMPLETED", "SUCCESS", "SUCCEEDED"}:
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
                f"expected {expected_node_sequence!r} from the billing-cycle package schema."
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


def _bool_arg(value: str) -> bool:
    lowered = value.lower()
    if lowered == "true":
        return True
    if lowered == "false":
        return False
    raise argparse.ArgumentTypeError("Expected true or false.")


CONTRACT = {'task': {'name': 'Manage Balance Forward Billing Cycles',
          'code': 'AR_MANAGE_BALANCE_FORWARD_BILLING_CYCLES'},
 'package': {'metadataMember': 'ASM_SETUP_CSV_METADATA.xml',
             'objectShortName': 'AR_MANAGE_BALANCE_FORWARD_BILLING_CYCLES',
             'evidenceRelease': '11.13.27.01.0',
             'schemaFingerprint': 'cfc6bb02d915380219d317a4fd276dc5333d20b70ab156f296599f231b873776',
             'nodeSequencePolicy': {'mode': 'export-local',
                                    'sourceEvidence': ['BalanceForwardBillServiceAMImpl.importData wraps '
                                                       'header/date/translation in AR_BILL_CYCLE.xml; actual '
                                                       'header and child node sequences can vary among '
                                                       'exact-task exports.'],
                                    'xmlFileByEntity': {'AR_BALANCE_FORWARD_BILL_CYCLE': 'AR_BILL_CYCLE.xml',
                                                        'AR_BALANCE_FORWARD_BILL_CYCLE_DATE': 'AR_BILL_CYCLE.xml',
                                                        'AR_BALANCE_FORWARD_BILL_CYCLE_TRANSLATION': 'AR_BILL_CYCLE.xml'}},
             'entities': [{'member': 'AR_BALANCE_FORWARD_BILL_CYCLE.csv',
                           'name': 'AR_BALANCE_FORWARD_BILL_CYCLE',
                           'nodeSequence': '1',
                           'nodePath': '/ConsolidatedBillCycleVO/ConsolidatedBillCycleVORow',
                           'headers': ['CycleName',
                                       'Description',
                                       'BillCycleType',
                                       'CycleFrequency',
                                       'StartDate',
                                       'LastDay',
                                       'Day1',
                                       'Day2',
                                       'Day3',
                                       'Day4',
                                       'Day5',
                                       'Day6',
                                       'Day7',
                                       'Day8',
                                       'Day9',
                                       'Day10',
                                       'Day11',
                                       'Day12',
                                       'Day13',
                                       'Day14',
                                       'Day15',
                                       'Day16',
                                       'Day17',
                                       'Day18',
                                       'Day19',
                                       'Day20',
                                       'Day21',
                                       'Day22',
                                       'Day23',
                                       'Day24',
                                       'Day25',
                                       'Day26',
                                       'Day27',
                                       'Day28',
                                       'Day29',
                                       'Day30',
                                       'Day31',
                                       'DayMonday',
                                       'DayTuesday',
                                       'DayWednesday',
                                       'DayThursday',
                                       'DayFriday',
                                       'DaySaturday',
                                       'DaySunday',
                                       'SkipWeekends',
                                       'SkipHolidays',
                                       'RepeatDaily',
                                       'RepeatWeekly',
                                       'RepeatMonthly',
                                       'DayType',
                                       'CreatedBy',
                                       'CreationDate',
                                       'LastUpdateLogin',
                                       'LastUpdateDate',
                                       'LastUpdatedBy'],
                           'types': {'CycleName': 'string',
                                     'Description': 'string',
                                     'BillCycleType': 'string',
                                     'CycleFrequency': 'string',
                                     'StartDate': 'date',
                                     'LastDay': 'string',
                                     'Day1': 'string',
                                     'Day2': 'string',
                                     'Day3': 'string',
                                     'Day4': 'string',
                                     'Day5': 'string',
                                     'Day6': 'string',
                                     'Day7': 'string',
                                     'Day8': 'string',
                                     'Day9': 'string',
                                     'Day10': 'string',
                                     'Day11': 'string',
                                     'Day12': 'string',
                                     'Day13': 'string',
                                     'Day14': 'string',
                                     'Day15': 'string',
                                     'Day16': 'string',
                                     'Day17': 'string',
                                     'Day18': 'string',
                                     'Day19': 'string',
                                     'Day20': 'string',
                                     'Day21': 'string',
                                     'Day22': 'string',
                                     'Day23': 'string',
                                     'Day24': 'string',
                                     'Day25': 'string',
                                     'Day26': 'string',
                                     'Day27': 'string',
                                     'Day28': 'string',
                                     'Day29': 'string',
                                     'Day30': 'string',
                                     'Day31': 'string',
                                     'DayMonday': 'string',
                                     'DayTuesday': 'string',
                                     'DayWednesday': 'string',
                                     'DayThursday': 'string',
                                     'DayFriday': 'string',
                                     'DaySaturday': 'string',
                                     'DaySunday': 'string',
                                     'SkipWeekends': 'string',
                                     'SkipHolidays': 'string',
                                     'RepeatDaily': 'long',
                                     'RepeatWeekly': 'long',
                                     'RepeatMonthly': 'long',
                                     'DayType': 'string',
                                     'CreatedBy': 'string',
                                     'CreationDate': 'dateTime',
                                     'LastUpdateLogin': 'string',
                                     'LastUpdateDate': 'dateTime',
                                     'LastUpdatedBy': 'string'},
                           'keyFields': ['CycleName'],
                           'auditFields': ['CreatedBy',
                                           'CreationDate',
                                           'LastUpdateLogin',
                                           'LastUpdateDate',
                                           'LastUpdatedBy']},
                          {'member': 'AR_BALANCE_FORWARD_BILL_CYCLE_DATE.csv',
                           'name': 'AR_BALANCE_FORWARD_BILL_CYCLE_DATE',
                           'nodeSequence': '3',
                           'nodePath': '/ConsolidatedBillCycleVO/ConsolidatedBillCycleVORow/ConsolidatedBillCycleDate/ConsolidatedBillCycleDateVORow',
                           'headers': ['AR_BALANCE_FORWARD_BILL_CYCLE.CycleName',
                                       'BillableDate',
                                       'CreatedBy',
                                       'CreationDate',
                                       'LastUpdateLogin',
                                       'LastUpdateDate',
                                       'LastUpdatedBy'],
                           'types': {'AR_BALANCE_FORWARD_BILL_CYCLE.CycleName': '',
                                     'BillableDate': 'date',
                                     'CreatedBy': 'string',
                                     'CreationDate': 'dateTime',
                                     'LastUpdateLogin': 'string',
                                     'LastUpdateDate': 'dateTime',
                                     'LastUpdatedBy': 'string'},
                           'keyFields': ['AR_BALANCE_FORWARD_BILL_CYCLE.CycleName', 'BillableDate'],
                           'auditFields': ['CreatedBy',
                                           'CreationDate',
                                           'LastUpdateLogin',
                                           'LastUpdateDate',
                                           'LastUpdatedBy']},
                          {'member': 'AR_BALANCE_FORWARD_BILL_CYCLE_TRANSLATION.csv',
                           'name': 'AR_BALANCE_FORWARD_BILL_CYCLE_TRANSLATION',
                           'nodeSequence': '1',
                           'nodePath': '/ConsolidatedBillCycleVO/ConsolidatedBillCycleVORow/ConsolidatedBillCycleTranslation/ConsolidatedBillCycleTranslationVORow',
                           'headers': ['AR_BALANCE_FORWARD_BILL_CYCLE.CycleName',
                                       'CycleName',
                                       'Description',
                                       'Language',
                                       'SourceLang',
                                       'CreationDate',
                                       'CreatedBy',
                                       'LastUpdateLogin',
                                       'LastUpdateDate',
                                       'LastUpdatedBy'],
                           'types': {'AR_BALANCE_FORWARD_BILL_CYCLE.CycleName': '',
                                     'CycleName': 'string',
                                     'Description': 'string',
                                     'Language': 'string',
                                     'SourceLang': 'string',
                                     'CreationDate': 'dateTime',
                                     'CreatedBy': 'string',
                                     'LastUpdateLogin': 'string',
                                     'LastUpdateDate': 'dateTime',
                                     'LastUpdatedBy': 'string'},
                           'keyFields': ['AR_BALANCE_FORWARD_BILL_CYCLE.CycleName', 'Language'],
                           'auditFields': ['CreationDate',
                                           'CreatedBy',
                                           'LastUpdateLogin',
                                           'LastUpdateDate',
                                           'LastUpdatedBy']}]}}


HEADER = "AR_BALANCE_FORWARD_BILL_CYCLE"
DATES = HEADER + "_DATE"
TRANSLATIONS = HEADER + "_TRANSLATION"
TASK_CODE = "AR_MANAGE_BALANCE_FORWARD_BILLING_CYCLES"
WRITE_COMMANDS = ("normalize", "build", "validate", "determinism", "rollback", "reconcile")
WRITE_BOUNDARY = "No import candidate is available. A cycle header update can delete its billable dates."


def _calendar_date(raw: str) -> str | None:
    if not raw:
        return None
    for fmt in ("%Y/%m/%d", "%Y-%m-%d"):
        try:
            value = datetime.strptime(raw, fmt).date()
        except ValueError:
            continue
        if value.strftime(fmt) == raw:
            return value.isoformat()
    raise AdapterError(f"Unrecognized billing calendar date {raw!r}.")


def _repeat(raw: str) -> int | None:
    if not raw:
        return None
    if not re.fullmatch("[0-9]+", raw):
        raise AdapterError(f"Unrecognized repeat interval {raw!r}.")
    return int(raw)


def _flag(raw: str) -> bool | str | None:
    # Preserve previously unseen flags and distinguish an empty setting from No.
    return {"": None, "Y": True, "N": False}.get(raw, raw)


def _checked_package(contract: dict, path: Path, base_url: str):
    origin = urlsplit(base_url)
    if (origin.scheme != "https" or not origin.hostname or origin.username is not None
            or origin.password is not None or origin.query or origin.fragment
            or origin.path not in ("", "/")):
        raise AdapterError("Supply the HTTPS origin for the exported environment.")
    package = _read_package(path, contract)
    pod = package.metadata["ProcessEnv"].casefold()
    hostname = origin.hostname.casefold()
    if pod not in {hostname, hostname.split(".", 1)[0]}:
        raise AdapterError("Source environment differs from the target origin.")
    if package.metadata["ProcessRelease"] != contract["package"]["evidenceRelease"]:
        raise AdapterError("The export release differs from the qualified contract.")
    if _schema_fingerprint(contract, package) != contract["package"]["schemaFingerprint"]:
        raise AdapterError("Export metadata differs from the qualified package schema.")
    if set(package.object_contracts) != {HEADER, DATES, TRANSLATIONS}:
        raise AdapterError("Unexpected object in setup export metadata.")
    indexes = {e["name"]: _row_index(package, e) for e in contract["package"]["entities"]}
    for entity in (DATES, TRANSLATIONS):
        for parent, child in indexes[entity]:
            if (parent,) not in indexes[HEADER]:
                raise AdapterError(f"Orphan {entity} row for cycle {parent!r}.")
            if entity == DATES:
                _calendar_date(child)
    return package, indexes


def _schedules(indexes: dict) -> list[dict]:
    dates = defaultdict(list)
    for parent, value in indexes[DATES]:
        dates[parent].append(_calendar_date(value))
    languages = defaultdict(list)
    for parent, language in indexes[TRANSLATIONS]:
        languages[parent].append(language)
    result = []
    for (name,), row in sorted(indexes[HEADER].items()):
        result.append({
            "cycleName": name, "description": row["Description"], "cycleType": row["BillCycleType"],
            "frequency": row["CycleFrequency"], "startDate": _calendar_date(row["StartDate"]),
            "repeat": {unit: _repeat(row["Repeat" + unit]) for unit in ("Daily", "Weekly", "Monthly")},
            "dayType": row["DayType"],
            "daySettings": {key: _flag(value) for key, value in row.items()
                            if key == "LastDay" or (key.startswith("Day") and key != "DayType")},
            "skipWeekends": _flag(row["SkipWeekends"]), "skipHolidays": _flag(row["SkipHolidays"]),
            "billableDateCount": len(dates[name]), "firstBillableDate": min(dates[name], default=None),
            "lastBillableDate": max(dates[name], default=None), "languages": sorted(languages[name]),
        })
    return result


def normalized_manifest(contract, package_path, environment, base_url, template_only):
    if not environment.strip():
        raise AdapterError("The export receipt's environment profile is required.")
    package, indexes = _checked_package(contract, package_path, base_url)
    populated = [e["member"] for e in contract["package"]["entities"] if indexes[e["name"]]]
    if template_only and populated:
        raise AdapterError("A template-only manifest requires zero data rows.")
    return {
        "taskCode": TASK_CODE, "taskName": contract["task"]["name"], "environment": environment,
        "baseUrl": base_url, "processId": package.metadata["ESSRequestId"], "status": "COMPLETED",
        "release": package.metadata["ProcessRelease"], "templateOnly": template_only,
        "selectedTaskCodes": [TASK_CODE], "definedTaskCodes": [TASK_CODE],
        "schemaFingerprint": _schema_fingerprint(contract, package), "packageSha256": package.archive_sha256,
        "members": package.member_names, "populatedMembers": populated, "unrelatedPopulatedMembers": [],
        "headers": {e["member"]: package.headers[e["name"]] for e in contract["package"]["entities"]},
        "rowCounts": {entity: len(rows) for entity, rows in indexes.items()}, "cycles": _schedules(indexes),
    }


def compare_exports(contract: dict, baseline: Path, current: Path, base_url: str) -> dict:
    before, old = _checked_package(contract, baseline, base_url)
    after, new = _checked_package(contract, current, base_url)
    changes = []
    for entity in contract["package"]["entities"]:
        name = entity["name"]
        left, right = old[name], new[name]
        fields = [field for field in entity["headers"] if field not in entity["auditFields"]]
        for key in sorted(left.keys() | right.keys()):
            if key not in left or key not in right:
                changes.append({"entity": name, "key": list(key), "change": "added" if key in right else "removed"})
            else:
                diffs = {f: {"before": left[key][f], "after": right[key][f]} for f in fields if left[key][f] != right[key][f]}
                if diffs:
                    changes.append({"entity": name, "key": list(key), "change": "modified", "fields": diffs})
    return {"taskCode": TASK_CODE, "status": "COMPLETED", "beforeSha256": before.archive_sha256,
            "afterSha256": after.archive_sha256, "changedRecords": len(changes), "changes": changes}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    manifest = sub.add_parser("manifest", help="Inspect a task export and report its schedules.")
    manifest.add_argument("--package", type=Path, required=True)
    manifest.add_argument("--environment", required=True)
    manifest.add_argument("--template-only", type=_bool_arg, required=True)
    compare = sub.add_parser("compare", help="Compare all business fields across two complete exports.")
    compare.add_argument("--baseline", type=Path, required=True)
    compare.add_argument("--current", type=Path, required=True)
    for reader in (manifest, compare):
        reader.add_argument("--base-url", required=True)
    for name in WRITE_COMMANDS:
        sub.add_parser(name, help=WRITE_BOUNDARY)
    args, extra = parser.parse_known_args(argv)
    try:
        if args.command in WRITE_COMMANDS:
            raise AdapterError(WRITE_BOUNDARY)
        if extra:
            parser.error("unrecognized arguments: " + " ".join(extra))
        c = CONTRACT
        if args.command == "manifest":
            result = normalized_manifest(c, args.package, args.environment, args.base_url, args.template_only)
        else:
            result = compare_exports(c, args.baseline, args.current, args.base_url)
        print(json.dumps(result, indent=2, ensure_ascii=False))
        return 0
    except (AdapterError, OSError, ValueError) as exc:
        print(json.dumps({"status": "FAIL", "errors": [str(exc)]}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
