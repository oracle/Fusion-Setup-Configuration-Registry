"""Populate the peer-style grid and its native controls without external I/O."""
from copy import deepcopy
from datetime import date
import io
import re
import zipfile
from xml.etree import ElementTree as ET

from assignment_layout import UI_SECTIONS, UI_SHEET
from assignment_grid import GRID_HEADERS, GRID_REFERENCE_SHEET


NS = 'http://schemas.openxmlformats.org/spreadsheetml/2006/main'
REL = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
TAG = lambda name: '{%s}%s' % (NS, name)


def _edits(tab):
    return tab.get('edit_names', list(dict.fromkeys(row['RuleName'] for row in tab['rows']
                                                  if row['operation'] == 'Edit')))


def _serial(value):
    if value in (None, ''):
        return None
    parsed = date.fromisoformat(value)
    if parsed.isoformat() != value or parsed < date(1900, 3, 1):
        raise ValueError('Workbook dates require canonical YYYY-MM-DD on or after 1900-03-01.')
    return (parsed - date(1899, 12, 30)).days


def _writer(data):
    rows = {int(row.get('r')): row for row in data}

    def put(address, value):
        number = int(re.search(r'[0-9]+$', address).group())
        row = rows.get(number)
        if row is None:
            row = ET.SubElement(data, TAG('row'), r=str(number))
            rows[number] = row
        cell = next((c for c in row if c.get('r') == address), None)
        if cell is None:
            cell = ET.SubElement(row, TAG('c'), r=address)
        for child in list(cell):
            cell.remove(child)
        cell.attrib.pop('t', None)
        if value in (None, ''):
            return
        if type(value) is int:
            cell.set('t', 'n')
            ET.SubElement(cell, TAG('v')).text = str(value)
        else:
            cell.set('t', 'inlineStr')
            text = ET.SubElement(ET.SubElement(cell, TAG('is')), TAG('t'))
            text.set('{http://www.w3.org/XML/1998/namespace}space', 'preserve')
            text.text = value
    return put


def _sort(data):
    for row in data:
        row[:] = sorted(row, key=lambda c: (len(re.sub(r'[0-9]', '', c.get('r'))),
                                           re.sub(r'[0-9]', '', c.get('r'))))
    data[:] = sorted(data, key=lambda row: int(row.get('r')))


def _dimension(tree, reference):
    dimension = tree.find(TAG('dimension'))
    if dimension is None:
        dimension = ET.Element(TAG('dimension'))
        tree.insert(1 if len(tree) and tree[0].tag == TAG('sheetPr') else 0, dimension)
    dimension.set('ref', reference)


def _lookup_names(family):
    return 'AR_'+family+'_CREATE', 'AR_'+family+'_EDIT'


def _name_list(row):
    operation, unit, kind = '$A'+str(row), '$C'+str(row), '$D'+str(row)
    return ('INDIRECT(IF(AND(EXACT('+unit+',AR_BU),OR(EXACT('+operation+',"Create"),'
            'EXACT('+operation+',"Edit")),EXACT('+kind+',IFERROR(VLOOKUP('+kind+',AR_MAP,1,0),""))),'
            'IFERROR(VLOOKUP('+kind+',AR_MAP,IF(EXACT('+operation+',"Create"),2,3),0),"AR_EMPTY"),"AR_EMPTY"))')


def _controls(tree, last):
    for node in list(tree):
        if node.tag in {TAG('conditionalFormatting'), TAG('dataValidations')}:
            tree.remove(node)
    first = 3
    names = _name_list(first)
    if len(names) > 255:
        raise ValueError('Name validation exceeds the supported Excel formula length.')
    start = 'IFERROR(AND(COUNT(E3)=1,E3=INT(E3),E3>=61,E3<=2958465,OR(F3="",AND(COUNT(F3)=1,F3>=E3))),FALSE)'
    end = 'IFERROR(AND(COUNT(F3)=1,F3=INT(F3),F3>=61,F3<=2958465,COUNT(E3)=1,E3=INT(E3),E3>=61,E3<=2958465,F3>=E3),FALSE)'
    definitions = [
        ('A', 'list', '"Create,Edit"', 'Operation must be Create or Edit.'),
        ('B', 'list', names, 'Select Operation, Business Unit and Rule Type, then choose a Name.'),
        ('C', 'list', 'AR_BU', 'Choose the Business Unit prepared for this workbook.'),
        ('D', 'list', 'AR_TYPES', 'Choose a Rule Type from the list.'),
        ('E', 'custom', 'OR(E3="",'+start+')', 'Start Date must be a whole date (YYYY-MM-DD), on or after 1900-03-01 and no later than End Date.'),
        ('F', 'custom', 'OR(F3="",'+end+')', 'End Date must be a whole date (YYYY-MM-DD) on or after Start Date. Enter a valid Start Date first.'),
    ]
    validations = ET.Element(TAG('dataValidations'), count='6')
    for column, kind, formula, message in definitions:
        validation = ET.SubElement(validations, TAG('dataValidation'), type=kind,
            sqref=column+'3:'+column+str(last), allowBlank='0', showInputMessage='0',
            showErrorMessage='1', errorStyle='stop', errorTitle='Invalid value', error=message)
        ET.SubElement(validation, TAG('formula1')).text = formula
    used = 'COUNTA($A3:$F3)>0'
    literal = '"="&SUBSTITUTE(SUBSTITUTE(SUBSTITUTE($B3,"~","~~"),"*","~*"),"?","~?")'
    invalid = [
        ('A', 'AND('+used+',NOT(OR(EXACT($A3,"Create"),EXACT($A3,"Edit"))))'),
        ('B', 'AND('+used+',OR($B3="",COUNTIF('+names+','+literal+')=0))'),
        ('C', 'AND('+used+',OR($C3="",NOT(EXACT($C3,AR_BU))))'),
        ('D', 'AND('+used+',OR($D3="",NOT(EXACT($D3,IFERROR(VLOOKUP($D3,AR_MAP,1,0),"")))))'),
        ('E', 'AND('+used+',NOT('+start+'))'),
        ('F', 'AND(F3<>"",NOT('+end+'))'),
    ]
    highlights = []
    for priority, (column, formula) in enumerate(invalid, 1):
        highlight = ET.Element(TAG('conditionalFormatting'), sqref=column+'3:'+column+str(last))
        rule = ET.SubElement(highlight, TAG('cfRule'), type='expression', dxfId='0', priority=str(priority))
        ET.SubElement(rule, TAG('formula')).text = 'IFERROR('+formula+',TRUE)'
        highlights.append(highlight)
    # Native controls follow the peer's merged group captions and precede print settings.
    after = {'hyperlinks','printOptions','pageMargins','pageSetup','headerFooter','rowBreaks',
             'colBreaks','customProperties','cellWatches','ignoredErrors','smartTags','drawing',
             'legacyDrawing','legacyDrawingHF','picture','oleObjects','controls','webPublishItems',
             'tableParts','extLst'}
    position = next((i for i, node in enumerate(tree)
                     if node.tag.rsplit('}',1)[-1] in after), len(tree))
    for node in [*highlights, validations]:
        tree.insert(position, node)
        position += 1


def populate_grid_tree(tree, tabs, business_unit=None):
    """Preserve authored row/column styling and replace only the grid values/controls."""
    data = tree.find(TAG('sheetData'))
    originals = {int(row.get('r')): deepcopy(row) for row in data}
    if not {1, 2, 3, 4} <= set(originals):
        raise ValueError('The peer grid template is missing its styled header/input rows.')
    changes = [(family, title, row) for family, title in UI_SECTIONS for row in tabs[family]['rows']]
    capacity = max(500, len(changes))
    if capacity > 2000:
        raise ValueError('Split more than 500 assignments per family into reviewed batches.')
    last = capacity + 2
    data[:] = [deepcopy(originals[1]), deepcopy(originals[2])]
    for number in range(3, last+1):
        row = deepcopy(originals[3+(number-3)%2])
        row.set('r', str(number))
        for cell in row:
            cell.set('r', re.sub(r'[0-9]+$', str(number), cell.get('r')))
            for child in list(cell):
                cell.remove(child)
            cell.attrib.pop('t', None)
        data.append(row)
    put = _writer(data)
    for column, header in zip('ABCDEF', GRID_HEADERS):
        put(column+'2', header)
    for number, (family, title, row) in enumerate(changes, 3):
        values = (row['operation'], row['RuleName'], row['BuName'], title,
                  _serial(row['EffectiveStartDate']), _serial(row.get('EffectiveEndDate')))
        for column, value in zip('ABCDEF', values):
            put(column+str(number), value)
    _sort(data)
    _dimension(tree, 'A1:F'+str(last))
    _controls(tree, last)
    return tree


def populate_reference_tree(tree, tabs, business_unit=None):
    data = tree.find(TAG('sheetData'))
    data[:] = []
    put = _writer(data)
    put('B2', business_unit)
    height = 6
    for index, (family, title) in enumerate(UI_SECTIONS):
        create, edit = _lookup_names(family)
        for column, value in zip('ABC', (title, create, edit)):
            put(column+str(index+3), value)
        tab = tabs[family]
        for column, values in ((chr(ord('E')+index*2), tab['names']),
                               (chr(ord('F')+index*2), _edits(tab))):
            height = max(height, len(values))
            for number, value in enumerate(values, 1):
                put(column+str(number), value)
    _sort(data)
    _dimension(tree, 'A1:L'+str(height))
    return tree


def update_defined_names(book, tabs):
    names = book.find(TAG('definedNames'))
    if names is not None:
        book.remove(names)
    names = ET.Element(TAG('definedNames'))
    fixed = {'AR_EMPTY': '$A$1', 'AR_BU': '$B$2', 'AR_TYPES': '$A$3:$A$6', 'AR_MAP': '$A$3:$C$6'}
    for index, (family, _) in enumerate(UI_SECTIONS):
        create, edit = _lookup_names(family)
        for name, column, count in ((create, chr(ord('E')+index*2), len(tabs[family]['names'])),
                                    (edit, chr(ord('F')+index*2), len(_edits(tabs[family])))):
            fixed[name] = '$'+column+'$1:$'+column+'$'+str(max(1,count))
    for name, reference in fixed.items():
        ET.SubElement(names, TAG('definedName'), name=name).text = "'"+GRID_REFERENCE_SHEET+"'!"+reference
    # Defined names precede calculation properties in CT_Workbook.
    after = {'calcPr','oleSize','customWorkbookViews','pivotCaches','smartTagPr','smartTagTypes',
             'webPublishing','fileRecoveryPr','webPublishObjects','extLst'}
    index = next((i for i, node in enumerate(book) if node.tag.rsplit('}',1)[-1] in after),len(book))
    book.insert(index,names)
    return book


def build_grid_bytes(template_raw, model=None):
    """Return review-only bytes from the trusted authored asset; never contact Fusion."""
    tabs = ({family: {'names': [], 'edit_names': [], 'rows': []} for family, _ in UI_SECTIONS}
            if model is None else model['tabs'])
    unit = None if model is None else model['business_unit']
    ET.register_namespace('', NS)
    output = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(template_raw)) as original:
        book = ET.fromstring(original.read('xl/workbook.xml'))
        sheets = book.findall(TAG('sheets')+'/'+TAG('sheet'))
        if [sheet.get('name') for sheet in sheets] != [UI_SHEET, GRID_REFERENCE_SHEET]:
            raise ValueError('The peer template requires Rule Assignments and its ReferenceData sheet.')
        sheets[0].set('state', 'visible')
        sheets[1].set('state', 'veryHidden')
        relationships = {node.get('Id'): node for node in ET.fromstring(original.read('xl/_rels/workbook.xml.rels'))}
        changed = {}
        for sheet, populate in zip(sheets, (populate_grid_tree, populate_reference_tree)):
            relationship = relationships[sheet.get('{'+REL+'}id')]
            target = relationship.get('Target','')
            member = target.lstrip('/') if target.startswith('/') else 'xl/'+target
            if relationship.get('TargetMode') == 'External' or not re.fullmatch(r'xl/worksheets/sheet[0-9]+\.xml',member):
                raise ValueError('Unexpected original worksheet relationship.')
            tree = populate(ET.fromstring(original.read(member)),tabs,unit)
            changed[member] = ET.tostring(tree,encoding='utf-8',xml_declaration=True)
        changed['xl/workbook.xml'] = ET.tostring(update_defined_names(book,tabs),encoding='utf-8',xml_declaration=True)
        with zipfile.ZipFile(output,'w') as result:
            for info in original.infolist():
                result.writestr(info,changed.get(info.filename,original.read(info.filename)))
    return output.getvalue()
