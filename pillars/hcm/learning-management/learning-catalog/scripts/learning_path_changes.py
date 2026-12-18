"""Read the Changes tab of a Learning Path business workbook; no Fusion writes."""
from pathlib import Path
import argparse
import hashlib
import io
import json
import re
import sys
import zipfile
from xml.etree import ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
from maintenance_intake import parse_changes


NS = {'x': 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
REL = '{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
SHEETS = {'Path', 'Sections', 'Activities', 'Changes', 'Instructions', 'Examples',
          'Change Instructions', 'Change Examples'}


def coordinates(reference):
    match = re.fullmatch(r'([A-Z]+)([1-9][0-9]*)', reference)
    if not match:
        raise ValueError('Invalid Learning Path cell address.')
    column = 0
    for letter in match[1]:
        column = column * 26 + ord(letter) - ord('A') + 1
    return int(match[2]), column


def path_sheets(archive):
    """Read only this task's bounded literal-text business workbook format.

    This is intake, not a Data Loader template. Preserve blank rows and exact
    identifiers; Core remains the owner of subsequent capture and conversion.
    """
    shared = []
    if 'xl/sharedStrings.xml' in archive.namelist():
        for item in ET.fromstring(archive.read('xl/sharedStrings.xml')).findall('x:si', NS):
            shared.append(''.join(t.text or '' for t in
                [*item.findall('x:t', NS), *item.findall('x:r/x:t', NS)]))
    relationship_items = list(ET.fromstring(archive.read('xl/_rels/workbook.xml.rels')))
    relations = {item.get('Id'): item for item in relationship_items}
    if None in relations or len(relations) != len(relationship_items):
        raise ValueError('Duplicate or missing Learning Path relationship identity.')
    book = ET.fromstring(archive.read('xl/workbook.xml'))
    result, parts = {}, set()
    for sheet in book.findall('x:sheets/x:sheet', NS):
        name = sheet.get('name')
        if name not in SHEETS or name in result:
            raise ValueError('Use the Learning Path template with distinct known sheets.')
        relation = relations.get(sheet.get(REL))
        if relation is None or relation.get('TargetMode') == 'External' or not relation.get('Type', '').endswith('/worksheet'):
            raise ValueError('Invalid Learning Path worksheet relationship.')
        target = relation.get('Target', '')
        if ':' in target or '\\' in target or '..' in target.split('/'):
            raise ValueError('Unsafe Learning Path worksheet target.')
        part = target.lstrip('/') if target.startswith('/') else 'xl/' + target
        if part not in archive.namelist() or part in parts:
            raise ValueError('Missing or shared Learning Path worksheet part.')
        parts.add(part)
        values = {}
        for cell in ET.fromstring(archive.read(part)).findall('x:sheetData/x:row/x:c', NS):
            position = coordinates(cell.get('r', ''))
            if position in values:
                raise ValueError('Duplicate Learning Path cell address.')
            kind = cell.get('t', 'n')
            value = cell.findtext('x:v', default='', namespaces=NS)
            if kind == 's':
                if not value.isascii() or not value.isdecimal() or int(value) >= len(shared):
                    raise ValueError('Invalid Learning Path shared string.')
                value = shared[int(value)]
            elif kind == 'inlineStr':
                inline = cell.find('x:is', NS)
                value = '' if inline is None else ''.join(t.text or '' for t in
                    [*inline.findall('x:t', NS), *inline.findall('x:r/x:t', NS)])
            values[position] = value
        height = max((row for row, _ in values), default=0)
        width = max((column for _, column in values), default=0)
        result[name] = tuple(tuple(values.get((row, column), '') for column in range(1, width + 1))
                             for row in range(1, height + 1))
    if 'Changes' not in result:
        raise ValueError('Use exactly one Changes worksheet.')
    return result


def read_changes(path):
    path = Path(path)
    if path.is_symlink() or not path.is_file() or path.suffix.lower() != '.xlsx' or path.stat().st_size > 10 * 1024 * 1024:
        raise ValueError('Use a regular XLSX workbook no larger than 10 MiB.')
    data = path.read_bytes()
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        entries = archive.infolist()
        if len(entries) > 128 or sum(x.file_size for x in entries) > 50 * 1024 * 1024:
            raise ValueError('Workbook exceeds intake resource limits.')
        names = [x.filename for x in entries]
        if len(names) != len(set(names)):
            raise ValueError('Duplicate workbook archive parts.')
        for entry in entries:
            name = entry.filename
            if entry.flag_bits & 1 or name.startswith('/') or '..' in name.split('/') or '\\' in name or 'externalLinks/' in name or name.lower().endswith('vbaproject.bin'):
                raise ValueError('Unsafe workbook archive content.')
            if name.endswith(('.xml', '.rels')):
                content = archive.read(name)
                if b'<!DOCTYPE' in content.upper() or b'<!ENTITY' in content.upper():
                    raise ValueError('XML entities are not supported.')
                xml = ET.fromstring(content)
                cells = xml.findall('x:sheetData/x:row/x:c', NS)
                if len(cells) > 100000:
                    raise ValueError('Too many workbook cells.')
                for cell in cells:
                    row, col = coordinates(cell.get('r', ''))
                    if row > 10001 or col > 32:
                        raise ValueError('Workbook exceeds row/column limits.')
                    if cell.find('x:f', NS) is not None or cell.get('t', 'n') == 'e':
                        raise ValueError('Use literal text inputs, without formulas or error cells.')
                    if cell.find('x:v', NS) is not None and cell.get('t', 'n') not in {'s', 'str', 'inlineStr'}:
                        raise ValueError('Store input values as text to preserve exact identifiers.')
        sheets = path_sheets(archive)
    requests = parse_changes(sheets['Changes'], 'learning-paths')
    # Never discard creation rows when the user fills a mixed workbook.
    other = [name for name, rows in sheets.items() if name not in {'Changes', 'Instructions', 'Examples', 'Change Instructions', 'Change Examples'}
             and any(any(str(c).strip() for c in row) for row in rows[1:])]
    if other and requests:
        raise ValueError('Submit creation and Changes rows separately; no rows were prepared.')
    return {'status': 'requires_live_resolution' if requests else 'requires_creation_validation' if other else 'no_changes',
            'source_sha256': hashlib.sha256(data).hexdigest(),
            'change_requests': requests, 'creation_sheets': other,
            'creation_inputs': {name: rows for name, rows in sheets.items() if name in other},
            'direct_load_supported': False, 'submission_approved': False}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workbook')
    args = parser.parse_args()
    try:
        print(json.dumps(read_changes(args.workbook)))
    except (ValueError, OSError, zipfile.BadZipFile, ET.ParseError) as error:
        parser.exit(2, str(error) + '\n')
