"""Read the inline BU strip through the existing strict shared-BU reader.

The private normalization copy reverses only the owned two-row layout shift.
Literal inputs are not evaluated and arbitrary input formulas remain rejected.
"""
import hashlib
import io
import re
import zipfile
from xml.etree import ElementTree as ET

from assignment_layout import UI_SHEET
from assignment_semantics import AssignmentError
from assignment_spreadsheet import _check_archive
from assignment_shared_bu_reader import (NS, REL, TAG, _cells, _literal, _member, _range,
                                         read_shared_bu_workbook)
from assignment_shared_bu_workbook import (BU_SHEET, SHARED_BU_MARKER, SHARED_BU_GUIDANCE,
                                          CATALOG_METADATA_KEYS)
from assignment_inline_bu_workbook import (INLINE_BU_MARKER, INLINE_BU_SELECTION,
                                           INLINE_BU_OFFSET)


_ADDRESS = re.compile(r'(\$?[A-Z]{1,3}\$?)([1-9][0-9]*)\Z')


def _address(value, offset):
    match = _ADDRESS.fullmatch(value or '')
    if match is None or int(match[2])+offset < 1:
        raise AssignmentError('Inline Business Unit worksheet contains an invalid cell or range.')
    return match[1]+str(int(match[2])+offset)


def _ranges(value, offset):
    return ' '.join(':'.join(_address(cell, offset) for cell in item.split(':'))
                    for item in (value or '').split())


def _source_error(message):
    """Translate only source-location prefixes, preserving literal business text."""
    message = re.sub(r'^((?:Unexpected input at )?'+re.escape(UI_SHEET)+r'!)(\$?[A-Z]{1,3}\$?[1-9][0-9]*)(?=[:;])',
        lambda match:match[1]+_address(match[2],INLINE_BU_OFFSET),message)
    return re.sub(r'^('+re.escape(UI_SHEET)+r'!)([1-9][0-9]*)(?=:)',
        lambda match:match[1]+str(int(match[2])+INLINE_BU_OFFSET),message)


def _put(data, coordinate, value):
    number = re.search(r'[0-9]+$', coordinate)[0]
    row = next((node for node in data if node.get('r') == number), None)
    if row is None:
        row = ET.SubElement(data, TAG('row'), r=number)
    cell = ET.SubElement(row, TAG('c'), r=coordinate)
    if type(value) is int:
        ET.SubElement(cell, TAG('v')).text = str(value)
    elif value is not None:
        cell.set('t', 'inlineStr')
        text = ET.SubElement(ET.SubElement(cell, TAG('is')), TAG('t'))
        text.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
        text.text = value


def _selector(metadata, selected):
    tree = ET.Element(TAG('worksheet'))
    ET.SubElement(tree, TAG('cols'))
    ET.SubElement(tree.find(TAG('cols')), TAG('col'), min='4', max='5', hidden='1')
    data = ET.SubElement(tree, TAG('sheetData'))
    for coordinate, value in (('A1','Business Unit'), ('A3','Business Unit *'),
                               ('B3',selected), ('A5',SHARED_BU_GUIDANCE)):
        _put(data, coordinate, value)
    values = [SHARED_BU_MARKER, *metadata[1:]]
    for number, (key, value) in enumerate(zip(CATALOG_METADATA_KEYS, values), 1):
        _put(data, 'D'+str(number), key)
        _put(data, 'E'+str(number), value)
    data[:] = sorted(data, key=lambda row:int(row.get('r')))
    for row in data:
        row[:] = sorted(row, key=lambda cell:re.match(r'[A-Z]+',cell.get('r'))[0])
    validations = ET.SubElement(tree, TAG('dataValidations'), count='1')
    entry = ET.SubElement(validations, TAG('dataValidation'), type='list', sqref='B3')
    ET.SubElement(entry, TAG('formula1')).text = 'AR_BUS'
    return tree


def _remap_result(result, original_sha256):
    source = result['spreadsheet_source']
    source['sha256'] = original_sha256
    source['header_row'] += INLINE_BU_OFFSET
    source['last_row'] += INLINE_BU_OFFSET
    validation = source.get('workbook_validation')
    if validation is not None:
        validation['sha256'] = original_sha256
        validation['logical_input_last_row'] = validation['input_last_row']
        validation['input_last_row'] += INLINE_BU_OFFSET
        validation['input_first_row'] = 3+INLINE_BU_OFFSET
    for row in source['cells']:
        row['source_row'] += INLINE_BU_OFFSET
        for cell in row['cells']:
            cell['coordinate'] = _address(cell['coordinate'], INLINE_BU_OFFSET)
    selection = source['business_unit_selection']
    selection.update(sheet=UI_SHEET, coordinate=INLINE_BU_SELECTION, sha256=original_sha256,
                     formula_contract=INLINE_BU_MARKER)
    for record in result['source_evidence']:
        record['source_row'] += INLINE_BU_OFFSET
        record['business_unit_source'] = {'sheet':UI_SHEET, 'coordinate':INLINE_BU_SELECTION}
    for question in result['questions']:
        if question['field'] == 'BuName' and question['sheet'] == BU_SHEET:
            question.update(sheet=UI_SHEET, coordinate=INLINE_BU_SELECTION, source_row=1,
                question='Which Business Unit should these assignments apply to? Select its exact name in Rule Assignments!D1; this selection applies to all four assignment groups.')
        elif question['sheet'] == UI_SHEET:
            old = question['source_row']
            question['source_row'] += INLINE_BU_OFFSET
            if question.get('coordinate'):
                question['coordinate'] = _address(question['coordinate'], INLINE_BU_OFFSET)
            question['question'] = question['question'].replace('Row '+str(old)+':',
                'Row '+str(old+INLINE_BU_OFFSET)+':', 1)
    return result


def read_inline_bu_workbook(data, *, business_unit=None):
    """Return inline intake or None for an older supported workbook layout."""
    try:
        _check_archive(data, max_expanded_bytes=64_000_000)
        return _read_inline(data, business_unit=business_unit)
    except AssignmentError:
        raise
    except (zipfile.BadZipFile, OSError, RuntimeError, ValueError, TypeError,
            KeyError, StopIteration, ET.ParseError) as exc:
        raise AssignmentError('Inline Business Unit workbook structure is invalid; no assignments were mapped.') from exc


def _read_inline(data, *, business_unit):
    from assignment_inline_bu_workbook import shift_helper_formula, shift_visible_formula
    original_sha256 = hashlib.sha256(data).hexdigest()
    with zipfile.ZipFile(io.BytesIO(data)) as source:
        book = ET.fromstring(source.read('xl/workbook.xml'))
        sheets, names = book.find(TAG('sheets')), book.find(TAG('definedNames'))
        entries = list(sheets) if sheets is not None else []
        defined = list(names) if names is not None else []
        selected_names = [node for node in defined if node.get('name') == 'AR_SELECTED_BU']
        if not selected_names or any(entry.get('name') == BU_SHEET for entry in entries):
            return None
        if [(node.get('name'),node.get('state','visible')) for node in entries] != [
                (UI_SHEET,'visible'), ('ReferenceData','veryHidden'), ('ValidationData','veryHidden')]:
            raise AssignmentError('Inline Business Unit workbook requires one visible Rule Assignments sheet and two veryHidden backing sheets.')
        if (len(selected_names) != 1 or selected_names[0].get('localSheetId') is not None
                or not _range(selected_names[0].text,UI_SHEET,'$D$1')):
            raise AssignmentError('Retain the exact inline Business Unit selection named range.')
        rels = ET.fromstring(source.read('xl/_rels/workbook.xml.rels'))
        by_id = {node.get('Id'):node for node in rels}
        if len(by_id) != len(rels):
            raise AssignmentError('Inline Business Unit workbook relationships are duplicated.')
        parts = {}
        for entry in entries:
            relationship = by_id[entry.get('{'+REL+'}id')]
            if relationship.get('Type') != REL+'/worksheet':
                raise AssignmentError('Inline Business Unit worksheet relationship has the wrong type.')
            parts[entry.get('name')] = _member(relationship,source.namelist())
        if len(set(parts.values())) != 3:
            raise AssignmentError('Inline Business Unit worksheet targets must be distinct.')
        trees = {name:ET.fromstring(source.read(part)) for name,part in parts.items()}
        strings = []
        if 'xl/sharedStrings.xml' in source.namelist():
            table = ET.fromstring(source.read('xl/sharedStrings.xml'))
            strings = [''.join(text.text or '' for text in item.iter(TAG('t'))) for item in table]
        reference = _cells(trees['ReferenceData'])
        metadata = []
        for number,key in enumerate(CATALOG_METADATA_KEYS,1):
            if _literal(reference.get('P'+str(number)),strings) != key:
                raise AssignmentError('Retain the exact inline Business Unit metadata contract.')
            metadata.append(_literal(reference.get('Q'+str(number)),strings))
        if metadata[0] != INLINE_BU_MARKER:
            raise AssignmentError('Unsupported inline Business Unit workbook marker.')
        for coordinate,cell in reference.items():
            if coordinate[0] in ('P','Q') and int(re.search(r'[0-9]+$',coordinate)[0]) > 5:
                if _literal(cell,strings) not in (None,''):
                    raise AssignmentError('Inline Business Unit backing metadata contains unsupported input.')
        visible = trees[UI_SHEET]
        cells = _cells(visible)
        bounds = trees['ValidationData'].findall(TAG('sheetData')+'/'+TAG('row')+'/'+TAG('c')+"[@r='D1']")
        logical_last = _literal(bounds[0],strings) if len(bounds) == 1 else None
        if type(logical_last) is not int or not 502 <= logical_last <= 2002:
            raise AssignmentError('Inline Business Unit assignment input range is invalid.')
        if _literal(cells.get('A1'),strings) != 'Business Unit *':
            raise AssignmentError('Retain the Business Unit label above the assignment headings.')
        selected = _literal(cells.get(INLINE_BU_SELECTION),strings)
        for coordinate,cell in cells.items():
            row = int(re.search(r'[0-9]+$',coordinate)[0])
            if row > logical_last+INLINE_BU_OFFSET:
                if cell.find(TAG('f')) is not None or _literal(cell,strings) not in (None,''):
                    raise AssignmentError('Inline assignment input exceeds its owned range; split the reviewed batch without truncation.')
            if row <= 2 and coordinate not in ('A1',INLINE_BU_SELECTION):
                if _literal(cell,strings) not in (None,''):
                    raise AssignmentError('Only the owned Business Unit selector may contain input above the assignment headings.')
        if any(row.get('hidden') in ('1','true') and row.get('r') in ('1','2')
               for row in visible.findall(TAG('sheetData')+'/'+TAG('row'))):
            raise AssignmentError('The inline Business Unit strip must remain visible.')
        for column in visible.findall(TAG('cols')+'/'+TAG('col')):
            if (column.get('hidden') in ('1','true') and int(column.get('min')) <= 4 <= int(column.get('max'))):
                raise AssignmentError('The inline Business Unit selection must remain visible.')
        merges = visible.find(TAG('mergeCells'))
        expected = {'A1:C1','D1:H1','A3:B3','C3:E3','F3:H3','I3:K3','L3:N3'}
        if merges is None or len(merges) != len(expected) or {node.get('ref') for node in merges} != expected:
            raise AssignmentError('Retain the inline Business Unit and four assignment heading merges.')
        controls = visible.find(TAG('dataValidations'))
        selectors = [] if controls is None else [node for node in controls if node.get('sqref') == INLINE_BU_SELECTION]
        if (len(selectors) != 1 or selectors[0].get('type') != 'list'
                or selectors[0].findtext(TAG('formula1')) not in ('AR_BUS','=AR_BUS')):
            raise AssignmentError('Retain the inline Business Unit environment dropdown.')
        controls.remove(selectors[0])
        controls.set('count',str(len(controls)))
        data_rows = visible.find(TAG('sheetData'))
        for row in list(data_rows):
            number = int(row.get('r'))
            if number <= INLINE_BU_OFFSET:
                data_rows.remove(row)
                continue
            row.set('r',str(number-INLINE_BU_OFFSET))
            for cell in row:
                cell.set('r',_address(cell.get('r'),-INLINE_BU_OFFSET))
        for merge in list(merges):
            if merge.get('ref') in ('A1:C1','D1:H1'):
                merges.remove(merge)
            else:
                merge.set('ref',_ranges(merge.get('ref'),-INLINE_BU_OFFSET))
        merges.set('count',str(len(merges)))
        for node in visible.findall(TAG('dataValidations')+'/'+TAG('dataValidation'))+visible.findall(TAG('conditionalFormatting')):
            node.set('sqref',_ranges(node.get('sqref'),-INLINE_BU_OFFSET))
            for formula in node.iter():
                if formula.tag in (TAG('formula'),TAG('formula1'),TAG('formula2')) and formula.text:
                    formula.text = shift_visible_formula(formula.text,-INLINE_BU_OFFSET)
        for formula in trees['ValidationData'].iter(TAG('f')):
            if formula.attrib or not isinstance(formula.text,str):
                raise AssignmentError('Inline validation permits only owned scalar formulas.')
            formula.text = shift_helper_formula(formula.text,-INLINE_BU_OFFSET)
        for row in trees['ReferenceData'].findall(TAG('sheetData')+'/'+TAG('row')):
            for cell in list(row):
                if re.fullmatch(r'[PQ][1-9][0-9]*',cell.get('r','')):
                    row.remove(cell)
        selected_names[0].text = "'"+BU_SHEET+"'!$B$3"
        used_ids = set(by_id)
        index = 1
        while 'rId'+str(index) in used_ids:
            index += 1
        rid = 'rId'+str(index)
        index = 1
        while 'xl/worksheets/sheet'+str(index)+'.xml' in source.namelist():
            index += 1
        part = 'xl/worksheets/sheet'+str(index)+'.xml'
        sheet_id = max(int(node.get('sheetId')) for node in entries)+1
        sheets.insert(0,ET.Element(TAG('sheet'),name=BU_SHEET,sheetId=str(sheet_id),state='visible',
                                  attrib={'{'+REL+'}id':rid}))
        package_ns = 'http://schemas.openxmlformats.org/package/2006/relationships'
        ET.SubElement(rels,'{'+package_ns+'}Relationship',Id=rid,Type=REL+'/worksheet',Target=part[3:])
        content = ET.fromstring(source.read('[Content_Types].xml'))
        content_ns = 'http://schemas.openxmlformats.org/package/2006/content-types'
        ET.SubElement(content,'{'+content_ns+'}Override',PartName='/'+part,
                      ContentType='application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml')
        changed = {'xl/workbook.xml':book,'xl/_rels/workbook.xml.rels':rels,
                   '[Content_Types].xml':content,parts[UI_SHEET]:visible,
                   parts['ReferenceData']:trees['ReferenceData'],parts['ValidationData']:trees['ValidationData'],
                   part:_selector(metadata,selected)}
        changed = {name:ET.tostring(tree).replace(b'\r',b'&#13;') for name,tree in changed.items()}
        output = io.BytesIO()
        with zipfile.ZipFile(output,'w') as target:
            for info in source.infolist():
                target.writestr(info,changed.pop(info.filename,source.read(info.filename)))
            for name,value in changed.items():
                target.writestr(name,value)
    try:
        result = read_shared_bu_workbook(output.getvalue(),business_unit=business_unit)
    except AssignmentError as exc:
        # Diagnostics must name the customer's physical input coordinates.
        raise AssignmentError(_source_error(str(exc))) from exc
    return _remap_result(result,original_sha256)
