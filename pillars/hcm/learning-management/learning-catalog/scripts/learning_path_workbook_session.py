"""Translate friendly Path/Sections/Activities snapshots into unchanged Core rows.

No source rereads, temporary payload files, XLSX writer, DAT serialization or
mutation transport. Core's parser, LoadSession, preview and approval remain owners.
"""
from copy import deepcopy
from pathlib import Path
from hashlib import sha256

from catalog_access import fingerprint
from catalog_foundations import FoundationReads, collect
from catalog_preflight import assess
import learning_path_creation as creation
import learning_path_creation_session as handoff

BUSINESS_SHEETS = ('Path','Sections','Activities')
REFERENCE_SHEETS = {'Instructions','Examples','Change Instructions','Change Examples'}


def tables(core, source):
    """Use Core's own XLSX reader against its already captured SourceSnapshot."""
    book=core.xlsx._read_workbook(source,adf_rest_dates=True)
    visible=[sheet for sheet in book.sheets if sheet.state=='visible']
    if not visible or visible[0].title!='Path':return None
    names=[sheet.title for sheet in visible]
    creation.require(len(names)==len(set(names)),'Duplicate workbook sheet names')
    creation.require(set(BUSINESS_SHEETS)<=set(names),'Path, Sections and Activities sheets required')
    def records(sheet):
        rows=list(sheet.rows)
        creation.require(bool(rows),'Missing business headers: '+sheet.title)
        headers=list(rows[0])
        width=max([len(row) for row in rows]+[len(headers)])
        headers+=['']*(width-len(headers))
        while headers and not headers[-1] and all(len(row)<len(headers) or not row[len(headers)-1] for row in rows[1:]):headers.pop()
        creation.require(all(isinstance(h,str) and h.strip() for h in headers) and len(headers)==len(set(headers)),'Blank or duplicate business headers')
        result=[]
        for row in rows[1:]:
            if not any(value not in (None,'') for value in row):continue
            creation.require(not any(v not in (None,'') for v in row[len(headers):]),'Values outside business columns')
            values=list(row)+['']*max(0,len(headers)-len(row))
            result.append(dict(zip(headers,values)))
        return result
    result={}
    for sheet in visible:
        if sheet.title in BUSINESS_SHEETS:result[sheet.title]=records(sheet)
        elif sheet.title=='Changes':
            creation.require(not any(any(v not in (None,'') for v in row) for row in sheet.rows[1:]),'Separate create and change operations; Changes must be empty')
        else:creation.require(sheet.title in REFERENCE_SHEETS,'Unexpected visible source worksheet: '+sheet.title)
    return result


def project_root(task_context):
    path=Path(task_context).resolve()
    for parent in path.parents:
        if (parent/'state/project-state.json').is_file():return parent
    raise ValueError('LPT-WORKBOOK: selected task context must belong to an active project')


class CachedReads:
    def __init__(self,delegate):self.delegate=delegate;self.schema=None
    def __getattr__(self,name):return getattr(self.delegate,name)
    def loader(self):
        if self.schema is None:self.schema=self.delegate.loader()
        return self.schema
    def clear_schema(self):self.schema=None


def schema_signature(schema):
    return fingerprint({'components':schema.components,'attributes':schema.attributes,
                        'sections':{key:list(value.attribute_names) for key,value in schema.sections_by_discriminator.items()}})


class Owner:
    def __init__(self,request,project,reads,schema):
        self.request=deepcopy(request);self.project=project;self.reads=reads
        self.intent=fingerprint(self.request);self.schema_signature=schema_signature(schema)
        self.bound_request=None;self.evidence=None;self.event=None;self.validation=None

    def validate(self,event):
        event=deepcopy(event)
        for record in event.get('records',[]):
            for section in record.get('sections',[]):
                section['headers']=list(section['headers'])
                section['rows']=[list(row) for row in section['rows']]
        creation.require(fingerprint(self.request)==self.intent,'Business intent changed; restart Core validation')
        if self.validation is None:
            self.reads.clear_schema()
            request=handoff.bind_capture(self.request,event)
            request,evidence=collect(request,self.project,reader_factory=lambda *a,**k:self.reads,
                                     properties=self.reads.properties,token_cache=self.reads.token_cache)
            creation.require(schema_signature(self.reads.loader()[0])==self.schema_signature,'Loader schema changed after source preparation; restart the session')
            self.bound_request,self.evidence,self.event=request,evidence,deepcopy(event)
        self.validation=handoff.evaluate(self.bound_request,self.evidence,self.event)
        return self.validation


def prepare(core,source,args,config,run_id,plan,*,reader_factory=FoundationReads):
    import learning_path_bulk_workbook as customer
    rich=customer.read(core,source)
    if rich is not None:
        from learning_path_bulk_session import prepare as prepare_bulk
        return prepare_bulk(core,source,args,config,run_id,plan,rich,rich=True,reader_factory=reader_factory)
    creation.require(not getattr(args,'ignore_path_numbers',False),'Ignoring supplied numbers requires the customer Learning paths number column')
    business=tables(core,source)
    if business is None:return None
    creation.require(not getattr(args,'path_number_overrides',{}),'Path number corrections require the customer Learning paths number column')
    if len(business['Path'])>1:
        from learning_path_bulk_session import prepare as prepare_bulk
        return prepare_bulk(core,source,args,config,run_id,plan,business,reader_factory=reader_factory)
    creation.require(getattr(args,'business_object',None) in (None,'learningPaths'),'Business object override conflicts with the Learning Path workbook')
    creation.require(not any(getattr(args,k,False) for k in ('cx_import','cx_import_object_code','cx_import_high_volume_load')),'Friendly Learning Path input uses the standard registered loader route')
    creation.require(plan.get('taskCode')==handoff.TASK and plan.get('skillPath')==handoff.SKILL,'Exact Learning Paths task required')
    creation.require(not getattr(args,'mapping_edit',None),'Friendly workbook uses explicit task mappings; do not combine arbitrary mapping edits')
    project=project_root(args.task_context)
    reads=CachedReads(reader_factory(project,'manage-learning-paths',properties=args.properties,
                         token_cache=getattr(args,'token_cache',None)))
    creation.require(reads.host.rstrip('/')==config['host'].rstrip('/') and str(reads.runbook_ref)==str(run_id),'Selected workbook target differs from Core binding')
    request={'environment':reads.environment,'host':reads.host,'runbook_ref':reads.runbook_ref,
             'task':'manage-learning-paths','operation':'create','execution_route':'data_loader',
             'source_binding':sha256(source.content).hexdigest(),'scope':{},'inputs':{}}
    request=creation.normalize_business(request,business['Path'],business['Sections'],business['Activities'])
    request,evidence=collect(request,project,reader_factory=lambda *a,**k:reads,
                             properties=args.properties,token_cache=getattr(args,'token_cache',None))
    report=assess(request,evidence,stage='early')
    blockers=[check for check in report['blockers'] if check['requirement']!='final_artifact']
    creation.require(not blockers,'Business preflight unresolved: '+', '.join(check['requirement']+': '+check['next_action'] for check in blockers))
    planned=creation.assess(request,evidence['foundations'].get('creation'))
    creation.require(planned['status']=='satisfied',planned['reason'])
    schema,_=reads.loader()
    rows=[];sections=[]
    for name,values in planned['rows'].items():
        headers=tuple(values[0])
        creation.require(all(set(row)==set(headers) for row in values),'Unequal row schemas in one component')
        data=tuple(tuple(str(row[field]) for field in headers) for row in values)
        rows.append((name,headers,data));sections.append(core.metadata.SourceSection(name,headers))
    core.metadata.validate_source_sections(tuple(sections),schema)
    # Core retains these structured tuples, captures them for Task Hook, and
    # materializes Member/Load only after approval. Do not call serialize here.
    member=core.Member(schema.discriminator+'.dat',rows=tuple(rows))
    load=core.Load(core.loader.timestamped_archive_name(source.name),(source.name,),members=(member,),account=core.loader.UCM_DOCUMENT_ACCOUNT)
    return (load,),[],[schema],Owner(request,project,reads,schema)


def session_class(core):
    class BusinessSession(core.LoadSession):
        def handle(self,command):
            creation.require(isinstance(command,dict),'Core command must be an object')
            if command.get('command')=='rules':
                validation=self.learning_path_owner.validate(self.event())
                supplied=command.get('ruleResults')
                creation.require(supplied is None or supplied==validation['ruleResults'],'Task rules must match computed owner results')
                command={'command':'rules','ruleResults':validation['ruleResults']}
            elif command.get('command') in ('preview','approve'):
                creation.require(self.learning_path_owner.validation is not None,'Evaluate captured task rules before preview/approval')
                self.learning_path_owner.validate(self.learning_path_owner.event)
            response=super().handle(command)
            if command.get('command')=='rules':
                warnings=self.learning_path_owner.validation.get('report',{}).get('warnings',[])
                publisher_warnings=list(dict.fromkeys(w for w in warnings if w.startswith('Publisher ')))
                if publisher_warnings:response['learningWarnings']=publisher_warnings
            return response
        def release(self):
            super().release()
            if hasattr(self,'learning_path_owner'):self.learning_path_owner=None
    return BusinessSession
