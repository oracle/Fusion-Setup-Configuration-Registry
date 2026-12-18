"""Multi-path business workbook -> one retained Core parent load and continuations.

Reuses Learning owners, unchanged Core Member/Load/LoadSession and Common ESS.
No alternate parser, REST writes, saved payloads, or restored load approvals.
"""
from copy import deepcopy
import json
from pathlib import Path
from catalog_access import fingerprint,binding,validate_envelope
from catalog_identity import collect as identity
from catalog_foundations import collect
from catalog_preflight import assess
import learning_path_creation as creation
import learning_path_creation_session as task
import learning_path_bulk_workbook as customer
import learning_path_bulk_references as references
import learning_path_workbook_session as workbook


def signature(rows):
    return {name:sorted(json.dumps({k:str(v) for k,v in row.items() if v!=''},sort_keys=True) for row in values) for name,values in rows.items()}


def aggregate(members):
    result={}
    for member in members:
        for name,values in member.items():result.setdefault(name,[]).extend(deepcopy(values))
    return result


def captured(event):
    creation.require(not event.get('nativeSources') and len(event.get('records',[]))==1,'One structured bulk source required')
    result={}
    for section in event['records'][0]['sections']:
        name=section['discriminator'];headers=section['headers'];rows=section['rows']
        creation.require(name not in result and len(headers)==len(set(headers)),'Duplicate captured section/header')
        creation.require(section.get('directives',['MERGE']*len(rows))==['MERGE']*len(rows),'Only MERGE rows allowed')
        creation.require(all(len(row)==len(headers) for row in rows),'Malformed captured bulk rows')
        result[name]=[{key:value for key,value in zip(headers,row) if value!=''} for row in rows]
    return result


def validate_headers(event,expected):
    for section in event['records'][0]['sections']:
        name=section['discriminator']
        creation.require(name in expected and set(section['headers'])==set(k for row in expected[name] for k in row),'Extra or missing bulk capture headers')


def subset(event,planned):
    # Start from actual captured rows; never substitute intended values as proof.
    actual=captured(event);result=deepcopy(event);sections=[]
    for name,wanted in planned.items():
        expected={json.dumps({k:str(v) for k,v in r.items()},sort_keys=True) for r in wanted}
        rows=[r for r in actual.get(name,[]) if json.dumps(r,sort_keys=True) in expected]
        columns=list(dict.fromkeys(k for r in wanted for k in r))
        sections.append({'discriminator':name,'headers':columns,'rows':[[r.get(k,'') for k in columns] for r in rows]})
    result['records']=[{'source':event['records'][0]['source'],'sections':sections}]
    return result


class Reads(workbook.CachedReads):
    def __init__(self,delegate):super().__init__(delegate);self.cache={};self.identity_observation=None
    def cached(self,key,callback):
        if getattr(self.delegate,'session_failure',None):raise self.delegate.session_failure
        if key not in self.cache:self.cache[key]=callback()
        return deepcopy(self.cache[key])
    def get(self,path,query=None,binary=False):
        return self.cached(('get',path,json.dumps(query,sort_keys=True),binary),lambda:self.delegate.get(path,query,binary))
    def pages(self,path,query=None):
        return self.cached(('pages',path,json.dumps(query,sort_keys=True)),lambda:self.delegate.pages(path,query))
    def cap(self,number):return self.cached(('cap',number),lambda:self.delegate.cap(number))
    def cap_named(self,name):return self.cached(('cap_name',name),lambda:self.delegate.cap_named(name))
    def caps(self):return self.cached(('caps',),self.delegate.caps)
    def learning_path_selector(self,body,timeout):
        import learning_path_activity_resolver as owner
        return self.cached(('selector',json.dumps(body,sort_keys=True)),lambda:owner.selector_page(self.delegate,body,timeout))
    def identity(self,request,**options):
        # Identity/SCIM are operator observations shared only within this phase.
        # Rebind the request, never renew observation timestamps or grant scope.
        if self.identity_observation is None:
            selected,observed=identity(request,properties=self.properties,token_cache=self.token_cache,no_proxy=True)
            self.identity_observation=deepcopy(observed)
        else:
            observed=deepcopy(self.identity_observation)
            previous=observed['binding']
            creation.require(all(request[k]==previous[k] for k in ('environment','host','runbook_ref','task','operation')),'Identity observation belongs to another batch context')
            creation.require(request.get('principal') in (None,observed['identity']['userName']),'Batch principal changed')
            selected={**deepcopy(request),'principal':observed['identity']['userName']}
            observed['binding']=binding(selected)
            creation.require(validate_envelope(selected,observed),'Batch identity observation expired; start a fresh phase')
        return selected,observed
    def clear_schema(self):
        super().clear_schema();self.cache.clear();self.delegate.count=0;self.identity_observation=None


def requests(base,business,rich):
    if rich:return customer.normalize(base,business)
    rows=business['Path'];keys=[r['Path Key'] for r in rows]
    creation.require(len(set(keys))==len(keys),'Duplicate Path key')
    creation.require(all(r['Path Key'] in keys for name in ('Sections','Activities') for r in business[name]),'Unknown child Path key')
    result=[]
    for row in rows:
        key=row['Path Key']
        request=creation.normalize_business(base,[row],[r for r in business['Sections'] if r['Path Key']==key],[r for r in business['Activities'] if r['Path Key']==key])
        request['row_id']=key
        for section in request['inputs']['sections']:section['PathSectionImportKey']=key+':'+section['PathSectionImportKey']
        for item in request['inputs']['activities']:
            item['PathSectionImportKey']=key+':'+item['PathSectionImportKey']
            item['row_id']=key+':'+item['row_id']
            if item.get('after_row_id'):item['after_row_id']=key+':'+item['after_row_id']
        result.append(request)
    return result


def collect_member(original,project,reads,*,readback_only=False):
    # Resolve natural references before binding final metadata evidence.
    request,_=reads.identity(original)
    from catalog_access import assess_access
    creation.require(assess_access(request,_)['status']=='satisfied','Current create access required before bulk reference reads')
    if request.get('customer_workbook_version')==1:request=references.resolve(request,reads,existing_parent=readback_only)
    reads.delegate.count=0
    request,evidence=collect(request,project,reader_factory=lambda *a,**k:reads,identity_reader=reads.identity,properties=reads.properties,token_cache=reads.token_cache)
    report=assess(request,evidence,stage='early')
    excluded={'final_artifact','duplicate_title'} if readback_only else {'final_artifact'}
    blockers=[r for r in report['blockers'] if r['requirement'] not in excluded]
    creation.require(not blockers,'Path '+request['inputs']['learning_path']['PathImportKey']+': '+', '.join(r['requirement']+': '+r['next_action'] for r in blockers))
    decision=creation.assess(request,evidence['foundations'].get('creation'))
    creation.require(decision['status']=='satisfied',decision['reason'])
    return request,evidence


class Owner:
    is_batch=True
    def __init__(self,originals,members,project,reads,schema):
        self.originals=deepcopy(originals);self.members=members;self.project=project;self.reads=reads
        self.schema_signature=workbook.schema_signature(schema);self.validation=None;self.event=None
        self.request=members[0][0];self.evidence=members[0][1];self.bound_request=None
    def validate(self,event):
        actual=captured(event)
        expected=aggregate([e['foundations']['creation']['rows'] for _,e in self.members])
        validate_headers(event,expected)
        creation.require(signature(actual)==signature(expected),'Captured bulk rows differ from all requested paths; no missing/extra/duplicate records allowed')
        if self.validation is None:
            self.reads.clear_schema();members=[]
            for original in self.originals:
                request,evidence=collect_member(original,self.project,self.reads)
                creation.require(request['principal']==self.request['principal'],'Principal changed between preparation and captured validation')
                planned=evidence['foundations']['creation']['rows'];own_event=subset(event,planned)
                request=task.bind_capture(request,own_event)
                request,evidence=collect(request,self.project,reader_factory=lambda *a,**k:self.reads,identity_reader=self.reads.identity,properties=self.reads.properties,token_cache=self.reads.token_cache)
                members.append((request,evidence))
            creation.require(workbook.schema_signature(self.reads.loader()[0])==self.schema_signature,'Bulk loader schema changed; restart')
            creation.require(signature(expected)==signature(aggregate([e['foundations']['creation']['rows'] for _,e in members])),'Bulk identities or references changed; restart')
            self.members=members;self.event=deepcopy(event);self.bound_request=members[0][0]
        validations=[task.evaluate(r,e,subset(self.event,e['foundations']['creation']['rows'])) for r,e in self.members]
        results=deepcopy(validations[0]['ruleResults'])
        for index,row in enumerate(results):
            for value in validations[1:]:row['issues'].extend(value['ruleResults'][index]['issues'])
        self.validation={'ruleResults':results,'report':{'warnings':[w for v in validations for w in v['report']['warnings']]}}
        return self.validation


def prepare(core,source,args,config,run_id,plan,business,*,rich=False,reader_factory=workbook.FoundationReads):
    creation.require(plan.get('taskCode')==task.TASK and plan.get('skillPath')==task.SKILL,'Exact Learning Paths task required')
    creation.require(getattr(args,'business_object',None) in (None,'learningPaths') and not getattr(args,'mapping_edit',None),'Bulk business input requires the explicit Learning mappings')
    creation.require(not any(getattr(args,k,False) for k in ('cx_import','cx_import_object_code','cx_import_high_volume_load')),'Standard registered Data Loader required')
    project=workbook.project_root(args.task_context);reads=Reads(reader_factory(project,'manage-learning-paths',properties=args.properties,token_cache=getattr(args,'token_cache',None)))
    creation.require(reads.host.rstrip('/')==config['host'].rstrip('/') and str(reads.runbook_ref)==str(run_id),'Bulk target/Run Book mismatch')
    from hashlib import sha256
    base={'environment':reads.environment,'host':reads.host,'runbook_ref':reads.runbook_ref,'source_binding':sha256(source.content).hexdigest(),'inputs':{},'scope':{}}
    ignore_numbers=getattr(args,'ignore_path_numbers',False)
    creation.require(not ignore_numbers or rich,'Ignoring supplied numbers requires the customer Learning paths number column')
    creation.require(not ignore_numbers or not getattr(args,'path_number_overrides',{}),'Do not combine ignored numbers and number overrides')
    if ignore_numbers:
        business=customer.without_path_numbers(business)
    originals=requests(base,business,rich);creation.require(1<=len(originals)<=100,'Use 1–100 paths per live workbook session')
    if ignore_numbers:
        for request in originals:
            request['reference_warnings']=['Supplied Learning item number ignored at user request; Fusion generates the path number.']
    overrides=getattr(args,'path_number_overrides',{})
    creation.require(not overrides or rich,'Number corrections apply to the customer workbook number column')
    keys={r['row_id'] for r in originals}
    creation.require(set(overrides)<=keys,'Number correction references an unknown Path key')
    import re
    for request in originals:
        if request['row_id'] in overrides:
            number=overrides[request['row_id']]
            creation.require(bool(re.fullmatch(r'[A-Za-z0-9_.-]+',number)),'Unsafe corrected path number')
            request['user_number_override']={'original':request['inputs']['learning_path'].get('learningItemNumber'),'selected':number}
            request['inputs']['learning_path']['learningItemNumber']=number
    numbers=[r['inputs']['learning_path'].get('learningItemNumber') for r in originals if r['inputs']['learning_path'].get('learningItemNumber')]
    creation.require(len(numbers)==len(set(numbers)),'Corrected numbers must be unique within the batch')
    members=[collect_member(r,project,reads) for r in originals]
    schema,_=reads.loader();planned=aggregate([e['foundations']['creation']['rows'] for _,e in members]);rows=[];sections=[]
    for name,values in planned.items():
        headers=tuple(dict.fromkeys(k for row in values for k in row));data=tuple(tuple(str(r.get(k,'')) for k in headers) for r in values)
        rows.append((name,headers,data));sections.append(core.metadata.SourceSection(name,headers))
    core.metadata.validate_source_sections(tuple(sections),schema)
    member=core.Member('learningPaths.dat',rows=tuple(rows));load=core.Load(core.loader.timestamped_archive_name(source.name),(source.name,),members=(member,),account=core.loader.UCM_DOCUMENT_ACCOUNT)
    return (load,),[],[schema],Owner(originals,members,project,reads,schema)
