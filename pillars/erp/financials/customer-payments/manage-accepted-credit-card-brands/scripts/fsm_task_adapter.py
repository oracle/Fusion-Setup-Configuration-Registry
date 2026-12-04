#!/usr/bin/env python3
"""Accepted Credit Card Brands: fixed-task offline preparation and verification.

Only the IBY brand/translation schema and preserved issuer ranges are supported.
The descriptor documents these source-backed contracts; it cannot configure a
different task, new entities, operation ownership, types or extension policies.
The existing CLI is retained for callers. No authentication or live import.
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
from datetime import datetime
from pathlib import Path, PurePosixPath
from typing import Any
from xml.etree import ElementTree


SCHEMA_VERSION = "fscr-fsm-task-adapter-v1"
MAX_MEMBER_BYTES = 10 * 1024 * 1024
MAX_TOTAL_BYTES = 100 * 1024 * 1024
MAX_COMPRESSION_RATIO = 100
SUCCESS_STATUS = re.compile(r"COMPLETE|SUCCESS|SUCCEED", re.IGNORECASE)
_HAS_DIR_FD = os.open in os.supports_dir_fd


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


@contextmanager
def _windows_output_parent(path: Path):
    """Pin each ordinary directory against rename/delete until output closes."""
    import ctypes
    from ctypes import wintypes

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    create = kernel.CreateFileW
    create.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                       ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD, wintypes.HANDLE]
    create.restype = wintypes.HANDLE
    info = kernel.GetFileInformationByHandleEx
    info.argtypes = [wintypes.HANDLE, ctypes.c_int, ctypes.c_void_p, wintypes.DWORD]
    info.restype = wintypes.BOOL
    close = kernel.CloseHandle
    close.argtypes = [wintypes.HANDLE]
    close.restype = wintypes.BOOL

    class AttributeTag(ctypes.Structure):
        _fields_ = [("attributes", wintypes.DWORD), ("tag", wintypes.DWORD)]

    # Extended/device/UNC namespaces have different traversal contracts. Fail
    # closed rather than accidentally interpreting a device name as a file.
    if not re.match(r"^[A-Za-z]:\\", str(path)) or ":" in str(path)[2:]:
        raise AdapterError("Windows outputs require an ordinary local-drive path.")
    handles = []
    current = Path(path.anchor)
    try:
        for part in (None, *path.parts[1:-1]):
            if part is not None:
                current /= part
            if str(current).rstrip(" .") != str(current):
                raise AdapterError("Ambiguous Windows output directory name.")
            # OPEN_REPARSE_POINT inspects the link itself. Omitting SHARE_DELETE
            # prevents this directory from being renamed/replaced while held.
            handle = create(str(current), 0x81, 0x3, None, 3,
                            0x02000000 | 0x00200000, None)
            if handle == ctypes.c_void_p(-1).value:
                error = ctypes.get_last_error()
                if error not in (2, 3) or part is None:
                    raise ctypes.WinError(error)
                try:
                    os.mkdir(current)
                except FileExistsError:
                    pass
                handle = create(str(current), 0x81, 0x3, None, 3,
                                0x02000000 | 0x00200000, None)
                if handle == ctypes.c_void_p(-1).value:
                    raise ctypes.WinError(ctypes.get_last_error())
            handles.append(handle)
            attributes = AttributeTag()
            if not info(handle, 9, ctypes.byref(attributes), ctypes.sizeof(attributes)):
                raise ctypes.WinError(ctypes.get_last_error())
            if attributes.attributes & 0x400 or not attributes.attributes & 0x10:
                raise AdapterError("Output directory is a reparse point or not a directory.")
        yield (create, close)
    finally:
        for handle in reversed(handles):
            close(handle)


@contextmanager
def _output_parent(path: Path):
    if os.name == "nt":
        with _windows_output_parent(path) as parent:
            yield parent
        return
    if (os.name != "posix" or not hasattr(os, "O_NOFOLLOW")
            or not hasattr(os, "O_DIRECTORY") or not _HAS_DIR_FD):
        raise AdapterError("Platform cannot securely create task output files.")
    handles = []
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    try:
        handles.append(os.open(path.anchor, flags))
        for part in path.parts[1:-1]:
            try:
                os.mkdir(part, 0o700, dir_fd=handles[-1])
            except FileExistsError:
                pass
            handles.append(os.open(part, flags, dir_fd=handles[-1]))
        yield handles[-1]
    finally:
        for handle in reversed(handles):
            os.close(handle)


def _windows_new_output_fd(path: Path, create, close) -> int:
    """Create the final file without traversing a Windows reparse point."""
    import ctypes
    import msvcrt

    generic_write = 0x40000000
    create_new = 1
    open_reparse_point = 0x00200000
    # CREATE_NEW refuses an existing object; OPEN_REPARSE_POINT makes that
    # decision at the named leaf even when its link target does not exist.
    handle = create(str(path), generic_write, 0, None, create_new, open_reparse_point, None)
    if handle == ctypes.c_void_p(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        return msvcrt.open_osfhandle(handle, os.O_BINARY | os.O_NOINHERIT)
    except OSError:
        close(handle)
        raise


def _write_new_bytes(path: Path, content: bytes) -> None:
    # Do not resolve links: traversal below must inspect the original components.
    destination = Path(os.path.abspath(path))
    if os.name == "nt":
        name = destination.name
        reserved = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)),
                    *(f"LPT{i}" for i in range(1, 10))}
        if name.rstrip(" .") != name or name.split(".")[0].upper() in reserved:
            raise AdapterError("Ambiguous or reserved Windows output filename.")
    try:
        with _output_parent(destination) as parent:
            if os.name == "nt":
                create, close = parent
                descriptor = _windows_new_output_fd(destination, create, close)
            else:
                flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
                descriptor = os.open(destination.name, flags, 0o600, dir_fd=parent)
            with os.fdopen(descriptor, "wb") as output:
                output.write(content)
    except OSError as exc:
        raise AdapterError(f"Cannot exclusively create output {path}: {exc}") from exc


def _write_json(path: Path, value: Any) -> None:
    _write_new_bytes(path, (json.dumps(value, indent=2, sort_keys=True,
                                     ensure_ascii=False) + "\n").encode("utf-8"))


# This is a closed IBY task model, not a descriptor execution engine.
# Changes to source-backed behavior require code review and task regressions.
TASK_CODE = "IBY_MANAGE_ACCEPTED_CREDIT_CARD_BRANDS"
TASK_NAME = "Manage Accepted Credit Card Brands"
_CARD_ENTITIES = [{'name': 'IBY_CREDIT_CARD_BRAND',
  'member': 'IBY_CREDIT_CARD_BRAND.csv',
  'nodePath': '/CreditCardBrandVO/CreditCardBrandVORow',
  'nodeSequence': '2',
  'headers': ['CardIssuerCode',
              'AuthorizationValidityPeriod',
              'CardIssuerName',
              'CreatedBy',
              'CreationDate',
              'LastUpdatedBy',
              'LastUpdateLogin',
              'LastUpdateDate',
              'CardIssuerAcceptedFlag',
              'DigitCheckFlag',
              'Description',
              'Code'],
  'types': {'CardIssuerCode': 'string',
            'AuthorizationValidityPeriod': 'long',
            'CardIssuerName': 'string',
            'CreatedBy': 'string',
            'CreationDate': 'dateTime',
            'LastUpdatedBy': 'string',
            'LastUpdateLogin': 'string',
            'LastUpdateDate': 'dateTime',
            'CardIssuerAcceptedFlag': 'string',
            'DigitCheckFlag': 'string',
            'Description': 'string',
            'Code': 'string'},
  'keyFields': ['CardIssuerCode'],
  'auditFields': ['CreatedBy',
                  'CreationDate',
                  'LastUpdatedBy',
                  'LastUpdateLogin',
                  'LastUpdateDate'],
  'requiredFields': ['CardIssuerCode',
                     'CardIssuerAcceptedFlag',
                     'DigitCheckFlag',
                     'CardIssuerName'],
  'createDefaults': {'DigitCheckFlag': {'value': 'Y', 'sourceIds': ['SRC-EO-BRAND']}},
  'nonPersistedFields': {'Code': {'classification': 'derived-transient',
                                  'appliesTo': ['create'],
                                  'persistedExpectation': 'blank-or-omitted'}},
  'valueContracts': {'CardIssuerAcceptedFlag': {'constraintKind': 'seeded-enumeration',
                                                'sourceKind': 'lookup_type',
                                                'allowedValues': [{'code': 'Y',
                                                                   'label': 'Yes',
                                                                   'synonyms': []},
                                                                  {'code': 'N',
                                                                   'label': 'No',
                                                                   'synonyms': []}],
                                                'normalization': 'trim-case-insensitive-label-or-exact-code',
                                                'valuePopulation': 'seeded',
                                                'extensible': False,
                                                'environmentVerificationRequired': True,
                                                'publicPreflightPolicy': 'not_applicable',
                                                'authoritativeFallback': 'none'}},
  'operationOwnership': {'create': {'implementorTarget': True,
                                    'roles': ['implementor-target', 'reconciliation-target']},
                         'update': {'implementorTarget': True,
                                    'roles': ['implementor-target', 'reconciliation-target']}},
  'conditionallyBlockedFields': [],
  'createFields': {'CardIssuerCode': {},
                   'CardIssuerAcceptedFlag': {},
                   'AuthorizationValidityPeriod': {},
                   'DigitCheckFlag': {},
                   'CardIssuerName': {},
                   'Description': {},
                   'Code': {}},
  'updateFields': {'CardIssuerAcceptedFlag': {},
                   'AuthorizationValidityPeriod': {},
                   'DigitCheckFlag': {},
                   'CardIssuerName': {},
                   'Description': {},
                   'Code': {}},
  'fieldConstraints': {},
  'unresolvedUpdateFields': {}},
 {'name': 'IBY_CREDIT_CARD_BRAND_TRANSLATION',
  'member': 'IBY_CREDIT_CARD_BRAND_TRANSLATION.csv',
  'nodePath': '/CreditCardBrandVO/CreditCardBrandVORow/CreditCardBrandTranslation/CreditCardBrandTranslationVORow',
  'nodeSequence': '2',
  'headers': ['IBY_CREDIT_CARD_BRAND.CardIssuerCode',
              'IBY_CREDIT_CARD_BRAND.AuthorizationValidityPeriod',
              'IBY_CREDIT_CARD_BRAND.CardIssuerName',
              'CardIssuerCode',
              'CardIssuerName',
              'Description',
              'CreatedBy',
              'CreationDate',
              'LastUpdatedBy',
              'LastUpdateDate',
              'LastUpdateLogin',
              'Language',
              'SourceLang'],
  'types': {'IBY_CREDIT_CARD_BRAND.CardIssuerCode': '',
            'IBY_CREDIT_CARD_BRAND.AuthorizationValidityPeriod': '',
            'IBY_CREDIT_CARD_BRAND.CardIssuerName': '',
            'CardIssuerCode': 'string',
            'CardIssuerName': 'string',
            'Description': 'string',
            'CreatedBy': 'string',
            'CreationDate': 'dateTime',
            'LastUpdatedBy': 'string',
            'LastUpdateDate': 'dateTime',
            'LastUpdateLogin': 'string',
            'Language': 'string',
            'SourceLang': 'string'},
  'keyFields': ['CardIssuerCode', 'Language'],
  'auditFields': ['CreatedBy',
                  'CreationDate',
                  'LastUpdatedBy',
                  'LastUpdateDate',
                  'LastUpdateLogin'],
  'requiredFields': ['CardIssuerCode', 'Language', 'CardIssuerName', 'SourceLang'],
  'createDefaults': {},
  'nonPersistedFields': {},
  'valueContracts': {},
  'operationOwnership': {'create': {'implementorTarget': True,
                                    'roles': ['implementor-target', 'reconciliation-target']},
                         'update': {'implementorTarget': True,
                                    'roles': ['implementor-target', 'reconciliation-target']}},
  'conditionallyBlockedFields': [],
  'createFields': {'CardIssuerCode': {},
                   'CardIssuerName': {},
                   'Description': {},
                   'Language': {},
                   'SourceLang': {}},
  'updateFields': {'CardIssuerName': {}, 'Description': {}, 'SourceLang': {}},
  'fieldConstraints': {},
  'unresolvedUpdateFields': {}},
 {'name': 'ORA_IBY_CREDIT_CARD__ISSUER_RANGE',
  'member': 'ORA_IBY_CREDIT_CARD__ISSUER_RANGE.csv',
  'nodePath': '/CreditCardIssuerRangeVO/CreditCardIssuerRangeVORow',
  'nodeSequence': '1',
  'headers': ['CardIssuerCode',
              'CardNumberPrefix',
              'CardNumberLength',
              'CreatedBy',
              'CreationDate',
              'LastUpdatedBy',
              'LastUpdateDate',
              'LastUpdateLogin'],
  'types': {'CardIssuerCode': 'string',
            'CardNumberPrefix': 'string',
            'CardNumberLength': 'long',
            'CreatedBy': 'string',
            'CreationDate': 'dateTime',
            'LastUpdatedBy': 'string',
            'LastUpdateDate': 'dateTime',
            'LastUpdateLogin': 'string'},
  'keyFields': ['CardIssuerCode', 'CardNumberLength', 'CardNumberPrefix'],
  'auditFields': ['CreatedBy',
                  'CreationDate',
                  'LastUpdatedBy',
                  'LastUpdateDate',
                  'LastUpdateLogin'],
  'requiredFields': ['CardIssuerCode', 'CardNumberLength', 'CardNumberPrefix'],
  'createDefaults': {},
  'nonPersistedFields': {},
  'valueContracts': {},
  'operationOwnership': {'create': {'implementorTarget': False,
                                    'roles': ['package-dependency', 'reconciliation-target']},
                         'update': {'implementorTarget': False,
                                    'roles': ['package-dependency', 'reconciliation-target']}},
  'conditionallyBlockedFields': [{'field': 'CardIssuerCode',
                                  'status': 'partial',
                                  'resolver': 'RES-PARENT'}],
  'createFields': {},
  'updateFields': {},
  'fieldConstraints': {},
  'unresolvedUpdateFields': {}}]

def _without_evidence(value):
    if isinstance(value, dict):
        return {k: _without_evidence(v) for k, v in value.items()
                if k not in {"sourceIds", "boundary", "reason"}}
    if isinstance(value, list):
        return [_without_evidence(v) for v in value]
    return value


def _assert_card_contract(contract):
    """Check that descriptive metadata still agrees with this compiled task."""
    if not isinstance(contract, dict) or contract.get("schemaVersion") not in {
            SCHEMA_VERSION, "fscr-fsm-task-adapter-v2"}:
        raise AdapterError("Unsupported Card Brands descriptor schema.")
    task = contract.get("task", {})
    package = contract.get("package", {})
    if (task.get("code") != TASK_CODE or task.get("name") != TASK_NAME
            or package.get("objectShortName") != TASK_CODE
            or package.get("metadataMember") != "ASM_SETUP_CSV_METADATA.xml"):
        raise AdapterError("This preparation helper supports Accepted Credit Card Brands only.")
    entities = package.get("entities")
    if not isinstance(entities, list) or len(entities) != 3:
        raise AdapterError("Card Brands requires its exact brand, translation and issuer-range model.")
    for actual, expected in zip(entities, _CARD_ENTITIES):
        if not isinstance(actual, dict):
            raise AdapterError("Malformed Card Brands entity description.")
        for key, value in expected.items():
            observed = actual.get(key, {} if isinstance(value, dict) else [])
            if key in {"createFields", "updateFields"}:
                if not isinstance(observed, dict) or set(observed) != set(value):
                    raise AdapterError("Card Brands writable-field description differs from the implementation.")
            elif _without_evidence(observed) != _without_evidence(value):
                raise AdapterError("Card Brands field/package description differs from the implementation: " + key)
        if actual.get("derivedDateAliases") or actual.get("nullableKeyFields"):
            raise AdapterError("Card Brands does not implement date-alias or nullable-key extensions.")
    if contract.get("normalization", {}).get("supportedOperations") != ["create", "update"]:
        raise AdapterError("Card Brands supports only its evidenced create/update operations.")
    policy = package.get("nodeSequencePolicy")
    if policy is not None and (
            not isinstance(policy, dict) or policy.get("mode") != "export-local"
            or policy.get("xmlFileByEntity") != {
                "IBY_CREDIT_CARD_BRAND": "IBY_CREDIT_CARD.xml",
                "IBY_CREDIT_CARD_BRAND_TRANSLATION": "IBY_CREDIT_CARD.xml",
                "ORA_IBY_CREDIT_CARD__ISSUER_RANGE": "IBY_CREDIT_CARD_ISSUER_RANGE.xml"}):
        raise AdapterError("Card Brands XML-file grouping differs from its source-backed task mapping.")


def _default_contract_path() -> Path:
    return Path(__file__).resolve().parents[1] / "e2e-adapter.json"


def _load_contract(path: Path) -> dict[str, Any]:
    contract = _read_json(path)
    _assert_card_contract(contract)
    return contract


def _entity_map(contract):
    _assert_card_contract(contract)
    # A caller-supplied descriptor cannot install another package or new rules.
    from copy import deepcopy
    return {entity["name"]: deepcopy(entity) for entity in _CARD_ENTITIES}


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
    names = {entity["name"] for entity in list(_entity_map(contract).values())}
    if (policy["mode"] != "export-local"
            or not isinstance(evidence, list) or not evidence
            or any(not isinstance(item, str) or not item.strip() for item in evidence)
            or not isinstance(groups, dict) or set(groups) != names
            or any(not isinstance(value, str) or not value.strip() for value in groups.values())):
        raise AdapterError("Export-local sequencing requires source evidence and exact XML-file mapping for every entity.")
    return groups


def _read_package(path: Path, contract: dict[str, Any]) -> PackageData:
    _assert_card_contract(contract)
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
        entity["member"] for entity in list(_entity_map(contract).values())
    ]
    if sorted(names) != sorted(expected):
        raise AdapterError(
            f"{path.name} members differ from the exact task contract; "
            f"expected {sorted(expected)}, found {sorted(names)}."
        )

    headers: dict[str, list[str]] = {}
    rows: dict[str, list[dict[str, str]]] = {}
    for entity in list(_entity_map(contract).values()):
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
    for entity in list(_entity_map(contract).values()):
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
                list(_entity_map(contract).values()), key=lambda item: item["member"]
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
    if any(template.rows[entity["name"]] for entity in list(_entity_map(contract).values())):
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


def _row_key(entity, row):
    name = entity["name"]
    if name == "IBY_CREDIT_CARD_BRAND":
        return (row.get("CardIssuerCode", ""),)
    if name == "IBY_CREDIT_CARD_BRAND_TRANSLATION":
        return (row.get("CardIssuerCode", ""), row.get("Language", ""))
    if name == "ORA_IBY_CREDIT_CARD__ISSUER_RANGE":
        return (row.get("CardIssuerCode", ""), row.get("CardNumberLength", ""),
                row.get("CardNumberPrefix", ""))
    raise AdapterError("Not a Card Brands business object.")


def _target_tuple(entity, target):
    return _row_key(entity, {key: str(value) for key, value in target.items()})


def _validate_field_value(entity, field, value, operation_id):
    specification = next((e for e in _CARD_ENTITIES if e["name"] == entity.get("name")), None)
    if specification is None or field not in specification["headers"]:
        raise AdapterError("Unknown Card Brands field: " + field)
    expected = specification["types"].get(field) or "string"
    if expected == "long":
        valid = (isinstance(value, int) and not isinstance(value, bool)) or (
            isinstance(value, str) and re.fullmatch(r"[+-]?\d+", value.strip()) is not None)
    elif expected == "dateTime":
        valid = False
        if isinstance(value, str) and value.strip():
            try:
                datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
                valid = True
            except ValueError:
                pass
    else:
        valid = isinstance(value, str)
    if not valid:
        raise AdapterError(f"Operation {operation_id} field {entity['name']}.{field} expects a source-compatible {expected} value.")
    if entity["name"] == "IBY_CREDIT_CARD_BRAND" and field == "CardIssuerAcceptedFlag" and value not in {"Y", "N"}:
        raise AdapterError("unsupported business value; choose one of: Yes, No.")


def _normalize_field_value(entity, field, value, operation_id):
    if entity["name"] != "IBY_CREDIT_CARD_BRAND" or field != "CardIssuerAcceptedFlag" or not isinstance(value, str):
        return value
    accepted = {"y": "Y", "yes": "Y", "n": "N", "no": "N"}.get(value.strip().casefold())
    if accepted is None:
        raise AdapterError("unsupported business value; choose one of: Yes, No.")
    return accepted


def _row_index(
    package: PackageData, entity: dict[str, Any]
) -> dict[tuple[str, ...], dict[str, str]]:
    if not entity["keyFields"]:
        raise AdapterError(f"Entity {entity['name']} has no source-backed key.")
    nullable = set()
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


def _normalized_blueprint(contract, design):
    if not isinstance(design, dict) or not isinstance(design.get("operations"), list) or not design["operations"]:
        raise AdapterError("Design must contain at least one operation.")
    entities = _entity_map(contract)
    if not isinstance(design.get("evidenceUnresolvedUpdateOverrides", []), list) or design.get("evidenceUnresolvedUpdateOverrides"):
        raise AdapterError("Card Brands has no evidence-unresolved writable fields to override.")
    operations = []
    defaults = list(design.get("explicitDefaults", []))
    for index, raw in enumerate(design["operations"], 1):
        if not isinstance(raw, dict):
            raise AdapterError("Card Brands operation must be an object.")
        operation = dict(raw)
        operation.setdefault("id", f"OP-{index:03d}")
        operation.setdefault("action", "update")
        operation.setdefault("preserveOtherValues", True)
        operation.setdefault("preserveUnspecifiedRows", True)
        entity = entities.get(operation.get("entity"))
        if entity is None:
            raise AdapterError("Unknown Card Brands operation entity.")
        operation["targetKey"] = dict(operation.get("targetKey") or {})
        operation["values"] = {field: _normalize_field_value(entity, field, value, operation["id"])
                               for field, value in dict(operation.get("values") or {}).items()}
        if (entity["name"] == "IBY_CREDIT_CARD_BRAND" and operation["action"] == "create"
                and "DigitCheckFlag" not in operation["values"]):
            operation["values"]["DigitCheckFlag"] = "Y"
            defaults.append({"operationId": operation["id"], "entity": entity["name"],
                             "field": "DigitCheckFlag", "value": "Y", "sourceIds": ["SRC-EO-BRAND"]})
        operations.append(operation)
    return {"task": {"name": TASK_NAME, "code": TASK_CODE}, "operations": operations,
            "resolvedScope": design.get("resolvedScope", {}), "explicitDefaults": defaults,
            "preservedValues": design.get("preservedValues", []),
            "prerequisites": design.get("prerequisites", []),
            "warnings": list(design.get("warnings", [])), "evidenceUnresolvedUpdateOverrides": []}


def _validate_blueprint(contract, blueprint, baseline=None):
    entities = _entity_map(contract)
    if blueprint.get("task") != {"name": TASK_NAME, "code": TASK_CODE}:
        raise AdapterError("Blueprint task identity differs from Card Brands.")
    operations = blueprint.get("operations")
    if not isinstance(operations, list) or not operations:
        raise AdapterError("Blueprint must contain at least one operation.")
    if not isinstance(blueprint.get("evidenceUnresolvedUpdateOverrides", []), list) or blueprint.get("evidenceUnresolvedUpdateOverrides"):
        raise AdapterError("Card Brands has no evidence-unresolved writable fields to override.")
    seen_ids, seen_targets = set(), set()
    for operation in operations:
        if not isinstance(operation, dict):
            raise AdapterError("Operation must be an object.")
        operation_id = operation.get("id")
        if not isinstance(operation_id, str) or not operation_id or operation_id in seen_ids:
            raise AdapterError("Operation requires a unique stable id.")
        seen_ids.add(operation_id)
        action, name = operation.get("action"), operation.get("entity")
        if action not in {"create", "update"}:
            raise AdapterError("Unsupported Card Brands action.")
        if name not in {"IBY_CREDIT_CARD_BRAND", "IBY_CREDIT_CARD_BRAND_TRANSLATION"}:
            raise AdapterError("Entity is a package dependency, not an implementor target.")
        entity = entities[name]
        target, values = operation.get("targetKey"), operation.get("values")
        if not isinstance(target, dict) or set(target) != set(entity["keyFields"]):
            raise AdapterError("targetKey must contain exactly the Card Brands immutable key fields.")
        for field, value in target.items():
            _validate_field_value(entity, field, value, operation_id)
        key = _target_tuple(entity, target)
        if any(value == "" for value in key):
            raise AdapterError("Operation has a blank target key.")
        if (name, key) in seen_targets:
            raise AdapterError("More than one operation targets the same Card Brands row.")
        seen_targets.add((name, key))
        if not isinstance(values, dict) or not values:
            raise AdapterError("Operation must supply values.")
        if set(values) & (set(entity["keyFields"]) | set(entity["auditFields"])):
            raise AdapterError("Operation cannot change key/audit fields.")
        allowed = set(entity["createFields"] if action == "create" else entity["updateFields"])
        if set(values) - allowed:
            raise AdapterError("Operation has no source-backed " + action + " contract for fields: " + str(sorted(set(values) - allowed)))
        for field, value in values.items():
            _validate_field_value(entity, field, value, operation_id)
        if baseline is not None:
            present = key in _row_index(baseline, entity)
            if action == "update" and not present:
                raise AdapterError("Update target does not exist exactly once in the fresh current export.")
            if action == "create" and present:
                raise AdapterError("Create target already exists in the fresh current export.")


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
                        if non_persisted
                        else "value"
                    ),
                    "requirement": (
                        f"Serialize {operation['entity']}.{field}={value} as derived create context; "
                        "the fresh export may leave it blank"
                        if non_persisted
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
        entity["member"]: entity for entity in list(_entity_map(contract).values())
    }
    metadata_member = contract["package"]["metadataMember"]
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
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
    _write_new_bytes(output_path, buffer.getvalue())


def _semantic_issues(
    contract: dict[str, Any],
    candidate: PackageData,
    baseline: PackageData,
    blueprint: dict[str, Any],
    requirements: list[dict[str, Any]],
) -> list[dict[str, str]]:
    # Exact task-owned construction includes dependency/preservation rows without
    # inventing approved business operations for those rows.
    expected = _candidate_rows(contract, baseline, blueprint)
    issues = _independent_row_issues(contract, candidate, baseline, blueprint)
    for entity in list(_entity_map(contract).values()):
        name = entity["name"]
        actual = _row_index(candidate, entity)
        wanted = {_row_key(entity, row): row for row in expected[name]}
        for key in sorted(set(actual) | set(wanted)):
            if actual.get(key) != wanted.get(key):
                issues.append({"code": "CONSTRUCTION_MISMATCH",
                               "message": f"{name} {key!r} differs from the exact approved construction."})
    if {item["id"] for item in requirements} != {item["id"] for item in _requirements(contract, blueprint)}:
        issues.append({"code": "REQUIREMENT_COVERAGE", "message": "Requirement IDs do not cover the normalized blueprint."})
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
            for entity in list(_entity_map(contract).values())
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


def _requested_value_equivalence(entity, field, requested, candidate, persisted):
    # This task has no editable date-only fields or implicit value equivalences.
    return None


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
            differences = []
            if before is None or candidate_row is None or persisted_row is None:
                differences.append("target row unavailable")
            else:
                for field in entity["headers"]:
                    if not _is_parent_context(current_entity=entity, field=field) and field not in allowed and (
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
                        if not _is_parent_context(current_entity, field) and field not in current_entity["auditFields"] and left[field] != right[field]:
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


def _rollback_field_value(entity, field, raw):
    # Card-brand business fields restore their exact original serialized value.
    return raw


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
            field: (operation["targetKey"]["CardIssuerCode"] if entity["name"] == "IBY_CREDIT_CARD_BRAND" and field == "Code" else _rollback_field_value(entity, field, original_row[field]))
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
        "resolvedScope": {**forward.get("resolvedScope", {}), "explicitTranslationOverride": {"policy":"explicit-child-wins", "evidence":"Restore original values from before-export SHA256 " + before.archive_sha256}},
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
        for entity in list(_entity_map(contract).values())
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
            for entity in list(_entity_map(contract).values())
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
    outputs_validated = False
    try:
        # Preflight every CLI destination together before any output is written.
        # The calling workflow owns selection of the approved project directory.
        output_names = {"output", "blueprint_output", "preview_output",
                        "requirements_output", "report"}
        paths = {name: value for name, value in vars(args).items()
                 if isinstance(value, Path)}
        _validate_new_outputs(
            [value for name, value in paths.items() if name in output_names],
            [value for name, value in paths.items() if name not in output_names],
        )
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
            except AdapterError as report_error:
                failure["errors"].append({"code": "REPORT_NOT_WRITTEN", "message": str(report_error)})
        print(json.dumps(failure, indent=2, sort_keys=True), file=sys.stderr)
        return 2


# Task-owned source-backed context and precision specialization.
_normalize_brand_operation_values = _normalized_blueprint
def _normalized_blueprint(contract, design):
    import copy
    design = copy.deepcopy(design)
    for op in design.get("operations", []):
        if op.get("entity") == "IBY_CREDIT_CARD_BRAND":
            key = op.get("targetKey", {}).get("CardIssuerCode")
            values = op.setdefault("values", {})
            if "Code" in values and values["Code"] != key:
                raise AdapterError("Code must equal immutable CardIssuerCode.")
            values["Code"] = key
    return _normalize_brand_operation_values(contract, design)

_validate_brand_scalar_type = _validate_field_value
def _validate_field_value(entity, field, value, operation_id):
    _validate_brand_scalar_type(entity, field, value, operation_id)
    limits = {"CardIssuerCode":30,"Code":30,"CardIssuerName":100,"Description":240,"Language":4,"SourceLang":4,"CardNumberPrefix":30}
    if isinstance(value, str):
        try:
            units = len(value.encode("utf-16-le")) // 2
        except UnicodeEncodeError:
            raise AdapterError("Unpaired surrogate is not valid XML text.")
        if any(not (ch in "\t\n\r" or 0x20 <= ord(ch) <= 0xD7FF or 0xE000 <= ord(ch) <= 0xFFFD or 0x10000 <= ord(ch) <= 0x10FFFF) for ch in value):
            raise AdapterError("Invalid XML character.")
        if field in limits and units > limits[field]:
            raise AdapterError("Field exceeds source-backed UTF-16 precision: " + field)

def _all_updates_already_satisfied(contract, baseline, blueprint):
    entities = _entity_map(contract)
    for operation in blueprint["operations"]:
        if operation["action"] != "update":
            return False
        entity = entities[operation["entity"]]
        before = _row_index(baseline, entity).get(_target_tuple(entity, operation["targetKey"]))
        if before is None or any(before[field] != str(value) for field, value in operation["values"].items() if field not in entity.get("nonPersistedFields", {})):
            return False
    return True


_BRAND = "IBY_CREDIT_CARD_BRAND"
_TL = "IBY_CREDIT_CARD_BRAND_TRANSLATION"

def _translation_design(contract, baseline, design):
    """Expand source-proven induced TL changes before immutable preview."""
    import copy
    result = copy.deepcopy(design)
    context = result.get("resolvedScope", {}).get("translationContext", {})
    entities = _entity_map(contract)
    existing = _row_index(baseline, entities[_TL])
    explicit = {(op.get("entity"), tuple(str(op.get("targetKey", {}).get(k, "")) for k in entities.get(op.get("entity"), {}).get("keyFields", []))):op for op in result.get("operations", [])}
    induced = []
    for op in list(result.get("operations", [])):
        if op.get("entity") != _BRAND:
            continue
        code = op.get("targetKey", {}).get("CardIssuerCode")
        values = op.get("values", {})
        before = _row_index(baseline, entities[_BRAND]).get((str(code),), {})
        changed = {f:v for f,v in values.items() if f in {"CardIssuerName", "Description"} and str(v) != before.get(f, "")}
        create = op.get("action") == "create"
        if not create and not changed:
            continue
        installed = context.get("installedLanguages")
        session = context.get("sessionLanguage")
        if not isinstance(installed, list) or not installed or len(set(installed)) != len(installed) or session not in installed or not context.get("evidence"):
            raise AdapterError("Language-dependent change requires evidenced installedLanguages and sessionLanguage.")
        for lang in installed:
            _validate_field_value(entities[_TL], "Language", lang, op.get("id", "translation"))
        language_rows = {key[1]:row for key,row in existing.items() if key[0] == str(code)}
        for lang in (installed if create else language_rows):
            row = language_rows.get(lang, {})
            if create:
                after = {"CardIssuerName":values.get("CardIssuerName", ""), "Description":values.get("Description", ""), "SourceLang":session}
            elif lang == session or row.get("SourceLang") == session:
                after = {**changed, "SourceLang":session}
            else:
                continue
            if not after or (not create and all(str(v) == row.get(f, "") for f,v in after.items())):
                continue
            key = (str(code), str(lang))
            direct = explicit.get((_TL,key))
            if direct:
                override = result.get("resolvedScope", {}).get("explicitTranslationOverride")
                conflict = any(f in direct.get("values", {}) and str(direct["values"][f]) != str(v) for f,v in after.items())
                if conflict and not (isinstance(override, dict) and override.get("policy") == "explicit-child-wins" and override.get("evidence")):
                    raise AdapterError("Contradictory root and explicit translation intent; clarify before preview.")
                direct["values"] = {**after, **direct.get("values", {})}
            else:
                induced.append({"id":str(op.get("id", "ROOT"))+"-TL-"+lang,"entity":_TL,"action":"create" if create else "update","targetKey":{"CardIssuerCode":code,"Language":lang},"values":after,"preserveOtherValues":True,"preserveUnspecifiedRows":True})
    result["operations"] = result.get("operations", []) + induced
    return result

_preview_brand_design = normalize_design
def normalize_design(contract, baseline_path, request_path, design_path):
    import tempfile
    baseline = _read_package(baseline_path, contract)
    expanded = _translation_design(contract, baseline, _read_json(design_path))
    with tempfile.TemporaryDirectory(prefix="ccb-normalize-") as temp:
        path = Path(temp)/"design.json"
        _write_json(path, expanded)
        return _preview_brand_design(contract, baseline_path, request_path, path)

_validate_brand_operations = _validate_blueprint
def _validate_blueprint(contract, blueprint, baseline=None):
    _validate_brand_operations(contract, blueprint, baseline)
    if baseline is not None:
        for op in blueprint.get("operations", []):
            if op.get("entity") == _BRAND and op.get("values", {}).get("Code") != op.get("targetKey", {}).get("CardIssuerCode"):
                raise AdapterError("Code must equal immutable CardIssuerCode in the validated blueprint.")
        context = blueprint.get("resolvedScope", {}).get("translationContext", {})
        roots = {str(op["targetKey"]["CardIssuerCode"]): op for op in blueprint["operations"] if op["entity"] == _BRAND}
        for op in blueprint["operations"]:
            if op["entity"] != _TL or not ({"CardIssuerName", "Description"} & set(op["values"])):
                continue
            session = context.get("sessionLanguage")
            if not session or not context.get("evidence") or session not in context.get("installedLanguages", []):
                raise AdapterError("Direct translation text requires evidenced session/installed language context.")
            if op["targetKey"]["Language"] == session:
                code = str(op["targetKey"]["CardIssuerCode"])
                parent = dict(_row_index(baseline, _entity_map(contract)[_BRAND]).get((code,), {}))
                parent.update(roots.get(code, {}).get("values", {}))
                if any(str(op["values"][f]) != parent.get(f, "") for f in ("CardIssuerName", "Description") if f in op["values"]):
                    raise AdapterError("Session-language TL text needs matching explicit root after-state; independent session-TL alias behavior is unqualified.")
        expanded = _translation_design(contract, baseline, blueprint)
        if expanded["operations"] != blueprint["operations"]:
            raise AdapterError("Blueprint omits induced translation changes; normalize again before approval.")

_reconcile_brand_values = reconcile
def reconcile(contract, baseline_path, candidate_path, blueprint_path, requirements_path, export_path):
    result = _reconcile_brand_values(contract, baseline_path, candidate_path, blueprint_path, requirements_path, export_path)
    blueprint = _read_json(blueprint_path)
    persisted = _read_package(export_path, contract)
    languages = blueprint.get("resolvedScope", {}).get("translationContext", {}).get("installedLanguages", [])
    for op in blueprint["operations"]:
        if op["entity"] == _BRAND and op["action"] == "create":
            code = str(op["targetKey"]["CardIssuerCode"])
            actual = [r["Language"] for r in persisted.rows[_TL] if r["CardIssuerCode"] == code]
            if sorted(actual) != sorted(languages):
                result["status"] = "FAIL"
                result["mismatchCount"] += 1
                result.setdefault("translationMismatches", []).append({"code":code,"expectedLanguages":languages,"actualLanguages":actual})
    return result


# Task-owned CSV parent correlation support.
_PARENT_FIELDS = ("CardIssuerCode", "AuthorizationValidityPeriod", "CardIssuerName")

def _is_parent_context(current_entity, field):
    return current_entity["name"] == _TL and field in {_BRAND + "." + f for f in _PARENT_FIELDS}

def _independent_row_issues(contract, candidate, baseline, blueprint):
    """Check intent/preservation directly; never trust the candidate constructor."""
    entities = _entity_map(contract)
    operations = {(op['entity'], _target_tuple(entities[op['entity']], op['targetKey'])): op
                  for op in blueprint['operations']}
    required = set(operations)
    translation_parents = {key[0] for name, key in operations if name == _TL}
    required.update((_BRAND, (code,)) for code in translation_parents)
    required.update((_TL, _row_key(entities[_TL], row)) for row in baseline.rows[_TL]
                    if row['CardIssuerCode'] in translation_parents)
    issues = []
    actual = {(name, _row_key(entities[name], row)): row
              for name, rows in candidate.rows.items() for row in rows}
    for identity in required ^ set(actual):
        issues.append({'code': 'INDEPENDENT_ROW_SET', 'message': str(identity)})
    for identity in required & set(actual):
        name, key = identity
        entity = entities[name]
        row = actual[identity]
        op = operations.get(identity)
        before = _row_index(baseline, entity).get(key, {})
        values = op['values'] if op else {}
        for field in entity['headers']:
            if _is_parent_context(entity, field):
                parent = actual.get((_BRAND, (row['CardIssuerCode'],)))
                expected = None if parent is None else parent[field.split('.', 1)[1]]
            elif field in entity['auditFields']:
                expected = ''
            elif field in entity['keyFields']:
                expected = key[entity['keyFields'].index(field)]
            elif field in values:
                expected = str(values[field])
            elif name == _BRAND and field == 'Code':
                expected = key[0]
            else:
                expected = before.get(field, '') if not op or op['action'] == 'update' else ''
            if row[field] != expected:
                issues.append({'code': 'INDEPENDENT_FIELD',
                               'message': f'{name} {key!r} violates intent/preservation for {field}.'})
    return issues

_business_candidate_rows = _candidate_rows

def _candidate_rows(contract, baseline, blueprint):
    rows = _business_candidate_rows(contract, baseline, blueprint)
    entities = _entity_map(contract)
    parents = {r["CardIssuerCode"]: r for r in rows[_BRAND]}
    originals = _row_index(baseline, entities[_BRAND])
    children = {_row_key(entities[_TL], r): r for r in rows[_TL]}
    needed = {r["CardIssuerCode"] for r in rows[_TL]}
    for code in sorted(needed):
        if code not in parents:
            original = originals.get((code,))
            if original is None:
                raise AdapterError("Translation has no emitted or baseline parent: " + code)
            parent = dict(original)
            parent["Code"] = code
            for field in entities[_BRAND]["auditFields"]:
                parent[field] = ""
            parents[code] = parent
        # Root setters precede TL application. Re-emit existing siblings as
        # preservation dependencies, including their original SourceLang.
        for original in baseline.rows[_TL]:
            if original["CardIssuerCode"] == code:
                key = _row_key(entities[_TL], original)
                if key not in children:
                    child = dict(original)
                    for field in entities[_TL]["auditFields"]:
                        child[field] = ""
                    children[key] = child
    rows[_BRAND] = sorted(parents.values(), key=lambda r: _row_key(entities[_BRAND], r))
    rows[_TL] = sorted(children.values(), key=lambda r: _row_key(entities[_TL], r))
    seen = {}
    for parent in rows[_BRAND] if rows[_TL] else []:
        # The captured importer concatenates raw CSV strings without delimiters.
        key = "".join(parent[f] for f in _PARENT_FIELDS)
        if key in seen:
            raise AdapterError("Ambiguous concatenated CSV parent key.")
        seen[key] = parent["CardIssuerCode"]
    for child in rows[_TL]:
        parent = parents[child["CardIssuerCode"]]
        for field in _PARENT_FIELDS:
            child[_BRAND + "." + field] = parent[field]
    return rows


def _package_dependencies(contract, baseline, blueprint):
    entities = _entity_map(contract)
    business = {(op["entity"], _target_tuple(entities[op["entity"]], op["targetKey"])) for op in blueprint["operations"]}
    return [{"entity": name, "targetKey": {k: row[k] for k in entities[name]["keyFields"]},
             "role": "parent-correlation" if name == _BRAND else "translation-preservation"}
            for name, rows in _candidate_rows(contract, baseline, blueprint).items() for row in rows
            if (name, _row_key(entities[name], row)) not in business]

_build_with_business_summary = build_candidate

def build_candidate(contract, template_path, baseline_path, blueprint_path, requirements_path, output_path):
    result = _build_with_business_summary(contract, template_path, baseline_path, blueprint_path, requirements_path, output_path)
    if result["status"] != "NO_OP":
        result["packageDependencies"] = _package_dependencies(contract, _read_package(baseline_path, contract), _read_json(blueprint_path))
        result["qualification"] = "Offline construction only; live CSV association and setter behavior remain unqualified."
    return result

_reconcile_scalar_fields = reconcile

def reconcile(contract, baseline_path, candidate_path, blueprint_path, requirements_path, export_path):
    result = _reconcile_scalar_fields(contract, baseline_path, candidate_path, blueprint_path, requirements_path, export_path)
    baseline = _read_package(baseline_path, contract)
    candidate = _read_package(candidate_path, contract)
    persisted = _read_package(export_path, contract)
    blueprint = _read_json(blueprint_path)
    issues = _semantic_issues(contract, candidate, baseline, blueprint, _read_json(requirements_path))
    parents = _row_index(persisted, _entity_map(contract)[_BRAND])
    translation_parents = {row['CardIssuerCode'] for row in candidate.rows[_TL]}
    for child in persisted.rows[_TL]:
        if child['CardIssuerCode'] not in translation_parents:
            continue
        parent = parents.get((child["CardIssuerCode"],))
        if parent is None or any(child[_BRAND + "." + f] != parent[f] for f in _PARENT_FIELDS):
            issues.append({"code": "EXPORTED_PARENT_CONTEXT", "message": "Exported translation context does not match its exported parent."})
    result["parentContextIssues"] = issues
    result["mismatchCount"] += len(issues)
    if issues:
        result["status"] = "FAIL"
    return result


_normalize_with_business_preview = normalize_design

def normalize_design(contract, baseline_path, request_path, design_path):
    blueprint, preview, requirements = _normalize_with_business_preview(contract, baseline_path, request_path, design_path)
    preview["packageDependencies"] = _package_dependencies(contract, _read_package(baseline_path, contract), blueprint)
    preview["qualification"] = "Proposed offline construction; live translation association is not qualified."
    return blueprint, preview, requirements

_rollback_without_drift_guard = make_rollback

def make_rollback(contract, template_path, before_path, current_path, forward_blueprint_path,
                  rollback_blueprint_path, rollback_requirements_path, output_path):
    current = _read_package(current_path, contract)
    forward = _read_json(forward_blueprint_path)
    entities = _entity_map(contract)
    for op in forward["operations"]:
        entity = entities[op["entity"]]
        row = _row_index(current, entity).get(_target_tuple(entity, op["targetKey"]))
        if row is None:
            raise AdapterError("Rollback target is missing from current export.")
        for field, value in op["values"].items():
            if field in entity.get("nonPersistedFields", {}):
                continue
            requested = str(value)
            if row[field] != requested and not _requested_value_equivalence(entity, field, requested, requested, row[field]):
                raise AdapterError("Rollback current state differs from forward intent: " + field)
    return _rollback_without_drift_guard(contract, template_path, before_path, current_path,
                                       forward_blueprint_path, rollback_blueprint_path,
                                       rollback_requirements_path, output_path)


if __name__ == "__main__":
    raise SystemExit(main())
