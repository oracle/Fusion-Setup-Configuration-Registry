"""Write the Profile intake's literal sheets and bounded dropdowns as OOXML.

Uses only Python's standard library. No workbook code, macros, external links
or cell formulas are executed or emitted; the generated State list formula is
the sole supported validation expression.
"""
from __future__ import annotations

import argparse
import copy
import io
import json
import math
import os
from pathlib import Path
import re
import sys
import textwrap
import xml.etree.ElementTree as ET
import zipfile

MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG = "http://schemas.openxmlformats.org/package/2006/relationships"
CT = "http://schemas.openxmlformats.org/package/2006/content-types"
XML = "http://www.w3.org/XML/1998/namespace"
ET.register_namespace("", MAIN)
ET.register_namespace("r", REL)


class WriterError(ValueError):
    def __init__(self, message, code="input_validation"):
        super().__init__(message)
        self.code = self.failure_class = code


def require(condition, message):
    if not condition:
        raise WriterError(message)


def column_name(number):
    result = ""
    while number:
        number, remainder = divmod(number - 1, 26)
        result = chr(65 + remainder) + result
    return result


def column_number(value):
    result = 0
    for char in value:
        result = result * 26 + ord(char) - 64
    return result


def parse_range(value):
    match = re.fullmatch(r"([A-Z]{1,3})([1-9][0-9]*)(?::([A-Z]{1,3})([1-9][0-9]*))?", value or "") if isinstance(value, str) else None
    require(match is not None, "Cell ranges must use bounded A1 notation.")
    left, top = column_number(match[1]), int(match[2])
    right, bottom = column_number(match[3] or match[1]), int(match[4] or match[2])
    require(left <= right <= 128 and top <= bottom <= 10000, "A cell range is reversed or exceeds the supported intake size.")
    return left, top, right, bottom


def literal(value):
    if value is None or isinstance(value, bool):
        return value
    if isinstance(value, str):
        require(not re.search(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]", value), "A cell contains unsupported XML characters.")
        require(len(value.encode("utf-16-le")) // 2 <= 32767, "A cell exceeds Excel's text-length limit.")
        return value
    finite = isinstance(value, (int, float))
    if finite:
        try:
            finite = math.isfinite(value)
        except OverflowError:
            finite = False
    require(finite, "Workbook cells must contain text, numbers, booleans or blanks.")
    return value


def source_range(value, sheets):
    match = re.fullmatch(r"'((?:[^']|'')+)'!\$([A-Z]{1,3})\$([1-9][0-9]*)(?::\$([A-Z]{1,3})\$([1-9][0-9]*))?", value or "") if isinstance(value, str) else None
    require(match is not None, "Dropdown sources must be quoted local worksheet ranges with absolute cell addresses.")
    title = match[1].replace("''", "'")
    source = next((s for s in sheets if s["title"].casefold() == title.casefold()), None)
    require(source is not None, "The dropdown source worksheet is not present in this payload.")
    bounds = parse_range(f"{match[2]}{match[3]}:{match[4] or match[2]}{match[5] or match[3]}")
    left, top, right, bottom = bounds
    require(left == right or top == bottom, "Dropdown sources must use a single row or column.")
    for row in range(top, bottom + 1):
        for col in range(left, right + 1):
            cells = source["rows"][row - 1] if row <= len(source["rows"]) else []
            cell = cells[col - 1] if col <= len(cells) else None
            require(isinstance(cell, str) and cell and not re.search(r"[\x00-\x1f]", cell), "Every dropdown source cell must contain a nonempty literal label in the payload.")
    for item in source["inputRanges"]:
        a, b, c, d = parse_range(item)
        require(not (left <= c and right >= a and top <= d and bottom >= b), "Dropdown source labels must be reference data, not editable input cells.")
    return "'" + source["title"].replace("'", "''") + f"'!${match[2]}${match[3]}:${match[4] or match[2]}${match[5] or match[3]}"


def state_dropdown(config, sheets):
    require(isinstance(config, dict) and set(config) == {"baselineRange", "countryRanges", "emptyRange", "mapRange"}
            and isinstance(config["countryRanges"], dict), "The dependent State dropdown requires its generated local range map.")
    mapping = next((s for s in sheets if s["title"] == "State Map"), None)
    require(mapping is not None and not mapping["inputRanges"] and len(mapping["rows"]) >= 5
            and config["baselineRange"] == "'State Map'!$D$5:$D$5" and config["emptyRange"] == "'State Map'!$E$5:$E$5"
            and config["mapRange"] == f"'State Map'!$A$5:$B${len(mapping['rows'])}", "The State map must use the generated noneditable local reference cells.")
    first = mapping["rows"][4] + [None] * 5
    baseline, empty = first[3:5]
    require(empty in (None, ""), "The empty State option must remain blank.")
    require(baseline is None or isinstance(baseline, str), "The original Country must be a literal label or blank.")
    names = {"FDOS_STATE_EMPTY": config["emptyRange"], "FDOS_STATE_BASE_COUNTRY": config["baselineRange"], "FDOS_STATE_COUNTRY_MAP": config["mapRange"]}
    for code, address in config["countryRanges"].items():
        require(re.fullmatch(r"[A-Z0-9]{2}", code) and isinstance(address, str) and
                re.fullmatch(r"'State Choices(?: (?:[2-9]|[1-9][0-9]+))?'!\$A\$[1-9][0-9]*:\$A\$[1-9][0-9]*", address), "State ranges require generated country names and local choice columns.")
        names["FDOS_STATE_" + code] = source_range(address, sheets)
        match = re.fullmatch(r"'([^']+)'!\$A\$(\d+):\$A\$(\d+)", address)
        choices = next(s for s in sheets if s["title"] == match[1])
        require(all(row[0].endswith(f" [{code}]") for row in choices["rows"][int(match[2])-1:int(match[3])]), "A State range contains another country's label.")
    labels, used = set(), set()
    for row in mapping["rows"][4:]:
        label = row[0] if row else None
        require(isinstance(label, str) and not re.search(r"[\x00-\x1f]", label) and label not in labels, "Country map labels must be unique literal labels.")
        match = re.search(r" \[([A-Z0-9]{2})\]$", label)
        require(match is not None and len(row) >= 2, "Country map destinations must match their generated State names.")
        expected = "FDOS_STATE_" + match[1]
        require(row[1] == (expected if expected in names else "FDOS_STATE_EMPTY"), "Country map destinations must match their generated State names.")
        labels.add(label)
        used.add(row[1])
    require(not baseline or baseline in labels, "The original Country must match a Country choice.")
    require(all("FDOS_STATE_" + c in used for c in config["countryRanges"]), "Every State range must belong to a Country choice.")
    count = 0
    for sheet in sheets:
        for validation in sheet["validations"]:
            if "dependentState" not in validation:
                continue
            count += 1
            driver = validation["dependentState"]
            require(sheet["title"] == "Properties" and isinstance(driver, dict) and set(driver) == {"countryCell"}
                    and re.fullmatch(r"F[1-9][0-9]{0,3}", validation["range"]) and re.fullmatch(r"F[1-9][0-9]{0,3}", driver.get("countryCell", ""))
                    and validation["range"] != driver["countryCell"], "Dependent State validation must target one distinct Properties input cell.")
            country = next((r for r in sheet["validations"] if r["range"] == driver["countryCell"] and "sourceRange" in r), None)
            require(country is not None, "Dependent State validation requires a bound Country dropdown.")
            match = re.fullmatch(r"'((?:[^']|'')+)'!\$([A-Z]+)\$(\d+):\$([A-Z]+)\$(\d+)", country["sourceRange"])
            choices = next(s for s in sheets if s["title"] == match[1].replace("''", "'"))
            actual = [r[column_number(match[2])-1] for r in choices["rows"][int(match[3])-1:int(match[5])]]
            require(match[2] == match[4] and len(actual) == len(labels) and set(actual) == labels, "The State map must contain the exact bound Country choices.")
            for cell in [validation["range"], driver["countryCell"]]:
                col, row, _, _ = parse_range(cell)
                require(any(a <= col <= c and b <= row <= d for a, b, c, d in map(parse_range, sheet["inputRanges"])), "Country and State must be declared editable inputs.")
            cell = "$F$" + driver["countryCell"][1:]
            validation["generatedFormula"] = f'INDIRECT(IFERROR(VLOOKUP(IF({cell}="",FDOS_STATE_BASE_COUNTRY,{cell}),FDOS_STATE_COUNTRY_MAP,2,FALSE),"FDOS_STATE_EMPTY"))'
    require(count == 1, "Exactly one dependent State dropdown is supported for the verified property pair.")
    return names


def validate_payload(payload):
    require(isinstance(payload, dict) and isinstance(payload.get("outputPath"), str) and Path(payload["outputPath"]).suffix.lower() == ".xlsx", "An .xlsx output path is required.")
    source_sheets = payload.get("sheets")
    require(isinstance(source_sheets, list) and 1 <= len(source_sheets) <= 64, "Provide between 1 and 64 worksheets.")
    require("previewDir" not in payload or isinstance(payload["previewDir"], str), "The preview destination must be a directory path.")
    sheets, names = [], set()
    for item in source_sheets:
        require(isinstance(item, dict), "Every worksheet requires a matrix of literal cell values.")
        source = copy.deepcopy(item)
        title = source.get("title")
        require(isinstance(title, str) and title.strip() and len(title) <= 31 and not re.search(r"[\\/?*\[\]:\x00-\x1f]", title)
                and not title.startswith("'") and not title.endswith("'"), "Every worksheet requires a valid Excel sheet name.")
        literal(title)
        require(title.casefold() not in names, "Worksheet names must be unique ignoring case.")
        names.add(title.casefold())
        rows = source.get("rows")
        require(isinstance(rows, list) and rows and all(isinstance(r, list) for r in rows), "Every worksheet requires a matrix of literal cell values.")
        source["rows"] = [[literal(v) for v in row] for row in rows]
        for key in ["inputRanges", "requiredRanges", "listValidations"]:
            source.setdefault(key, [])
            require(isinstance(source[key], list), "Editable ranges and list validations must be arrays.")
        if "protect" in source:
            require(type(source["protect"]) is bool, "The worksheet protection option must be a boolean.")
            require(not source["protect"], "This intake has no supported worksheet-protection API. Use source-bound intake validation; do not describe reference cells as locked.")
        rules = source["listValidations"]
        require(all(isinstance(v, dict) for v in rules), "Each dropdown must provide literal values, one local source range or the generated State dependency.")
        ranges = [parse_range(r) for r in source["inputRanges"] + source["requiredRanges"] + [v.get("range") for v in rules]]
        height = max([len(rows)] + [r[3] for r in ranges])
        width = max([len(r) for r in rows] + [r[2] for r in ranges])
        require(height <= 10000 and 1 <= width <= 128 and height * width <= 250000, "The workbook exceeds the supported intake size.")
        source.update(rowCount=height, columnCount=width, headerRow=source.get("headerRow", 4), validations=rules)
        require(type(source["headerRow"]) is int and 1 <= source["headerRow"] <= height, "The header row must be within the worksheet.")
        source.setdefault("widths", [])
        require(isinstance(source["widths"], list) and all(type(w) in (int, float) and math.isfinite(w) and 8 <= w <= 100 for w in source["widths"]), "Column widths must be between 8 and 100 characters.")
        for rule in rules:
            require(sum(k in rule for k in ["sourceRange", "values", "dependentState"]) == 1 and not {"formula1", "generatedFormula"} & rule.keys(), "Each dropdown must provide literal values, one local source range or the generated State dependency.")
            if "values" in rule:
                values = rule["values"]
                require(isinstance(values, list) and values and all(isinstance(v, str) and v and not re.search(r"[,\x00-\x1f]", v) for v in values)
                        and len(",".join(values)) <= 253, "Dropdown values must fit an unambiguous Excel inline list.")
                for value in values:
                    literal(value)
        sheets.append(source)
    for source in sheets:
        for rule in source["validations"]:
            if "sourceRange" in rule:
                rule["sourceRange"] = source_range(rule["sourceRange"], sheets)
    state_names = state_dropdown(payload["stateDropdown"], sheets) if "stateDropdown" in payload else {}
    require(state_names or not any("dependentState" in r for s in sheets for r in s["validations"]), "The State dependency is missing its generated local range map.")
    return sheets, state_names


def node(parent, tag, text=None, **attrs):
    child = ET.SubElement(parent, f"{{{MAIN}}}{tag}", {k: str(v) for k, v in attrs.items()})
    child.text = text
    return child


def xml_bytes(root):
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def in_ranges(col, row, ranges):
    return any(a <= col <= c and b <= row <= d for a, b, c, d in ranges)


def sheet_xml(source):
    root = ET.Element(f"{{{MAIN}}}worksheet")
    end = f"{column_name(source['columnCount'])}{source['rowCount']}"
    node(root, "dimension", ref="A1:" + end)
    view = node(node(root, "sheetViews"), "sheetView", workbookViewId=0, showGridLines=0)
    node(view, "pane", ySplit=source["headerRow"], topLeftCell=f"A{source['headerRow']+1}", activePane="bottomLeft", state="frozen")
    cols = node(root, "cols")
    widths = source["widths"]
    for col in range(1, source["columnCount"] + 1):
        node(cols, "col", min=col, max=col, width=widths[col-1] if col <= len(widths) else 26, customWidth=1)
    data = node(root, "sheetData")
    inputs = list(map(parse_range, source["inputRanges"]))
    for rowno in range(1, source["rowCount"] + 1):
        values = source["rows"][rowno-1] if rowno <= len(source["rows"]) else []
        lines = max([1] + [sum(max(1, math.ceil(len(part) / max(6, (widths[c] if c < len(widths) else 26)-2))) for part in str(v if v is not None else "").split("\n")) for c, v in enumerate(values)])
        height = min(180, max(26, lines * 15 + 10))
        if rowno == 1 and source["headerRow"] > 1:
            height = 32
        elif rowno == 3 and source["headerRow"] > 3:
            height = 10
        record = node(data, "row", r=rowno, ht=height, customHeight=1)
        for col in range(1, source["columnCount"] + 1):
            value = values[col-1] if col <= len(values) else None
            style = 2 if rowno == source["headerRow"] else 1 if rowno == 1 and source["headerRow"] > 1 else 3 if in_ranges(col, rowno, inputs) else 0
            cell = node(record, "c", r=f"{column_name(col)}{rowno}", s=style)
            if isinstance(value, str):
                cell.set("t", "inlineStr")
                text = node(node(cell, "is"), "t", value)
                text.set(f"{{{XML}}}space", "preserve")
            elif isinstance(value, bool):
                cell.set("t", "b")
                node(cell, "v", str(int(value)))
            elif value is not None:
                node(cell, "v", str(value))
    for area in source["requiredRanges"]:
        cf = node(root, "conditionalFormatting", sqref=area)
        node(node(cf, "cfRule", type="containsBlanks", dxfId=0, priority=source["requiredRanges"].index(area)+1), "formula", f"LEN(TRIM({area.split(':')[0]}))=0")
    if source["validations"]:
        validations = node(root, "dataValidations", count=len(source["validations"]))
        for rule in source["validations"]:
            validation = node(validations, "dataValidation", type="list", allowBlank=1, showErrorMessage=1, sqref=rule["range"])
            formula = rule.get("generatedFormula") or rule.get("sourceRange") or '"' + ','.join(rule["values"]).replace('"', '""') + '"'
            node(validation, "formula1", formula)
    return xml_bytes(root)


STYLES = '''<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><fonts count="3"><font><sz val="11"/><color rgb="FF243247"/><name val="Arial"/></font><font><b/><sz val="16"/><color rgb="FF1B344C"/><name val="Arial"/></font><font><b/><sz val="11"/><color rgb="FFFFFFFF"/><name val="Arial"/></font></fonts><fills count="4"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FF23445F"/></patternFill></fill><fill><patternFill patternType="solid"><fgColor rgb="FFFFF3CD"/></patternFill></fill></fills><borders count="1"><border/></borders><cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="4"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf><xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0"/><xf numFmtId="0" fontId="2" fillId="2" borderId="0" xfId="0" applyAlignment="1"><alignment horizontal="center" vertical="center" wrapText="1"/></xf><xf numFmtId="0" fontId="0" fillId="3" borderId="0" xfId="0" applyAlignment="1"><alignment vertical="center" wrapText="1"/></xf></cellXfs><cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles><dxfs count="1"><dxf><font><color rgb="FFA4262C"/></font><fill><patternFill patternType="solid"><fgColor rgb="FFFCE3E3"/></patternFill></fill></dxf></dxfs></styleSheet>'''


def workbook_bytes(sheets, names):
    workbook = ET.Element(f"{{{MAIN}}}workbook")
    listing = node(workbook, "sheets")
    relationships = ET.Element("Relationships", xmlns=PKG)
    content = ET.Element("Types", xmlns=CT)
    ET.SubElement(content, "Default", Extension="rels", ContentType="application/vnd.openxmlformats-package.relationships+xml")
    ET.SubElement(content, "Default", Extension="xml", ContentType="application/xml")
    ET.SubElement(content, "Override", PartName="/xl/workbook.xml", ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml")
    ET.SubElement(content, "Override", PartName="/xl/styles.xml", ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml")
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as archive:
        for number, source in enumerate(sheets, 1):
            sheet = node(listing, "sheet", name=source["title"], sheetId=number, state="visible")
            sheet.set(f"{{{REL}}}id", f"rId{number}")
            ET.SubElement(relationships, "Relationship", Id=f"rId{number}", Type=REL+"/worksheet", Target=f"worksheets/sheet{number}.xml")
            ET.SubElement(content, "Override", PartName=f"/xl/worksheets/sheet{number}.xml", ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml")
            archive.writestr(f"xl/worksheets/sheet{number}.xml", sheet_xml(source))
        if names:
            defined = node(workbook, "definedNames")
            for name, address in names.items():
                node(defined, "definedName", address, name=name)
        ET.SubElement(relationships, "Relationship", Id="styles", Type=REL+"/styles", Target="styles.xml")
        package = ET.Element("Relationships", xmlns=PKG)
        ET.SubElement(package, "Relationship", Id="workbook", Type=REL+"/officeDocument", Target="xl/workbook.xml")
        archive.writestr("[Content_Types].xml", xml_bytes(content))
        archive.writestr("_rels/.rels", xml_bytes(package))
        archive.writestr("xl/workbook.xml", xml_bytes(workbook))
        archive.writestr("xl/_rels/workbook.xml.rels", xml_bytes(relationships))
        archive.writestr("xl/styles.xml", STYLES)
    return output.getvalue()


def preview_bytes(source):
    """Static local preview; cell values are XML text, never executable markup."""
    svg = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width="1200", height="700", viewBox="0 0 1200 700")
    ET.SubElement(svg, "title").text = source["title"] + " worksheet preview"
    ET.SubElement(svg, "rect", width="1200", height="700", fill="#ffffff")
    y = 28
    for rowno, row in enumerate(source["rows"][:12], 1):
        labels = [str(v) if v is not None else "" for v in row[:6]]
        if rowno == source["headerRow"]:
            ET.SubElement(svg, "rect", x="0", y=str(y-18), width="1200", height="28", fill="#e4edf5")
        maxlines = 1
        for col, value in enumerate(labels):
            wrapped = textwrap.wrap(value, 26)[:3] or [""]
            maxlines = max(maxlines, len(wrapped))
            for line, part in enumerate(wrapped):
                ET.SubElement(svg, "text", x=str(10+col*198), y=str(y+line*16), fill="#243247", **{"font-family":"Arial", "font-size":"12"}).text = part
        y += maxlines*16+14
    return xml_bytes(svg)


def write_payload(payload):
    sheets, names = validate_payload(payload)
    output = Path(payload["outputPath"]).absolute()
    preview = Path(payload["previewDir"]).absolute() if "previewDir" in payload else None
    require(not os.path.lexists(output), "The output already exists; choose a new output path.")
    require(preview is None or not os.path.lexists(preview), "The preview destination already exists; choose a new output path.")
    content = workbook_bytes(sheets, names)
    output.parent.mkdir(parents=True, exist_ok=True)
    # Preview publication finishes before exclusive workbook creation. An
    # existing file or symlink is never followed, overwritten or deleted.
    if preview is not None:
        preview.mkdir(mode=0o700)
        for number, sheet in enumerate(sheets, 1):
            fd = os.open(preview / f"sheet-{number:02d}.svg", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "wb") as handle:
                handle.write(preview_bytes(sheet))
    descriptor = os.open(output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(descriptor, "wb") as handle:
        handle.write(content)
    return {"status":"created", "worksheets":len(sheets), "previews":len(sheets) if preview else 0}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("payload", type=Path)
    args = parser.parse_args(argv)
    try:
        result = write_payload(json.loads(args.payload.read_text(encoding="utf-8")))
    except (ValueError, TypeError, KeyError, OSError) as error:
        code = getattr(error, "code", "artifact_persistence" if isinstance(error, OSError) else "input_validation")
        message = str(error) if isinstance(error, WriterError) else "Unable to create the workbook; check the payload and destination."
        print(json.dumps({"status":"error", "failure_class":code, "message":message}), file=sys.stderr)
        return 1
    print(json.dumps(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
