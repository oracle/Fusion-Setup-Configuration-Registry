"""Write the small, text-only XLSX workbooks used by Learning intake flows.

All values remain text, including identifiers with leading zeroes. The shared
Data Loader reader and sheet-name planner retain responsibility for parsing and
mapping the resulting workbooks.
"""
from __future__ import annotations

from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET
from zipfile import ZIP_DEFLATED, ZipFile

MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
OFFICE_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PACKAGE_REL = "http://schemas.openxmlformats.org/package/2006/relationships"
CONTENT = "http://schemas.openxmlformats.org/package/2006/content-types"
XML = "http://www.w3.org/XML/1998/namespace"


def _tag(name: str) -> str:
    return f"{{{MAIN}}}{name}"


def _column(number: int) -> str:
    result = ""
    while number:
        number, remainder = divmod(number - 1, 26)
        result = chr(65 + remainder) + result
    return result


def worksheet_xml(rows: tuple[tuple[Any, ...], ...]) -> bytes:
    """Return a worksheet with inline text cells and no external string table."""
    root = ET.Element(_tag("worksheet"))
    data = ET.SubElement(root, _tag("sheetData"))
    for row_number, values in enumerate(rows, 1):
        row = ET.SubElement(data, _tag("row"), {"r": str(row_number)})
        for column_number, value in enumerate(values, 1):
            if value is None:
                continue
            cell = ET.SubElement(row, _tag("c"), {
                "r": f"{_column(column_number)}{row_number}", "t": "inlineStr"})
            text = ET.SubElement(ET.SubElement(cell, _tag("is")), _tag("t"))
            rendered = str(value)
            if rendered[:1].isspace() or rendered[-1:].isspace():
                text.set(f"{{{XML}}}space", "preserve")
            text.text = rendered
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def write_sheets(sheets: list[tuple[str, tuple[tuple[Any, ...], ...]]],
                 output_path: Path, *, states: dict[str, str] | None = None) -> None:
    """Write named text-only worksheets for Learning source preparation."""
    states = states or {}
    book = ET.Element(_tag("workbook"))
    first_visible = next((i for i, (name, _) in enumerate(sheets)
                          if states.get(name, 'visible') == 'visible'), 0)
    ET.SubElement(ET.SubElement(book, _tag('bookViews')), _tag('workbookView'),
                  activeTab=str(first_visible))
    book_sheets = ET.SubElement(book, _tag("sheets"))
    relations = ET.Element("Relationships", {"xmlns": PACKAGE_REL})
    package_relations = ET.Element("Relationships", {"xmlns": PACKAGE_REL})
    ET.SubElement(package_relations, "Relationship", {
        "Id": "rId1", "Type": OFFICE_REL + "/officeDocument", "Target": "xl/workbook.xml"})
    types = ET.Element("Types", {"xmlns": CONTENT})
    ET.SubElement(types, "Default", {
        "Extension": "rels", "ContentType": "application/vnd.openxmlformats-package.relationships+xml"})
    ET.SubElement(types, "Default", {"Extension": "xml", "ContentType": "application/xml"})
    ET.SubElement(types, "Override", {
        "PartName": "/xl/workbook.xml", "ContentType": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"})
    output_path = Path(output_path)
    with ZipFile(output_path, "w", compression=ZIP_DEFLATED) as archive:
        for index, (name, values) in enumerate(sheets, 1):
            ET.SubElement(book_sheets, _tag("sheet"), {
                "name": name, "sheetId": str(index), "state": states.get(name, "visible"),
                f"{{{OFFICE_REL}}}id": f"rId{index}"})
            ET.SubElement(relations, "Relationship", {
                "Id": f"rId{index}", "Type": OFFICE_REL + "/worksheet",
                "Target": f"worksheets/sheet{index}.xml"})
            ET.SubElement(types, "Override", {
                "PartName": f"/xl/worksheets/sheet{index}.xml",
                "ContentType": "application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"})
            archive.writestr(f"xl/worksheets/sheet{index}.xml", worksheet_xml(tuple(values)))
        archive.writestr("xl/workbook.xml", ET.tostring(book, encoding="utf-8", xml_declaration=True))
        archive.writestr("xl/_rels/workbook.xml.rels", ET.tostring(relations, encoding="utf-8", xml_declaration=True))
        archive.writestr("_rels/.rels", ET.tostring(package_relations, encoding="utf-8", xml_declaration=True))
        archive.writestr("[Content_Types].xml", ET.tostring(types, encoding="utf-8", xml_declaration=True))


def write_sample_workbook(schema: Any, rows: dict[str, tuple[tuple[str, ...], Any]],
                          output_path: Path) -> None:
    """Write the shared reader's ordinary sample-sheet and optional map format."""
    import learning_workbook as shared

    names, needs_map = shared._plan_sheet_names(schema)
    sheets = []
    for section in schema.sections:
        header, records = rows[section.discriminator]
        if records is None:
            values = (header,)
        elif records and isinstance(records[0], tuple):
            values = (header, *records)
        else:
            values = (header, records)
        sheets.append((names[section.discriminator], values))
    if needs_map:
        mapping = [shared.LEGACY_MAP_HEADERS]
        for section in schema.sections:
            discriminator = section.discriminator
            root = discriminator == schema.discriminator
            parent = str(schema.components.get(discriminator, {}).get("ParentBusObjFileDiscriminator") or "")
            if not root and parent not in names:
                raise shared.metadata.DataLoadError("sample-generation", "Missing or unknown parent discriminator for " + discriminator)
            mapping.append((names[discriminator], discriminator, "" if root else parent,
                            schema.discriminator if root else ""))
        sheets.append((shared.LEGACY_MAP_SHEET, tuple(mapping)))
    write_sheets(sheets, output_path)
