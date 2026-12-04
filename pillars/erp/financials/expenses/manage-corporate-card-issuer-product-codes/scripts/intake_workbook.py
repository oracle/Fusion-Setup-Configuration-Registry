"""Parse literal XLSX intake and preflight current product-code references offline."""
import sys as _artifact_sys
from pathlib import Path as _ArtifactPath
_artifact_sys.path.insert(0, str(_ArtifactPath(__file__).resolve().parent))
from issuer_artifact_publication import publish_json
import argparse
import datetime as dt
import hashlib
import json
import math
import posixpath
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as E

TASK='EXM_MANAGE_DETAIL_TRANSACTION_CODES'
ANCHOR='EXM_MC_PRODUCT_CODE'
NS={'s':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
REL='{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id'
FIELDS=[('Lookup Type','lookup_type',30),('Lookup Code','lookup_code',30),('Reference Data Set Code','set_code',30),('Meaning','meaning',80),('Description','description',240),('Enabled?','enabled',None),('Start Date','start_date',None),('End Date','end_date',None),('Display Sequence','display_sequence',None),('Tag','tag',150)]
TYPE_FIELDS=[FIELDS[0],FIELDS[3],FIELDS[4]]
SHEETS={'Product Codes':('rows',FIELDS)}
MAP={'meaning':'Meaning','description':'Description','enabled':'EnabledFlag','start_date':'StartDateActive','end_date':'EndDateActive','display_sequence':'DisplaySequence','tag':'Tag'}
OTHER_TASK_TYPES={'EXM_MERCHANT_CATEGORY_CODE','EXM_MIS_INDUSTRY_CODE','SIC_CODE','MIS_INDUSTRY_CODE','MERCHANT_CATEGORY_CODE','EXM_SIC_CODE'}

def present(value):return value is not None and value!=''
def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def xml(raw):
 if b'<!DOCTYPE' in raw.upper() or b'<!ENTITY' in raw.upper():raise ValueError('XML entities and DTDs are unsupported.')
 return E.fromstring(raw)
def label(value):return str(value).strip().rstrip('*†').strip().casefold()
def date(value):
 if not isinstance(value,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',value):raise ValueError('Use YYYY-MM-DD.')
 return dt.date.fromisoformat(value).isoformat()

def parse(path):
 path=Path(path);model={'task_code':TASK,'rows':[],'type_rows':[],'source_issues':[],'workbook_sha256':digest(path)}
 def issue(sheet,cell,message):model['source_issues'].append({'sheet':sheet,'cell':cell,'message':message})
 with zipfile.ZipFile(path) as z:
  names=z.namelist()
  if len(names)!=len(set(names)) or len(names)>250 or sum(i.file_size for i in z.infolist())>25_000_000:raise ValueError('Unsafe or oversized workbook archive.')
  if any(n.startswith('/') or '\\' in n or '..' in n.split('/') for n in names):raise ValueError('Unsafe workbook member path.')
  if any('vbaproject' in n.lower() or n.startswith('xl/externalLinks/') or n.startswith('xl/embeddings/') for n in names):raise ValueError('Macros, embedded objects and external links are unsupported.')
  for n in names:
   if n.endswith('.rels') and any(x.get('TargetMode')=='External' for x in xml(z.read(n))):raise ValueError('External workbook relationships are unsupported.')
  strings=[]
  if 'xl/sharedStrings.xml' in names:strings=[''.join(n.itertext()) for n in xml(z.read('xl/sharedStrings.xml')).findall('s:si',NS)]
  book=xml(z.read('xl/workbook.xml'));sheets=book.findall('s:sheets/s:sheet',NS)
  if len({s.get('name') for s in sheets})!=len(sheets):raise ValueError('Duplicate workbook sheets.')
  if set(s.get('name') for s in sheets)!=set(SHEETS):raise ValueError('Use only the Product Codes sheet. Lookup Types input is unsupported; regenerate the code-only workbook.')
  targets={x.get('Id'):x.get('Target') for x in xml(z.read('xl/_rels/workbook.xml.rels'))}
  prop=book.find('s:workbookPr',NS);epoch1904=prop is not None and prop.get('date1904') in {'1','true'}
  for sheet in sheets:
   name=sheet.get('name');array,fields=SHEETS[name];target=targets[sheet.get(REL)]
   member=target.lstrip('/') if target.startswith('/') else posixpath.normpath('xl/'+target)
   if not member.startswith('xl/worksheets/') or '..' in target.split('/'):raise ValueError('Unsafe worksheet target.')
   cells={};kinds={}
   for c in xml(z.read(member)).findall('.//s:sheetData/s:row/s:c',NS):
    a=c.get('r','');m=re.fullmatch(r'([A-Z]+)([1-9]\d*)',a)
    if not m:raise ValueError('Invalid cell address.')
    if a in cells:raise ValueError('Duplicate cell address.')
    if c.find('s:f',NS) is not None or c.get('t')=='e':issue(name,a,'Replace formulas and errors with literal values.')
    t=c.get('t');v=c.findtext('s:v','',NS)
    if t=='inlineStr':v=''.join(c.find('s:is',NS).itertext())
    elif t=='s':v=strings[int(v)]
    elif t=='b':v=bool(int(v))
    elif v and t not in {'str','d','e'}:
     try:v=float(v) if any(k in v.lower() for k in ['.','e']) else int(v)
     except ValueError:issue(name,a,'Invalid numeric cell.')
    cells[a]=v;kinds[a]=t
   expected={label(f[0]):f[1] for f in fields};headers={}
   for a,v in cells.items():
    col=re.match('[A-Z]+',a)[0]
    if a.endswith('4') and re.fullmatch('[A-Z]+4',a) and col not in {'X','Y'} and present(v):
     key=expected.get(label(v))
     if key is None or key in headers.values():issue(name,a,'Unknown or duplicate input header.')
     else:headers[col]=key
   if set(headers.values())!=set(expected.values()):issue(name,'4','Missing or changed input headers.')
   records={}
   for a,v in cells.items():
    col=re.match('[A-Z]+',a)[0];row=int(re.search(r'\d+$',a)[0])
    if row<5 or col in {'X','Y'} or not present(v):continue
    if col not in headers:issue(name,a,'Populated cell outside the input table.');continue
    key=headers[col]
    if key in {'start_date','end_date'}:
     if kinds[a]=='d':
      if not isinstance(v,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}(?:T00:00:00(?:\.0+)?Z?)?',v):issue(name,a,'Use a date without a time or timezone.')
      else:v=v[:10]
     elif isinstance(v,(int,float)) and not isinstance(v,bool):
      if not math.isfinite(v) or v!=int(v) or (not epoch1904 and v==60):issue(name,a,'Invalid Excel calendar date or time component.')
      else:
       try:v=((dt.date(1904,1,1) if epoch1904 else dt.date(1899,12,31) if v<60 else dt.date(1899,12,30))+dt.timedelta(days=int(v))).isoformat()
       except (ValueError,OverflowError):issue(name,a,'Invalid Excel date.')
    records.setdefault(row,{'_sheet':name,'_row':row})[key]=v
   model[array]=[records[i] for i in sorted(records)]
 return validate(model)

def validate(model):
 issues=list(model.get('source_issues',[]))
 if model.get('task_code')!=TASK:issues.append({'message':'Task identity mismatch.'})
 if 'type_rows' in model and (not isinstance(model['type_rows'],list) or model['type_rows']):issues.append({'field':'type_rows','message':'Lookup-type creation and label edits are unsupported. Use existing lookup types only; no direct PATCH stage is available.'})
 model=dict(model,type_rows=[] if 'type_rows' not in model else model['type_rows'])
 if not isinstance(model['type_rows'],list):model['type_rows']=[]
 for array,fields,required in [('rows',FIELDS,{'lookup_type','lookup_code','set_code'}),('type_rows',TYPE_FIELDS,{'lookup_type'})]:
  rows=model.get(array)
  if not isinstance(rows,list):raise ValueError(array+' must be an array.')
  seen=set();allowed={f[1] for f in fields}
  for i,r in enumerate(rows):
   if not isinstance(r,dict):raise ValueError('Each input row must be an object.')
   where={'sheet':r.get('_sheet',array),'row':r.get('_row',i+5)}
   def err(field,msg):issues.append(dict(where,field=field,message=msg))
   for key in set(r)-allowed-{'_sheet','_row'}:err(key,'Unknown field; requested values cannot be silently discarded.')
   for _,key,maximum in fields:
    v=r.get(key)
    if not present(v):
     if key in required:err(key,'Required identity is missing.')
     continue
    if v=='Clear':err(key,'Explicit clearing has no supported workbook contract.')
    if key=='display_sequence':
     if isinstance(v,bool) or not re.fullmatch(r'-?\d+',str(v)) or abs(int(v))>=10**18:err(key,'Enter a whole number within 18 digits.')
    elif not isinstance(v,str):err(key,'Enter literal text; preserve leading zeros in identifiers.')
    elif v!=v.strip():err(key,'Remove surrounding whitespace explicitly.')
    if maximum and len(str(v))>maximum:err(key,'Maximum length is '+str(maximum)+'.')
    if key in {'start_date','end_date'}:
     try:date(v)
     except (ValueError,TypeError):err(key,'Use a real YYYY-MM-DD date.')
    if key=='enabled' and v not in {'Yes','No'}:err(key,'Select Yes or No.')
   t=r.get('lookup_type')
   if isinstance(t,str) and t!=t.upper():err('lookup_type','Lookup type must be uppercase.')
   if t in OTHER_TASK_TYPES:err('lookup_type','This lookup belongs to a different setup task.')
   identity=tuple(str(r.get(k,'')) for k in (['lookup_type','lookup_code','set_code'] if array=='rows' else ['lookup_type']))
   if identity in seen:err('lookup_code' if array=='rows' else 'lookup_type','Duplicate workbook identity.')
   seen.add(identity)
 result=dict(model,issues=issues)
 result['status']='invalid' if issues else 'pending_destination_checks' if model.get('rows') or model.get('type_rows') else 'needs_input'
 return result

def check_snapshot(s,environment,now=None):
 if s.get('task_code')!=TASK or s.get('environment')!=environment or s.get('complete') is not True:raise ValueError('Reference task/environment/completeness mismatch.')
 stamp=dt.datetime.fromisoformat(s.get('captured_at','').replace('Z','+00:00'))
 if stamp.tzinfo is None:raise ValueError('Reference capture requires timezone.')
 age=((now or dt.datetime.now(dt.timezone.utc))-stamp).total_seconds()
 if not -60<=age<=3600:raise ValueError('Refresh references; snapshot is stale or future-dated.')
 if not all(s.get(k) is True for k in ['types_complete','sets_complete']):raise ValueError('Incomplete reference collections.')
 if not isinstance(s.get('types'),list) or not isinstance(s.get('sets'),list) or not isinstance(s.get('codes'),list):raise ValueError('Malformed references.')
 for key in ['types','sets']:
  names=[(str(x.get('LookupType')),str(x.get('ViewApplicationId'))) if key=='types' else str(x.get('SetCode')) for x in s[key]]
  if len(names)!=len(set(names)):raise ValueError('Duplicate reference identities.')
 anchors=[x for x in s['types'] if x.get('LookupType')==ANCHOR]
 if len(anchors)!=1 or str(anchors[0].get('ViewApplicationId'))!='0' or not anchors[0].get('ModuleId'):raise ValueError('Task anchor scope is unavailable or changed; review the contract.')
 if any(x.get('ModuleId')!=anchors[0]['ModuleId'] for x in s['types']):raise ValueError('Foreign module in reference choices.')
 return anchors[0]

def preflight(model,s,environment,now=None):
 model=validate(model);issues=list(model['issues']);resolved=[];parents=[]
 if model['status']!='pending_destination_checks':return {'status':'blocked','issues':issues or [{'message':'Enter at least one requested row.'}],'resolved_rows':[],'resolved_type_rows':[]}
 try:anchor=check_snapshot(s,environment,now)
 except (ValueError,TypeError,KeyError) as e:return {'status':'blocked','issues':[{'message':str(e)}],'resolved_rows':[],'resolved_type_rows':[]}
 def err(r,field,message):issues.append({'sheet':r.get('_sheet'),'row':r.get('_row'),'field':field,'message':message})
 requested={r['lookup_type'] for r in model['rows']}
 for t in requested-set(s.get('authorized_types',[])):issues.append({'field':'lookup_type','message':'Confirm product-code scope and refresh the requested type: '+t})
 by_type={}
 for t in requested:
  matches=[x for x in s['types'] if x['LookupType']==t]
  if len(matches)>1:issues.append({'field':'lookup_type','message':'Ambiguous lookup view: '+t})
  elif matches:
   if str(matches[0]['ViewApplicationId'])!='0':issues.append({'field':'lookup_type','message':'This workbook requires the reviewed standard product-code view: '+t})
   by_type[t]=matches[0]
 sets={x['SetCode']:x for x in s['sets']}
 code_map={};known=set()
 for x in s['codes']:
  key=(x.get('LookupType'),str(x.get('ViewApplicationId')),x.get('LookupCode'),str(x.get('SetId')))
  if key in known:issues.append({'message':'Duplicate live code identity.'})
  known.add(key);code_map[key]=x
 final=dict(code_map)
 for r in model['rows']:
  t=r['lookup_type'];parent=by_type.get(t);ref=sets.get(r['set_code'])
  if parent is None:err(r,'lookup_type','Select an existing, unambiguous product-code lookup type. This workflow cannot create lookup types.');continue
  if ref is None:err(r,'set_code','Reference set does not exist.');continue
  if str(ref.get('SetId'))!='0':err(r,'set_code','The standard product-code view requires the environment set with SetId zero.');continue
  scope=(t,str(parent['ViewApplicationId']))
  if not any((x.get('lookup_type'),str(x.get('view_application_id')))==scope and x.get('complete') is True for x in s.get('code_scopes',[])):err(r,'lookup_type','Complete current code population is required.');continue
  key=(t,scope[1],r['lookup_code'],str(ref['SetId']));old=code_map.get(key)
  level=parent.get('CustomizationLevel')
  if level not in {'U','E','S'}:err(r,'lookup_type','Unknown configuration level.');continue
  if old is None and level=='S':err(r,'lookup_type','System lookup codes cannot be created by this workbook.');continue
  changes={MAP[k]:('Y' if v=='Yes' else 'N') if k=='enabled' else str(v) for k,v in r.items() if k in MAP and present(v)}
  changes={k:v for k,v in changes.items() if old is None or str(old.get(k) or '')!=v}
  if old is None:
   if not changes.get('Meaning'):err(r,'meaning','A new code requires Meaning.')
   changes.setdefault('EnabledFlag','Y');changes['ChangeSinceLastRefresh']='N'
  if old and (level=='S' or (level=='E' and old.get('CreatedBy')=='SEED_DATA_FROM_APPLICATION')) and set(changes)&{'EnabledFlag','StartDateActive','EndDateActive','Tag'}:err(r,'enabled','Configuration/seed ownership forbids the requested enabled, date or tag change.')
  resulting=dict(old or {},**changes)
  try:
   start=resulting.get('StartDateActive');end=resulting.get('EndDateActive')
   if start:date(start)
   if end:date(end)
   if start and end and start>end:err(r,'end_date','Resulting end date precedes retained or requested start date.')
  except (ValueError,TypeError):err(r,'start_date','Retained or requested date is invalid.')
  final[key]=dict(resulting,LookupType=t,ViewApplicationId=scope[1],LookupCode=r['lookup_code'],SetId=str(ref['SetId']))
  resolved.append({'operation':'update' if old else 'create','identity':{'LookupType':t,'ViewApplicationId':scope[1],'LookupCode':r['lookup_code'],'SetCode':r['set_code']},'changes':changes,'old':old})
 meanings={}
 for key,row in final.items():
  meaning=row.get('Meaning')
  if not meaning:continue
  identity=(key[0],key[1],key[3],meaning)
  if identity in meanings:issues.append({'field':'meaning','message':'Duplicate resulting meaning within type/view/set: '+meaning})
  meanings[identity]=key
 return {'status':'blocked' if issues else 'ready_for_design_review','issues':issues,'resolved_rows':resolved,'resolved_type_rows':parents}

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('workbook',type=Path);p.add_argument('--output',type=Path,required=True);p.add_argument('--snapshot',type=Path);p.add_argument('--environment');a=p.parse_args()
 result=parse(a.workbook)
 if a.snapshot:
  if not a.environment:p.error('--environment is required with --snapshot')
  result['preflight']=preflight(result,json.loads(a.snapshot.read_text()),a.environment)
 if a.output.exists():p.error('Refusing to overwrite output.')
 publish_json(a.output, result)
 print(json.dumps({'status':result['status'],'issues':len(result['issues']),'output':str(a.output)}))
 return 2 if result['status']=='invalid' or result.get('preflight',{}).get('status')=='blocked' else 0
if __name__=='__main__':raise SystemExit(main())
