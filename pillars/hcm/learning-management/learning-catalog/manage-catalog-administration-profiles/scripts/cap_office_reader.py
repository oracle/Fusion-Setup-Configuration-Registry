"""Bounded OOXML text extraction for proposal intake, never loader conversion.

Reads ZIP members in memory. Does not execute macros, formulas, relationships,
external links, embedded files or image OCR. Returned text is untrusted data.
"""
from __future__ import annotations

import io
import posixpath
import re
import zipfile
from xml.etree import ElementTree as ET

MAX_EXPANDED = 20 * 1024 * 1024
MAX_TEXT = 5 * 1024 * 1024
MAX_UNITS = 50000
S = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"


def extract(content, suffix):
    if suffix not in {".xlsx", ".xlsm", ".docx", ".pptx"} or not isinstance(content, bytes):
        raise ValueError("Unsupported Office intake")
    units, text_bytes = [], 0
    warnings = ["Text extraction only; verify grouping, layout and applicability before proposing changes.",
                "Macros, formulas, external links and embedded content were not executed."]
    def add(text, **where):
        nonlocal text_bytes
        if not isinstance(text, str) or not text.strip():
            return
        text_bytes += len(text.encode("utf-8"))
        if text_bytes > MAX_TEXT or len(units) >= MAX_UNITS:
            raise ValueError("Office text exceeds the local extraction budget")
        units.append({**where, "text": text})
    try:
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            members = archive.infolist()
            names = [entry.filename for entry in members]
            if (len(members) > 2000 or len(names) != len(set(names))
                    or sum(entry.file_size for entry in members) > MAX_EXPANDED
                    or any(entry.flag_bits & 1 for entry in members)):
                raise ValueError("Office archive is encrypted, ambiguous or exceeds the extraction budget")
            def xml(name):
                raw = archive.read(name)
                text = raw.decode("utf-8-sig")
                if "\x00" in text or "<!DOCTYPE" in text.upper() or "<!ENTITY" in text.upper():
                    raise ValueError("Unsupported Office XML declarations")
                return ET.fromstring(text)
            if suffix in {".xlsx", ".xlsm"}:
                workbook = xml("xl/workbook.xml")
                rels = xml("xl/_rels/workbook.xml.rels")
                mapping = {}
                for relation in rels:
                    key = relation.get("Id")
                    if key in mapping:
                        raise ValueError("Duplicate workbook relationship")
                    mapping[key] = relation
                shared = []
                if "xl/sharedStrings.xml" in names:
                    for item in xml("xl/sharedStrings.xml").findall(S+"si"):
                        shared.append("".join(node.text or "" for node in item.iter(S+"t")))
                sheets = workbook.find(S+"sheets")
                if sheets is None:
                    raise ValueError("Workbook has no readable sheet list")
                seen_sheets = set()
                for sheet in sheets:
                    name, relationship = sheet.get("name"), mapping.get(sheet.get(R+"id"))
                    if not name or name in seen_sheets:
                        raise ValueError("Missing or duplicate worksheet name")
                    seen_sheets.add(name)
                    if relationship is None or relationship.get("TargetMode") == "External":
                        raise ValueError("Missing or external worksheet relationship")
                    target = relationship.get("Target", "")
                    member = posixpath.normpath(target.lstrip("/") if target.startswith("/")
                                                else posixpath.join("xl", target))
                    if not member.startswith("xl/worksheets/") or member not in names:
                        raise ValueError("Unsupported worksheet relationship")
                    worksheet = xml(member)
                    def coordinate(value):
                        match = re.fullmatch(r'([A-Z]{1,3})([1-9][0-9]{0,6})', value or '')
                        if not match:
                            raise ValueError('Invalid worksheet coordinate')
                        col = 0
                        for letter in match[1]:
                            col = col * 26 + ord(letter) - ord('A') + 1
                        row_number = int(match[2])
                        if col > 16384 or row_number > 1048576:
                            raise ValueError('Worksheet coordinate outside format bounds')
                        return col, row_number
                    merges = []
                    for merged in worksheet.iter(S+'mergeCell'):
                        ends = (merged.get('ref') or '').split(':')
                        if len(ends) != 2 or len(merges) >= 2000:
                            raise ValueError('Invalid or excessive merged ranges')
                        low, high = coordinate(ends[0]), coordinate(ends[1])
                        if low[0] > high[0] or low[1] > high[1]:
                            raise ValueError('Reversed merged range')
                        merges.append((low, high))
                    hidden_columns = []
                    for col in worksheet.iter(S+"col"):
                        if col.get("hidden") in {"1", "true"}:
                            low, high = int(col.get("min", "0")), int(col.get("max", "0"))
                            if not 1 <= low <= high <= 16384:
                                raise ValueError("Invalid hidden column range")
                            hidden_columns.append((low, high))
                    seen_cells = set()
                    for row in worksheet.iter(S+"row"):
                        for cell in row.findall(S+"c"):
                            address, kind = cell.get("r"), cell.get("t", "n")
                            if not address or not re.fullmatch(r"[A-Z]+[1-9][0-9]*", address):
                                raise ValueError("Worksheet cell has no reliable coordinate")
                            if address in seen_cells:
                                raise ValueError("Duplicate worksheet coordinate")
                            seen_cells.add(address)
                            column, row_number = coordinate(address)
                            formula = cell.find(S+"f") is not None
                            value = cell.find(S+"v")
                            text = "" if value is None else value.text or ""
                            if formula:
                                text = "[Formula cell: supply or confirm a literal value]"
                            elif kind == "s":
                                if not text.isdecimal() or int(text) >= len(shared):
                                    raise ValueError("Invalid shared-string reference")
                                text = shared[int(text)]
                            elif kind == "inlineStr":
                                text = "".join(node.text or "" for node in cell.iter(S+"t"))
                            add(text, sheet=name, cell=address, storage_type=kind,
                                merged=any(lo[0] <= column <= hi[0] and lo[1] <= row_number <= hi[1]
                                           for lo, hi in merges),
                                formula=formula, hidden=sheet.get("state", "visible") != "visible"
                                or row.get("hidden") in {"1", "true"}
                                or any(low <= column <= high for low, high in hidden_columns))
                warnings.extend(["Numeric cells retain stored values, not display formatting; verify identifiers with leading zeros.",
                                 "Merged cells and hidden rows/sheets require explicit grouping review."])
            elif suffix == ".docx":
                for index, paragraph in enumerate(xml("word/document.xml").iter(W+"p"), 1):
                    add("".join(node.text or "" for node in paragraph.iter(W+"t")), paragraph=index)
                warnings.append("Document paragraphs/tables are flattened; headers, footers and embedded media are excluded.")
            else:
                # Presentation order comes from p:sldIdLst, not ZIP member names.
                P = "{http://schemas.openxmlformats.org/presentationml/2006/main}"
                presentation = xml("ppt/presentation.xml")
                rels = xml("ppt/_rels/presentation.xml.rels")
                mapping = {}
                for relation in rels:
                    key = relation.get("Id")
                    if key in mapping:
                        raise ValueError("Duplicate presentation relationship")
                    mapping[key] = relation
                slides = presentation.find(P+"sldIdLst")
                if slides is None:
                    raise ValueError("Presentation has no readable slides")
                for index, slide in enumerate(slides, 1):
                    relation = mapping.get(slide.get(R+"id"))
                    if relation is None or relation.get("TargetMode") == "External":
                        raise ValueError("Missing or external slide relationship")
                    target = relation.get("Target", "")
                    member = posixpath.normpath(target.lstrip("/") if target.startswith("/")
                                                else posixpath.join("ppt", target))
                    if not member.startswith("ppt/slides/") or member not in names:
                        raise ValueError("Unsupported slide relationship")
                    for paragraph, node in enumerate(xml(member).iter(A+"p"), 1):
                        add("".join(text.text or "" for text in node.iter(A+"t")),
                            slide=index, paragraph=paragraph)
                warnings.append("Slide text only; speaker notes, diagrams and images need separate supported inspection.")
    except (zipfile.BadZipFile, KeyError, ET.ParseError, UnicodeError, RuntimeError, OSError, NotImplementedError):
        raise ValueError("Office content is unreadable or unsupported; provide a readable export") from None
    if not units:
        raise ValueError("No reliable Office text; provide text or a supported visual extraction")
    return units, warnings
