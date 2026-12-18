"""Bounded, macro-free OOXML serialization for Learning intake templates.

The caller supplies only a local workbook model over stdin. This process makes
no network calls, executes no workbook formulas, and emits its result on stdout.
"""
from __future__ import annotations

import base64
from copy import copy
from datetime import date, time
import io
import json
import sys
import zipfile

import openpyxl
from openpyxl.formatting.rule import FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation
from openpyxl.worksheet.table import Table, TableStyleInfo
from openpyxl.utils.cell import get_column_letter, range_boundaries, coordinate_to_tuple

MAX_INPUT = 64 * 1024 * 1024
MAX_EXPANDED = 16 * 1024 * 1024
MAX_ROWS, MAX_COLUMNS = 10000, 256


def load_source(encoded):
    content = base64.b64decode(encoded, validate=True)
    with zipfile.ZipFile(io.BytesIO(content)) as archive:
        entries = archive.infolist()
        if (len(entries) > 1000 or len({entry.filename for entry in entries}) != len(entries)
                or sum(entry.file_size for entry in entries) > MAX_EXPANDED):
            raise ValueError("Learning workbook exceeds its OOXML inspection budget")
        for entry in entries:
            name = entry.filename.lower()
            if (name.startswith("/") or ".." in name.split("/") or "\\" in name
                    or name.endswith(".bin") or any(part in name for part in ("activex/", "embeddings/", "externallinks/"))):
                raise ValueError("Unsupported executable, linked, or unsafe workbook member")
            if name.endswith((".xml", ".rels")):
                data = archive.read(entry).upper()
                if b"<!DOCTYPE" in data or b"<!ENTITY" in data:
                    raise ValueError("Workbook XML declarations are unsupported")
    book = openpyxl.load_workbook(io.BytesIO(content), keep_links=False)
    for sheet in book:
        if sheet.max_row > MAX_ROWS or sheet.max_column > MAX_COLUMNS:
            raise ValueError("Learning worksheet exceeds its row/column budget")
        if any(cell.data_type == "f" for row in sheet for cell in row):
            raise ValueError("Learning intake workbook formulas are unsupported")
    return book


def bounds(address, sheet):
    c0, r0, c1, r1 = range_boundaries(address)
    c0, r0 = c0 or 1, r0 or 1
    c1, r1 = c1 or max(1, sheet.max_column), r1 or max(1, sheet.max_row)
    if c0 < 1 or r0 < 1 or c1 < c0 or r1 < r0 or c1 > MAX_COLUMNS or r1 > MAX_ROWS:
        raise ValueError("Learning range exceeds its row/column budget")
    return c0, r0, c1, r1


def color(value):
    return value.removeprefix("#") if isinstance(value, str) else value.get("color", "FFFFFF").removeprefix("#")


def font(current, values):
    result = copy(current)
    for key, value in values.items():
        field = {"size": "sz"}.get(key, key)
        if field == "color":
            result.color = color(value)
        elif field in {"name", "sz", "bold", "italic", "strike", "underline"}:
            setattr(result, field, value)
    return result


def apply_format(sheet, address, style):
    c0, r0, c1, r1 = bounds(address, sheet)
    for c in range(c0, c1 + 1):
        if "columnWidth" in style:
            sheet.column_dimensions[get_column_letter(c)].width = float(style["columnWidth"])
        if "columnWidthPx" in style:
            sheet.column_dimensions[get_column_letter(c)].width = max(1, (float(style["columnWidthPx"]) - 5) / 7)
    for r in range(r0, r1 + 1):
        if "rowHeight" in style:
            sheet.row_dimensions[r].height = float(style["rowHeight"])
        for c in range(c0, c1 + 1):
            cell = sheet.cell(r, c)
            if "fill" in style:
                cell.fill = PatternFill("solid", fgColor=color(style["fill"]))
            if "font" in style:
                cell.font = font(cell.font, style["font"])
            if "numberFormat" in style:
                cell.number_format = style["numberFormat"]
            alignment = copy(cell.alignment)
            for key, field in (("wrapText", "wrap_text"), ("horizontalAlignment", "horizontal"), ("verticalAlignment", "vertical")):
                if key in style:
                    setattr(alignment, field, style[key])
            cell.alignment = alignment
            if "borders" in style:
                values = {}
                for edge in ("top", "bottom", "left", "right"):
                    side = style["borders"].get(edge, style["borders"].get("all"))
                    if side:
                        values[edge] = Side(style={"continuous": "thin"}.get(side.get("style"), side.get("style", "thin")),
                                            color=color(side.get("color", "D8DEE5")))
                cell.border = Border(**values)


def validation(sheet, address, plan):
    # Replacing a reviewed range never removes unrelated validation rules.
    for existing in list(sheet.data_validations.dataValidation):
        if address in str(existing.sqref).split():
            existing.sqref = " ".join(part for part in str(existing.sqref).split() if part != address)
            if not existing.sqref:
                sheet.data_validations.dataValidation.remove(existing)
    if plan is None:
        return
    rule = plan["rule"]
    values = {"type": {"integer": "whole"}.get(rule["type"], rule["type"]), "allow_blank": True}
    for field in ("operator", "formula1", "formula2"):
        if field in rule:
            values[field] = rule[field]
    if "values" in rule:
        options = rule["values"]
        if not options:
            return
        literal = ",".join(str(value).replace('"', '""') for value in options)
        if len(literal) > 253:
            raise ValueError("Long Learning choices must use an explicit worksheet range")
        values["formula1"] = '"' + literal + '"'
    item = DataValidation(**values)
    alert = plan.get("errorAlert", {})
    item.showErrorMessage = bool(alert)
    item.errorStyle = alert.get("style", "stop")
    item.errorTitle = alert.get("title")
    item.error = alert.get("message")
    if "showErrorMessage" in plan:
        item.showErrorMessage = plan["showErrorMessage"]
    sheet.add_data_validation(item)
    item.add(address)


def export_model(model):
    book = load_source(model["source"]) if model.get("source") else openpyxl.Workbook()
    if not model.get("source"):
        book.remove(book.active)
    sheets = model.get("sheets", [])
    if not 1 <= len(sheets) <= 64:
        raise ValueError("Invalid Learning worksheet count")
    for plan in sheets:
        sheet = book[plan["name"]] if plan["name"] in book.sheetnames else book.create_sheet(plan["name"])
        sheet.sheet_view.showGridLines = bool(plan.get("showGridLines", True))
        for operation in plan.get("operations", []):
            address, kind = operation["range"], operation["kind"]
            c0, r0, c1, r1 = bounds(address, sheet)
            if kind == "values":
                for r, row in enumerate(operation["values"], r0):
                    for c, value in enumerate(row, c0):
                        if r > MAX_ROWS or c > MAX_COLUMNS or isinstance(value, (dict, list)):
                            raise ValueError("Invalid Learning cell value or location")
                        cell = sheet.cell(r, c)
                        cell.value = value
                        if isinstance(value, str):
                            # Literal formula-looking input stays a string in OOXML.
                            cell.data_type = "s"
            elif kind == "format":
                style = operation["value"]
                for key in reversed(operation["keys"]):
                    style = {key: style}
                apply_format(sheet, address, style)
            elif kind == "validation":
                validation(sheet, address, operation["value"])
            elif kind == "conditional":
                style = operation.get("format", {})
                sheet.conditional_formatting.add(address, FormulaRule(formula=[operation["formula"].removeprefix("=")],
                    fill=PatternFill("solid", fgColor=color(style["fill"])) if style.get("fill") else None,
                    font=font(Font(), style["font"]) if style.get("font") else None))
            elif kind == "merge":
                sheet.merge_cells(address)
            elif kind == "clear":
                for row in sheet.iter_rows(min_row=r0, max_row=r1, min_col=c0, max_col=c1):
                    for cell in row:
                        cell.value = None
                        cell._style = None
            elif kind == "autofit":
                for row in sheet.iter_rows(min_row=r0, max_row=r1, min_col=c0, max_col=c1):
                    sheet.row_dimensions[row[0].row].height = min(150, max(30, max(len(str(cell.value or "")) // 36 + 1 for cell in row) * 15))
            else:
                raise ValueError("Unsupported Learning worksheet operation")
        if "tabColor" in plan:
            sheet.sheet_properties.tabColor = color(plan["tabColor"])
        if "visibility" in plan:
            sheet.sheet_state = plan["visibility"]
        if "frozenRows" in plan or "frozenColumns" in plan:
            sheet.freeze_panes = (get_column_letter(plan.get("frozenColumns", 0) + 1) + str(plan.get("frozenRows", 0) + 1)
                                  if plan.get("frozenColumns") or plan.get("frozenRows") else None)
        for table in plan.get("tablePlans", []):
            item = Table(displayName=table["name"], ref=table["range"])
            item.tableStyleInfo = TableStyleInfo(name=table.get("style", "TableStyleMedium2"), showRowStripes=True)
            if item.name in sheet.tables:
                del sheet.tables[item.name]
            sheet.add_table(item)
    output = io.BytesIO()
    book.save(output)
    return {"content": base64.b64encode(output.getvalue()).decode("ascii")}


def main():
    raw = sys.stdin.buffer.read(MAX_INPUT + 1)
    if len(raw) > MAX_INPUT:
        raise ValueError("Learning workbook model exceeds its input budget")
    request = json.loads(raw)
    if request["command"] == "import":
        book = load_source(request["source"])
        result = {"sheets": [{"name": sheet.title, "showGridLines": sheet.sheet_view.showGridLines,
                               "frozenRows": coordinate_to_tuple(sheet.freeze_panes or "A1")[0] - 1,
                               "frozenColumns": coordinate_to_tuple(sheet.freeze_panes or "A1")[1] - 1,
                               "rows": [[cell.value.isoformat() if isinstance(cell.value, (date, time)) else cell.value
                                         for cell in row] for row in sheet]}
                              for sheet in book]}
    elif request["command"] == "export":
        result = export_model(request["model"])
    else:
        raise ValueError("Unknown Learning workbook operation")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(str(error), file=sys.stderr)
        raise SystemExit(2)
