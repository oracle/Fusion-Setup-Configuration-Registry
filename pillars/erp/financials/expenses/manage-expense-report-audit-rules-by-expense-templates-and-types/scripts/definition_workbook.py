"""Populate the reviewed Expenses template with current target choices only."""
import argparse
import io
import json
import os
from pathlib import Path
from copy import deepcopy
import stat
import zipfile
from xml.etree import ElementTree as ET

from assignment_bridge import artifact_paths
from reference_catalog import catalog
from definition_workbook_layout import FIRST_ROW, LAST_ROW, STARTER_ROWS, COLUMN_WIDTHS, ZOOM
from workbook_xml import serialize

NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
TAG = lambda name: '{'+NS+'}'+name
ASSET = Path(__file__).resolve().parents[1]/'assets/definition-input-template.xlsx'
COMPATIBILITY_ASSET = ASSET.with_name('definition-compatibility-template.xlsx')


def _cell(data, column, row, value):
    node = next((n for n in data if n.get('r') == str(row)), None)
    if node is None:
        node = ET.SubElement(data, TAG('row'), r=str(row))
    cell = ET.SubElement(node, TAG('c'), r=column+str(row), t='inlineStr')
    text = ET.SubElement(ET.SubElement(cell, TAG('is')), TAG('t'))
    text.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
    text.text = value


def _input_view(root):
    """Keep the full row together; wide frozen parent columns obstruct criteria."""
    data = root.find(TAG('sheetData'))
    for row in list(data):
        if int(row.get('r')) >= FIRST_ROW + STARTER_ROWS:
            if any(c.find(TAG('v')) is not None or c.find(TAG('f')) is not None
                   or ''.join(c.itertext()).strip() for c in row):
                raise ValueError('The blank template contains unexpected data beyond its starter rows.')
            data.remove(row)
    dimension = root.find(TAG('dimension'))
    if dimension is not None:
        dimension.set('ref', f'A1:K{FIRST_ROW+STARTER_ROWS-1}')
    views = root.find(TAG('sheetViews'))
    view = views.find(TAG('sheetView'))
    view.set('zoomScale', str(ZOOM))
    view.set('zoomScaleNormal', '100')
    view.attrib.pop('topLeftCell', None)
    pane = view.find(TAG('pane'))
    if pane is None:
        pane = ET.Element(TAG('pane'))
        view.insert(0, pane)
    pane.attrib.clear()
    pane.attrib.update(ySplit='2', topLeftCell='A3', activePane='bottomLeft', state='frozen')
    for selection in list(view.findall(TAG('selection'))):
        view.remove(selection)
    ET.SubElement(view, TAG('selection'), pane='bottomLeft', activeCell='A3', sqref='A3')
    columns = root.find(TAG('cols'))
    previous = list(columns)
    columns.clear()
    for number, width in enumerate(COLUMN_WIDTHS, 1):
        original = next((c for c in previous if int(c.get('min')) <= number <= int(c.get('max'))), None)
        column = deepcopy(original) if original is not None else ET.Element(TAG('col'))
        column.attrib.update(min=str(number), max=str(number), width=str(width), customWidth='1')
        column.attrib.pop('bestFit', None)
        columns.append(column)


def build_workbook(evidence, raw_ui, *, environment, request_id, request_started_at, now=None, rule_rows=None):
    refs = catalog(evidence, raw_ui, environment=environment, request_id=request_id,
                   request_started_at=request_started_at, now=now)
    if any(len(refs[k]) > 5000 for k in refs) or sum(len(v) for v in refs['templates'].values()) > 50_000:
        raise ValueError('Narrow the reviewed target reference scope before generating a workbook.')
    with zipfile.ZipFile(COMPATIBILITY_ASSET) as source:
        members = {n: source.read(n) for n in source.namelist()}
    workbook = ET.fromstring(members['xl/workbook.xml'])
    workbook.find(TAG('sheets'))[-1].set('state', 'veryHidden')
    names = workbook.find(TAG('definedNames'))
    if names is None:
        names = ET.Element(TAG('definedNames'))
        workbook.insert(list(workbook).index(workbook.find(TAG('sheets')))+1, names)
    sheet = ET.fromstring(members['xl/worksheets/sheet2.xml'])
    data = sheet.find(TAG('sheetData'))
    data.clear()
    cursor = 1

    def choices(name, values):
        nonlocal cursor
        values = list(values) or ['']
        start = cursor
        for value in values:
            _cell(data, 'A', cursor, value)
            cursor += 1
        ET.SubElement(names, TAG('definedName'), name=name).text = f"'ReferenceData'!$A${start}:$A${cursor-1}"
    choices('TT_EMPTY', [''])
    choices('TT_BU', sorted(refs['business_units']))
    choices('TT_CURRENCY', sorted(refs['currencies']))
    choices('TT_PERIOD', list(refs['periods'].values()))
    choices('TT_EXISTING_NAMES', sorted({name for name, unit in refs['rule_sets']}))
    bu_map, type_map = [], []
    for i, unit in enumerate(sorted(refs['business_units'])):
        name = f'TT_TEMPLATES_{i}'
        choices(name, sorted(t for b, t in refs['templates'] if b == unit))
        bu_map.append((unit, name))
    for i, ((unit, template), types) in enumerate(sorted(refs['templates'].items())):
        name = f'TT_TYPES_{i}'
        choices(name, sorted(types))
        type_map.append((str(len(unit))+':'+unit+template, name))
    rule_map = [(str(len(name))+':'+name+unit, '1' if record['edit_allowed'] else '0')
                for (name, unit), record in sorted(refs['rule_sets'].items())]
    for name, mapping in [('TT_BU_MAP', bu_map), ('TT_TYPE_MAP', type_map), ('TT_RULES', rule_map)]:
        start = cursor
        for key, value in mapping or [('', 'TT_EMPTY')]:
            _cell(data, 'A', cursor, key); _cell(data, 'B', cursor, value); cursor += 1
        ET.SubElement(names, TAG('definedName'), name=name).text = f"'ReferenceData'!$A${start}:$B${cursor-1}"
    # Element ordering is significant in OOXML. Dimensions precede sheetData;
    # validation nodes follow conditional formatting and precede page options.
    dimension = sheet.find(TAG('dimension'))
    if dimension is not None:
        dimension.set('ref', f'A1:B{cursor}')
    members['xl/worksheets/sheet2.xml'] = serialize(sheet, members['xl/worksheets/sheet2.xml'])
    members['xl/workbook.xml'] = serialize(workbook, members['xl/workbook.xml'])
    key = 'xl/worksheets/sheet1.xml'
    root = ET.fromstring(members[key])
    _input_view(root)
    members[key] = serialize(root, members[key])
    from grouped_workbook import render_grouped
    members = render_grouped(members, rule_rows=rule_rows)
    output = io.BytesIO()
    with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as target:
        for name, raw in members.items():
            target.writestr(name, raw)
    return output.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('project-root', 'references', 'raw-ui', 'output'):
        parser.add_argument('--'+name, required=True, type=Path)
    for name in ('environment', 'request-id', 'request-started-at'):
        parser.add_argument('--'+name, required=True)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    inputs = []
    for path in (args.references, args.raw_ui):
        source, destination = artifact_paths(args.project_root, path, args.output)
        fd = os.open(source, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
        with os.fdopen(fd, 'rb') as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or not 0 < info.st_size <= 20_000_000:
                raise ValueError('Reference inputs require regular files of at most 20 MB.')
            content = stream.read(20_000_001)
            if len(content) > 20_000_000:
                raise ValueError('Input grew beyond the 20 MB limit.')
            inputs.append(content)
    raw = build_workbook(json.loads(inputs[0]), inputs[1], environment=args.environment,
        request_id=args.request_id, request_started_at=args.request_started_at)
    if not args.dry_run:
        artifact_paths(args.project_root, args.references, destination)
        with destination.open('xb') as stream:
            stream.write(raw)
    print(json.dumps({'output_written': not args.dry_run, 'import_ready': False}))


if __name__ == '__main__':
    main()
