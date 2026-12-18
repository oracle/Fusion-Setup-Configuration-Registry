"""Read the owned shared-Business-Unit layout without evaluating formulas.

Only the deterministic hidden B-column links are converted to the literal
selection. The ordinary assignment reader still verifies every other input,
owned validation formula, prepared context and blank-Edit rule.
"""
from datetime import datetime
from decimal import Decimal, InvalidOperation
import hashlib
import io
import posixpath
import re
import zipfile
from xml.etree import ElementTree as ET

from assignment_horizontal import read_horizontal_workbook
from assignment_layout import UI_SHEET
from assignment_semantics import AssignmentError
from assignment_spreadsheet import _check_archive
from assignment_shared_bu_workbook import BU_SHEET, SHARED_BU_MARKER, SHARED_BU_GUIDANCE


NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
REL = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
TAG = lambda name: '{%s}%s' % (NS, name)
_CELL = re.compile(r'([A-Z]{1,3})([1-9][0-9]*)\Z')


def _column(label):
    value = 0
    for character in label:
        value = value * 26 + ord(character) - 64
    return value


def _cells(tree):
    result = {}
    sheet_data = tree.find(TAG('sheetData'))
    if sheet_data is None:
        raise AssignmentError('Shared Business Unit workbook is missing worksheet data.')
    rows = set()
    for row in sheet_data:
        number = row.get('r', '')
        if (row.tag != TAG('row') or not number.isdecimal() or not 1 <= int(number) <= 10001
                or number in rows):
            raise AssignmentError('Shared Business Unit worksheet rows are invalid or duplicated.')
        rows.add(number)
        for cell in row:
            coordinate = cell.get('r', '')
            match = _CELL.fullmatch(coordinate)
            if (cell.tag != TAG('c') or match is None or match[2] != number
                    or _column(match[1]) > 100 or coordinate in result):
                raise AssignmentError('Shared Business Unit worksheet cells are invalid or duplicated.')
            result[coordinate] = cell
    return result


def _literal(cell, strings):
    if cell is None:
        return None
    if cell.find(TAG('f')) is not None or cell.get('t') == 'e':
        raise AssignmentError('Business Unit selection and catalog must contain literal values, not formulas or errors.')
    kind = cell.get('t', 'n')
    value = cell.find(TAG('v'))
    text = None if value is None else value.text
    if kind == 'inlineStr':
        return ''.join(node.text or '' for node in cell.findall('.//'+TAG('t')))
    if kind == 's':
        if text is None or not text.isdecimal() or int(text) >= len(strings):
            raise AssignmentError('Shared Business Unit workbook contains an invalid string reference.')
        return strings[int(text)]
    if kind == 'str':
        return text or ''
    if text is None:
        return None
    if kind != 'n':
        raise AssignmentError('Business Unit selection and catalog contain an unsupported datatype.')
    try:
        number = Decimal(text)
        if not number.is_finite() or number != number.to_integral_value():
            raise InvalidOperation()
        return int(number)
    except (InvalidOperation, ValueError) as exc:
        raise AssignmentError('Business Unit catalog numbers must be whole finite values.') from exc


def _text(value, label, *, business_name=False):
    if (not isinstance(value, str) or not value.strip()
            or any(ord(c) < 32 and (not business_name or c not in '\t\n\r') for c in value)):
        raise AssignmentError('Shared Business Unit '+label+' must be nonblank literal text.')
    return value


def _range(value, sheet, cells):
    return value == "'"+sheet+"'!"+cells or (
        re.fullmatch(r'[A-Za-z_][A-Za-z0-9_.]*', sheet) is not None and value == sheet+'!'+cells)


def _member(relationship, names):
    target = relationship.get('Target', '')
    member = posixpath.normpath(target.lstrip('/') if target.startswith('/') else 'xl/'+target)
    if not member.startswith('xl/') or member not in names:
        raise AssignmentError('Shared Business Unit worksheet relationship is invalid.')
    return member


def _visible(tree, *, shared=False):
    for row in tree.findall(TAG('sheetData')+'/'+TAG('row')):
        if shared and row.get('hidden') in ('1', 'true') and int(row.get('r')) in (1, 3, 5):
            raise AssignmentError('Business Unit selection and populated assignment rows must remain visible.')
    hidden_b = []
    hidden_metadata = set()
    for node in tree.findall(TAG('cols')+'/'+TAG('col')):
        try:
            first, last = int(node.get('min')), int(node.get('max'))
        except (TypeError, ValueError) as exc:
            raise AssignmentError('Shared Business Unit column visibility is invalid.') from exc
        if not 1 <= first <= last <= 16384:
            raise AssignmentError('Shared Business Unit column visibility is invalid.')
        if node.get('hidden') not in ('1', 'true'):
            continue
        if shared and first <= 2:
            raise AssignmentError('The shared Business Unit input must remain visible.')
        if shared:
            hidden_metadata.update(column for column in (4, 5) if first <= column <= last)
        if not shared and first <= 14:
            if first != 2 or last != 2:
                raise AssignmentError('Only the owned Business Unit link column may hide assignment input.')
            hidden_b.append(node)
    if not shared and len(hidden_b) != 1:
        raise AssignmentError('Shared Business Unit assignments require their owned hidden B column.')
    if shared and hidden_metadata != {4, 5}:
        raise AssignmentError('Shared Business Unit backing metadata must remain hidden.')
    return hidden_b


def _selection_question(result):
    existing = [question for question in result['questions'] if question['field'] == 'BuName']
    result['questions'] = [question for question in result['questions'] if question['field'] != 'BuName']
    families = sorted({change['assignment']['RuleSetType'] for change in result['changes']})
    question = {'record': None, 'source_row': 3, 'family': None, 'sheet': BU_SHEET,
                'coordinate': 'B3', 'field': 'BuName', 'affected_families': families,
                'question': f"Which Business Unit should these assignments apply to? Select its exact name in '{BU_SHEET}'!B3; this selection applies to all four assignment groups."}
    if existing:
        question['affected_records'] = sorted({record for item in existing for record in item.get('affected_records', [])})
    result['questions'].insert(0, question)


def read_shared_bu_workbook(data, *, business_unit=None):
    """Read the shared selector layout, or return None for a legacy workbook.

    Workbook catalog metadata is evidence only, never authentication of the
    current target. Exact current references/history must still be revalidated.
    """
    if business_unit is not None:
        _text(business_unit, 'current-request value', business_name=True)
    try:
        _check_archive(data, max_expanded_bytes=64_000_000)
        return _read_shared(data, business_unit=business_unit)
    except AssignmentError:
        raise
    except (zipfile.BadZipFile, OSError, RuntimeError, ValueError, TypeError,
            KeyError, StopIteration, ET.ParseError) as exc:
        raise AssignmentError('Shared Business Unit workbook structure is invalid; no assignments were mapped.') from exc


def _read_shared(data, *, business_unit):
    original_sha256 = hashlib.sha256(data).hexdigest()
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        workbook = ET.fromstring(archive.read('xl/workbook.xml'))
        sheets = workbook.find(TAG('sheets'))
        names = workbook.find(TAG('definedNames'))
        entries = list(sheets) if sheets is not None else []
        defined = list(names) if names is not None else []
        if not any(entry.get('name') == BU_SHEET for entry in entries):
            if any(node.get('name') in ('AR_SELECTED_BU', 'AR_BUS') for node in defined):
                raise AssignmentError('Shared Business Unit named ranges require their owned selection sheet.')
            return None
        expected_sheets = [(BU_SHEET, 'visible'), (UI_SHEET, 'visible'),
                           ('ReferenceData', 'veryHidden'), ('ValidationData', 'veryHidden')]
        if [(entry.get('name'), entry.get('state', 'visible')) for entry in entries] != expected_sheets:
            raise AssignmentError('Shared Business Unit workbook must retain its two visible input sheets and two veryHidden backing sheets.')
        relationships = ET.fromstring(archive.read('xl/_rels/workbook.xml.rels'))
        by_id = {node.get('Id'): node for node in relationships}
        if len(by_id) != len(relationships):
            raise AssignmentError('Shared Business Unit workbook relationships are duplicated.')
        parts = {}
        for entry in entries:
            relationship = by_id[entry.get('{'+REL+'}id')]
            if relationship.get('Type') != REL+'/worksheet':
                raise AssignmentError('Shared Business Unit worksheet relationship has the wrong type.')
            parts[entry.get('name')] = _member(relationship, archive.namelist())
        if len(set(parts.values())) != 4:
            raise AssignmentError('Shared Business Unit worksheet targets must be distinct.')
        strings = []
        if 'xl/sharedStrings.xml' in archive.namelist():
            shared = ET.fromstring(archive.read('xl/sharedStrings.xml'))
            strings = [''.join(t.text or '' for t in item.iter(TAG('t'))) for item in shared]
        trees = {name: ET.fromstring(archive.read(part)) for name, part in parts.items()}
        selected_cells = _cells(trees[BU_SHEET])
        _visible(trees[BU_SHEET], shared=True)
        values = {coordinate: _literal(cell, strings) for coordinate, cell in selected_cells.items()}
        metadata = [('marker', SHARED_BU_MARKER), ('environment', None), ('captured_at', None),
                    ('source', None), ('row_count', None)]
        expected_literals = {'A1': 'Business Unit', 'A3': 'Business Unit *', 'A5': SHARED_BU_GUIDANCE,
                             **{'D'+str(i): key for i, (key, _) in enumerate(metadata, 1)}}
        if any(values.get(coordinate) != value for coordinate, value in expected_literals.items()):
            raise AssignmentError('Retain the exact shared Business Unit labels and metadata contract.')
        allowed = set(expected_literals) | {'B3'} | {'E'+str(i) for i in range(1, 6)}
        if any(coordinate not in allowed and value not in (None, '') for coordinate, value in values.items()):
            raise AssignmentError('Shared Business Unit sheet contains unsupported input.')
        if values.get('E1') != SHARED_BU_MARKER:
            raise AssignmentError('Unsupported shared Business Unit workbook marker.')
        environment = _text(values.get('E2'), 'environment')
        captured_at = _text(values.get('E3'), 'capture time')
        observed = datetime.fromisoformat(captured_at.replace('Z', '+00:00'))
        if observed.tzinfo is None or observed.utcoffset() is None:
            raise AssignmentError('Shared Business Unit capture time requires a timezone.')
        source = _text(values.get('E4'), 'catalog source')
        count = values.get('E5')
        if type(count) is not int or not 1 <= count <= 10000:
            raise AssignmentError('Shared Business Unit catalog row count must be between 1 and 10000.')
        owned = {key: [node for node in defined if node.get('name') == key]
                 for key in ('AR_SELECTED_BU', 'AR_BUS', 'AR_BU')}
        if any(len(nodes) != 1 or nodes[0].get('localSheetId') is not None for nodes in owned.values()):
            raise AssignmentError('Shared Business Unit named ranges must be unique workbook-level references.')
        if (not _range(owned['AR_SELECTED_BU'][0].text, BU_SHEET, '$B$3')
                or not _range(owned['AR_BUS'][0].text, 'ReferenceData', '$M$1:$M$'+str(count))
                or not _range(owned['AR_BU'][0].text, 'ReferenceData', '$B$2')):
            raise AssignmentError('Shared Business Unit named ranges were changed; regenerate the workbook.')
        controls = trees[BU_SHEET].findall(TAG('dataValidations')+'/'+TAG('dataValidation'))
        if (len(controls) != 1 or controls[0].get('type') != 'list' or controls[0].get('sqref') != 'B3'
                or controls[0].findtext(TAG('formula1')) not in ('AR_BUS', '=AR_BUS')):
            raise AssignmentError('The Business Unit selector must retain its environment catalog dropdown.')
        reference_cells = _cells(trees['ReferenceData'])
        records, seen_ids, seen_names = [], set(), set()
        for row in range(1, count + 1):
            name = _text(_literal(reference_cells.get('M'+str(row)), strings), 'catalog name', business_name=True)
            identifier = _literal(reference_cells.get('N'+str(row)), strings)
            if type(identifier) is int:
                identifier = str(identifier)
            if (not isinstance(identifier, str) or not re.fullmatch(r'[1-9][0-9]*', identifier)
                    or identifier in seen_ids or name in seen_names):
                raise AssignmentError('Business Unit catalog identities must be unique positive IDs and exact names.')
            records.append((identifier, name)); seen_ids.add(identifier); seen_names.add(name)
        for coordinate, cell in reference_cells.items():
            match = _CELL.fullmatch(coordinate)
            if match[1] in ('M', 'N') and int(match[2]) > count and _literal(cell, strings) not in (None, ''):
                raise AssignmentError('Business Unit catalog contains undeclared rows.')
        selected = values.get('B3')
        if selected not in (None, ''):
            _text(selected, 'selection', business_name=True)
            if selected not in seen_names:
                raise AssignmentError('Select an exact Business Unit from this environment catalog.')
        selected = selected or ''
        prepared = _literal(reference_cells.get('B2'), strings) or ''
        if prepared:
            _text(prepared, 'prepared context', business_name=True)
        if selected and prepared and selected != prepared:
            raise AssignmentError('Business Unit differs from the prepared rule/history context; rerun the skill for the selected unit.')
        if selected and business_unit is not None and selected != business_unit:
            raise AssignmentError('Shared Business Unit differs from the current request; confirm its exact selection.')
        current = selected or business_unit or prepared
        range_cells = trees['ValidationData'].findall(TAG('sheetData')+'/'+TAG('row')+'/'+TAG('c')+"[@r='D1']")
        if len(range_cells) != 1:
            raise AssignmentError('Shared Business Unit assignment input range is missing or duplicated.')
        last = _literal(range_cells[0], strings)
        if type(last) is not int or not 502 <= last <= 2002:
            raise AssignmentError('Shared Business Unit assignment input range is invalid.')
        def validation_literal(coordinate):
            nodes = trees['ValidationData'].findall(TAG('sheetData')+'/'+TAG('row')+'/'+TAG('c')+
                                                    "[@r='"+coordinate+"']")
            if len(nodes) > 1:
                raise AssignmentError('Shared Business Unit prepared identity metadata is duplicated.')
            return _literal(nodes[0] if nodes else None, strings)
        ready = validation_literal('C1')
        if bool(prepared) != (ready == 1):
            raise AssignmentError('Shared Business Unit prepared context requires complete verified history; regenerate the workbook.')
        if ready == 1:
            saved_unit = validation_literal('E1')
            saved_identifier = str(validation_literal('J1'))
            if (saved_unit != prepared or validation_literal('I1') != environment
                    or (saved_identifier, prepared) not in records):
                raise AssignmentError('Business Unit catalog differs from the prepared identity or environment; refresh the workbook.')
        assignment = trees[UI_SHEET]
        hidden_b = _visible(assignment)
        assignment_cells = _cells(assignment)
        expected_b = {'B'+str(row) for row in range(3, last + 1)}
        populated_rows = set()
        for coordinate, cell in assignment_cells.items():
            match = _CELL.fullmatch(coordinate)
            if match[1] != 'B' or int(match[2]) < 3:
                if int(match[2]) >= 3 and (cell.find(TAG('f')) is not None
                        or (cell.find(TAG('v')) is not None and cell.findtext(TAG('v')) not in (None, ''))
                        or any(node.text not in (None, '') for node in cell.findall('.//'+TAG('t')))):
                    populated_rows.add(match[2])
                continue
            formula = cell.find(TAG('f'))
            if (coordinate not in expected_b or formula is None or formula.attrib
                    or formula.text != 'AR_SELECTED_BU' or len(cell.findall(TAG('f'))) != 1
                    or len(cell.findall(TAG('v'))) > 1
                    or any(child.tag not in (TAG('f'), TAG('v')) for child in cell)):
                raise AssignmentError('Only the exact owned shared Business Unit links may occupy hidden assignment cells.')
        if not expected_b.issubset(assignment_cells):
            raise AssignmentError('Shared Business Unit link rows are incomplete.')
        for coordinate in expected_b:
            cell = assignment_cells[coordinate]
            row_number = coordinate[1:]
            for child in list(cell):
                cell.remove(child)
            cell.attrib.pop('t', None)
            if row_number in populated_rows and selected:
                cell.set('t', 'inlineStr')
                ET.SubElement(ET.SubElement(cell, TAG('is')), TAG('t')).text = selected
        for node in hidden_b:
            node.attrib.pop('hidden', None)
        # Remove the extra catalog fields before the strict legacy reference reader.
        for row in trees['ReferenceData'].findall(TAG('sheetData')+'/'+TAG('row')):
            for cell in list(row):
                if _CELL.fullmatch(cell.get('r', ''))[1] in ('M', 'N'):
                    row.remove(cell)
        shared_entry = entries[0]
        sheets.remove(shared_entry)
        relationships.remove(by_id[shared_entry.get('{'+REL+'}id')])
        for node in list(names):
            if node.get('name') in ('AR_SELECTED_BU', 'AR_BUS') or node.get('localSheetId') == '0':
                names.remove(node)
            elif node.get('localSheetId') is not None:
                index = int(node.get('localSheetId'))
                if not 1 <= index <= 3:
                    raise AssignmentError('Shared Business Unit local named-range scope is invalid.')
                node.set('localSheetId', str(index - 1))
        for view in workbook.findall(TAG('bookViews')+'/'+TAG('workbookView')):
            if view.get('activeTab') is not None:
                view.set('activeTab', str(max(0, int(view.get('activeTab')) - 1)))
        removed = {parts[BU_SHEET]}
        for relationship in list(relationships):
            if relationship.get('Type') == REL+'/calcChain':
                removed.add(_member(relationship, archive.namelist()))
                relationships.remove(relationship)
        selector_rels = posixpath.dirname(parts[BU_SHEET])+'/_rels/'+posixpath.basename(parts[BU_SHEET])+'.rels'
        if selector_rels in archive.namelist():
            if len(ET.fromstring(archive.read(selector_rels))):
                raise AssignmentError('Shared Business Unit selection contains unsupported worksheet relationships.')
            removed.add(selector_rels)
        content_types = ET.fromstring(archive.read('[Content_Types].xml'))
        for node in list(content_types):
            if node.get('PartName', '').lstrip('/') in removed:
                content_types.remove(node)
        changed = {'xl/workbook.xml': ET.tostring(workbook),
                   'xl/_rels/workbook.xml.rels': ET.tostring(relationships),
                   '[Content_Types].xml': ET.tostring(content_types),
                   parts[UI_SHEET]: ET.tostring(assignment),
                   parts['ReferenceData']: ET.tostring(trees['ReferenceData'])}
        # XML normalizes literal CR on parsing; retain exact selected names.
        changed = {part: content.replace(b'\r', b'&#13;') for part, content in changed.items()}
        output = io.BytesIO()
        with zipfile.ZipFile(output, 'w') as cleaned:
            for info in archive.infolist():
                if info.filename not in removed:
                    cleaned.writestr(info, changed.get(info.filename, archive.read(info.filename)))
    result = read_horizontal_workbook(output.getvalue(), business_unit=current)
    if result is None:
        raise AssignmentError('Shared Business Unit workbook does not contain the supported assignment groups.')
    evidence = {'sheet': BU_SHEET, 'coordinate': 'B3', 'value': selected or None,
                'catalog_environment': environment, 'catalog_captured_at': captured_at,
                'catalog_source': source, 'catalog_count': count,
                'catalog_authenticated_by_reader': False, 'formula_caches_used': False,
                'formula_contract': SHARED_BU_MARKER, 'owned_link_formula': '=AR_SELECTED_BU',
                'linked_input_column': 'B', 'sha256': original_sha256}
    result['workbook_stage'] = 'assignment_entry' if prepared else 'business_unit_selection'
    result['selected_business_unit'] = selected or None
    result['rule_context_prepared'] = bool(prepared)
    result['spreadsheet_source']['sha256'] = original_sha256
    result['spreadsheet_source']['business_unit_selection'] = evidence
    # The B values in the intake copy come from the literal selector. Retain
    # their original owned-formula datatype in submitted-source evidence.
    if selected:
        result['spreadsheet_source']['context_fields']['BuName'] = selected
    for row in result['spreadsheet_source']['cells']:
        for cell in row['cells']:
            if re.fullmatch(r'B(?:[3-9]|[1-9][0-9]+)', cell['coordinate']):
                cell.update(data_type='f', value='=AR_SELECTED_BU')
    for row in result['source_evidence']:
        row['business_unit_source'] = {'sheet': BU_SHEET, 'coordinate': 'B3'}
    if not selected:
        _selection_question(result)
    return result
