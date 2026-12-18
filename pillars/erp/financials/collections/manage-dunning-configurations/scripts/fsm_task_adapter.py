#!/usr/bin/env python3
"""Inspect and prepare Dunning aggregates behind the task qualification gate.

Task-local bounded FSM archive handling follows the Collections sibling path.
This task owns only Dunning identity, metadata, headers and portable keys.
"""
import argparse
import copy
import csv
from contextlib import contextmanager
from datetime import date
import hashlib
import io
import os
import stat
import struct
import zlib
import json
from pathlib import Path
import re
from types import SimpleNamespace
import sys
import tempfile  # Compatibility attribute for the existing guarded consumer.
import zipfile
from xml.etree import ElementTree

TASK_ROOT = Path(__file__).resolve().parents[1]
TASK_CODE = "IEX_MANAGE_DUNNING_CONFIGURATIONS"
ENTITIES = ("IEX_DUNNING_PLAN", "IEX_DUN_CONF_DETAIL", "IEX_DUNNING_PLAN_TRANSLATION")
TASK_MEMBERS = frozenset({'ASM_SETUP_CSV_METADATA.xml', *(name + '.csv' for name in ENTITIES)})
SCHEMA_VERSION = "fscr-fsm-task-adapter-v1"
# Same package limits as sibling Collections adapters; CSV limits remain explicit.
MAX_MEMBER_BYTES = 10 * 1024 * 1024
MAX_TOTAL_BYTES = 100 * 1024 * 1024
MAX_COMPRESSION_RATIO = 100
MAX_CSV_RECORDS = 500000
MAX_CSV_FIELDS = 500
MAX_CSV_FIELD_BYTES = 1000000
# These mandatory field disclosures are reconstructed and compared exactly by
# _expected before a validation report can be emitted. They do not resolve a
# business-evidence override or establish native processing/persistence.
DISCLOSURE_NOTICE_CODES = frozenset({
    "DUNNING_LEVEL_TRANSPORT_ONLY",
    "INCLUDE_TRX_COPY_LITERAL",
    "DUNNING_SOURCE_LANGUAGE_UPDATE",
})


class AdapterError(ValueError):
    pass


def _domain_guard(contract, capability):
    policy = json.loads((TASK_ROOT / "references/runtime-qualification.json").read_text())
    if policy["taskCode"] != TASK_CODE or contract.get("task", {}).get("code") != TASK_CODE:
        raise AdapterError("DUNNING_TASK_IDENTITY_MISMATCH")
    keys = {entity["name"]: entity["keyFields"] for entity in contract["package"]["entities"]}
    if keys != policy["portableKeys"] or set(keys) != set(ENTITIES):
        raise AdapterError("DUNNING_PORTABLE_KEY_CONTRACT_MISMATCH")
    if capability == "identity":
        return
    if capability != "preparation":
        raise AdapterError("DUNNING_LIVE_EXECUTION_NOT_IMPLEMENTED_OR_QUALIFIED")
    if policy.get("offlinePreparationQualified") is not True:
        raise AdapterError("DUNNING_OFFLINE_PREPARATION_NOT_QUALIFIED")
    if contract["normalization"]["supportedOperations"] != policy["supportedOperations"] or contract["normalization"].get("evidenceUnresolvedUpdateOverridePolicy") != policy["evidenceUnresolvedUpdateOverridePolicy"]:
        raise AdapterError("DUNNING_OPERATION_OR_GOVERNED_OVERRIDE_POLICY_MISMATCH")
    fields = json.loads((TASK_ROOT / "references/field-operation-contracts.json").read_text())["fields"]
    for entity in contract["package"]["entities"]:
        expected_constraints = {row["field"]: row["lengthConstraint"] for row in fields
                                if row["entity"] == entity["name"] and "lengthConstraint" in row}
        if entity.get("fieldConstraints", {}) != expected_constraints:
            raise AdapterError("DUNNING_FIELD_LENGTH_CONTRACT_MISMATCH")
        for action in ("create", "update"):
            expected = {row["field"] for row in fields if row["entity"] == entity["name"] and row[action]["disposition"] == "supported"}
            if set(entity[action + "Fields"]) != expected:
                raise AdapterError("DUNNING_FIELD_CONTRACT_MISMATCH")
        expected = {row["field"]: row["update"]["overrideEligible"] for row in fields
                    if row["entity"] == entity["name"] and row["update"]["disposition"] == "unresolved"}
        actual = {field: row["overrideEligible"] for field, row in entity.get("unresolvedUpdateFields", {}).items()}
        if actual != expected:
            raise AdapterError("DUNNING_UNRESOLVED_CONTRACT_MISMATCH")
    registry = json.loads((TASK_ROOT / "ora-resource/ora_rule_registry.json").read_text())
    task = next(item for item in registry["tasks"] if item["task_code"] == TASK_CODE)
    gate = next(node for node in task["nodes"] if node["id"] == "DUN.EXECUTION_BOUNDARY")
    if task["readiness"]["status"] != "ready" or gate["transitions"] != {"prepared": "DUN.RETURN_PREVIEW", "blocked": "DUN.RETURN_ISSUES"}:
        raise AdapterError("DUNNING_OFFLINE_EXECUTION_GATE_BLOCKED")


def _load_contract(path):
    if Path(path).resolve() != (TASK_ROOT / "e2e-adapter.json").resolve():
        raise AdapterError("Dunning requires its packaged descriptor")
    value = json.loads(Path(path).read_text())
    if value.get("schemaVersion") not in {SCHEMA_VERSION, "fscr-fsm-task-adapter-v2"}:
        raise AdapterError("Unsupported Dunning descriptor")
    _domain_guard(value, "identity")
    return value


def _source_identity(value):
    path = Path(value).absolute()
    if '..' in path.parts or path.resolve(strict=True) != path:
        raise AdapterError('Dunning source must be a canonical unlinked file')
    info = path.stat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        raise AdapterError('Dunning source must be a single-link regular file')
    return path, (info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns)


def _read_source(value):
    path, before = _source_identity(value)
    if before[2] > MAX_TOTAL_BYTES:
        raise AdapterError('Dunning input exceeds the offline package size limit')
    def open_source(filename, flags):
        return os.open(filename, flags | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_NONBLOCK', 0))
    with open(path, 'rb', opener=open_source) as stream:
        opened = os.fstat(stream.fileno())
        if (not stat.S_ISREG(opened.st_mode) or opened.st_nlink != 1 or
                (opened.st_dev, opened.st_ino, opened.st_size, opened.st_mtime_ns, opened.st_ctime_ns) != before):
            raise AdapterError('Dunning source changed before reading')
        content = stream.read(MAX_TOTAL_BYTES + 1)
    if len(content) > MAX_TOTAL_BYTES or _source_identity(path) != (path, before):
        raise AdapterError('Dunning source changed or exceeded its size limit')
    return content


class _PackageOutput(io.BytesIO):
    """Bound only this task's in-memory FSM package and CSV output."""
    def __init__(self, source='Dunning generated candidate'):
        super().__init__()
        self.source = source

    def write(self, value):
        limit = MAX_MEMBER_BYTES if self.source == 'Dunning generated CSV' else MAX_TOTAL_BYTES
        if max(len(self.getbuffer()), self.tell() + len(value)) > limit:
            raise AdapterError(self.source + ' exceeds the offline size limit')
        return super().write(value)


@contextmanager
def _package_archive(content, expected):
    """Use the sibling task-local ZIP path, with exact Dunning member bounds."""
    if set(expected) != TASK_MEMBERS:
        raise AdapterError('Only the fixed Dunning task package is supported')
    if len(content) > MAX_TOTAL_BYTES:
        raise AdapterError('Dunning archive exceeds the offline size limit')
    try:
        # Bound central-directory allocation before ZipFile constructs entries.
        end = content.rfind(b'PK\x05\x06', max(0, len(content) - 65557))
        if end < 0 or end + 22 > len(content):
            raise AdapterError('Dunning ZIP end record is missing')
        disk, directory_disk, disk_entries, entries, size, start, comment = struct.unpack_from('<4H2IH', content, end + 4)
        if disk or directory_disk or disk_entries != entries or entries != len(expected) or end + 22 + comment != len(content):
            raise AdapterError('Dunning ZIP members differ from the exact task contract')
        position, count = start, 0
        if start + size != end:
            raise AdapterError('Dunning ZIP central directory bounds are invalid')
        while position < end:
            if count >= len(expected) or position + 46 > end or content[position:position + 4] != b'PK\x01\x02':
                raise AdapterError('Dunning ZIP central directory is invalid')
            lengths = struct.unpack_from('<3H', content, position + 28)
            position += 46 + sum(lengths)
            count += 1
        if position != end or count != entries:
            raise AdapterError('Dunning ZIP central directory count mismatch')
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            infos = archive.infolist()
            if len(infos) != len(expected) or {item.filename for item in infos} != set(expected):
                raise AdapterError('Dunning ZIP members differ from the exact task contract')
            total = 0
            for item in infos:
                # An exact leaf-member allowlist rejects traversal and nesting.
                kind = stat.S_IFMT(item.external_attr >> 16)
                if (kind not in {0, stat.S_IFREG} or item.is_dir() or item.flag_bits & 1 or
                        item.compress_type not in {zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED}):
                    raise AdapterError('Dunning ZIP member is linked, special, a directory, encrypted or uses unsupported compression')
                total += item.file_size
                if item.file_size > MAX_MEMBER_BYTES or total > MAX_TOTAL_BYTES:
                    raise AdapterError('Dunning ZIP expands beyond the offline size limit')
                if item.file_size > MAX_COMPRESSION_RATIO * max(item.compress_size, 1):
                    raise AdapterError('Dunning ZIP member compression ratio is unsafe')
            yield archive
    except AdapterError:
        raise
    except (OSError, ValueError, RuntimeError, EOFError, zipfile.BadZipFile, zlib.error) as error:
        raise AdapterError('Invalid Dunning package or member data') from error


def _member_bytes(archive, content, name):
    """Check actual decoded size and CRC; do not trust advertised ZIP lengths."""
    item = archive.getinfo(name)
    # ZipFile verifies local/central name agreement, overlap and encryption.
    with archive.open(item):
        pass
    offset = item.header_offset
    if offset < 0 or offset + 30 > len(content):
        raise AdapterError('Dunning member header is truncated')
    filename_length, extra_length = struct.unpack_from('<HH', content, offset + 26)
    start = offset + 30 + filename_length + extra_length
    end = start + item.compress_size
    if end > len(content):
        raise AdapterError('Dunning member data is truncated')
    raw = content[start:end]
    if item.compress_type == zipfile.ZIP_STORED:
        value = raw
    else:
        decoder = zlib.decompressobj(-zlib.MAX_WBITS)
        value = decoder.decompress(raw, min(MAX_MEMBER_BYTES, item.file_size) + 1)
        if not decoder.eof or decoder.unused_data or decoder.unconsumed_tail:
            raise AdapterError('Dunning compressed member exceeds its size or has trailing data')
    if len(value) != item.file_size or len(value) > MAX_MEMBER_BYTES or zlib.crc32(value) != item.CRC:
        raise AdapterError('Dunning ZIP member size or checksum mismatch')
    return value


def _csv_rows(content, member):
    try:
        reader = csv.reader(io.StringIO(content.decode('utf-8-sig'), newline=''), strict=True)
        for index, row in enumerate(reader):
            if index > MAX_CSV_RECORDS or len(row) > MAX_CSV_FIELDS:
                raise AdapterError('Dunning CSV row/field count exceeds its offline limit')
            if any(len(value.encode('utf-8')) > MAX_CSV_FIELD_BYTES for value in row):
                raise AdapterError('Dunning CSV field exceeds its offline size limit')
            yield row
    except (UnicodeError, csv.Error) as error:
        raise AdapterError('Invalid Dunning UTF-8 CSV: ' + member) from error


def _portable_key(entity, row):
    """Compare transported integer identity by value without rewriting cells."""
    values = []
    for field in entity["keyFields"]:
        value = row[field]
        datatype = entity["types"].get(field)
        if value and datatype in {"int", "integer", "long"}:
            if not isinstance(value, str) or re.fullmatch(r"[+-]?[0-9]+", value) is None:
                raise AdapterError("Invalid Dunning numeric key: " + field)
            digits = value.lstrip("+-").lstrip("0") or "0"
            bits = 64 if datatype == "long" else 32
            if len(digits) > (19 if bits == 64 else 10):
                raise AdapterError("Dunning numeric key exceeds its source type: " + field)
            number = int(digits) * (-1 if value.startswith("-") else 1)
            if not -(2 ** (bits - 1)) <= number < 2 ** (bits - 1):
                raise AdapterError("Dunning numeric key exceeds its source type: " + field)
            value = str(number)
        values.append(value)
    return tuple(values)


def _read_package(path, contract):
    _domain_guard(contract, "identity")
    if contract.get("capabilities", {}).get("identity", {}).get("status") != "ready":
        raise AdapterError("DUNNING_IDENTITY_NOT_QUALIFIED")
    entities = contract["package"]["entities"]
    metadata_member = contract["package"]["metadataMember"]
    expected = {metadata_member, *(entity["member"] for entity in entities)}
    rows, headers, objects = {}, {}, {}
    path, before = _source_identity(path)
    content = _read_source(path)
    with _package_archive(content, expected) as archive:
        names = archive.namelist()
        if len(names) != len(expected) or set(names) != expected:
            raise AdapterError("Dunning ZIP members differ from the exact task contract")
        raw_metadata = _member_bytes(archive, content, metadata_member)
        # No document entity expansion is part of Dunning metadata inspection.
        probe = raw_metadata.replace(b"\0", b"").upper()
        if b"<!DOCTYPE" in probe or b"<!ENTITY" in probe:
            raise AdapterError("Dunning metadata declarations are forbidden")
        root = ElementTree.fromstring(raw_metadata)
        def field(node, name):
            values = [item.text or "" for item in node.iter()
                      if item.tag.rsplit("}", 1)[-1] == name]
            if len(values) != 1:
                raise AdapterError("Dunning metadata field is missing or duplicated: " + name)
            return values[0].strip()
        metadata = {name: field(root, name) for name in
                    ("ObjectShortName", "ProcessStatus", "ProcessRelease", "ESSRequestId")}
        if metadata["ObjectShortName"] != TASK_CODE:
            raise AdapterError("Dunning ObjectShortName mismatch")
        if metadata["ProcessStatus"] not in {"COMPLETED", "COMPLETED_WARNINGS"}:
            raise AdapterError("Dunning source export is not successful")
        for node in root.iter():
            if node.tag.rsplit("}", 1)[-1] != "MigrationProcessBusinessObjectCSVMetadataVORow":
                continue
            name = field(node, "BusinessObjectShortName")
            if name not in ENTITIES or name in objects:
                raise AdapterError("Unexpected or duplicate Dunning metadata entity")
            attributes = field(node, "XmlAttributeList").split(",")
            types = field(node, "XmlAttributeTypeList").split(",")
            if len(attributes) != len(types) or len(set(attributes)) != len(attributes):
                raise AdapterError("Invalid Dunning attribute metadata")
            sequence = field(node, "NodeSequence")
            if not sequence.isdecimal() or int(sequence) < 1:
                raise AdapterError("Dunning node sequence must be a positive integer")
            objects[name] = {"nodePath": field(node, "XmlNodePath"),
                             "nodeSequence": sequence, "types": dict(zip(attributes, types))}
        if set(objects) != set(ENTITIES):
            raise AdapterError("Dunning metadata entity inventory mismatch")
        for entity in entities:
            name, member = entity["name"], entity["member"]
            info = objects[name]
            if info["nodePath"] != entity["nodePath"]:
                raise AdapterError("Dunning metadata node path mismatch")
            for attribute, datatype in info["types"].items():
                if attribute not in entity["types"] or entity["types"][attribute] != datatype:
                    raise AdapterError("Dunning attribute type mismatch")
            if set(info["types"]) != {field for field in entity["headers"] if "." not in field}:
                raise AdapterError("Dunning metadata attribute inventory mismatch")
            if contract["package"].get("nodeSequencePolicy", {}).get("mode") != "export-local":
                if info["nodeSequence"] != str(entity["nodeSequence"]):
                    raise AdapterError("Dunning metadata node sequence mismatch")
            table = list(_csv_rows(_member_bytes(archive, content, member), member))
            if not table or table[0] != entity["headers"]:
                raise AdapterError("Dunning CSV headers differ from the task contract")
            headers[name], rows[name], seen = table[0], [], set()
            nullable = set(entity.get("nullableKeyFields", {}))
            for values in table[1:]:
                if len(values) != len(table[0]):
                    raise AdapterError("Dunning CSV row must preserve every field and trailing blanks")
                row = dict(zip(table[0], values))
                key = _portable_key(entity, row)
                if any(not value and field not in nullable for field, value in zip(entity["keyFields"], key)):
                    raise AdapterError("Dunning row has a blank portable key")
                if key in seen:
                    raise AdapterError("Dunning CSV contains duplicate portable keys")
                seen.add(key)
                rows[name].append(row)
    if _source_identity(path) != (path, before):
        raise AdapterError("Dunning source changed during inspection")
    return SimpleNamespace(source_path=path, rows=rows, headers=headers, metadata=metadata,
                           object_contracts=objects, member_names=names,
                           raw_metadata=raw_metadata,
                           archive_sha256=hashlib.sha256(content).hexdigest())


def normalized_manifest(contract, package_path, environment, base_url, template_only):
    package = _read_package(package_path, contract)
    populated = [entity["member"] for entity in contract["package"]["entities"]
                 if package.rows[entity["name"]]]
    if template_only and populated:
        raise AdapterError("Template-only source contains data rows")
    fingerprint = {"taskCode": TASK_CODE, "objectShortName": TASK_CODE,
        "metadataMember": contract["package"]["metadataMember"], "entities": [
        {"name": entity["name"], "member": entity["member"],
         "nodePath": package.object_contracts[entity["name"]]["nodePath"],
         "headers": package.headers[entity["name"]],
         "types": [package.object_contracts[entity["name"]]["types"].get(field, "")
                   for field in package.headers[entity["name"]]]}
        for entity in sorted(contract["package"]["entities"], key=lambda item: item["member"])]}
    return {"environment": environment, "baseUrl": base_url,
        "taskName": contract["task"]["name"], "taskCode": TASK_CODE,
        "status": package.metadata["ProcessStatus"], "templateOnly": template_only,
        "release": package.metadata["ProcessRelease"], "processId": package.metadata["ESSRequestId"],
        "schemaFingerprint": hashlib.sha256(json.dumps(fingerprint, sort_keys=True,
            separators=(",", ":"), ensure_ascii=False).encode()).hexdigest(),
        "selectedTaskCodes": [TASK_CODE], "definedTaskCodes": [TASK_CODE],
        "members": package.member_names, "headers": {
            entity["member"]: package.headers[entity["name"]] for entity in contract["package"]["entities"]},
        "populatedMembers": populated, "unrelatedPopulatedMembers": []}


def _json_input(path):
    return json.loads(_read_source(path))


def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                    separators=(",", ":")).encode()).hexdigest()


def _blueprint_identity(blueprint):
    # Native Tester identity covers the complete blueprint, including its
    # separately verified runtime digest, and excludes only confirmation.
    return _digest({key: value for key, value in blueprint.items() if key != "confirmation"})


def _normalize_field_value(entity, field, value, context):
    if entity.get("name") == ENTITIES[0] and field == "IncludeTrxCopy" and value is None:
        value = ""  # Explicit native null is represented by a blank CSV cell.
    choices = entity.get("valueContracts", {}).get(field)
    if choices:
        text = ("Yes" if value else "No") if isinstance(value, bool) else str(value)
        matches = {item["code"] for item in choices["allowedValues"] if text.strip().casefold() in
                   {str(item["code"]).casefold(), str(item["label"]).casefold(), *(str(s).casefold() for s in item.get("synonyms", []))}}
        if len(matches) != 1:
            raise AdapterError("Dunning value is outside the source-qualified code set: " + field)
        value = matches.pop()
    datatype = entity["types"].get(field)
    if isinstance(value, int) and not isinstance(value, bool) and datatype in {"int", "integer", "long"}:
        value = str(value)
    if not isinstance(value, str):
        raise AdapterError("Dunning null/Boolean value has no qualified field mapping: " + field)
    constraint = entity.get("fieldConstraints", {}).get(field)
    if constraint:
        maximum, unit = constraint["maxLength"], constraint["lengthUnit"]
        actual = len(value.encode("utf-8")) if unit == "bytes" else len(value)
        if actual > maximum:
            raise AdapterError("DUNNING_FIELD_LENGTH_EXCEEDED: " + entity["name"] + "." + field +
                               ": actual=" + str(actual) + ", maximum length=" + str(maximum) + ", unit=" + unit)
    if value and datatype in {"int", "integer", "long"}:
        if re.fullmatch(r"[+-]?[0-9]+", value) is None:
            raise AdapterError("Dunning integer syntax is invalid: " + field)
        bits = 64 if datatype == "long" else 32
        if not -(2 ** (bits - 1)) <= int(value) < 2 ** (bits - 1):
            raise AdapterError("Dunning integer exceeds its source type: " + field)
    if value and datatype == "date":
        if re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}", value) is None:
            raise AdapterError("Dunning caller date must use strict YYYY-MM-DD: " + field)
        date.fromisoformat(value)
    return value


def _validate_field_value(entity, field, value, context):
    try:
        _normalize_field_value(entity, field, value, context)
    except (AdapterError, ValueError) as error:
        raise AdapterError(entity["name"] + "." + field + ": " + str(error)) from error


def _canonical_operations(contract, operations):
    if not isinstance(operations, list):
        raise AdapterError("Dunning operations must be an array")
    result = copy.deepcopy(operations)
    entities = {entity["name"]: entity for entity in contract["package"]["entities"]}
    for operation in result:
        if not isinstance(operation, dict) or operation.get("entity") not in entities or not isinstance(operation.get("values"), dict):
            raise AdapterError("Invalid Dunning operation or values")
        entity = entities[operation["entity"]]
        for field, value in operation["values"].items():
            operation["values"][field] = _normalize_field_value(entity, field, value, operation.get("id", "Dunning"))
    return result


def _callback_uncertain_fields(operation):
    """Only explicit setter-fixed-point pairs are independent of XML order."""
    if operation.get("action") != "update" or operation.get("entity") != ENTITIES[1]:
        return set()
    values = operation.get("values", {})
    pair = {"CallbackFlag", "CallbackDays"}
    if not pair <= set(values):
        return set()  # The existing complete-pair rule rejects partial edits.
    if (values["CallbackFlag"], values["CallbackDays"]) in {("Y", "7"), ("N", "")}:
        return set()
    return pair


def _dunning_level_notices(operations):
    """Separate literal plan transport from the effective preference selector."""
    return [{"code": "DUNNING_LEVEL_TRANSPORT_ONLY", "operationId": operation["id"],
             "entity": ENTITIES[0], "field": "DunningLevel", "value": operation["values"]["DunningLevel"],
             "message": "Literal plan field only: the inspected generation paths select effective business level from COLLECTIONS_BUSINESS_LEVEL preferences/questionnaire, not this plan attribute. No Customer/Account/Site mapping or processing effect is inferred."}
            for operation in operations
            if operation.get("entity") == ENTITIES[0] and "DunningLevel" in operation.get("values", {})]


def _invoice_copy_notices(operations):
    """Transport explicit strings/null without inventing a delivery switch."""
    return [{"code": "INCLUDE_TRX_COPY_LITERAL", "operationId": operation["id"],
             "entity": ENTITIES[0], "field": "IncludeTrxCopy", "value": operation["values"]["IncludeTrxCopy"],
             "message": "Preserve the supplied native string literally; explicit null is a blank CSV cell. No N default or Boolean mapping is applied. This plan field alone does not establish invoice attachment delivery; native validation and exact full-aggregate readback remain required."}
            for operation in operations
            if operation.get("entity") == ENTITIES[0] and "IncludeTrxCopy" in operation.get("values", {})]


def _source_language_notices(baseline, operations):
    """An explicit provenance edit never infers a locale or translates text."""
    notices = []
    for operation in operations:
        if operation.get("action") != "update" or operation.get("entity") != ENTITIES[2] or "SourceLang" not in operation.get("values", {}):
            continue
        key, values = operation.get("targetKey", {}), operation["values"]
        matches = [row for row in baseline.rows[ENTITIES[2]]
                   if row["IEX_DUNNING_PLAN.Name"] == key.get("IEX_DUNNING_PLAN.Name") and row["Language"] == key.get("Language")]
        if len(matches) != 1:
            raise AdapterError("Dunning source-language update requires one existing translation")
        old = matches[0]
        if not {"Name", "Description"} <= set(values):
            raise AdapterError("DUNNING_SOURCE_LANGUAGE_TEXT_REQUIRED: explicitly supply the intended Name and Description, including unchanged text")
        if not values["SourceLang"] or not any(row["IEX_DUNNING_PLAN.Name"] == old["IEX_DUNNING_PLAN.Name"] and row["Language"] == values["SourceLang"] for row in baseline.rows[ENTITIES[2]]):
            raise AdapterError("DUNNING_SOURCE_LANGUAGE_REFERENCE_REQUIRED: use an existing language row in this plan; do not infer a language mapping")
        notices.append({"code": "DUNNING_SOURCE_LANGUAGE_UPDATE", "operationId": operation["id"],
                        "entity": ENTITIES[2], "targetKey": copy.deepcopy(key),
                        "beforeSourceLang": old["SourceLang"], "afterSourceLang": values["SourceLang"],
                        "message": "Explicit translation provenance and text only. Language and parent identity stay fixed. No automatic translation or copying of source-language text is requested; supply every intended text/provenance change explicitly. Fresh full-aggregate readback must reject unrequested native propagation."})
    return notices


def _uncertain_updates(contract, operations, overrides):
    if not isinstance(overrides, list):
        raise AdapterError("Dunning evidence overrides must be an array")
    indexed, seen = {}, set()
    entities = {entity["name"]: entity for entity in contract["package"]["entities"]}
    for item in overrides:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not item["id"] or item["id"] in seen:
            raise AdapterError("Dunning evidence override requires a unique stable id")
        seen.add(item["id"])
        matches = [operation for operation in operations if operation.get("id") == item.get("operationId")]
        if len(matches) != 1 or item["operationId"] in indexed:
            raise AdapterError("Dunning evidence override must bind exactly one operation")
        operation = matches[0]
        if operation["action"] != "update" or item.get("entity") != operation["entity"]:
            raise AdapterError("Dunning evidence override has an invalid operation/entity binding")
        fields = item.get("fields")
        if not isinstance(fields, list) or not fields or any(not isinstance(field, str) for field in fields) or len(set(fields)) != len(fields):
            raise AdapterError("Dunning evidence override requires unique exact fields")
        entity = entities[operation["entity"]]
        unresolved = entity.get("unresolvedUpdateFields", {})
        conditional = _callback_uncertain_fields(operation)
        expected = (set(operation["values"]) - set(entity["updateFields"])) | conditional
        if set(fields) != expected or any(field not in conditional and unresolved.get(field, {}).get("overrideEligible") is not True for field in fields):
            raise AdapterError("Dunning evidence override cannot bypass a key, audit, reference or source-proven field boundary")
        if (item.get("implementorApproval") != "accept-evidence-uncertainty" or
                not isinstance(item.get("uncertaintyAcknowledgement"), str) or not item["uncertaintyAcknowledgement"].strip() or
                item.get("singleSubmissionOnly") is not True or item.get("automaticRetryAllowed") is not False):
            raise AdapterError("Dunning evidence override requires exact informed acceptance, single submission and no automatic retry")
        indexed[item["operationId"]] = set(fields)
    for operation in operations:
        conditional = _callback_uncertain_fields(operation)
        if conditional and not conditional <= indexed.get(operation.get("id"), set()):
            raise AdapterError("DUNNING_FIELD_OPERATION_UNQUALIFIED: callback assignment order requires exact informed flag/days acceptance except for explicit Y/7 or N/blank")
    return indexed


def _validate_blueprint(contract, blueprint):
    """Sibling-compatible structural phase; baseline/reference checks stay below."""
    _domain_guard(contract, 'preparation')
    operations = _canonical_operations(contract, blueprint.get('operations'))
    accepted = _uncertain_updates(contract, operations, blueprint.get('evidenceUnresolvedUpdateOverrides', []))
    entities = {entity['name']: entity for entity in contract['package']['entities']}
    for operation in operations:
        entity = entities[operation['entity']]
        action = operation.get('action')
        if action not in contract['normalization']['supportedOperations']:
            raise AdapterError('Unsupported Dunning lifecycle action')
        if entity.get('operationOwnership', {}).get(action, {}).get('implementorTarget') is not True:
            raise AdapterError('Dunning entity-operation ownership: not an implementor target: ' + entity['name'])
        values = operation['values']
        protected = set(entity['auditFields']) | (set(entity['keyFields']) if action == 'update' else set())
        if set(values) & protected:
            raise AdapterError('Dunning cannot change key/audit fields: ' + ', '.join(sorted(set(values) & protected)))
        requested = set(values) | (set(operation.get('targetKey', {})) if action == 'create' else set())
        missing = requested - set(entity[action + 'Fields']) - accepted.get(operation.get('id'), set())
        if missing:
            raise AdapterError('DUNNING_FIELD_OPERATION_UNQUALIFIED: no source-backed ' + action + ' contract: ' + ', '.join(sorted(missing)))
    # Successful structural checks are not proof of aggregate validity, target
    # references, override warning binding, package validation or live support.
    return operations


def _validate_description_projection(baseline, rows, operations, language):
    """Parent Description projects the session-language TL row; never infer locale."""
    changed = set()
    for operation in operations:
        entity = operation["entity"]
        if operation["action"] != "update" or entity not in {ENTITIES[0], ENTITIES[2]} or "Description" not in operation["values"]:
            continue
        previous = [row for row in baseline.rows[entity]
                    if all(row[key] == value for key, value in operation["targetKey"].items())]
        if len(previous) == 1 and previous[0]["Description"] != operation["values"]["Description"]:
            changed.add(previous[0]["Name"] if entity == ENTITIES[0] else previous[0]["IEX_DUNNING_PLAN.Name"])
    if not changed:
        return
    if not isinstance(language, str) or not language or language != language.strip():
        raise AdapterError("DUNNING_DESCRIPTION_LANGUAGE_REQUIRED: explicitly select the parent Description language")
    for name in changed:
        def projection(source):
            parents = [row for row in source[ENTITIES[0]] if row["Name"] == name]
            translations = [row for row in source[ENTITIES[2]]
                            if row["IEX_DUNNING_PLAN.Name"] == name and row["Language"] == language]
            if len(parents) != 1 or len(translations) != 1:
                raise AdapterError("DUNNING_DESCRIPTION_PROJECTION_UNRESOLVED: exact parent and selected-language translation required")
            return parents[0]["Description"], translations[0]["Description"]
        if len(set(projection(baseline.rows))) != 1:
            raise AdapterError("DUNNING_DESCRIPTION_BASELINE_CONFLICT: selected language does not match the baseline parent projection")
        if len(set(projection(rows))) != 1:
            raise AdapterError("DUNNING_DESCRIPTION_PROJECTION_CONFLICT: explicitly update both parent and selected-language translation consistently")


def _dunning_rows(contract, baseline, operations, overrides=None, description_language=None):
    """Apply explicit Dunning changes; preserve the entire selected aggregate."""
    entities = {entity["name"]: entity for entity in contract["package"]["entities"]}
    rows = copy.deepcopy(baseline.rows)
    accepted = _uncertain_updates(contract, operations, overrides or [])
    _source_language_notices(baseline, operations)
    selected, touched, ids = set(), set(), set()
    if not isinstance(operations, list) or not operations:
        raise AdapterError("Dunning design requires explicit operations")
    for operation in operations:
        required = {"id", "action", "entity", "targetKey", "values"}
        if not isinstance(operation, dict) or not required <= set(operation) or set(operation) - required - {"preserveOtherValues", "preserveUnspecifiedRows"}:
            raise AdapterError("Invalid Dunning operation shape")
        if operation.get("preserveOtherValues", True) is not True or operation.get("preserveUnspecifiedRows", True) is not True:
            raise AdapterError("Dunning value and row preservation cannot be disabled")
        name, action = operation["entity"], operation["action"]
        if name not in entities or action not in {"create", "update"}:
            raise AdapterError("Unsupported Dunning entity or lifecycle action")
        if action not in contract["normalization"]["supportedOperations"]:
            raise AdapterError("DUNNING_OPERATION_UNQUALIFIED: " + action)
        if not isinstance(operation["id"], str) or not operation["id"] or operation["id"] in ids:
            raise AdapterError("Dunning operation IDs must be nonblank and unique")
        ids.add(operation["id"])
        entity = entities[name]
        if entity.get("operationOwnership", {}).get(action, {}).get("implementorTarget") is not True:
            raise AdapterError("Dunning package-dependency entity is not an implementor target")
        key, values = operation["targetKey"], operation["values"]
        if not isinstance(key, dict) or set(key) != set(entity["keyFields"]):
            raise AdapterError("Every exact Dunning portable-key component is required")
        if not isinstance(values, dict) or not values:
            raise AdapterError("Dunning values must be an explicit nonempty field map")
        if any(not isinstance(value, str) for value in [*key.values(), *values.values()]):
            raise AdapterError("Dunning values must be strings; null is not a CSV blank")
        nullable = set(entity.get("nullableKeyFields", {}))
        if any(not value and field not in nullable for field, value in key.items()):
            raise AdapterError("Dunning portable key cannot be blank")
        if set(values) - set(entity["headers"]) or set(values) & set(entity["auditFields"]):
            raise AdapterError("Unknown Dunning field or system-managed audit edit")
        eligible = set(entity[action + "Fields"]) | accepted.get(operation["id"], set())
        requested = set(values) | (set(key) if action == "create" else set())
        if requested - eligible:
            raise AdapterError("DUNNING_FIELD_OPERATION_UNQUALIFIED: " + name + ": " + ", ".join(sorted(requested - eligible)))
        if name == ENTITIES[1] and action == "update" and set(values) & {"CallbackFlag", "CallbackDays"} and not {"CallbackFlag", "CallbackDays"} <= set(values):
            raise AdapterError("Dunning callback update requires the complete explicit flag/days pair")
        if name == ENTITIES[1] and action == "create" and not {"CallbackFlag", "CallbackDays"} <= set(values):
            raise AdapterError("Dunning detail create requires explicit callback intent and days/blank")
        if any(field in values and values[field] != value for field, value in key.items()):
            raise AdapterError("Dunning rename, reparent or portable-key edit is forbidden")
        token = (name, _portable_key(entity, key))
        if token in touched:
            raise AdapterError("Multiple operations target the same Dunning row")
        touched.add(token)
        matches = [row for row in rows[name] if _portable_key(entity, row) == token[1]]
        if action == "create":
            if matches:
                raise AdapterError("Dunning create requires fresh exact-key absence")
            row = dict.fromkeys(entity["headers"], "")
            row.update(key)
            rows[name].append(row)
        else:
            if len(matches) != 1:
                raise AdapterError("Dunning update requires exactly one existing row")
            row = matches[0]
            if set(values) & set(entity["keyFields"]):
                raise AdapterError("Dunning update values cannot contain identity fields")
            if all(row[field] == value for field, value in values.items()):
                continue  # Already satisfied: no aggregate or candidate mutation.
            if name == ENTITIES[0] and any(field in values and values[field] != row[field]
                    for field in ("AgedStagedFlag", "BucketName", "SetCode")):
                if any(child["IEX_DUNNING_PLAN.Name"] == row["Name"] for child in baseline.rows[ENTITIES[1]]):
                    raise AdapterError("DUNNING_CONTEXT_CHILD_MIGRATION_UNQUALIFIED: context changes require a plan with no existing details; child rekey/removal is not supported")
            if name == ENTITIES[2] and "Name" in values and values["Name"] != row["Name"]:
                parent = row["IEX_DUNNING_PLAN.Name"]
                session_rows = [old for old in baseline.rows[ENTITIES[2]]
                                if old["IEX_DUNNING_PLAN.Name"] == parent and old["Language"] == description_language]
                if (not isinstance(description_language, str) or not description_language or
                        description_language != description_language.strip() or len(session_rows) != 1 or
                        session_rows[0]["Name"] != parent):
                    raise AdapterError("DUNNING_NAME_LANGUAGE_REQUIRED: explicitly identify the baseline session-language name projection")
                if row["Language"] == description_language:
                    raise AdapterError("DUNNING_NAME_IDENTITY_CHANGE_FORBIDDEN: selected-language rename would change the parent portable key")
                if not values["Name"].strip():
                    raise AdapterError("Dunning translated Name cannot be blank")
        row.update(values)
        selected.add(row["Name"] if name == ENTITIES[0] else row["IEX_DUNNING_PLAN.Name"])

    _validate_description_projection(baseline, rows, operations, description_language)
    plans = {row["Name"]: row for row in rows[ENTITIES[0]]}
    template_pairs = {(row["TemplateName"], row["XdoTemplateId"]) for row in baseline.rows[ENTITIES[1]]}
    language_codes = {row[field] for row in baseline.rows[ENTITIES[2]] for field in ("Language", "SourceLang") if row[field]}
    for name in ENTITIES[1:]:
        for row in rows[name]:
            if row["IEX_DUNNING_PLAN.Name"] not in plans:
                raise AdapterError("Orphan Dunning detail or translation")
    for name in selected:
        if name not in plans:
            raise AdapterError("Selected Dunning aggregate has no root")
        plan = plans[name]
        for entity_name, entity in entities.items():
            for aggregate_row in rows[entity_name]:
                parent = aggregate_row["Name"] if entity_name == ENTITIES[0] else aggregate_row["IEX_DUNNING_PLAN.Name"]
                if parent == name:
                    for field in entity.get("fieldConstraints", {}):
                        _validate_field_value(entity, field, aggregate_row[field], "selected Dunning aggregate")
        if not plan["SetCode"] or plan["AgedStagedFlag"] not in {"A", "S"}:
            raise AdapterError("Dunning requires explicit SetCode and A/S methodology")
        if plan["EnabledFlag"] not in {"Y", "N"}:
            raise AdapterError("Dunning requires explicit Y/N EnabledFlag")
        details = [row for row in rows[ENTITIES[1]] if row["IEX_DUNNING_PLAN.Name"] == name]
        if plan["EnabledFlag"] == "Y" and not details:
            raise AdapterError("Enabled Dunning plan requires details")
        if plan["AgedStagedFlag"] == "A" and not plan["BucketName"]:
            raise AdapterError("Aged Dunning plan requires BucketName")
        for detail in details:
            if (detail["StageNumber"] and (not detail["StageNumber"].isascii() or not detail["StageNumber"].isdecimal() or int(detail["StageNumber"]) < 1)) or (plan["AgedStagedFlag"] == "S" and not detail["StageNumber"]):
                raise AdapterError("Dunning StageNumber must be positive")
            if not detail["TemplateName"] or re.fullmatch(r"[+-]?[0-9]+", detail["XdoTemplateId"]) is None:
                raise AdapterError("Dunning requires an independently verified template name/numeric ID pair")
            if (detail["TemplateName"], detail["XdoTemplateId"]) not in template_pairs:
                raise AdapterError("DUNNING_TEMPLATE_IDENTITY_EVIDENCE_UNRESOLVED: exact independently observed pair required")
            previous = next((old for old in baseline.rows[ENTITIES[1]] if _portable_key(entities[ENTITIES[1]], old) == _portable_key(entities[ENTITIES[1]], detail)), None)
            if previous is None and (detail["SetCode"] != plan["SetCode"] or (plan["AgedStagedFlag"] == "A" and detail["BucketName"] != plan["BucketName"])):
                raise AdapterError("DUNNING_NEW_CROSS_CONTEXT_RELATIONSHIP_UNQUALIFIED")
            if previous is None and plan["AgedStagedFlag"] == "S" and (detail["BucketName"] or detail["BucketSequenceNum"]):
                raise AdapterError("Dunning new staged details cannot invent an aging-line context")
            if not detail["SetCode"] and not (previous is not None and plan["AgedStagedFlag"] == "S"):
                raise AdapterError("Dunning detail requires its own SetCode")
            if plan["AgedStagedFlag"] == "A" and (not detail["BucketName"] or not detail["BucketSequenceNum"]):
                raise AdapterError("Aged Dunning detail requires bucket and line context")
            if plan["AgedStagedFlag"] == "S" and (not detail["WaitDays"].isascii() or not detail["WaitDays"].isdecimal()):
                raise AdapterError("Staged Dunning WaitDays must be explicitly nonnegative")
            if detail["CallbackFlag"] not in {"Y", "N"}:
                raise AdapterError("Dunning requires explicit Y/N CallbackFlag")
            if detail["CallbackFlag"] == "Y" and (not detail["CallbackDays"].isascii() or not detail["CallbackDays"].isdecimal() or int(detail["CallbackDays"]) < 1):
                raise AdapterError("Dunning callback Y requires explicit positive days")
        staged_numbers = [_portable_key(entities[ENTITIES[1]], row)[entities[ENTITIES[1]]["keyFields"].index("StageNumber")] for row in details] if plan["AgedStagedFlag"] == "S" else []
        if len(staged_numbers) != len(set(staged_numbers)):
            raise AdapterError("Dunning staged business identity is duplicated despite different reference projections")
        for row in rows[ENTITIES[2]]:
            if row["IEX_DUNNING_PLAN.Name"] == name and (not row["Language"] or not row["SourceLang"]):
                raise AdapterError("Dunning translation requires independent Language and SourceLang")
            if row["IEX_DUNNING_PLAN.Name"] == name and any(row[field] not in language_codes for field in ("Language", "SourceLang")):
                raise AdapterError("DUNNING_LANGUAGE_EVIDENCE_UNRESOLVED: independent language-code evidence required")
    return {name: sorted([row for row in rows[name]
                         if (row["Name"] if name == ENTITIES[0] else row["IEX_DUNNING_PLAN.Name"]) in selected],
                        key=lambda row: tuple(row[field] for field in entities[name]['keyFields']))
            for name in ENTITIES}


def normalize_design(contract, baseline_path, request_path, design_path):
    _domain_guard(contract, "preparation")
    baseline = _read_package(baseline_path, contract)
    request = {"unchangedRequestSha256": hashlib.sha256(_read_source(request_path)).hexdigest()}
    design = _json_input(design_path)
    if not isinstance(design, dict) or "operations" not in design or set(design) - {"operations", "evidenceUnresolvedUpdateOverrides", "descriptionLanguage"}:
        raise AdapterError("Dunning design must contain only explicit operations")
    return _blueprint(contract, baseline, request, design["operations"], design.get("evidenceUnresolvedUpdateOverrides", []), design.get("descriptionLanguage"))


def _blueprint(contract, baseline, request, operations, overrides=None, description_language=None):
    operations = _canonical_operations(contract, operations)
    _validate_blueprint(contract, {'operations': operations, 'evidenceUnresolvedUpdateOverrides': overrides or []})
    rows = _dunning_rows(contract, baseline, operations, overrides, description_language)
    warnings = [{"code":"OFFLINE_ONLY", "message":"Offline source validation is not live qualification, target reference availability or import approval"}]
    warnings.extend(_dunning_level_notices(operations))
    warnings.extend(_invoice_copy_notices(operations))
    warnings.extend(_source_language_notices(baseline, operations))
    for item in overrides or []:
        warnings.append({"code":"EVIDENCE_UNRESOLVED_UPDATE_OVERRIDE", "operationId":item["operationId"], "entity":item["entity"],
                         "fields":item["fields"], "message":item["uncertaintyAcknowledgement"]})
    known_sets = {row["SetCode"] for row in baseline.rows[ENTITIES[0]]}
    if any(row["SetCode"] not in known_sets for row in rows[ENTITIES[0]]):
        warnings.append({"code":"TARGET_REFERENCE_NOT_IN_BASELINE", "message":"Selected SetCode availability is not established by the Dunning baseline; native set resolution and exact approval remain required"})
    blueprint = {"task": contract["task"], "operations": operations, "descriptionLanguage": description_language,
                 "baselineSha256": baseline.archive_sha256, "requestSha256": _digest(request),
                 "resolvedScope": {"taskCode": TASK_CODE}, "explicitDefaults": [],
                 "preservedValues": ["All unspecified fields, details, translations and other plans"],
                 "prerequisites": [{"contract":"six conditional source/reference contracts", "liveTargetValuesVerified":False}],
                 "warnings": warnings, "evidenceUnresolvedUpdateOverrides": overrides or [],
                 "contractSha256":_digest({key:contract[key] for key in ("task","package","normalization")}),
                 "offlineOnly":True, "liveQualified":False}
    blueprint["designSha256"] = _digest(blueprint)
    requirements = [{"id": operation["id"], "requirement": operation}
                    for operation in operations]
    return blueprint, copy.deepcopy(blueprint), requirements


def _expected(contract, baseline_path, blueprint_path, requirements_path):
    _domain_guard(contract, "preparation")
    baseline = _read_package(baseline_path, contract)
    blueprint, requirements = _json_input(blueprint_path), _json_input(requirements_path)
    unsigned = {key: value for key, value in blueprint.items() if key != "designSha256"}
    if blueprint.get("task") != contract["task"] or blueprint.get("baselineSha256") != baseline.archive_sha256 or blueprint.get("designSha256") != _digest(unsigned):
        raise AdapterError("Dunning blueprint task, baseline or design binding changed")
    if blueprint.get("contractSha256") != _digest({key:contract[key] for key in ("task","package","normalization")}):
        raise AdapterError("Dunning descriptor changed after the reviewed design")
    if blueprint["operations"] != _canonical_operations(contract, blueprint["operations"]):
        raise AdapterError("Dunning blueprint contains noncanonical typed values")
    expected_requirements = [{"id": operation["id"], "requirement": operation}
                             for operation in blueprint["operations"]]
    if requirements != expected_requirements:
        raise AdapterError("Dunning requirements differ from the exact design")
    notices = [warning for warning in blueprint.get("warnings", [])
               if isinstance(warning, dict) and warning.get("code") == "DUNNING_LEVEL_TRANSPORT_ONLY"]
    if notices != _dunning_level_notices(blueprint["operations"]):
        raise AdapterError("DunningLevel requires its exact immutable-preview transport-only notice")
    copy_notices = [warning for warning in blueprint.get("warnings", [])
                    if isinstance(warning, dict) and warning.get("code") == "INCLUDE_TRX_COPY_LITERAL"]
    if copy_notices != _invoice_copy_notices(blueprint["operations"]):
        raise AdapterError("IncludeTrxCopy requires its exact immutable-preview literal notice")
    provenance_notices = [warning for warning in blueprint.get("warnings", [])
                          if isinstance(warning, dict) and warning.get("code") == "DUNNING_SOURCE_LANGUAGE_UPDATE"]
    if provenance_notices != _source_language_notices(baseline, blueprint["operations"]):
        raise AdapterError("Dunning SourceLang requires its exact immutable-preview provenance notice")
    for override in blueprint.get("evidenceUnresolvedUpdateOverrides", []):
        matches = [warning for warning in blueprint.get("warnings", []) if isinstance(warning, dict)
                   and warning.get("code") == "EVIDENCE_UNRESOLVED_UPDATE_OVERRIDE"
                   and warning.get("operationId") == override["operationId"] and warning.get("entity") == override["entity"]
                   and warning.get("fields") == override["fields"] and warning.get("message") == override["uncertaintyAcknowledgement"]]
        if len(matches) != 1:
            raise AdapterError("Dunning governed update requires its exact immutable-preview warning")
    return baseline, blueprint, requirements, _dunning_rows(contract, baseline, blueprint["operations"], blueprint.get("evidenceUnresolvedUpdateOverrides", []), blueprint.get("descriptionLanguage"))


def _template(contract, template_path, baseline):
    template = _read_package(template_path, contract)
    if any(template.rows.values()) or template.metadata["ProcessRelease"] != baseline.metadata["ProcessRelease"]:
        raise AdapterError("Dunning template must be empty and match the baseline release")
    return template


def build_candidate(contract, template_path, baseline_path, blueprint_path, requirements_path, output_path):
    baseline, blueprint, requirements, rows = _expected(contract, baseline_path, blueprint_path, requirements_path)
    template = _template(contract, template_path, baseline)
    if not any(rows.values()):
        return {'status': 'NO_OP', 'candidateCreated': False, 'liveQualified': False,
                'message': 'All requested Dunning values are already satisfied; no candidate was written.'}
    _write_candidate(template_path, baseline_path, contract, rows, output_path)
    report = validate_candidate(contract, template_path, baseline_path, blueprint_path, requirements_path, output_path)
    report.update(templateSha256=template.archive_sha256, baselineSha256=baseline.archive_sha256,
                  memberInventory=baseline.member_names, rowCounts={name: len(value) for name, value in rows.items()},
                  schemaFingerprint=contract["package"]["schemaFingerprint"], businessSummary=blueprint["operations"])
    return report


def validate_candidate(contract, template_path, baseline_path, blueprint_path, requirements_path, package_path):
    baseline, blueprint, requirements, rows = _expected(contract, baseline_path, blueprint_path, requirements_path)
    template = _template(contract, template_path, baseline)
    candidate = _read_package(package_path, contract)
    if candidate.rows != rows or candidate.raw_metadata != baseline.raw_metadata:
        raise AdapterError("Dunning candidate differs from exact requested aggregate or baseline metadata")
    return {"status": "PASS", "task": contract["task"], "candidateSha256": candidate.archive_sha256,
            "designSha256": _blueprint_identity(blueprint), "runtimeDesignSha256": blueprint["designSha256"],
            "baselineSha256": baseline.archive_sha256, "templateSha256": template.archive_sha256,
            "requirementIds": [row["id"] for row in requirements],
            "errors": [], "warnings": blueprint["warnings"],
            "unresolvedWarnings": [row for row in blueprint["warnings"]
                                   if row["code"] != "OFFLINE_ONLY"
                                   and row["code"] not in DISCLOSURE_NOTICE_CODES],
            "offlineOnly":True, "liveQualified":False, "requiresNativeValidationAndApproval":True}


def determinism_check(contract, template_path, baseline_path, blueprint_path, requirements_path):
    with tempfile.TemporaryDirectory() as raw:
        root = Path(raw).resolve()
        reports = [build_candidate(contract, template_path, baseline_path, blueprint_path,
                                   requirements_path, root / name)
                   for name in ("candidate-a.zip", "candidate-b.zip")]
        if any(report['status'] == 'NO_OP' for report in reports):
            if not all(report['status'] == 'NO_OP' for report in reports) or any(root.glob('*.zip')):
                raise AdapterError('Dunning repeated-build no-op outcome differs or created a candidate')
            return {'status': 'NO_OP', 'candidateCreated': False, 'identicalOutcome': True,
                    'comparisonKind': 'repeated-no-candidate-outcome', 'offlineOnly': True, 'liveQualified': False}
        if reports[0]["candidateSha256"] != reports[1]["candidateSha256"]:
            raise AdapterError("Dunning repeated-build bytes differ")
        return {"status": "PASS", "candidateSha256": reports[0]["candidateSha256"],
                "firstSha256": reports[0]["candidateSha256"],
                "secondSha256": reports[1]["candidateSha256"], "identicalBytes": True,
                "offlineOnly": True, "liveQualified": False}


def reconcile(contract, baseline_path, candidate_path, blueprint_path, requirements_path, export_path):
    baseline, blueprint, requirements, selected = _expected(contract, baseline_path, blueprint_path, requirements_path)
    candidate, exported = _read_package(candidate_path, contract), _read_package(export_path, contract)
    if exported.metadata["ProcessRelease"] != baseline.metadata["ProcessRelease"]:
        raise AdapterError("Dunning readback release differs from the baseline")
    if candidate.rows != selected or candidate.raw_metadata != baseline.raw_metadata:
        raise AdapterError("Dunning candidate drift before reconciliation")
    selected_names = {row["Name"] for row in selected[ENTITIES[0]]}
    mismatches, comparisons = [], []
    expected_plans = {row["Name"]: row for row in [*baseline.rows[ENTITIES[0]], *selected[ENTITIES[0]]]}
    actual_plans = {row["Name"]: row for row in exported.rows[ENTITIES[0]]}
    for entity in contract["package"]["entities"]:
        name, keys = entity["name"], entity["keyFields"]
        def index(values, plans):
            result = {}
            for row in values:
                key = _portable_key(entity, row)
                if name == ENTITIES[1] and plans.get(row["IEX_DUNNING_PLAN.Name"], {}).get("AgedStagedFlag") == "S" and not row["BucketName"] and not row["BucketSequenceNum"]:
                    key = (row["IEX_DUNNING_PLAN.Name"], key[keys.index("StageNumber")], "", "", "")
                if key in result:
                    raise AdapterError("Duplicate Dunning persisted business identity")
                result[key] = row
            return result
        expected = index(baseline.rows[name], expected_plans)
        expected.update(index(selected[name], expected_plans))
        actual = index(exported.rows[name], actual_plans)
        for key, row in expected.items():
            found = actual.get(key)
            if found is None:
                mismatches.append({"entity": name, "key": key, "issue": "missing row"})
                continue
            for field, value in row.items():
                if (name == ENTITIES[1] and field == "SetCode" and not row["BucketName"] and not row["BucketSequenceNum"] and
                        expected_plans.get(row["IEX_DUNNING_PLAN.Name"], {}).get("AgedStagedFlag") == "S" and found[field] == ""):
                    if value:
                        comparisons.append({"entity":name, "field":field, "candidateValue":value, "exportValue":"", "rule":"Source VO joins SetCode through the optional aging context; staged export projection may be blank. This does not independently verify hidden detail SetId."})
                    continue
                if field not in entity["auditFields"] and value and found[field] and entity["types"].get(field) == "date":
                    def calendar(text):
                        if not re.fullmatch(r"[0-9]{4}([-\/])[0-9]{2}\1[0-9]{2}", text):
                            raise AdapterError("Unqualified Dunning export calendar-date syntax")
                        return date.fromisoformat(text.replace("/", "-"))
                    if calendar(value) == calendar(found[field]):
                        if value != found[field]:
                            comparisons.append({"entity":name,"field":field,"candidateValue":value,"exportValue":found[field],"rule":"Metadata date; identical strict Gregorian calendar date"})
                        continue
                if field in keys and entity["types"].get(field) in {"int", "integer", "long"} and value != found[field]:
                    position = keys.index(field)
                    if _portable_key(entity, row)[position] == _portable_key(entity, found)[position]:
                        comparisons.append({"entity":name,"field":field,"candidateValue":value,"exportValue":found[field],"rule":"Source numeric key type; identical bounded integer value, blank remains distinct from zero"})
                        continue
                if field not in entity["auditFields"] and found[field] != value:
                    mismatches.append({"entity": name, "key": key, "field": field})
        for key, row in actual.items():
            parent = row["Name"] if name == ENTITIES[0] else row["IEX_DUNNING_PLAN.Name"]
            if key not in expected and parent in selected_names:
                mismatches.append({"entity": name, "key": key, "issue": "unexpected selected-aggregate row"})
    return {"status": "FAIL" if mismatches else "PASS", "task": contract["task"],
            "candidateSha256": candidate.archive_sha256, "exportSha256": exported.archive_sha256,
            "baselineSha256": baseline.archive_sha256,
            "requirementMatrix": [{"id": row["id"], "status": "FAIL" if mismatches else "PASS",
                                   "passed": not bool(mismatches)}
                                  for row in requirements],
            "mismatchCount": len(mismatches), "mismatches": mismatches, "typedAndProjectionComparisons":comparisons,
            "verificationKind":"artifact-comparison", "liveQualified":False}


def make_rollback(contract, template_path, before_path, current_path, forward_path,
                  blueprint_output, requirements_output, output_path):
    _domain_guard(contract, "preparation")
    before, current = _read_package(before_path, contract), _read_package(current_path, contract)
    forward = _json_input(forward_path)
    unsigned = {key: value for key, value in forward.items() if key != "designSha256"}
    if forward.get("task") != contract["task"] or forward.get("baselineSha256") != before.archive_sha256 or forward.get("designSha256") != _digest(unsigned):
        raise AdapterError("Dunning forward design binding changed")
    if any(operation["action"] != "update" for operation in forward["operations"]):
        raise AdapterError("Dunning create rollback requires a separately qualified removal contract")
    expected = _dunning_rows(contract, before, forward["operations"], forward.get("evidenceUnresolvedUpdateOverrides", []), forward.get("descriptionLanguage"))
    selected_names = {row["Name"] for row in expected[ENTITIES[0]]}
    for entity in contract["package"]["entities"]:
        name = entity["name"]
        def business(values):
            result = []
            for row in values:
                keys = dict(zip(entity["keyFields"], _portable_key(entity, row)))
                result.append(tuple((field, keys.get(field, row[field])) for field in entity["headers"]
                                    if field not in entity["auditFields"]))
            return sorted(result)
        selected_current = [row for row in current.rows[name]
                            if (row["Name"] if name == ENTITIES[0] else row["IEX_DUNNING_PLAN.Name"]) in selected_names]
        if business(selected_current) != business(expected[name]):
            raise AdapterError("Dunning current selected aggregate drifted; no automatic rollback")
    operations = []
    for operation in forward["operations"]:
        entity = next(item for item in contract["package"]["entities"] if item["name"] == operation["entity"])
        original, = [row for row in before.rows[operation["entity"]]
                     if _portable_key(entity, row) == _portable_key(entity, operation["targetKey"])]
        values = {field: original[field] for field in operation["values"]}
        for field, value in values.items():
            if value and entity["types"].get(field) == "date" and re.fullmatch(r"[0-9]{4}/[0-9]{2}/[0-9]{2}", value):
                values[field] = date.fromisoformat(value.replace("/", "-")).isoformat()
        operations.append({**operation, "id": "rollback-" + operation["id"], "values":values})
    blueprint, _, requirements = _blueprint(contract, current, {"forwardDesignSha256": _blueprint_identity(forward)}, operations, description_language=forward.get("descriptionLanguage"))
    blueprint["rollbackOfDesignSha256"] = _blueprint_identity(forward)
    blueprint["designSha256"] = _digest({key: value for key, value in blueprint.items() if key != "designSha256"})
    _write_json(blueprint_output, blueprint)
    _write_json(requirements_output, requirements)
    return build_candidate(contract, template_path, current_path, blueprint_output, requirements_output, output_path)


def _write_candidate(template_path, baseline_path, contract, rows, path):
    _domain_guard(contract, "preparation")
    # Match the native helper's inspected-package interface while rereading the
    # actual sources. Cached rows/metadata never bypass source identity checks.
    def source(value):
        if not isinstance(value, SimpleNamespace):
            return value
        actual = _read_package(value.source_path, contract)
        if actual.archive_sha256 != value.archive_sha256:
            raise AdapterError("Dunning inspected package changed before writing")
        return value.source_path
    template_path, baseline_path = source(template_path), source(baseline_path)
    baseline = _read_package(baseline_path, contract)
    template = _read_package(template_path, contract)
    if template.metadata["ProcessRelease"] != baseline.metadata["ProcessRelease"]:
        raise AdapterError("Dunning writer source release mismatch")
    buffer = _PackageOutput()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_STORED) as archive:
        for entity in contract["package"]["entities"]:
            content = _PackageOutput(source="Dunning generated CSV")
            class CsvOutput:
                def write(self, text):
                    content.write(text.encode("utf-8"))
            writer = csv.writer(CsvOutput(), lineterminator="\n")
            writer.writerow(entity["headers"])
            writer.writerows([[row[field] for field in entity["headers"]] for row in rows[entity["name"]]])
            archive.writestr(zipfile.ZipInfo(entity["member"], (1980, 1, 1, 0, 0, 0)), content.getvalue())
        archive.writestr(zipfile.ZipInfo(contract["package"]["metadataMember"], (1980, 1, 1, 0, 0, 0)), baseline.raw_metadata)
    # Validate exact task members, actual decoded sizes and checksums before writing.
    with _package_archive(buffer.getvalue(), {contract["package"]["metadataMember"], *(entity["member"] for entity in contract["package"]["entities"])}) as generated:
        for member in generated.namelist():
            _member_bytes(generated, buffer.getvalue(), member)
    content = buffer.getvalue()
    with Path(path).open("xb") as stream:
        stream.write(content)


def _write_json(path, value):
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("x", encoding="utf-8") as stream:
            stream.write(json.dumps(value, indent=2, sort_keys=True) + "\n")
    except OSError as error:
        raise AdapterError("Cannot create new Dunning report") from error


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("manifest", "normalize", "build", "validate", "determinism", "rollback", "reconcile"):
        item = sub.add_parser(command)
        item.add_argument("--contract", type=Path, default=TASK_ROOT / "e2e-adapter.json")
        item.add_argument("--report", type=Path)
        if command == "manifest":
            item.add_argument("--package", type=Path, required=True)
            item.add_argument("--environment", required=True)
            item.add_argument("--base-url", required=True)
            item.add_argument("--template-only", choices=("true", "false"), required=True)
        else:
            fields = {
                "normalize": ("baseline", "request", "design", "blueprint-output", "preview-output", "requirements-output"),
                "build": ("template", "baseline", "blueprint", "requirements", "output"),
                "validate": ("template", "baseline", "blueprint", "requirements", "package"),
                "determinism": ("template", "baseline", "blueprint", "requirements"),
                "rollback": ("template", "before", "current", "forward-blueprint", "blueprint-output", "requirements-output", "output"),
                "reconcile": ("baseline", "candidate", "blueprint", "requirements", "export")}[command]
            for name in fields:
                item.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args(argv)
    if args.command == "manifest":
        args.template_only = args.template_only == "true"
    return args


def main(argv=None):
    args = parse_args(argv)
    try:
        contract = _load_contract(args.contract)
        if args.command == "manifest":
            result = normalized_manifest(contract, args.package, args.environment, args.base_url, args.template_only)
        elif args.command == "normalize":
            blueprint, preview, requirements = normalize_design(contract, args.baseline, args.request, args.design)
            for path, value in ((args.blueprint_output, blueprint), (args.preview_output, preview),
                                (args.requirements_output, requirements)):
                _write_json(path, value)
            result = {"status": "PASS", "task": contract["task"], "designSha256": _blueprint_identity(blueprint),
                      "runtimeDesignSha256": blueprint["designSha256"]}
        elif args.command in {"build", "validate", "determinism"}:
            arguments = (contract, args.template, args.baseline, args.blueprint, args.requirements)
            if args.command == "build":
                result = build_candidate(*arguments, args.output)
            elif args.command == "validate":
                result = validate_candidate(*arguments, args.package)
            else:
                result = determinism_check(*arguments)
        elif args.command == "reconcile":
            result = reconcile(contract, args.baseline, args.candidate, args.blueprint, args.requirements, args.export)
        else:
            result = make_rollback(contract, args.template, args.before, args.current,
                                   args.forward_blueprint, args.blueprint_output, args.requirements_output, args.output)
        if args.report:
            _write_json(args.report, result)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0 if result["status"] in {"COMPLETED", "PASS", "NO_OP"} else 2
    except (AdapterError, OSError, ValueError, KeyError, TypeError, ElementTree.ParseError) as error:
        result = {"schemaVersion": SCHEMA_VERSION, "status": "FAIL",
                  "errors": [{"code": "ADAPTER_ERROR", "message": str(error)}]}
        if args.report:
            try:
                _write_json(args.report, result)
            except AdapterError:
                pass
        print(json.dumps(result, sort_keys=True), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
