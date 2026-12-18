#!/usr/bin/env python3
"""Create a single-profile review workbook from a Fusion FSM task-data export."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import stat
import sys
import tempfile
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, BadZipFile, ZipFile


PARENT_CSV = "PER_DOC_TYPE_SECURITY_PROFILES.csv"
DOCUMENT_TYPES_CSV = "ORA_PER_DOC_TYPE_SEC_PROF_DOC_TYPES.csv"
MAIN_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG_REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
CONTENT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"
XML_NS = "http://www.w3.org/XML/1998/namespace"
MAX_CSV_BYTES = 50 * 1024 * 1024


def _xml_bytes(element: ET.Element) -> bytes:
    namespace = element.tag.partition("}")[0].removeprefix("{")
    ET.register_namespace("", namespace)
    ET.register_namespace("r", REL_NS)
    return ET.tostring(element, encoding="utf-8", xml_declaration=True)


def _read_csv(archive: ZipFile, name: str, required: set[str]) -> list[dict[str, str]]:
    matches = [item for item in archive.infolist() if item.filename == name]
    if len(matches) != 1:
        raise ValueError(f"Expected exactly one {name} member in the Fusion export")
    if matches[0].file_size > MAX_CSV_BYTES:
        raise ValueError(f"{name} exceeds the CSV size limit")
    raw = archive.read(matches[0])
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError(f"{name} is not UTF-8 CSV") from exc
    reader = csv.DictReader(io.StringIO(text, newline=""))
    headers = reader.fieldnames or []
    if len(headers) != len(set(headers)) or not required.issubset(headers):
        raise ValueError(f"{name} has missing or duplicate required columns")
    rows = list(reader)
    if any(None in row or any(value is None for value in row.values()) for row in rows):
        raise ValueError(f"{name} contains a malformed CSV row")
    return rows


def _select_profile(archive: ZipFile, profile_name: str) -> tuple[dict[str, str], list[dict[str, str]]]:
    names = archive.namelist()
    if len(names) != len(set(names)) or archive.testzip() is not None:
        raise ValueError("The Fusion export ZIP has duplicate or damaged members")
    parent_rows = _read_csv(
        archive,
        PARENT_CSV,
        {"Name", "EnabledFlag", "IncludeExcludeFlag", "ViewAllFlag"},
    )
    children = _read_csv(
        archive,
        DOCUMENT_TYPES_CSV,
        {"PER_DOC_TYPE_SECURITY_PROFILES.Name", "DocumentTypeName", "LegislationCode"},
    )
    near_matches = [row for row in parent_rows if row["Name"].casefold() == profile_name.casefold()]
    exact_matches = [row for row in near_matches if row["Name"] == profile_name]
    if len(near_matches) != 1 or len(exact_matches) != 1:
        raise ValueError(f"Profile name {profile_name!r} does not resolve to one exact exported row")
    parent_row = exact_matches[0]
    for field in ("EnabledFlag", "ViewAllFlag"):
        if parent_row[field] not in {"Y", "N"}:
            raise ValueError(f"Unsupported {field} value for {profile_name!r}")
    if parent_row["IncludeExcludeFlag"] not in {"I", "E"}:
        raise ValueError(f"Unsupported IncludeExcludeFlag value for {profile_name!r}")

    selected: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for row in children:
        parent = row["PER_DOC_TYPE_SECURITY_PROFILES.Name"]
        if parent.casefold() == profile_name.casefold() and parent != profile_name:
            raise ValueError("A document-type row has a case-mismatched profile name")
        if parent != profile_name:
            continue
        alternate_parent = row.get("DocumentTypeSecurityProfileName", "")
        if alternate_parent and alternate_parent != profile_name:
            raise ValueError("A document-type row points to a different profile")
        if not row["DocumentTypeName"].strip():
            raise ValueError("A selected document-type row has no name")
        key = (row["DocumentTypeName"], row["LegislationCode"])
        if key in seen:
            raise ValueError("Duplicate document-type and legislation selection")
        seen.add(key)
        selected.append(row)
    return parent_row, selected


def _cell(row: ET.Element, address: str, value: str, *, header: bool = False) -> None:
    if any(ord(character) < 32 and character not in "\t\n\r" for character in value):
        raise ValueError(f"Cell {address} contains an invalid XML control character")
    cell = ET.SubElement(row, f"{{{MAIN_NS}}}c", {"r": address, "t": "inlineStr", "s": "1" if header else "0"})
    inline = ET.SubElement(cell, f"{{{MAIN_NS}}}is")
    text = ET.SubElement(inline, f"{{{MAIN_NS}}}t")
    text.set(f"{{{XML_NS}}}space", "preserve")
    text.text = value


def _worksheet(profile: dict[str, str], children: list[dict[str, str]]) -> bytes:
    headers = ["Profile Name", "Enabled", "View All", "Rule", "Document Type", "Legislation Code"]
    body = [
        [
            profile["Name"],
            "Yes" if profile["EnabledFlag"] == "Y" else "No",
            "Yes" if profile["ViewAllFlag"] == "Y" else "No",
            "Include" if profile["IncludeExcludeFlag"] == "I" else "Exclude",
            child["DocumentTypeName"],
            child["LegislationCode"],
        ]
        for child in children
    ] or [[profile["Name"], "Yes" if profile["EnabledFlag"] == "Y" else "No", "Yes" if profile["ViewAllFlag"] == "Y" else "No", "Include" if profile["IncludeExcludeFlag"] == "I" else "Exclude", "", ""]]
    matrix = [headers, *body]
    root = ET.Element(f"{{{MAIN_NS}}}worksheet")
    ET.SubElement(root, f"{{{MAIN_NS}}}dimension", {"ref": f"A1:F{len(matrix)}"})
    views = ET.SubElement(root, f"{{{MAIN_NS}}}sheetViews")
    view = ET.SubElement(views, f"{{{MAIN_NS}}}sheetView", {"workbookViewId": "0", "showGridLines": "0"})
    ET.SubElement(view, f"{{{MAIN_NS}}}pane", {"ySplit": "1", "topLeftCell": "A2", "activePane": "bottomLeft", "state": "frozen"})
    columns = ET.SubElement(root, f"{{{MAIN_NS}}}cols")
    for index, width in enumerate((21, 12, 12, 14, 26, 20), 1):
        ET.SubElement(columns, f"{{{MAIN_NS}}}col", {"min": str(index), "max": str(index), "width": str(width), "customWidth": "1"})
    data = ET.SubElement(root, f"{{{MAIN_NS}}}sheetData")
    for number, values in enumerate(matrix, 1):
        row = ET.SubElement(data, f"{{{MAIN_NS}}}row", {"r": str(number), "ht": "23" if number == 1 else "20", "customHeight": "1"})
        for index, value in enumerate(values):
            _cell(row, f"{chr(65 + index)}{number}", value, header=number == 1)
    ET.SubElement(root, f"{{{MAIN_NS}}}autoFilter", {"ref": f"A1:F{len(matrix)}"})
    return _xml_bytes(root)


def _styles() -> bytes:
    root = ET.Element(f"{{{MAIN_NS}}}styleSheet")
    fonts = ET.SubElement(root, f"{{{MAIN_NS}}}fonts", {"count": "2"})
    for header in (False, True):
        font = ET.SubElement(fonts, f"{{{MAIN_NS}}}font")
        ET.SubElement(font, f"{{{MAIN_NS}}}sz", {"val": "11"})
        ET.SubElement(font, f"{{{MAIN_NS}}}name", {"val": "Arial"})
        if header:
            ET.SubElement(font, f"{{{MAIN_NS}}}b")
            ET.SubElement(font, f"{{{MAIN_NS}}}color", {"rgb": "FFFFFFFF"})
    fills = ET.SubElement(root, f"{{{MAIN_NS}}}fills", {"count": "3"})
    for pattern in ("none", "gray125"):
        ET.SubElement(fills, f"{{{MAIN_NS}}}fill").append(ET.Element(f"{{{MAIN_NS}}}patternFill", {"patternType": pattern}))
    fill = ET.SubElement(fills, f"{{{MAIN_NS}}}fill")
    pattern = ET.SubElement(fill, f"{{{MAIN_NS}}}patternFill", {"patternType": "solid"})
    ET.SubElement(pattern, f"{{{MAIN_NS}}}fgColor", {"rgb": "FF243B53"})
    ET.SubElement(pattern, f"{{{MAIN_NS}}}bgColor", {"indexed": "64"})
    ET.SubElement(root, f"{{{MAIN_NS}}}borders", {"count": "1"}).append(ET.Element(f"{{{MAIN_NS}}}border"))
    style_xfs = ET.SubElement(root, f"{{{MAIN_NS}}}cellStyleXfs", {"count": "1"})
    ET.SubElement(style_xfs, f"{{{MAIN_NS}}}xf", {"numFmtId": "0", "fontId": "0", "fillId": "0", "borderId": "0"})
    xfs = ET.SubElement(root, f"{{{MAIN_NS}}}cellXfs", {"count": "2"})
    ET.SubElement(xfs, f"{{{MAIN_NS}}}xf", {"numFmtId": "0", "fontId": "0", "fillId": "0", "borderId": "0", "xfId": "0"})
    ET.SubElement(xfs, f"{{{MAIN_NS}}}xf", {"numFmtId": "0", "fontId": "1", "fillId": "2", "borderId": "0", "xfId": "0", "applyFont": "1", "applyFill": "1"})
    cell_styles = ET.SubElement(root, f"{{{MAIN_NS}}}cellStyles", {"count": "1"})
    ET.SubElement(cell_styles, f"{{{MAIN_NS}}}cellStyle", {"name": "Normal", "xfId": "0", "builtinId": "0"})
    return _xml_bytes(root)


def _package(worksheet: bytes) -> dict[str, bytes]:
    content = ET.Element(f"{{{CONTENT_NS}}}Types")
    ET.SubElement(content, f"{{{CONTENT_NS}}}Default", {"Extension": "rels", "ContentType": "application/vnd.openxmlformats-package.relationships+xml"})
    ET.SubElement(content, f"{{{CONTENT_NS}}}Default", {"Extension": "xml", "ContentType": "application/xml"})
    for part, mime in (
        ("/xl/workbook.xml", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"),
        ("/xl/worksheets/sheet1.xml", "application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"),
        ("/xl/styles.xml", "application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"),
    ):
        ET.SubElement(content, f"{{{CONTENT_NS}}}Override", {"PartName": part, "ContentType": mime})
    root_rels = ET.Element(f"{{{PKG_REL_NS}}}Relationships")
    ET.SubElement(root_rels, f"{{{PKG_REL_NS}}}Relationship", {"Id": "rId1", "Type": REL_NS + "/officeDocument", "Target": "xl/workbook.xml"})
    workbook = ET.Element(f"{{{MAIN_NS}}}workbook")
    sheets = ET.SubElement(workbook, f"{{{MAIN_NS}}}sheets")
    ET.SubElement(sheets, f"{{{MAIN_NS}}}sheet", {"name": "Profile", "sheetId": "1", f"{{{REL_NS}}}id": "rId1"})
    book_rels = ET.Element(f"{{{PKG_REL_NS}}}Relationships")
    ET.SubElement(book_rels, f"{{{PKG_REL_NS}}}Relationship", {"Id": "rId1", "Type": REL_NS + "/worksheet", "Target": "worksheets/sheet1.xml"})
    ET.SubElement(book_rels, f"{{{PKG_REL_NS}}}Relationship", {"Id": "rId2", "Type": REL_NS + "/styles", "Target": "styles.xml"})
    return {
        "[Content_Types].xml": _xml_bytes(content),
        "_rels/.rels": _xml_bytes(root_rels),
        "xl/workbook.xml": _xml_bytes(workbook),
        "xl/_rels/workbook.xml.rels": _xml_bytes(book_rels),
        "xl/styles.xml": _styles(),
        "xl/worksheets/sheet1.xml": worksheet,
    }


def _publish_workbook(output: Path, package: dict[str, bytes]) -> None:
    """Atomically publish one workbook without clobbering another path."""
    temporary: Path | None = None
    owned_identity: tuple[int, int] | None = None
    published = False

    def unlink_owned(path: Path) -> None:
        current = path.lstat()
        if stat.S_ISREG(current.st_mode) and (current.st_dev, current.st_ino) == owned_identity:
            path.unlink()

    try:
        with tempfile.NamedTemporaryFile(
            mode="w+b",
            dir=output.parent,
            prefix=f".{output.name}.",
            suffix=".tmp",
            delete=False,
        ) as handle:
            temporary = Path(handle.name)
            owned = os.fstat(handle.fileno())
            owned_identity = (owned.st_dev, owned.st_ino)
            with ZipFile(handle, "w", ZIP_DEFLATED) as workbook:
                for name, content in package.items():
                    workbook.writestr(name, content)
            handle.flush()
            os.fsync(handle.fileno())
            handle.seek(0)
            with ZipFile(handle) as check:
                if check.testzip() is not None:
                    raise ValueError("Generated XLSX failed ZIP integrity check")
        current = temporary.lstat()
        if not stat.S_ISREG(current.st_mode) or (current.st_dev, current.st_ino) != owned_identity:
            raise OSError("Generated XLSX temporary file changed during creation")
        os.link(temporary, output, follow_symlinks=False)
        published = True
        current = output.lstat()
        if not stat.S_ISREG(current.st_mode) or (current.st_dev, current.st_ino) != owned_identity:
            raise OSError("Generated XLSX destination changed during creation")
    except Exception:
        if published and owned_identity is not None:
            try:
                unlink_owned(output)
            except OSError:
                pass
        if temporary is not None and owned_identity is not None:
            try:
                unlink_owned(temporary)
            except OSError:
                pass
        raise
    if temporary is not None and owned_identity is not None:
        try:
            unlink_owned(temporary)
        except OSError:
            try:
                unlink_owned(output)
            except OSError:
                pass
            raise


def convert(export_zip: Path, profile_name: str, output: Path | None = None) -> tuple[Path, int]:
    if not export_zip.is_file() or export_zip.suffix.lower() != ".zip":
        raise ValueError("--export-zip must be an existing Fusion ZIP file")
    if not profile_name or not profile_name.strip():
        raise ValueError("--profile-name is required")
    with ZipFile(export_zip) as archive:
        if len(archive.infolist()) > 100 or sum(member.file_size for member in archive.infolist()) > 100 * 1024 * 1024:
            raise ValueError("The Fusion export ZIP exceeds the supported inspection limit")
        parent_row, children = _select_profile(archive, profile_name)
    if output is None:
        slug = re.sub(r"[^a-z0-9]+", "-", profile_name.lower()).strip("-") or "profile"
        process = re.search(r"_(\d{10,})$", export_zip.stem)
        suffix = process.group(1) if process else hashlib.sha256(export_zip.read_bytes()).hexdigest()[:12]
        output = export_zip.with_name(f"{slug}-document-type-security-profile-{suffix}.xlsx")
    if output.suffix.lower() != ".xlsx":
        raise ValueError("Output path must end in .xlsx")
    if output.exists():
        raise FileExistsError(f"Output already exists: {output}")
    if not output.parent.is_dir():
        raise ValueError(f"Output directory does not exist: {output.parent}")
    package = _package(_worksheet(parent_row, children))
    _publish_workbook(output, package)
    return output, len(children)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--export-zip", type=Path, required=True)
    parser.add_argument("--profile-name", required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    output, count = convert(args.export_zip, args.profile_name, args.output)
    print(json.dumps({"status": "verified", "profile_name": args.profile_name, "document_type_rows": count, "xlsx": str(output)}))
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, EOFError, BadZipFile) as exc:
        print(f"Error: {exc}", file=sys.stderr)
        raise SystemExit(1)
