"""Parse task workbook data and evaluate captured, routed lookup evidence.

No network, imports, credentials or approval implementation lives here.
"""
import argparse
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import zipfile
from xml.etree import ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
TASK='EXM_MANAGE_CORPORATE_CARD_EXPENSE_TYPES'
TYPE='EXM_CARD_EXPENSE_TYPE'
NS={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main',
    'r':'http://schemas.openxmlformats.org/officeDocument/2006/relationships'}

class IntakeError(ValueError):pass

def require(condition,message):
    if not condition:raise IntakeError(message)

def read_json(path):return json.loads(Path(path).read_text())

def date_only_format(code):
    """Recognize calendar formats without treating escaped literals as tokens."""
    if not isinstance(code,str) or not code:return False
    # Locale/currency IDs and display colors do not change the stored date.
    code=re.sub(r'\[\$[^\]]*\]|\[(?:black|blue|cyan|green|magenta|red|white|yellow)\]','',code,flags=re.I)
    code=re.sub(r'"(?:[^"]|"")*"|\\.|_.|\*.','',code).lower()
    # Time, elapsed-time, number and conditional formats remain unsupported.
    return bool(re.fullmatch(r'[ymd\s/.,()\-]+',code) and 'd' in code and ('m' in code or 'y' in code))

def excel_calendar_date(value,format_id,formats,location,date1904=False):
    try:serial=Decimal(value)
    except InvalidOperation as exc:raise IntakeError(location+': invalid Excel calendar date') from exc
    require(serial.is_finite() and serial==serial.to_integral_value(),location+': date-only input cannot contain a time or fractional day')
    require(format_id in (14,15,16,17)
            or date_only_format(formats.get(format_id,'')),location+': numeric date requires a date-only cell format')
    if date1904:
        require(0<=serial<=(date.max-date(1904,1,1)).days,location+': invalid Excel calendar date')
        return (date(1904,1,1)+timedelta(days=int(serial))).isoformat()
    require(1<=serial<=2958465 and serial!=60,location+': invalid Excel calendar date')
    serial=int(serial)
    return (date(1899,12,31)+timedelta(days=serial-(1 if serial>60 else 0))).isoformat()

def normalize_value(value,field,location):
    require(not isinstance(value,bool),location+': boolean is not a scalar input')
    kind=field['type']
    require(isinstance(value,str),location+': identifiers and business values must be literal text')
    if kind=='integer':
        require(bool(re.fullmatch(r'[+-]?\d{1,18}',value)),location+': enter a signed integer of at most 18 digits as text')
        value=str(int(value))
    elif kind=='date':
        require(bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}',value)),location+': enter a calendar date YYYY-MM-DD as text')
        try:date.fromisoformat(value)
        except ValueError as exc:raise IntakeError(location+': invalid calendar date') from exc
    elif kind=='choice':
        choices={'yes':'Y','no':'N','Y':'Y','N':'N'}
        key=value if value in ('Y','N') else value.strip().lower()
        require(key in choices,location+': Enabled must be Yes or No')
        value=choices[key]
    if field.get('max_length'):require(len(value)<=field['max_length'],location+': exceeds maximum length')
    return value

def parse_workbook(path):
    path=Path(path)
    contract=read_json(ROOT/'references/intake-fields.json')
    sections={s['sheet']:s for s in contract['sections']}
    result={'schema_version':'card-types-workbook-v1','task_code':TASK,'lookup_type':TYPE,
            'source_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
            'sections':{s['key']:[] for s in sections.values()}}
    try:
        with zipfile.ZipFile(path) as z:
            names=z.namelist()
            require(len(names)==len(set(names)),'Duplicate ZIP members')
            require(sum(i.file_size for i in z.infolist())<=50_000_000,'Workbook exceeds expanded-size limit')
            for name in names:
                require(not name.startswith('/') and '..' not in PurePosixPath(name).parts,'Unsafe workbook member')
                require(not any(x in name.lower() for x in ('vbaproject','externallink','embeddings/','connections.xml','querytables/')),'Macros, external links and embedded data are not accepted')
                if name.endswith('.rels'):
                    rel=ET.fromstring(z.read(name))
                    require(not any(r.get('TargetMode')=='External' for r in rel),'External workbook relationships are not accepted')
            wb=ET.fromstring(z.read('xl/workbook.xml'))
            props=wb.find('s:workbookPr',NS)
            date1904=props is not None and props.get('date1904') in ('1','true')
            rels={r.get('Id'):r.get('Target') for r in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
            strings=[]
            if 'xl/sharedStrings.xml' in names:
                strings=[''.join(t.text or '' for t in e.findall('.//s:t',NS)) for e in ET.fromstring(z.read('xl/sharedStrings.xml')).findall('s:si',NS)]
            sheets=wb.findall('s:sheets/s:sheet',NS)
            sheet_names=[s.get('name') for s in sheets]
            required_sheets={name for name,spec in sections.items() if not spec.get('legacy_only')}
            require(len(sheet_names)==len(set(sheet_names)) and
                    (set(sheet_names)==required_sheets or set(sheet_names)==set(sections)),
                    'Workbook must contain the two template sheets, or all four legacy sheets with blank translation tables')
            for sheet in sheets:
                name=sheet.get('name'); spec=sections[name]
                target=rels.get(sheet.get('{'+NS['r']+'}id'),'')
                member=target.lstrip('/') if target.startswith('/') else 'xl/'+target
                require('..' not in PurePosixPath(member).parts and member.startswith('xl/worksheets/'),'Unsafe sheet path')
                xml=ET.fromstring(z.read(member));cells={};numeric={}
                styles=ET.fromstring(z.read('xl/styles.xml')) if 'xl/styles.xml' in names else None
                formats={} if styles is None else {int(n.get('numFmtId')):n.get('formatCode','') for n in styles.findall('s:numFmts/s:numFmt',NS)}
                xfs=[] if styles is None else styles.findall('s:cellXfs/s:xf',NS)
                for c in xml.findall('.//s:sheetData/s:row/s:c',NS):
                    address=c.get('r','')
                    require(bool(re.fullmatch('[A-Z]+[1-9][0-9]*',address)),'Invalid cell address')
                    require(address not in cells,'Duplicate cell '+address)
                    require(c.find('s:f',NS) is None,name+'!'+address+': formulas are not accepted')
                    typ=c.get('t');v=c.find('s:v',NS)
                    raw='' if v is None or v.text is None else v.text
                    if typ=='s':
                        require(raw.isdigit() and int(raw)<len(strings),'Invalid shared string index')
                        value=strings[int(raw)]
                    elif typ=='inlineStr':value=''.join(t.text or '' for t in c.findall('.//s:t',NS))
                    elif typ in ('b','e'):raise IntakeError(name+'!'+address+': boolean/error cells are not accepted')
                    else:
                        value=raw
                        if value and typ not in ('str',):numeric[address]=int(c.get('s','0'))
                    cells[address]=value
                labels=[f['label'] for f in spec['fields']]
                for i,label in enumerate(labels,1):require(cells.get(column(i)+'4','')==label,name+': unexpected row-4 header')
                rows={}
                for address,value in cells.items():
                    match=re.fullmatch('([A-Z]+)([0-9]+)',address);col,row=match.group(1),int(match.group(2))
                    ci=column_number(col)
                    if row==4 and ci>len(labels):require(value=='',name+': unknown header')
                    if row<5 or value=='':continue
                    require(not spec.get('legacy_only'),name+': translation input is not supported; leave the legacy translation table blank')
                    require(ci<=len(labels),name+'!'+address+': unknown populated column')
                    field=spec['fields'][ci-1]
                    if address in numeric:
                        require(field['type'] in ('integer','date'),name+'!'+address+': identifiers and text must be stored as text')
                        if field['type']=='date':
                            style=numeric[address]
                            require(style<len(xfs),'Missing date style')
                            fmt=int(xfs[style].get('numFmtId','0'))
                            value=excel_calendar_date(value,fmt,formats,name+'!'+address,date1904)
                        else:
                            require(bool(re.fullmatch(r'-?\d{1,15}',value)),name+'!'+address+': numeric input is fractional or exceeds Excel safe precision; use literal text')
                    rows.setdefault(row,{'values':{},'provenance':{}})
                    rows[row]['values'][field['key']]=normalize_value(value,field,name+'!'+address)
                    rows[row]['provenance'][field['key']]=name+'!'+address
                records=[];seen=set()
                for row,record in sorted(rows.items()):
                    values=record['values']
                    for f in spec['fields']:
                        if f.get('required'):require(values.get(f['key']) not in (None,''),name+' row '+str(row)+': missing '+f['label'])
                    keys={'corporate_card_expense_types':['lookup_code','set_code'],'translations':['lookup_code','set_code','language'],'type_translations':['language'],'lookup_type_details':[]}[spec['key']]
                    identity=tuple(values[k] for k in keys)
                    require(identity not in seen,name+' row '+str(row)+': duplicate identity')
                    seen.add(identity);record['row']=row;records.append(record)
                if 'max_rows' in spec:require(len(records)<=spec['max_rows'],name+': too many populated rows')
                result['sections'][spec['key']]=records
    except (zipfile.BadZipFile,ET.ParseError,KeyError,IndexError) as exc:
        raise IntakeError('Invalid or unsupported workbook structure: '+str(exc)) from exc
    return result

def column(number):
    out=''
    while number:number,rem=divmod(number-1,26);out=chr(65+rem)+out
    return out

def column_number(value):
    number=0
    for letter in value:number=number*26+ord(letter)-64
    return number

def preflight(intake,evidence,environment,max_age_minutes=60,now=None):
    """Evidence must come from the active routed lookup workflow, not workbook cells.

    Complete set-aware population is mandatory: generic code GET alone is insufficient.
    This function never turns an unavailable result into absence or approves a load.
    """
    require(isinstance(evidence,dict),'Lookup evidence must be an object')
    require(evidence.get('task_code')==TASK and evidence.get('environment')==environment,'Lookup task/environment mismatch')
    require(isinstance(max_age_minutes,int) and 0<max_age_minutes<=60,'Evidence age limit must be 1-60 minutes')
    try:captured=datetime.fromisoformat(evidence['captured_at'].replace('Z','+00:00'))
    except (KeyError,ValueError,AttributeError) as exc:raise IntakeError('Missing or invalid lookup capture timestamp') from exc
    require(captured.tzinfo is not None,'Lookup timestamp requires timezone')
    now=now or datetime.now(timezone.utc)
    require(0<=(now-captured).total_seconds()<=max_age_minutes*60,'Stale or future lookup evidence; refresh through routed lookup workflow')
    checks=evidence.get('checks',{})
    require(isinstance(checks,dict),'Malformed lookup checks')
    for key in ('type','sets','codes'):
        check=checks.get(key,{})
        require(isinstance(check,dict) and isinstance(check.get('rows'),list),key+': malformed lookup result')
        require(check.get('status')=='succeeded',key+': lookup unavailable or failed; no absence inference')
        require(check.get('complete') is True and check.get('has_more') is False,key+': incomplete pagination')
        require(bool(check.get('source_ref')),key+': missing evidence source reference')
    types=checks['type'].get('rows',[])
    require(len(types)==1 and types[0].get('LookupType')==TYPE,'Fixed type missing or ambiguous')
    parent=types[0]
    require(isinstance(parent.get('ViewApplicationId'),(str,int)) and parent.get('ViewApplicationId')!='' and not isinstance(parent.get('ViewApplicationId'),bool),'Missing target view identity')
    require(parent.get('ModuleId') not in (None,''),'Missing target module context')
    require(parent.get('CustomizationLevel') in ('S','E','U'),'Unverified configuration context')
    require(checks['codes'].get('set_aware') is True,'Code evidence lacks set identity; generic REST alone is insufficient')
    code_rows=checks['codes'].get('rows',[]);sets=checks['sets'].get('rows',[])
    require(all(isinstance(x,dict) for x in code_rows+sets),'Malformed lookup rows')
    code_index={};meanings={}
    for row in code_rows:
        require(row.get('LookupType')==TYPE and str(row.get('ViewApplicationId'))==str(parent['ViewApplicationId']),'Code population crosses lookup context')
        require(all(isinstance(row.get(k),str) and row[k]!='' for k in ('LookupCode','SetCode','Meaning')),'Incomplete contextual code row')
        key=(row['LookupCode'],row['SetCode'])
        require(key not in code_index,'Ambiguous contextual code match')
        code_index[key]=row
        meanings.setdefault((row['SetCode'],row['Meaning']),set()).add(key)
    operations=[];requirements=[]
    for record in intake['sections'].get('corporate_card_expense_types',[]):
        values=record['values'];key=(values['lookup_code'],values['set_code'])
        matches=[s for s in sets if s.get('SetCode')==key[1]]
        require(len(matches)==1,'Reference set missing or ambiguous: '+key[1])
        selected=matches[0]
        require(isinstance(selected.get('SetId'),(str,int)) and selected.get('SetId')!='' and not isinstance(selected['SetId'],bool),'Missing SetId')
        require(selected.get('view_compatible') is True,'Selected set/view compatibility is unresolved')
        prior=code_index.get(key)
        action='update' if prior else 'create'
        if action=='create':require(values.get('meaning') not in (None,''),'New code requires Meaning: '+key[0])
        merged=dict(prior or {})
        changes={}
        spec=next(s for s in read_json(ROOT/'references/intake-fields.json')['sections'] if s['key']=='corporate_card_expense_types')
        for field in spec['fields']:
            if field['key'] in values:changes[field['package_field']]=values[field['key']]
        merged.update(changes)
        if not prior and 'EnabledFlag' not in merged:merged['EnabledFlag']='Y';changes['EnabledFlag']='Y'
        for field,limit in [('Meaning',80),('Description',240),('Tag',150)]:
            require(isinstance(merged.get(field,''),str) and len(merged.get(field,''))<=limit,'Invalid resulting '+field)
        require(merged.get('Meaning') not in (None,''),'Missing resulting Meaning')
        require(merged.get('EnabledFlag') in ('Y','N'),'Invalid resulting EnabledFlag')
        start,end=merged.get('StartDateActive',''),merged.get('EndDateActive','')
        for value in (start,end):
            if value:
                try:require(bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}',value)),'Retained date must be qualified ISO date');date.fromisoformat(value)
                except (ValueError,TypeError) as exc:raise IntakeError('Invalid retained date') from exc
        require(not(start and end) or start<=end,'Resulting start date exceeds end date')
        if prior:meanings[(key[1],prior['Meaning'])].discard(key)
        meanings.setdefault((key[1],merged['Meaning']),set()).add(key)
        fields={k:v for k,v in changes.items() if k not in ('LookupCode','SetCode')}
        operations.append(dict(id='card-row-'+str(record['row']),action=action,entity='FUN_APP_GENERIC_LOOKUP',
            targetKey=dict(LookupType=TYPE,LookupCode=key[0],ViewApplicationId=str(parent['ViewApplicationId']),SetCode=key[1]),
            values=fields,provenance=record['provenance']))
    require(all(len(group)<=1 for group in meanings.values()),'Duplicate resulting contextual Meaning')
    for record in intake['sections'].get('lookup_type_details',[]):
        operations.append(dict(id='lookup-type-labels',action='update',entity='ORA_FINANCIALS_GENERIC_LOOKUP_TYPE',
            targetKey=dict(LookupType=TYPE,ViewApplicationId=str(parent['ViewApplicationId'])),
            values={k.title():v for k,v in record['values'].items()},provenance=record['provenance']))
    translations=intake['sections'].get('translations',[])+intake['sections'].get('type_translations',[])
    if translations:
        check=checks.get('languages',{})
        require(check.get('status')=='succeeded' and check.get('complete') is True and check.get('has_more') is False and bool(check.get('source_ref')),'Language lookup unavailable/incomplete')
        for record in translations:
            for field in ('language','source_language'):
                if record['values'].get(field):
                    matches=[x for x in check.get('rows',[]) if x.get('LanguageCode')==record['values'][field] and x.get('available') is True]
                    require(len(matches)==1,'Language missing, unavailable or ambiguous')
        requirements.append(dict(code='TRANSLATION_QUALIFICATION',message='TBD: exact FSM propagation/round trip and parent translation identity must be qualified; translation rows retained but not emitted as operations.'))
    return dict(schema_version='card-types-preflight-v1',task_code=TASK,environment=environment,
        status='blocked' if requirements else 'validated_design',operations=operations,blockers=requirements,
        evidence_sha256=hashlib.sha256(json.dumps(evidence,sort_keys=True).encode()).hexdigest(),
        source_sha256=intake['source_sha256'],lookup_checks=['type','sets','codes']+(['languages'] if translations else []),
        candidate_ready=False,next_gate='Generated adapter normalization/build and active Data Loader preview/approval; no load is approved by this result')

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('workbook',type=Path)
    parser.add_argument('--lookup-evidence',type=Path)
    parser.add_argument('--environment')
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    try:
        result=parse_workbook(args.workbook)
        if args.lookup_evidence:
            require(bool(args.environment),'--environment is required for preflight')
            result=preflight(result,read_json(args.lookup_evidence),args.environment)
        require(args.output.resolve()!=args.workbook.resolve(),'Output cannot overwrite workbook')
        require(not args.output.exists(),'Output already exists; use a new durable artifact path')
        args.output.parent.mkdir(parents=True,exist_ok=True)
        with args.output.open('x', encoding='utf-8') as stream:
            stream.write(json.dumps(result,indent=2)+'\n')
        print(json.dumps({'status':result.get('status','parsed'),'output':str(args.output)}))
        return 2 if result.get('blockers') else 0
    except (IntakeError,OSError,ValueError) as exc:
        print(json.dumps({'status':'blocked','failure_class':'input validation','message':str(exc)}));return 2

if __name__=='__main__':raise SystemExit(main())
