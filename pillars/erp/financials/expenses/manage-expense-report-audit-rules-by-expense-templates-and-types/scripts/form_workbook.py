"""Customer-facing rule form: one action and a full-width criteria table."""
from copy import deepcopy
from pathlib import Path
import zipfile
from xml.etree import ElementTree as ET

NS='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
REL='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
PKG='http://schemas.openxmlformats.org/package/2006/relationships'
CT='http://schemas.openxmlformats.org/package/2006/content-types'
HEADERS=['Expense Template *','Expense Type','Currency *\n(Create)',
         'Amount *\n(Create)','Cumulative Amount','Period *\n(if cumulative)']
LABELS={'A1':'Audit Rule','A3':'Operation *','D3':'Business Unit *',
        'A4':'Name *','A5':'Description','A8':'Expense Templates and Types'}
FIRST_ROW=10
LAST_ROW=509
ASSET=Path(__file__).resolve().parents[1]/'assets/definition-form-compatibility-template.xlsx'
def tag(name):
    return '{'+NS+'}'+name


def _controls(root):
    old=root.findall(tag('conditionalFormatting'))
    style=next(rule.get('dxfId') for cf in old for rule in cf)
    for node in list(root):
        if node.tag in (tag('conditionalFormatting'),tag('dataValidations')):root.remove(node)
    index=list(root).index(root.find(tag('mergeCells')))+1
    active='OR(COUNTA($B$3,$E$3,$B$4,$B$5)>0,COUNTA($A$10:$F$509)>0)'
    def count(values,value):
        return f'COUNTIF({values},SUBSTITUTE(SUBSTITUTE(SUBSTITUTE({value},"~","~~"),"*","~*"),"?","~?"))'
    template='INDIRECT(IFERROR(VLOOKUP($E$3,TT_BU_MAP,2,FALSE),"TT_EMPTY"))'
    types='INDIRECT(IFERROR(VLOOKUP(LEN($E$3)&":"&$E$3&$A10,TT_TYPE_MAP,2,FALSE),"TT_EMPTY"))'
    criteria='COUNTA($A10:$F10)>0'
    errors=[
        ('B3:C3',f'AND({active},$B$3<>"Create",$B$3<>"Edit")'),
        ('E3:F3',f'AND({active},OR($E$3="",{count("TT_BU","$E$3")}=0))'),
        ('B4:F4',f'AND({active},OR($B$4="",TYPE($B$4)<>2,LEN($B$4)>60,LEN(TRIM($B$4))=0,CLEAN($B$4)<>$B$4,AND($B$3="Create",{count("TT_EXISTING_NAMES","$B$4")}>0),AND($B$3="Edit",IFERROR(VALUE(VLOOKUP(LEN($B$4)&":"&$B$4&$E$3,TT_RULES,2,FALSE)),0)<>1)))'),
        ('B5:F6','AND($B$5<>"",OR(TYPE($B$5)<>2,LEN($B$5)>240,LEN(TRIM($B$5))=0,CLEAN($B$5)<>$B$5))'),
        ('A10:A509',f'AND({criteria},OR($A10="",{count(template,"$A10")}=0))'),
        ('B10:B509',f'AND($B10<>"",{count(types,"$B10")}=0)'),
        ('C10:C509',f'OR(AND({criteria},$B$3="Create",$C10=""),AND($C10<>"",{count("TT_CURRENCY","$C10")}=0))'),
        ('D10:D509',f'OR(AND({criteria},$B$3="Create",$D10=""),AND($D10<>"",OR(TYPE($D10)<>1,$D10<=0)))'),
        ('E10:E509','OR(AND($B$3="Create",$F10<>"",$E10=""),AND($E10<>"",OR(TYPE($E10)<>1,$E10<=0)))'),
        ('F10:F509',f'OR(AND($E10<>"",$F10=""),AND($F10<>"",{count("TT_PERIOD","$F10")}=0))')]
    for priority,(cells,formula) in enumerate(errors,1):
        cf=ET.Element(tag('conditionalFormatting'),sqref=cells)
        rule=ET.SubElement(cf,tag('cfRule'),type='expression',priority=str(priority),dxfId=style,stopIfTrue='1')
        ET.SubElement(rule,tag('formula')).text='IFERROR('+formula+',TRUE)'
        root.insert(index,cf);index+=1
    dvs=ET.Element(tag('dataValidations'),count='10')
    for cells,kind,formula,message in [
        ('B3','list','"Create,Edit"','Choose Create or Edit for this audit rule.'),
        ('E3','list','TT_BU','Choose a current Business Unit.'),
        ('B4','textLength','60','Name must contain at most 60 characters.'),
        ('B5','textLength','240','Description must contain at most 240 characters.'),
        ('A10:A509','list',template,'Expense Template must belong to the Business Unit.'),
        ('B10:B509','list',types,'Expense Type must belong to the selected template.'),
        ('C10:C509','list','TT_CURRENCY','Choose an enabled monetary currency.'),
        ('D10:D509','decimal','0','Amount must be a number greater than zero.'),
        ('E10:E509','decimal','0','Cumulative Amount must be a number greater than zero.'),
        ('F10:F509','list','INDIRECT(IF(OR($B$3="Edit",$E10<>""),"TT_PERIOD","TT_EMPTY"))','Period requires Cumulative Amount and a current target choice.')]:
        dv=ET.SubElement(dvs,tag('dataValidation'),sqref=cells,type=kind,allowBlank='1',
            showInputMessage='0',showErrorMessage='1',errorStyle='stop',errorTitle='Invalid value',error=message)
        if kind in ('textLength','decimal'):dv.set('operator','lessThanOrEqual' if kind=='textLength' else 'greaterThan')
        ET.SubElement(dv,tag('formula1')).text=formula
    root.insert(index,dvs)
    view=root.find(tag('sheetViews')).find(tag('sheetView'));view.set('zoomScale','95')
    pane=view.find(tag('pane'));pane.attrib.clear();pane.attrib.update(ySplit='9',topLeftCell='A10',activePane='topLeft',state='frozen')
    for selection in list(view.findall(tag('selection'))):view.remove(selection)
    ET.SubElement(view,tag('selection'),pane='topLeft',activeCell='B3',sqref='B3')


def render_forms(reference_members, *, rule_count=1):
    if isinstance(rule_count,bool) or not isinstance(rule_count,int) or not 1<=rule_count<=50:
        raise ValueError('Choose from 1 to 50 audit rule forms per workbook.')
    with zipfile.ZipFile(ASSET) as z:members={n:z.read(n) for n in z.namelist()}
    template=ET.fromstring(members['xl/worksheets/sheet1.xml']);_controls(template)
    book=ET.fromstring(members['xl/workbook.xml']);sheets=book.find(tag('sheets'));sheets.clear()
    names=book.find(tag('definedNames'))
    if names is not None:book.remove(names)
    source_book=ET.fromstring(reference_members['xl/workbook.xml'])
    names=deepcopy(source_book.find(tag('definedNames')));book.insert(list(book).index(sheets)+1,names)
    calc=book.find(tag('calcPr'))
    if calc is not None:calc.attrib.update(calcMode='autoNoTable',fullCalcOnLoad='1',forceFullCalc='1')
    rels=ET.fromstring(members['xl/_rels/workbook.xml.rels'])
    for rel in list(rels):
        if rel.get('Type','').endswith('/worksheet'):rels.remove(rel)
    content=ET.fromstring(members['[Content_Types].xml'])
    for item in list(content):
        if item.get('PartName','').startswith('/xl/worksheets/'):content.remove(item)
    for key in list(members):
        if key.startswith('xl/worksheets/'):del members[key]
    for number in range(1,rule_count+2):
        reference=number==rule_count+1
        title='ReferenceData' if reference else ('Audit Rule' if rule_count==1 else f'Audit Rule {number}')
        sheet=ET.SubElement(sheets,tag('sheet'),name=title,sheetId=str(number))
        sheet.set('{'+REL+'}id',f'formSheet{number}')
        if reference:sheet.set('state','veryHidden')
        ET.SubElement(rels,'{'+PKG+'}Relationship',Id=f'formSheet{number}',Type=REL+'/worksheet',Target=f'worksheets/sheet{number}.xml')
        ET.SubElement(content,'{'+CT+'}Override',PartName=f'/xl/worksheets/sheet{number}.xml',ContentType='application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml')
        members[f'xl/worksheets/sheet{number}.xml']=reference_members['xl/worksheets/sheet2.xml'] if reference else ET.tostring(template)
    members['xl/workbook.xml']=ET.tostring(book)
    # OPC package parsers require the package vocabularies as default namespaces.
    ET.register_namespace('',PKG)
    members['xl/_rels/workbook.xml.rels']=ET.tostring(rels)
    ET.register_namespace('',CT)
    members['[Content_Types].xml']=ET.tostring(content)
    ET.register_namespace('',NS)
    return members
