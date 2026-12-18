"""Prepare workbook data from workflow-captured evidence; no live calls or writes."""
from copy import deepcopy
import hashlib
import json

from assignment_routes import family_contract
from assignment_grid import read_grid_workbook
from assignment_horizontal import read_horizontal_workbook
from assignment_layout import UI_HEADERS, UI_SECTIONS, UI_SHEET
from assignment_semantics import AssignmentError, reconcile_assignments
from assignment_spreadsheet import inspect_xlsx, read_xlsx
from reference_checks import (ReferenceError, _observation_time, business_unit_identity,
                              crosscheck_assignment_history, crosscheck_rule_choices)


SHEETS = {"AUDIT_RULE": "Audit Selection Rules", "AUDIT_LIST": "Audit List Rules",
          "EXPENSE_TYPE": "Template and Type Rules", "RECEIPT": "Receipt and Notification Rules"}


def prepare_workbook_model(*, environment, business_unit, request_id, request_started_at,
                           checked_at, business_unit_pages, choice_capture,
                           history_capture, snapshots, raw_choice_ui, raw_history_ui,
                           changes=None, validation_mode='classic_ui', allow_empty_families=False):
    """Bind current-request BU, selector and complete-history evidence together.

    Inputs must come from the declared reference workflow. These checks cannot
    authenticate their origin, authorize import or repair incomplete providers.
    No saved test values or source-system defaults are applied.
    """
    if validation_mode not in ('classic_ui', 'fsm_migration'):
        raise AssignmentError('Select classic_ui or fsm_migration workbook validation mode.')
    unit = business_unit_identity(business_unit_pages, requested_name=business_unit,
                                 environment=environment, expected_environment=environment)
    if (not isinstance(choice_capture, dict) or choice_capture.get("request_id") != request_id
            or not _observation_time(request_started_at) <= _observation_time(choice_capture.get("captured_at"))
                   <= _observation_time(checked_at)):
        raise ReferenceError("Workbook rule choices must be captured for the current request.")
    choices = crosscheck_rule_choices(choice_capture, snapshots, environment=environment,
                                     business_unit=business_unit, raw_ui_capture=raw_choice_ui,
                                     allow_empty_families=allow_empty_families)
    history = crosscheck_assignment_history(history_capture, snapshots,
        environment=environment, business_unit=business_unit,
        business_unit_id=unit["BusinessUnitId"], request_id=request_id,
        request_started_at=request_started_at, checked_at=checked_at, raw_ui_capture=raw_history_ui)
    checked = _observation_time(checked_at)
    if any((checked - _observation_time(capture.get("captured_at"))).total_seconds() > 3600
           for capture in (choice_capture, history_capture)):
        raise ReferenceError("Refresh workbook choices and history captured more than one hour ago.")
    # Retain the complete verified inventory for workbook identity/overlap
    # checks. Source-only UI/audit fields stay in the capture evidence rather
    # than becoming extra workbook fields or untrusted formula inputs.
    if len(history['assignments']) > 10000:
        raise AssignmentError('Workbook validation supports at most 10,000 history records; do not truncate complete history.')
    fields = ('BuName', 'RuleSetType', 'RuleName', 'EffectiveStartDate', 'EffectiveEndDate')
    retained_history = [{field: row.get(field) or '' for field in fields}
                        for row in history['assignments']]
    context = {'schema_version': '1.0', 'source': 'verified_assignment_history',
               'mode': validation_mode, 'complete': True, 'environment': environment,
               'business_unit': business_unit, 'business_unit_id': str(unit['BusinessUnitId']),
               'request_id': request_id, 'checked_at': checked_at,
               'history_captured_at': history['captured_at'],
               'history_ui_sha256': history['ui_sha256'],
               'baseline_sha256': deepcopy(history['baseline_sha256']),
               'history': retained_history,
               'history_sha256': hashlib.sha256(json.dumps(retained_history, sort_keys=True,
                   separators=(',', ':'), ensure_ascii=False).encode('utf-8')).hexdigest()}
    changes = [] if changes is None else changes
    if not isinstance(changes, list):
        raise AssignmentError("Workbook changes must be a reviewed list of assignment changes.")
    if changes:
        reconcile_assignments(changes, history["assignments"], complete_inventory=True)
    tabs = {}
    for family, title in SHEETS.items():
        selected = [change for change in changes if change["assignment"].get("RuleSetType") == family]
        for change in selected:
            row = change["assignment"]
            if row["BuName"] != business_unit:
                raise AssignmentError("A workbook contains assignments for only its selected Business Unit.")
            if change["operation"] == "Create" and row["RuleName"] not in choices["families"][family]["names"]:
                raise AssignmentError("A create requires an exact selectable rule in the target Business Unit.")
        if len(selected) > 500:
            raise AssignmentError("Split more than 500 assignments per family into reviewed batches.")
        tabs[family] = {"title": title, "label": family_contract(family)["label"],
                        "names": deepcopy(choices["families"][family]["names"]),
                        "edit_names": list(dict.fromkeys(row["RuleName"] for row in history["assignments"]
                                                        if row["RuleSetType"] == family)),
                        "rows": [{"operation": c["operation"], **deepcopy(c["assignment"])} for c in selected]}
    model = {"schema_version": "1.0", "environment": environment, "business_unit": business_unit,
            "business_unit_id": unit["BusinessUnitId"], "request_id": request_id,
            "request_started_at": request_started_at, "checked_at": checked_at, "tabs": tabs,
            "choices_captured_at": choice_capture["captured_at"],
            "history_captured_at": history_capture["captured_at"],
            "provenance": {"choices_ui_sha256": choices["ui_sha256"],
                           "history_ui_sha256": history["ui_sha256"],
                           "baseline_sha256": history["baseline_sha256"]},
            "validation_context": context,
            "import_ready": False}
    empty = sorted(family for family in SHEETS if not tabs[family]['names'])
    if empty:
        model['verified_empty_create_families'] = empty
    return model


def _cell(rows, row, column):
    return rows[row - 1][column - 1] if row <= len(rows) and column <= len(rows[row - 1]) else None


def _customer_layout(data):
    """Distinguish the explicit customer layouts without guessing a family."""
    metadata = inspect_xlsx(data)
    names = {entry['name'] for entry in metadata['sheets']}
    if UI_SHEET not in names:
        return None
    if names & set(SHEETS.values()):
        raise AssignmentError('Workbook mixes single-sheet and legacy assignment layouts; select one layout.')
    if any(entry['state'] == 'visible' and entry['name'] != UI_SHEET for entry in metadata['sheets']):
        raise AssignmentError('The customer assignment layout requires one visible Rule Assignments sheet.')
    if next(entry['state'] for entry in metadata['sheets'] if entry['name'] == UI_SHEET) != 'visible':
        raise AssignmentError('The Rule Assignments worksheet must be visible.')
    inspected = inspect_xlsx(data, sheet=UI_SHEET)
    rows = inspected['rows']
    if any(first <= 4 and last >= 1 for first, last in inspected['hidden_columns']):
        raise AssignmentError('Customer assignment headings and input columns must be visible.')
    sections = []
    for family, title in UI_SECTIONS:
        matches = [number for number, row in enumerate(rows, 1) if row and row[0] == title]
        if len(matches) != 1:
            raise AssignmentError('Each exact assignment section heading must appear once in column A.')
        heading = matches[0]
        if heading in inspected['hidden_rows'] or heading + 1 in inspected['hidden_rows']:
            raise AssignmentError('Customer assignment section headings and headers must be visible.')
        if tuple(_cell(rows, heading + 1, col) for col in range(1, 5)) != UI_HEADERS:
            raise AssignmentError('Customer assignment section headers differ from the supported Action/Name/date layout.')
        sections.append({'family': family, 'title': title, 'heading_row': heading,
                         'header_row': heading + 1, 'first_row': heading + 2})
    headings = [section['heading_row'] for section in sections]
    if headings != sorted(headings) or headings[0] < 4:
        raise AssignmentError('Assignment sections must retain the supported FSM heading order.')
    for index, section in enumerate(sections):
        if index + 1 < len(sections):
            last = sections[index + 1]['heading_row'] - 2
            spacer = last + 1
            if any(_cell(rows, spacer, col) not in (None, '') for col in range(1, 5)):
                raise AssignmentError('Unexpected assignment data in a section spacer; retain a blank row before the next heading.')
        else:
            last = max([section['first_row'] + 4] + [number for number in range(section['first_row'], len(rows) + 1)
                       if any(_cell(rows, number, col) not in (None, '') for col in range(1, 5))])
        if last < section['first_row']:
            raise AssignmentError('Every assignment section needs its own bounded input rows.')
        section['last_row'] = last
        section['nonempty'] = any(_cell(rows, number, col) not in (None, '')
                                  for number in range(section['first_row'], last + 1) for col in range(1, 5))
    # Do not silently discard a pasted assignment in the visible gaps above or
    # between the owned tables. Hidden backing choices remain separate evidence.
    allowed = {(2, 1), (2, 2)}
    for section in sections:
        allowed.add((section['heading_row'], 1))
        allowed.update((section['header_row'], column) for column in range(1, 5))
        allowed.update((number, column) for number in range(section['first_row'], section['last_row'] + 1)
                       for column in range(1, 5))
    for number, row in enumerate(rows, 1):
        for column, value in enumerate(row[:4], 1):
            if value not in (None, '') and (number, column) not in allowed:
                address = chr(64 + column) + str(number)
                raise AssignmentError(f'Unexpected input at {UI_SHEET}!{address}; enter assignments only in their section input rows.')
    inspected['sections'] = sections
    return inspected


def _read_ui_section(data, *, section, business_unit, layout):
    rows = layout['rows']
    if _cell(rows, 2, 1) != 'Business Unit *' or _cell(rows, 2, 2) != business_unit:
        raise AssignmentError('Workbook context differs from the current request; reconcile it before intake.')
    # A populated selector binding must agree with the current BU; changing the
    # visible cell cannot silently rebind the retained rule/history choices.
    selected = _cell(rows, 1, 17)
    if selected not in (None, '', business_unit):
        raise AssignmentError('Business Unit differs from the prepared rule-choice context; refresh the workbook.')
    if not section['nonempty']:
        return {'changes': [], 'questions': [], 'source_evidence': [], 'source_only_headers': [],
                'spreadsheet_source': {'sha256': hashlib.sha256(data).hexdigest(), 'sheet': UI_SHEET,
                    'header_row': section['header_row'], 'last_row': section['last_row'],
                    'table_columns': 4, 'context_fields': {'BuName': business_unit, 'RuleSetType': section['family']},
                    'cells': [], 'unselected_sheets_imported': False}, 'import_ready': False}
    header = section['header_row']
    return read_xlsx(data, sheet=UI_SHEET, header_row=header, last_row=section['last_row'], column_count=4,
                     context_fields={'BuName': business_unit, 'RuleSetType': section['family']},
                     expected_cells={'A2': 'Business Unit *', 'B2': business_unit,
                                     'A' + str(section['heading_row']): section['title'],
                                     **{col + str(header): title for col, title in zip('ABCD', UI_HEADERS)}},
                     header_aliases={'Action *': 'Operation', 'Name *': 'Name', 'Start Date *': 'Start Date'},
                     column_mapping={'Name': 'RuleName', 'End Date': 'EffectiveEndDate'})


def _read_legacy_sheet(data, *, family, business_unit):
    return read_xlsx(data, sheet=SHEETS[family], header_row=4, column_count=4,
                     context_fields={"BuName": business_unit, "RuleSetType": family},
                     expected_cells={"A2": ("Business Unit", "Business Unit *"), "B2": business_unit,
                                     "A4": ("Operation", "Operation *"), "B4": ("Name", "Name *"),
                                     "C4": ("Start Date", "Start Date *"), "D4": "End Date"},
                     header_aliases={"Operation *": "Operation", "Name *": "Name", "Start Date *": "Start Date"},
                     column_mapping={"Name": "RuleName", "End Date": "EffectiveEndDate"})


def read_customer_sheet(data, *, family, business_unit=None):
    """Read one requested family after validating the complete customer workbook.

    Workbook validation can be bypassed by paste. Re-run current-request
    reference/history reconciliation after intake; the workbook proves neither.
    Editable End Date blanks preserve existing values; clearing is unsupported.
    """
    if family not in SHEETS:
        raise AssignmentError("Select the exact assignment family for this workbook.")
    from assignment_row_bu_reader import read_row_bu_workbook
    from assignment_multi_bu_reader import read_multi_bu_workbook
    from assignment_inline_bu_reader import read_inline_bu_workbook
    from assignment_shared_bu_reader import read_shared_bu_workbook
    shared = read_row_bu_workbook(data, business_unit=business_unit)
    if shared is None:
        shared = read_multi_bu_workbook(data, business_unit=business_unit)
    if shared is None:
        shared = read_inline_bu_workbook(data, business_unit=business_unit)
    if shared is None:
        shared = read_shared_bu_workbook(data, business_unit=business_unit)
    if shared is not None:
        shared['changes'] = [change for change in shared['changes']
                             if change['assignment'].get('RuleSetType') == family]
        shared['source_evidence'] = [record for record in shared['source_evidence']
                                    if record['family'] in (None, family)]
        return shared
    if not isinstance(business_unit, str) or not business_unit:
        raise AssignmentError("Select the exact assignment family and Business Unit for this workbook.")
    horizontal = read_horizontal_workbook(data, business_unit=business_unit)
    if horizontal is not None:
        horizontal['changes'] = [change for change in horizontal['changes']
                                 if change['assignment'].get('RuleSetType') == family]
        horizontal['source_evidence'] = [record for record in horizontal['source_evidence']
                                         if record['family'] in (None, family)]
        return horizontal
    grid = read_grid_workbook(data, business_unit=business_unit)
    if grid is not None:
        # Validate the complete customer batch before selecting its family.
        # Retain all unresolved input questions so another family's incomplete
        # row cannot disappear merely because this API selected one family.
        grid['changes'] = [change for change in grid['changes']
                           if change['assignment'].get('RuleSetType') == family]
        grid['source_evidence'] = [record for record in grid['source_evidence']
                                   if record['family'] == family]
        return grid
    layout = _customer_layout(data)
    if layout is None:
        return _read_legacy_sheet(data, family=family, business_unit=business_unit)
    section = next(entry for entry in layout['sections'] if entry['family'] == family)
    return _read_ui_section(data, section=section, business_unit=business_unit, layout=layout)


def read_customer_workbook(data, *, business_unit=None):
    """Combine nonempty customer sections without returning a partial batch."""
    from assignment_row_bu_reader import read_row_bu_workbook
    from assignment_multi_bu_reader import read_multi_bu_workbook
    from assignment_inline_bu_reader import read_inline_bu_workbook
    from assignment_shared_bu_reader import read_shared_bu_workbook
    shared = read_row_bu_workbook(data, business_unit=business_unit)
    if shared is None:
        shared = read_multi_bu_workbook(data, business_unit=business_unit)
    if shared is None:
        shared = read_inline_bu_workbook(data, business_unit=business_unit)
    if shared is None:
        shared = read_shared_bu_workbook(data, business_unit=business_unit)
    if shared is not None:
        return shared
    if not isinstance(business_unit, str) or not business_unit:
        raise AssignmentError('Select the exact Business Unit for this workbook.')
    horizontal = read_horizontal_workbook(data, business_unit=business_unit)
    if horizontal is not None:
        return horizontal
    grid = read_grid_workbook(data, business_unit=business_unit)
    if grid is not None:
        return grid
    layout = _customer_layout(data)
    results = []
    if layout is not None:
        for section in layout['sections']:
            result = _read_ui_section(data, section=section, business_unit=business_unit, layout=layout)
            if result['changes']:
                results.append((section['family'], result))
    else:
        metadata = inspect_xlsx(data)
        names = {entry['name'] for entry in metadata['sheets']}
        families = [family for family, _ in UI_SECTIONS if SHEETS[family] in names]
        if not families:
            raise AssignmentError('No supported customer assignment layout was supplied.')
        for family in families:
            inspected = inspect_xlsx(data, sheet=SHEETS[family])
            rows = inspected['rows']
            if (_cell(rows, 2, 1) not in ('Business Unit', 'Business Unit *')
                    or _cell(rows, 2, 2) != business_unit
                    or _cell(rows, 4, 1) not in ('Operation', 'Operation *')
                    or _cell(rows, 4, 2) not in ('Name', 'Name *')
                    or _cell(rows, 4, 3) not in ('Start Date', 'Start Date *')
                    or _cell(rows, 4, 4) != 'End Date'):
                raise AssignmentError('Workbook context differs from the current request; reconcile it before intake.')
            if any(value not in (None, '') for row in inspected['rows'][4:] for value in row[:4]):
                results.append((family, _read_legacy_sheet(data, family=family, business_unit=business_unit)))
    combined = {'changes': [], 'questions': [], 'source_evidence': [], 'source_only_headers': [],
                'spreadsheet_sources': [], 'import_ready': False}
    for family, result in results:
        offset = len(combined['changes'])
        combined['changes'].extend(result['changes'])
        for question in result['questions']:
            combined['questions'].append({**question, 'record': question['record'] + offset,
                                          'family': family, 'sheet': result['spreadsheet_source']['sheet']})
        combined['source_evidence'].extend({**row, 'family': family,
                                           'sheet': result['spreadsheet_source']['sheet']}
                                          for row in result['source_evidence'])
        combined['spreadsheet_sources'].append(result['spreadsheet_source'])
        combined['source_only_headers'].extend(header for header in result['source_only_headers']
                                                if header not in combined['source_only_headers'])
    return combined
