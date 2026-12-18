"""Read sectioned audit-selection workbooks and the previous flat template."""
from __future__ import annotations
import argparse
from decimal import Decimal, InvalidOperation
import json
from pathlib import Path, PurePosixPath
import re
import zipfile
import xml.etree.ElementTree as ET
from dependent_fields import issues as dependency_issues
from lookup_values import load_catalog, normalize_currency, normalize_status
from fsm_task_adapter import read_input_bytes
import io

ROOT=Path(__file__).resolve().parents[1]
NS={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
REL='http://schemas.openxmlformats.org/officeDocument/2006/relationships'


def column(index):
    text=''
    while index:
        index,rem=divmod(index-1,26);text=chr(65+rem)+text
    return text


def _read_sheets(path,issues):
    sheets={}
    with zipfile.ZipFile(io.BytesIO(read_input_bytes(path))) as z:
        infos=z.infolist();names=[i.filename for i in infos]
        if len(names)!=len(set(names)) or sum(i.file_size for i in infos)>20_000_000:
            raise ValueError('Duplicate archive entries or workbook exceeds 20 MB expanded limit.')
        for name in names:
            if name.startswith('/') or '..' in PurePosixPath(name).parts or chr(92) in name:
                raise ValueError('Unsafe workbook archive path.')
            if any(part in name.lower() for part in ('vbaproject', 'externallink', 'embeddings/', 'connections.xml', 'querytables/')):
                raise ValueError('Macros, external links, embedded objects and data connections are unsupported.')
            if name.endswith('.rels') and any(r.get('TargetMode')=='External' for r in ET.fromstring(z.read(name))):
                raise ValueError('External relationships are unsupported.')
        wb=ET.fromstring(z.read('xl/workbook.xml'))
        relationships=ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))
        targets={r.get('Id'):r.get('Target') for r in relationships}
        strings=[]
        if 'xl/sharedStrings.xml' in names:
            strings=[''.join(n.itertext()) for n in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('m:si',NS)]
        for sheet in wb.findall('m:sheets/m:sheet',NS):
            name=sheet.get('name')
            if name in sheets:raise ValueError('Duplicate worksheet name.')
            target=targets[sheet.get('{'+REL+'}id')]
            sheet_path=target.lstrip('/') if target.startswith('/') else 'xl/'+target
            cells={}
            for cell in ET.fromstring(z.read(sheet_path)).findall('.//m:sheetData/m:row/m:c',NS):
                address=cell.get('r','')
                if not re.fullmatch(r'[A-Z]+[1-9][0-9]*',address):raise ValueError('Invalid cell address.')
                if address in cells:raise ValueError('Duplicate worksheet cell address.')
                if cell.find('m:f',NS) is not None or cell.get('t')=='e':
                    issues.append({'cell':name+'!'+address,'message':'Formula or Excel error cell is unsupported.'})
                raw=cell.findtext('m:v',default='',namespaces=NS)
                if cell.get('t')=='s':value=strings[int(raw)]
                elif cell.get('t')=='inlineStr':value=''.join(cell.find('m:is',NS).itertext())
                else:value=raw
                cells[address]=value
            sheets[name]=cells
    return sheets


def _normalize(field,value,address,issues,references):
    def issue(message):issues.append({'cell':address,'message':message})
    if value!=value.strip() or any(ord(ch)<32 for ch in value):
        issue('Remove surrounding whitespace or control characters; no silent identity normalization.')
    kind=field['kind']
    if kind in {'choice','operation'}:
        options={'yes':'Y','no':'N','Y':'Y','N':'N'} if kind=='choice' else {'create':'create','update':'update'}
        normalized=options.get(value,options.get(value.lower()))
        if normalized is None:issue('Choose Yes/No.' if kind=='choice' else 'Choose Create/Update.')
        else:value=normalized
    elif kind in {'status','currency'}:
        try:value=(normalize_status if kind=='status' else normalize_currency)(value,references)
        except ValueError as exc:issue(str(exc))
    if field.get('maxLength') and len(value)>field['maxLength']:
        issue('Maximum length is '+str(field['maxLength'])+' characters.')
    if kind=='positive':
        try:
            number=Decimal(value)
            if not number.is_finite() or number<=0:raise InvalidOperation
            if field.get('whole_number') and number!=number.to_integral_value():
                issue('Enter a positive whole number of days; fractions are not accepted.')
        except InvalidOperation:issue('Enter a finite number greater than zero.')
    return value


def _parse_standard_table(sheets,catalog,references,result):
    layout=catalog['table_layout'];cells=sheets[layout['sheet']];issues=result['issues'];seen=set()
    for i,field in enumerate(catalog['fields'],1):
        address=column(i)+'4'
        if cells.get(address) not in {field.get('workbook_label',field['label']),field['label']}:
            issues.append({'cell':address,'message':'Header must be exactly '+field['label']})
    for address,value in cells.items():
        if not value:continue
        m=re.fullmatch(r'([A-Z]+)([0-9]+)',address);index=0
        for char in m[1]:index=index*26+ord(char)-64
        row=int(m[2])
        in_guide=cells.get('A508')=='Field Guide' and 508<=row<=535 and index<=8
        if index>26 or (index==23 and row>=4) or (row>layout['last_data_row'] and index<=22 and not in_guide):
            issues.append({'cell':address,'message':'Unsupported extra column or input beyond the 500-row table.'})
    for row in range(layout['first_data_row'],layout['last_data_row']+1):
        values=[cells.get(column(i)+str(row),'') for i in range(1,23)]
        if not any(values):continue
        record={'source_row':row};locations={}
        for i,(field,value) in enumerate(zip(catalog['fields'],values),1):
            key=field['key'];address=layout['sheet']+'!'+column(i)+str(row);locations[key]=address
            if value=='':
                if field.get('required'):issues.append({'cell':address,'message':field['label']+' is required.'})
            else:record[key]=_normalize(field,value,address,issues,references)
        if record.get('Name') in seen:issues.append({'cell':locations['Name'],'message':'Duplicate rule identity.'})
        if record.get('Name'):seen.add(record['Name'])
        record['source_cells']=locations;issues.extend(dependency_issues(record,locations));result['rows'].append(record)
    result['layout']='standard-row-table';result['status']='invalid' if issues else 'parsed';return result


def _parse_form(sheets,catalog,references,result):
    layout=catalog['form_layout'];cells=sheets[layout['sheet']];issues=result['issues']
    keys=layout['field_rows'];field_map={f['key']:f for f in catalog['fields']}
    header=layout['column_header_row'];count=0
    while cells.get(column(count+2)+str(header))=='Rule '+str(count+1):count+=1
    if count<3 or cells.get('A6')!='Setup option' or cells.get(column(count+2)+'6')!='When to complete / effect of No':
        issues.append({'cell':'A6','message':'Use the exact single-tab template column headers.'})
        result['status']='invalid';return result
    for key,row in keys.items():
        if cells.get('A'+str(row))!=field_map[key]['label']:
            issues.append({'cell':'A'+str(row),'message':'Header must be exactly '+field_map[key]['label']})
    allowed_rows=set(keys.values())|{6,43,44,45}
    for address,value in cells.items():
        if not value:continue
        m=re.fullmatch(r'([A-Z]+)([0-9]+)',address);c=0
        for ch in m[1]:c=c*26+ord(ch)-64
        row=int(m[2])
        if 2<=c<=count+1 and row in {43,44,45} and not (c==2 and value=='UI only · not imported'):
            issues.append({'cell':address,'message':'Keyword settings are UI-only; new input is not supported in this CSV workbook.'})
        if c>count+2 or (2<=c<=count+1 and row<layout['reference_start_row'] and row not in allowed_rows):
            issues.append({'cell':address,'message':'Unsupported extra column or input outside a registered field.'})
    seen=set()
    for index in range(count):
        c=column(index+2);record={'source_row':keys['Name'],'source_column':c};locations={}
        if not any(cells.get(c+str(row),'')!='' for row in keys.values()):continue
        for key,row in keys.items():
            field=field_map[key];address=c+str(row);locations[key]=layout['sheet']+'!'+address;value=cells.get(address,'')
            if value=='':
                if field.get('required'):issues.append({'cell':locations[key],'message':field['label']+' is required.'})
            else:record[key]=_normalize(field,value,locations[key],issues,references)
        if record.get('Name') in seen:issues.append({'cell':locations['Name'],'message':'Duplicate rule identity.'})
        if record.get('Name'):seen.add(record['Name'])
        record['source_cells']=locations;issues.extend(dependency_issues(record,locations));result['rows'].append(record)
    result['layout']='single-tab-form';result['status']='invalid' if issues else 'parsed';return result


def _parse_workbook(path:Path,reference_catalog=None,environment=None):
    catalog=json.loads((ROOT/'references/intake-fields.json').read_text())
    references=load_catalog(reference_catalog,environment) if reference_catalog else None
    result={'task_code':catalog['task_code'],'rows':[],'issues':[]};issues=result['issues']
    sheets=_read_sheets(path,issues)
    if set(sheets)=={catalog['form_layout']['sheet']}:
        if sheets[catalog['table_layout']['sheet']].get('A4')=='Operation *':
            return _parse_standard_table(sheets,catalog,references,result)
        return _parse_form(sheets,catalog,references,result)
    old_names={catalog['sheet'],'Reference Lists','Field Guide'}
    new_names={s['name'] for s in catalog['input_sheets']}|{'Reference Lists','Field Guide'}
    legacy=set(sheets)==old_names
    if set(sheets)!=new_names and not legacy:raise ValueError('Unexpected or missing worksheet; use the complete task template.')
    field_map={f['key']:f for f in catalog['fields']}
    specs=[{'name':catalog['sheet'],'fields':list(field_map)}] if legacy else catalog['input_sheets']
    records={};source_cells={}
    for spec in specs:
        name=spec['name'];cells=sheets[name];fields=[field_map[key] for key in spec['fields']]
        header=catalog['header_row'];first=catalog['first_data_row'];seen=set()
        for i,field in enumerate(fields,1):
            allowed=[field['label'],*field.get('legacy_labels',[])]
            address=column(i)+str(header)
            if cells.get(address) not in allowed:
                issues.append({'cell':name+'!'+address,'message':'Header must be exactly '+field['label']})
        for address,value in cells.items():
            match=re.fullmatch(r'([A-Z]+)([0-9]+)',address);index=0
            for ch in match[1]:index=index*26+ord(ch)-64
            if value and int(match[2])>=header and index>len(fields):
                issues.append({'cell':name+'!'+address,'message':'Unsupported extra column.'})
        numbers=sorted({int(re.search(r'[0-9]+$',a).group()) for a in cells})
        local=[]
        for row in numbers:
            if row<first:continue
            values=[cells.get(column(i)+str(row),'') for i in range(1,len(fields)+1)]
            if not any(v!='' for v in values):continue
            record={'source_row':row};locations={}
            for i,(field,value) in enumerate(zip(fields,values),1):
                address=name+'!'+column(i)+str(row)
                if value=='':
                    if field.get('required'):issues.append({'cell':address,'message':field['label']+' is required.'})
                    continue
                record[field['key']]=_normalize(field,value,address,issues,references);locations[field['key']]=address
            key=record.get('Name')
            if key in seen:issues.append({'cell':name+'!'+column(spec['fields'].index('Name')+1)+str(row),'message':'Duplicate rule identity in worksheet.'})
            if key:seen.add(key)
            local.append(record)
            if key and key not in source_cells:source_cells[key]={}
            if key:source_cells[key].update(locations)
        records[name]=local
    details=records[catalog['sheet'] if legacy else 'Rule Details'];joined={}
    for record in details:
        key=record.get('Name')
        if key and key not in joined:joined[key]=dict(record)
        elif not key:result['rows'].append(record)
    if not legacy:
        for name,section_rows in records.items():
            if name=='Rule Details':continue
            for record in section_rows:
                key=record.get('Name')
                if key not in joined:
                    issues.append({'cell':name+'!A'+str(record['source_row']),'message':'Name must match exactly one row in Rule Details.'});continue
                for field,value in record.items():
                    if field not in {'Name','source_row'}:joined[key][field]=value
    for key,record in joined.items():
        record['source_cells']=source_cells[key];result['rows'].append(record)
    for record in result['rows']:issues.extend(dependency_issues(record,record.get('source_cells')))
    result['status']='invalid' if issues else 'parsed'
    result['layout']='previous-flat' if legacy else 'section-tabs'
    return result



def parse_workbook(path:Path,reference_catalog=None,environment=None):
    """Validate stored values independently of Excel formatting or paste method.

    Invalid input is atomic: retain cell diagnostics but expose no rows that
    could be mistaken for a usable partial import. Reparse the corrected file.
    """
    result=_parse_workbook(path,reference_catalog,environment)
    criteria=('RandomAuditFlag','TotalAmountFlag','ReceiptsRequiredFlag',
              'ImageReceiptMissingFlag','PolicyViolationsFlag',
              'EmployeeOnAuditListFlag','AgedExpenseFlag','EmploymentStatusFlag')
    for row in result['rows']:
        if row.get('operation')=='create' and not any(row.get(k)=='Y' for k in criteria):
            result['issues'].append({'cell':row.get('source_cells',{}).get('Name','workbook'),
                'message':'Select at least one supported audit criterion for a new rule.'})
    if result['issues'] or result['status']=='invalid':
        result['status']='invalid'
        result['rejected_row_count']=len(result['rows'])
        result['rows']=[]
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workbook',type=Path);parser.add_argument('--output',type=Path)
    parser.add_argument('--references',type=Path);parser.add_argument('--environment')
    args=parser.parse_args()
    try:result=parse_workbook(args.workbook,args.references,args.environment)
    except (ValueError,KeyError,IndexError,TypeError,zipfile.BadZipFile,ET.ParseError) as exc:
        result={'status':'invalid','rows':[],'issues':[{'cell':'workbook','message':str(exc)}]}
    if args.output:
        if args.output.exists() or args.output.is_symlink() or args.output.parent.is_symlink() or '..' in args.output.parts or args.output.resolve()==args.workbook.resolve():parser.error('Refusing to overwrite an existing output or source workbook.')
        args.output.parent.mkdir(parents=True,exist_ok=True)
        try:
            with args.output.open('x',encoding='utf-8') as output:output.write(json.dumps(result,indent=2)+'\n')
        except FileExistsError:parser.error('Refusing to overwrite an output created during parsing.')
    print(json.dumps(result,indent=2));return 2 if result['status']=='invalid' else 0


if __name__=='__main__':raise SystemExit(main())
