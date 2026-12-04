#!/usr/bin/env python3
"""SIC destination references, workbook package preparation and outcome checks.

Reads Fusion only through the selected core client. Submission belongs to Data
Loader and the active Run Book. No credentials or endpoint are embedded here.
"""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import importlib
import json
from pathlib import Path
import re
import sys
import time
from urllib.parse import urlsplit, urlunsplit
import fsm_task_adapter as adapter
from prepare_sic_input import (TASK, LOOKUP, origin, prepare,
                               sic_artifact_directory, publish_sic_artifact)

API='/fscmRestApi/resources/11.13.18.05/'
ENTITY='FUN_APP_GENERIC_LOOKUP'
KEYS=('LookupType','LookupCode','ViewApplicationId','SetCode')
FIELDS=('Meaning','Description','EnabledFlag','StartDateActive','EndDateActive','DisplaySequence','Tag')

class ReferenceReadError(ValueError):
    """Sanitized, classified failure already persisted by the reader."""
    def __init__(self, diagnostic):
        super().__init__(diagnostic['message'])
        self.diagnostic = diagnostic

def digest(path): return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def write(path, data):
    content=(json.dumps(data,indent=2,ensure_ascii=False)+'\n').encode('utf-8')
    path=Path(path).absolute()
    with sic_artifact_directory(path.parent, create=True) as directory:
        publish_sic_artifact(directory,path.name,content)
def identity(v):
    if isinstance(v,bool) or not re.fullmatch(r'\d+',str(v)): raise ValueError('Missing or invalid destination numeric identity.')
    return str(int(v))
def links(row): return row.get('links',row.get('@context',{}).get('links',[]))
def child(row,name):
    matches=[v['href'] for v in links(row) if v.get('rel')=='child' and v.get('name')==name]
    if len(matches)!=1: raise ValueError('Missing or ambiguous returned child link: '+name)
    return matches[0]
def page(data,offset):
    rows=data.get('items')
    if not isinstance(rows,list) or type(data.get('hasMore')) is not bool or data.get('offset')!=offset or data.get('count')!=len(rows):
        raise ValueError('Incomplete collection pagination contract.')
    if data['hasMore'] and not rows: raise ValueError('Empty continuing page.')
    return rows

def snapshot(types,sets,codes,environment,base_url,captured_at):
    if len(types)!=1 or types[0].get('LookupType')!=LOOKUP: raise ValueError('SIC lookup type is absent or ambiguous.')
    typ=types[0];view=identity(typ.get('ViewApplicationId'))
    setids={};setcodes=set()
    for s in sets:
        sid=identity(s.get('SetId'));code=s.get('SetCode')
        if sid in setids or not code or code in setcodes: raise ValueError('Ambiguous set identity.')
        setids[sid]=s;setcodes.add(code)
    result=[];seen=set()
    for row in codes:
        if identity(row.get('ViewApplicationId'))!=view: raise ValueError('Code/type view identity mismatch.')
        dff=row.get('lookupsDFF',{});ds=page(dff,0)
        if dff['hasMore'] or len(ds)!=1: raise ValueError('Incomplete or ambiguous DFF set identity.')
        d=ds[0];sid=identity(d.get('SetId'))
        if d.get('LookupType')!=LOOKUP or d.get('LookupCode')!=row.get('LookupCode') or identity(d.get('ViewApplicationId'))!=view or sid not in setids:
            raise ValueError('DFF identity does not match its code, view or reference set.')
        key=(row['LookupCode'],view,sid)
        if key in seen: raise ValueError('Duplicate code/view/set in destination response.')
        seen.add(key)
        normalized={k:row.get(k) for k in FIELDS}
        normalized.update(LookupType=LOOKUP,LookupCode=row['LookupCode'],ViewApplicationId=view,SetId=sid,SetCode=setids[sid]['SetCode'])
        result.append(normalized)
    return {'schema_version':'sic-destination-v1','task_code':TASK,'environment':environment,'base_url':origin(base_url),
            'captured_at':captured_at,'complete':True,'lookup_type':{k:typ.get(k) for k in ('LookupType','ViewApplicationId','Meaning','CustomizationLevel')},
            'sets':[{k:s.get(k) for k in ('SetCode','SetId','SetName')} for s in sets],'codes':result}

class CoreReader:
    def __init__(self,repo,project,properties,environment,base_url,output):
        self.repo=Path(repo).resolve();self.properties=Path(properties).resolve();self.output=Path(output).absolute();self.number=0
        self.project=Path(project).absolute()
        self.raw_evidence=[]
        self.profile_hash=digest(self.properties);self.core=None;self.access_token=None
        props={}
        for line in self.properties.read_text().splitlines():
            if '=' in line and not line.lstrip().startswith(('#','!')):
                k,v=line.split('=',1)
                if k.strip() in {'environment','restBaseUrl'}: props[k.strip()]=v.strip()
        if props.get('environment')!=environment or origin(props.get('restBaseUrl',''))!=origin(base_url): raise ValueError('Selected environment differs from approved core configuration.')
        self.base=origin(base_url);self.environment=environment
        self.reference_path(self.output/'read-0001.json')
        with sic_artifact_directory(self.output, create=True, exclusive=True):
            pass
    def reference_path(self,path):
        path=Path(path).absolute()
        if ('..' in path.parts or '..' in self.project.parts
                or self.project/'exports' not in self.output.parents or path.parent != self.output):
            raise ValueError('Reference reads must remain under the selected project exports.')
        if any(p.is_symlink() for p in (*path.parents,path)):
            raise ValueError('Reference paths must not contain symlinks.')
        return path
    def write_reference(self,path,content):
        path=self.reference_path(path)
        with sic_artifact_directory(self.output) as directory:
            publish_sic_artifact(directory,path.name,content)
    def core_request(self, endpoint, query):
        """Use the same public core providers as the standard REST CLI, with frozen properties."""
        endpoint=self.endpoint(endpoint)
        def unchanged():
            if digest(self.properties)!=self.profile_hash:
                raise ValueError('Selected authentication profile changed during reference collection.')
        unchanged()
        if self.core is None:
            modules=[]
            for name, relative in (
                ('fusion_auth','core/auth/fusion-oauth-authentication/scripts/fusion_auth.py'),
                ('rest_client_common','core/fusion-api/rest-api-client/scripts/rest_client_common.py'),
            ):
                path=self.repo/relative
                if path.is_symlink() or not path.resolve().is_relative_to(self.repo):
                    raise ValueError('Core provider must remain in the selected repository.')
                existing=sys.modules.get(name)
                if existing is not None and Path(existing.__file__).resolve()!=path.resolve():
                    raise ValueError('A different repository core provider is already loaded.')
                previous=sys.path[:]
                sys.path.insert(0,str(path.parent))
                try:module=importlib.import_module(name)
                finally:sys.path[:]=previous
                if Path(module.__file__).resolve()!=path.resolve():
                    raise ValueError('Core provider differs from the selected repository.')
                modules.append(module)
            auth,common=modules
            props=auth.read_properties(self.properties)
            unchanged()
            if props.get('environment')!=self.environment or origin(props.get('restBaseUrl',''))!=self.base:
                raise ValueError('Core profile differs from the selected destination.')
            self.core=(auth,common,common.props_with_scope_property(props,'scope'))
        auth,common,props=self.core
        parameters=dict(item.split('=',1) for item in query)
        url=common.build_url(props,endpoint,parameters)
        for attempt in range(2):
            unchanged()
            if self.access_token is None or attempt:
                self.access_token=auth.get_access_token(props,token_cache='auto',open_browser=False,
                                                      callback_timeout=300,force_login=bool(attempt))
            unchanged()
            try:
                content,headers,status=common.request_bytes(props,url,method='GET',access_token=self.access_token,
                    headers={'REST-Framework-Version':'9'},json_body=None,timeout=60)
            except auth.FusionHttpError as error:
                unchanged()
                if attempt==0 and error.status_code in (401,403):
                    continue
                raise
            unchanged()
            if status!=200:raise ValueError('Reference read did not return HTTP 200.')
            return content
    def fail(self, failure_class, endpoint, started, *, exit_code=None):
        diagnostic = {
            'status': 'FAIL', 'stage': 'reference_collection',
            'failure_class': failure_class,
            'message': 'Reference collection failed; no complete snapshot is available.',
            'recommended_action': 'Inspect the selected core read evidence and correct the failure before a new read; no automatic retry.',
            'environment': self.environment, 'base_url': self.base,
            'task_code': TASK, 'skill_id': 'erp.financials.expenses.manage-standard-industrial-classification-codes',
            'operation': 'GET', 'path': endpoint, 'elapsed_seconds': round(time.monotonic()-started, 3),
            'core_exit_code': exit_code,
            'artifact_refs': [item['name'] for item in self.raw_evidence],
            'errors': [{'stage': 'reference_collection', 'failure_class': failure_class,
                        'message': 'This read did not complete the reference snapshot.'}],
        }
        try:
            self.write_reference(self.output/'read-diagnostics.json',
                                 (json.dumps(diagnostic,indent=2)+'\n').encode('utf-8'))
        except (OSError,ValueError):
            diagnostic.update(failure_class='artifact_persistence',
                              message='Reference collection failed and its diagnostic file could not be persisted.',
                              recommended_action='Restore write access to the selected project exports directory; preserve this sanitized diagnostic.')
        raise ReferenceReadError(diagnostic)
    def endpoint(self,url):
        p=urlsplit(url)
        if p.netloc or p.scheme:
            if origin(urlunsplit((p.scheme,p.netloc,'','','')))!=self.base: raise ValueError('Cross-environment reference link.')
        if p.query or p.fragment or '..' in p.path or not p.path.startswith(API) or p.path[len(API):].split('/')[0] not in {'genericLookups','setIdSets'}:
            raise ValueError('Unexpected reference path.')
        return p.path
    def pages(self,url,query=()):
        endpoint=self.endpoint(url);offset=0;records=[];seen=set()
        while True:
            self.number+=1
            if self.number>2000: raise ValueError('Bounded reference read limit reached.')
            out=self.output/('read-%04d.json'%self.number)
            started=time.monotonic()
            try:
                self.reference_path(out)
                content=self.core_request(endpoint,['limit=500','offset='+str(offset),*query])
            except TimeoutError:
                self.fail('process_timeout', endpoint, started)
            except OSError:
                self.fail('transport_or_environment', endpoint, started)
            except Exception as error:
                status=getattr(error,'status_code',None)
                failure_class='authorization_or_privilege' if status==403 else 'auth_expired_or_invalid' if status==401 else 'input_validation' if isinstance(error,ValueError) else 'transport_or_environment'
                self.fail(failure_class, endpoint, started, exit_code=status)
            try:
                self.write_reference(out,content)
            except (OSError,ValueError):
                self.fail('artifact_persistence', endpoint, started)
            self.raw_evidence.append({'name':out.name,'sha256':hashlib.sha256(content).hexdigest()})
            try:
                data=json.loads(content);rows=page(data,offset)
            except OSError:
                self.fail('artifact_persistence', endpoint, started)
            except (ValueError, AttributeError, TypeError):
                self.fail('fusion_api_error', endpoint, started)
            h=hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest()
            if rows and h in seen:raise ValueError('Repeated reference page.')
            seen.add(h);records+=rows
            if not data['hasMore']:return records
            offset+=len(rows)

def collect(reader,environment,base_url):
    captured=dt.datetime.now(dt.timezone.utc).isoformat()
    types=reader.pages(API+'genericLookups',["q=LookupType='EXM_SIC_CODE'"])
    if len(types)!=1 or types[0].get('LookupType')!=LOOKUP:raise ValueError('Missing or ambiguous SIC type/view.')
    sets=reader.pages(API+'setIdSets')
    codes=reader.pages(child(types[0],'lookupCodes'),['expand=lookupsDFF'])
    s=snapshot(types,sets,codes,environment,base_url,captured)
    s['raw_evidence']=list(reader.raw_evidence)
    return s

def checked_snapshot(s,environment,base_url,now=None):
    if s.get('schema_version')!='sic-destination-v1' or s.get('task_code')!=TASK or s.get('complete') is not True or s.get('environment')!=environment or s.get('base_url')!=origin(base_url):raise ValueError('Incomplete or wrong-environment destination snapshot.')
    age=((now or dt.datetime.now(dt.timezone.utc))-dt.datetime.fromisoformat(s['captured_at'])).total_seconds()
    if age<0 or age>3600:raise ValueError('Destination snapshot expired; refresh before candidate validation.')
    if s['lookup_type'].get('LookupType')!=LOOKUP:raise ValueError('Wrong lookup type.')
    return s

def resolve_input(normalized,s):
    checked_snapshot(s,normalized['environment']['name'],normalized['environment']['base_url'])
    if normalized.get('errors') or not normalized.get('rows'):raise ValueError('Business input is invalid or empty.')
    operations=[];seen=set();meanings=set();view=identity(s['lookup_type'].get('ViewApplicationId'))
    for n,row in enumerate(normalized['rows'],1):
        if row.get('operation')!='create':raise ValueError('Workbook helper accepts explicit create only; updates require an exact exported baseline and reviewed design.')
        v=dict(row['values']);supplied=v.get('SetCode','')
        matches=[r for r in s['sets'] if r['SetCode']==supplied]
        if not matches:matches=[r for r in s['sets'] if r.get('SetName')==supplied]
        if not supplied or len(matches)!=1:raise ValueError('Set code/name must resolve to exactly one destination set.')
        if v.get('ViewApplicationId') and identity(v['ViewApplicationId'])!=view:raise ValueError('Requested view differs from destination SIC view.')
        key=dict(zip(KEYS,(LOOKUP,str(v['LookupCode']),view,matches[0]['SetCode'])))
        kt=tuple(key.values())
        if kt in seen or any(all(str(r[k])==key[k] for k in KEYS) for r in s['codes']):raise ValueError('SIC code already exists or is duplicated in the request.')
        mt=(view,matches[0]['SetCode'],v['Meaning'])
        if mt in meanings or any(r['ViewApplicationId']==view and r['SetCode']==matches[0]['SetCode'] and str(r.get('Meaning',''))==v['Meaning'] for r in s['codes']):raise ValueError('SIC meaning already exists in the selected type/view/set.')
        seen.add(kt);meanings.add(mt)
        operations.append({'id':'SIC-%03d'%n,'action':'create','entity':ENTITY,'targetKey':key,'values':{k:v[k] for k in FIELDS if k in v}})
    return {'operations':operations,'resolvedScope':{'environment':s['environment'],'base_url':s['base_url'],'lookupType':LOOKUP},'prerequisites':[{'id':'SIC-DESTINATION','status':'resolved','captured_at':s['captured_at'],'evidence':'Complete destination type, reference sets and codes with expanded set identity.'}]}

def prepare_candidate(args):
    root=Path(args.repo).resolve();out=Path(args.output).resolve();project=Path(args.project).resolve()
    if not out.is_relative_to(project/'exports'):raise ValueError('Candidate packages must remain under project exports.')
    normalized=prepare(args.input,args.environment,args.base_url,root,action='create',retarget_confirmed=args.retarget_confirmed)
    reference_path=Path(args.references);s=json.loads(reference_path.read_text())
    evidence=s.get('raw_evidence',[])
    if not evidence:raise ValueError('Snapshot requires core-collected raw reference evidence.')
    for item in evidence:
        if not re.fullmatch(r'read-[0-9]{4}.json',item.get('name','')) or digest(reference_path.parent/item['name'])!=item.get('sha256'):raise ValueError('Reference evidence changed or is missing.')
    design=resolve_input(normalized,s)
    contract=adapter._read_json(Path(__file__).resolve().parents[1]/'e2e-adapter.json')
    for path in (args.template,args.baseline):
        if adapter._read_package(Path(path),contract).metadata['ProcessEnv']!=args.export_environment: raise ValueError('Export environment differs from the verified destination export identity.')
    out.mkdir(parents=True,exist_ok=False);request=out/'input.json';write(request,normalized);design_path=out/'design.json';write(design_path,design)
    contract=adapter._read_json(Path(__file__).resolve().parents[1]/'e2e-adapter.json')
    blueprint,preview,requirements=adapter.normalize_design(contract,Path(args.baseline),request,design_path)
    bp=out/'blueprint.json';rq=out/'requirements.json';write(bp,blueprint);write(rq,requirements);write(out/'preview.json',preview)
    result=adapter.build_candidate(contract,Path(args.template),Path(args.baseline),bp,rq,out/'candidate.zip')
    write(out/'candidate-validation.json',result)
    binding={'task_code':TASK,'environment':args.environment,'base_url':origin(args.base_url),'source_sha256':normalized['source_sha256'],'snapshot_sha256':digest(args.references),'candidate_sha256':digest(out/'candidate.zip'),'baseline_sha256':digest(args.baseline),'template_sha256':digest(args.template),'operations':preview['operations'],'status':'PREPARED_NOT_SUBMITTED','route':'active Run Book -> core.data-loader -> task-hook -> FSM'}
    write(out/'candidate-binding.json',binding);return binding

def verify(before,after,operations):
    if before['environment']!=after['environment'] or before['base_url']!=after['base_url']:raise ValueError('Verification environment changed.')
    checked_snapshot(after,after['environment'],after['base_url'])
    key=lambda r:tuple(str(r[k]) for k in KEYS)
    old={key(r):r for r in before['codes']};new={key(r):r for r in after['codes']};issues=[]
    for k,r in old.items():
        if k not in new or any(new[k].get(f)!=r.get(f) for f in FIELDS):issues.append({'code':'UNREQUESTED_CHANGE','key':list(k)})
    for op in operations:
        k=key(op['targetKey']);row=new.get(k)
        if row is None:issues.append({'code':'MISSING_TARGET','key':list(k)});continue
        for f,v in op.get('requestedValues',op.get('values',{})).items():
            if f not in FIELDS:continue
            actual=row.get(f)
            if f in {'StartDateActive','EndDateActive'}: actual=str(actual or '')[:10];v=str(v or '')[:10]
            if str(actual if actual is not None else '')!=str(v):issues.append({'code':'VALUE_MISMATCH','field':f,'key':list(k)})
    return {'status':'PASS' if not issues else 'FAIL','requested_count':len(operations),'preserved_baseline_count':len(old),'issues':issues,'scope':'Requested code fields and existing code preservation via supported REST; FSM fresh-export reconciliation remains separately required.'}

def main():
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='command',required=True)
    collect_p=sub.add_parser('collect');prepare_p=sub.add_parser('prepare')
    for parser in (collect_p,prepare_p):
        for name in ('repo','project','environment','base-url','output'):parser.add_argument('--'+name,required=True)
    collect_p.add_argument('--properties',required=True)
    for name in ('input','references','template','baseline','export-environment'):prepare_p.add_argument('--'+name,required=True)
    prepare_p.add_argument('--retarget-confirmed',action='store_true')
    verify_p=sub.add_parser('verify')
    for name in ('before','after','binding','output'):verify_p.add_argument('--'+name,required=True)
    a=p.parse_args()
    try:
        if a.command=='collect':
            reader=CoreReader(a.repo,a.project,a.properties,a.environment,a.base_url,a.output)
            result=collect(reader,a.environment,a.base_url)
            reader.write_reference(Path(a.output)/'snapshot.json',(json.dumps(result,indent=2)+'\n').encode('utf-8'))
            print(json.dumps({'status':'COLLECTED','code_count':len(result['codes'])}));return 0
        if a.command=='prepare':result=prepare_candidate(a)
        else:
            result=verify(json.loads(Path(a.before).read_text()),json.loads(Path(a.after).read_text()),json.loads(Path(a.binding).read_text())['operations']);write(a.output,result)
        print(json.dumps(result,indent=2));return 2 if result.get('status')=='FAIL' else 0
    except ReferenceReadError as e:
        print(json.dumps(e.diagnostic));return 3 if e.diagnostic['failure_class']=='process_timeout' else 2
    except OSError:
        print(json.dumps({'status':'FAIL','failure_class':'artifact_persistence','message':'Unable to read or persist the selected task artifacts. Check project paths and permissions.'}));return 2
    except (ValueError,adapter.AdapterError) as e:
        print(json.dumps({'status':'FAIL','failure_class':'input_validation','message':str(e)}));return 2
if __name__=='__main__':raise SystemExit(main())
