"""Single or multi-CAP person additions over one captured Core session.

Plans contain private person selections. Keep them in memory/private storage;
only ruleResults go to Core. No helper approves, uploads or retries a load.
"""
from copy import deepcopy
from pathlib import Path
import sys
import cap_contributor_loader as L
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'learning-management-common/scripts'))
import catalog_session_rules as S
SLUG='manage-catalog-administration-profiles'
MAX_PROFILES=20
MAX_ROWS=L.validation.MAX_PEOPLE  # Preserve the contributor route's per-load bound.


def _selection(request, *, project_root, privileges, config, run_id):
    read,rows=L.request_rows(request)
    project,_=L.person.binding(project_root,read)
    L.privilege_check(privileges,read)
    L.require(config['host']==read['host'] and config['environment']==read['environment'],'CAP target differs.')
    guard=L.common._shared_module('cap_session_contributor_guard','core/runbook/scripts/runbook_guard.py')
    bound=guard.require_project_runbook(project)
    L.require(bound['serverUrl']==read['host'] and str(bound['workerJourneyId'])==str(run_id),'Run Book differs.')
    observed=[L.person.inspect(r) for r in rows]
    L.require(all(o['status'] in {'no_op','ready_for_preparation'} for o in observed),'Person unresolved.')
    L.require(all(all(o[k]==observed[0][k] for k in ('baseline','criteria','canonicalKey')) for o in observed),'Parent/criteria changed.')
    ids=list(dict.fromkeys(o['person']['PersonId'] for o in observed if o['status']!='no_op'))
    people=list(dict.fromkeys(o['person']['PersonId'] for o in observed))
    L.validation._identity(read['number'],observed[0]['canonicalKey'],people)
    expected=[{'RestAction':'POST','sourceType':'ORA_PERSON','sourceId':pid,'learningCatalogProfileNumber':read['number']} for pid in ids]
    return {'request':deepcopy(read),'observations':observed,'personIds':people,'rows':expected,
            'number':read['number'],'new_count':len(ids),'existing_count':len(people)-len(ids)}, project


def batch_plan(requests, *, project_root, privileges, schema, config, run_id):
    """Resolve all selected parents/people; retain exact per-parent associations.

    Each privilege assessment belongs to the request at the same list position.
    Repeated parent entries are rejected instead of silently merging evidence.
    Identical people on different CAPs are separate intended associations.
    """
    L.require(isinstance(requests,list) and 1<=len(requests)<=MAX_PROFILES,
              'Select one to twenty existing CAP requests; no automatic splitting.')
    L.require(isinstance(privileges,list) and len(privileges)==len(requests),
              'Each CAP needs its own privilege assessment.')
    L.validation.qualify_schema(schema)
    profiles=[];numbers=set();project=None
    for request,privilege in zip(requests,privileges):
        selected,current=_selection(request,project_root=project_root,privileges=privilege,config=config,run_id=run_id)
        L.require(selected['number'] not in numbers,'Duplicate CAP requests; resolve each parent once.')
        L.require(project is None or current==project,'Contributor projects differ.')
        project=current
        numbers.add(selected['number']);profiles.append(selected)
    rows=[row for profile in profiles for row in profile['rows']]
    L.require(len(rows)<=MAX_ROWS,'Contributor batch exceeds twenty new rows; revise scope or explicitly partition.')
    return {'status':'ready_for_staging' if rows else 'no_changes','write_eligible':False,
            'binding':{'host':config['host'],'environment':config['environment'],'runbook_ref':str(run_id)},
            'profiles':profiles,'profile_count':len(profiles),'row_count':len(rows),
            'existing_count':sum(p['existing_count'] for p in profiles),
            'sections':[{'discriminator':L.validation.CHILD,'headers':list(L.validation.FIELDS),
                         'rows':[[row[h] for h in L.validation.FIELDS] for row in rows]}] if rows else [],
            'automatic_retry':False}


def _stable(plan):
    # observedAt is a new read time, not parent/person drift. Compare the same
    # business facts used by the established single-parent evaluator.
    return [(p['request'],[{k:o.get(k) for k in ('status','baseline','criteria','canonicalKey','person')}
                          for o in p['observations']]) for p in plan['profiles']]


def _results(plan):
    evaluated=set();results=[]
    for r in plan['ruleResources']:
        covered=[n['id'] for n in r['nodes'] if n['id'] in L.NODES];evaluated.update(covered)
        results.append({'source':r['file'],'status':'passed' if covered else 'not_applicable','changes':[],
            'issues':[{'severity':'info','message':'Evaluated: '+', '.join(covered)}] if covered else []})
    L.require(evaluated==set(L.NODES),'Contributor rule coverage incomplete.')
    return {'ruleResults':results,'write_eligible':False,'status':'ready_for_session_preview'}


def evaluate_batch(event, *, requests, project_root, privileges, schema, config, run_id):
    """Validate every parent before one combined Core preview and approval."""
    rules=S.task_plan(event,SLUG)
    args=dict(project_root=project_root,privileges=privileges,schema=schema,config=config,run_id=run_id)
    selected=batch_plan(requests,**args)
    L.require(selected['row_count'],'No contributor changes; cancel without load.')
    expected=[row for profile in selected['profiles'] for row in profile['rows']]
    S.compare(event,SLUG,[(L.validation.CHILD,expected)])
    latest=batch_plan(requests,**args)
    L.require(_stable(selected)==_stable(latest),'Contributor selection or parent state changed.')
    return {**_results(rules),'profile_count':selected['profile_count'],'row_count':selected['row_count'],
            'existing_count':selected['existing_count'],'readback_required':True,'automatic_retry':False,
            'profile_results':[{'number':p['number'],'new_count':p['new_count'],'existing_count':p['existing_count']}
                               for p in selected['profiles']],
            'verification_selection':selected}


def evaluate(event, *, request, project_root, privileges, schema, config, run_id):
    result=evaluate_batch(event,requests=[request],project_root=project_root,privileges=[privileges],
                          schema=schema,config=config,run_id=run_id)
    return {k:result[k] for k in ('ruleResults','write_eligible','status')}


def verify_batch(selection, *, project_root, get=None):
    """Independent counts per CAP after monitoring the shared receipt.

    selection is the private verification_selection returned by evaluate_batch,
    not a preview or approval. Aggregate loader success never proves membership.
    A failed read preserves the other CAP results and never triggers a write.
    """
    import cap_contributor_verification as verification
    results=[]
    for profile in selection['profiles']:
        try:
            result=verification.observe_selection(profile['request'],profile['personIds'],
                profile['observations'][0],project_root=project_root,get=get)
        except Exception:
            # Owner exceptions may contain selectors or person details.
            result={'status':'incomplete','writeEligible':False,
                    'message':'CAP contributor readback unavailable; reconcile the accepted receipt without replay.'}
        results.append({'number':profile['number'],'readback':result})
    complete=bool(results) and all(r['readback']['status']=='observed' for r in results)
    return {'status':'observed' if complete else 'incomplete','profiles':results,
            'load_verification':'separate_shared_receipt_required','automatic_retry':False,'write_eligible':False}
