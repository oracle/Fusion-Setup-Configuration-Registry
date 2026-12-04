"""Collect fresh product-code choices using the declared core REST client only."""
import argparse
import datetime as dt
import json
import re
import os
import hashlib
import importlib.util
from types import MappingProxyType
import sys
from pathlib import Path
from urllib.parse import urlsplit
from intake_workbook import ANCHOR,TASK,digest

API='/fscmRestApi/resources/11.13.18.05/'
LANGUAGES='/api/boss/data/objects/ora/commonAppsInfra/objects/v1/languages/$views/installedLanguage'

def checked_path(value):
 p=Path(value).absolute()
 if '..' in Path(value).parts or any(x.is_symlink() or (hasattr(x,'is_junction') and x.is_junction()) for x in [p,*p.parents]) or p.resolve()!=p:
  raise ValueError('Linked or noncanonical reference path.')
 return p

class CaptureDirectory:
 """Anchor captures below the literal selected project's exports directory."""
 def __init__(self,project,output):
  self.handles=[]
  try:
   self.project=checked_path(project);self.path=checked_path(output)
   relative=self.path.relative_to(self.project/'exports')
   if not relative.parts:raise ValueError('Use a new capture directory below project exports.')
   if os.open not in os.supports_dir_fd or os.mkdir not in os.supports_dir_fd or not hasattr(os,'O_NOFOLLOW'):
    raise ValueError('Secure directory-handle capture is unavailable on this platform.')
   flags=os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW
   fd=os.open(self.project,flags);self.handles.append((fd,self.project))
   for index,part in enumerate(('exports',*relative.parts)):
    location=self.handles[-1][1]/part
    try:os.mkdir(part,0o700,dir_fd=fd)
    except FileExistsError:
     if index==len(relative.parts):raise ValueError('Capture output already exists.')
    fd=os.open(part,flags,dir_fd=fd);self.handles.append((fd,location))
   self.fd=fd;self.assert_intact()
  except BaseException:
   self.close();raise
 def assert_intact(self):
  checked_path(self.project);checked_path(self.path)
  for fd,p in self.handles:
   actual=os.stat(p,follow_symlinks=False);bound=os.fstat(fd)
   if (actual.st_dev,actual.st_ino)!=(bound.st_dev,bound.st_ino):
    raise ValueError('Reference capture directory changed.')
 def write_json(self,name,value):
  if Path(name).name!=name or name in {'.','..'}:raise ValueError('Invalid capture filename.')
  self.assert_intact();data=(json.dumps(value,indent=2)+'\n').encode()
  fd=os.open(name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=self.fd)
  with os.fdopen(fd,'wb') as stream:stream.write(data)
  self.assert_intact()
  return {'path':str(self.path/name),'sha256':hashlib.sha256(data).hexdigest(),'method':'GET'}
 def close(self):
  for fd,_ in reversed(self.handles):os.close(fd)
  self.handles=[]

def load_core_client(repo):
 """Use the same public request/scope helpers as the governed REST/BOSS CLIs."""
 def load_provider(name, relative):
  script=checked_path(repo/relative)
  if not script.is_file():raise ValueError('Core provider is missing from the selected repository.')
  existing=sys.modules.get(name)
  if existing is not None:
   if getattr(existing,'__file__',None) is None or Path(existing.__file__).resolve()!=script:
    raise ValueError('Core provider origin differs from the selected repository.')
   return existing
  spec=importlib.util.spec_from_file_location(name,script)
  if spec is None or spec.loader is None or spec.origin!=str(script):
   raise ValueError('Cannot resolve the selected Core provider.')
  module=importlib.util.module_from_spec(spec)
  previous_path=sys.path[:]
  sys.modules[name]=module
  try:spec.loader.exec_module(module)
  except BaseException:
   sys.modules.pop(name,None)
   raise
  finally:sys.path[:]=previous_path
  return module
 load_provider('fusion_auth','core/auth/fusion-oauth-authentication/scripts/fusion_auth.py')
 return load_provider('rest_client_common','core/fusion-api/rest-api-client/scripts/rest_client_common.py')

class Reader:
 def __init__(self,repo,properties,environment,output,project_root):
  self.repo=checked_path(repo);self.refs=[];self.sequence=0
  values={}
  # Read once. Never send a mutable properties pathname to a per-request client.
  for raw in checked_path(properties).read_text(encoding='utf-8').splitlines():
   line=raw.strip()
   if not line or line.startswith('#'):continue
   if '=' not in line:raise ValueError('Invalid reference profile syntax.')
   k,v=line.split('=',1);k,v=k.strip(),v.strip()
   if k in {'environment','restBaseUrl'} and k in values:raise ValueError('Duplicate environment identity setting.')
   values[k]=v
  if values.get('environment')!=environment:raise ValueError('Configured and selected environments differ.')
  u=urlsplit(values.get('restBaseUrl',''))
  if u.scheme!='https' or not u.hostname or u.username or u.password or u.port not in (None,443) or u.path not in ('','/') or u.query or u.fragment:
   raise ValueError('Expected a credential-free HTTPS Fusion origin.')
  self.host=u.hostname.lower();self.client=load_core_client(self.repo)
  self.profiles={service:MappingProxyType(self.client.props_with_scope_property(dict(values),scope))
                 for service,scope in [('standard','scope'),('boss','boss_scope')]}
  self.tokens={};self.capture=CaptureDirectory(project_root,output);self.output=self.capture.path
 def close(self):self.capture.close()
 def endpoint(self,value):
  u=urlsplit(value)
  if u.netloc and (u.scheme!='https' or u.hostname.lower()!=self.host or u.port not in (None,443) or u.username or u.password):raise ValueError('Foreign reference link.')
  if (u.scheme and u.scheme!='https') or u.query or u.fragment or '..' in u.path or not u.path.startswith(API) or u.path[len(API):].split('/')[0] not in {'genericLookups','setIdSets'}:raise ValueError('Unsupported reference endpoint.')
  return value
 def read_page(self,endpoint,query,name,service='standard'):
  endpoint=self.endpoint(endpoint) if service=='standard' else endpoint
  if service not in self.profiles or (service=='boss' and endpoint!=LANGUAGES):raise ValueError('Unsupported reference service.')
  self.capture.assert_intact();profile=dict(self.profiles[service])
  url=self.client.build_url(profile,endpoint,dict(q.split('=',1) for q in query))
  if service not in self.tokens:self.tokens[service]=self.client.get_access_token(dict(profile),token_cache='auto')
  def request():
   self.capture.assert_intact()
   return self.client.request_bytes(dict(profile),url,method='GET',access_token=self.tokens[service],
    headers={'REST-Framework-Version':'9'},json_body=None,timeout=60)
  try:content,_,_=request()
  except self.client.FusionHttpError as error:
   if error.status_code not in {401,403}:raise
   self.capture.assert_intact()
   self.tokens[service]=self.client.get_access_token(dict(profile),token_cache='auto',force_login=True)
   content,_,_=request()
  data=json.loads(content);ref=self.capture.write_json(name,data)
  return data,ref
 def pages(self,endpoint,query=()):
  endpoint=self.endpoint(endpoint);offset=0;rows=[];seen=set()
  for _ in range(2000):
   self.sequence+=1
   data,ref=self.read_page(endpoint,[*query,'limit=500','offset='+str(offset)],'read-%04d.json'%self.sequence)
   page=data.get('items')
   if not isinstance(page,list) or type(data.get('hasMore')) is not bool or data.get('offset')!=offset or data.get('count')!=len(page):raise ValueError('Incomplete reference pagination contract.')
   signature=json.dumps(page,sort_keys=True)
   if page and signature in seen:raise ValueError('Repeated reference page.')
   seen.add(signature);rows+=page;self.refs.append(ref)
   if not data['hasMore']:return rows
   if not page:raise ValueError('Empty continuing reference page.')
   offset+=len(page)
  raise ValueError('Reference page limit exceeded.')
 def installed_languages(self):
  languages=[];refs=[];offset=0;seen=set()
  for page in range(1,101):
   data,ref=self.read_page(LANGUAGES,['$limit=100','$offset='+str(offset)],'languages-%04d.json'%page,'boss')
   rows=data.get('items')
   if not isinstance(rows,list) or type(data.get('hasMore')) is not bool:raise ValueError('Incomplete installed-language pagination contract.')
   for row in rows:
    code=row.get('languageCode')
    if not isinstance(code,str) or not re.fullmatch(r'[A-Z][A-Z0-9]{0,3}',code) or code in seen or row.get('installed') not in {'I','B'}:raise ValueError('Ambiguous or non-installed language identity.')
    seen.add(code);languages.append(code)
   ref.update(endpoint=LANGUAGES,offset=offset,count=len(rows));refs.append(ref);self.refs.append(ref)
   if not data['hasMore']:
    if not languages:raise ValueError('Installed-language population is empty.')
    return sorted(languages),refs
   if not rows:raise ValueError('Empty continuing installed-language page.')
   offset+=len(rows)
  raise ValueError('Installed-language page bound exceeded.')

def child(row,name):
 links=[x['href'] for x in row.get('links',row.get('@context',{}).get('links',[])) if x.get('rel')=='child' and x.get('name')==name]
 if len(links)!=1:raise ValueError('Missing or ambiguous returned '+name+' child link.')
 return links[0]
def literal(value):return "'"+value.replace("'","''")+"'"

def collect(reader,environment,requested):
 anchor=reader.pages(API+'genericLookups',['q=LookupType='+literal(ANCHOR)])
 if len(anchor)!=1 or str(anchor[0].get('ViewApplicationId'))!='0' or not anchor[0].get('ModuleId'):raise ValueError('Task anchor is missing or ambiguous; review the product-code contract.')
 module=anchor[0]['ModuleId'];types=reader.pages(API+'genericLookups',['q=ModuleId='+literal(module)])
 if not types or any(t.get('ModuleId')!=module or not t.get('LookupType') or t.get('CustomizationLevel') not in {'S','E','U'} for t in types):raise ValueError('Incomplete or foreign module lookup population.')
 if len({(t['LookupType'],str(t.get('ViewApplicationId'))) for t in types})!=len(types):raise ValueError('Duplicate lookup identities.')
 sets=reader.pages(API+'setIdSets')
 if not sets or any(not x.get('SetCode') or not x.get('SetName') or not re.fullmatch(r'\d+',str(x.get('SetId'))) for x in sets):raise ValueError('Incomplete reference data set population.')
 if len({x['SetCode'] for x in sets})!=len(sets) or len({str(x['SetId']) for x in sets})!=len(sets):raise ValueError('Ambiguous reference data sets.')
 codes=[];scopes=[];absent={}
 for name in sorted(set(requested)|{ANCHOR}):
  matches=reader.pages(API+'genericLookups',['q=LookupType='+literal(name)])
  if not matches:raise ValueError('Requested product-code lookup type does not exist; this workflow cannot create it: '+name)
  if len(matches)!=1 or matches[0].get('ModuleId')!=module or str(matches[0].get('ViewApplicationId'))!='0':raise ValueError('Requested type has an ambiguous view or a different task/module context: '+name)
  parent=matches[0];view=str(parent['ViewApplicationId'])
  values=reader.pages(child(parent,'lookupCodes'),['expand=lookupsDFF'])
  for row in values:
   dff=row.get('lookupsDFF')
   if not isinstance(dff,dict) or dff.get('hasMore') is not False or dff.get('offset')!=0 or dff.get('count')!=1 or len(dff.get('items',[]))!=1:raise ValueError('Incomplete expanded lookup-code identity.')
   identity=dff['items'][0]
   if identity.get('LookupType')!=name or identity.get('LookupCode')!=row.get('LookupCode') or str(identity.get('ViewApplicationId'))!=view or str(row.get('ViewApplicationId'))!=view:raise ValueError('Code identity differs from its parent.')
   sid=str(identity.get('SetId'));sets_found=[x for x in sets if str(x['SetId'])==sid]
   if len(sets_found)!=1:raise ValueError('Code references a missing or ambiguous data set.')
   row.update(LookupType=name,SetId=sid,SetCode=sets_found[0]['SetCode']);codes.append(row)
  scopes.append({'lookup_type':name,'view_application_id':view,'complete':True})
 return {'schema_version':'product-code-references-v1','task_code':TASK,'environment':environment,'captured_at':dt.datetime.now(dt.timezone.utc).isoformat(),'complete':True,'types_complete':True,'sets_complete':True,'types':types,'sets':sets,'codes':codes,'code_scopes':scopes,'new_type_checks':absent,'authorized_types':sorted(set(requested)|{ANCHOR}),'source_refs':reader.refs}

def main():
 p=argparse.ArgumentParser(description=__doc__)
 for k in ['repo','project-root','properties','output-dir','template','baseline']:p.add_argument('--'+k,type=Path,required=True)
 p.add_argument('--environment',required=True);p.add_argument('--product-code-type',action='append',default=[]);p.add_argument('--source-language');a=p.parse_args()
 if any(not isinstance(t,str) or not t or t!=t.strip() or t!=t.upper() or len(t)>30 for t in a.product_code_type):p.error('Use exact uppercase product-code type names, at most 30 characters.')
 if a.source_language and not re.fullmatch(r'[A-Z][A-Z0-9]{0,3}',a.source_language):p.error('Use an exact source-language code.')
 # Validate lexical project containment and reject links before core authentication or network requests.
 checked_path(a.project_root);checked_path(a.output_dir)
 from fsm_task_adapter import _load_contract,_default_contract_path,_read_package,_validate_source_pair
 contract=_load_contract(_default_contract_path());template=_read_package(a.template,contract);baseline=_read_package(a.baseline,contract);_validate_source_pair(contract,template,baseline)
 from build_import_candidate import validate_metadata
 for package in [template,baseline]:validate_metadata(package,contract)
 if any(x.metadata.get('ProcessEnv')!=a.environment for x in [template,baseline]):p.error('Export environment mismatch.')
 reader=Reader(a.repo,a.properties,a.environment,a.output_dir,a.project_root)
 try:
  s=collect(reader,a.environment,a.product_code_type)
  languages,language_refs=reader.installed_languages()
  policy=Path(__file__).resolve().parents[1]/'references/generated-translations.json'
  s.update(template_sha256=digest(a.template),baseline_sha256=digest(a.baseline),source_language=a.source_language)
  s['captured_at']=dt.datetime.now(dt.timezone.utc).isoformat()
  s['translation_verification']={'schema_version':'product-code-translation-evidence-v1','task_code':TASK,'environment':a.environment,'captured_at':s['captured_at'],'complete':True,'installed_languages':languages,'source_refs':language_refs,'policy_sha256':digest(policy)}
  reader.capture.write_json('snapshot.json',s)
  print(json.dumps({'status':'complete','snapshot':str(a.output_dir/'snapshot.json'),'lookup_types':len(s['types']),'sets':len(s['sets']),'selected_code_scopes':len(s['code_scopes'])}))
 except Exception:
  try:reader.capture.write_json('diagnostic.json',{'status':'failed','stage':'reference_preflight','failure_class':'transport_environment_or_response_contract','environment':a.environment,'recommended_action':'Inspect the selected core route and capture-path integrity; no alternate route or automatic process retry.'})
  except (OSError,ValueError):pass
  raise
 finally:reader.close()
if __name__=='__main__':main()
