"""Build and independently check an offline FSM candidate after lookup preflight."""
import sys as _artifact_sys
from pathlib import Path as _ArtifactPath
_artifact_sys.path.insert(0, str(_ArtifactPath(__file__).resolve().parent))
from issuer_artifact_publication import publish_files, publish_json
import argparse
import csv
import io
import json
import zipfile
from pathlib import Path
from intake_workbook import TASK,preflight,digest,date,xml
import fsm_task_adapter as runtime

TYPE='ORA_FINANCIALS_GENERIC_LOOKUP_TYPE'
CODE='FUN_APP_GENERIC_LOOKUP'
TYPE_TL=TYPE+'_TRANSLATION'
CODE_TL=CODE+'_TRANSLATION'
KEYS={TYPE:('LookupType','ViewApplicationId'),CODE:('LookupType','ViewApplicationId','LookupCode','SetCode')}
AUDIT={'CreatedBy','CreationDate','LastUpdateDate','LastUpdateLogin','LastUpdatedBy'}

def key(row,fields):return tuple(str(row.get(f,'')) for f in fields)
def import_date(value):
 if value=='':return ''
 if not isinstance(value,str):raise ValueError('Retained date must be text.')
 return date(value.replace('/','-'))
def clean(row):
 row=dict(row)
 for f in AUDIT|{'UpdateStartDate'}:
  if f in row:row[f]=''
 for f in ['StartDateActive','EndDateActive']:
  if f in row:row[f]=import_date(row[f])
 return row

def translation_rows(entity,identity,old,changes,baseline,snapshot):
 member=entity+'_TRANSLATION';fields=KEYS[entity]
 rows=[dict(r) for r in baseline.rows[member] if tuple(r.get(entity+'.'+k,'') for k in fields)==key(identity,fields)]
 text={k:v for k,v in changes.items() if k in {'Meaning','Description'}}
 if text:
  lang=snapshot.get('source_language')
  roots=[r for r in rows if r.get('Language')==lang and r.get('SourceLang')==lang]
  if not lang or len(roots)!=1 or any(str(roots[0].get(f) or '')!=str(old.get(f) or '') for f in ['Meaning','Description']):raise ValueError('Text update requires an explicitly selected source language and one matching exported source-language row. Refresh or resolve language ownership; do not overwrite independent translations.')
  for r in rows:
   if r.get('SourceLang')==lang:r.update(text)
 if old is not None and not rows:raise ValueError('Existing row lacks its owned translation preservation baseline.')
 return [clean(r) for r in rows]

def sources(template_path,baseline_path,snapshot,environment):
 contract=runtime._load_contract(runtime._default_contract_path());template=runtime._read_package(Path(template_path),contract);baseline=runtime._read_package(Path(baseline_path),contract)
 runtime._validate_source_pair(contract,template,baseline)
 for package in [template,baseline]:validate_metadata(package,contract)
 if any(p.metadata.get('ProcessEnv')!=environment for p in [template,baseline]):raise ValueError('Export environment mismatch.')
 for name,p in [('template',template_path),('baseline',baseline_path)]:
  if snapshot.get(name+'_sha256')!=digest(p):raise ValueError('Reference evidence is not bound to the exact '+name+' export.')
 refs=snapshot.get('source_refs')
 if not isinstance(refs,list) or not refs:raise ValueError('Reference read evidence is missing.')
 for r in refs:
  if r.get('method')!='GET' or not Path(r.get('path','')).is_file() or digest(r['path'])!=r.get('sha256'):raise ValueError('Captured reference evidence changed or is unavailable.')
 return contract,template,baseline

def validate_metadata(package,contract):
 root=xml(package.member_bytes[contract['package']['metadataMember']])
 if root.findtext('.//ObjectType')!='TASK':raise ValueError('Package must identify a TASK export.')
 scopes=[(r.findtext('ScopeValueBoAttributeId'),r.findtext('ScopeValueBoAttributeValue')) for r in root.findall('.//MigrationProcessScopeValueCSVMetadataVORow')]
 if len(scopes)!=3 or set(scopes)!={('moduleKey','EXM'),('moduleType','APPLICATION'),('mode','search')}:raise ValueError('Package scope differs from the exact Expenses product-code task.')
 for entity in contract['package']['entities']:
  actual=package.object_contracts[entity['name']]['types'];expected={f:entity['types'].get(f,'') for f in entity['headers'] if '.' not in f}
  if actual!=expected:raise ValueError('Incomplete or changed metadata attribute/type contract: '+entity['name'])

def baseline_row(entity,identity,baseline):
 matches=[r for r in baseline.rows[entity] if key(r,KEYS[entity])==key(identity,KEYS[entity])]
 if len(matches)>1:raise ValueError('Duplicate baseline identity.')
 return matches[0] if matches else None

def build(model,snapshot,template_path,baseline_path,environment):
 checks=preflight(model,snapshot,environment)
 if checks['status']!='ready_for_design_review':raise ValueError('Lookup/input preflight blocked: '+json.dumps(checks['issues']))
 contract,template,baseline=sources(template_path,baseline_path,snapshot,environment)
 rows={e['name']:[] for e in contract['package']['entities']}
 headers={e['name']:e['headers'] for e in contract['package']['entities']}
 anchor=next(t for t in snapshot['types'] if t['LookupType']=='EXM_MC_PRODUCT_CODE')
 for entity,items in [(CODE,checks['resolved_rows'])]:
  for item in items:
   identity,changes=item['identity'],dict(item['changes'])
   if not changes:continue
   old=baseline_row(entity,identity,baseline)
   if item['operation']=='update':
    if old is None:raise ValueError('Existing '+entity+' row is absent from the modified-data export. Do not reconstruct it or treat it as new.')
    live=item['old']
    fields=['Meaning','Description','EnabledFlag','StartDateActive','EndDateActive','DisplaySequence','Tag']
    for f in fields:
     before=old.get(f) or '';current=str(live.get(f) or '')
     if f in {'StartDateActive','EndDateActive'}:before=import_date(before)
     if str(before)!=current:raise ValueError('Reference read and baseline differ; refresh both before building: '+f)
    row=dict(old)
   else:
    if old is not None:raise ValueError('Snapshot and export disagree about record existence.')
    row={f:'' for f in headers[entity]}
    row.update(ModuleKey='EXM',ModuleType='APPLICATION',ChangeSinceLastRefresh='N')
   row.update(identity);row.update(changes);rows[entity].append(clean(row))
   if old is not None:rows[entity+'_TRANSLATION']+=translation_rows(entity,identity,old,changes,baseline,snapshot)
 if not rows[TYPE] and not rows[CODE]:raise ValueError('No changes remain; do not create an empty import.')
 for entity,records in rows.items():
  fields=KEYS.get(entity)
  if fields is None:
   parent=entity.removesuffix('_TRANSLATION');fields=tuple(parent+'.'+f for f in KEYS[parent])+('Language',)
  records.sort(key=lambda r:key(r,fields))
 out=io.BytesIO()
 with zipfile.ZipFile(out,'w') as z:
  for e in contract['package']['entities']:
   stream=io.StringIO(newline='');writer=csv.writer(stream,quoting=csv.QUOTE_ALL,lineterminator='\n');writer.writerow(e['headers'])
   writer.writerows([[r.get(f,'') for f in e['headers']] for r in rows[e['name']]])
   z.writestr(template.member_infos[e['member']],stream.getvalue().encode('utf-8'))
  name=contract['package']['metadataMember'];z.writestr(baseline.member_infos[name],baseline.member_bytes[name])
 return out.getvalue(),checks

def verify(model,snapshot,template_path,baseline_path,candidate_path,environment):
 """Check requested effects and preservation against parsed candidate rows, not ZIP bytes."""
 checks=preflight(model,snapshot,environment)
 if checks['status']!='ready_for_design_review':raise ValueError('Current preflight is blocked.')
 contract,template,baseline=sources(template_path,baseline_path,snapshot,environment)
 candidate=runtime._read_package(Path(candidate_path),contract);name=contract['package']['metadataMember']
 validate_metadata(candidate,contract)
 if candidate.member_bytes[name]!=baseline.member_bytes[name]:raise ValueError('Candidate metadata differs from the current export.')
 expected_counts={e['name']:0 for e in contract['package']['entities']}
 anchor=next(t for t in snapshot['types'] if t['LookupType']=='EXM_MC_PRODUCT_CODE')
 if candidate.rows[TYPE] or candidate.rows[TYPE_TL]:raise ValueError('Lookup-type CSV members must remain header-only. Parent mutations are unsupported.')
 for entity,items in [(CODE,checks['resolved_rows'])]:
  for item in items:
   changes=item['changes'];identity=item['identity']
   if not changes:continue
   expected_counts[entity]+=1
   matches=[r for r in candidate.rows[entity] if key(r,KEYS[entity])==key(identity,KEYS[entity])]
   if len(matches)!=1:raise ValueError('Candidate target is missing or duplicated.')
   row=matches[0];old=baseline_row(entity,identity,baseline)
   for f,v in changes.items():
    if row.get(f)!=str(v):raise ValueError('Requested value is missing or changed: '+f)
   for f,v in row.items():
    if f in AUDIT|{'UpdateStartDate'}:
     if v:raise ValueError('Candidate contains caller-supplied audit/transient context.')
    elif old is not None and f not in changes:
     expected=import_date(old.get(f,'')) if f in {'StartDateActive','EndDateActive'} else old.get(f,'')
     if v!=expected:raise ValueError('Unrequested field changed: '+f)
   if old is None:
    permitted=set(identity)|set(changes)|{'ModuleKey','ModuleType','ChangeSinceLastRefresh'}
    defaults={'ModuleKey':'EXM','ModuleType':'APPLICATION','ChangeSinceLastRefresh':'N'}
    if any(row.get(f)!=v for f,v in defaults.items()):raise ValueError('Create context/default mismatch.')
    if any(v and f not in permitted for f,v in row.items()):raise ValueError('Unexpected create field.')
   member=entity+'_TRANSLATION';prefix=entity+'.';fields=KEYS[entity]
   actual_tl=[r for r in candidate.rows[member] if tuple(r.get(prefix+k,'') for k in fields)==key(identity,fields)]
   original_tl=[r for r in baseline.rows[member] if tuple(r.get(prefix+k,'') for k in fields)==key(identity,fields)] if old else []
   expected_counts[member]+=len(original_tl)
   if len(actual_tl)!=len(original_tl):raise ValueError('Owned translation population changed.')
   for original in original_tl:
    matches=[r for r in actual_tl if r.get('Language')==original.get('Language')]
    if len(matches)!=1:raise ValueError('Translation language identity missing or duplicated.')
    for f,v in matches[0].items():
     expected='' if f in AUDIT else str(changes[f]) if f in {'Meaning','Description'} and f in changes and original.get('SourceLang')==snapshot.get('source_language') else original.get(f,'')
     if v!=expected:raise ValueError('Unrequested or incorrectly scoped translation change: '+f)
 if any(len(candidate.rows[e])!=n for e,n in expected_counts.items()):raise ValueError('Candidate includes unrelated or missing rows.')
 return {'status':'PASS','task_code':TASK,'row_counts':expected_counts,'not_imported':True,'translation_creation_verification':'Fresh export and installed-language evidence required after any eventual create.'}

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--input',type=Path,required=True);p.add_argument('--snapshot',type=Path,required=True);p.add_argument('--template',type=Path,required=True);p.add_argument('--baseline',type=Path,required=True);p.add_argument('--environment',required=True);p.add_argument('--project-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);p.add_argument('--verify',type=Path);p.add_argument('--dry-run',action='store_true');a=p.parse_args()
 model=json.loads(a.input.read_text());snapshot=json.loads(a.snapshot.read_text())
 if not a.output.resolve().is_relative_to(a.project_root.resolve()) or a.output.resolve().is_relative_to((a.project_root/'state').resolve()):p.error('Output must be a safe project artifact path, outside state.')
 if a.verify:result=verify(model,snapshot,a.template,a.baseline,a.verify,a.environment)
 else:
  if a.output.exists():p.error('Refusing to overwrite a candidate.')
  data,checks=build(model,snapshot,a.template,a.baseline,a.environment)
  if not a.dry_run:
   publish_files({a.output: data})
   result=verify(model,snapshot,a.template,a.baseline,a.output,a.environment)
  else:result={'status':'dry_run_passed','bytes':len(data),'code_rows':len(checks['resolved_rows']),'type_rows':len(checks['resolved_type_rows'])}
 result['execution_authorized']=False;print(json.dumps(result))
if __name__=='__main__':main()
