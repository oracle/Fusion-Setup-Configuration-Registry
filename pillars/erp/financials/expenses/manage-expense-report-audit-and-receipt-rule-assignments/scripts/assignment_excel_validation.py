"""Deterministic scalar Excel validation helpers; no external I/O or evaluation.

ValidationData is an owned, veryHidden calculation sheet. Its literal cells and
exact formula text form a strict contract for the reader; formula caches never
establish business values or reference readiness.
"""
from datetime import date
from xml.etree import ElementTree as ET

from assignment_layout import UI_SECTIONS, UI_SHEET


VALIDATION_SHEET = 'ValidationData'
VALIDATION_MARKER = 'FSCR_ASSIGNMENT_VALIDATION_V1'
NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
TAG = lambda name: '{%s}%s' % (NS, name)
INFINITY = 2958465
MAX_HISTORY = 10000
BLOCK_WIDTH = 20
INPUT_FIELDS = ('S', 'E', 'A', 'M', 'I', 'D', 'K', 'O', 'T', 'U', 'V')
HISTORY_FIELDS = {'HS': 12, 'HE': 13, 'HN': 14, 'HX': 15}
POLICY_OFFSET = 17


def column(number):
    result = ''
    while number:
        number, digit = divmod(number - 1, 26)
        result = chr(65 + digit) + result
    return result


def history_serial(value):
    """Retain pre-1900 history numerically; customer entry still begins at 61."""
    if value in (None, ''):
        return None
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value:
        raise ValueError('Validation history requires canonical dates.')
    return (parsed - date(1899, 12, 30)).days


def _context(context, business_unit, mode):
    if mode not in ('classic_ui', 'fsm_migration'):
        raise ValueError('Specify the declared workbook validation mode.')
    if context is None:
        return {'mode': mode, 'complete': False, 'business_unit': business_unit or '', 'history': []}
    if not isinstance(context, dict) or context.get('mode') not in ('classic_ui', 'fsm_migration'):
        raise ValueError('Workbook validation context is malformed.')
    history = context.get('history', [])
    if not isinstance(history, list) or len(history) > MAX_HISTORY:
        raise ValueError('Workbook validation history exceeds the supported complete inventory.')
    return context


def validation_defined_names(*, context=None, business_unit=None, last_row=502, mode='classic_ui'):
    context = _context(context, business_unit, mode)
    if type(last_row) is not int or not 502 <= last_row <= 2002:
        raise ValueError('Validation helpers require 500 to 2000 customer rows.')
    count = last_row - 2
    names = {'AV_MODE': '$B$1', 'AV_READY': '$C$1', 'AV_BU': '$E$1'}
    for index, (family, _) in enumerate(UI_SECTIONS):
        first = 1 + BLOCK_WIDTH * index
        for offset, suffix in enumerate(INPUT_FIELDS):
            col = column(first + offset)
            names[f'AV{index}{suffix}'] = f'${col}$2:${col}${count + 1}'
        col = column(first + POLICY_OFFSET)
        names[f'AV{index}P'] = f'${col}$2:${col}${count + 1}'
        height = max(1, sum(row['RuleSetType'] == family for row in context.get('history', [])))
        for suffix, offset in HISTORY_FIELDS.items():
            col = column(first + offset)
            names[f'AV{index}{suffix}'] = f'${col}$2:${col}${height + 1}'
    return {name: "'" + VALIDATION_SHEET + "'!" + ref for name, ref in names.items()}


def validation_cells(*, context=None, business_unit=None, last_row=502, mode='classic_ui'):
    """Return coordinate -> {type: s/n/f, value}; formulas omit their leading =.

    Original history order is retained in each block's offset16 literal, allowing
    reconstruction of the context's canonical history hash without relying on
    formula results. Empty literal cells are omitted from this exact contract.
    """
    context = _context(context, business_unit, mode)
    validation_defined_names(context=context, business_unit=business_unit,
                             last_row=last_row, mode=mode)
    history = context.get('history', [])
    ready = context.get('complete') is True
    result = {}

    def put(address, value, kind=None):
        if value in (None, ''):
            return
        if kind is None:
            kind = 'n' if type(value) is int else 's'
        result[address] = {'type': kind, 'value': value}

    metadata = [VALIDATION_MARKER, context['mode'], int(ready), last_row,
                context.get('business_unit', business_unit or '')]
    fields = ('history_sha256', 'checked_at', 'request_id', 'environment',
              'business_unit_id', 'history_captured_at', 'history_ui_sha256')
    metadata.extend(context.get(field, '') if ready else '' for field in fields)
    metadata.extend(context.get('baseline_sha256', {}).get(family, '') if ready else ''
                    for family, _ in UI_SECTIONS)
    metadata.extend((context.get('schema_version', '') if ready else '',
                     context.get('source', '') if ready else ''))
    metadata.extend(sum(row['RuleSetType'] == family for row in history) for family, _ in UI_SECTIONS)
    for index, value in enumerate(metadata, 1):
        put(column(index) + '1', value)

    for index, (family, _) in enumerate(UI_SECTIONS):
        first = 1 + BLOCK_WIDTH * index
        short = lambda suffix: f'AV{index}{suffix}'
        entries = [(number, row) for number, row in enumerate(history) if row['RuleSetType'] == family]
        for hidden_row, (original, row) in enumerate(entries, 2):
            for offset, value in ((12, history_serial(row['EffectiveStartDate'])),
                                  (13, history_serial(row.get('EffectiveEndDate'))),
                                  (14, row['RuleName']), (16, original)):
                put(column(first + offset) + str(hidden_row), value)
        for hidden_row in range(2, max(1, len(entries)) + 2):
            hs, he = [column(first + offset) + str(hidden_row) for offset in (12, 13)]
            matching = f'{short("S")},{hs},{short("I")},1,{short("D")},1,{short("P")},1'
            formula = (f'IF(COUNT({hs})=0,0,IF(COUNTIFS({matching})=1,'
                       f'SUMIFS({short("E")},{matching}),IF(COUNT({he})=0,{INFINITY},{he})))')
            put(column(first + 15) + str(hidden_row), formula, 'f')

        name_col, start_col, end_col = [column(3 + index * 3 + n) for n in range(3)]
        for visible_row in range(3, last_row + 1):
            hr = visible_row - 1
            here = {suffix: column(first + offset) + str(hr)
                    for offset, suffix in enumerate(INPUT_FIELDS)}
            here['P'] = column(first + POLICY_OFFSET) + str(hr)
            ref = lambda col: "'" + UI_SHEET + "'!$" + col + str(visible_row)
            op, bu, name, start, end = map(ref, ('A', 'B', name_col, start_col, end_col))
            used = f'COUNTA(\'{UI_SHEET}\'!${name_col}{visible_row}:${end_col}{visible_row})>0'
            numeric_start = f'IFERROR(IF(AND(COUNT({start})=1,{start}=INT({start}),{start}>=61,{start}<={INFINITY}),{start},0),0)'
            active = f'IFERROR(IF(AND({used},{bu}<>"",EXACT({bu},AV_BU),OR(EXACT({op},"Create"),EXACT({op},"Edit")),{here["S"]}>0),1,0),0)'
            match = f'IF({here["A"]}=1,IFERROR(MATCH({here["S"]},{short("HS")},0),0),0)'
            edit = f'IFERROR(IF(AND({here["A"]}=1,EXACT({op},"Edit"),{here["M"]}>0,EXACT({name},INDEX({short("HN")},MAX(1,{here["M"]})))),1,0),0)'
            original_end = f'INDEX({short("HE")},MAX(1,{here["M"]}))'
            original_end_blank = f'COUNT({original_end})=0'
            # N normalizes the optional entered end for interval comparisons;
            # D independently rejects text, booleans, fractions and range errors.
            effective_end = (f'IFERROR(IF({end}<>"",N({end}),'
                             f'IF({here["I"]}=1,IF({original_end_blank},{INFINITY},{original_end}),{INFINITY})),{INFINITY})')
            dates = (f'IFERROR(IF(AND({here["S"]}>0,OR({end}="",AND(COUNT({end})=1,'
                     f'{end}=INT({end}),{end}>={here["S"]},{end}<={INFINITY}))),1,0),0)')
            duplicates = f'IF({here["A"]}=1,COUNTIFS({short("S")},{here["S"]},{short("A")},1),0)'
            overlap = (f'IF(AND({here["A"]}=1,{here["D"]}=1,{name}<>""),'
                       f'COUNTIFS({short("S")},"<="&{here["E"]},{short("E")},">="&{here["S"]},{short("A")},1,{short("D")},1)-1+'
                       f'COUNTIFS({short("HS")},"<="&{here["E"]},{short("HX")},">="&{here["S"]})-IF({here["I"]}=1,1,0),0)')
            classic = 'EXACT(AV_MODE,"classic_ui")'
            start_ui = f'OR(NOT({classic}),NOT(EXACT({op},"Create")),{here["S"]}>=TODAY())'
            end_changed = f'AND({end}<>"",OR({here["I"]}<>1,{original_end_blank},{end}<>{original_end}))'
            ended_lock = f'NOT(AND({classic},{here["I"]}=1,NOT({original_end_blank}),{original_end}<=TODAY(),{end_changed}))'
            audit_end_ui = (f'OR(NOT({classic}),NOT({end_changed}),{end}>=TODAY())'
                            if family == 'AUDIT_RULE' else 'TRUE')
            identity_ok = f'OR(AND(EXACT({op},"Create"),{here["M"]}=0),AND(EXACT({op},"Edit"),{here["I"]}=1))'
            selection = f'SUMPRODUCT(--EXACT({name},AR_{family}_CREATE))>0'
            rule_ok = f'OR(AND(EXACT({op},"Create"),{selection}),AND(EXACT({op},"Edit"),{here["I"]}=1))'
            # Criteria functions distinguish logical TRUE from numeric 1.
            # P participates in COUNTIFS/SUMIFS, so it must use numeric flags.
            policy = f'IFERROR(IF(AND({ended_lock},{audit_end_ui}),1,0),0)'
            semantic = f'AND({identity_ok},{here["K"]}=1,{here["O"]}=0,{here["P"]})'
            # Create Start may precede its optional End during entry. A blank
            # End is highlighted as open-ended, but must not trap a legitimate
            # finite interval before a later assignment in a per-cell deadlock.
            start_ok = f'IFERROR(AND({here["S"]}>0,{start_ui},OR(AV_READY<>1,AND(NOT(EXACT({op},"Edit")),{end}=""),{here["V"]})),FALSE)'
            end_ok = f'IFERROR(AND({here["D"]}=1,OR(AV_READY<>1,{here["V"]})),FALSE)'
            row_ok = f'IFERROR(AND(AV_READY=1,{here["A"]}=1,{here["D"]}=1,{name}<>"",{rule_ok},{start_ui},{semantic}),FALSE)'
            formulas = (numeric_start, effective_end, active, match, edit, dates,
                        duplicates, overlap, start_ok, end_ok, row_ok)
            for offset, formula in enumerate(formulas):
                put(column(first + offset) + str(hr), formula, 'f')
            put(here['P'], policy, 'f')
    return result


def populate_validation_tree(tree, *, context=None, business_unit=None, last_row=502, mode='classic_ui'):
    """Write literal context and exact owned formulas into an authored sheet."""
    cells = validation_cells(context=context, business_unit=business_unit,
                             last_row=last_row, mode=mode)
    data = tree.find(TAG('sheetData'))
    if data is None:
        data = ET.SubElement(tree, TAG('sheetData'))
    data[:] = []
    rows = {}
    for address, spec in sorted(cells.items(), key=lambda item: (int(''.join(filter(str.isdigit, item[0]))),
                                                               len(''.join(filter(str.isalpha,item[0]))), item[0])):
        number = int(''.join(filter(str.isdigit, address)))
        if number not in rows:
            rows[number] = ET.SubElement(data, TAG('row'), r=str(number))
        cell = ET.SubElement(rows[number], TAG('c'), r=address)
        value, kind = spec['value'], spec['type']
        if kind == 'f':
            ET.SubElement(cell, TAG('f')).text = value
        elif kind == 'n':
            cell.set('t', 'n')
            ET.SubElement(cell, TAG('v')).text = str(value)
        else:
            cell.set('t', 'inlineStr')
            text = ET.SubElement(ET.SubElement(cell, TAG('is')), TAG('t'))
            text.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
            text.text = value
    dimension = tree.find(TAG('dimension'))
    if dimension is not None:
        dimension.set('ref', 'A1:CB'+str(max(rows)))
    return tree
