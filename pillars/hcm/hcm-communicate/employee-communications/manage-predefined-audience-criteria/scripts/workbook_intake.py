"""Read eligibility preambles through the bounded core XLSX worker.

The generic Data Loader reader requires row-one headers. Eligibility parsers
discover their own headers after optional title and instruction rows.
"""
from dataclasses import replace
from pathlib import Path
import importlib.util
import sys

CORE_SCRIPTS = Path(__file__).resolve().parents[6] / 'core/data-loader/scripts'
if str(CORE_SCRIPTS) in sys.path:
    sys.path.remove(str(CORE_SCRIPTS))
sys.path.insert(0, str(CORE_SCRIPTS))
try:
    _CORE_SPEC = importlib.util.find_spec("xlsx_sample_workbook")
    _CORE_PATH = CORE_SCRIPTS / "xlsx_sample_workbook.py"
    if (_CORE_SPEC is None or _CORE_SPEC.origin is None
            or Path(_CORE_SPEC.origin).resolve() != _CORE_PATH
            or ("xlsx_sample_workbook" in sys.modules
                and Path(getattr(sys.modules["xlsx_sample_workbook"], "__file__", "")).resolve() != _CORE_PATH)):
        raise ImportError("Core helper must originate from the repository Data Loader scripts.")
except (ValueError, TypeError, OSError, RuntimeError):
    raise ImportError("Core helper must originate from the repository Data Loader scripts.") from None

import xlsx_sample_workbook as workbook_io


BENEFITS_SCRIPTS = (Path(__file__).resolve().parents[6]
                    / 'pillars/hcm/benefits-configuration/benefits-eligibility/eligibility-profiles/scripts')
if str(BENEFITS_SCRIPTS) in sys.path:
    sys.path.remove(str(BENEFITS_SCRIPTS))
sys.path.insert(0, str(BENEFITS_SCRIPTS))
try:
    _BENEFITS_SPEC = importlib.util.find_spec('benefits_workbook')
    _BENEFITS_PATH = BENEFITS_SCRIPTS / 'benefits_workbook.py'
    if (_BENEFITS_SPEC is None or _BENEFITS_SPEC.origin is None
            or Path(_BENEFITS_SPEC.origin).resolve() != _BENEFITS_PATH
            or ('benefits_workbook' in sys.modules
                and Path(getattr(sys.modules['benefits_workbook'], '__file__', '')).resolve() != _BENEFITS_PATH)):
        raise ImportError('Benefits workbook helper must originate from the eligibility parent.')
except (ValueError, TypeError, OSError, RuntimeError):
    raise ImportError('Benefits workbook helper must originate from the eligibility parent.') from None

import benefits_workbook

# Bound the Communicate profile table's rectangular output independently of
# the parent's bounded sparse capture; no private Core representation is used.
MAX_PROFILE_OUTPUT_CELLS = 1_000_000


def read_workbook(source):
    workbook = benefits_workbook.read_workbook(source)
    sheets = []
    for sheet in workbook.sheets:
        width = max((len(row) for row in sheet.rows), default=0)
        if width * len(sheet.rows) > MAX_PROFILE_OUTPUT_CELLS:
            raise workbook_io.metadata.DataLoadError('file-validation',
                f'Worksheet {sheet.title} exceeds the output cell limit '
                f'({MAX_PROFILE_OUTPUT_CELLS}).')
        rows = tuple(tuple(row) + ('',) * (width - len(row)) for row in sheet.rows)
        sheets.append(replace(sheet, rows=rows))
    return replace(workbook, sheets=tuple(sheets))
