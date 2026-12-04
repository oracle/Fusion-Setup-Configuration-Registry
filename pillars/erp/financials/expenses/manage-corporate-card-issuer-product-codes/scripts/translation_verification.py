"""Source-bound anticipated rows; never inserts translations into an import."""
import json
import re
from pathlib import Path
from intake_workbook import TASK,check_snapshot,digest,preflight
from refresh_references import LANGUAGES
from build_import_candidate import CODE,CODE_TL,KEYS,key
import fsm_task_adapter as runtime

POLICY=Path(__file__).resolve().parents[1]/'references/generated-translations.json'

def installed_languages(snapshot,environment):
 check_snapshot(snapshot,environment)
 proof=snapshot.get('translation_verification',{})
 if proof.get('schema_version')!='product-code-translation-evidence-v1' or proof.get('task_code')!=TASK or proof.get('environment')!=environment or proof.get('complete') is not True or proof.get('captured_at')!=snapshot.get('captured_at') or proof.get('policy_sha256')!=digest(POLICY):raise ValueError('Missing, stale or changed translation-policy evidence.')
 languages=proof.get('installed_languages');refs=proof.get('source_refs')
 if not isinstance(languages,list) or not languages or any(not isinstance(code,str) or not re.fullmatch(r'[A-Z][A-Z0-9]{0,3}',code) for code in languages) or languages!=sorted(set(languages)) or not isinstance(refs,list) or not refs:raise ValueError('Incomplete installed-language proof.')
 actual=[];offset=0
 for index,ref in enumerate(refs):
  path=Path(ref.get('path',''))
  if ref.get('method')!='GET' or ref.get('endpoint')!=LANGUAGES or not path.is_file() or digest(path)!=ref.get('sha256') or ref.get('offset')!=offset:raise ValueError('Installed-language read evidence changed or is unavailable.')
  body=json.loads(path.read_text());rows=body.get('items')
  if not isinstance(rows,list) or ref.get('count')!=len(rows) or type(body.get('hasMore')) is not bool or body['hasMore']!=(index<len(refs)-1) or (not rows and body['hasMore']):raise ValueError('Incomplete installed-language pagination proof.')
  for row in rows:
   code=row.get('languageCode')
   if not isinstance(code,str) or not re.fullmatch(r'[A-Z][A-Z0-9]{0,3}',code) or row.get('installed') not in {'I','B'} or code in actual:raise ValueError('Invalid or duplicate installed language.')
   actual.append(code)
  offset+=len(rows)
 if sorted(actual)!=languages:raise ValueError('Snapshot and captured installed-language populations differ.')
 return languages

def anticipated_translations(model,snapshot,baseline,environment):
 checks=preflight(model,snapshot,environment)
 if checks['status']!='ready_for_design_review':raise ValueError('Product-code preflight blocked.')
 creates=[r for r in checks['resolved_rows'] if r['operation']=='create' and r['changes']]
 if not creates:return []
 languages=installed_languages(snapshot,environment)
 contract=runtime._load_contract(runtime._default_contract_path())
 headers=next(e['headers'] for e in contract['package']['entities'] if e['name']==CODE_TL)
 result=[]
 for item in creates:
  identity=item['identity'];changes=item['changes']
  if any(key(r,KEYS[CODE])==key(identity,KEYS[CODE]) for r in baseline.rows[CODE]):raise ValueError('Create identity already exists in baseline.')
  if any(tuple(r.get(CODE+'.'+f,'') for f in KEYS[CODE])==key(identity,KEYS[CODE]) for r in baseline.rows[CODE_TL]):raise ValueError('Create has pre-existing owned translations.')
  for language in languages:
   row={f:'' for f in headers}
   row.update({CODE+'.'+f:str(v) for f,v in identity.items()})
   row.update({f:str(identity[f]) for f in ['LookupType','LookupCode','ViewApplicationId']})
   row.update(Language=language,Meaning=changes['Meaning'],Description=changes.get('Description',''),ChangeSinceLastRefresh='N',SourceLang={'kind':'installed-uniform-source-language','allowed':languages})
   result.append(row)
 return result
