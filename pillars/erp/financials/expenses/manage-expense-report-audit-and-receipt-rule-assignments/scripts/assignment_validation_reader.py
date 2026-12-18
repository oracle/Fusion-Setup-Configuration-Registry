"""Verify owned validation formulas without executing customer workbook content.

Only the deterministic ValidationData contract is exempted from the normal
formula rejection. Its caches never become assignment input or import proof.
"""
from datetime import date, timedelta
import hashlib
import io
import json
import math
import posixpath
import re
import zipfile
from xml.etree import ElementTree as ET

from assignment_layout import UI_SECTIONS, UI_SHEET
from assignment_semantics import AssignmentError, identity, validate_assignment
from assignment_spreadsheet import inspect_xlsx, _check_archive, _check_runtime

NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
REL = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
TAG = lambda name: '{%s}%s' % (NS, name)
VALIDATION_SHEET = 'ValidationData'
EPOCH = date(1899, 12, 30)


def _integer(value, minimum, maximum, label):
    if type(value) not in (int, float) or not math.isfinite(value) or value != int(value) or not minimum <= value <= maximum:
        raise AssignmentError('Invalid workbook validation ' + label + '.')
    return int(value)


def _column(number):
    result = ''
    while number:
        number, digit = divmod(number - 1, 26)
        result = chr(65 + digit) + result
    return result


def _context(cells):
    def get(column, row=1):
        cell = cells.get(_column(column) + str(row))
        if cell is None:
            return ''
        if cell['type'] == 'f':
            raise AssignmentError('Workbook validation metadata and saved history must be literal values.')
        return cell['value']
    if get(1) != 'FSCR_ASSIGNMENT_VALIDATION_V1' or get(2) not in ('classic_ui', 'fsm_migration'):
        raise AssignmentError('Unsupported workbook validation contract; regenerate the customer workbook.')
    ready = _integer(get(3), 0, 1, 'history readiness')
    last = _integer(get(4), 502, 2002, 'input range')
    unit = get(5)
    if not isinstance(unit, str) or any(ord(c) < 32 for c in unit):
        raise AssignmentError('Workbook validation Business Unit must be literal text.')
    counts = [_integer(get(column), 0, 10000, 'history count') for column in range(19, 23)]
    if sum(counts) > 10000:
        raise AssignmentError('Workbook validation history exceeds 10000 records.')
    if not ready:
        if any(counts):
            raise AssignmentError('Unverified workbook validation cannot declare saved history.')
        return None, unit or None, get(2), last
    records, positions = [], []
    for index, ((family, _), count) in enumerate(zip(UI_SECTIONS, counts)):
        first = 1 + index * 20
        for row in range(2, count + 2):
            start = _integer(get(first + 12, row), -693593, 2958465, 'saved Start Date')
            end = get(first + 13, row)
            name = get(first + 14, row)
            position = _integer(get(first + 16, row), 0, 9999, 'saved row order')
            if not isinstance(name, str) or not name.strip() or any(ord(c) < 32 for c in name):
                raise AssignmentError('Workbook saved rule names must be exact literal text.')
            try:
                record = {'BuName': unit, 'RuleSetType': family, 'RuleName': name,
                          'EffectiveStartDate': (EPOCH + timedelta(days=start)).isoformat(),
                          'EffectiveEndDate': '' if end == '' else
                              (EPOCH + timedelta(days=_integer(end, -693593, 2958465, 'saved End Date'))).isoformat()}
                validate_assignment(record)
            except (OverflowError, ValueError) as exc:
                raise AssignmentError('Workbook validation contains invalid saved dates.') from exc
            records.append((position, record))
            positions.append(position)
    if sorted(positions) != list(range(sum(counts))):
        raise AssignmentError('Workbook validation saved-history order is incomplete or ambiguous.')
    history = [row for _, row in sorted(records)]
    if len({identity(row) for row in history}) != len(history):
        raise AssignmentError('Workbook validation saved-history identities are ambiguous.')
    digest = hashlib.sha256(json.dumps(history, sort_keys=True, separators=(',', ':'),
                                     ensure_ascii=False).encode('utf-8')).hexdigest()
    if get(6) != digest:
        raise AssignmentError('Workbook validation history content differs from its binding.')
    context = {'schema_version': get(17), 'source': get(18), 'mode': get(2), 'complete': True,
               'environment': get(9), 'business_unit': unit, 'business_unit_id': get(10),
               'request_id': get(8), 'checked_at': get(7), 'history_captured_at': get(11),
               'history_ui_sha256': get(12),
               'baseline_sha256': {family: get(13 + index) for index, (family, _) in enumerate(UI_SECTIONS)},
               'history': history, 'history_sha256': digest}
    if (context['schema_version'] != '1.0' or context['source'] != 'verified_assignment_history'
            or not unit or not re.fullmatch(r'[1-9][0-9]*', str(context['business_unit_id']))
            or any(not isinstance(context[key], str) or not context[key] for key in
                   ('environment', 'request_id', 'checked_at', 'history_captured_at'))
            or any(not re.fullmatch(r'[a-f0-9]{64}', str(value)) for value in
                   [context['history_ui_sha256'], *context['baseline_sha256'].values()])):
        raise AssignmentError('Workbook validation provenance is incomplete.')
    return context, unit, get(2), last


def strip_owned_validation(data):
    """Return a formula-free intake copy plus literal snapshot context/evidence.

    This does not authenticate the supplied snapshot or refresh its evidence.
    Fresh target reference/history checks remain required before import.
    """
    # A large owned formula sheet can exceed ordinary input's 20 MB expanded
    # cap. Keep the compressed limit and all archive protections, and grant a
    # bounded 64 MB container allowance only before exact contract verification.
    # The stripped input must subsequently pass the ordinary 20 MB guards.
    try:
        _check_archive(data, max_expanded_bytes=64_000_000)
        _check_runtime()
    except AssignmentError:
        raise
    except (zipfile.BadZipFile, OSError, ValueError, RuntimeError, NotImplementedError, ET.ParseError) as exc:
        raise AssignmentError('Workbook validation archive is invalid.') from exc
    from openpyxl import load_workbook
    try:
        book = load_workbook(io.BytesIO(data), read_only=True, data_only=False, keep_links=False)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, SyntaxError,
            EOFError, zipfile.BadZipFile, NotImplementedError, ET.ParseError) as exc:
        raise AssignmentError('Workbook validation structure or cell data is invalid.') from exc
    cells = {}
    try:
        states = {sheet.title: sheet.sheet_state for sheet in book.worksheets}
        if VALIDATION_SHEET not in states:
            inspect_xlsx(data)  # retain the ordinary expanded-size contract
            return data, None, None
        if states != {UI_SHEET: 'visible', 'ReferenceData': 'veryHidden', VALIDATION_SHEET: 'veryHidden'}:
            raise AssignmentError('Validated customer workbook must retain its one visible input and two veryHidden backing sheets.')
        sheet = book[VALIDATION_SHEET]
        sheet.reset_dimensions()
        for number, row in enumerate(sheet.iter_rows(), 1):
            if number > 10001 or len(row) > 80:
                raise AssignmentError('Workbook validation data exceeds its bounded contract.')
            for cell in row:
                if cell.value in (None, ''):
                    continue
                if cell.data_type == 'e':
                    raise AssignmentError('Workbook validation contains an Excel error; regenerate it.')
                if cell.data_type == 'f':
                    if not isinstance(cell.value, str) or not cell.value.startswith('='):
                        raise AssignmentError('Workbook validation permits no array or unowned formulas.')
                    cells[cell.coordinate] = {'type': 'f', 'value': cell.value[1:]}
                elif type(cell.value) in (int, float) and math.isfinite(cell.value):
                    cells[cell.coordinate] = {'type': 'n', 'value': cell.value}
                elif isinstance(cell.value, str):
                    cells[cell.coordinate] = {'type': 's', 'value': cell.value}
                else:
                    raise AssignmentError('Workbook validation contains unsupported typed cells.')
    except AssignmentError:
        raise
    except (OSError, ValueError, KeyError, TypeError, AttributeError, SyntaxError,
            EOFError, zipfile.BadZipFile, NotImplementedError, ET.ParseError) as exc:
        raise AssignmentError('Workbook validation structure or cell data is invalid.') from exc
    finally:
        book.close()
    context, unit, mode, last = _context(cells)
    from assignment_excel_validation import validation_cells, validation_defined_names
    expected = validation_cells(context=context, business_unit=unit, last_row=last, mode=mode)
    expected = {key: value for key, value in expected.items()
                if value['type'] == 'f' or value['value'] not in (None, '')}
    if cells != expected:
        raise AssignmentError('Workbook validation formulas or backing cells were changed; regenerate the customer workbook.')
    names = validation_defined_names(context=context, business_unit=unit, last_row=last, mode=mode)
    output = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(data)) as source:
        workbook = ET.fromstring(source.read('xl/workbook.xml'))
        sheets = workbook.find(TAG('sheets'))
        entry = next(node for node in sheets if node.get('name') == VALIDATION_SHEET)
        rid = entry.get('{'+REL+'}id')
        rels = ET.fromstring(source.read('xl/_rels/workbook.xml.rels'))
        relationship = next(node for node in rels if node.get('Id') == rid)
        target = relationship.get('Target', '')
        member = posixpath.normpath(target.lstrip('/') if target.startswith('/') else 'xl/'+target)
        defined = workbook.find(TAG('definedNames'))
        owned_names = [node for node in defined if node.get('name', '').startswith('AV')]
        # Excel removes optional quotes from this simple worksheet name on
        # save. Accept that equivalent spelling only, never arbitrary names or
        # formulas masquerading as a named range.
        def canonical_range(value):
            if not isinstance(value, str) or not re.fullmatch(
                    r"(?:'ValidationData'|ValidationData)!\$[A-Z]{1,2}\$[1-9][0-9]*(?::\$[A-Z]{1,2}\$[1-9][0-9]*)?", value):
                raise AssignmentError('Workbook validation named range is not a supported literal range.')
            return value.replace("'ValidationData'!", 'ValidationData!', 1)
        actual_names = {node.get('name'): canonical_range(node.text) for node in owned_names}
        names = {name: canonical_range(value) for name, value in names.items()}
        if len(owned_names) != len(actual_names) or actual_names != names:
            raise AssignmentError('Workbook validation named ranges were changed; regenerate the customer workbook.')
        for node in list(defined):
            if node.get('name', '').startswith('AV'):
                defined.remove(node)
        sheets.remove(entry)
        rels.remove(relationship)
        content_types = ET.fromstring(source.read('[Content_Types].xml'))
        for node in list(content_types):
            if node.get('PartName') == '/'+member:
                content_types.remove(node)
        changed = {'xl/workbook.xml': ET.tostring(workbook),
                   'xl/_rels/workbook.xml.rels': ET.tostring(rels),
                   '[Content_Types].xml': ET.tostring(content_types)}
        with zipfile.ZipFile(output, 'w') as result:
            for info in source.infolist():
                if info.filename != member:
                    result.writestr(info, changed.get(info.filename, source.read(info.filename)))
    clean = output.getvalue()
    _check_archive(clean)
    evidence = {'sheet': VALIDATION_SHEET, 'sha256': hashlib.sha256(data).hexdigest(),
                'formula_contract': 'FSCR_ASSIGNMENT_VALIDATION_V1', 'mode': mode,
                'complete_snapshot_present': context is not None,
                'snapshot_authenticated_by_reader': False, 'formula_caches_used': False,
                'input_last_row': last, 'history_sha256': None if context is None else context['history_sha256']}
    return clean, context, evidence
