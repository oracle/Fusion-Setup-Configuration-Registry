#!/usr/bin/env python3
"""Validate and inventory native Benefits Plan Copy export packages."""

from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import time
from typing import Any
import xml.etree.ElementTree as ET
import zipfile
import zlib


MAX_OUTER_MEMBERS = 256
MAX_OUTER_UNCOMPRESSED_BYTES = 250 * 1024 * 1024
MAX_INNER_UNCOMPRESSED_BYTES = 100 * 1024 * 1024
MAX_INNER_MEMBERS = 8
# Count outer ZIP output (including batch ZIP bytes) and all inner XML output.
MAX_TOTAL_UNCOMPRESSED_BYTES = 250 * 1024 * 1024
MAX_COMPRESSION_RATIO = 1000
# Cooperative CPU checks between bounded decompression/XML chunks.
MAX_VALIDATION_CPU_SECONDS = 30
READ_CHUNK_BYTES = 64 * 1024
MAX_XML_DEPTH = 128
MAX_XML_ELEMENTS = 1_000_000
REQUIRED_MEMBERS = {"MIGRATOR_PROPERTIES.xml", "checksum.txt"}
SUPPORT_OBJECT_TYPES = {"PlanCopyMap", "BenIntegrationKeyMap"}
CHECKSUM_PATTERN = re.compile(r"[0-9A-Fa-f]{128}")
REPORT_ROW_PATTERN = re.compile(r"^(.+?)\s+-\s+(\d+)\s*$")


class PackageValidationError(ValueError):
    """The supplied ZIP is not an internally consistent native plan package."""


class _ValidationBudget:
    def __init__(self) -> None:
        self.remaining = MAX_TOTAL_UNCOMPRESSED_BYTES
        self.started = time.process_time()

    def check(self) -> None:
        if time.process_time() - self.started > MAX_VALIDATION_CPU_SECONDS:
            raise PackageValidationError("Plan Copy ZIP exceeded its validation CPU budget.")

    def admit(self, size: int) -> None:
        self.check()
        if size > self.remaining:
            raise PackageValidationError("Plan Copy ZIP exceeds its cumulative expanded-byte budget.")


def _local_name(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def _safe_member_name(name: str, description: str) -> None:
    path = PurePosixPath(name)
    if (
        not name
        or "\\" in name
        or name.startswith("/")
        or any(part in {"", ".", ".."} for part in path.parts)
    ):
        raise PackageValidationError(f"Unsafe {description} member path: {name!r}.")


def _validate_infos(
    infos: list[zipfile.ZipInfo],
    *,
    description: str,
    maximum_members: int,
    maximum_uncompressed_bytes: int,
) -> None:
    if not infos:
        raise PackageValidationError(f"{description} must not be empty.")
    if len(infos) > maximum_members:
        raise PackageValidationError(
            f"{description} has {len(infos)} members; maximum is {maximum_members}."
        )
    names = [item.filename for item in infos]
    duplicates = sorted(name for name, count in Counter(names).items() if count > 1)
    if duplicates:
        raise PackageValidationError(
            f"{description} contains duplicate member(s): {', '.join(duplicates)}."
        )
    total_size = 0
    for info in infos:
        _safe_member_name(info.filename, description)
        if info.flag_bits & 0x1:
            raise PackageValidationError(
                f"{description} member is encrypted: {info.filename}."
            )
        mode = (info.external_attr >> 16) & 0o170000
        if mode == stat.S_IFLNK:
            raise PackageValidationError(
                f"{description} member must not be a symbolic link: {info.filename}."
            )
        total_size += info.file_size
        if info.file_size > MAX_COMPRESSION_RATIO * max(1, info.compress_size):
            raise PackageValidationError(
                f"{description} member exceeds the compression ratio limit: {info.filename}."
            )
    if total_size > maximum_uncompressed_bytes:
        raise PackageValidationError(
            f"{description} expands to {total_size} bytes; maximum is "
            f"{maximum_uncompressed_bytes}."
        )


def _open_zip(contents: bytes, description: str, *, maximum_members: int,
              maximum_uncompressed_bytes: int, budget: _ValidationBudget) -> zipfile.ZipFile:
    archive = None
    try:
        archive = zipfile.ZipFile(io.BytesIO(contents))
        infos = archive.infolist()
        _validate_infos(infos, description=description, maximum_members=maximum_members,
                        maximum_uncompressed_bytes=maximum_uncompressed_bytes)
        budget.admit(sum(info.file_size for info in infos))
        return archive
    except PackageValidationError:
        if archive is not None:
            archive.close()
        raise
    except (OSError, zipfile.BadZipFile, RuntimeError) as exc:
        if archive is not None:
            archive.close()
        raise PackageValidationError(f"{description} is not a readable ZIP: {exc}.") from exc


def _read_member(archive: zipfile.ZipFile, member: str | zipfile.ZipInfo,
                 budget: _ValidationBudget) -> bytes:
    info = archive.getinfo(member) if isinstance(member, str) else member
    budget.admit(info.file_size)
    result = bytearray()
    try:
        with archive.open(info) as stream:
            while True:
                budget.check()
                # A one-byte probe detects a budget/declared-size overrun without
                # allocating an unrestricted decompressed member.
                allowance = min(budget.remaining, info.file_size - len(result))
                chunk = stream.read(min(READ_CHUNK_BYTES, allowance + 1))
                budget.check()
                if not chunk:
                    break
                if len(chunk) > allowance:
                    raise PackageValidationError(
                        f"{info.filename} exceeds its expanded-byte budget."
                    )
                budget.remaining -= len(chunk)
                result.extend(chunk)
    except (OSError, EOFError, zipfile.BadZipFile, RuntimeError, NotImplementedError, zlib.error) as exc:
        raise PackageValidationError(f"Cannot validate ZIP member {info.filename}: {exc}.") from exc
    if len(result) != info.file_size:
        raise PackageValidationError(f"ZIP member size mismatch: {info.filename}.")
    return bytes(result)


def _parse_xml(contents: bytes, budget: _ValidationBudget) -> ET.Element:
    parser = ET.XMLPullParser(events=("start", "end"))
    root = None
    depth = count = 0
    for offset in range(0, len(contents), READ_CHUNK_BYTES):
        budget.check()
        parser.feed(contents[offset:offset + READ_CHUNK_BYTES])
        for event, element in parser.read_events():
            if event == "start":
                if root is None:
                    root = element
                depth += 1
                count += 1
                if depth > MAX_XML_DEPTH or count > MAX_XML_ELEMENTS:
                    raise PackageValidationError("Plan Copy XML exceeds its complexity budget.")
            else:
                depth -= 1
    parser.close()
    budget.check()
    if root is None:
        raise ET.ParseError("empty XML document")
    return root


def _direct_text(element: ET.Element, name: str) -> str:
    for child in list(element):
        if _local_name(child.tag) == name:
            return (child.text or "").strip()
    return ""


def _named_rows(root: ET.Element) -> list[ET.Element]:
    return [element for element in root.iter() if _direct_text(element, "ViewInstanceName")]


def _batch_sequence(contents: bytes, budget: _ValidationBudget) -> list[str]:
    try:
        root = _parse_xml(contents, budget)
    except ET.ParseError as exc:
        raise PackageValidationError(f"MIGRATOR_PROPERTIES.xml is malformed: {exc}.") from exc
    for element in root.iter():
        if _local_name(element.tag) != "void" or element.attrib.get("property") != "batchImportSequence":
            continue
        sequence = [
            (candidate.text or "").strip()
            for candidate in element.iter()
            if _local_name(candidate.tag) == "string" and (candidate.text or "").strip()
        ]
        if not sequence or len(sequence) != len(set(sequence)):
            raise PackageValidationError(
                "MIGRATOR_PROPERTIES.xml has an empty or duplicate batchImportSequence."
            )
        return sequence
    raise PackageValidationError(
        "MIGRATOR_PROPERTIES.xml has no batchImportSequence property."
    )


def _export_report(contents: bytes) -> dict[str, Any]:
    try:
        text = contents.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise PackageValidationError("The Plan Copy export report is not UTF-8 text.") from exc

    def header(label: str) -> str:
        match = re.search(rf"^{re.escape(label)}\s*:\s*(.*?)\s*$", text, re.MULTILINE)
        return match.group(1).strip() if match else ""

    counts: dict[str, int] = {}
    for line in text.splitlines():
        match = REPORT_ROW_PATTERN.match(line)
        if match:
            counts[match.group(1).strip()] = int(match.group(2))
    if not counts:
        raise PackageValidationError("The Plan Copy export report has no object inventory.")
    effective_date = header("Effective Date")
    if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", effective_date):
        raise PackageValidationError(
            "The Plan Copy export report has no valid YYYY-MM-DD Effective Date."
        )
    return {
        "planCopyName": header("Plan Copy Name"),
        "planCopyObject": header("Plan Copy Object"),
        "effectiveDate": effective_date,
        "reportedObjectCounts": counts,
    }


def inspect_plan_package(contents: bytes) -> dict[str, Any]:
    """Validate a native plan export and return approval-safe inventory data."""
    if not contents:
        raise PackageValidationError("Plan Copy ZIP must not be empty.")
    archive_sha256 = hashlib.sha256(contents).hexdigest()
    budget = _ValidationBudget()
    outer = _open_zip(contents, "Plan Copy ZIP", maximum_members=MAX_OUTER_MEMBERS,
                      maximum_uncompressed_bytes=MAX_OUTER_UNCOMPRESSED_BYTES, budget=budget)
    try:
        infos = outer.infolist()
        names = {info.filename for info in infos}
        missing = sorted(REQUIRED_MEMBERS - names)
        if missing:
            raise PackageValidationError(
                f"Plan Copy ZIP is missing required member(s): {', '.join(missing)}."
            )
        log_names = sorted(name for name in names if name.endswith(".log"))
        if len(log_names) != 1:
            raise PackageValidationError("Plan Copy ZIP must contain exactly one export .log file.")

        sequence = _batch_sequence(_read_member(outer, "MIGRATOR_PROPERTIES.xml", budget), budget)
        expected_batches = [f"{name}/1_BATCH.zip" for name in sequence]
        actual_batches = sorted(name for name in names if name.endswith("/1_BATCH.zip"))
        if set(actual_batches) != set(expected_batches):
            missing_batches = sorted(set(expected_batches) - set(actual_batches))
            extra_batches = sorted(set(actual_batches) - set(expected_batches))
            raise PackageValidationError(
                "Batch layout does not match MIGRATOR_PROPERTIES.xml; "
                f"missing={missing_batches}, extra={extra_batches}."
            )
        extras = sorted(names - set(expected_batches) - REQUIRED_MEMBERS - set(log_names))
        if extras:
            raise PackageValidationError(
                f"Plan Copy ZIP has undeclared outer member(s): {', '.join(extras)}."
            )
        checksum = _read_member(outer, "checksum.txt", budget).decode("ascii", errors="strict").strip()
        if not CHECKSUM_PATTERN.fullmatch(checksum):
            raise PackageValidationError("checksum.txt must contain one SHA-512-shaped value.")

        object_counts: Counter[str] = Counter()
        batches: list[dict[str, Any]] = []
        plan_names: list[str] = []
        for object_type in sequence:
            batch_name = f"{object_type}/1_BATCH.zip"
            inner = _open_zip(_read_member(outer, batch_name, budget), batch_name,
                              maximum_members=MAX_INNER_MEMBERS,
                              maximum_uncompressed_bytes=MAX_INNER_UNCOMPRESSED_BYTES,
                              budget=budget)
            try:
                inner_infos = inner.infolist()
                xml_infos = [item for item in inner_infos if not item.is_dir()]
                if len(xml_infos) != 1 or not xml_infos[0].filename.endswith(".xml"):
                    raise PackageValidationError(
                        f"{batch_name} must contain exactly one XML member."
                    )
                try:
                    for info in inner_infos:
                        if info.is_dir():
                            _read_member(inner, info, budget)
                    root = _parse_xml(_read_member(inner, xml_infos[0], budget), budget)
                except ET.ParseError as exc:
                    raise PackageValidationError(
                        f"{batch_name}/{xml_infos[0].filename} is malformed XML: {exc}."
                    ) from exc
                rows = _named_rows(root)
                batch_counts = Counter(_direct_text(row, "ViewInstanceName") for row in rows)
                object_counts.update(batch_counts)
                if object_type == "Plan":
                    for row in rows:
                        if _direct_text(row, "ViewInstanceName") == "Plan":
                            name = _direct_text(row, "Name") or _direct_text(row, "PlanName")
                            if name and name not in plan_names:
                                plan_names.append(name)
                batches.append(
                    {
                        "objectType": object_type,
                        "member": batch_name,
                        "xmlMember": xml_infos[0].filename,
                        "xmlRoot": _local_name(root.tag),
                        "rowCount": sum(batch_counts.values()),
                    }
                )
            finally:
                inner.close()

        if object_counts.get("Plan", 0) < 1:
            raise PackageValidationError("Plan/1_BATCH.zip contains no Plan row.")
        program_objects = sorted(
            name for name, count in object_counts.items()
            if count > 0 and "program" in name.casefold()
        )
        if program_objects:
            raise PackageValidationError(
                "Program setup rows are not supported by this plan-only workflow: "
                + ", ".join(program_objects) + "."
            )
        report = _export_report(_read_member(outer, log_names[0], budget))
        mismatches: list[dict[str, Any]] = []
        reported_counts = report["reportedObjectCounts"]
        # Reports may omit mapping/support rows, but every payload type must
        # appear. Explicit zero rows remain valid for empty object types.
        inventory_types = (set(object_counts) - SUPPORT_OBJECT_TYPES) | set(reported_counts)
        for object_type in sorted(inventory_types):
            reported = reported_counts.get(object_type)
            actual = object_counts.get(object_type, 0)
            if actual != reported:
                mismatches.append(
                    {"objectType": object_type, "reported": reported, "actual": actual}
                )

        for mismatch in mismatches:
            raise PackageValidationError(
                "Export-report inventory mismatch for "
                f"{mismatch['objectType']}: report={mismatch['reported']}, "
                f"package={mismatch['actual']}."
            )

        package_observed_counts = {
            key: count
            for key, count in sorted(object_counts.items())
            if key not in SUPPORT_OBJECT_TYPES
        }
        budget.check()
        return {
            "packageKind": "benefits-plan-configuration",
            "componentObjectType": "PLN",
            "archiveSha256": archive_sha256,
            "batchCount": len(batches),
            "nonEmptyBatchCount": sum(1 for item in batches if item["rowCount"] > 0),
            "setupObjectCount": sum(package_observed_counts.values()),
            "setupObjectTypeCount": len(package_observed_counts),
            "setupObjectCounts": dict(package_observed_counts),
            "objectCountSource": "package XML",
            "packageObservedObjectCount": sum(package_observed_counts.values()),
            "packageObservedObjectCounts": package_observed_counts,
            "planCount": object_counts["Plan"],
            "planNames": plan_names,
            "planCopyMappingCount": object_counts["PlanCopyMap"],
            "integrationKeyMappingCount": object_counts["BenIntegrationKeyMap"],
            "checksumManifestPresent": True,
            "exportReportName": log_names[0],
            "batches": batches,
            **report,
        }
    finally:
        outer.close()


def inspect_path(path: Path) -> tuple[Path, bytes, dict[str, Any]]:
    try:
        resolved = path.resolve(strict=True)
        if not resolved.is_file() or resolved.suffix.casefold() != ".zip":
            raise OSError
        contents = resolved.read_bytes()
    except OSError as exc:
        raise PackageValidationError(f"Plan Copy ZIP is unreadable: {path}.") from exc
    return resolved, contents, inspect_plan_package(contents)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--zip", required=True, type=Path)
    args = parser.parse_args(argv)
    try:
        resolved, _contents, summary = inspect_path(args.zip)
        print(json.dumps({"archivePath": str(resolved), **summary}, indent=2, sort_keys=True))
        return 0
    except PackageValidationError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
