"""Derive literal TL dependencies for existing default/child UPDATEs only.

This task-owned compiler never grants test admission or Fusion execution.
Restoration has a separate state and remains unchanged.
"""
import copy
import hashlib
import json
from pathlib import Path
import importlib.util

_spec=importlib.util.spec_from_file_location('_ordinary_translation_literals',Path(__file__).with_name('translation_state.py'))
_literals=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(_literals)
ROOT,TL,ROOT_KEYS,TL_KEYS,FIELDS=(_literals.ROOT,_literals.TL,_literals.ROOT_KEYS,_literals.TL_KEYS,_literals.FIELDS)
_index,_selected,_literal,sha=(_literals._index,_literals._selected,_literals._literal,_literals.sha)

CODE='ORA_EXM_MAP_CODE'
CODE_KEYS=tuple(ROOT+'.'+k for k in ROOT_KEYS)+('FromLookupCode',)
SCHEMA='card-mapping-ordinary-state-v1'
MODE='preserve-existing-translations'


class OrdinaryStateError(ValueError):pass


def require(value,message):
    if not value:raise OrdinaryStateError(message)


def contract_path():return Path(__file__).resolve().parents[1]/'references/ordinary-state-contract.json'


def canonical_primary(operations):
    require(isinstance(operations,list)and bool(operations),'Ordinary plan requires business updates')
    result=[];seen=set()
    for op in operations:
        require(isinstance(op,dict)and set(op)<={'id','action','entity','targetKey','values','preserveOtherValues','preserveUnspecifiedRows'},'Unknown primary operation fields')
        entity=op.get('entity');keys=ROOT_KEYS if entity==ROOT else CODE_KEYS if entity==CODE else None
        field='DefaultLookupCode'if entity==ROOT else'ToLookupCode'
        require(keys and op.get('action')=='update','Only existing default and child UPDATEs are qualified')
        require(isinstance(op.get('targetKey'),dict)and set(op['targetKey'])==set(keys)
                and all(_literal(v)for v in op['targetKey'].values()),'Primary identity must be complete and literal')
        require(isinstance(op.get('values'),dict)and set(op['values'])=={field}and _literal(op['values'][field]),
                'Only a nonempty single-line default/card-type change is qualified; Description and clearing are blocked')
        require(op['values'][field]!='Clear','Reserved Clear cannot be a literal business code without a qualified escaping policy')
        require(op.get('preserveOtherValues',True)is True and op.get('preserveUnspecifiedRows',True)is True,'All unspecified values/rows must be preserved')
        identity=(entity,tuple(op['targetKey'][k]for k in keys));require(identity not in seen,'Duplicate business update target');seen.add(identity)
        result.append({'entity':entity,'action':'update','targetKey':copy.deepcopy(op['targetKey']),'values':copy.deepcopy(op['values'])})
    return sorted(result,key=lambda o:(o['entity']!=ROOT,tuple(o['targetKey'][k]for k in(ROOT_KEYS if o['entity']==ROOT else CODE_KEYS))))


def expected_operations(baseline,primary):
    primary=canonical_primary(primary);roots=_index(baseline[ROOT],ROOT_KEYS);children=_index(baseline[CODE],CODE_KEYS)
    parents=set();root_ops={};child_ops=[]
    for op in primary:
        keys=ROOT_KEYS if op['entity']==ROOT else CODE_KEYS
        key=tuple(op['targetKey'][k]for k in keys);table=roots if op['entity']==ROOT else children
        require(key in table,'Primary UPDATE target is missing from the current baseline')
        field=next(iter(op['values']));require(table[key][field]!=op['values'][field],'Primary business update must change its current value')
        parent=key[:2];require(parent in roots,'Mapping parent is missing')
        parents.add(parent)
        if op['entity']==ROOT:root_ops[parent]=copy.deepcopy(op)
        else:child_ops.append(copy.deepcopy(op))
    require(len(parents)==1,'This qualified ordinary increment permits one existing parent only')
    result=[]
    for parent in sorted(parents):
        selected=_selected(baseline,parent,allow_blank_description=True);description=roots[parent].get('Description')
        require(description in {row['Description']for row in selected.values()},
                'Root Description must be a literal member of its complete translation preimage')
        root=root_ops.get(parent,{'entity':ROOT,'action':'update','targetKey':dict(zip(ROOT_KEYS,parent)),'values':{'Description':description}})
        root['operationRole']='primary'if parent in root_ops else'parent-context';result.append(root)
        for key,row in sorted(selected.items()):
            result.append({'entity':TL,'action':'update','targetKey':dict(zip(TL_KEYS,key)),
                'values':{f:row[f]for f in FIELDS},'operationRole':'derived-preservation'})
    for op in child_ops:op['operationRole']='primary';result.append(op)
    for index,op in enumerate(result,1):
        op.update(id=f'ORD-{index:03d}',preserveOtherValues=True,preserveUnspecifiedRows=True)
    return result


def business_operations(intake,baseline):
    """Remove only the parser's exactly proven existing-child parent context."""
    require(not intake.get('requestedDescriptionEdits'),'Description requests need separate language-qualified execution support')
    operations=intake.get('operations',[]);roots=_index(baseline[ROOT],ROOT_KEYS)
    child_parents={tuple(op.get('targetKey',{}).get(k)for k in CODE_KEYS[:2])for op in operations if op.get('entity')==CODE}
    primary=[]
    for op in operations:
        if op.get('entity')==ROOT and set(op.get('values',{}))=={'Description'}:
            key=tuple(op.get('targetKey',{}).get(k)for k in ROOT_KEYS)
            require(set(op.get('targetKey',{}))==set(ROOT_KEYS)and key in roots and key in child_parents
                    and op.get('action')=='update'and op['values']['Description']==roots[key]['Description']
                    and op.get('preserveOtherValues',True)is True and op.get('preserveUnspecifiedRows',True)is True,
                    'Root Description is not the exact parser-derived existing-child context')
            require(set(op)<={'id','entity','action','targetKey','values','preserveOtherValues','preserveUnspecifiedRows'},'Unknown parent-context operation fields')
        else:primary.append(op)
    return canonical_primary(primary)


def ordinary_design(baseline,primary_operations,baseline_sha256,scope=None,requested_description_edits=None):
    require(not requested_description_edits,'Language-qualified Description edits are outside this ordinary UPDATE increment')
    resolved=copy.deepcopy(scope or {})
    require(not any(k in resolved for k in('ordinaryState','translationState','recoveryMode','recoveryOriginSha256')),'Ordinary and recovery scopes cannot be mixed or supplied by the caller')
    primary=canonical_primary(primary_operations)
    resolved['ordinaryState']={'schemaVersion':SCHEMA,'mode':MODE,'baselineSha256':baseline_sha256,
        'sourceContractSha256':sha(contract_path()),'primaryOperations':primary}
    return {'operations':expected_operations(baseline,primary),'resolvedScope':resolved,
        'prerequisites':[{'name':'derived complete translation preservation','status':'validated','sourceContractSha256':sha(contract_path())}],
        'warnings':[]}


def validate_state(blueprint,baseline,baseline_sha256):
    scope=blueprint.get('resolvedScope',{})
    require(not any(k in scope for k in('translationState','recoveryMode','recoveryOriginSha256')),'Recovery authority cannot authorize ordinary updates')
    value=scope.get('ordinaryState')
    require(isinstance(value,dict)and set(value)=={'schemaVersion','mode','baselineSha256','sourceContractSha256','primaryOperations'},'Exact ordinary preservation state is required')
    require(value['schemaVersion']==SCHEMA and value['mode']==MODE and value['baselineSha256']==baseline_sha256
            and value['sourceContractSha256']==sha(contract_path()),'Ordinary baseline/source binding changed')
    require(not blueprint.get('explicitDefaults')and not blueprint.get('evidenceUnresolvedUpdateOverrides'),'Ordinary preservation permits no defaults or evidence overrides')
    primary=canonical_primary(value['primaryOperations']);require(primary==value['primaryOperations'],'Primary operation order/shape differs')
    expected=expected_operations(baseline,primary);actual=blueprint.get('operations')
    require(actual==expected,'Ordinary blueprint differs from exact business updates and complete baseline-derived preservation closure')
    return {'status':'passed','mode':MODE,'primaryUpdates':len(primary),
        'parentRows':sum(o['entity']==ROOT for o in expected),'translationRows':sum(o['entity']==TL for o in expected),
        'mappingRows':sum(o['entity']==CODE for o in expected),'baselineSha256':baseline_sha256,'sourceContractSha256':value['sourceContractSha256']}


def reverse_design(original,current,forward_blueprint,current_sha256,scope=None):
    """Fresh current-bound reverse business request; never reuse forward scope."""
    value=forward_blueprint.get('resolvedScope',{}).get('ordinaryState',{})
    require(value.get('schemaVersion')==SCHEMA,'Reverse requires an ordinary forward design')
    require(not any(k in(scope or{})for k in('ordinaryState','translationState','recoveryMode','recoveryOriginSha256')),'Reverse scope must be fresh')
    primary=canonical_primary(value.get('primaryOperations'))
    # Every changed/unchanged non-audit value must match the exact forward
    # expectation before restoration is even proposed.
    audit={'CreationDate','CreatedBy','LastUpdateDate','LastUpdatedBy','LastUpdateLogin'}
    tables={ROOT:ROOT_KEYS,CODE:CODE_KEYS,TL:TL_KEYS};expected=copy.deepcopy(original)
    for op in primary:
        rows=_index(expected[op['entity']],tables[op['entity']]);key=tuple(op['targetKey'][k]for k in tables[op['entity']]);require(key in rows,'Original reverse preimage is missing')
        rows[key].update(op['values'])
    for entity,keys in tables.items():
        left=_index(expected[entity],keys);right=_index(current[entity],keys)
        require(set(left)==set(right),'Reverse current row identities drifted')
        require(all({k:v for k,v in left[key].items()if k not in audit}=={k:v for k,v in right[key].items()if k not in audit}for key in left),'Reverse current non-audit values drifted beyond the forward request')
    reverse=[]
    for op in primary:
        keys=tables[op['entity']];row=_index(original[op['entity']],keys)[tuple(op['targetKey'][k]for k in keys)]
        reverse.append({**op,'values':{field:row[field]for field in op['values']}})
    return ordinary_design(current,reverse,current_sha256,scope)


def install(api):
    base_validate=api['_validate_blueprint'];base_requirements=api['_requirements'];base_reconcile=api['reconcile']
    base_rollback=api['make_rollback']
    def validate(contract,blueprint,baseline=None):
        base_validate(contract,blueprint,baseline)
        if 'ordinaryState'not in blueprint.get('resolvedScope',{}):return
        if baseline is None:raise api['AdapterError']('Ordinary preservation requires the exact current baseline')
        try:validate_state(blueprint,baseline.rows,baseline.archive_sha256)
        except ValueError as exc:raise api['AdapterError'](str(exc))from exc
    def requirements(contract,blueprint):
        result=base_requirements(contract,blueprint)
        if 'ordinaryState'in blueprint.get('resolvedScope',{}):
            root=blueprint['operations'][0]
            result.append({'id':f'REQ-{len(result)+1:03d}','kind':'ordinary_complete_rowsets','entity':ROOT,'operationId':root['id'],'targetKey':root['targetKey'],
                'requirement':'Preserve complete business identity sets in every task member; only explicit primary values may change.'})
        return result
    def reconcile(contract,baseline_path,candidate_path,blueprint_path,requirements_path,export_path):
        result=base_reconcile(contract,baseline_path,candidate_path,blueprint_path,requirements_path,export_path)
        blueprint=api['_read_json'](blueprint_path)
        if 'ordinaryState'not in blueprint.get('resolvedScope',{}):return result
        before=api['_read_package'](baseline_path,contract);after=api['_read_package'](export_path,contract);differences={}
        for entity in contract['package']['entities']:
            left=set(api['_row_index'](before,entity));right=set(api['_row_index'](after,entity))
            if left!=right:differences[entity['name']]={'missing':sorted(left-right),'added':sorted(right-left)}
        result['requirementMatrix'][-1].update(passed=not differences,requested='identical complete business identity sets',candidate='exact ordinary dependency closure',persisted='unchanged'if not differences else differences,
            detail='No row creation, deletion, reparenting or rekeying; literal values are checked by every other requirement.')
        result['mismatchCount']=sum(not r['passed']for r in result['requirementMatrix']);result['status']='FAIL'if result['mismatchCount']else'PASS'
        return result
    def public_validate(contract,baseline_path,blueprint_path):
        baseline_hash=sha(baseline_path);blueprint_hash=sha(blueprint_path)
        baseline=api['_read_package'](baseline_path,contract);blueprint=api['_read_json'](blueprint_path)
        validate(contract,blueprint,baseline)
        proof=validate_state(blueprint,baseline.rows,baseline.archive_sha256)
        canonical=lambda value:hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
        semantic={k:v for k,v in blueprint.items()if k!='confirmation'}
        primary=blueprint['resolvedScope']['ordinaryState']['primaryOperations']
        require(baseline.archive_sha256==baseline_hash==sha(baseline_path)and blueprint_hash==sha(blueprint_path),'Ordinary validation inputs changed while reading')
        return {'schemaVersion':'card-mapping-public-ordinary-proof-v1','valid':True,**proof,
            'status':'PASS','blueprintSha256':blueprint_hash,'designSha256':canonical(semantic),
            'primaryOperations':primary,'primaryOperationsSha256':canonical(primary),'operationsSha256':canonical(blueprint['operations']),
            'ordinaryStateSha256':canonical(blueprint['resolvedScope']['ordinaryState'])}
    def rollback(contract,template_path,before_path,current_path,forward_blueprint_path,rollback_blueprint_path,rollback_requirements_path,output_path):
        forward=api['_read_json'](forward_blueprint_path)
        if 'ordinaryState'not in forward.get('resolvedScope',{}):
            return base_rollback(contract,template_path,before_path,current_path,forward_blueprint_path,rollback_blueprint_path,rollback_requirements_path,output_path)
        api['_validate_new_outputs']([rollback_blueprint_path,rollback_requirements_path,output_path],[template_path,before_path,current_path,forward_blueprint_path])
        before=api['_read_package'](before_path,contract);current=api['_read_package'](current_path,contract)
        require(all(before.metadata[k]==current.metadata[k]for k in('ProcessEnv','ProcessRelease')),'Reverse source environment/release changed')
        validate(contract,forward,before)
        scope={k:v for k,v in forward.get('resolvedScope',{}).items()if k!='ordinaryState'}
        design=reverse_design(before.rows,current.rows,forward,current.archive_sha256,scope)
        blueprint=api['_normalized_blueprint'](contract,design);validate(contract,blueprint,current)
        req=requirements(contract,blueprint)
        api['_write_json'](rollback_blueprint_path,blueprint);api['_write_json'](rollback_requirements_path,req)
        report=api['build_candidate'](contract,template_path,current_path,rollback_blueprint_path,rollback_requirements_path,output_path)
        report['rollbackOfDesignSha256']=api['_sha256_bytes'](api['_canonical_bytes'](forward))
        report['rollbackScope']='Reverse only explicit ordinary business changes; freshly derive complete current-bound translation preservation.'
        return report
    def guarded(function):
        def call(*args,**kwargs):
            try:return function(*args,**kwargs)
            except (ValueError,KeyError,TypeError)as exc:raise api['AdapterError'](str(exc))from exc
        return call
    api.update(_validate_blueprint=validate,_requirements=requirements,reconcile=reconcile,validate_ordinary_state=guarded(public_validate),make_rollback=guarded(rollback))
