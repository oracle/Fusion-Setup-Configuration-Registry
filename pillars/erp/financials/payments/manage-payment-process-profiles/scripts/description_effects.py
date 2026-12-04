"""PPP source-backed before-state Description-only OA translation outcome relation.

No import, network or runtime-language discovery. Caller supplies an independently
reviewed language binding when available; hash checks do not establish its origin.
"""
import hashlib
import json
from pathlib import Path

ROOT = 'ORA_IBY_PAYMENT_PROCESS_PROFILE'
TL = 'ORA_IBY_PAYMENT_PROCESS_PROFILE_TRANSLATION'
FIELD = 'SystemProfileDescription'
RULE = 'PPP.DESCRIPTION.OA_TRANSLATION_OUTCOMES.v1'
INFER = 'source-consistent-allowed-outcomes'
BOUND = 'independently-bound'


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()


def operations(blueprint):
    return [op for op in blueprint['operations']
            if op['entity']==ROOT and op['action']=='update' and FIELD in op['values']]


def rule_for(contract, blueprint):
    if not operations(blueprint):
        return None
    rules=contract.get('derivedEffects', [])
    if not rules:
        return None  # Unmodified descriptors preserve the old exact policy.
    if len(rules)!=1:
        raise ValueError('Exactly one reviewed Description effect rule is supported')
    rule=rules[0]
    expected={'ruleId':RULE,'sourceEntity':ROOT,'sourceField':FIELD,
              'targetEntity':TL,'targetField':FIELD,'ownerKey':'SystemProfileCode',
              'languageField':'Language','sourceLanguageField':'SourceLang'}
    if any(rule.get(k)!=v for k,v in expected.items()):
        raise ValueError('Only the explicit Description-only OA relation is supported')
    if rule.get('languageContextMode') not in {INFER,BOUND}:
        raise ValueError('Explicit reviewed language context mode is required')
    if not isinstance(rule.get('sourceIds'),list) or not rule['sourceIds'] or any(not isinstance(s,str) or not s.strip() for s in rule['sourceIds']):
        raise ValueError('Explicit registered source references are required')
    return rule


def requirement(contract, blueprint):
    rule=rule_for(contract,blueprint)
    if rule is None:
        return None
    ops=operations(blueprint)
    return {'kind':'derived_description_effect','ruleId':RULE,
            'operationIds':[op['id'] for op in ops],
            'operationId':ops[0]['id'],'entity':ROOT,'targetKey':ops[0]['targetKey'],
            'requirement':'Verify one globally consistent source-defined Description translation poststate; runtime language is not inferred as observed'}


def plan(contract, blueprint, baseline, candidate, indexer, binding=None):
    rule=rule_for(contract,blueprint)
    if rule is None:
        if binding is not None:
            raise ValueError('Language binding supplied without an applicable derived effect')
        return None
    entities={e['name']:e for e in contract['package']['entities']}
    root=entities[ROOT]; tl=entities[TL]
    if root['keyFields']!=['SystemProfileCode'] or tl['keyFields']!=['SystemProfileCode','Language']:
        raise ValueError('Unsupported Description owner/translation identity contract')
    for field in [FIELD,'Language','SourceLang']:
        if field not in tl['headers'] or field in tl['auditFields']:
            raise ValueError('Required non-audit translation fields are missing')
    before_index=indexer(baseline,tl)
    roots=indexer(baseline,root)
    owners={}
    for op in operations(blueprint):
        if set(op['targetKey'])!={'SystemProfileCode'} or any(f in op['values'] for f in ['SystemProfileName','SystemProfileCode']):
            raise ValueError('No Name or key-changing accommodation in Description effect')
        owner=op['targetKey']['SystemProfileCode']
        if not isinstance(owner,str) or not isinstance(op['values'][FIELD],str) or owner in owners or (owner,) not in roots:
            raise ValueError('Unique existing root and literal requested Description required')
        owners[owner]=op['values'][FIELD]
    for op in blueprint['operations']:
        if op['entity']==TL and op['targetKey'].get('SystemProfileCode') in owners:
            raise ValueError('Explicit translation operations conflict with derived effect')
    if any(row.get('SystemProfileCode') in owners for row in candidate.rows[TL]):
        raise ValueError('Explicit candidate translation writes conflict with derived effect')
    before=[]
    for key,row in sorted(before_index.items()):
        if key[0] not in owners:
            continue
        if any(not isinstance(row.get(f),str) or not row[f] for f in ['Language','SourceLang']):
            raise ValueError('Complete pre-state Language/SourceLang identity is required')
        before.append({'key':list(key),'values':{f:row[f] for f in tl['headers'] if f not in tl['auditFields']}})
    if any(not any(r['key'][0]==owner for r in before) for owner in owners):
        raise ValueError('Every affected owner requires complete pre-state translations')
    languages=sorted({r['values'][f] for r in before for f in ['Language','SourceLang']})
    mode=rule['languageContextMode']
    binding_info=None
    if binding is not None:
        required={'schemaVersion','language','baselineSha256','candidateSha256','evidencePath','evidenceSha256','reviewer','independenceBasis'}
        if set(binding)!=required or binding['schemaVersion']!='fscr-independent-import-language-v1':
            raise ValueError('Invalid independently reviewed language binding')
        if binding['baselineSha256']!=baseline.archive_sha256 or binding['candidateSha256']!=candidate.archive_sha256:
            raise ValueError('Language binding belongs to different immutable inputs')
        evidence=Path(binding['evidencePath'])
        if not evidence.is_file() or hashlib.sha256(evidence.read_bytes()).hexdigest()!=binding['evidenceSha256']:
            raise ValueError('Independent language evidence changed')
        if any(not isinstance(binding[k],str) or not binding[k].strip() for k in ['language','reviewer','independenceBasis']):
            raise ValueError('Independent language review is incomplete')
        if binding['language'] not in languages:
            raise ValueError('Bound language outside known pre-state classes; unsupported transition')
        languages=[binding['language']];mode=BOUND
        binding_info={'sha256':digest(binding),'evidenceSha256':binding['evidenceSha256'],
                      'independenceQualification':'Caller/owner must establish independent provenance; this validator checks bindings only'}
    elif mode==BOUND:
        raise ValueError('Independently bound mode requires actual reviewed evidence')
    variants=[]
    for language in languages:
        rows=[]
        for item in before:
            values=dict(item['values'])
            if language in (values['Language'],values['SourceLang']):
                values[FIELD]=owners[item['key'][0]]
                values['SourceLang']=language
            rows.append({'key':item['key'],'values':values})
        variants.append({'languageCandidate':language,'expectedRows':rows,'poststateSha256':digest(rows)})
    return {'ruleId':RULE,'sourceIds':rule['sourceIds'],'mode':mode,
            'runtimeLanguageAttested':False,'languageBinding':binding_info,
            'baselineSha256':baseline.archive_sha256,'candidateSha256':candidate.archive_sha256,
            'owners':owners,'beforeRows':before,'variants':variants,
            'qualification':'Finite pre-state language classes only; no default or assumption of actual runtime language. Unsupported classes fail closed.'}


def evaluate(effect_plan, persisted, entity, indexer):
    if effect_plan is None:
        return None,set()
    index=indexer(persisted,entity)
    observed=[]
    for key,row in sorted(index.items()):
        if key[0] in effect_plan['owners']:
            observed.append({'key':list(key),'values':{f:row[f] for f in entity['headers'] if f not in entity['auditFields']}})
    matches=[v for v in effect_plan['variants'] if observed==v['expectedRows']]
    exemptions=set()
    if matches:
        # Whole poststate equality has already proved keys, counts and every
        # non-audit value. Exempt only actual derived changes from preservation.
        before={tuple(r['key']):r['values'] for r in effect_plan['beforeRows']}
        for item in observed:
            key=tuple(item['key'])
            for field in [FIELD,'SourceLang']:
                if item['values'][field]!=before[key][field]:
                    exemptions.add((TL,key,field))
    return {'ruleId':RULE,'mode':effect_plan['mode'],'passed':bool(matches),
            'matchingLCandidates':[v['languageCandidate'] for v in matches],
            'runtimeLanguageAttested':False,'inferenceOnly':effect_plan['mode']==INFER,
            'planSha256':digest(effect_plan),
            'detail':'One complete global source-defined poststate matched' if matches else 'No complete global source-defined poststate matched; no preservation exemptions'},exemptions


def check_contract():
    """Validate only the sibling static rule; no Fusion or evidence-file reads."""
    here=Path(__file__).resolve().parent
    rules=json.loads((here/'description_effects.json').read_text(encoding='utf-8'))
    if set(rules)!={'derivedEffects','keyDateReferences'}:
        raise ValueError('Unexpected static Description rule configuration')
    fake={'operations':[{'entity':ROOT,'action':'update','values':{FIELD:'contract probe'}}]}
    rule_for(rules,fake)
    return {'status':'PASS','ruleId':RULE,'offlineOnly':True,'runtimeLanguageAttested':False}

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check-contract',action='store_true',required=True)
    parser.parse_args()
    print(json.dumps(check_contract(),sort_keys=True))
