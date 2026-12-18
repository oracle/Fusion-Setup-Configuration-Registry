"""Read Benefits setup sheets whose table headers follow introductory rows.

Reuse the core bounded XLSX event parser, but leave header discovery to the
Benefits section parsers. Data Loader's first-row header contract does not
apply to these setup workbooks. No core reader behavior is changed.
"""
from __future__ import annotations

from contextlib import closing
from pathlib import Path

import xlsx_sample_workbook as workbook_io


@workbook_io.processing.scoped
def read_workbook(path: Path) -> workbook_io._Workbook:
    """Accept variable-width rows while retaining core input and output limits.

    Captured SourceSnapshot inputs are supported by the same read_source and
    processing scope used by core, without reopening the original file.
    """
    content = workbook_io.processing.read_source(path)
    sheets = []
    rows, numbers = [], []
    with closing(workbook_io.processing.worker_events("xlsx", content, str(path))) as events:
        for event in events:
            if "sheet" in event:
                title, state = event["sheet"], event["state"]
                rows, numbers = [], []
                output_cells = 0
            elif "number" in event:
                values = {int(key): value for key, value in event["values"].items() if value != ""}
                if not values:
                    continue
                row = workbook_io.SparseRow(values.items())
                output_cells += len(row)
                if output_cells > workbook_io._MAX_SHEET_OUTPUT_CELLS:
                    raise workbook_io.metadata.DataLoadError(
                        "file-validation",
                        f"Worksheet {title} exceeds the output cell limit "
                        f"({workbook_io._MAX_SHEET_OUTPUT_CELLS}).",
                    )
                numbers.append(event["number"])
                rows.append(row)
            elif "end_sheet" in event:
                ordered = sorted(zip(numbers, rows))
                if ordered and ordered[0][0] != 1:
                    ordered.insert(0, (1, workbook_io.SparseRow(())))
                sheets.append(workbook_io._Sheet(
                    title, state, tuple(row for _, row in ordered),
                    tuple(number for number, _ in ordered),
                ))
    return workbook_io._Workbook(tuple(sheets))
