"""Read the horizontal Expenses customer grid without applying business defaults.

The hidden lists improve entry but do not establish current reference readiness.
Every populated row remains subject to current-request reference reconciliation.
"""
from datetime import date, datetime, time
import hashlib

from assignment_intake import _family_questions, map_table
from assignment_layout import UI_SECTIONS, UI_SHEET
from assignment_semantics import AssignmentError
from assignment_spreadsheet import inspect_xlsx


GRID_HEADERS = ('Operation *', 'Name *', 'Business Unit *', 'Rule Type *',
                'Start Date *', 'End Date')
GRID_FIRST_ROW = 3
GRID_REFERENCE_SHEET = 'ReferenceData'
GRID_GROUPS = (('A1:D1', 'Rule Assignment'), ('E1:F1', 'Effective Dates'))
_FIELDS = ('Operation', 'RuleName', 'BuName', 'RuleSetType',
           'EffectiveStartDate', 'EffectiveEndDate')
_FAMILIES = {label: family for family, label in UI_SECTIONS}


def _cell(rows, row, column):
    return rows[row - 1][column - 1] if row <= len(rows) and column <= len(rows[row - 1]) else None


def _column(number):
    result = ''
    while number:
        number, digit = divmod(number - 1, 26)
        result = chr(65 + digit) + result
    return result


def _evidence(rows):
    result = []
    for number, row in enumerate(rows, 1):
        cells = []
        for column, value in enumerate(row, 1):
            if value in (None, ''):
                continue
            kind = ('d' if isinstance(value, (date, time)) else
                    'b' if isinstance(value, bool) else 's' if isinstance(value, str) else 'n')
            cells.append({'coordinate': _column(column) + str(number), 'data_type': kind,
                          'value': value.isoformat() if isinstance(value, (date, time)) else value})
        if cells:
            result.append({'source_row': number, 'cells': cells})
    return result


def read_grid_workbook(data, *, business_unit):
    """Return a validated flat-grid batch, or None for a previous layout.

    Mapping happens only after both complete worksheets pass the common XLSX
    formula/error scan and structural checks. Missing supported inputs become
    questions; an explicit conflicting value rejects the complete batch.
    """
    metadata = inspect_xlsx(data)
    sheets = {entry['name']: entry['state'] for entry in metadata['sheets']}
    if UI_SHEET not in sheets:
        if GRID_REFERENCE_SHEET in sheets:
            raise AssignmentError('ReferenceData requires the supported Rule Assignments grid.')
        return None
    inspected = inspect_xlsx(data, sheet=UI_SHEET)
    rows = inspected['rows']
    headers = tuple(_cell(rows, 2, column) for column in range(1, 7))
    if headers != GRID_HEADERS and GRID_REFERENCE_SHEET not in sheets:
        return None
    if sheets != {UI_SHEET: 'visible', GRID_REFERENCE_SHEET: 'veryHidden'}:
        raise AssignmentError('The customer grid requires one visible Rule Assignments sheet and one veryHidden ReferenceData sheet.')
    reference = inspect_xlsx(data, sheet=GRID_REFERENCE_SHEET)
    references = reference['rows']
    if headers != GRID_HEADERS:
        raise AssignmentError('Customer assignment grid headers differ from the supported Operation/Name/Business Unit/Rule Type/date layout.')
    if any(row in inspected['hidden_rows'] for row in (1, 2)) or any(
            first <= 6 and last >= 1 for first, last in inspected['hidden_columns']):
        raise AssignmentError('Customer assignment group headings, headers and input columns must be visible.')
    for number, row in enumerate(rows, 1):
        for column, value in enumerate(row, 1):
            if value in (None, ''):
                continue
            if column > 6 or (number == 1 and column not in (1, 5)):
                raise AssignmentError(f'Unexpected input at {UI_SHEET}!{_column(column)}{number}; retain the six supported assignment columns.')
    if _cell(rows, 1, 1) != 'Rule Assignment' or _cell(rows, 1, 5) != 'Effective Dates':
        raise AssignmentError('Retain the Rule Assignment and Effective Dates group headings.')
    if _cell(references, 1, 1) not in (None, ''):
        raise AssignmentError('ReferenceData!A1 must remain blank for empty dependent choices.')
    if _cell(references, 2, 2) not in (None, '', business_unit):
        raise AssignmentError('Business Unit differs from the prepared rule-choice context; refresh the workbook.')
    for number, (family, label) in enumerate(UI_SECTIONS, 3):
        expected = (label, f'AR_{family}_CREATE', f'AR_{family}_EDIT')
        if tuple(_cell(references, number, column) for column in range(1, 4)) != expected:
            raise AssignmentError('ReferenceData must retain the exact Rule Type and dependent choice mapping.')
    # A:D contain only the selector context and type map. E:L contain literal
    # rule names; arbitrary hidden inputs are not additional assignment fields.
    allowed_reference = {(2, 2)} | {(row, column) for row in range(3, 7) for column in range(1, 4)}
    for number, row in enumerate(references, 1):
        for column, value in enumerate(row, 1):
            if value in (None, ''):
                continue
            if (column <= 4 and (number, column) not in allowed_reference) or column > 12:
                raise AssignmentError(f'Unexpected reference input at {GRID_REFERENCE_SHEET}!{_column(column)}{number}.')
            if column >= 5 and (not isinstance(value, str) or any(ord(char) < 32 for char in value)):
                raise AssignmentError('Dependent assignment rule choices must contain literal rule names.')
    source = {'sha256': hashlib.sha256(data).hexdigest(), 'sheet': UI_SHEET,
              'header_row': GRID_FIRST_ROW - 1, 'last_row': len(rows), 'table_columns': 6,
              'context_fields': {}, 'cells': _evidence(rows), 'reference_sheet': GRID_REFERENCE_SHEET,
              'reference_cells': _evidence(references), 'unselected_sheets_imported': False}
    original_rows, mapped_rows = [], []
    for number, source_row in enumerate(rows[GRID_FIRST_ROW - 1:], GRID_FIRST_ROW):
        original = list(source_row[:6]) + [None] * max(0, 6 - len(source_row))
        row = list(original)
        if any(value not in (None, '') for value in row):
            if row[2] not in (None, '', business_unit):
                raise AssignmentError(f'{UI_SHEET}!C{number}: Business Unit differs from the current request; confirm the exact value.')
            if row[3] not in (None, ''):
                if row[3] not in _FAMILIES:
                    raise AssignmentError(f'{UI_SHEET}!D{number}: select an exact supported Rule Type label.')
                row[3] = _FAMILIES[row[3]]
            for index in (4, 5):
                if isinstance(row[index], datetime):
                    if row[index].time() != time(0):
                        raise AssignmentError('Assignment effective dates must not contain a time of day.')
                    row[index] = row[index].date()
        original_rows.append(original)
        mapped_rows.append(row)
    result = {'changes': [], 'questions': [], 'source_evidence': [],
              'source_only_headers': [], 'import_ready': False}
    # Accumulate locally and return only after every populated row passes. An
    # Operation-only row is recognizable in this fixed customer contract: it
    # needs supported input questions rather than an invented assignment.
    for source_index, row in enumerate(mapped_rows):
        if all(value in (None, '') for value in row):
            continue
        if all(value in (None, '') for value in row[1:]):
            if row[0] not in ('Create', 'Edit'):
                raise AssignmentError(f'{UI_SHEET}!A{source_index + GRID_FIRST_ROW}: requires Create or Edit.')
            change = {'operation': row[0], 'assignment': {}}
            questions = _family_questions([{'Operation': row[0]}])
        else:
            mapped = map_table(GRID_HEADERS, [row], column_mapping=dict(zip(GRID_HEADERS, _FIELDS)))
            change = mapped['changes'][0]
            questions = mapped['questions']
        family = change['assignment'].get('RuleSetType')
        number = source_index + GRID_FIRST_ROW
        record_number = len(result['changes']) + 1
        result['changes'].append(change)
        for question in questions:
            question.update(record=record_number, source_row=number, family=family, sheet=UI_SHEET)
            # map_table numbers a one-row table as Assignment 1; retain the
            # actual customer record number in the collected question text.
            if question['question'].startswith('Assignment 1:'):
                question['question'] = 'Assignment ' + str(record_number) + ':' + question['question'][13:]
            result['questions'].append(question)
        # Retain the submitted UI label and typed cells, before family/date
        # normalization. JSON-ready typed detail is also retained above.
        result['source_evidence'].append({'source_row': number,
            'values': dict(zip(GRID_HEADERS, original_rows[source_index])), 'family': family, 'sheet': UI_SHEET})
    result['spreadsheet_source'] = source
    result['spreadsheet_sources'] = [source]
    return result
