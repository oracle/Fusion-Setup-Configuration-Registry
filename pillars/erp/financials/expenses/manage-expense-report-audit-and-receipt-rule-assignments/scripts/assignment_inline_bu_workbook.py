"""Place the shared Business Unit selector above the four assignment groups."""
from copy import deepcopy
import io
from pathlib import Path
import re
import zipfile
from xml.etree import ElementTree as ET

from assignment_grid_workbook import NS, REL, TAG, _sort, _writer
from assignment_layout import UI_SHEET
from assignment_shared_bu_workbook import (BU_SHEET, CONTENT_NS, PACKAGE_REL,
    _worksheet_part, build_shared_bu_bytes)


INLINE_BU_MARKER = 'FSCR_INLINE_BU_V1'
INLINE_BU_SELECTION = 'D1'
INLINE_BU_OFFSET = 2
HEADER_TEMPLATE = Path(__file__).resolve().parents[1]/'assets/business-unit-header.xlsx'
_ADDRESS = re.compile(r'(?<![A-Za-z0-9_.])(\$?[A-Z]{1,3})(\$?)([1-9][0-9]*)(?![A-Za-z0-9_.])')
_QUOTED = re.compile(r'("(?:[^"]|"")*")')


def _outside_strings(formula, transform):
    return ''.join(part if index%2 else transform(part)
                   for index,part in enumerate(_QUOTED.split(formula)))


def shift_range(reference, offset):
    """Shift row coordinates, retaining column and absolute-reference spelling."""
    def replace(match):
        row=int(match[3])+offset
        if not 1 <= row <= 1048576:
            raise ValueError('Shifted assignment row is outside the worksheet.')
        return match[1]+match[2]+str(row)
    return _ADDRESS.sub(replace,reference)


def shift_visible_formula(formula, offset):
    """Shift local input references and the visible-row helper index only."""
    def transform(part):
        part=shift_range(part,offset)
        return re.sub(r'\bROW\(\)-([1-9][0-9]*)\b',
                      lambda match:'ROW()-'+str(int(match[1])+offset),part)
    return _outside_strings(formula,transform)


def shift_helper_formula(formula, offset):
    """Shift only qualified input-sheet references, including range endpoints."""
    address=r'\$?[A-Z]{1,3}\$?[1-9][0-9]*'
    qualified=re.compile(re.escape("'"+UI_SHEET+"'!")+address+r'(?::'+address+r')?')
    return _outside_strings(formula,lambda part:qualified.sub(
        lambda match:shift_range(match[0],offset),part))


def _header_rows(header_raw, assignment, selected):
    with zipfile.ZipFile(io.BytesIO(header_raw)) as archive:
        tree=ET.fromstring(archive.read(_worksheet_part(archive,UI_SHEET)))
    if tree.findall('.//'+TAG('f')):
        raise ValueError('The authored Business Unit header must contain literal cells only.')
    merges=tree.find(TAG('mergeCells'))
    if merges is None or {node.get('ref') for node in merges}!={'A1:C1','D1:H1'}:
        raise ValueError('The authored Business Unit header must retain its label and input merges.')
    cells={cell.get('r'):cell for cell in assignment.findall(TAG('sheetData')+'/'+TAG('row')+'/'+TAG('c'))}
    label_style=cells['B4'].get('s')
    input_style=cells['B5'].get('s')
    data=deepcopy(tree.find(TAG('sheetData')))
    if data is None or {int(row.get('r')) for row in data}!={1,2}:
        raise ValueError('The authored Business Unit header requires exactly two rows.')
    for row in data:
        row[:]=[cell for cell in row if re.fullmatch(r'[A-H]1',cell.get('r',''))]
        for cell in row:
            cell[:]=[]
            cell.attrib.pop('t',None)
            style=label_style if re.fullmatch(r'[ABC]1',cell.get('r','')) else input_style
            if style is None:
                cell.attrib.pop('s',None)
            else:
                cell.set('s',style)
    put=_writer(data)
    put('A1','Business Unit *')
    put(INLINE_BU_SELECTION,selected)
    _sort(data)
    return list(data),list(deepcopy(merges))


def build_inline_bu_bytes(template_raw, *, catalog, prepared_model=None, selected_business_unit=None,
                          header_template_raw=None, selector_template_raw=None, now=None):
    """Build one visible input sheet while preserving the shared-BU workflow.

    The two-tab builder remains compatible. Owned helper coordinates/history
    stay fixed; only their references to visible assignment rows move by two.
    """
    base=build_shared_bu_bytes(template_raw,catalog=catalog,prepared_model=prepared_model,
        selected_business_unit=selected_business_unit,selector_template_raw=selector_template_raw,now=now)
    header_template_raw=HEADER_TEMPLATE.read_bytes() if header_template_raw is None else header_template_raw
    with zipfile.ZipFile(io.BytesIO(base)) as archive:
        parts={title:_worksheet_part(archive,title)
               for title in (UI_SHEET,BU_SHEET,'ReferenceData','ValidationData')}
        assignment=ET.fromstring(archive.read(parts[UI_SHEET]))
        data=assignment.find(TAG('sheetData'))
        for row in data:
            row.set('r',str(int(row.get('r'))+INLINE_BU_OFFSET))
            for cell in row:
                cell.set('r',shift_range(cell.get('r'),INLINE_BU_OFFSET))
                for formula in cell.findall(TAG('f')):
                    formula.text=shift_visible_formula(formula.text,INLINE_BU_OFFSET)
        for node in assignment.findall(TAG('conditionalFormatting')):
            node.set('sqref',shift_range(node.get('sqref'),INLINE_BU_OFFSET))
            for formula in node.findall(TAG('cfRule')+'/'+TAG('formula')):
                formula.text=shift_visible_formula(formula.text,INLINE_BU_OFFSET)
        for node in assignment.findall(TAG('dataValidations')+'/'+TAG('dataValidation')):
            node.set('sqref',shift_range(node.get('sqref'),INLINE_BU_OFFSET))
            for formula in node:
                formula.text=shift_visible_formula(formula.text,INLINE_BU_OFFSET)
        merges=assignment.find(TAG('mergeCells'))
        for node in merges:
            node.set('ref',shift_range(node.get('ref'),INLINE_BU_OFFSET))
        header_rows,header_merges=_header_rows(header_template_raw,assignment,selected_business_unit)
        data[:0]=header_rows
        merges[:0]=header_merges
        merges.set('count',str(len(merges)))
        dimension=assignment.find(TAG('dimension'))
        dimension.set('ref','A1:'+shift_range(dimension.get('ref').split(':')[-1],INLINE_BU_OFFSET))
        for view in assignment.findall(TAG('sheetViews')+'/'+TAG('sheetView')):
            view.set('tabSelected','1')
            for pane in view.findall(TAG('pane')):
                pane.set('ySplit',str(int(pane.get('ySplit','0'))+INLINE_BU_OFFSET))
                pane.set('topLeftCell',shift_range(pane.get('topLeftCell'),INLINE_BU_OFFSET))
                pane.set('activePane','topRight')
            selections=view.findall(TAG('selection'))
            if not selections:
                selections=[ET.SubElement(view,TAG('selection'))]
            for selection in selections:
                selection.set('pane','topRight')
                selection.set('activeCell',INLINE_BU_SELECTION)
                selection.set('sqref',INLINE_BU_SELECTION)
        selector=ET.fromstring(archive.read(parts[BU_SHEET]))
        control=deepcopy(selector.find(TAG('dataValidations')+'/'+TAG('dataValidation')))
        control.set('sqref',INLINE_BU_SELECTION)
        validations=assignment.find(TAG('dataValidations'))
        validations.append(control)
        validations.set('count',str(len(validations)))
        reference=ET.fromstring(archive.read(parts['ReferenceData']))
        put=_writer(reference.find(TAG('sheetData')))
        source_cells={cell.get('r'):cell for cell in selector.findall(TAG('sheetData')+'/'+TAG('row')+'/'+TAG('c'))}
        for row in range(1,6):
            key=''.join(node.text or '' for node in source_cells['D'+str(row)].iter(TAG('t')))
            value=(INLINE_BU_MARKER if row==1 else len(catalog['records']) if row==5 else
                   ''.join(node.text or '' for node in source_cells['E'+str(row)].iter(TAG('t'))))
            put('P'+str(row),key)
            put('Q'+str(row),value)
        _sort(reference.find(TAG('sheetData')))
        dimension=reference.find(TAG('dimension'))
        dimension.set('ref','A1:Q'+re.search(r'[0-9]+$',dimension.get('ref')).group())
        helpers=ET.fromstring(archive.read(parts['ValidationData']))
        for formula in helpers.findall('.//'+TAG('f')):
            formula.text=shift_helper_formula(formula.text,INLINE_BU_OFFSET)
        workbook=ET.fromstring(archive.read('xl/workbook.xml'))
        sheets=workbook.find(TAG('sheets'))
        selector_entry=next(node for node in sheets if node.get('name')==BU_SHEET)
        sheets.remove(selector_entry)
        for name in workbook.find(TAG('definedNames')):
            if name.get('name')=='AR_SELECTED_BU':
                name.text="'"+UI_SHEET+"'!$D$1"
        for view in workbook.findall(TAG('bookViews')+'/'+TAG('workbookView')):
            view.set('activeTab','0');view.set('firstSheet','0')
        relations=ET.fromstring(archive.read('xl/_rels/workbook.xml.rels'))
        for relation in list(relations):
            if relation.get('Id')==selector_entry.get('{'+REL+'}id'):
                relations.remove(relation)
        content=ET.fromstring(archive.read('[Content_Types].xml'))
        for node in list(content):
            if node.get('PartName')=='/'+parts[BU_SHEET]:
                content.remove(node)
        changed={parts[UI_SHEET]:assignment,parts['ReferenceData']:reference,
            parts['ValidationData']:helpers,'xl/workbook.xml':workbook,
            'xl/_rels/workbook.xml.rels':relations,'[Content_Types].xml':content}
        serialized={}
        try:
            for name,tree in changed.items():
                namespace=(CONTENT_NS if name=='[Content_Types].xml' else
                           PACKAGE_REL if name.endswith('.rels') else NS)
                ET.register_namespace('',namespace)
                serialized[name]=ET.tostring(tree,encoding='utf-8',xml_declaration=True).replace(b'\r',b'&#13;')
        finally:
            ET.register_namespace('',NS)
        output=io.BytesIO()
        with zipfile.ZipFile(output,'w') as target:
            for member in archive.infolist():
                if member.filename!=parts[BU_SHEET]:
                    target.writestr(member,serialized.get(member.filename,archive.read(member.filename)))
    return output.getvalue()
