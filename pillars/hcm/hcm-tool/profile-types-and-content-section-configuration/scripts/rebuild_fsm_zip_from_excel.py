#!/usr/bin/env python3
"""Validate an unchanged FSM workbook view and restore its source ZIP bytes."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import shutil
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path, PurePosixPath

sys.path.insert(0, str(Path(__file__).resolve().parent))
import profile_input_limits as input_limits


METADATA_MEMBER = "ASM_SETUP_CSV_METADATA.xml"
REQUIRED_CSV_MEMBERS = (
    "HRT_PROFILE_TYPES_B.csv",
    "ORA_HRT_PROFILE_TYPE_RELS.csv",
    "ORA_HRT_PROFILE_TYPE_SECTIONS.csv",
    "ORA_HRT_PROFILE_TYPE_SUMM_TEXT.csv",
    "HRT_PROFILE_TYPES_B_TRANSLATION.csv",
    "ORA_HRT_PROFILE_TYPE_CONTENT_SOURCE.csv",
    "ORA_HRT_PROFILE_TYPE_SECTION_PROPS.csv",
    "ORA_HRT_PROFILE_TYPE_SUBSCRIBER_PROFILE_TYPE_SECTION_PROP.csv",
    "ORA_TALENT_PROFILE_TYPE_SECTION_QUALIFIER_SET.csv",
    "ORA_HRT_PROFILE_TYPE_SECTIONS_TRANSLATION.csv",
    "ORA_HRT_PROFILE_TYPE_SUMM_TEXT_TRANSLATION.csv",
    "ORA_TALENT_PROFILE_TYPE_SECTION_QUALIFIER.csv",
    "ORA_HRT_PROFILE_TYPE_SECTION_PROPS_TRANSLATION.csv",
    "ORA_HRT_PROFILE_TYPE_SUBSCRIBER_PROFILE_TYPE_SECTION_PROP_TRANSLATION.csv",
    "ORA_TALENT_PROFILE_TYPE_SECTION_QUALIFIER_SET_TRANSLATION.csv",
    "ORA_TALENT_PROFILE_TYPE_SECTION_QUALIFIER_TRANSLATION.csv",
)
MAIN_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
DOC_REL_NS = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
PKG_REL_NS = "{http://schemas.openxmlformats.org/package/2006/relationships}"


class RoundTripError(ValueError):
    """Raised when workbook provenance or content cannot be trusted."""


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def _column_index(reference: str) -> int:
    try:
        return input_limits.coordinates(reference)[1] - 1
    except ValueError as error:
        raise RoundTripError(str(error)) from error


def _read_workbook_sheets(workbook_path: Path) -> dict[str, list[list[str]]]:
    try:
        archive = input_limits.open_archive(workbook_path, RoundTripError)
    except (OSError, zipfile.BadZipFile) as error:
        raise RoundTripError(f"Unreadable XLSX workbook: {error}") from error
    with archive:
        try:
            workbook = input_limits.xml(archive, "xl/workbook.xml")
            relationships = input_limits.xml(archive, "xl/_rels/workbook.xml.rels")
        except (KeyError, ET.ParseError) as error:
            raise RoundTripError(f"Invalid XLSX workbook structure: {error}") from error
        shared_strings: list[str] = []
        if "xl/sharedStrings.xml" in archive.namelist():
            try:
                shared = input_limits.xml(archive, "xl/sharedStrings.xml")
            except ET.ParseError as error:
                raise RoundTripError(f"Invalid shared strings XML: {error}") from error
            shared_strings = [
                "".join(node.text or "" for node in item.findall(f".//{MAIN_NS}t"))
                for item in shared.findall(f"{MAIN_NS}si")
            ]
        targets = {
            relationship.get("Id"): relationship.get("Target")
            for relationship in relationships.findall(f"{PKG_REL_NS}Relationship")
        }
        result: dict[str, list[list[str]]] = {}
        total_cells = 0
        for sheet in workbook.findall(f".//{MAIN_NS}sheet"):
            name = sheet.get("name", "")
            relationship_id = sheet.get(f"{DOC_REL_NS}id")
            target = targets.get(relationship_id)
            if not name or not target:
                raise RoundTripError("Workbook contains a sheet without a valid name or relationship.")
            member = target.lstrip("/")
            if not member.startswith("xl/"):
                member = f"xl/{member}"
            try:
                root = input_limits.xml(archive, member)
            except (KeyError, ET.ParseError) as error:
                raise RoundTripError(f"Cannot read worksheet {name!r}: {error}") from error
            if name in result:
                raise RoundTripError("Duplicate worksheet name.")
            indexed_rows: dict[int, list[str]] = {}
            for sequential_row, row_element in enumerate(root.findall(f".//{MAIN_NS}row")):
                try:
                    row_number = input_limits.row_number(row_element.get("r", sequential_row + 1))
                except ValueError as error:
                    raise RoundTripError(str(error)) from error
                if row_number - 1 in indexed_rows:
                    raise RoundTripError("Duplicate worksheet row.")
                cells: dict[int, str] = {}
                for sequential, cell in enumerate(row_element.findall(f"{MAIN_NS}c")):
                    if cell.find(f"{MAIN_NS}f") is not None:
                        raise RoundTripError(f"Formula cell is not allowed in mapped FSM sheet {name!r}.")
                    column = _column_index(cell.get("r", "")) if cell.get("r") else sequential
                    if cell.get("r"):
                        if input_limits.coordinates(cell.get("r"))[0] != row_number:
                            raise RoundTripError("Cell reference differs from its worksheet row.")
                    if column >= 256 or column in cells:
                        raise RoundTripError("Excessive or duplicate worksheet column.")
                    cell_type = cell.get("t")
                    if cell_type == "inlineStr":
                        value = "".join(node.text or "" for node in cell.findall(f".//{MAIN_NS}t"))
                    else:
                        raw = cell.findtext(f"{MAIN_NS}v", default="")
                        if cell_type == "s" and raw:
                            try:
                                value = shared_strings[int(raw)]
                            except (ValueError, IndexError) as error:
                                raise RoundTripError(f"Invalid shared string in worksheet {name!r}.") from error
                        else:
                            value = raw
                    cells[column] = value
                width = max(cells, default=-1) + 1
                total_cells += width
                if total_cells > input_limits.MAX_DENSE_CELLS:
                    raise RoundTripError("Workbook exceeds the dense output-cell budget.")
                row = [cells.get(index, "") for index in range(width)]
                indexed_rows[row_number - 1] = row
            rows = [indexed_rows.get(index, []) for index in range(max(indexed_rows, default=-1) + 1)]
            while rows and not any(value for value in rows[-1]):
                rows.pop()
            result[name] = rows
        return result


def _workbook_sheets(workbook_path: Path) -> dict[str, list[list[str]]]:
    try:
        return _read_workbook_sheets(workbook_path)
    except (ValueError, KeyError, ET.ParseError) as error:
        raise RoundTripError(str(error)) from error


def _summary_value(rows: list[list[str]], label: str) -> str:
    for row in rows:
        if row and row[0] == label:
            return row[1] if len(row) > 1 else ""
    raise RoundTripError(f"Summary is missing {label!r}.")


def _summary_mapping(rows: list[list[str]]) -> dict[str, str]:
    header_index = next(
        (
            index
            for index, row in enumerate(rows)
            if len(row) >= 2 and row[0] == "Worksheet" and row[1] == "Archive member"
        ),
        None,
    )
    if header_index is None:
        raise RoundTripError("Summary is missing the Worksheet-to-Archive member mapping table.")
    mapping: dict[str, str] = {}
    for row in rows[header_index + 1 :]:
        if not row or not any(row):
            break
        if len(row) < 2 or not row[0] or not row[1]:
            raise RoundTripError("Summary contains an incomplete worksheet mapping row.")
        sheet_name, member = row[0], row[1]
        if sheet_name in mapping or member in mapping.values():
            raise RoundTripError("Summary contains a duplicate worksheet or archive-member mapping.")
        pure_member = PurePosixPath(member)
        if pure_member.name != member or pure_member.suffix.casefold() != ".csv":
            raise RoundTripError(f"Unsafe or unsupported mapped archive member: {member!r}")
        mapping[sheet_name] = member
    return mapping


def _csv_rows(archive: zipfile.ZipFile, member: str) -> list[list[str]]:
    try:
        text = archive.read(member).decode("utf-8-sig")
    except (KeyError, UnicodeDecodeError) as error:
        raise RoundTripError(f"Cannot read source CSV member {member!r}: {error}") from error
    return list(csv.reader(io.StringIO(text, newline="")))


def _normalized_sheet_rows(rows: list[list[str]], width: int) -> list[list[str]]:
    normalized = [row[:width] + [""] * max(0, width - len(row)) for row in rows]
    while normalized and not any(normalized[-1]):
        normalized.pop()
    return normalized


def validate_round_trip(workbook_path: Path, source_zip: Path) -> dict[str, object]:
    if workbook_path.suffix.casefold() != ".xlsx":
        raise RoundTripError("Workbook input must use the .xlsx extension.")
    sheets = _workbook_sheets(workbook_path)
    summary = sheets.get("Summary")
    if summary is None:
        raise RoundTripError("Workbook is missing the Summary worksheet.")
    mapping = _summary_mapping(summary)
    unexpected_sheets = set(sheets) - {"Summary", "FSM Metadata XML", *mapping}
    if unexpected_sheets:
        raise RoundTripError(
            "Workbook contains unexpected worksheets: " + ", ".join(sorted(unexpected_sheets))
        )
    source_hash = _sha256(source_zip)
    if _summary_value(summary, "Source SHA-256").casefold() != source_hash:
        raise RoundTripError("Workbook source SHA-256 does not match the supplied source FSM ZIP.")
    if _summary_value(summary, "Source archive") != source_zip.name:
        raise RoundTripError("Workbook source archive name does not match the supplied source FSM ZIP.")

    try:
        archive = input_limits.open_archive(source_zip, RoundTripError)
    except (OSError, zipfile.BadZipFile) as error:
        raise RoundTripError(f"Unreadable source FSM ZIP: {error}") from error
    with archive:
        members = archive.namelist()
        if members.count(METADATA_MEMBER) != 1:
            raise RoundTripError("Source FSM ZIP must contain exactly one metadata marker.")
        missing = [member for member in REQUIRED_CSV_MEMBERS if member not in members]
        if missing:
            raise RoundTripError("Source FSM ZIP is missing required CSV members: " + ", ".join(missing))
        unexpected_csv = [
            member for member in members
            if member.casefold().endswith(".csv") and member not in REQUIRED_CSV_MEMBERS
        ]
        if unexpected_csv:
            raise RoundTripError(
                "Source FSM ZIP contains unexpected CSV members: " + ", ".join(unexpected_csv)
            )
        if set(mapping.values()) != set(REQUIRED_CSV_MEMBERS):
            raise RoundTripError("Workbook mapping must cover every required FSM CSV member exactly once.")
        for sheet_name, member in mapping.items():
            if sheet_name not in sheets:
                raise RoundTripError(f"Mapped worksheet {sheet_name!r} is missing.")
            source_rows = _csv_rows(archive, member)
            if not source_rows:
                raise RoundTripError(f"Source member {member!r} has no header row.")
            workbook_rows = _normalized_sheet_rows(sheets[sheet_name], len(source_rows[0]))
            if workbook_rows != source_rows:
                raise RoundTripError(
                    f"Worksheet {sheet_name!r} differs from source member {member!r}; "
                    "edited workbooks require the full normalization and validation route."
                )
        metadata_sheet = sheets.get("FSM Metadata XML")
        if not metadata_sheet or not metadata_sheet[0] or metadata_sheet[0][0] != METADATA_MEMBER:
            raise RoundTripError("Workbook is missing the governed FSM Metadata XML worksheet marker.")
        workbook_metadata_lines = [row[0] if row else "" for row in metadata_sheet[2:]]
        while workbook_metadata_lines and workbook_metadata_lines[-1] == "":
            workbook_metadata_lines.pop()
        # The governed workbook view preserves a UTF-8 BOM as the first cell
        # character when the native marker contains one.
        source_metadata_lines = archive.read(METADATA_MEMBER).decode("utf-8").splitlines()
        if workbook_metadata_lines != source_metadata_lines:
            raise RoundTripError("FSM metadata worksheet differs from the source archive marker.")
    return {
        "status": "planned",
        "workbook": str(workbook_path),
        "source_zip": str(source_zip),
        "source_sha256": source_hash,
        "csv_members": len(mapping),
        "byte_identical_output": True,
        "fusion_requests_performed": False,
        "fusion_writes_performed": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate an unchanged Excel view and restore the exact source FSM ZIP bytes."
    )
    parser.add_argument("--workbook", type=Path, required=True)
    parser.add_argument("--source-zip", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    try:
        if args.output.exists():
            raise RoundTripError(f"Output already exists: {args.output}")
        result = validate_round_trip(args.workbook, args.source_zip)
        if args.dry_run:
            print(json.dumps(result, indent=2, sort_keys=True))
            return 0
        args.output.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(args.source_zip, args.output)
        output_hash = _sha256(args.output)
        if output_hash != result["source_sha256"]:
            raise RoundTripError("Output ZIP hash differs from the validated source ZIP.")
        result.update({"status": "created", "output": str(args.output), "output_sha256": output_hash})
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0
    except RoundTripError as error:
        print(json.dumps({"status": "blocked", "failure_class": "input validation", "message": str(error)}, indent=2), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
