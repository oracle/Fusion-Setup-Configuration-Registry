"""Separate retained Core Data Loader session for Private Events associations."""
from copy import deepcopy
import json
from catalog_access import validate_envelope, binding
from community_create_handoff import shared,REPO
import event_capture as capture
import event_audience as audience
from event_load_session import LiveSession as ParentSession, MESSAGES


def revalidate(reads, request, evidence, *, now=None):
    """Compare fresh owner reads before submission; never renew captured evidence."""
    fact=evidence.get('foundations',{}).get('learner_audience',{})
    if not validate_envelope(request,evidence,now):
        raise ValueError('EVT-AUDIENCE: expired validation; prepare a fresh session')
    expected(request,fact,now)
    current=audience.collect(request,evidence,reads,now)
    if audience.assess(request,current,now)['status']!='satisfied':
        raise ValueError('EVT-AUDIENCE: current owner checks failed; reconcile before submission')
    # Ignore REST transport context and audit timestamps only. Business URLs,
    # descriptions, identifiers, policies and complete activity sets must match.
    def business(value):
        if isinstance(value,dict):
            return {k:business(v) for k,v in value.items() if k not in
                    ('@context','links','CreationDate','LastUpdateDate','CreatedBy','LastUpdatedBy',
                     'creationDate','lastUpdateDate','createdBy','lastUpdatedBy')}
        if isinstance(value,list):
            return sorted((business(v) for v in value),key=lambda v:json.dumps(v,sort_keys=True))
        return value
    for key in ('rows','metadata','parent_snapshot'):
        if business(current.get(key))!=business(fact.get(key)):
            raise ValueError('EVT-AUDIENCE: parent, activities, selections or registration changed; refresh validation')


def expected(request,fact,now=None):
    if (request.get('phase')!='audience' or request.get('operation')!='create'
            or audience.assess(request,fact,now)['status']!='satisfied'):
        raise ValueError('EVT-AUDIENCE: qualified fresh separate association proposal required')
    parent=fact['parent_snapshot']['parent']
    if (str(parent['learningItemId'])!=str(request.get('object_id'))
            or parent.get('learningItemNumber')!=request.get('object_key')
            or parent.get('learningItemVisibility')!='PRIVATE'
            or parent.get('learningItemStatus')!='ORA_DRAFT'):
        raise ValueError('EVT-AUDIENCE: persisted parent identity changed')
    return [{'learningItemId':str(parent['learningItemId']),'learningItemType':'ORA_ELEARNING',
             'sourceType':row['sourceType'],'sourceTypeId':str(row['sourceTypeId']),'RestAction':'POST'}
            for row in fact['rows']]


def evaluate(request,evidence,event,now=None):
    fact=evidence.get('foundations',{}).get('learner_audience',{})
    if (not validate_envelope(request,evidence,now)
            or audience.assess(request,fact,now)['status']!='satisfied'
            or fact.get('metadata',{}).get('status')!='qualified'):
        raise ValueError('EVT-AUDIENCE: current access, identity, registration and parent evidence required')
    wanted=expected(request,fact,now)
    actual=[]
    registered=evidence.get('audience_source_headers',[])
    if not audience.FIELDS|{'RestAction'}<=set(registered):
        raise ValueError('EVT-AUDIENCE: current complete source headers required')
    for section in capture.sections(event):
        headers=section.get('headers',[]); rows=section.get('rows',[])
        if (section.get('discriminator')!=audience.ROOT or len(headers)!=len(set(headers))
                or not set(headers)<=set(registered)
                or section.get('directives',['MERGE']*len(rows))!=['MERGE']*len(rows)):
            raise ValueError('EVT-AUDIENCE: only exact registered association MERGE rows allowed')
        for row in rows:
            if len(row)!=len(headers) or any(not isinstance(v,str) or any(c in v for c in '|\r\n\x00') for v in row):
                raise ValueError('EVT-AUDIENCE: malformed captured association')
            actual.append({k:v for k,v in zip(headers,row) if v!=''})
    canonical=lambda rows:sorted(json.dumps(row,sort_keys=True) for row in rows)
    if not wanted or canonical(actual)!=canonical(wanted):
        raise ValueError('EVT-AUDIENCE: changed, duplicate, missing or wrong-parent captured rows')
    core=shared('event_audience_task_rules','core/data-loader/task-validator/scripts/task_rule_execution.py')
    plan=core.resolve_task_rules(repository_root=REPO,skill_path=capture.SKILL,task_name='Manage Events',task_code=capture.TASK)
    if any(event['taskValidation'].get(k)!=plan.get(k) for k in ('taskCode','taskName','skillPath','ruleResources')):
        raise ValueError('EVT-AUDIENCE: current Events task binding required')
    rules=[]
    for resource in plan['ruleResources']:
        if resource['file'] not in MESSAGES:raise ValueError('EVT-AUDIENCE: new task rule needs evaluation')
        rules.append({'source':resource['file'],'status':'passed','changes':[],
          'issues':[{'severity':'info','message':'Exact Private Event audience, source identity, access, generated fields and captured POST rows validated.'}]})
    return {'ruleResults':rules,'report':{'checks':[],'warnings':[]},'write_eligible':False}


class LiveSession(ParentSession):
    evaluate=staticmethod(evaluate)

    def business_summary(self,handle,*,now=None):
        self.require(handle,'previewed')
        fact=self.evidence['foundations']['learner_audience']
        return {'operation':'create_audience','event_number':self.request['object_key'],
                'event_id':self.request['object_id'],
                'audiences':deepcopy(fact['rows']),
                'impact':'Grant learner visibility to these people/groups only; no enrollment or activation.'}


def prepare_request(request,submission,verification,*,now=None):
    """Advance a verified new Private Draft; never reconstruct a Core approval.

    verification is produced by the host's receipt-correlated terminal result
    and independent parent/activity readback, never by workbook input.
    """
    if (request.get('task')!='manage-events' or request.get('operation')!='create'
            or request.get('phase')=='audience'
            or request.get('inputs',{}).get('event',{}).get('learningItemVisibility')!='PRIVATE'
            or submission.get('source')!='event_load_session.LiveSession.accept'
            or submission.get('binding')!=binding(request)
            or submission.get('row_id')!=request.get('row_id')
            or submission.get('operation')!='create'
            or not submission.get('receipt')
            or not validate_envelope(request,verification,now)
            or verification.get('setup_receipt')!=submission['receipt']
            or verification.get('load_outcome')!='terminal_success'
            or verification.get('readback_status')!='verified'
            or verification.get('expected_status')!='ORA_DRAFT'
            or not verification.get('evidence_ref')):
        raise ValueError('EVT-AUDIENCE: receipt-correlated successful new Private Draft required')
    from catalog_audience_reads import numeric_id
    number=verification.get('event_number')
    if not isinstance(number,str) or not number.isalnum():
        raise ValueError('EVT-AUDIENCE: exact returned parent number required')
    prepared=deepcopy(request)
    prepared.update(phase='audience',object_key=number,
                    object_id=str(numeric_id(verification.get('event_id'))),
                    row_id=request['row_id']+'-audience')
    prepared['parent_creation_receipt']=deepcopy(submission['receipt'])
    return prepared


def collect(request,project,*,properties,token_cache='auto'):
    if request.get('phase')!='audience' or request.get('operation')!='create':
        raise ValueError('EVT-AUDIENCE: separate new-event audience phase required')
    from catalog_identity import collect as identity
    from catalog_foundations import FoundationReads
    request,evidence=identity(request,properties=properties,token_cache=token_cache,no_proxy=True)
    reads=FoundationReads(project,'manage-events',properties=properties,token_cache=token_cache)
    fact=audience.collect(request,evidence,reads)
    evidence.setdefault('foundations',{})['learner_audience']=fact
    schema,registration=reads.audience_loader()
    # Reject metadata drift between owner qualification and source preparation.
    desc=reads.get(audience.PATH+'/describe')
    current=audience.inspect(schema,registration,desc)
    if current!=fact['metadata']:raise ValueError('EVT-AUDIENCE: schema changed during preparation')
    evidence['audience_source_headers']=list(schema.sections_by_discriminator[audience.ROOT].attribute_names)
    return request,evidence,schema


def write_source(request,evidence,schema,path):
    fact=evidence['foundations']['learner_audience']
    rows=expected(request,fact)
    headers=('learningItemId','learningItemType','sourceType','sourceTypeId','RestAction')
    if not set(headers)<=set(schema.sections_by_discriminator[audience.ROOT].attribute_names):
        raise ValueError('EVT-AUDIENCE: association fields no longer registered')
    writer=shared('event_audience_core_workbook','pillars/hcm/learning-management/learning-catalog/manage-events/scripts/event_workbook_adapter.py')
    writer.write_sample_workbook(schema,{audience.ROOT:(headers,[tuple(row[k] for k in headers) for row in rows])},path)
