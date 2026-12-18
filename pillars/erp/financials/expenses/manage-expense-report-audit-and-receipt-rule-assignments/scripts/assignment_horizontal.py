"""Read the four UI assignment groups displayed beside one another.

The explicit shared Operation and Business Unit cells apply only to populated
family groups in that row. Hidden choice lists never establish import readiness.
"""
from datetime import date, datetime, time
import hashlib

from assignment_intake import map_table
from assignment_layout import UI_SECTIONS, UI_SHEET
from assignment_semantics import AssignmentError
from assignment_spreadsheet import inspect_xlsx


HORIZONTAL_FIRST_ROW = 3
HORIZONTAL_HEADERS = ('Operation *', 'Business Unit *') + ('Name *', 'Start Date *', 'End Date') * 4
HORIZONTAL_REFERENCE_SHEET = 'ReferenceData'
HORIZONTAL_GROUPS = tuple({'family': family, 'title': title,
                           'first_column': 3 + index * 3, 'last_column': 5 + index * 3}
                          for index, (family, title) in enumerate(UI_SECTIONS))
_FIELDS = ('Operation', 'BuName', 'RuleSetType', 'RuleName', 'EffectiveStartDate', 'EffectiveEndDate')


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
            kind = ('d' if isinstance(value, (date, time)) else 'b' if isinstance(value, bool)
                    else 's' if isinstance(value, str) else 'n')
            cells.append({'coordinate': _column(column) + str(number), 'data_type': kind,
                          'value': value.isoformat() if isinstance(value, (date, time)) else value})
        if cells:
            result.append({'source_row': number, 'cells': cells})
    return result


def _reference_layout(rows, *, business_unit):
    if _cell(rows, 1, 1) not in (None, ''):
        raise AssignmentError('ReferenceData!A1 must remain blank for empty dependent choices.')
    if _cell(rows, 2, 2) not in (None, '', business_unit):
        raise AssignmentError('Business Unit differs from the prepared rule-choice context; refresh the workbook.')
    for number, (family, title) in enumerate(UI_SECTIONS, 3):
        if tuple(_cell(rows, number, column) for column in range(1, 4)) != (
                title, f'AR_{family}_CREATE', f'AR_{family}_EDIT'):
            raise AssignmentError('ReferenceData must retain the exact Rule Type and dependent choice mapping.')
    allowed = {(2, 2)} | {(row, column) for row in range(3, 7) for column in range(1, 4)}
    for number, row in enumerate(rows, 1):
        for column, value in enumerate(row, 1):
            if value in (None, ''):
                continue
            if (column <= 4 and (number, column) not in allowed) or column > 12:
                raise AssignmentError(f'Unexpected reference input at ReferenceData!{_column(column)}{number}.')
            if column >= 5 and (not isinstance(value, str) or any(ord(char) < 32 for char in value)):
                raise AssignmentError('Dependent assignment rule choices must contain literal rule names.')


def _unassigned_questions(row, *, number):
    """Do not turn shared inputs into four invented assignments."""
    questions = [('RuleSetType', 'Which assignment group(s), rule name(s) and start date(s) should this row use? These identify the assignments to manage under the corresponding UI headings.')]
    if row[0] in (None, ''):
        questions.append(('Operation', 'Should this row create an assignment or edit an existing one? This determines how its assignment is matched.'))
    if row[1] in (None, ''):
        questions.append(('BuName', 'Which Business Unit should this row apply to? This identifies the assignment organization.'))
    return [{'record': None, 'source_row': number, 'family': None, 'sheet': UI_SHEET,
             'field': field, 'question': f'Row {number}: {question}'} for field, question in questions]


def read_horizontal_workbook(data, *, business_unit):
    """Return a complete grouped batch, or None for another supported layout."""
    original_data = data
    from assignment_validation_reader import strip_owned_validation
    data, validation_context, validation_evidence = strip_owned_validation(data)
    original_sha256 = hashlib.sha256(original_data).hexdigest()
    metadata = inspect_xlsx(data)
    sheets = {entry['name']: entry['state'] for entry in metadata['sheets']}
    if UI_SHEET not in sheets:
        return None
    inspected = inspect_xlsx(data, sheet=UI_SHEET)
    rows = inspected['rows']
    headers = tuple(_cell(rows, 2, column) for column in range(1, 15))
    candidate = (headers == HORIZONTAL_HEADERS or _cell(rows, 1, 1) == 'Assignment'
                 or any(_cell(rows, 1, group['first_column']) == group['title'] for group in HORIZONTAL_GROUPS))
    if not candidate:
        return None
    if sheets != {UI_SHEET: 'visible', HORIZONTAL_REFERENCE_SHEET: 'veryHidden'}:
        raise AssignmentError('The grouped customer layout requires one visible Rule Assignments sheet and one veryHidden ReferenceData sheet.')
    reference = inspect_xlsx(data, sheet=HORIZONTAL_REFERENCE_SHEET)
    if headers != HORIZONTAL_HEADERS:
        raise AssignmentError('Retain the shared Operation/Business Unit fields and Name/Start Date/End Date fields beneath each UI heading.')
    if any(number in inspected['hidden_rows'] for number in (1, 2)) or any(
            first <= 14 and last >= 1 for first, last in inspected['hidden_columns']):
        raise AssignmentError('Customer assignment group headings, headers and input columns must be visible.')
    captions = {1: 'Assignment', **{group['first_column']: group['title'] for group in HORIZONTAL_GROUPS}}
    if any(_cell(rows, 1, column) != title for column, title in captions.items()):
        raise AssignmentError('Retain the four exact UI assignment headings in their supported order.')
    for number, row in enumerate(rows, 1):
        for column, value in enumerate(row, 1):
            if value in (None, ''):
                continue
            if column > 14 or (number == 1 and column not in captions):
                raise AssignmentError(f'Unexpected input at {UI_SHEET}!{_column(column)}{number}; retain the supported assignment groups.')
            if number >= HORIZONTAL_FIRST_ROW and number in inspected['hidden_rows']:
                raise AssignmentError(f'{UI_SHEET}!{number}: populated assignment input rows must be visible.')
    _reference_layout(reference['rows'], business_unit=business_unit)
    source = {'sha256': original_sha256, 'sheet': UI_SHEET, 'header_row': 2,
              'last_row': len(rows), 'table_columns': 14, 'context_fields': {}, 'cells': _evidence(rows),
              'reference_sheet': HORIZONTAL_REFERENCE_SHEET, 'reference_cells': _evidence(reference['rows']),
              'unselected_sheets_imported': False}
    if validation_evidence is not None:
        source['workbook_validation'] = validation_evidence
        if validation_context is not None and validation_context['business_unit'] != business_unit:
            raise AssignmentError('Workbook validation Business Unit differs from the current request.')
    result = {'changes': [], 'questions': [], 'source_evidence': [], 'source_only_headers': [],
              'spreadsheet_source': source, 'spreadsheet_sources': [source], 'import_ready': False}
    for number in range(HORIZONTAL_FIRST_ROW, len(rows) + 1):
        row = [_cell(rows, number, column) for column in range(1, 15)]
        if all(value in (None, '') for value in row):
            continue
        if row[1] not in (None, '', business_unit):
            raise AssignmentError(f'{UI_SHEET}!B{number}: Business Unit differs from the current request; confirm the exact value.')
        if row[0] not in (None, '', 'Create', 'Edit'):
            raise AssignmentError(f'{UI_SHEET}!A{number}: requires Create or Edit.')
        used = [group for group in HORIZONTAL_GROUPS
                if any(value not in (None, '') for value in row[group['first_column'] - 1:group['last_column']])]
        if not used:
            result['questions'].extend(_unassigned_questions(row, number=number))
            result['source_evidence'].append({'source_row': number, 'family': None, 'sheet': UI_SHEET,
                'group': None, 'values': dict(zip(HORIZONTAL_HEADERS[:2], row[:2]))})
        shared_questions = {}
        for group in used:
            first = group['first_column']
            original = row[first - 1:group['last_column']]
            values = list(original)
            for index in (1, 2):
                if isinstance(values[index], datetime):
                    if values[index].time() != time(0):
                        raise AssignmentError('Assignment effective dates must not contain a time of day.')
                    values[index] = values[index].date()
            mapped = map_table(_FIELDS, [[row[0], row[1], group['family'], *values]])
            record = len(result['changes']) + 1
            result['changes'].extend(mapped['changes'])
            coordinates = {'Operation': 'A', 'BuName': 'B', 'RuleName': _column(first),
                           'EffectiveStartDate': _column(first + 1), 'EffectiveEndDate': _column(first + 2)}
            for question in mapped['questions']:
                question.update(record=record, source_row=number, family=group['family'], sheet=UI_SHEET,
                                group=group['title'], coordinate=coordinates[question['field']] + str(number))
                if question['field'] in ('Operation', 'BuName'):
                    field = question['field']
                    if field not in shared_questions:
                        prompt = ('Should this row create assignments or edit existing assignments? Its Operation applies to every populated assignment group.'
                                  if field == 'Operation' else
                                  'Which Business Unit should these assignments apply to? The shared Business Unit applies to every populated group in this row.')
                        question.update(record=None, family=None, group=None,
                                        affected_families=[], affected_records=[],
                                        question=f'Row {number}: {prompt}')
                        shared_questions[field] = question
                        result['questions'].append(question)
                    shared_questions[field]['affected_families'].append(group['family'])
                    shared_questions[field]['affected_records'].append(record)
                    continue
                if question['question'].startswith('Assignment 1:'):
                    question['question'] = f'Assignment {record}:' + question['question'][13:]
                result['questions'].append(question)
            result['source_evidence'].append({'source_row': number, 'family': group['family'], 'sheet': UI_SHEET,
                'group': group['title'], 'column_range': _column(first) + ':' + _column(group['last_column']),
                'values': dict(zip(('Operation *', 'Business Unit *', 'Name *', 'Start Date *', 'End Date'),
                                   [row[0], row[1], *original]))})
    if validation_context is not None and result['changes'] and not result['questions']:
        choices = {family: {_cell(reference['rows'], number, 5 + index * 2)
                            for number in range(1, len(reference['rows']) + 1)}
                   for index, (family, _) in enumerate(UI_SECTIONS)}
        for change in result['changes']:
            row = change['assignment']
            if change['operation'] == 'Create' and row['RuleName'] not in choices[row['RuleSetType']]:
                raise AssignmentError('Create Name must exactly match the prepared rule choices for its assignment family.')
        from assignment_workbook_policy import recheck_workbook_changes
        recheck_workbook_changes(result['changes'], validation_context)
    return result
