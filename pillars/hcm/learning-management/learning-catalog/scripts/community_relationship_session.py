"""Session validation for existing association, combined and membership routes.

All live observations are obtained through the existing domain resolvers.
No generated payloads or saved approvals; user input is captured by core.
"""
from copy import deepcopy
from pathlib import Path
import sys
import community_association_workflow as A
import community_combined_create_workflow as B
import community_membership_live as M
from community_parent_proposal import require
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'learning-management-common/scripts'))
import catalog_session_rules as S

FILES=('ora_input_validation.md','ora_dependency_readiness.md','ora_reference_lookups.md',
       'ora_defaulting_rules.md','ora_design_enforcement.md','ora_error_handling.md')


def association(event, *, proposal, row_id, provider, refresh_observation=False):
    plan=S.task_plan(event,provider.task)
    A.intact(proposal)
    require(proposal['request']['task']==provider.task,'Wrong association task.')
    A.binding(Path(provider.project).resolve(),provider)
    selected=[r for r in proposal['rows'] if r['row_id']==row_id]
    require(len(selected)==1,'Select exactly one association row.')
    row=selected[0]
    # Larger addition plans can outlive the preparation observation. The
    # consolidated caller may reobserve it; every expected identity, state,
    # access and mapping comparison below still applies to the fresh read.
    if not refresh_observation:
        A.fresh(row)
    require(row['status']=='ready_for_preparation' and row['source_fingerprint']==A.A.source_fingerprint(provider.task),
            'Association state or source is stale.')
    fresh=A.A.resolve_row(proposal['request'],row['request_row'],provider)
    A.fresh(fresh)
    # Compare without calling the legacy DAT serializer.
    for key in ('status','state_fingerprint','manager_fingerprint','source_fingerprint','binding','describe_fingerprint','request'):
        require(row[key]==fresh[key],'Association state, permissions or mapping changed.')
    require(row['capability']['route']==fresh['capability']['route']
            and row['capability']['metadata_fingerprint']==fresh['capability']['metadata_fingerprint']
            and A.payload(row)==A.payload(fresh),'Association route or payload changed.')
    require(fresh['capability']['route']=='data_loader','This session supports only the Data Loader route.')
    expected=A.C.loader_values(fresh)
    require(expected==A.C.loader_values(row),'Association keys or dates changed.')
    S.compare(event,provider.task,[(A.C.CHILD,[expected])])
    return {'ruleResults':A.rule_results({'taskValidation':plan},provider.task,fresh),
            'write_eligible':False,'status':'ready_for_session_preview'}


def combined(event, *, proposal, provider):
    plan=S.task_plan(event,provider.task)
    A.intact(proposal);A.fresh(proposal)
    require(proposal['task']==provider.task and proposal['status']=='ready_for_preparation','Combined request is not ready.')
    A.binding(Path(provider.project).resolve(),provider)
    require(proposal['source_fingerprint']==B.R.source_fingerprint(provider.task),'Combined sources changed.')
    request=proposal['request']
    dated=lambda r:any(r.get(k) for k in ('featured_start','featured_end'))
    require(not dated(request['parent']['inputs']) and not any(dated(r) for r in request['rows']),
            'Combined featured creation requires separate stages.')
    fresh=B.R.resolve(request,provider)
    require(fresh['status']=='ready_for_preparation' and B.comparable(fresh)==B.comparable(proposal),
            'Combined identity, permissions or mapping changed.')
    fields=fresh['parent']['loader_fields']
    route=B.C.IMPORT_KEY if B.C.IMPORT_KEY in fields else 'learningItemNumber'
    selected=[r for r in fresh['rows'] if r['status']=='resolved']
    require(selected and fields.get('RestAction')=='POST' and fields.get(route),'Combined keys missing.')
    children=[{route:fields[route],'learningItemId':str(r['target']['learningItemId']),'RestAction':'POST'} for r in selected]
    S.compare(event,provider.task,[(B.C.ROOT,[fields]),(B.C.CHILD,children)])
    auth=fresh['parent']['authorization'];check=B.R.O.preflight.assess(auth['request'],auth['evidence'])
    require(not [b for b in check['blockers'] if b['requirement']!='final_artifact'],'Combined readiness failed.')
    messages={n:'Combined parent and ordered existing targets resolved; exact import/parent mappings and captured rows checked.' for n in FILES}
    for n in messages:require('combined-community-create-contract.md' in (B.R.O.AREA/provider.task/'ora-resource'/n).read_text(),'Combined rule not declared.')
    return S.results(plan,messages,'Generated identity and every relationship require independent readback after load.')


def membership(event, *, project, task, number, names, member_type='voluntary', operation='add_member', return_binding=False):
    plan=S.task_plan(event,task)
    # inspect performs current parent/manager/access/person/duplicate/schema checks.
    reads,first=M.inspect(project,task,number,names,member_type,operation)
    require(first['task']==task,'Membership task mismatch.')
    selected=[r for r in first['rows'] if r['status']=='candidate']
    require(selected,'No membership changes; cancel without a load.')
    baseline=first['baseline'] if operation in ('remove_member','remove_manager') else {}
    mapped=[M.P.mapped_values(r,{**baseline,
        'parent':{**baseline.get('parent',{}),'number':number}},first['mapping']) for r in selected]
    require(len({c for c,_ in mapped})==1,'Mixed membership operations need separate sessions.')
    S.compare(event,task,[(mapped[0][0],[r for _,r in mapped])])
    _,latest=M.inspect(project,task,number,names,member_type,operation)
    changes=M.M.changed_paths(first.get('metadata_contract', {}), latest.get('metadata_contract', {}))
    require(not changes, 'Membership metadata changed: '+', '.join(changes[:12]))
    require(M.stable(first)==M.stable(latest),'Membership state, access binding or mapping changed.')
    messages={n:'Current membership identities, access, type, duplicate checks and mapping evaluated through membership inspection.' for n in FILES}
    for n in messages:require('community-membership-workflow.md' in (M.O.AREA/task/'ora-resource'/n).read_text(),'Membership rule not declared.')
    if operation=='add_manager':
        warning='Manager addition continues through community_membership_processing after the successful load: verify roles, then automatically track or submit the explicitly approved Expansion follow-up if needed.'
    elif operation=='add_member':
        warning='Required/Voluntary additions continue through community_membership_processing after the successful load: verify roles, then automatically track or submit the explicitly approved Expansion follow-up if needed.'
    elif operation=='remove_member':
        warning='The exact active userAccess role is withdrawn using the UI-observed specific-withdrawal transition. Verify that the selected role is withdrawn, no active role of that type remains for the person, and all other roles are preserved.'
    elif operation=='remove_manager':
        warning='The exact active manager userAccess row is withdrawn using the UI-observed specific-withdrawal transition. Another active manager must remain; verify the withdrawn row and remaining manager set.'
    else:
        warning='Membership type changes require independent active-role verification; do not treat them as a new assignment or trigger Process User Access automatically.'
    result = S.results(plan,messages,warning)
    if return_binding:
        # Private runtime evidence for the shared runner, never a saved approval.
        result['membership_binding'] = deepcopy({
            'task': task, 'operation': operation, 'number': number, 'environment': reads.environment,
            'member_type': member_type, 'binding': latest['binding'],
            'rows': selected, 'mapped_rows': [{'component': c, 'values': r} for c, r in mapped],
            'metadata_contract': latest['metadata_contract'],
            'metadata_fingerprint': latest['metadata_fingerprint'],
            'source_fingerprint': latest['source_fingerprint'], 'baseline': latest['baseline']})
    return result


def managers(event, *, project, task, number, names):
    """Add managers only, with operation-specific access and current mapping."""
    return membership(event,project=project,task=task,number=number,names=names,
                      member_type='manager',operation='add_manager')


def membership_post_load(saved, *, approval, checkpoint_path, submit, track, readback,
                         lookup=None, coordinator_path=None):
    """Automatic host continuation after a successful Core membership load.

    The owning skill supplies CoreESS.submit/track and current Community readback.
    It retains the original explicit ESS follow-up approval, not a new load approval.
    """
    import community_membership_processing as processing
    require(saved.get('task') in processing.TASKS, 'Wrong Community task.')
    return processing.continue_processing(saved, approval=approval,
        checkpoint_path=checkpoint_path, submit=submit, track=track, readback=readback,
        lookup=lookup, coordinator_path=coordinator_path)
