"""Governed member and manager preparation using core reads and Task Hook.

Private person-bearing artifacts stay outside the repository. No upload function.
"""
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
import argparse
import hashlib
import json
import sys
import uuid
from urllib.parse import unquote

import community_parent_operations as O
import community_association_workflow as W
import community_create_handoff as H
import community_membership_metadata as M
import community_association_verification as V
import community_membership_mapping as D
import community_membership_preparation as P
import community_membership_input as I
from community_parent_proposal import require, fingerprint, subtype


def sources(task):
    return fingerprint({'parent':O.source_fingerprint(task),
        'membership':{p.name:p.read_text() for p in sorted((O.AREA/'scripts').glob('community_membership_*.py'))},
        'guide':(O.AREA/'references/community-membership-workflow.md').read_text(),
        'access':(O.AREA/'references/community-membership-add-access.md').read_text()})


def authorize(bound, evidence, person, roles):
    """Narrow source-backed assessment, not a grant or claimed Fusion acceptance."""
    require(O.access.validate_envelope(bound,evidence), 'Stale membership access evidence.', 'auth/authz')
    require(bound.get('operation')=='membership' and bound.get('membership_operation') in ('add_member','change_member_type','add_manager','remove_member','remove_manager'), 'Unsupported access action.')
    require(evidence.get('identity')=={'userName':bound['principal'],'source':'verified_oauth_subject'}, 'Unverified operator.', 'auth/authz')
    require(not evidence.get('knownDenial') and not evidence.get('read_failures') and not evidence.get('identity_failure'), 'Unresolved access failure.', 'auth/authz')
    # Do not override owner audits, including malformed or differently scoped ones.
    if 'access_audit' in evidence:
        if bound.get('membership_operation') in ('add_manager','remove_member','remove_manager','change_member_type'):
            require(evidence['access_audit'].get('membership_operation')==bound.get('membership_operation')
                    and evidence['access_audit'].get('object_key')==bound.get('object_key')
                    and bool(bound.get('object_key')), 'Membership audit must name the exact operation and community.', 'auth/authz')
        check=O.access.assess_access(bound,evidence)
        require(check['status']=='satisfied' and check.get('basis')=='effective_access_audit', 'Owner access audit requires review.', 'auth/authz')
    else:
        require(bound.get('membership_operation') in
                ('add_member', 'add_manager', 'remove_member', 'remove_manager', 'change_member_type'),
                'Unsupported membership access assessment.', 'auth/authz')
        scim=evidence.get('scim',{})
        if bound.get('membership_operation') in ('add_member', 'add_manager', 'change_member_type'):
            require(scim.get('resource')=='/hcmRestApi/scim/Users' and scim.get('userName')==bound['principal']
                    and scim.get('active') is True and scim.get('complete') is True and
                    'ORA_WLF_LEARNING_SPECIALIST_JOB' in scim.get('roles',[]), 'Learning Specialist source mapping requires complete current role evidence.', 'auth/authz')
    require('object_access' not in evidence, 'Supplied object evidence requires separate owner review.', 'auth/authz')
    require(any(str(r.get('userAccessPersonId'))==person and r.get('userAccessType')=='ORA_CMNTY_MANAGER'
                and r.get('userAccessStatus')=='ORA_ASSN_REC_ACTIVE' for r in roles), 'Operator must be an active manager of selected community.', 'auth/authz')


def child_rows(reads,parent,name):
    root=O.safe_link(O.returned_link(parent,'self'),reads.host)
    require(name in ('userAccess','membershipCriteria','memberGroup'),'Unsupported membership child.')
    link=V.safe_path(O.returned_link(parent,'child',name),reads.host,unquote(root)+'/child/'+name)
    rows=reads.pages(link)
    require(isinstance(rows,list) and all(isinstance(r,dict) for r in rows),'Invalid child response.')
    key={'userAccess':'userAccessNumber','membershipCriteria':'membershipCriteriaId'}.get(name)
    if key:
        require(all(r.get(key) is not None for r in rows) and len({str(r[key]) for r in rows})==len(rows),'Incomplete child keys.')
    return rows


def member_selection(pid, roles, criteria, member_type, operation):
    require(member_type in P.TYPES, 'Member type must be voluntary or required; manager is a separate role.')
    require(operation in ('add_member', 'change_member_type'), 'Unsupported membership operation.')
    related = [r for r in roles if str(r.get('userAccessPersonId')) == pid
               and r.get('userAccessType') != 'ORA_CMNTY_MANAGER']
    active = [r for r in related if r.get('userAccessStatus') == 'ORA_ASSN_REC_ACTIVE']
    if active:
        require(len(active) == 1 and active[0].get('userAccessType') in P.TYPES.values(),
                'Existing different or multiple member roles require review.')
        if active[0]['userAccessType'] == P.TYPES[member_type]:
            return {'status': 'no_op'}
        require(operation == 'change_member_type', 'Existing member has another type; explicitly request change_member_type.')
        key = active[0].get('userAccessNumber')
        require(isinstance(key, str) and bool(key.strip()), 'Missing exact member role key.')
        return {'status': 'candidate', 'role_key': key}
    require(operation == 'add_member', 'Type change requires an existing active member.')
    require(not related, 'Inactive or pending membership requires a separate transition.')
    require(not any(str(c.get('membershipCriteriaTypeId')) == pid and
                    c.get('membershipCriteriaType') == 'ORA_DEST_INDIVIDUAL' for c in criteria),
            'Existing criterion requires processing reconciliation.')
    return {'status': 'candidate'}


def member_removal_selection(pid, roles):
    """Select the exact active Required/Voluntary userAccess row as the UI does."""
    related = [r for r in roles if str(r.get('userAccessPersonId')) == pid
               and r.get('userAccessType') in P.TYPES.values()]
    require(len(related) == 1 and related[0].get('userAccessStatus') == 'ORA_ASSN_REC_ACTIVE',
            'Removal requires exactly one active Required/Voluntary role; reconcile pending, inactive, duplicate or source-managed roles first.')
    role = related[0]
    require(isinstance(role.get('userAccessNumber'), str) and role['userAccessNumber'].strip(),
            'User access assignment key is missing.')
    return {'status':'candidate','role_key':str(role['userAccessNumber']),
            'member_type':'required' if role.get('userAccessType') == P.TYPES['required'] else 'voluntary'}


def manager_removal_selection(pid, roles):
    """Select one active manager assignment while retaining another active manager."""
    related=[r for r in roles if str(r.get('userAccessPersonId'))==pid
             and r.get('userAccessType')=='ORA_CMNTY_MANAGER']
    require(len(related)==1 and related[0].get('userAccessStatus')=='ORA_ASSN_REC_ACTIVE',
            'Manager removal requires exactly one active manager assignment for the selected person.')
    active=[r for r in roles if r.get('userAccessType')=='ORA_CMNTY_MANAGER'
            and r.get('userAccessStatus')=='ORA_ASSN_REC_ACTIVE']
    require(len(active)>1,'Cannot remove the last active manager; add and verify a replacement first.')
    key=related[0].get('userAccessNumber')
    require(isinstance(key,str) and bool(key.strip()),'Manager assignment key is missing.')
    return {'status':'candidate','role_key':key}


def manager_selection(pid, roles):
    """Adding a manager never modifies an existing member role."""
    related=[r for r in roles if str(r.get('userAccessPersonId'))==pid
             and r.get('userAccessType')=='ORA_CMNTY_MANAGER']
    require(len(related)<=1, 'Multiple manager roles require reconciliation.')
    if related:
        require(related[0].get('userAccessStatus')=='ORA_ASSN_REC_ACTIVE',
                'Pending or inactive manager requires a separate transition.')
        return {'status':'no_op'}
    return {'status':'candidate'}


def requested_types(names, member_type):
    I.people(names)
    types = member_type if isinstance(member_type,list) else [member_type] * len(names)
    require(len(types)==len(names) and all(isinstance(t,str) and t in P.TYPES for t in types),
            'Supply one valid member type per person.')
    return list(types)


def intake(body):
    require(isinstance(body,dict), 'Supply a membership input object.')
    operation=body.get('operation','add_member')
    if operation == 'add_manager':
        require(set(body) in ({'operation', 'names'}, {'operation', 'people'}),
                'Manager additions require names or typed people.')
        refs = body.get('people', body.get('names'))
        I.people(refs)
        return refs, 'manager', operation
    if operation in ('remove_member','remove_manager'):
        require(set(body) <= {'names','operation'} and 'names' in body,
                'Membership removal takes exact names and operation only.')
        names=body['names'];types=['voluntary'] * len(names) if isinstance(names,list) else []
        I.people(names, limit=2)
        requested_types(names,types)
        if operation=='remove_manager':
            require(len(names)==1,'Remove one manager per request and verify remaining managers before another removal.')
        return names,types,operation
    if 'members' in body:
        require(set(body) <= {'members','operation'} and isinstance(body['members'],list)
                and 0 < len(body['members']) <= I.LIMIT, 'Supply 1–20 members; do not mix input formats.')
        require(all(isinstance(r,dict) and set(r) in ({'name','member_type'}, {'person','member_type'}) for r in body['members']),
                'Each member requires a name or typed person and member_type.')
        names=[r.get('person', r.get('name')) for r in body['members']]
        types=[I.role(r['member_type']) for r in body['members']]
    elif 'people' in body:
        require(set(body) <= {'people', 'member_type', 'operation'}, 'Do not mix person input formats.')
        names=body['people']; types=body.get('member_type','voluntary')
    else:
        require(set(body) <= {'names','member_type','operation'} and 'names' in body, 'Invalid membership input.')
        names=body['names'];types=body.get('member_type','voluntary')
    if isinstance(types, str): types=I.role(types)
    elif isinstance(types, list): types=[I.role(t) for t in types]
    requested_types(names,types)
    if operation == 'change_member_type': I.people(names, limit=2)
    require(operation in ('add_member','change_member_type'), 'Unsupported membership operation.')
    return names,types,operation


def inspect(project, task, number, names, member_type="voluntary", operation="add_member"):
    types=(['voluntary'] * len(names) if operation in ('remove_member','remove_manager')
           else requested_types(names,'voluntary' if operation=='add_manager' else member_type))
    if operation in ('remove_member','remove_manager'): requested_types(names,types)
    require(operation in ('add_member','change_member_type','add_manager','remove_member','remove_manager'), 'Unsupported membership operation.')
    if operation=='remove_manager':
        require(len(names)==1,'Remove one manager per request and verify remaining managers before another removal.')
    if operation=='add_manager':
        require(member_type=='manager', 'Manager addition requires explicit manager role.')
    refs=I.people(names, limit=I.LIMIT if operation in ('add_member','add_manager') else 2)
    reads=O.LiveProvider(project,task=task);binding=W.binding(Path(project).resolve(),reads)
    parent=O.find(reads,{'number':number})
    require(parent.get('learningItemStatus')=='ORA_ACTIVE','Active parent required.')
    roles=child_rows(reads,parent,'userAccess')
    criteria=child_rows(reads,parent,'membershipCriteria') if operation in ('add_member','change_member_type') else []
    req={'task':task,'operation':'membership','membership_operation':operation,
         'environment':reads.environment,'host':reads.host,'runbook_ref':reads.runbook_ref,'principal':'',
         'object_key':str(parent['learningItemId']),'inputs':{'names':names,'member_type':member_type},
         'scope':{},'execution_route':'data_loader'}
    bound,evidence=O.foundations.collect(req,reads.project)
    person=reads.session_person(bound['principal'])
    authorize(bound,evidence,person,roles)
    schema,registration=reads.loader()
    discovery=M.assess(schema,registration,reads.get(O.R.ROOT+'/describe'))
    mapping=D.derive(discovery,operation)
    evidence.setdefault('read_observations',{})['loader_registration']=O.preflight.loader_observation(evidence,schema,registration)
    loader_access=O.preflight.assess_loader_access(bound,evidence)
    require(loader_access['status']=='satisfied' or O.preflight.permits_loader_assessment(loader_access),'Loader access assessment incomplete.','auth/authz')
    owner=O.R.module('membership_live_person_owner','pillars/hcm/learning-management/learning-audience/scripts/person_lookup.py')
    lookup=owner.SharedPersonReads(O.R.REPO/'core/auth/fusionEnv.properties',reads.host,reads.environment)
    selected=[]
    for i,ref in enumerate(refs):
        found=owner.lookup(lookup.get,ref,{'origin':reads.host,'environment':reads.environment})
        require(found.get('status')=='resolved','Person selector did not resolve exactly one eligible person.')
        worker=found['person'];pid=str(worker['PersonId'])
        selection=(manager_selection(pid,roles) if operation=='add_manager'
                   else manager_removal_selection(pid,roles) if operation=='remove_manager'
                   else member_removal_selection(pid,roles) if operation=='remove_member'
                   else member_selection(pid, roles, criteria, types[i], operation))
        selected_row={'row_id':'member-'+str(i+1),'operation':operation,
                      'person_id':pid,'parent_id':str(parent['learningItemId']),'name':ref['value'],'person':ref,**selection}
        if operation not in ('remove_member','remove_manager'): selected_row['member_type']=types[i]
        selected.append(selected_row)
    require(len({r['person_id'] for r in selected})==len(selected),'Duplicate resolved people.')
    require(W.binding(Path(project).resolve(),reads)==binding,'Binding changed.')
    canonical_criteria=[]
    for c in criteria:
        raw_status=c.get('membershipCriteriaStatus')
        if raw_status not in ('ORA_ASSIGN_ACTIVE','ORA_ASSIGN_INACTIVE'):
            continue
        if c.get('membershipCriteriaType') != 'ORA_DEST_INDIVIDUAL': continue
        canonical_criteria.append({'key':str(c.get('membershipCriteriaId')),
            'parent_id':str(parent['learningItemId']),'person_id':str(c.get('membershipCriteriaTypeId')),
            'resource':'membershipCriteria','ancestry':['learningCommunities','membershipCriteria'],
            'source':'individual','status':'active' if raw_status=='ORA_ASSIGN_ACTIVE' else 'inactive',
            'processing_rule_meaning':c.get('processingRuleMeaning')})
    baseline={'parent':{k:parent.get(k) for k in ('learningItemId','learningItemNumber','learningItemSubType','learningItemStatus')},
              'roles':[{k:r.get(k) for k in ('userAccessNumber','userAccessPersonId','userAccessType','userAccessStatus','sourceId','sourceType')} for r in roles],
              'criteria':canonical_criteria}
    return reads, {'task':task,'binding':binding,'rows':selected,'baseline':baseline,'mapping':mapping,
        'metadata_fingerprint':mapping['metadata_fingerprint'],
        'metadata_contract':discovery['metadata_contracts'][operation],'source_fingerprint':sources(task),
        'checked_at':evidence['checked_at'],'expires_at':evidence['expires_at'],
        'access_basis':('operation-specific effective access audit and current active manager; Fusion enforces writes'
                        if 'access_audit' in evidence else
                        'current active community manager; Core and Fusion enforce write privilege'),
        'loader_access':loader_access}


def stable(value):
    return {k:value[k] for k in ('task','binding','rows','baseline','mapping','metadata_fingerprint','source_fingerprint')}


def combine_records(chunks):
    """Combine validated single-row DAT fragments with one shared header."""
    require(bool(chunks), 'No membership records.')
    header = None
    rows = []
    for chunk in chunks:
        lines = chunk.decode('utf-8').splitlines()
        require(len(lines) == 2 and any(lines[0].startswith('METADATA|'+c+'|') for c in ('membershipCriteria','userAccess'))
                and lines[1].startswith('MERGE|'+lines[0].split('|')[1]+'|'), 'Unexpected membership DAT shape.')
        require(header is None or header == lines[0], 'Membership DAT headers differ.')
        header = lines[0]
        require(len(lines[1].split('|')) == len(header.split('|')), 'Membership DAT field count differs.')
        rows.append(lines[1])
    return ('\n'.join([header, *rows]) + '\n').encode('utf-8')


def prepare(project, task, number, names, output, runner=H.run_preflight, *, member_type="voluntary", operation="add_member"):
    raise ValueError('File-based load handoff is retired. Use catalog_import.py with an existing native source and community_relationship_session.membership in the same interactive session. Saved previews cannot authorize execution.')
    output=Path(output)
    require(output.is_absolute() and not output.exists() and not output.is_symlink(),'Use new private absolute directory.')
    resolved=output.resolve()
    require(resolved.is_relative_to(Path('/private/tmp')) or resolved.is_relative_to(Path('/tmp').resolve()),'Person-bearing preview must use private temporary storage.')
    reads,observed=inspect(project,task,number,names,member_type,operation)
    context,taskrow=W.task_context(Path(project).resolve(),task);context_hash=H.digest(context)
    required=[r for r in observed['rows'] if r['status']=='candidate']
    if not required:return {'status':'no_op','rows':observed['rows'],'write_eligible':False}
    output.mkdir(mode=0o700)
    chunks=[P.serialize(r,{'parent':{'number':number}},observed['mapping']) for r in required]
    source=output/'learningCommunities.dat';source.write_bytes(combine_records(chunks));source.chmod(0o600)
    config=output/'run.properties';config.write_text('runID='+reads.runbook_ref+'\n');config.chmod(0o600)
    envelope=output/'shared-preflight.json';runner(source,envelope,config,240)
    loader=H.shared('membership_live_loader','core/data-loader/scripts/upload_and_initiate.py')
    env=loader.load_preflight_envelope(envelope);archive=Path(env.get('approvedArtifactPath','')).resolve()
    require(env.get('taskRouted') is True and env.get('mappingComplete') is True and env.get('host')==reads.host
            and env.get('environment')==reads.environment and str(env.get('runID'))==reads.runbook_ref,'Preflight target or mapping mismatch.')
    require(archive.is_relative_to(output.resolve()) and archive.is_file() and H.digest(archive)==env.get('archiveSha256')
            and loader.prepare_archive(source).content==archive.read_bytes(),'Archive differs from approved source.')
    hook=H.shared('membership_live_hook','core/data-loader/task-hook/scripts/task_hook.py')
    plan=hook.data_load(context,taskrow['task_name'],taskrow['sequence'],False)
    require(plan['taskValidation'].get('taskValidationStatus')=='ready','Task registry not ready.')
    messages={
        'ora_input_validation.md':'Exact parent subtype and two or fewer exact person identities resolved; explicit supported member operation and type.',
        'ora_dependency_readiness.md':'Active parent and current operator manager verified; source-backed functional and core loader access assessed.',
        'ora_reference_lookups.md':'Current operation-specific child keys, writable fields and person owner lookup verified.',
        'ora_defaulting_rules.md':'Explicit individual membership type; no invented generated criterion ID or parent row.',
        'ora_design_enforcement.md':'Existing roles and criteria checked for duplicate/no-op or pending conflict; baseline preserved.',
        'ora_error_handling.md':'Preparation only; immutable approval and load/processing/readback remain required. No automatic write retry.'}
    results=[]
    for rule in plan['taskValidation']['ruleResources']:
        name=rule['file'];require(name in messages and 'community-membership-workflow.md' in (O.AREA/task/'ora-resource'/name).read_text(),'Membership task rule not declared.')
        results.append({'source':name,'status':'passed','changes':[],'issues':[{'severity':'info','message':messages[name]}]})
    frozen={p:H.digest(p) for p in (source,config,envelope,archive)}
    preview={'schema_version':1,'task':task,'environment':reads.environment,'host':reads.host,'runID':reads.runbook_ref,
             'operation':operation,'member_type':member_type,'impact':('Required membership can create required-learning obligations.' if 'required' in requested_types(names,member_type) else 'Voluntary membership; changing from required changes required-learning obligations.'),'community_number':number,'names':names,'observed':observed,
             'archivePath':str(archive),'archiveSha256':H.digest(archive),'sharedPreflightPath':str(envelope),
             'runConfigPath':str(config),'approval_instance':uuid.uuid4().hex,'write_eligible':False}
    final={'archivePath':str(archive),'archiveSha256':H.digest(archive),'businessObject':'learningCommunities','restAction':observed['mapping']['method'],
           'taskCode':taskrow['task_code'],'environment':reads.environment,'host':reads.host,'runID':reads.runbook_ref,
           'membershipPreview':deepcopy(preview),'intendedFields':list(observed['mapping']['columns'].values())}
    preview['loader']=hook.build_data_load_preview({'taskContextPath':str(context),'taskName':taskrow['task_name'],
        'sequence':taskrow['sequence'],'finalData':final,'ruleResults':results})['preview']
    _,current=inspect(project,task,number,names,member_type,operation)
    require(stable(current)==stable(observed) and H.digest(context)==context_hash and all(H.digest(p)==h for p,h in frozen.items()),'State changed during preparation; reprepare.')
    preview=W.sealed(preview);W.save(output/'membership-preview.json',preview)
    for f in output.iterdir():
        if f.is_file():f.chmod(0o600)
    W.record_run(Path(project).resolve(),'membership_prepare','awaiting_exact_approval',[])
    return {'status':'awaiting_exact_approval','community_number':number,'preview':str(output/'membership-preview.json'),
            'archive_sha256':H.digest(archive),'rows':len(required),'write_eligible':False}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--project-root',type=Path,required=True)
    parser.add_argument('--task',choices=tuple(O.R.TASKS),required=True);parser.add_argument('--community-number',required=True)
    parser.add_argument('--output',type=Path,required=True);parser.add_argument('--input-stdin',action='store_true',required=True)
    args=parser.parse_args()
    try:
        names,types,operation=intake(json.load(sys.stdin))
        print(json.dumps(prepare(args.project_root,args.task,args.community_number,names,args.output,member_type=types,operation=operation)));return 0
    except (ValueError,OSError) as exc:
        print(json.dumps({'status':'blocked','failure_class':getattr(exc,'failure_class','workflow_failure'),'message':str(exc)}));return 2

if __name__=='__main__':raise SystemExit(main())
