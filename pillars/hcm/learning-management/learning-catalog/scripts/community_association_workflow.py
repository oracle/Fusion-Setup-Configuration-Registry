"""Governed association plan, resolve, prepare, submit-rest and verify commands."""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

import argparse
from copy import deepcopy
from datetime import datetime, timezone
import json
import re
from pathlib import Path
import uuid

import community_association_contract as C
import community_association_operations as A
import community_association_verification as V
import community_create_handoff as H
from community_parent_proposal import require, fingerprint


def save(path,value):
    with Path(path).open('x',encoding='utf-8') as stream:json.dump(value,stream,indent=2);stream.write('\n')


def sealed(value):
    return {**value,'fingerprint':fingerprint(value)}


def intact(value):
    require(value.get('fingerprint')==fingerprint({k:v for k,v in value.items() if k!='fingerprint'}),'Artifact changed; prepare and approve again.','approval blocker')


def fresh(row):
    now=datetime.now(timezone.utc)
    try:start,end=(datetime.fromisoformat(row[k]) for k in ('checked_at','expires_at'))
    except (KeyError,ValueError,TypeError):require(False,'Invalid evidence timestamps.')
    require(start.tzinfo and end.tzinfo and start<=now<end and (end-start).total_seconds()<=300,'Association evidence expired; resolve again.','approval blocker')


def payload(row):
    if row['operation']=='add':
        if row.get('request_row', {}).get('add_by') == 'number':
            return {'method':'POST','path':row['collection_path'],
                    'headers':{'REST-Framework-Version':'9','Content-Type':'application/json'},
                    'body':{'learningItemNumber':row['target']['learningItemNumber']}}
        return {'method':'POST','path':row['collection_path'],'headers':{'REST-Framework-Version':'9','Content-Type':'application/json','Effective-Of':'RangeMode=UPDATE'},
                'body':{'learningItemId':int(row['target']['learningItemId'])}}
    if row['operation']=='feature':
        return {'method':'PATCH','path':row['item_path'],'headers':{'REST-Framework-Version':'9','Content-Type':'application/json','Effective-Of':'RangeMode=UPDATE'},'body':row['featured_fields']}
    return {'method':'DELETE','path':row['item_path'],'headers':{'REST-Framework-Version':'9','Effective-Of':'RangeMode=DELETE_CHANGES'},'body':None}


def equivalent(old,new):
    for field in ('status','state_fingerprint','manager_fingerprint','source_fingerprint','binding','describe_fingerprint'):
        require(old.get(field)==new.get(field),'Current state, identity, sources or metadata changed; reprepare.','approval blocker')
    require(old['request']==new['request'] and old['capability']['route']==new['capability']['route']
            and old['capability']['metadata_fingerprint']==new['capability']['metadata_fingerprint']
            and payload(old)==payload(new),'Request, route or payload changed; reprepare.','approval blocker')
    if old['capability']['route']=='data_loader':require(C.loader_dat(old)==C.loader_dat(new),'Child serialization changed.','approval blocker')


def binding(project,provider):
    guard=H.shared('association_runbook_guard','core/runbook/scripts/runbook_guard.py')
    value=guard.require_project_runbook(project)
    require(guard.server_identity(provider.host)==value['serverUrl'] and str(value['workerJourneyId'])==provider.runbook_ref,'Run Book target mismatch.')
    return value


def task_context(project,task):
    context=project/'artifacts/shared/runbook/current/task-context.json'
    doc=H.read_json(context);name,code,_=A.O.R.TASKS[task]
    rows=[r for r in doc.get('tasks',[]) if r.get('task_name')==name and r.get('task_code')==code]
    require(len(rows)==1 and type(rows[0].get('sequence')) is int and rows[0]['sequence']>0,'Canonical context must select the exact community task.')
    require((A.O.R.REPO/rows[0].get('skill_path','')).resolve() in (A.O.AREA/task,A.O.AREA/task/'SKILL.md'),'Wrong task skill binding.')
    return context,rows[0]



def rule_results(plan, task, row):
    """Report only implemented association validation, never execution success."""
    require(row['status']=='ready_for_preparation', 'Association checks are incomplete.')
    messages = {
        'ora_input_validation.md': 'Exact parent/target selectors, task subtype, supported owner, operation and stable row validated; parent definition is unchanged.',
        'ora_dependency_readiness.md': 'Existing Active parent/target, active manager, functional and object scope plus exact relationship-operation access assessed; loader access assessed for loader route.',
        'ora_reference_lookups.md': 'Complete association list and owner-returned identities/links resolved; canonical Describe and current loader registration/mapping assessed.',
        'ora_defaulting_rules.md': 'No parent defaults or profile changes applied. Only validated explicit child action, parent/target keys and approved date-header mapping serialized.',
        'ora_design_enforcement.md': 'Duplicate/no-op, subtype, child-only mapping, manager preservation, exact removal mapping and unchanged-state checks passed (including retained feature dates); preservation baseline captured.',
        'ora_error_handling.md': 'Validation-only result; exact artifact approval and external execution remain pending. Response acceptance and final state verification remain separate.'}
    results=[]
    for resource in plan['taskValidation']['ruleResources']:
        name=resource['file']
        require(name in messages, 'New task rules need association evaluator coverage; stop before approval.')
        source=A.O.AREA/task/'ora-resource'/name
        require('association-workflow.md' in source.read_text(), 'Task rule does not declare the association adapter.')
        results.append({'source':name,'status':'passed','changes':[],
                        'issues':[{'severity':'info','message':messages[name]}]})
    return results

def prepare(proposal,row_id,project,output,provider,runner=H.run_preflight):
    raise ValueError('File-based load handoff is retired. Use catalog_import.py with an existing native source and community_relationship_session.association in the same interactive session. Saved previews cannot authorize execution.')
    intact(proposal);request=proposal['request'];require(request['task']==provider.task,'Wrong provider task.')
    project=Path(project).resolve(strict=True);output=Path(output).resolve()
    require(Path(provider.project).resolve()==project and H.inside(project,A.O.R.REPO/'project') and H.inside(output,project) and not output.exists(),'Use a new selected-project directory.')
    rows=[r for r in proposal['rows'] if r['row_id']==row_id];require(len(rows)==1,'Select one exact row.')
    row=rows[0];require(row['status']=='ready_for_preparation','Selected row is not ready.')
    fresh(row);require(row['source_fingerprint']==A.source_fingerprint(request['task']),'Task sources changed; resolve again.')
    runbook=binding(project,provider);context,task=task_context(project,request['task']);context_hash=H.digest(context)
    updated=A.resolve_row(request,row['request_row'],provider);equivalent(row,updated)
    output.mkdir(mode=0o700,parents=True)
    preview={'schema_version':1,'task':request['task'],'request':request,'row':updated,'runbook':runbook,
             'task_context_sha256':context_hash,'approval_instance':uuid.uuid4().hex,'write_eligible':False,
             'route':updated['capability']['route'],'payload':payload(updated)}
    if preview['route']=='data_loader':
        source=output/'learningCommunities.dat';source.write_bytes(C.loader_dat(updated))
        config=output/'run.properties';config.write_text('runID='+provider.runbook_ref+'\n')
        envelope=output/'shared-preflight.json';runner(source,envelope,config,180)
        loader=H.shared('association_loader','core/data-loader/scripts/upload_and_initiate.py')
        env=loader.load_preflight_envelope(envelope);archive=Path(env.get('approvedArtifactPath','')).resolve()
        require(env.get('taskRouted') is True and env.get('mappingComplete') is True
                and env.get('host')==provider.host and env.get('environment')==provider.environment
                and str(env.get('runID'))==provider.runbook_ref,'Core preflight is incomplete or target changed.')
        require(H.inside(archive,output) and archive.is_file() and H.digest(archive)==env.get('archiveSha256')
                and source.read_bytes()==C.loader_dat(updated) and loader.prepare_archive(source).content==archive.read_bytes(), 'Child archive differs from validated source.')
        hook=H.shared('association_hook','core/data-loader/task-hook/scripts/task_hook.py')
        plan=hook.data_load(context,task['task_name'],task['sequence'],False)
        require(plan['taskValidation'].get('taskValidationStatus')=='ready','Task Hook registry is not ready.')
        results=rule_results(plan,request['task'],updated)
        final={'archiveSha256':H.digest(archive),'archivePath':str(archive),'businessObject':'learningCommunities',
               'restAction':'POST' if row['operation']=='add' else 'PATCH' if row['operation']=='feature' else 'DELETE','taskCode':task['task_code'],
               'environment':provider.environment,'host':provider.host,'runID':provider.runbook_ref,
               'associationPreview':deepcopy(preview),'intendedFields':updated['capability']['mapping']['columns']}
        frozen={p:H.digest(p) for p in (source,config,envelope,archive)}
        preview['loader']=hook.build_data_load_preview({'taskContextPath':str(context),'taskName':task['task_name'],
                   'sequence':task['sequence'],'finalData':final,'ruleResults':results})['preview']
        require(all(H.digest(p)==h for p,h in frozen.items()),'Core artifacts changed during task validation.')
        preview.update(archivePath=str(archive),archiveSha256=H.digest(archive),sharedPreflightPath=str(envelope),runConfigPath=str(config))
    require(binding(project,provider)==runbook and H.digest(context)==context_hash
            and A.source_fingerprint(request['task'])==row['source_fingerprint'],'Run Book, context or source changed during preparation.')
    final_row=A.resolve_row(request,row['request_row'],provider)
    equivalent(updated,final_row)
    fresh(final_row)
    preview=sealed(preview);save(output/'association-preview.json',preview)
    return {'status':'awaiting_exact_approval','route':preview['route'],'preview':str(output/'association-preview.json'),'fingerprint':preview['fingerprint'],'write_eligible':False}


def send_once(provider,request):
    """Existing core HTTP primitive, without the CLI's mutation retry loop."""
    client=H.shared('association_core_rest','core/fusion-api/rest-api-client/scripts/rest_client_common.py')
    props=learning_security.checked_properties(client.read_properties(A.O.R.REPO/'core/auth/fusionEnv.properties'))
    require(props['restBaseUrl'].rstrip('/')==provider.host and props['environment']==provider.environment,'Configured target changed.')
    token=client.get_access_token(props,token_cache='auto',open_browser=False,callback_timeout=25)
    try:
        content,headers,status=client.request_bytes(props,client.build_url(props,request['path'],{}),method=request['method'],
                       access_token=token,headers=request['headers'],json_body=request['body'],timeout=45)
    except client.FusionHttpError as exc:
        return exc.status_code,None
    try:body=json.loads(content) if content else None
    except (ValueError,UnicodeDecodeError):body=None
    return status,body


def submit_rest(preview,approved_digest,project,provider,sender=send_once):
    require(preview.get('row',{}).get('operation') != 'feature', 'Featuring uses Data Loader only.')
    intact(preview);require(approved_digest==preview['fingerprint'],'Exact preview approval required.','approval blocker')
    require(isinstance(preview.get('approval_instance'),str) and re.fullmatch(r'[0-9a-f]{32}',preview['approval_instance']), 'Invalid approval instance.', 'approval blocker')
    require(preview['route']=='direct_rest','Use core Data Loader approval/upload for this route.')
    project=Path(project).resolve(strict=True)
    require(Path(provider.project).resolve()==project and H.inside(project,A.O.R.REPO/'project'),'Wrong project.')
    require(provider.task==preview['task'],'Wrong task.')
    require(binding(project,provider)==preview['runbook'],'Active Run Book changed.')
    context,_=task_context(project,preview['task']);require(H.digest(context)==preview['task_context_sha256'],'Canonical task context changed.')
    row=preview['row'];fresh(row)
    require(row['source_fingerprint']==A.source_fingerprint(preview['task']) and payload(row)==preview['payload'],'Preview source/payload changed.')
    updated=A.resolve_row(preview['request'],row['request_row'],provider);equivalent(row,updated)
    require(updated['capability']['route']=='direct_rest','Route changed.')
    fresh(updated)
    require(binding(project,provider)==preview['runbook'] and H.digest(context)==preview['task_context_sha256']
            and A.source_fingerprint(preview['task'])==row['source_fingerprint'], 'Execution binding changed during assessment.', 'approval blocker')
    folder=project/'state/runs/community-association-attempts';folder.mkdir(parents=True,exist_ok=True)
    key=fingerprint({'host':provider.host,'runbook':provider.runbook_ref,'task':provider.task,'parent':row['parent']['learningItemId'],'target':row['target']['learningItemId']})
    lock=folder/(key+'.pending.json');attempt=folder/(preview['approval_instance']+'.attempt.json')
    require(not attempt.exists(),'This approved attempt was already dispatched; verify instead.','approval blocker')
    try:
        save(lock,{'status':'pending','approval_instance':preview['approval_instance'],'preview_fingerprint':preview['fingerprint']})
    except FileExistsError:
        require(False,'An unresolved attempt exists for this association; reconcile before submitting.','approval blocker')
    try:save(attempt,{'status':'dispatching','preview_fingerprint':preview['fingerprint'],'operation':row['operation']})
    except Exception:
        # No dispatch occurred. Keep lock conservative and report persistence failure.
        raise
    try:
        status,body=sender(provider,preview['payload']);receipt=C.response_summary(status,body,row)
    except Exception:
        receipt={'status':'outcome_unknown','retry_allowed':False,'message':'Dispatch may have reached Fusion; reconcile before any new request.'}
    receipt.update(preview_fingerprint=preview['fingerprint'],approval_instance=preview['approval_instance'],
                   environment=provider.environment,operation=row['operation'],row_id=row['row_id'])
    save(folder/(preview['approval_instance']+'.receipt.json'),receipt)
    # Pending pair lock is released only by successful exact state verification.
    return receipt


def verify(preview,project,provider, *, reconcile_attempt=True):
    intact(preview);require(provider.task==preview['task'],'Wrong verification task.')
    require(binding(Path(project).resolve(),provider)==preview['runbook'],'Readback target/Run Book changed.')
    row=preview['row'];observed=provider.inspect(preview['request'],row['request_row'])
    same=lambda a,b:all(str(a.get(k))==str(b.get(k)) for k in A.IDENTITY)
    checks={'parent_preserved':same(observed['parent'],row['parent']), 'target_preserved':same(observed['target'],row['target'])}
    rows=observed['associations'];matches=[r for r in rows if str(r.get('learningItemId'))==str(row['target']['learningItemId']) and r.get('learningItemNumber')==row['target']['learningItemNumber']]
    related=[r for r in rows if str(r.get('learningItemId'))==str(row['target']['learningItemId']) or r.get('learningItemNumber')==row['target']['learningItemNumber']]
    checks['association_effect']=len(matches)==len(related)==(0 if row['operation']=='remove' else 1)
    if row['operation']=='feature':
        checks['featured_dates']=len(matches)==1 and all(matches[0].get(k)==v for k,v in row['featured_fields'].items())
        checks['association_identity_preserved']=len(matches)==1 and all(str(matches[0].get(k))==str(row['association'].get(k)) for k in ('associationId','associationNumber'))
        checks['retained_featured_dates']=len(matches)==1 and all(matches[0].get(k)==row['association'].get(k) for k in ('featuredStartDate','featuredEndDate') if k not in row['featured_fields'])
    checks['unrelated_links_preserved']=all(any(V.matches(r,base) for r in rows) for base in row['retained_associations'])
    if 'target_retained' in row:
        checks['child_content_preserved'] = 'target_retained' in observed and all(
            any(V.matches(r, old) for r in observed['target_retained']) for old in row['target_retained'])
    status='state_verified' if all(checks.values()) else 'failed_verification'
    result={'status':status,'row_id':row['row_id'],'checks':checks,'load_correlation':'not_asserted','external_mutations':False}
    if status=='state_verified' and reconcile_attempt:
        folder=Path(project).resolve()/'state/runs/community-association-attempts'
        key=fingerprint({'host':provider.host,'runbook':provider.runbook_ref,'task':provider.task,'parent':row['parent']['learningItemId'],'target':row['target']['learningItemId']})
        lock=folder/(key+'.pending.json')
        if lock.exists():
            content=H.read_json(lock)
            if content.get('approval_instance')==preview['approval_instance'] and content.get('preview_fingerprint')==preview['fingerprint']:
                save(folder/(preview['approval_instance']+'.verified.json'),result);lock.unlink()
    return result



def record_run(project,stage,status,artifacts=(),failure_class=None,message=None):
    """Small durable diagnostic; never retain exception bodies or credentials."""
    folder=Path(project)/'state/runs/community-associations'
    folder.mkdir(parents=True,exist_ok=True)
    path=folder/(datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S')+'-'+uuid.uuid4().hex+'.json')
    save(path,{'status':status,'stage':stage,'failure_class':failure_class,'message':message,
               'checked_at':datetime.now(timezone.utc).isoformat(),'artifact_refs':[str(p) for p in artifacts],
               'recommended_action':'Inspect the exact result; reconcile uncertain attempts before any new approval.'
                                    if status in ('blocked','failed_verification','outcome_unknown','response_rejected') else 'Continue the declared workflow stage.'})
    return path

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('plan','resolve','prepare','submit-rest','verify'))
    for arg in ('input','output','project-root'):parser.add_argument('--'+arg,type=Path,required=True)
    parser.add_argument('--owner-evidence',type=Path);parser.add_argument('--row-id');parser.add_argument('--approved-preview')
    args=parser.parse_args()
    try:
        project=args.project_root.resolve(strict=True)
        require(H.inside(project,A.O.R.REPO/'project') and all(H.inside(p,project) for p in (args.input,args.output,args.owner_evidence) if p is not None),'Use project-owned paths.')
        require(not args.output.exists(),'Output already exists.')
        data=H.read_json(args.input)
        if args.action=='plan':result={'status':'planned','request':C.normalize(data),'write_eligible':False}
        else:
            task=data['task'] if args.action in ('resolve','submit-rest','verify') else data['request']['task']
            provider=A.Provider(project,task,H.read_json(args.owner_evidence) if args.owner_evidence else None)
            if args.action=='resolve':result=A.resolve(data,provider)
            elif args.action=='prepare':
                result=prepare(data,args.row_id,project,args.output,provider)
                result['run_record']=str(record_run(project,args.action,result['status'],[result['preview']]))
                print(json.dumps(result));return 0
            elif args.action=='submit-rest':result=submit_rest(data,args.approved_preview,project,provider)
            else:result=verify(data,project,provider)
        save(args.output,result)
        run=record_run(project,args.action,result['status'],[args.input,args.output])
        print(json.dumps({'status':result['status'],'output':str(args.output),'run_record':str(run)}))
        return 2 if result['status'] in ('blocked','failed_verification','outcome_unknown','response_rejected') else 0
    except Exception as exc:
        message=str(exc) if isinstance(exc,(A.O.ContractError,A.O.R.ResolutionError)) else 'Input, provider or persistence failure; no automatic mutation retry.'
        failure=getattr(exc,'failure_class','artifact persistence' if isinstance(exc,OSError) else 'input_validation')
        diagnostic={'status':'blocked','message':message,'failure_class':failure}
        try:
            if 'project' in locals() and H.inside(project,A.O.R.REPO/'project'):
                diagnostic['run_record']=str(record_run(project,args.action,'blocked',[],failure,message))
        except OSError:
            diagnostic['diagnostic_persistence']='failed'
        print(json.dumps(diagnostic));return 2

if __name__=='__main__':raise SystemExit(main())
