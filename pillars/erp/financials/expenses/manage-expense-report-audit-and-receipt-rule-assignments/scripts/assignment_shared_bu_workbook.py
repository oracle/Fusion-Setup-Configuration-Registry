"""Opt-in shared Business Unit customer workbook; no external calls or writes."""
from copy import deepcopy
from datetime import datetime, timezone
import io
from pathlib import Path
import re
import zipfile
from xml.etree import ElementTree as ET

from assignment_grid_workbook import NS, REL, TAG, _sort, _writer
from assignment_horizontal_workbook import build_horizontal_bytes
from assignment_layout import UI_SHEET


BU_SHEET = 'Business Unit'
BU_SELECTION_CELL = 'B3'
SHARED_BU_MARKER = 'FSCR_SHARED_BU_V1'
SHARED_BU_GUIDANCE = 'Select a Business Unit, then run the skill to load its rule choices.'
CATALOG_METADATA_KEYS = ('marker', 'environment', 'captured_at', 'source', 'row_count')
SELECTOR_TEMPLATE = Path(__file__).resolve().parents[1] / 'assets/business-unit-selector.xlsx'
PACKAGE_REL = 'http://schemas.openxmlformats.org/package/2006/relationships'
CONTENT_NS = 'http://schemas.openxmlformats.org/package/2006/content-types'


def _literal(value, label, allow_xml_whitespace=False):
    if not isinstance(value, str) or not value.strip() or any(
            (ord(char) < 32 and (not allow_xml_whitespace or char not in '\t\n\r'))
            or 0xD800 <= ord(char) <= 0xDFFF or ord(char) in (0xFFFE, 0xFFFF) for char in value):
        raise ValueError(label+' must be nonblank literal text.')
    return value


def _catalog(catalog, now):
    if not isinstance(catalog, dict) or set(catalog) != {'environment', 'captured_at', 'source', 'records'}:
        raise ValueError('Supply the current environment Business Unit catalog and its capture metadata.')
    environment = _literal(catalog['environment'], 'Catalog environment')
    source = _literal(catalog['source'], 'Catalog source')
    captured_at = _literal(catalog['captured_at'], 'Catalog capture time')
    try:
        captured = datetime.fromisoformat(captured_at.replace('Z', '+00:00'))
        if captured.utcoffset() is None or not 0 <= (now-captured).total_seconds() <= 3600:
            raise ValueError
    except (TypeError, ValueError) as exc:
        raise ValueError('Refresh the Business Unit catalog captured outside the last hour.') from exc
    records = catalog['records']
    if not isinstance(records, list) or not 1 <= len(records) <= 10000:
        raise ValueError('The complete Business Unit catalog must contain 1 to 10000 records; do not truncate it.')
    names, identifiers, normalized = set(), set(), []
    for record in records:
        if not isinstance(record, dict) or set(record) != {'BusinessUnitId', 'BusinessUnitName'}:
            raise ValueError('Each Business Unit requires its exact Name and Id.')
        name = _literal(record['BusinessUnitName'], 'Business Unit name', allow_xml_whitespace=True)
        identifier = record['BusinessUnitId']
        if type(identifier) not in (int, str) or not re.fullmatch(r'[1-9][0-9]*', str(identifier)):
            raise ValueError('Business Unit Id must be a positive integer.')
        identifier = str(identifier)
        if name in names or identifier in identifiers:
            raise ValueError('Business Unit catalog names and identifiers must be unambiguous.')
        names.add(name)
        identifiers.add(identifier)
        normalized.append({'BusinessUnitName': name, 'BusinessUnitId': identifier})
    return {'environment': environment, 'source': source, 'captured_at': captured_at, 'records': normalized}


def _hide_columns(tree, first, last):
    columns = tree.find(TAG('cols'))
    if columns is None:
        columns = ET.Element(TAG('cols'))
        data = tree.find(TAG('sheetData'))
        tree.insert(list(tree).index(data), columns)
    retained = []
    covered = set()
    for column in columns:
        lower, upper = int(column.get('min')), int(column.get('max'))
        if upper < first or lower > last:
            retained.append(deepcopy(column))
            continue
        for start, end, hidden in ((lower, min(upper, first-1), False),
                                   (max(lower, first), min(upper, last), True),
                                   (max(lower, last+1), upper, False)):
            if start > end:
                continue
            part = deepcopy(column)
            part.set('min', str(start))
            part.set('max', str(end))
            if hidden:
                part.set('hidden', '1')
                covered.update(range(start, end+1))
            retained.append(part)
    for number in range(first, last+1):
        if number not in covered:
            retained.append(ET.Element(TAG('col'), min=str(number), max=str(number), hidden='1'))
    columns[:] = sorted(retained, key=lambda node: int(node.get('min')))


def _worksheet_part(archive, title):
    book = ET.fromstring(archive.read('xl/workbook.xml'))
    sheet = next((sheet for sheet in book.find(TAG('sheets')) if sheet.get('name') == title), None)
    if sheet is None and title == BU_SHEET:
        sheet = next((sheet for sheet in book.find(TAG('sheets')) if sheet.get('name') == 'BusinessUnit'), None)
    if sheet is None:
        raise ValueError('The authored selector template must contain '+title+'.')
    relations = ET.fromstring(archive.read('xl/_rels/workbook.xml.rels'))
    relation = next(node for node in relations if node.get('Id') == sheet.get('{'+REL+'}id'))
    target = relation.get('Target', '')
    part = target.lstrip('/') if target.startswith('/') else 'xl/'+target
    if relation.get('TargetMode') == 'External' or not re.fullmatch(r'xl/worksheets/sheet[0-9]+\.xml', part):
        raise ValueError('The authored selector worksheet must be an internal worksheet.')
    return part


def _selector_tree(selector_raw, assignment, catalog, selected_business_unit):
    """Retain an Artifact Tool-authored sheet's layout and reuse native styles."""
    with zipfile.ZipFile(io.BytesIO(selector_raw)) as archive:
        tree = ET.fromstring(archive.read(_worksheet_part(archive, BU_SHEET)))
    if tree.findall('.//'+TAG('f')) or any(tree.find(TAG(name)) is not None for name in
                                         ('drawing', 'legacyDrawing', 'hyperlinks', 'tableParts', 'extLst')):
        raise ValueError('The selector prototype must contain only its authored static form layout.')
    existing = {cell.get('r'): cell for cell in assignment.findall(TAG('sheetData')+'/'+TAG('row')+'/'+TAG('c'))}
    styles = {address: existing[source].get('s') for address, source in
              (('A1', 'A1'), ('A3', 'B2'), ('B3', 'B3'), ('A5', 'C3'))}
    data = tree.find(TAG('sheetData'))
    if data is None:
        raise ValueError('The authored selector template requires sheetData.')
    for row in data:
        row[:] = []
    put = _writer(data)
    for address, value in (('A1', 'Business Unit'), ('A3', 'Business Unit *'),
                           (BU_SELECTION_CELL, selected_business_unit), ('A5', SHARED_BU_GUIDANCE)):
        put(address, value)
    values = (SHARED_BU_MARKER, catalog['environment'], catalog['captured_at'],
              catalog['source'], len(catalog['records']))
    for row, (key, value) in enumerate(zip(CATALOG_METADATA_KEYS, values), 1):
        put('D'+str(row), key)
        put('E'+str(row), value)
    for cell in data.findall(TAG('row')+'/'+TAG('c')):
        style = styles.get(cell.get('r'), styles['A5'])
        if style is None:
            cell.attrib.pop('s', None)
        else:
            cell.set('s', style)
    for node in list(tree):
        if node.tag in (TAG('conditionalFormatting'), TAG('dataValidations')):
            tree.remove(node)
    validation = ET.Element(TAG('dataValidations'), count='1')
    entry = ET.SubElement(validation, TAG('dataValidation'), type='list', sqref=BU_SELECTION_CELL,
                          allowBlank='0', showInputMessage='0', showErrorMessage='1',
                          errorStyle='stop', errorTitle='Invalid value', error='Select a Business Unit from the list.')
    ET.SubElement(entry, TAG('formula1')).text = 'AR_BUS'
    after = {'hyperlinks','printOptions','pageMargins','pageSetup','headerFooter','drawing'}
    position = next((index for index, node in enumerate(tree)
                     if node.tag.rsplit('}',1)[-1] in after), len(tree))
    tree.insert(position, validation)
    _hide_columns(tree, 4, 5)
    _sort(data)
    dimension = tree.find(TAG('dimension'))
    if dimension is not None:
        last = max(5, int(re.search(r'[0-9]+$',dimension.get('ref')).group()))
        dimension.set('ref', 'A1:E'+str(last))
    for view in tree.findall(TAG('sheetViews')+'/'+TAG('sheetView')):
        view.set('tabSelected','1')
        selections = view.findall(TAG('selection'))
        if not selections:
            selections = [ET.SubElement(view,TAG('selection'))]
        for selection in selections:
            selection.set('activeCell',BU_SELECTION_CELL)
            selection.set('sqref',BU_SELECTION_CELL)
    return tree


def build_shared_bu_bytes(template_raw, *, catalog, prepared_model=None, selected_business_unit=None,
                          selector_template_raw=None, now=None):
    """Build a blank-selector customer workbook from current workflow evidence.

    ``catalog`` is caller-supplied capture data, never authentication or import
    approval. A prepared model may provide choices/history for one catalog BU;
    changing selection requires the skill to refresh those dependent references.
    XML-supported whitespace is retained in catalog names. Prepared models
    still require all existing model checks; catalog inclusion does not broaden
    the legacy prepared-model Business Unit text contract.
    The default horizontal builder and its legacy artifacts remain unchanged.
    """
    now = datetime.now(timezone.utc) if now is None else now
    if not isinstance(now, datetime) or now.utcoffset() is None:
        raise ValueError('Workbook generation time requires an explicit timezone.')
    catalog = _catalog(catalog, now)
    if prepared_model is not None:
        if not isinstance(prepared_model,dict):
            raise ValueError('Prepared workbook data must be the current-request model.')
        if 'validation_context' not in prepared_model:
            raise ValueError('Shared Business Unit rule preparation requires complete assignment history.')
        from create_workbook import validate_model
        prepared_model = validate_model(prepared_model, environment=catalog['environment'],
                                        request_id=prepared_model.get('request_id'), now=now)
        record = next((record for record in catalog['records']
                       if record['BusinessUnitName'] == prepared_model['business_unit']), None)
        if record is None or record['BusinessUnitId'] != str(prepared_model['business_unit_id']):
            raise ValueError('Prepared Business Unit must exactly match the current catalog name and identifier.')
        if any(tab['rows'] for tab in prepared_model['tabs'].values()):
            raise ValueError('The shared Business Unit customer template requires blank assignment rows.')
    if selected_business_unit is not None and (prepared_model is None or
            selected_business_unit != prepared_model['business_unit']):
        raise ValueError('Retain only the explicitly selected Business Unit matching its prepared model.')
    selector_template_raw = SELECTOR_TEMPLATE.read_bytes() if selector_template_raw is None else selector_template_raw
    base = build_horizontal_bytes(template_raw, model=prepared_model)
    with zipfile.ZipFile(io.BytesIO(base)) as archive:
        assignment = ET.fromstring(archive.read('xl/worksheets/sheet1.xml'))
        data = assignment.find(TAG('sheetData'))
        for row in data:
            number = int(row.get('r'))
            if number < 3:
                continue
            cell = next(cell for cell in row if cell.get('r') == 'B'+str(number))
            cell[:] = []
            cell.attrib.pop('t', None)
            ET.SubElement(cell, TAG('f')).text = 'AR_SELECTED_BU'
        _hide_columns(assignment, 2, 2)
        for view in assignment.findall(TAG('sheetViews')+'/'+TAG('sheetView')):
            view.set('tabSelected', '0')
        selector = _selector_tree(selector_template_raw, assignment, catalog, selected_business_unit)
        reference = ET.fromstring(archive.read('xl/worksheets/sheet2.xml'))
        put = _writer(reference.find(TAG('sheetData')))
        for number, record in enumerate(catalog['records'], 1):
            put('M'+str(number), record['BusinessUnitName'])
            put('N'+str(number), record['BusinessUnitId'])
        _sort(reference.find(TAG('sheetData')))
        reference.find(TAG('dimension')).set('ref', 'A1:N'+str(max(6, len(catalog['records']),
            int(re.search(r'[0-9]+$', reference.find(TAG('dimension')).get('ref')).group()))))
        book = ET.fromstring(archive.read('xl/workbook.xml'))
        sheets = book.find(TAG('sheets'))
        relationships = ET.fromstring(archive.read('xl/_rels/workbook.xml.rels'))
        used_ids = {node.get('Id') for node in relationships}
        number = 1
        while 'rId'+str(number) in used_ids:
            number += 1
        rid = 'rId'+str(number)
        sheet_id = max(int(sheet.get('sheetId')) for sheet in sheets)+1
        part_number = 1
        while 'xl/worksheets/sheet'+str(part_number)+'.xml' in archive.namelist():
            part_number += 1
        selector_part = 'xl/worksheets/sheet'+str(part_number)+'.xml'
        sheets.insert(0, ET.Element(TAG('sheet'), name=BU_SHEET, sheetId=str(sheet_id), state='visible',
                                   attrib={'{'+REL+'}id':rid}))
        ET.SubElement(relationships, '{'+PACKAGE_REL+'}Relationship', Id=rid,
                      Type=REL+'/worksheet', Target=selector_part[3:])
        names = book.find(TAG('definedNames'))
        ET.SubElement(names, TAG('definedName'), name='AR_BUS').text = "'ReferenceData'!$M$1:$M$"+str(len(catalog['records']))
        ET.SubElement(names, TAG('definedName'), name='AR_SELECTED_BU').text = "'"+BU_SHEET+"'!$"+BU_SELECTION_CELL[0]+"$"+BU_SELECTION_CELL[1:]
        for view in book.findall(TAG('bookViews')+'/'+TAG('workbookView')):
            view.set('activeTab','0')
            view.set('firstSheet','0')
        content = ET.fromstring(archive.read('[Content_Types].xml'))
        ET.SubElement(content, '{'+CONTENT_NS+'}Override', PartName='/'+selector_part,
                      ContentType='application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml')
        changed = {'xl/worksheets/sheet1.xml':assignment, 'xl/worksheets/sheet2.xml':reference,
                   'xl/workbook.xml':book, 'xl/_rels/workbook.xml.rels':relationships,
                   '[Content_Types].xml':content, selector_part:selector}
        serialized = {}
        try:
            for name,tree in changed.items():
                namespace = (CONTENT_NS if name=='[Content_Types].xml' else
                             PACKAGE_REL if name=='xl/_rels/workbook.xml.rels' else NS)
                # Some native OPC consumers require the package namespace as
                # the default, even though a prefixed root is equivalent XML.
                ET.register_namespace('',namespace)
                # Raw CR is normalized to LF by XML parsers. Preserve exact
                # catalog names using a character reference instead.
                serialized[name] = ET.tostring(tree,encoding='utf-8',xml_declaration=True).replace(b'\r',b'&#13;')
        finally:
            ET.register_namespace('',NS)
        changed = serialized
        output = io.BytesIO()
        with zipfile.ZipFile(output,'w') as target:
            for member in archive.infolist():
                target.writestr(member,changed.pop(member.filename,archive.read(member.filename)))
            for name,value in changed.items():
                target.writestr(name,value)
    return output.getvalue()
