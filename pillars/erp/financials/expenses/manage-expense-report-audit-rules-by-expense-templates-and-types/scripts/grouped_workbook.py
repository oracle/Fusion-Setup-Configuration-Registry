"""Render independent rule/criterion entries, preserving native controls."""
from copy import deepcopy
from xml.etree import ElementTree as ET
from definition_workbook_layout import GROUPED_HEADERS, GROUPED_WIDTHS, FIRST_ROW, LAST_ROW
from workbook_xml import serialize

NS='http://schemas.openxmlformats.org/spreadsheetml/2006/main'
def tag(name):
    return '{'+NS+'}'+name


def apply_input_borders(members):
    """Separate visible entry cells without changing values or native controls."""
    styles=ET.fromstring(members['xl/styles.xml'])
    sheet=ET.fromstring(members['xl/worksheets/sheet1.xml'])
    borders=styles.find(tag('borders'))
    border=ET.Element(tag('border'))
    for edge in ('left','right','top','bottom'):
        ET.SubElement(ET.SubElement(border,tag(edge),style='thin'),tag('color'),rgb='FFD9D9D9')
    ET.SubElement(border,tag('diagonal'))
    border_id=next((i for i,b in enumerate(borders) if ET.tostring(b)==ET.tostring(border)),None)
    if border_id is None:
        border_id=len(borders);borders.append(border)
    borders.set('count',str(len(borders)))
    formats=styles.find(tag('cellXfs'));mapping={}
    for row in sheet.find(tag('sheetData')):
        if not 2<=int(row.get('r'))<=32:continue
        for cell in row:
            column=''.join(c for c in cell.get('r') if c.isalpha())
            if len(column)!=1 or column>'J':continue
            old=int(cell.get('s','0'))
            if old not in mapping:
                new=deepcopy(formats[old]);new.set('borderId',str(border_id));new.set('applyBorder','1')
                mapping[old]=len(formats);formats.append(new)
            cell.set('s',str(mapping[old]))
    formats.set('count',str(len(formats)))
    members['xl/styles.xml']=serialize(styles,members['xl/styles.xml'])
    members['xl/worksheets/sheet1.xml']=serialize(sheet,members['xl/worksheets/sheet1.xml'])
    return members


def render_grouped(members, *, rule_rows=None):
    rule_rows = [3] if rule_rows is None else rule_rows
    if (not isinstance(rule_rows,list) or len(rule_rows)>50
            or any(isinstance(n,bool) or not isinstance(n,int) or n<1 for n in rule_rows)
            or sum(rule_rows)>500):
        raise ValueError('Supply up to 50 rule groups totaling at most 500 criterion rows.')
    root=ET.fromstring(members['xl/worksheets/sheet1.xml'])
    reference=ET.fromstring(members['xl/worksheets/sheet2.xml'])
    book=ET.fromstring(members['xl/workbook.xml'])
    # Preserve reviewed legacy formatting while removing its criterion operation.
    data=root.find(tag('sheetData'))
    for row in data:
        number=int(row.get('r'))
        row.set('ht', str(26 if number==1 else 40))
        row.set('customHeight','1')
        for cell in list(row):
            old=cell.get('r')[0]
            if (old=='E' and number!=1) or (old=='F' and number==1):
                row.remove(cell)
            elif old>'E':
                cell.set('r',chr(ord(old)-1)+str(number))
        if number==2:
            for cell,label in zip(row,GROUPED_HEADERS):
                ref=cell.get('r');style=cell.get('s');cell.clear()
                cell.attrib.update(r=ref,s=style,t='inlineStr')
                ET.SubElement(ET.SubElement(cell,tag('is')),tag('t')).text=label
        if number==1:
            for cell in row:
                ref=cell.get('r');style=cell.get('s');cell.clear();cell.set('r',ref)
                if style is not None:cell.set('s',style)
    merges=root.find(tag('mergeCells'))
    merges.clear()
    ET.SubElement(merges,tag('mergeCell'),ref='A1:F1')
    # Every input row is self-contained; rule_rows is accepted for legacy callers
    # but never merges input fields or supplies context for another row.
    merges.set('count',str(len(merges)))
    view=root.find(tag('sheetViews')).find(tag('sheetView'))
    view.set('zoomScale','100');view.set('zoomScaleNormal','100')
    for child in list(view):
        if child.tag in (tag('pane'),tag('selection')):view.remove(child)
    ET.SubElement(view,tag('selection'),activeCell='A3',sqref='A3')
    dimension=root.find(tag('dimension'))
    if dimension is not None:dimension.set('ref','A1:J32')
    cols=root.find(tag('cols'));old=list(cols);cols.clear()
    for number,width in enumerate(GROUPED_WIDTHS,1):
        source=old[number-1 if number<=4 else number]
        col=deepcopy(source);col.attrib.update(min=str(number),max=str(number),width=str(width))
        cols.append(col)
    # Context is derived only from visible cells. Intake independently reconstructs
    # this grouping and never trusts hidden formulas, cached values or reference rows.
    ref_data=reference.find(tag('sheetData'))
    ref_rows={int(r.get('r')):r for r in ref_data}
    for r in range(FIRST_ROW,LAST_ROW+1):
        row=ref_rows.get(r)
        if row is None:
            row=ET.SubElement(ref_data,tag('row'),r=str(r));ref_rows[r]=row
        for column,visible in zip('CDE','ABC'):
            value=f"'Audit Rules'!${visible}{r}"
            formula=f'IF({value}="","",{value})'
            cell=ET.SubElement(row,tag('c'),r=f'{column}{r}')
            ET.SubElement(cell,tag('f')).text=formula
    dimension=reference.find(tag('dimension'))
    if dimension is not None:dimension.set('ref',f'A1:E{max(LAST_ROW,max(ref_rows))}')
    ET.SubElement(book.find(tag('definedNames')),tag('definedName'),name='TT_CONTEXT').text="'ReferenceData'!$C$3:$E$502"
    op='$A3';name='$B3';bu='$C3'
    template=f'INDIRECT(IFERROR(VLOOKUP({bu},TT_BU_MAP,2,FALSE),"TT_EMPTY"))'
    types=f'INDIRECT(IFERROR(VLOOKUP(LEN({bu})&":"&{bu}&$E3,TT_TYPE_MAP,2,FALSE),"TT_EMPTY"))'
    # Escape Excel wildcard criteria: source labels are literal strings.
    def count(values,value):
        return f'COUNTIF({values},SUBSTITUTE(SUBSTITUTE(SUBSTITUTE({value},"~","~~"),"*","~*"),"?","~?"))'
    active='COUNTA($E3:$J3)>0';anchor='COUNTA($A3:$J3)>0'
    errors={
        'A':[f'AND({anchor},$A3<>"Create",$A3<>"Edit")',
             f'AND($A3="Create",{count("TT_EXISTING_NAMES","$B3")}>0)',
             'AND($A3="Edit",IFERROR(VALUE(VLOOKUP(LEN($B3)&":"&$B3&$C3,TT_RULES,2,FALSE)),0)<>1)'],
        'B':[f'AND({anchor},$B3="")','AND($B3<>"",OR(TYPE($B3)<>2,LEN($B3)>60,LEN(TRIM($B3))=0,CLEAN($B3)<>$B3))'],
        'C':[f'AND({anchor},$C3="")',f'AND($C3<>"",{count("TT_BU","$C3")}=0)'],
        'D':['AND($D3<>"",OR(TYPE($D3)<>2,LEN($D3)>240,LEN(TRIM($D3))=0,CLEAN($D3)<>$D3))'],
        'E':[f'AND({active},OR({op}="",{name}="",{bu}="",$E3=""))',f'AND($E3<>"",{count(template,"$E3")}=0)'],
        'F':[f'AND($F3<>"",{count(types,"$F3")}=0)'],
        'G':[f'AND({active},{op}="Create",$G3="")',f'AND($G3<>"",{count("TT_CURRENCY","$G3")}=0)'],
        'H':[f'AND({active},{op}="Create",$H3="")','AND($H3<>"",OR(TYPE($H3)<>1,$H3<=0))'],
        'I':[f'AND({active},{op}="Create",$J3<>"",$I3="")','AND($I3<>"",OR(TYPE($I3)<>1,$I3<=0))'],
        'J':['AND($I3<>"",$J3="")',f'AND($J3<>"",{count("TT_PERIOD","$J3")}=0)']}
    old_cfs=root.findall(tag('conditionalFormatting'))
    style=next(r.get('dxfId') for cf in old_cfs for r in cf if cf.get('sqref')=='B3:B502')
    for node in list(root):
        if node.tag in (tag('conditionalFormatting'),tag('dataValidations')):root.remove(node)
    index=list(root).index(root.find(tag('mergeCells')))+1
    for priority,(column,formulas) in enumerate(errors.items(),1):
        cf=ET.Element(tag('conditionalFormatting'),sqref=f'{column}3:{column}502')
        rule=ET.SubElement(cf,tag('cfRule'),type='expression',priority=str(priority),dxfId=style,stopIfTrue='1')
        ET.SubElement(rule,tag('formula')).text='IFERROR(OR('+','.join(formulas)+'),TRUE)'
        root.insert(index,cf);index+=1
    # Preserve the neutral banding and cell-border rules from the trusted asset.
    for cf in old_cfs:
        if cf.get('sqref')=='A3:K502':
            cf.set('sqref','A3:J502')
            for rule in cf:rule.set('priority',str(100+index))
            root.insert(index,cf);index+=1
    dvs=ET.Element(tag('dataValidations'),count='10')
    specs=[('A','list','"Create,Edit"','Choose Create or Edit for this entry.'),
        ('B','textLength','60','Name must be literal text of at most 60 characters.'),
        ('C','list','TT_BU','Business Unit must match a current target choice.'),
        ('D','textLength','240','Description must contain at most 240 characters.'),
        ('E','list',template,'Expense Template must belong to this rule Business Unit.'),
        ('F','list',types,'Expense Type must belong to the selected template.'),
        ('G','list','TT_CURRENCY','Currency must be an enabled monetary target choice.'),
        ('H','decimal','0','Amount must be a number greater than zero.'),
        ('I','decimal','0','Cumulative Amount must be a number greater than zero.'),
        ('J','list',f'INDIRECT(IF(OR({op}="Edit",$I3<>""),"TT_PERIOD","TT_EMPTY"))','Period requires Cumulative Amount and a current target choice.')]
    for col,kind,formula,message in specs:
        dv=ET.SubElement(dvs,tag('dataValidation'),type=kind,sqref=f'{col}3:{col}502',allowBlank='1',showInputMessage='0',showErrorMessage='1',errorStyle='stop',errorTitle='Invalid value',error=message)
        if kind in ('textLength','decimal'):dv.set('operator','lessThanOrEqual' if kind=='textLength' else 'greaterThan')
        ET.SubElement(dv,tag('formula1')).text=formula
    root.insert(index,dvs)
    members['xl/worksheets/sheet1.xml']=serialize(root,members['xl/worksheets/sheet1.xml'])
    members['xl/worksheets/sheet2.xml']=serialize(reference,members['xl/worksheets/sheet2.xml'])
    members['xl/workbook.xml']=serialize(book,members['xl/workbook.xml'])
    return apply_input_borders(members)
