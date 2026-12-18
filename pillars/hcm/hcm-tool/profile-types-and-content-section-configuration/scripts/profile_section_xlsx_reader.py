"""Decode checked XML parts from the guided Profile Section intake workbook.

Only ``profile_section_workbook.safe_workbook`` supplies these parts, after its
archive and active-content checks. This local adapter preserves the intake's
literal cell matrix; it does not interpret Data Loader sheets or create data
loads. Accepted coordinates are limited to A:T and rows 1:9999.
"""

from __future__ import annotations

from datetime import datetime, timedelta
import math
import re
from xml.etree import ElementTree as ET


MAIN = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
DOCUMENT_REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PACKAGE_REL = "{http://schemas.openxmlformats.org/package/2006/relationships}"
DATE_FORMATS = frozenset((*range(14, 23), *range(27, 37), *range(45, 48), *range(50, 59)))


class ProfileWorkbookError(ValueError):
    """The checked workbook cannot be decoded as literal Profile intake."""


def _part(parts, name, tag):
    root = parts.get(name)
    if root is None or root.tag != tag:
        raise ProfileWorkbookError("Missing or unsupported Profile workbook part.")
    return root


def _date_styles(parts):
    styles = parts.get("xl/styles.xml")
    if styles is None:
        return set()
    if styles.tag != MAIN + "styleSheet":
        raise ProfileWorkbookError("Unsupported workbook styles.")
    formats = {}
    for item in styles.findall(MAIN + "numFmts/" + MAIN + "numFmt"):
        number = item.get("numFmtId", "")
        if not number.isdecimal() or int(number) in formats:
            raise ProfileWorkbookError("Ambiguous workbook number format.")
        formats[int(number)] = item.get("formatCode", "")
    result = set()
    for index, style in enumerate(styles.findall(MAIN + "cellXfs/" + MAIN + "xf")):
        number = style.get("numFmtId", "0")
        if not number.isdecimal():
            raise ProfileWorkbookError("Invalid workbook number format.")
        number = int(number)
        # Quoted labels, escaped literals and locale/color sections are not
        # date tokens. The intake retains date/time values as literal text.
        code = re.sub(r'"[^"]*"|\\.|\[[^]]*\]', "", formats.get(number, "").lower())
        if number in DATE_FORMATS or re.search(r"[ymdhs]", code):
            result.add(index)
    return result


def _date_text(value, date_1904):
    serial = float(value)
    if not math.isfinite(serial):
        raise ProfileWorkbookError("Invalid workbook date.")
    # Preserve the existing intake's treatment of Excel's fictitious leap day.
    if not date_1904 and 0 < serial < 60:
        serial += 1
    origin = datetime(1904, 1, 1) if date_1904 else datetime(1899, 12, 30)
    converted = origin + timedelta(days=serial)
    return converted.strftime("%Y/%m/%d" if serial.is_integer() else "%Y-%m-%dT%H:%M:%SZ")


def _cell_text(cell, shared, date_styles, date_1904):
    if cell.find(MAIN + "f") is not None:
        raise ProfileWorkbookError("Formula cells are not Profile intake values.")
    kind = cell.get("t", "n")
    value = cell.findtext(MAIN + "v", default="")
    if kind == "inlineStr":
        return "".join(node.text or "" for node in cell.iter(MAIN + "t"))
    if kind == "s":
        if not value.isdecimal() or int(value) >= len(shared):
            raise ProfileWorkbookError("Invalid workbook shared-string reference.")
        return shared[int(value)]
    if kind == "b":
        if value not in {"0", "1"}:
            raise ProfileWorkbookError("Invalid workbook boolean.")
        return "true" if value == "1" else "false"
    if kind == "d":
        return datetime.fromisoformat(value.replace("Z", "+00:00")).strftime("%Y-%m-%dT%H:%M:%SZ")
    if kind in {"n", "str"}:
        style = cell.get("s", "")
        if style and not style.isdecimal():
            raise ProfileWorkbookError("Invalid workbook cell style.")
        if kind == "n" and value and style and int(style) in date_styles:
            return _date_text(value, date_1904)
        return value
    raise ProfileWorkbookError("Unsupported or erroneous workbook cell type.")


def _sheet_rows(root, shared, date_styles, date_1904):
    data = root.find(MAIN + "sheetData")
    if data is None:
        raise ProfileWorkbookError("Workbook sheet has no cell data.")
    cells, seen_rows = {}, set()
    for row in data.findall(MAIN + "row"):
        row_number = row.get("r", "")
        if not re.fullmatch(r"[1-9][0-9]{0,3}", row_number) or row_number in seen_rows:
            raise ProfileWorkbookError("Invalid or duplicate workbook row.")
        seen_rows.add(row_number)
        for cell in row.findall(MAIN + "c"):
            match = re.fullmatch(r"([A-T])([1-9][0-9]{0,3})", cell.get("r", ""))
            if match is None or match[2] != row_number:
                raise ProfileWorkbookError("Cell is outside its Profile intake row or bounds.")
            position = (int(match[2]), ord(match[1]) - ord("A"))
            if position in cells:
                raise ProfileWorkbookError("Duplicate workbook cell.")
            cells[position] = _cell_text(cell, shared, date_styles, date_1904)
    if not cells:
        return []
    last_row = max(row for row, _ in cells)
    last_column = max(column for _, column in cells)
    return [[cells.get((row, column), "") for column in range(last_column + 1)]
            for row in range(1, last_row + 1)]


def read_profile_section_rows(parts: dict[str, ET.Element]) -> dict[str, list[list[str]]]:
    """Return literal sheet matrices from XML already checked by safe_workbook."""
    try:
        workbook = _part(parts, "xl/workbook.xml", MAIN + "workbook")
        relationships = _part(parts, "xl/_rels/workbook.xml.rels", PACKAGE_REL + "Relationships")
        targets = {}
        for relationship in relationships.findall(PACKAGE_REL + "Relationship"):
            key = relationship.get("Id", "")
            if not key or key in targets:
                raise ProfileWorkbookError("Ambiguous workbook relationship.")
            targets[key] = relationship
        strings = parts.get("xl/sharedStrings.xml")
        if strings is not None and strings.tag != MAIN + "sst":
            raise ProfileWorkbookError("Unsupported workbook shared strings.")
        shared = [] if strings is None else [
            "".join(node.text or "" for node in item.iter(MAIN + "t"))
            for item in strings.findall(MAIN + "si")
        ]
        date_styles = _date_styles(parts)
        properties = workbook.find(MAIN + "workbookPr")
        date_1904 = properties is not None and properties.get("date1904") in {"1", "true", "True"}
        sheets = workbook.findall(MAIN + "sheets/" + MAIN + "sheet")
        if not 1 <= len(sheets) <= 64:
            raise ProfileWorkbookError("Unsupported Profile intake sheet count.")
        result, names, members = {}, set(), set()
        for sheet in sheets:
            name = sheet.get("name", "")
            relationship = targets.get(sheet.get("{" + DOCUMENT_REL + "}id"))
            if not name or name.casefold() in names or sheet.get("state", "visible") != "visible":
                raise ProfileWorkbookError("Missing, hidden or ambiguous Profile intake sheet.")
            if (relationship is None or relationship.get("Type") != DOCUMENT_REL + "/worksheet"
                    or relationship.get("TargetMode", "Internal") != "Internal"):
                raise ProfileWorkbookError("Missing or unsupported worksheet relationship.")
            target = relationship.get("Target", "")
            if not target or any(part in {".", ".."} for part in target.split("/")) or ":" in target or "\\" in target:
                raise ProfileWorkbookError("Unsafe worksheet relationship.")
            member = target[1:] if target.startswith("/") else "xl/" + target
            if not member.startswith("xl/worksheets/") or member in members:
                raise ProfileWorkbookError("Unsupported or duplicate worksheet target.")
            root = _part(parts, member, MAIN + "worksheet")
            result[name] = _sheet_rows(root, shared, date_styles, date_1904)
            names.add(name.casefold())
            members.add(member)
        return result
    except ProfileWorkbookError:
        raise
    except (ValueError, OverflowError) as error:
        raise ProfileWorkbookError("Invalid or out-of-range Profile workbook value.") from error
