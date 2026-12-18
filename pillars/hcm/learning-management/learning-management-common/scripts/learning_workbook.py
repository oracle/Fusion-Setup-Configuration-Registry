"""Private Learning XLSX preparation using Learning-owned generation helpers.

Only Learning selects this adapter. Core's global workbook module is unchanged;
its parsing rules run through Learning's independent parser transport.
"""
from __future__ import annotations
from dataclasses import dataclass
import re
import learning_xlsx
from pathlib import Path
import sys
from typing import Any

import learning_workbook_storage as private_storage

REPO = Path(__file__).resolve().parents[5]
DIRECTORY = REPO / 'core/data-loader/scripts'
if str(DIRECTORY) not in sys.path:
    sys.path.insert(0, str(DIRECTORY))


# Keep the existing hardened reader/converter compatibility surface. Workbook
# generation below is Learning-owned and calls no private Core writer helpers.
import learning_core
core = learning_core.workbook_module()
metadata = core.metadata


def __getattr__(name):
    return getattr(core, name)


def read_literal_workbook(path):
    import learning_processing
    with learning_processing.literal_workbook():
        return core._read_workbook(path)


@dataclass(frozen=True)
class _Sheet:
    title: str
    state: str
    rows: tuple
    source_row_numbers: tuple = ()

    @property
    def row_numbers(self):
        return self.source_row_numbers


LEGACY_MAP_SHEET = 'Data Loader Map'
LEGACY_MAP_HEADERS = ('Sheet Name', 'Discriminator', 'Parent Discriminator', 'Business Object Name')
_NS = {'x': learning_xlsx.MAIN, 'r': learning_xlsx.OFFICE_REL, 'pr': learning_xlsx.PACKAGE_REL}


def _plan_sheet_names(schema):
    """Name Learning source sheets deterministically, retaining hierarchy maps."""
    names, counts = {}, {}
    reserved = {'history', LEGACY_MAP_SHEET.casefold()}
    for section in schema.sections:
        name = section.discriminator
        if not name or re.search(r'[\[\]:*?/\\]', name):
            raise metadata.DataLoadError('sample-generation', 'Invalid Learning section discriminator')
        if name in names or name[:30].casefold() in reserved:
            raise metadata.DataLoadError('sample-generation', 'Duplicate or reserved Learning section discriminator')
        names[name] = name[:30]
        counts[name[:30].casefold()] = counts.get(name[:30].casefold(), 0) + 1
    used = reserved | {v.casefold() for v in names.values() if counts[v.casefold()] == 1}
    colliding = [k for k, v in names.items() if counts[v.casefold()] > 1]
    number = 1
    for name in colliding:
        while True:
            suffix = '_' + str(number)
            number += 1
            candidate = name[:30-len(suffix)] + suffix
            if candidate.casefold() not in used:
                break
        names[name] = candidate
        used.add(candidate.casefold())
    return names, bool(colliding)




def _write_generic_workbook(sheets, output_path):
    learning_xlsx.write_sheets([(s.title, s.rows) for s in sheets], output_path,
                              states={s.title: s.state for s in sheets})


def _write_workbook(sheets, output_path, *, require_runtime=False):
    """Publish literal Learning OOXML using the existing first-party serializer.

    ``require_runtime`` remains a compatibility argument for Learning adapters;
    serialization no longer requires a separate spreadsheet SDK or Node process.
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with private_storage.temporary_directory(prefix="fscr-xlsx-", directory=output_path.parent) as staging:
        staged_output = staging / "workbook.xlsx"
        _write_generic_workbook(tuple(sheets), staged_output)
        private_storage.secure_file(staged_output)
        private_storage.publish_file(staged_output, output_path)


def write_sample_workbook(schema: metadata.BusinessObjectSchema, rows: dict[str, tuple[tuple[str, ...], Any]], output_path: Path) -> None:
    names, needs_map = _plan_sheet_names(schema)
    sheets: list[_Sheet] = []
    for section in schema.sections:
        header, data = rows[section.discriminator]
        if data is None:
            sheet_rows = (header,)
        elif data and isinstance(data[0], tuple):
            sheet_rows = (header, *data)
        else:
            sheet_rows = (header, data)
        sheets.append(_Sheet(names[section.discriminator], "visible", sheet_rows))
    if needs_map:
        map_rows = [LEGACY_MAP_HEADERS]
        for section in schema.sections:
            discriminator = section.discriminator
            is_root = discriminator == schema.discriminator
            parent = str(schema.components.get(discriminator, {}).get("ParentBusObjFileDiscriminator") or "")
            if not is_root and parent not in names:
                raise metadata.DataLoadError("sample-generation", "Missing or unknown parent discriminator for " + discriminator)
            map_rows.append((names[discriminator], discriminator, "" if is_root else parent,
                             schema.discriminator if is_root else ""))
        sheets.append(_Sheet(LEGACY_MAP_SHEET, "visible", tuple(map_rows)))
    _write_workbook(sheets, output_path)
