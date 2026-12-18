"""Read customer XLSX assignment tables without evaluating workbook content.

Uses the same exact-header/current-request mapping as CSV intake. This is a
reader, not a customer workbook generator or an import-readiness receipt.
"""
from datetime import date, datetime, time
import hashlib
import io
from importlib import metadata, util
from pathlib import PurePosixPath
import posixpath
from xml.etree import ElementTree
import zipfile

from assignment_intake import HEADERS, map_table
from assignment_semantics import AssignmentError


MAX_BYTES = 20_000_000
MAX_ROWS = 10_001  # header plus 10,000 source rows
MAX_COLUMNS = 100


def _check_runtime():
    """Use the reviewed minimal dependency graph, before importing a parser."""
    try:
        for name, expected in (("openpyxl", "3.1.5"), ("et-xmlfile", "2.0.0")):
            if metadata.version(name) != expected:
                raise AssignmentError("Use the reviewed XLSX runtime specified in requirements.txt.")
    except metadata.PackageNotFoundError as exc:
        raise AssignmentError("The reviewed XLSX runtime dependencies are unavailable; see requirements.txt.") from exc
    if util.find_spec("lxml") is not None:
        raise AssignmentError("Use the isolated reviewed XLSX runtime without the optional lxml parser.")


def _check_archive(data, *, max_expanded_bytes=MAX_BYTES):
    if not isinstance(data, bytes) or not data or len(data) > MAX_BYTES:
        raise AssignmentError("XLSX input must be nonempty bytes, at most 20 MB.")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        members = archive.infolist()
        names = [member.filename for member in members]
        if len(members) > 1000 or len(set(names)) != len(names):
            raise AssignmentError("XLSX archive has too many or duplicate members.")
        if sum(member.file_size for member in members) > max_expanded_bytes:
            label = '20 MB' if max_expanded_bytes == MAX_BYTES else str(max_expanded_bytes // 1_000_000) + ' MB'
            raise AssignmentError('Expanded XLSX exceeds the ' + label + ' intake limit.')
        for member in members:
            name = member.filename
            path = PurePosixPath(name)
            if path.is_absolute() or ".." in path.parts or "\\" in name or member.flag_bits & 1:
                raise AssignmentError("XLSX archive contains unsafe paths or encrypted content.")
            lower = name.lower()
            if ("vbaproject" in lower or lower.startswith(("xl/externallinks/", "xl/embeddings/",
                                                          "xl/macrosheets/", "xl/dialogsheets/"))
                    or lower == "xl/connections.xml"):
                raise AssignmentError("Use an XLSX copy without macros, external links, connections or embedded objects.")
            if lower.endswith((".xml", ".rels")):
                raw_xml = archive.read(member)
                xml = raw_xml.lower()
                # XLSX producers normally use UTF-8. Reject NUL encodings so
                # UTF-16/32 cannot hide DTD/entity declarations from preflight.
                if b"\x00" in xml:
                    raise AssignmentError("XLSX XML must use a NUL-free encoding such as UTF-8.")
                if b"<!doctype" in xml or b"<!entity" in xml:
                    raise AssignmentError("XLSX XML declarations contain unsupported entities.")
                if lower.endswith(".rels"):
                    relationships = ElementTree.fromstring(raw_xml)
                    if any(value.strip().casefold() == "external"
                           for element in relationships.iter()
                           for key, value in element.attrib.items()
                           if key.rsplit("}", 1)[-1].casefold() == "targetmode"):
                        raise AssignmentError("XLSX external relationships cannot be imported.")


def inspect_xlsx(data, *, sheet=None):
    """Read sheet metadata and optional complete typed cells through the same guards.

    This is layout discovery, not import mapping. Selected-sheet formula/error
    cells fail even outside an eventual assignment table or in hidden helpers.
    """
    try:
        _check_archive(data)
    except (zipfile.BadZipFile, OSError, RuntimeError, ValueError, NotImplementedError,
            ElementTree.ParseError) as exc:
        if isinstance(exc, AssignmentError):
            raise
        raise AssignmentError('XLSX archive is invalid or unreadable.') from exc
    _check_runtime()
    try:
        from openpyxl import load_workbook
    except ImportError as exc:
        raise AssignmentError('XLSX intake requires openpyxl in the approved workspace Python runtime.') from exc
    book = None
    try:
        book = load_workbook(io.BytesIO(data), read_only=True, data_only=False, keep_links=False)
        result = {'sheets': [{'name': ws.title, 'state': ws.sheet_state} for ws in book.worksheets]}
        if sheet is None:
            return result
        if not isinstance(sheet, str) or sheet not in book.sheetnames:
            raise AssignmentError('The selected assignment worksheet is missing.')
        selected = book[sheet]
        selected.reset_dimensions()
        rows = []
        for number, cells in enumerate(selected.iter_rows(), 1):
            if number > MAX_ROWS or len(cells) > MAX_COLUMNS:
                raise AssignmentError('XLSX sheet exceeds 10001 rows or 100 columns.')
            values = []
            for cell in cells:
                if cell.data_type in {'f', 'e'}:
                    raise AssignmentError(f'{selected.title}!{cell.coordinate}: formula/error cells cannot be imported; supply reviewed values.')
                values.append(cell.value)
            rows.append(values)
        # Read row/column visibility from the native part: read-only parser
        # worksheets do not expose row_dimensions or column_dimensions.
        ns = {'m': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
        relation_ns = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            workbook = ElementTree.fromstring(archive.read('xl/workbook.xml'))
            entry = next(node for node in workbook.findall('m:sheets/m:sheet', ns)
                         if node.get('name') == sheet)
            relationships = ElementTree.fromstring(archive.read('xl/_rels/workbook.xml.rels'))
            target = next(node.get('Target') for node in relationships
                          if node.get('Id') == entry.get(relation_ns))
            member = posixpath.normpath(target.lstrip('/') if target.startswith('/') else 'xl/' + target)
            if not member.startswith('xl/') or member not in archive.namelist():
                raise AssignmentError('Assignment worksheet relationship is invalid.')
            tree = ElementTree.fromstring(archive.read(member))
            hidden_rows = [int(node.get('r')) for node in tree.findall('m:sheetData/m:row', ns)
                           if node.get('hidden') in ('1', 'true')]
            hidden_columns = [(int(node.get('min')), int(node.get('max')))
                              for node in tree.findall('m:cols/m:col', ns)
                              if node.get('hidden') in ('1', 'true')]
        result.update(sheet=sheet, rows=rows, hidden_rows=hidden_rows, hidden_columns=hidden_columns)
        return result
    except AssignmentError:
        raise
    except (OSError, ValueError, KeyError, TypeError, AttributeError, StopIteration, SyntaxError, EOFError,
            zipfile.BadZipFile, NotImplementedError, ElementTree.ParseError) as exc:
        raise AssignmentError('XLSX structure or cell data is invalid; no records were mapped.') from exc
    finally:
        if book is not None:
            book.close()


def read_xlsx(data, *, sheet=None, header_row=1, last_row=None, column_count=None,
              context_fields=None, expected_cells=None, header_aliases=None, **kwargs):
    """Map one selected table, preserving typed cell evidence and source rows.

    The header is row 1 unless the current request explicitly selects another
    row. ``last_row`` bounds one explicit table without mapping later section
    headings. A multi-sheet file requires an exact sheet choice. Hidden tables
    are never selected implicitly. Formula/error cells anywhere in the selected
    sheet fail, including helper cells; cached results are never imported.
    """
    if type(header_row) is not int or not 1 <= header_row <= MAX_ROWS:
        raise AssignmentError("Header row must be an integer between 1 and 10001.")
    if last_row is not None and (type(last_row) is not int or not header_row <= last_row <= MAX_ROWS):
        raise AssignmentError('Last row must be an integer from the header row through 10001.')
    if sheet is not None and (not isinstance(sheet, str) or not sheet):
        raise AssignmentError("Worksheet selection must be an exact nonempty name.")
    if column_count is not None and (type(column_count) is not int or not 1 <= column_count <= MAX_COLUMNS):
        raise AssignmentError("An explicit table width must be between 1 and 100 columns.")
    context_fields = {} if context_fields is None else context_fields
    expected_cells = {} if expected_cells is None else expected_cells
    header_aliases = {} if header_aliases is None else header_aliases
    if (not isinstance(context_fields, dict) or set(context_fields) - {"BuName", "RuleSetType"}
            or any(not isinstance(v, str) or not v for v in context_fields.values())
            or not isinstance(expected_cells, dict) or not isinstance(header_aliases, dict)
            or any(not isinstance(k, str) or not isinstance(v, str) or not k or not v
                   for k, v in header_aliases.items())):
        raise AssignmentError("Workbook context requires explicit Business Unit and assignment-family values.")
    try:
        _check_archive(data)
    except (zipfile.BadZipFile, OSError, RuntimeError, ValueError, NotImplementedError,
            ElementTree.ParseError) as exc:
        if isinstance(exc, AssignmentError):
            raise
        raise AssignmentError("XLSX archive is invalid or unreadable.") from exc
    _check_runtime()
    try:
        from openpyxl import load_workbook
    except ImportError as exc:
        raise AssignmentError("XLSX intake requires openpyxl in the approved workspace Python runtime.") from exc
    book = None
    try:
        book = load_workbook(io.BytesIO(data), read_only=True, data_only=False, keep_links=False)
        if sheet is None:
            if len(book.worksheets) != 1 or book.worksheets[0].sheet_state != "visible":
                raise AssignmentError("Select the exact worksheet containing the assignment table; no sheet was inferred.")
            selected = book.worksheets[0]
        else:
            if sheet not in [ws.title for ws in book.worksheets]:
                raise AssignmentError("The selected assignment worksheet is missing.")
            selected = book[sheet]
        for coordinate, expected in expected_cells.items():
            cell = selected[coordinate]
            allowed = expected if isinstance(expected, tuple) else (expected,)
            if cell.data_type in {"f", "e"} or cell.value not in allowed:
                raise AssignmentError("Workbook context differs from the current request; reconcile it before intake.")
        # Do not trust producer-supplied dimensions to hide data or inflate rows.
        selected.reset_dimensions()
        table, evidence = [], []
        for number, cells in enumerate(selected.iter_rows(min_row=1), 1):
            if number - header_row >= MAX_ROWS or len(cells) > MAX_COLUMNS:
                raise AssignmentError("XLSX table exceeds 10,000 data rows or 100 columns.")
            row, cell_evidence = [], []
            for cell in cells:
                value = cell.value
                if cell.data_type in {"f", "e"}:
                    raise AssignmentError(f"{selected.title}!{cell.coordinate}: formula/error cells cannot be imported; supply reviewed values.")
                if column_count is None or len(row) < column_count:
                    row.append(value)
                if value is not None:
                    cell_evidence.append({"coordinate": cell.coordinate, "data_type": cell.data_type,
                                          "number_format": cell.number_format,
                                          "value": value.isoformat() if isinstance(value, (date, time)) else value})
            if number < header_row or (last_row is not None and number > last_row):
                continue
            table.append(row)
            if cell_evidence:
                evidence.append({"source_row": number, "cells": cell_evidence})
        if not table:
            raise AssignmentError("No assignment table was supplied in the selected worksheet.")
        # Trailing formatted empty columns are not headers. Values under an
        # unlabelled column still fail rather than being silently discarded.
        width = max((index + 1 for row in table for index, value in enumerate(row)
                     if value is not None and value != ""), default=0)
        table = [row[:width] + [None] * max(0, width - len(row)) for row in table]
        headers = [header_aliases.get(value, value) for value in table[0]]
        if set(context_fields) & set(headers):
            raise AssignmentError("Workbook context cannot override a table column.")
        mapping = dict(HEADERS)
        if isinstance(kwargs.get("column_mapping"), dict):
            mapping.update(kwargs["column_mapping"])
        for row in table[1:]:
            for index, value in enumerate(row):
                if (mapping.get(headers[index]) in {"EffectiveStartDate", "EffectiveEndDate"}
                        and isinstance(value, datetime)):
                    if value.time() != time(0):
                        raise AssignmentError("Assignment effective dates must not contain a time of day.")
                    row[index] = value.date()
        context_keys = list(context_fields)
        augmented = [row + ([context_fields[k] for k in context_keys]
                           if any(v not in (None, "") for v in row) else [None] * len(context_keys))
                     for row in table[1:]]
        result = map_table(headers + context_keys, augmented, **kwargs)
        offset = header_row - 1
        for record in result["source_evidence"]:
            record["source_row"] += offset
        for question in result["questions"]:
            question["source_row"] += offset
        result["spreadsheet_source"] = {"sha256": hashlib.sha256(data).hexdigest(),
                                        "sheet": selected.title, "header_row": header_row,
                                        "cells": evidence, "unselected_sheets_imported": False}
        result["spreadsheet_source"].update(table_columns=column_count,
                                            context_fields=dict(context_fields), last_row=last_row)
        return result
    except AssignmentError:
        raise
    except (OSError, ValueError, KeyError, TypeError, SyntaxError, EOFError,
            zipfile.BadZipFile, NotImplementedError) as exc:
        raise AssignmentError("XLSX structure or cell data is invalid; no records were mapped.") from exc
    finally:
        if book is not None:
            book.close()
