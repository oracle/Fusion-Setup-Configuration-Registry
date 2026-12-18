"""Read explicitly selected records from the Daily Rates XLSM without running VBA."""
import posixpath
import re
from datetime import date, timedelta
from decimal import Decimal
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from daily_rates import FLEX

HEADERS = ("*From Currency", "*To Currency", "*From Conversion Date", "*To Conversion Date",
           "*Conversion Rate Type", "*Conversion Rate", "Inverse Rate", *FLEX)
KEYS = ("from_currency", "to_currency", "start", "end", "rate_type", "rate", "inverse_rate")


def string_content(element):
    """Excel stores display text in t or r/t. Phonetic annotations are separate."""
    parts = []
    for child in element:
        tag = child.tag.rsplit("}", 1)[-1]
        if tag == "t":
            parts.append(child.text or "")
        elif tag == "r":
            parts.append(child.findtext("{*}t", ""))
    return "".join(parts)


def read_rows(path, positions, operation):
    """Return (worksheet row, source) pairs; the caller retains original row IDs."""
    requested = list(positions)
    if not requested or any(type(n) is not int or n < 4 for n in requested) or len(set(requested)) != len(requested):
        raise ValueError("Select distinct daily-rate worksheet rows beginning at row 4")
    with ZipFile(path) as archive:
        if len(set(archive.namelist())) != len(archive.infolist()):
            raise ValueError("Duplicate workbook members")

        def xml(name):
            if archive.getinfo(name).file_size > 32 * 1024 * 1024:
                raise ValueError("Workbook XML exceeds the reader limit")
            body = archive.read(name)
            if b"<!DOCTYPE" in body.upper() or b"<!ENTITY" in body.upper() or b"\x00" in body:
                raise ValueError("Unsupported workbook XML")
            return ET.fromstring(body)

        book = xml("xl/workbook.xml")
        sheets = [s for s in book.findall(".//{*}sheet") if s.get("name") == "GL_DAILY_RATES_INTERFACE"]
        if len(sheets) != 1:
            raise ValueError("Daily Rates worksheet missing or ambiguous")
        rid = sheets[0].get("{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id")
        links = [r for r in xml("xl/_rels/workbook.xml.rels") if r.get("Id") == rid]
        if len(links) != 1 or links[0].get("TargetMode") == "External":
            raise ValueError("Invalid worksheet relationship")
        target = links[0].get("Target", "")
        name = target.lstrip("/") if target.startswith("/") else posixpath.join("xl", target)
        if not re.fullmatch(r"xl/worksheets/[\w.-]+\.xml", name):
            raise ValueError("Unsupported worksheet path")
        strings = []
        if "xl/sharedStrings.xml" in archive.namelist():
            strings = [string_content(item) for item in xml("xl/sharedStrings.xml").findall("{*}si")]
        prop = book.find("{*}workbookPr")
        uses_1904 = prop is not None and prop.get("date1904") in ("1", "true")
        sheet = xml(name)
    wanted = {*requested, 3}
    rows = {}
    duplicates = set()
    for row in sheet.findall("{*}sheetData/{*}row"):
        raw = row.get("r", "")
        if not re.fullmatch(r"[1-9][0-9]{0,6}", raw):
            continue
        position = int(raw)
        if position in wanted:
            if position in rows:
                duplicates.add(position)
            rows[position] = row

    def values(position):
        if position in duplicates:
            raise ValueError("Duplicate worksheet row reference")
        result = [""] * len(HEADERS)
        seen = set()
        for c in rows[position].findall("{*}c"):
            coordinate = re.fullmatch(r"([A-Z]{1,3})([1-9][0-9]{0,6})", c.get("r", ""))
            if coordinate is None or int(coordinate[2]) != position:
                raise ValueError("Invalid or mismatched worksheet cell reference")
            col = coordinate[1]
            if col in seen:
                raise ValueError("Duplicate worksheet cell reference")
            seen.add(col)
            idx = 0
            for letter in col:
                idx = idx * 26 + ord(letter) - 64
            value = c.findtext("{*}v", "")
            typ = c.get("t", "n")
            if c.find("{*}f") is not None:
                raise ValueError("Formula cells require reviewed literal values")
            if typ == "s":
                if not re.fullmatch(r"[0-9]+", value) or int(value) >= len(strings):
                    raise ValueError("Invalid workbook shared-string reference")
                value = strings[int(value)]
            elif typ == "inlineStr":
                inline = c.find("{*}is")
                value = string_content(inline) if inline is not None else ""
            elif typ not in ("n", "str", "d"):
                raise ValueError("Unsupported worksheet cell type")
            if not value:
                continue
            if idx > len(result):
                raise ValueError("Unexpected populated column outside A:AG")
            if position > 3 and typ == "n" and (idx in (3, 4) or 24 <= idx <= 28):
                serial = Decimal(value)
                if serial != serial.to_integral_value() or not uses_1904 and serial == 60:
                    raise ValueError("Invalid Excel date serial")
                base = date(1904, 1, 1) if uses_1904 else date(1899, 12, 31)
                days = int(serial) - int(not uses_1904 and serial > 60)
                value = (base + timedelta(days=days)).isoformat()
            result[idx-1] = value
        return result

    def header(text):
        return text.upper().replace(" ", "").replace("_", "")

    if 3 not in rows or list(map(header, values(3))) != list(map(header, HEADERS)):
        raise ValueError("Daily Rates template columns do not match the reviewed A3:AG3 contract")
    selected = []
    for position in requested:
        try:
            if position not in rows:
                raise ValueError("Selected worksheet row is absent")
            cells = values(position)
            if not all(cells[:6]):
                raise ValueError("Incomplete required Daily Rates worksheet fields A:F")
            source = dict(zip(KEYS, cells[:7]), operation=operation,
                          flex={k: v for k, v in zip(FLEX, cells[7:]) if v})
        except (ValueError, ArithmeticError, OverflowError) as exc:
            source = {"error": str(exc)}
        selected.append((position, source))
    return selected
