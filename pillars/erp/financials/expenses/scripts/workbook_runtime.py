"""Offline workbook build, range reading, and preview for Expenses."""
import base64
from copy import copy
import io
import json
from pathlib import PurePosixPath
import sys
import xml.parsers.expat as expat
from zipfile import BadZipFile, ZipFile


def workbook_modules():
    try:
        from openpyxl import Workbook, load_workbook
    except ImportError:
        raise ValueError('The workbook Python environment requires openpyxl.') from None
    return Workbook, load_workbook


def read_package(encoded, *, reject_external=False):
    _, load_workbook = workbook_modules()
    payload = base64.b64decode(encoded, validate=True)
    with ZipFile(io.BytesIO(payload)) as archive:
        members = archive.infolist()
        if len(members) > 3000 or sum(member.file_size for member in members) > 256 * 1024 ** 2:
            raise ValueError('Workbook exceeds the supported archive size.')
        seen = set()
        for member in members:
            name = member.filename
            path = PurePosixPath(name)
            if name in seen or path.is_absolute() or '..' in path.parts or '\\' in name:
                raise ValueError('Workbook archive contains an unsafe or duplicate entry.')
            seen.add(name)
            if 'vbaproject' in name.lower() or '/macrosheets/' in name.lower() or member.flag_bits & 1:
                raise ValueError('Macro-bearing or encrypted workbooks are unsupported.')
            if reject_external and {'activex', 'embeddings', 'externallinks'}.intersection(
                    part.lower() for part in path.parts):
                raise ValueError('Workbook contains an unsupported embedded or external part.')
            if name.lower().endswith(('.xml', '.rels')):
                guard = expat.ParserCreate()
                guard.StartDoctypeDeclHandler = reject_doctype
                if reject_external and name.lower().endswith('.rels'):
                    guard.StartElementHandler = reject_external_relationship
                with archive.open(member) as source:
                    for chunk in iter(lambda: source.read(65536), b''):
                        guard.Parse(chunk, False)
                    guard.Parse(b'', True)
    return load_workbook(io.BytesIO(payload), keep_links=False)


def reject_doctype(*_args):
    raise ValueError('Workbook XML cannot contain a document type declaration.')


def reject_external_relationship(_name, attrs):
    if attrs.get('TargetMode', '').lower() == 'external':
        raise ValueError('External workbook relationships are unsupported.')


def bounds(address):
    from openpyxl.utils.cell import range_boundaries

    result = range_boundaries(address)
    if result[0] is None or result[2] is None:
        raise ValueError('A workbook range must identify columns.')
    left, top, right, bottom = result
    if right > 16384 or bottom is not None and ((bottom - top + 1) * (right - left + 1) > 200000):
        raise ValueError('Workbook range is too large.')
    return left, top, right, bottom


def cells(sheet, address):
    left, top, right, bottom = bounds(address)
    return sheet.iter_rows(min_row=top, max_row=bottom, min_col=left, max_col=right)


def color(value):
    return 'FF' + value.removeprefix('#')


def apply_format(sheet, address, options):
    from openpyxl.styles import Border, PatternFill, Side
    from openpyxl.utils import get_column_letter

    left, top, right, bottom = bounds(address)
    if 'columnWidth' in options:
        for col in range(left, right + 1):
            sheet.column_dimensions[get_column_letter(col)].width = options['columnWidth']
    if 'rowHeight' in options:
        for row in range(top, bottom + 1):
            sheet.row_dimensions[row].height = options['rowHeight']
    if not options.keys() - {'rowHeight', 'columnWidth'}:
        return
    for row in cells(sheet, address):
        for cell in row:
            if 'font' in options:
                font = copy(cell.font)
                for key, value in options['font'].items():
                    setattr(font, key, color(value) if key == 'color' else value)
                cell.font = font
            if 'fill' in options:
                cell.fill = PatternFill('solid', fgColor=color(options['fill']))
            if 'wrapText' in options or 'verticalAlignment' in options:
                alignment = copy(cell.alignment)
                if 'wrapText' in options:
                    alignment.wrap_text = options['wrapText']
                if 'verticalAlignment' in options:
                    alignment.vertical = options['verticalAlignment']
                cell.alignment = alignment
            if 'borders' in options:
                style = options['borders']
                side = Side(style=style['style'], color=color(style['color']))
                every = style['preset'] == 'all'
                cell.border = Border(left=side if every or cell.column == left else None,
                                     right=side if every or cell.column == right else None,
                                     top=side if every or cell.row == top else None,
                                     bottom=side if every or cell.row == bottom else None)


def validate_list(sheet, address, options, next_helper):
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation

    rule = options['rule']
    if rule['type'] != 'list':
        raise ValueError('Only list validation is supported.')
    formula = rule.get('formula1')
    if formula is None:
        values = rule['values']
        inline = ','.join(values)
        if len(inline) < 254 and not any(',' in value or '"' in value for value in values):
            formula = '"' + inline + '"'
        else:
            column = next_helper
            next_helper += 1
            letter = get_column_letter(column)
            for index, value in enumerate(values, 1):
                cell = sheet.cell(index, column, value)
                cell.data_type = 's'
            sheet.column_dimensions[letter].hidden = True
            formula = f'${letter}$1:${letter}${len(values)}'
    alert = options.get('errorAlert', {})
    validator = DataValidation(type='list', formula1=formula, allow_blank=True,
                               errorStyle=alert.get('style', 'stop'), showErrorMessage=True,
                               errorTitle=alert.get('title'), error=alert.get('message'))
    sheet.add_data_validation(validator)
    validator.add(address)
    return next_helper


def build(operations):
    Workbook, _ = workbook_modules()
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.table import Table, TableStyleInfo

    wb = Workbook()
    wb.remove(wb.active)
    freeze, helpers, errors = {}, {}, []
    for name, operation, *args in operations:
        if operation == 'sheet':
            wb.create_sheet(name)
            freeze[name] = {'row': 0, 'column': 0}
            helpers[name] = 128
            continue
        sheet = wb[name]
        if operation == 'grid':
            sheet.sheet_view.showGridLines = args[0]
        elif operation == 'tab':
            sheet.sheet_properties.tabColor = color(args[0])
        elif operation == 'freeze':
            freeze[name][args[0]] = args[1]
        elif operation == 'merge':
            sheet.merge_cells(args[0])
        elif operation == 'format':
            apply_format(sheet, *args)
        elif operation == 'number':
            for row in cells(sheet, args[0]):
                for cell in row:
                    cell.number_format = args[1]
        elif operation == 'note':
            from openpyxl.comments import Comment

            address, body = args
            sheet[address].comment = Comment(body, 'Expenses')
        elif operation == 'values':
            for row, values in zip(cells(sheet, args[0]), args[1], strict=True):
                for cell, value in zip(row, values, strict=True):
                    cell.value = value
                    if isinstance(value, str):
                        cell.data_type = 's'
                        if value in {'#REF!', '#DIV/0!', '#VALUE!', '#NAME?', '#NUM!', '#SPILL!', '#N/A'}:
                            errors.append({'sheet': name, 'cell': cell.coordinate, 'value': value})
        elif operation == 'validation':
            helpers[name] = validate_list(sheet, *args, helpers[name])
        elif operation == 'table':
            address, header, table_name, style = args
            if not header:
                raise ValueError('Workbook tables require header rows.')
            table = Table(displayName=table_name, ref=address)
            table.tableStyleInfo = TableStyleInfo(name=style, showRowStripes=True)
            sheet.add_table(table)
        else:
            raise ValueError('Unsupported workbook operation.')
    for name, panes in freeze.items():
        if panes['row'] or panes['column']:
            wb[name].freeze_panes = get_column_letter(panes['column'] + 1) + str(panes['row'] + 1)
    result = io.BytesIO()
    wb.save(result)
    return {'workbook': base64.b64encode(result.getvalue()).decode('ascii'),
            'sheets': [{'sheet': s.title, 'lastRow': s.max_row, 'lastColumn': s.max_column} for s in wb],
            'errors': errors}


def read_ranges(request):
    wb = read_package(request['workbook'])
    result = {}
    for name, addresses in request['ranges'].items():
        if name not in wb.sheetnames:
            continue
        sheet = wb[name]
        result[name] = {}
        for address in addresses:
            rows = list(cells(sheet, address))
            result[name][address] = {
                'values': [[cell.value for cell in row] for row in rows],
                'formulas': [[cell.value if cell.data_type == 'f' else None for cell in row] for row in rows],
            }
    return result


def read_sheets(request):
    wb = read_package(request['workbook'], reject_external=True)
    result = []
    total_cells = 0
    for sheet in wb:
        total_cells += sheet.max_row * sheet.max_column
        if total_cells > 200000:
            raise ValueError('Workbook exceeds the supported cell count.')
        values, formulas = [], []
        for row in sheet.iter_rows():
            values.append([None if cell.data_type == 'f' else cell.value for cell in row])
            formulas.append([cell.value if cell.data_type == 'f' else None for cell in row])
        result.append({'name': sheet.title, 'values': values, 'formulas': formulas})
    return result


def preview_lines(value, font, width, wrap):
    if not wrap:
        if font.getlength(value) <= width:
            return [value]
        while value and font.getlength(value + '…') > width:
            value = value[:-1]
        return [value + '…']
    lines, line = [], ''
    for word in value.split():
        joined = line + ' ' + word if line else word
        if line and font.getlength(joined) > width:
            lines.append(line)
            line = word
        else:
            line = joined
    return lines + [line]


def render_preview(wb, request):
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        raise ValueError('The workbook preview Python environment requires Pillow.') from None
    from openpyxl.utils import get_column_letter

    sheet = wb[request['sheetName']]
    left, top, right, bottom = bounds(request['range'])
    scale = float(request.get('scale', 1))
    if not 0.5 <= scale <= 3 or right - left >= 30 or bottom - top >= 50:
        raise ValueError('Unsupported preview bounds.')
    x, y = [0], [0]
    for col in range(left, right + 1):
        x.append(x[-1] + round(max(40, sheet.column_dimensions[get_column_letter(col)].width * 7) * scale))
    for row in range(top, bottom + 1):
        y.append(y[-1] + round(max(18, (sheet.row_dimensions[row].height or 15) * 1.333) * scale))
    if x[-1] * y[-1] > 10000000:
        raise ValueError('Workbook preview is too large.')
    image = Image.new('RGB', (x[-1] + 1, y[-1] + 1), 'white')
    draw = ImageDraw.Draw(image)
    merged = {}
    for area in sheet.merged_cells.ranges:
        for row in range(max(top, area.min_row), min(bottom, area.max_row) + 1):
            for col in range(max(left, area.min_col), min(right, area.max_col) + 1):
                merged[row, col] = area
    fonts = {}
    for row in range(top, bottom + 1):
        for col in range(left, right + 1):
            area = merged.get((row, col))
            if area and (row, col) != (max(top, area.min_row), max(left, area.min_col)):
                continue
            cell = sheet.cell(area.min_row if area else row, area.min_col if area else col)
            a, b = x[col-left], y[row-top]
            c = x[min(right, area.max_col if area else col)-left+1]
            d = y[min(bottom, area.max_row if area else row)-top+1]
            fill = '#' + cell.fill.fgColor.rgb[-6:] if cell.fill.patternType == 'solid' and cell.fill.fgColor.type == 'rgb' else 'white'
            draw.rectangle((a, b, c, d), fill=fill, outline='#cccccc')
            if cell.value is None:
                continue
            size = round((cell.font.sz or 11) * scale * 1.15)
            foreground = '#' + cell.font.color.rgb[-6:] if cell.font.color and cell.font.color.type == 'rgb' else '#111111'
            width = c - a - 8
            while True:
                if size not in fonts:
                    fonts[size] = ImageFont.load_default(size=size)
                font = fonts[size]
                height = max(1, (d-b-4) // (size+3))
                lines = preview_lines(str(cell.value), font, width, cell.alignment.wrap_text)
                if len(lines) <= height or size <= 9:
                    break
                size -= 1
            lines = [preview_lines(line, font, width, False)[0] for line in lines]
            draw.multiline_text((a + 4, b + 3), '\n'.join(lines[:height]), font=font, fill=foreground, spacing=3)
    result = io.BytesIO()
    image.save(result, format='PNG')
    return base64.b64encode(result.getvalue()).decode('ascii')


def preview(request):
    return {'png': render_preview(read_package(request['workbook']), request)}


def previews(request):
    selections = request['requests']
    if len(selections) > 32:
        raise ValueError('Too many workbook previews requested.')
    wb = read_package(request['workbook'])
    return [render_preview(wb, selection) for selection in selections]


def serialize_cell(value):
    if hasattr(value, 'isoformat'):
        return value.isoformat()
    return str(value)


if __name__ == '__main__':
    try:
        operation = {'build': build, 'read': read_ranges, 'sheets': read_sheets, 'previews': previews}[sys.argv[1]]
        payload = sys.stdin.buffer.read(64 * 1024 ** 2 + 1)
        if len(payload) > 64 * 1024 ** 2:
            raise ValueError('Workbook request exceeds the supported size.')
        print(json.dumps(operation(json.loads(payload)), default=serialize_cell))
    except (ValueError, KeyError, OSError, BadZipFile, expat.ExpatError) as error:
        print(str(error), file=sys.stderr)
        sys.exit(2)
