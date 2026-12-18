"""Combined community create plan/resolve/prepare/verify; core owns writes."""
import argparse
from copy import deepcopy
import json
from pathlib import Path

import community_combined_create_contract as C
import community_combined_create_resolver as R
import community_association_workflow as W
import community_association_operations as A
import community_parent_completion as completion
import community_parent_proposal as P
import community_create_handoff as H
import community_combined_create_readback as readback


def initialize_file(value, output):
    """Exclusive first write; reinitialization preserves the exact stored key."""
    output = Path(output)
    if output.exists():
        retained = C.normalize(H.read_json(output))
        P.require(C.generated(retained), 'Destination is not an initialized generated request.')
        supplied = deepcopy(value)
        P.require(isinstance(supplied, dict) and isinstance(supplied.get('parent'), dict), 'Supply a parent object.')
        supplied['parent'].setdefault('import_key', retained['parent']['import_key'])
        P.require(C.normalize(supplied) == retained, 'Initialized destination has different intent; preserve it and choose a new output.')
        return retained
    result = C.initialize(value)
    W.save(output, result)
    return result


def comparable(result):
    parent = result['parent'] or {}
    return {'request': result['request'], 'mapping': result['mapping'], 'rows': result['rows'],
            'readback_baseline': result.get('readback_baseline'), 'binding': result['binding'], 'source': result['source_fingerprint'],
            'parent': {k: parent.get(k) for k in ('status','loader_fields','intended_fields','creator_person_id',
                         'state_fingerprint','metadata_fingerprint','describe_fingerprint')},
            'authorization': parent.get('authorization',{}).get('request')}


def prepare(proposal, project, output, provider, runner=H.run_preflight):
    raise ValueError('File-based load handoff is retired. Use catalog_import.py with an existing native source and community_relationship_session.combined in the same interactive session. Saved previews cannot authorize execution.')
    W.intact(proposal); W.fresh(proposal)
    P.require(proposal['status']=='ready_for_preparation' and proposal['task']==provider.task,
              'Combined request is not ready for this task.')
    request = proposal['request']
    dated = lambda row: any(row.get(k) for k in ('featured_start', 'featured_end'))
    P.require(not dated(request['parent']['inputs']) and not any(dated(row) for row in request['rows']),
              'Combined creation with feature dates is not enabled. Use the staged workbook route: '
              'create parent, verify, add children, verify, then feature children.')
    project = Path(project).resolve(strict=True); output = Path(output).resolve()
    P.require(H.inside(project,R.O.R.REPO/'project') and H.inside(output,project) and not output.exists()
              and Path(provider.project).resolve()==project, 'Use a new directory in the selected project.')
    binding = W.binding(project,provider); context,task = W.task_context(project,provider.task)
    context_sha = H.digest(context)
    P.require(proposal['source_fingerprint']==R.source_fingerprint(provider.task),'Sources changed; resolve again.')
    fresh = R.resolve(proposal['request'],provider)
    P.require(fresh['status']=='ready_for_preparation' and comparable(fresh)==comparable(proposal),
              'Current identities, permission, payload or registration changed; review fresh resolution.', 'approval blocker')
    fields = fresh['parent']['loader_fields']
    selected = [r for r in fresh['rows'] if r['status'] == 'resolved']
    targets = [r['target'] for r in selected]
    dates = [r.get('featured_fields', {}) for r in selected]
    dat = C.serialize(fields, targets, dates)
    C.validate_dat(dat, fields, targets, dates)
    loader = H.shared('combined_core_loader','core/data-loader/scripts/upload_and_initiate.py')
    hook = H.shared('combined_core_hook','core/data-loader/task-hook/scripts/task_hook.py')
    plan = hook.data_load(context,task['task_name'],task['sequence'],False)
    P.require(plan['taskValidation'].get('taskValidationStatus')=='ready','Task rules are not ready.')
    results=[]
    allowed={'ora_input_validation.md','ora_dependency_readiness.md','ora_reference_lookups.md',
             'ora_defaulting_rules.md','ora_design_enforcement.md','ora_error_handling.md'}
    for rule in plan['taskValidation']['ruleResources']:
        name=rule['file']
        P.require(name in allowed and 'combined-community-create-contract.md' in (R.O.AREA/provider.task/'ora-resource'/name).read_text(),
                  'Task rule lacks combined workflow coverage.')
        results.append({'source':name,'status':'passed','changes':[], 'issues':[{'severity':'info',
            'message':'One new parent and all included existing targets resolved; exact staged LOCAL/PARENT mapping assessed. Live nested-create acceptance remains pending.'}]})
    output.mkdir(parents=True,mode=0o700)
    source=output/'learningCommunities.dat';source.write_bytes(dat)
    config=output/'run.properties';config.write_text('runID='+provider.runbook_ref+'\n')
    envelope=output/'shared-preflight.json';runner(source,envelope,config,180)
    env=loader.load_preflight_envelope(envelope)
    P.require(env.get('taskRouted') is True and env.get('mappingComplete') is True and env.get('host')==provider.host
              and env.get('environment')==provider.environment and str(env.get('runID'))==provider.runbook_ref,
              'Core preflight or target binding is incomplete.')
    archive=Path(env.get('approvedArtifactPath','')).resolve()
    P.require(H.inside(archive,output) and archive.is_file() and H.digest(archive)==env.get('archiveSha256')
              and source.read_bytes()==dat and loader.prepare_archive(source).content==archive.read_bytes(),
              'Combined archive differs from reviewed parent/children.')
    # Reassess existing evidence without refreshing it after core preparation.
    auth=fresh['parent']['authorization']
    assessment=R.O.preflight.assess(auth['request'],deepcopy(auth['evidence']))
    P.require(not [b for b in assessment['blockers'] if b['requirement']!='final_artifact'],
              'Creation authorization expired or became incomplete before preview.')
    frozen={p:H.digest(p) for p in (source,config,envelope,archive,context)}
    final={'archivePath':str(archive),'archiveSha256':H.digest(archive),'businessObject':C.ROOT,
           'restAction':'POST','taskCode':task['task_code'],'environment':provider.environment,'host':provider.host,
           'runID':provider.runbook_ref,'intendedFields':fields,'combinedCommunityProposal':fresh,
           'operation':'create_with_associations','writeEligible':False}
    preview=hook.build_data_load_preview({'taskContextPath':str(context),'taskName':task['task_name'],
            'sequence':task['sequence'],'finalData':final,'ruleResults':results})['preview']
    P.require(all(H.digest(p)==h for p,h in frozen.items()) and H.digest(context)==context_sha
              and W.binding(project,provider)==binding and R.source_fingerprint(provider.task)==fresh['source_fingerprint'],
              'Artifacts, source or Run Book changed during preparation.')
    W.fresh(fresh)
    result=W.sealed({'status':'awaiting_exact_load_approval','workflow':'combined_community_create','task':provider.task,
        'approval':None,'write_eligible':False,'proposal':fresh,'loader':preview,'runbook':binding,
        'archivePath':str(archive),'archiveSha256':H.digest(archive),'sharedPreflightPath':str(envelope),
        'runConfigPath':str(config),'monitoring':{'interval_seconds':30,'budget_seconds':1800},
        'next_step':'Core exact-artifact approval and submission once; monitor receipt, then verify parent and every association.'})
    W.save(output/'combined-community-preview.json',result)
    return result


def verify(preview,project,provider):
    W.intact(preview);P.require(preview.get('workflow')=='combined_community_create' and preview['task']==provider.task,'Wrong verification workflow/task.')
    P.require(W.binding(Path(project).resolve(),provider)==preview['runbook'],'Readback target changed.')
    proposal=preview['proposal'];W.intact(proposal)
    P.require(proposal['binding']=={k:getattr(provider,k) for k in ('host','environment','runbook_ref')},'Wrong readback environment.')
    reconciliation = {}
    if C.generated(proposal['request']):
        parent, reconciliation = readback.reconcile(proposal, provider)
        if parent is None:
            return reconciliation
        A.V.authorize(provider,provider.task,parent['learningItemNumber'])
    else:
        number=proposal['request']['parent']['number']
        A.V.authorize(provider,provider.task,number)
        parent=A.O.find(provider,{'number':number})
    identity={'id':str(parent['learningItemId']),'number':parent['learningItemNumber']}
    parent_result=completion.assess_parent(proposal['parent'],identity,parent,provider)
    parent_path=A.O.safe_link(A.O.returned_link(parent,'self'),provider.host)
    collection=A.V.safe_path(A.O.returned_link(parent,'child',C.CHILD),provider.host,parent_path+'/child/'+C.CHILD)
    links=provider.pages(collection)
    P.require(all(isinstance(x,dict) and x.get('learningItemId') is not None and x.get('learningItemNumber') for x in links),
              'Incomplete association readback.','catalog mismatch')
    results=[];expected=set()
    for row in proposal['rows']:
        if row['status']!='resolved':
            results.append({'row_id':row['row_id'],'status':row['status']});continue
        target=row['target'];key=(str(target['learningItemId']),target['learningItemNumber']);expected.add(key)
        candidates=[x for x in links if str(x['learningItemId'])==key[0] or x['learningItemNumber']==key[1]]
        exact=len(candidates)==1 and (str(candidates[0]['learningItemId']),candidates[0]['learningItemNumber'])==key
        dates_ok = exact and all(candidates[0].get(k) == v for k, v in row.get('featured_fields', {}).items())
        try:
            current=provider.find_target(row['request_row'])
            preserved=all(str(current.get(k))==str(target.get(k)) for k in A.IDENTITY)
            if 'retained_target_links' in row:
                current_links=provider.topic_links(current)
                preserved=preserved and all(link in current_links for link in row['retained_target_links'])
            results.append({'row_id':row['row_id'],'association_verified':exact,'target_preserved':preserved,
                            'feature_dates_verified': dates_ok,
                            'status':'verified' if exact and preserved and dates_ok else 'failed_verification'})
        except (P.ContractError,R.O.R.ResolutionError) as exc:
            results.append({'row_id':row['row_id'],'status':'unverified','association_verified':exact,
                            'failure_class':exc.failure_class,'message':str(exc)})
    unexpected=[{'learningItemId':str(x['learningItemId']),'learningItemNumber':x['learningItemNumber']} for x in links
                if (str(x['learningItemId']),x['learningItemNumber']) not in expected]
    complete=parent_result['status']=='business_state_verified' and not unexpected and all(r['status'] in ('verified','defer','exclude') for r in results)
    return {'status':'state_verified' if complete else 'partial','parent':parent_result,'rows':results,
            'unexpected_associations':unexpected,'load_correlation':'unverified' if reconciliation else 'not_asserted','external_mutations':False, **reconciliation,
            'next_step':'Combine with the exact core load receipt; never replay parent creation automatically.'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('initialize','plan','resolve','prepare','verify'))
    parser.add_argument('--input',type=Path,required=True);parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--project-root',type=Path,required=True)
    args=parser.parse_args();project=args.project_root.resolve();result=None
    try:
        P.require(H.inside(project,R.O.R.REPO/'project') and project.is_dir(),'Use an existing repository project.')
        P.require(H.inside(args.input,project) and H.inside(args.output,project)
                  and (args.action=='initialize' or not args.output.exists()),
                  'Use project-local input and a new output path.')
        data=H.read_json(args.input)
        if args.action=='initialize':
            initialize_file(data,args.output)
            result={'status':'initialized','write_eligible':False}
        elif args.action=='plan':
            result={'status':'planned','request':C.normalize(data),'write_eligible':False}
            if C.generated(result['request']):
                result['execution_prerequisites'] = [{'status':'unverified','message':'Fresh TopicImportKey template/mapping checks, scoped deployment evidence when API projections are incomplete, and a complete readback baseline are required.'}]
        else:
            provider=R.Provider(project,data['task'])
            W.binding(project,provider);W.task_context(project,provider.task)
            if args.action=='resolve':result=R.resolve(data,provider)
            elif args.action=='prepare':result=prepare(data,project,args.output,provider)
            else:result=verify(data,project,provider)
        if args.action not in ('initialize','prepare'):W.save(args.output,result)
        W.record_run(project,'combined_create_'+args.action,result['status'],[args.output])
        print(json.dumps({'status':result['status'],'output':str(args.output),'write_eligible':False}))
        return 2 if result['status'] in ('blocked','partial','reconciliation_required') else 0
    except Exception as exc:
        message=str(exc) if isinstance(exc,(P.ContractError,R.O.R.ResolutionError)) else 'Workflow failed; inspect input/provider/artifact persistence.'
        error={'status':'blocked','failure_class':getattr(exc,'failure_class','artifact persistence' if isinstance(exc,OSError) else 'input_validation'),'message':message,'external_mutations':False}
        if project.is_dir() and H.inside(project,R.O.R.REPO/'project'):W.record_run(project,'combined_create_'+args.action,'blocked',failure_class=error['failure_class'],message=message)
        print(json.dumps(error));return 2


if __name__=='__main__':raise SystemExit(main())
