"""Local session route planning. Never authenticates, generates files or submits."""
import argparse
import json

OPERATIONS = {
 'cap_create': ('cap_create_session.evaluate', 'pending'),
 'cap_update': ('cap_update_session.evaluate', 'description_verified'),
 'cap_contributors': ('cap_contributor_session.evaluate', 'pending'),
 'cap_lifecycle': ('cap_lifecycle_session.evaluate', 'pending'),
 'community_create': ('community_update_session.evaluate', 'pending'),
 'community_update': ('community_update_session.evaluate', 'pending'),
 'community_combined_create': ('community_relationship_session.combined', 'pending'),
 'community_association_add': ('community_relationship_session.association', 'pending'),
 'community_association_remove': ('community_relationship_session.association', 'pending'),
 'community_association_feature': ('community_relationship_session.association', 'pending'),
 'community_members': ('community_relationship_session.membership', 'pending'),
 'community_managers': ('community_relationship_session.managers', 'pending'),
}
INPUTS=('native_file','chat','business_workbook','generated_stage')


def plan(operation, input_kind):
    if operation not in OPERATIONS or input_kind not in INPUTS:
        raise ValueError('Select a documented catalog operation and input mode.')
    adapter,_=OPERATIONS[operation]
    # Acceptance belongs to the selected project's dated execution evidence.
    # A static route registry cannot establish current environment qualification.
    live='requires_project_evidence'
    preparation = input_kind != 'native_file'
    result = {'operation':operation,'input_kind':input_kind,
            'status':'ready_for_source_preparation' if preparation else 'ready_for_validation',
            'adapter':adapter,'blockers':[],'live_acceptance':live,
            'qualification':('disposable_only_scoped_authorization_and_reserved_session' if operation=='cap_lifecycle' else 'add_only_exact_manager_audit' if operation=='community_managers' else 'existing_operation_contract'),
            'business_intake_preserved':True,'approval_required':True,'write_eligible':False,
            'next_action':('Resolve intent with the task workflow, stage a private source, start core session, compare captured rows and evaluate every rule'
                           if preparation else 'Start core session, independently resolve current business evidence, evaluate captured input, request preview')}
    if operation == 'community_create':
        result.update(continuation_host='community_parent_session_runner',
            identity_continuation='pre_create_candidate_baseline',
            continuation_scope='one resolved parent; separate next-operation preview',
            next_action='Resolve one parent intent and use community_parent_session_runner for creation with dependent work. '
                        'Its baseline, current Core capture and receipt checks precede any identity handoff; rule readiness alone is insufficient.')
    return result


def next_stage(stage, outcome):
    """Planning only. Outcomes must come from the declared independent verifier."""
    transitions={'parent':'association','association':'feature','feature':'complete'}
    if stage not in transitions:raise ValueError('Unknown stage.')
    if not isinstance(outcome,dict):raise ValueError('Verification outcome required.')
    required=('environment','parent_number','source') if stage=='parent' else ('environment','parent_number','association_number','source')
    verified=outcome.get('status')=='verified' and all(isinstance(outcome.get(k),str) and outcome[k] for k in required)
    if not verified:
        return {'status':'blocked','next_action':'Reconcile current stage; do not replay or continue','write_eligible':False}
    following=transitions[stage]
    return {'status':'complete' if following=='complete' else 'awaiting_next_source', 'next_stage':following,
            'next_action':'Done' if following=='complete' else 'Resolve next-stage business intent, stage a fresh source, revalidate identity and obtain fresh session approval',
            'automatic_submission':False,'write_eligible':False}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--operation',choices=tuple(OPERATIONS))
    p.add_argument('--input-kind',choices=INPUTS,default='native_file')
    p.add_argument('--list',action='store_true')
    a=p.parse_args()
    if not a.list and not a.operation:p.error('Use --list or --operation')
    result=[plan(k,a.input_kind) for k in OPERATIONS] if a.list else plan(a.operation,a.input_kind)
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
