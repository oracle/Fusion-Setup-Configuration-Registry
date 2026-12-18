"""Bounded, data-only business-table extraction. Never evaluates workbook code."""
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation
import csv
import io
import json
from pathlib import Path
import posixpath
import re
import xml.etree.ElementTree as ET
import zipfile

NS = {'x': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
MAX_ROWS = 1000
MAX_HEADER_ROWS = 25


def header(value, labels, aliases):
    if not isinstance(value, str):
        return value
    text = re.sub(r'\s*[*†]+\s*$', '', value).strip()
    names = {k.casefold(): k for k in labels}
    return aliases.get(text.casefold(), names.get(text.casefold(), text))


def _date_styles(archive):
    if 'xl/styles.xml' not in archive.namelist():
        return set()
    root = ET.fromstring(archive.read('xl/styles.xml'))
    custom = {int(n.get('numFmtId')): n.get('formatCode', '')
              for n in root.findall('x:numFmts/x:numFmt', NS)}
    result = set()
    for index, node in enumerate(root.findall('x:cellXfs/x:xf', NS)):
        code = int(node.get('numFmtId', '0'))
        fmt = re.sub(r'"[^"]*"|\\.|\[[^]]*\]', '', custom.get(code, '')).lower()
        if code in set(range(14, 23)) | {45, 46, 47} or re.search(r'[yd]|m.*[/\-].*m', fmt):
            result.add(index)
    return result


def _sheets(path):
    with zipfile.ZipFile(path) as archive:
        if (len(archive.namelist()) != len(set(archive.namelist()))
                or sum(i.file_size for i in archive.infolist()) > 40_000_000):
            raise ValueError('SPL-INTAKE: oversized or duplicate workbook members')
        root = ET.fromstring(archive.read('xl/workbook.xml'))
        relationships = {r.get('Id'): r for r in ET.fromstring(archive.read('xl/_rels/workbook.xml.rels'))}
        strings = []
        if 'xl/sharedStrings.xml' in archive.namelist():
            strings = [''.join(n.itertext()) for n in ET.fromstring(archive.read('xl/sharedStrings.xml'))]
        styles = _date_styles(archive)
        properties = root.find('x:workbookPr', NS)
        epoch_1904 = properties is not None and properties.get('date1904') in ('1', 'true')
        epoch = datetime(1904, 1, 1) if epoch_1904 else datetime(1899, 12, 30)
        for sheet in root.findall('x:sheets/x:sheet', NS):
            rid = sheet.get('{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id')
            rel = relationships.get(rid)
            if rel is None or rel.get('TargetMode') == 'External':
                raise ValueError('SPL-INTAKE: local worksheet relationship required')
            target = rel.get('Target', '')
            name = posixpath.normpath(target.lstrip('/') if target.startswith('/') else 'xl/' + target)
            if not name.startswith('xl/worksheets/'):
                raise ValueError('SPL-INTAKE: unsafe worksheet relationship')
            rows, seen = [], set()
            for row in ET.fromstring(archive.read(name)).findall('x:sheetData/x:row', NS):
                number = int(row.get('r', '0'))
                if number <= 0 or number in seen:
                    raise ValueError('SPL-INTAKE: duplicate or invalid worksheet row')
                seen.add(number)
                values, cells, formulas = [], {}, []
                for cell in row.findall('x:c', NS):
                    ref = cell.get('r', '')
                    match = re.fullmatch(r'([A-Z]+)([1-9][0-9]*)', ref)
                    if not match or int(match[2]) != number or ref in cells:
                        raise ValueError('SPL-INTAKE: duplicate or misbound cell')
                    col = 0
                    for letter in match[1]:
                        col = col * 26 + ord(letter) - 64
                    if col > 256:
                        raise ValueError('SPL-INTAKE: worksheet exceeds business-table column limit')
                    while len(values) < col:
                        values.append('')
                    value = cell.findtext('x:v', default='', namespaces=NS)
                    if cell.find('x:f', NS) is not None:
                        formulas.append(ref)
                    if cell.get('t') == 's':
                        value = strings[int(value)]
                    elif cell.get('t') == 'inlineStr':
                        value = ''.join(cell.find('x:is', NS).itertext())
                    elif cell.get('t') == 'b':
                        value = value == '1'
                    elif value and int(cell.get('s', '0')) in styles and cell.get('t') not in ('str', 'd', 'e'):
                        serial = float(value)
                        if not epoch_1904 and 60 <= serial < 61:
                            raise ValueError('SPL-INTAKE: Excel date 1900-02-29 is not a real calendar date')
                        instant = epoch + timedelta(days=serial + (1 if not epoch_1904 and serial < 60 else 0))
                        value = instant.date().isoformat() if instant.time() == datetime.min.time() else instant.isoformat()
                    values[col - 1] = value
                    cells[ref] = col - 1
                if any(v != '' for v in values) or formulas:
                    rows.append((number, values, cells, formulas))
            yield sheet.get('name'), rows


def tabular(path, labels, aliases, *, with_lineage=True, sheet=None, header_row=None, identity_headers=('Title',)):
    path = Path(path)
    if path.stat().st_size > 10_000_000:
        raise ValueError('SPL-INTAKE: input exceeds 10 MB')
    suffix = path.suffix.lower()
    if suffix == '.json':
        def object_row(pairs):
            row = {}
            for key, value in pairs:
                if key in row:
                    raise ValueError('SPL-INTAKE: duplicate JSON business field')
                row[key] = value
            return row
        rows = json.loads(path.read_text(encoding='utf-8-sig'), object_pairs_hook=object_row)
        if not isinstance(rows, list) or len(rows) > MAX_ROWS or any(not isinstance(r, dict) for r in rows):
            raise ValueError('SPL-INTAKE: bounded object rows required')
        return [{**r, '_source_row': i} for i, r in enumerate(rows, 1)] if with_lineage else rows
    if suffix in ('.xlsx', '.xlsm'):
        tables = list(_sheets(path))
    elif suffix in ('.csv', '.tsv'):
        content = csv.reader(io.StringIO(path.read_text(encoding='utf-8-sig')), delimiter='\t' if suffix == '.tsv' else ',')
        tables = [(None, [(i, values, {}, []) for i, values in enumerate(content, 1)
                          if any(value != '' for value in values)])]
    else:
        raise ValueError('SPL-INTAKE: use a declared document reader and normalize extracted rows')
    candidates = []
    for name, rows in tables:
        if sheet is not None and name != sheet:
            continue
        for number, values, cells, formulas in rows:
            if header_row is not None and number != header_row or header_row is None and number > MAX_HEADER_ROWS:
                continue
            headers = [header(v, labels, aliases) for v in values]
            while headers and headers[-1] == '':
                headers.pop()
            if any(h in headers for h in identity_headers):
                score = sum(h in labels for h in headers)
                candidates.append((score, name, number, headers, rows))
    if not candidates:
        raise ValueError('SPL-INTAKE: no unambiguous business header; select a sheet and header row containing ' + ' or '.join(identity_headers))
    best = max(c[0] for c in candidates)
    choices = [c for c in candidates if c[0] == best]
    if len(choices) != 1:
        raise ValueError('SPL-INTAKE: multiple business tables; select one sheet and header row')
    _, name, first, headers, rows = choices[0]
    if len(headers) != len(set(headers)) or any(h not in labels for h in headers):
        raise ValueError('SPL-INTAKE: unknown or duplicate business headers')
    result = []
    for number, values, cells, formulas in rows:
        if number < first:
            continue
        if formulas:
            raise ValueError('SPL-INTAKE: formulas are not accepted as business input; supply literal values')
        if number == first:
            continue
        if len(values) > len(headers) and any(v != '' for v in values[len(headers):]):
            raise ValueError('SPL-INTAKE: row exceeds its headers')
        row = dict(zip(headers, values))
        if with_lineage:
            row['_source_row'] = number
            if name is not None:
                row['_source_sheet'] = name
                row['_source_cells'] = {headers[index]: ref for ref, index in cells.items() if index < len(headers)}
        result.append(row)
    if len(result) > MAX_ROWS:
        raise ValueError('SPL-INTAKE: too many item rows')
    return result


def effort(hours, minutes):
    try:
        if isinstance(hours, bool) or isinstance(minutes, bool):
            raise ValueError()
        hours, minutes = Decimal(str(hours or 0)), Decimal(str(minutes or 0))
        seconds = hours * 3600 + minutes * 60
        if not hours.is_finite() or not minutes.is_finite() or hours < 0 or not 0 <= minutes < 60 or seconds != seconds.to_integral_value():
            raise ValueError()
        return str(int(seconds))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError('Use nonnegative numeric hours and minutes from 0 to 59; effort must resolve to whole seconds') from None


def calendar_value(value):
    """Convert an unambiguous calendar date, never discard a supplied time."""
    if isinstance(value, datetime):
        instant = value
    elif isinstance(value, str):
        try:
            instant = datetime.fromisoformat(value)
        except ValueError:
            return value  # Row-scoped validation retains the invalid original.
    else:
        return value
    if instant.time() == datetime.min.time() and instant.tzinfo is None:
        return instant.date().isoformat()
    return value
