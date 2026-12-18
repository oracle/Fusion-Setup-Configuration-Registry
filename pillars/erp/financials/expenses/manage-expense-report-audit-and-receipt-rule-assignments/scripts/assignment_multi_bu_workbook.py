"""Native dynamic rule choices and complete assignment history for prepared BUs."""
from datetime import datetime, timezone
import hashlib
import io
import json
import zipfile
from xml.etree import ElementTree as ET

from assignment_excel_validation import (BLOCK_WIDTH, HISTORY_FIELDS, MAX_HISTORY,
    column, history_serial, validation_cells, validation_defined_names)
from assignment_grid_workbook import NS, REL, TAG, _dimension, _sort, _writer
from assignment_inline_bu_workbook import build_inline_bu_bytes, shift_helper_formula
from assignment_layout import UI_SECTIONS, UI_SHEET
from assignment_shared_bu_workbook import CONTENT_NS, PACKAGE_REL, _worksheet_part


MULTI_BU_MARKER='FSCR_MULTI_BU_V1'
MULTI_BU_SHEET='MultiBUData'
ACTIVE_VALIDATION_MARKER='FSCR_MULTI_ACTIVE_VALIDATION_V1'
MODEL_CHUNK_SIZE=30000
MAX_MODEL_BYTES=16000000
MAX_LITERAL_CELLS=300000


def canonical_json(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False)


def model_chunks(payload):
    """Keep each JSON chunk below Excel's UTF-16 cell text limit."""
    chunks=[];current=[];units=0
    for character in payload:
        size=2 if ord(character)>0xFFFF else 1
        if units+size>MODEL_CHUNK_SIZE:
            chunks.append(''.join(current));current=[];units=0
        current.append(character);units+=size
    if current:chunks.append(''.join(current))
    return chunks


def _time(value):
    try:
        parsed=datetime.fromisoformat(value.replace('Z','+00:00'))
        if parsed.utcoffset() is None:
            raise ValueError
        return parsed
    except (AttributeError,TypeError,ValueError) as exc:
        raise ValueError('Multi-BU generation time requires a timezone.') from exc


def _models(prepared_models,generated):
    from create_workbook import validate_model
    if not isinstance(prepared_models,list) or not 1<=len(prepared_models)<=10000:
        raise ValueError('Supply one or more complete prepared Business Unit models; do not truncate the requested set.')
    models=[]
    names,identifiers=set(),set()
    common=None
    for model in prepared_models:
        if not isinstance(model,dict) or not isinstance(model.get('validation_context'),dict):
            raise ValueError('Every dynamic Business Unit requires complete prepared assignment history.')
        model=validate_model(model,environment=model.get('environment'),request_id=model.get('request_id'),now=generated)
        context=model['validation_context']
        current=(model['environment'],model['request_id'],context['mode'])
        if common is not None and current!=common:
            raise ValueError('All prepared Business Units must share the same environment, request and validation mode.')
        common=current
        if any(tab['rows'] for tab in model['tabs'].values()):
            raise ValueError('Dynamic customer workbooks require blank assignment input rows.')
        name,identifier=model['business_unit'],str(model['business_unit_id'])
        if name in names or identifier in identifiers:
            raise ValueError('Prepared Business Unit names and IDs must be unique.')
        names.add(name);identifiers.add(identifier)
        text_values=[name]
        for family,_ in UI_SECTIONS:
            expected=list(dict.fromkeys(row['RuleName'] for row in context['history'] if row['RuleSetType']==family))
            edit=model['tabs'][family].get('edit_names',expected)
            if set(edit)!=set(expected):
                raise ValueError('Each Edit rule list must retain the complete saved-history names for its Business Unit.')
            text_values.extend(model['tabs'][family]['names']);text_values.extend(edit)
        if any(len(value.encode('utf-16-le'))//2>32767 for value in text_values):
            raise ValueError('A Business Unit or rule name exceeds Excel cell text capacity; no name was truncated.')
        models.append(model)
    payloads=[canonical_json(model) for model in models]
    if sum(len(payload.encode('utf-8')) for payload in payloads)>MAX_MODEL_BYTES:
        raise ValueError('The complete model bundle exceeds the bounded workbook size; use smaller complete BU groups.')
    return models,payloads,common


def _entries(model,family):
    return [row for row in model['validation_context']['history'] if row['RuleSetType']==family]


def _edit_names(model,family):
    return model['tabs'][family].get('edit_names',list(dict.fromkeys(row['RuleName'] for row in _entries(model,family))))


def _source_reference(bu,family,suffix):
    return 'MB'+str(bu)+'_'+family+'_'+suffix


def _active_reference(family,suffix):
    return 'INDIRECT("MB"&MB_ACTIVE_BU&"_'+family+'_'+suffix+'")'


def name_validation_formula(family,row=5):
    """Excel list validation resolves a static name, without a dynamic-name hop."""
    if family not in {name for name,_ in UI_SECTIONS}:
        raise ValueError('Select a supported assignment family for the Name control.')
    formula=('INDIRECT(IF(MB_ACTIVE_BU>0,IF(EXACT($A'+str(row)+',"Create"),"MB"&MB_ACTIVE_BU&"_'+
             family+'_CREATE",IF(EXACT($A'+str(row)+',"Edit"),"MB"&MB_ACTIVE_BU&"_'+family+
             '_EDIT","AR_EMPTY")),"AR_EMPTY"))')
    if len(formula)>255:
        raise ValueError('Name validation exceeds the native Excel formula bound.')
    return formula


def _history_formula(family,suffix):
    reference=_active_reference(family,suffix)
    indexed='INDEX('+reference+',ROW()-1)'
    value=('IF(COUNT('+indexed+')=0,"",'+indexed+')' if suffix in ('HS','HE') else indexed)
    return 'IFERROR('+value+',"")'


def _data_tree(models,payloads,generated_at,common):
    tree=ET.Element(TAG('worksheet'))
    ET.SubElement(tree,TAG('dimension'),ref='A1:X1')
    data=ET.SubElement(tree,TAG('sheetData'))
    put=_writer(data)
    bundle_hash=hashlib.sha256(canonical_json(models).encode('utf-8')).hexdigest()
    for address,value in zip(('A1','B1','C1','D1','E1','F1','G1','H1'),
            (MULTI_BU_MARKER,generated_at,*common,len(models),bundle_hash,MODEL_CHUNK_SIZE)):
        put(address,value)
    put('I1',None)
    index_cell=next(cell for row in data for cell in row if cell.get('r')=='I1')
    ET.SubElement(index_cell,TAG('f')).text='SUMPRODUCT(--EXACT(AR_SELECTED_BU,AR_BUS),MB_BU_INDEX)'
    start=len(models)+5
    ranges={}
    literal_cells=8+len(models)*7
    for number,(model,payload) in enumerate(zip(models,payloads),1):
        chunks=model_chunks(payload)
        sizes=[len(chunks),1]
        for family,_ in UI_SECTIONS:
            sizes.extend((len(model['tabs'][family]['names']),len(_edit_names(model,family)),len(_entries(model,family))))
        height=max(sizes)
        if start+height-1>1048576:
            raise ValueError('The complete Business Unit bundle exceeds worksheet row capacity.')
        manifest=(number,model['business_unit'],str(model['business_unit_id']),start,height,len(chunks),
                  hashlib.sha256(payload.encode('utf-8')).hexdigest())
        for col,value in enumerate(manifest,1):
            put(column(col)+str(number+2),value)
        for index,chunk in enumerate(chunks):
            for col,value in zip(('A','B','C'),(number,index+1,chunk)):
                put(col+str(start+index),value)
        literal_cells+=3*len(chunks)
        for family_index,(family,_) in enumerate(UI_SECTIONS):
            entries=_entries(model,family)
            columns={suffix:column(5+family_index*5+offset)
                     for offset,suffix in enumerate(('CREATE','EDIT','HS','HE','HN'))}
            tables={'CREATE':model['tabs'][family]['names'],'EDIT':_edit_names(model,family),
                'HS':[history_serial(row['EffectiveStartDate']) for row in entries],
                'HE':[history_serial(row.get('EffectiveEndDate')) for row in entries],
                'HN':[row['RuleName'] for row in entries]}
            for suffix,values in tables.items():
                if suffix in ('CREATE','EDIT') and not values:
                    target="'ReferenceData'!$A$1"
                else:
                    col=columns[suffix]
                    target="'"+MULTI_BU_SHEET+"'!$"+col+'$'+str(start)+':$'+col+'$'+str(start+max(1,len(values))-1)
                ranges[_source_reference(number,family,suffix)]=target
                literal_cells+=len(values)
                if literal_cells>MAX_LITERAL_CELLS:
                    raise ValueError('The complete Business Unit tables exceed the bounded workbook size; use smaller complete BU groups.')
                for index,value in enumerate(values):
                    put(columns[suffix]+str(start+index),value)
        start+=height+1
    _sort(data)
    _dimension(tree,'A1:X'+str(start-2))
    return tree,ranges


def _active_validation(models,common):
    history=[]
    for family,_ in UI_SECTIONS:
        history.extend(max((_entries(model,family) for model in models),key=len))
    if len(history)>MAX_HISTORY:
        raise ValueError('Combined active family history bounds exceed 10000 rows; use smaller complete BU groups.')
    scaffold={'mode':common[2],'complete':True,'business_unit':'','history':history}
    cells=validation_cells(context=scaffold,last_row=502)
    for address in list(cells):
        if address.endswith('1') and address[-2].isalpha():
            del cells[address]
    def literal(address,value):
        cells[address]={'type':'n' if type(value) is int else 's','value':value}
    def formula(address,value):
        cells[address]={'type':'f','value':value}
    literal('A1',ACTIVE_VALIDATION_MARKER);literal('B1',common[2]);literal('D1',502)
    formula('C1','IF(MB_ACTIVE_BU>0,1,0)')
    formula('E1','IF(MB_ACTIVE_BU>0,AR_SELECTED_BU,"")')
    for index,(family,_) in enumerate(UI_SECTIONS):
        first=1+BLOCK_WIDTH*index
        count=max(len(_entries(model,family)) for model in models)
        for row in range(2,max(1,count)+2):
            for suffix,offset in HISTORY_FIELDS.items():
                if suffix in ('HS','HE','HN'):
                    formula(column(first+offset)+str(row),_history_formula(family,suffix))
            cells.pop(column(first+16)+str(row),None)
        formula(column(19+index)+'1','COUNT(AV'+str(index)+'HS)')
    for cell in cells.values():
        if cell['type']=='f':
            cell['value']=shift_helper_formula(cell['value'],2)
    tree=ET.Element(TAG('worksheet'))
    last=max(int(''.join(character for character in address if character.isdigit())) for address in cells)
    ET.SubElement(tree,TAG('dimension'),ref='A1:CB'+str(last))
    data=ET.SubElement(tree,TAG('sheetData'));put=_writer(data)
    for address,spec in cells.items():
        put(address,spec['value'] if spec['type']!='f' else None)
    by_address={cell.get('r'):cell for row in data for cell in row}
    for address,spec in cells.items():
        if spec['type']=='f':
            ET.SubElement(by_address[address],TAG('f')).text=spec['value']
    _sort(data)
    return tree,validation_defined_names(context=scaffold,last_row=502)


def build_multi_bu_bytes(template_raw, *, prepared_models, selected_business_unit=None,
                         generated_at=None,now=None,header_template_raw=None,selector_template_raw=None):
    """Build dynamic native controls from all complete current-request models.

    No model is dropped. Workbook metadata and model hashes are data integrity
    checks, not capture authentication or import authorization.
    """
    now=datetime.now(timezone.utc) if now is None else now
    if not isinstance(now,datetime) or now.utcoffset() is None:
        raise ValueError('Multi-BU generation requires an explicit timezone.')
    generated_at=now.isoformat() if generated_at is None else generated_at
    generated=_time(generated_at)
    if not 0<=(now-generated).total_seconds()<=60:
        raise ValueError('Retained generation time must match the current generation clock.')
    models,payloads,common=_models(prepared_models,generated)
    if selected_business_unit is not None and selected_business_unit not in {model['business_unit'] for model in models}:
        raise ValueError('Select an exact prepared Business Unit from this bundle.')
    store,stored_ranges=_data_tree(models,payloads,generated_at,common)
    active,active_names=_active_validation(models,common)
    catalog={'environment':common[0],'captured_at':generated_at,'source':'complete current-request prepared BU bundle',
        'records':[{'BusinessUnitName':model['business_unit'],'BusinessUnitId':str(model['business_unit_id'])} for model in models]}
    # Initial construction supplies only styling/structure. All active choices
    # and history below are replaced by the dynamic multi-BU contracts.
    base=build_inline_bu_bytes(template_raw,catalog=catalog,prepared_model=models[0],
        header_template_raw=header_template_raw,selector_template_raw=selector_template_raw,now=generated)
    with zipfile.ZipFile(io.BytesIO(base)) as archive:
        ui_part=_worksheet_part(archive,UI_SHEET)
        ref_part=_worksheet_part(archive,'ReferenceData')
        validation_part=_worksheet_part(archive,'ValidationData')
        ui=ET.fromstring(archive.read(ui_part));put=_writer(ui.find(TAG('sheetData')))
        put('D1',selected_business_unit)
        # One Operation field spans both header rows. Keep the input column and
        # all assignment row coordinates stable.
        ui_cells={cell.get('r'):cell for row in ui.find(TAG('sheetData')) for cell in row}
        operation_style=ui_cells['A4'].get('s')
        put('A3','Operation *');put('A4',None);put('B4',None)
        if operation_style is not None:ui_cells['A3'].set('s',operation_style)
        for merged in ui.find(TAG('mergeCells')):
            if merged.get('ref')=='A3:B3':merged.set('ref','A3:B4')
        for index,(family,_) in enumerate(UI_SECTIONS):
            col=column(3+index*3)
            name_control=next(node for node in ui.findall(TAG('dataValidations')+'/'+TAG('dataValidation'))
                              if node.get('sqref')==col+'5:'+col+'504')
            name_control.find(TAG('formula1')).text=name_validation_formula(family)
        reference=ET.fromstring(archive.read(ref_part));data=reference.find(TAG('sheetData'))
        for row in data:
            row[:]=[cell for cell in row if cell.get('r').rstrip('0123456789') in ('A','B','C','D')]
        put=_writer(data);put('B2',None)
        cell=next(cell for row in data for cell in row if cell.get('r')=='B2')
        ET.SubElement(cell,TAG('f')).text='AR_SELECTED_BU'
        for number,model in enumerate(models,1):
            for col,value in (('M',model['business_unit']),('N',str(model['business_unit_id'])),('O',number)):
                put(col+str(number),value)
        _sort(data);_dimension(reference,'A1:O'+str(max(6,len(models))))
        workbook=ET.fromstring(archive.read('xl/workbook.xml'));names=workbook.find(TAG('definedNames'))
        for name in list(names):
            if name.get('name').startswith('AV') or name.get('name')=='AR_BU' or any(
                    name.get('name')=='AR_'+family+'_'+suffix for family,_ in UI_SECTIONS for suffix in ('CREATE','EDIT')):
                names.remove(name)
        additions={**active_names,**stored_ranges,'AR_BU':"'"+UI_SHEET+"'!$D$1",
            'MB_ACTIVE_BU':"'"+MULTI_BU_SHEET+"'!$I$1",'MB_BU_INDEX':"'ReferenceData'!$O$1:$O$"+str(len(models))}
        for family,_ in UI_SECTIONS:
            for suffix in ('CREATE','EDIT'):
                additions['AR_'+family+'_'+suffix]='INDIRECT(IF(MB_ACTIVE_BU>0,"MB"&MB_ACTIVE_BU&"_'+family+'_'+suffix+'","AR_EMPTY"))'
        for name,value in additions.items():
            ET.SubElement(names,TAG('definedName'),name=name).text=value
        sheets=workbook.find(TAG('sheets'));relations=ET.fromstring(archive.read('xl/_rels/workbook.xml.rels'))
        ids={node.get('Id') for node in relations};number=1
        while 'rId'+str(number) in ids:number+=1
        rid='rId'+str(number);part_number=1
        while 'xl/worksheets/sheet'+str(part_number)+'.xml' in archive.namelist():part_number+=1
        store_part='xl/worksheets/sheet'+str(part_number)+'.xml'
        ET.SubElement(sheets,TAG('sheet'),name=MULTI_BU_SHEET,state='veryHidden',
            sheetId=str(max(int(node.get('sheetId')) for node in sheets)+1),attrib={'{'+REL+'}id':rid})
        ET.SubElement(relations,'{'+PACKAGE_REL+'}Relationship',Id=rid,Type=REL+'/worksheet',Target=store_part[3:])
        content=ET.fromstring(archive.read('[Content_Types].xml'))
        ET.SubElement(content,'{'+CONTENT_NS+'}Override',PartName='/'+store_part,
            ContentType='application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml')
        changed={ui_part:ui,ref_part:reference,validation_part:active,store_part:store,
            'xl/workbook.xml':workbook,'xl/_rels/workbook.xml.rels':relations,'[Content_Types].xml':content}
        serialized={}
        try:
            for name,tree in changed.items():
                ET.register_namespace('',CONTENT_NS if name=='[Content_Types].xml' else PACKAGE_REL if name.endswith('.rels') else NS)
                serialized[name]=ET.tostring(tree,encoding='utf-8',xml_declaration=True).replace(b'\r',b'&#13;')
        finally:ET.register_namespace('',NS)
        output=io.BytesIO()
        with zipfile.ZipFile(output,'w') as target:
            for member in archive.infolist():target.writestr(member,serialized.pop(member.filename,archive.read(member.filename)))
            for name,value in serialized.items():target.writestr(name,value)
    result=output.getvalue()
    with zipfile.ZipFile(io.BytesIO(result)) as final:expanded=sum(member.file_size for member in final.infolist())
    if len(result)>20000000 or expanded>64000000:
        raise ValueError('The complete multi-BU workbook exceeds its archive bound; use smaller complete BU groups.')
    return result
