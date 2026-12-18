"""CAP create rule evaluation over core-captured rows; no execution artifacts."""
from pathlib import Path
import sys
import cap_create_handoff as H
import cap_create_validation as V
import cap_set_policy
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'learning-management-common/scripts'))
import catalog_session_rules as S
SLUG='manage-catalog-administration-profiles'


def evaluate(event, *, evidence, fingerprint, config, run_id, now=None):
    plan=S.task_plan(event,SLUG)
    V.validate_evidence(evidence,V.CONTRACT,fingerprint,now=now)
    V.verify_environment(evidence,config,run_id)
    data=S.sections(event)
    V._require(len(data)==1 and data[0]['discriminator']==V.CONTRACT['businessObject'],'CAP root rows only.')
    evs=evidence.get('rowEvidence',[evidence])
    V._require(len(data[0]['rows'])==len(evs),'Captured create count differs.')
    for values,ev in zip(data[0]['rows'],evs):
        V.validate_record(dict(zip(data[0]['headers'],values)),V.CONTRACT,ev,now=now)
    expected=[{**ev['intendedFields'],'RestAction':'POST'} for ev in evs]
    S.compare(event,SLUG,[(V.CONTRACT['businessObject'],expected)])
    H._create_trace(H.cap_workflow.shared_plan()['task'],set(H.CREATE_NODES[:-1]))
    nodes=set(H.CREATE_NODES[:-1]);out=[]
    notices=list(dict.fromkeys(H.cap_visibility.contributor_free_warning(ev['intendedFields']['visibility']) for ev in evs))
    if any(ev['checks']['privileges']['status']=='assessed' for ev in evs):
        notices.append('Write grants remain unverified; Fusion enforces upload and create authorization. No known denial.')
    if any(ev['checks'][key]['status']=='contract-supported' for ev in evs for key in ('identity','defaultsAndDates')):
        notices.append('Create omission behavior is contract-supported, not live-verified. Read back generated identity and Active status; processing and membership remain separate.')
    set_policies = [cap_set_policy.policy(ev, now=now) for ev in evs]
    if any(p['mode'] == 'server-default' for p in set_policies):
        notices.append('Set filtering is disabled. Omit setId and verify server default 0 after creation.')
    if any(p['mode'] == 'selected' for p in set_policies):
        notices.append('Create in the explicitly selected accessible Set; verify the saved Set after loading.')
    for r in plan['ruleResources']:
        covered=[n['id'] for n in r['nodes'] if n['id'] in nodes]
        issues=[{'severity':'info','message':'Evaluated: '+', '.join(covered)}] if covered else []
        if 'CAP-CREATE-EVIDENCE' in covered:
            issues.extend({'severity':'warning','message':notice} for notice in notices)
        out.append({'source':r['file'],'status':'passed' if covered else 'not_applicable','changes':[],
                    'issues':issues})
    return {'ruleResults':out,'write_eligible':False,'status':'ready_for_session_preview',
            'setPolicies':set_policies}


def batch_plan(evidences, *, row_ids, fingerprint, config, run_id, now=None):
    """Reuse owner create evidence; group without changing omitted fields."""
    import catalog_parent_batch as B
    V._require(isinstance(evidences, list) and len(evidences) == len(row_ids),
               'Each create row requires evidence and a source reference.')
    rows = []
    for ref, evidence in zip(row_ids, evidences):
        V.validate_evidence(evidence, V.CONTRACT, fingerprint, now=now)
        V.verify_environment(evidence, config, run_id)
        rows.append({'row_id': ref, 'task': SLUG, 'operation': 'create',
            'binding': {'host': config['host'], 'environment': config['environment'], 'runbook_ref': str(run_id)},
            'identity': evidence['intendedFields']['name'],
            'fields': {**evidence['intendedFields'], 'RestAction': 'POST'}})
    numbers = [e['intendedFields'].get('learningCatalogProfileNumber') for e in evidences]
    present = [n for n in numbers if n]
    V._require(len(present) == len(set(present)), 'Duplicate supplied CAP numbers.')
    return B.plan(rows)


def evaluate_batch(event, *, evidences, row_ids, fingerprint, config, run_id, now=None):
    from copy import deepcopy
    planned = batch_plan(evidences, row_ids=row_ids, fingerprint=fingerprint,
                         config=config, run_id=run_id, now=now)
    V._require(len(planned['batches']) == 1 and planned['batches'][0]['row_ids'] == row_ids,
               'Select one compatible planned CAP create batch.')
    envelope = deepcopy(evidences[0])
    envelope.update(schemaVersion='2.0', mode='single-dataset-roots', rowIds=list(row_ids),
                    rowEvidence=deepcopy(evidences), intendedFields=[e['intendedFields'] for e in evidences])
    result = evaluate(event, evidence=envelope, fingerprint=fingerprint, config=config, run_id=run_id, now=now)
    return {**result, 'row_ids': list(row_ids), 'row_count': len(row_ids), 'readback_required': True,
            'automatic_retry': False}
