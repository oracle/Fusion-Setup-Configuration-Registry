"""Learning intake writer using Core schemas and Learning-owned OOXML serialization.

The local rewrite closes all ZIP handles before replacing files on Windows.
Reading and Data Loader conversion continue to use the unchanged core services.
"""
from pathlib import Path
import sys
import zipfile
from xml.etree import ElementTree as ET

ROOT = next(p for p in Path(__file__).resolve().parents if (p / 'core').is_dir())
sys.path.insert(0, str(ROOT / 'pillars/hcm/learning-management/learning-management-common/scripts'))
from instructor_workbook_provider import workbook_provider

core = workbook_provider()


def __getattr__(name):
    return getattr(core, name)


def _write_workbook(sheets, output_path):
    sheets, output_path = tuple(sheets), Path(output_path)
    if not any(sheet.rows and 'VILT Integration Account' in sheet.rows[0] for sheet in sheets):
        return core._write_workbook(sheets, output_path, require_runtime=True)
    # Keep the new Learning-owned writer and private atomic publication while
    # retaining readable headings for the expanded instructor intake workbook.
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with core.private_storage.temporary_directory(prefix='fscr-instructor-xlsx-', directory=output_path.parent) as staging:
        source, ready = staging / 'source.xlsx', staging / 'ready.xlsx'
        core._write_workbook(sheets, source, require_runtime=True)
        with zipfile.ZipFile(source) as archive:
            workbook = core._xml(archive, 'xl/workbook.xml')
            relationships = core._relationships(archive, 'xl/_rels/workbook.xml.rels')
            elements = workbook.findall('x:sheets/x:sheet', core._NS)
            if len(elements) != len(sheets):
                raise OSError('Unexpected Learning workbook worksheet count')
            replacements = {}
            for element, sheet in zip(elements, sheets):
                if not sheet.rows or 'VILT Integration Account' not in sheet.rows[0]:
                    continue
                relationship = relationships.get(element.get('{' + core._REL_NS + '}id', ''))
                if relationship is None or not relationship[0].endswith('/worksheet'):
                    raise OSError('Invalid Learning workbook worksheet relationship')
                worksheet = core._xml(archive, relationship[1])
                old = worksheet.find('x:cols', core._NS)
                if old is not None:
                    worksheet.remove(old)
                columns = ET.Element('{' + core._NS['x'] + '}cols')
                for index in range(len(sheet.rows[0])):
                    width = max(18, *(len(str(row[index])) + 3 for row in sheet.rows if index < len(row)))
                    ET.SubElement(columns, '{' + core._NS['x'] + '}col', {
                        'min': str(index + 1), 'max': str(index + 1),
                        'width': str(width), 'customWidth': '1'})
                data = worksheet.find('x:sheetData', core._NS)
                worksheet.insert(list(worksheet).index(data), columns)
                replacements[relationship[1]] = core._xml_bytes(worksheet)
            with zipfile.ZipFile(ready, 'w', compression=zipfile.ZIP_DEFLATED) as result:
                for item in archive.infolist():
                    result.writestr(item, replacements.get(item.filename, archive.read(item.filename)))
        core.private_storage.secure_file(ready)
        core.private_storage.publish_file(ready, output_path)


def write_sample_workbook(schema, rows, output_path):
    names, needs_map = core._plan_sheet_names(schema)
    sheets = []
    for section in schema.sections:
        header, data = rows[section.discriminator]
        sheet_rows = (header,) if data is None else ((header, *data) if data and isinstance(data[0], tuple) else (header, data))
        sheets.append(core._Sheet(names[section.discriminator], 'visible', sheet_rows))
    if needs_map:
        mapping = [core.LEGACY_MAP_HEADERS]
        for section in schema.sections:
            discriminator = section.discriminator
            is_root = discriminator == schema.discriminator
            parent = str(schema.components.get(discriminator, {}).get('ParentBusObjFileDiscriminator') or '')
            if not is_root and parent not in names:
                raise core.metadata.DataLoadError('sample-generation', 'Missing or unknown Learning parent discriminator')
            mapping.append((names[discriminator], discriminator, '' if is_root else parent,
                            schema.discriminator if is_root else ''))
        sheets.append(core._Sheet(core.LEGACY_MAP_SHEET, 'visible', tuple(mapping)))
    _write_workbook(sheets, output_path)
