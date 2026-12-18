"""Learning intake writer using Core schemas and Learning-owned OOXML serialization.

The local rewrite closes all ZIP handles before replacing files on Windows.
Reading and Data Loader conversion continue to use the unchanged core services.
"""
from pathlib import Path
import sys

ROOT = next(p for p in Path(__file__).resolve().parents if (p / 'core').is_dir())
sys.path.insert(0, str(ROOT / 'pillars/hcm/learning-management/learning-management-common/scripts'))
import learning_workbook as core


def __getattr__(name):
    return getattr(core, name)


def _write_workbook(sheets, output_path):
    return core._write_workbook(sheets, output_path, require_runtime=True)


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
