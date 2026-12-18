"""Task-owned public reverse-workbook proof. No native approval or live calls."""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path

_spec=importlib.util.spec_from_file_location('_reverse_ordinary',Path(__file__).with_name('ordinary_state.py'))
ordinary=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(ordinary)
ROLES={'before','forwardBlueprint','forwardRequirements','forwardTemplate','forwardCandidate','currentLookupSnapshot','reverseWorkbook'}
SCHEMA='card-mapping-ordinary-reverse-lineage-v1'


class ReverseProofError(ValueError):pass
def require(ok,message):
    if not ok:raise ReverseProofError(message)
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def contract_path():return Path(__file__).resolve().parents[1]/'references/ordinary-reverse-contract.json'


def artifact(ref):
    require(isinstance(ref,dict)and set(ref)=={'path','sha256'},'Reverse lineage requires exact artifact references')
    path=Path(ref['path'])
    require(path.is_absolute()and path.resolve()==path and path.is_file()and not any(p.is_symlink()for p in(path,*path.parents)),
            'Reverse lineage artifact is missing, linked or noncanonical')
    project=next((p for p in path.parents if(p/'state/project-state.json').is_file()),None)
    require(project and project.name!='_template'and(path.is_relative_to(project/'artifacts')or path.is_relative_to(project/'exports')),
            'Reverse lineage artifact must belong to initialized project artifacts/exports')
    state_path=project/'state/project-state.json'
    require(state_path.resolve()==state_path and not any(p.is_symlink()for p in(state_path,*state_path.parents)),'Project authoring state is linked or noncanonical')
    state=json.loads(state_path.read_text())
    require(state.get('project_id')==project.name and state.get('status')in('initialized','in_progress','blocked','ready_for_review'),
            'Reverse proof requires the exact active initialized authoring project')
    require(sha(path)==ref['sha256'],'Reverse lineage artifact hash changed')
    return path,project


def attach_lineage(design,lineage):
    require(isinstance(lineage,dict)and set(lineage)=={'schemaVersion','sourceContractSha256',*ROLES}
            and lineage['schemaVersion']==SCHEMA and lineage['sourceContractSha256']==sha(contract_path()),'Reverse lineage schema/source contract differs')
    result=copy.deepcopy(design);scope=result.setdefault('resolvedScope',{})
    require('ordinaryState'in scope and'ordinaryReverse'not in scope,'Reverse lineage requires a fresh ordinary workbook design')
    scope['ordinaryReverse']=copy.deepcopy(lineage)
    return result


def verify(api,contract,blueprint,current,mutable_paths=()):
    reverse_scope=blueprint.get('resolvedScope',{})
    require(isinstance(reverse_scope,dict)and set(reverse_scope)<={'environment','taskCode','ordinaryState','ordinaryReverse'},
            'Reverse scope contains unknown Description/recovery/context authority')
    value=reverse_scope.get('ordinaryReverse')
    require(isinstance(value,dict)and set(value)=={'schemaVersion','sourceContractSha256',*ROLES}
            and value['schemaVersion']==SCHEMA and value['sourceContractSha256']==sha(contract_path()),'Exact ordinary reverse lineage is required')
    paths={};projects=set()
    for role in ROLES:
        path,project=artifact(value[role]);paths[role]=path;projects.add(project)
    require(len(projects)==1 and len(set(paths.values()))==len(ROLES),'Reverse roles must be distinct artifacts in one exact project')
    project=next(iter(projects))
    require(current.path.resolve()==current.path and(current.path.is_relative_to(project/'artifacts')or current.path.is_relative_to(project/'exports')),
            'Current reverse baseline belongs to another project/path')
    require(not set(paths.values())&{Path(p).absolute()for p in mutable_paths},'Reverse lineage aliases a mutable candidate/design/output')
    forward=api['_read_json'](paths['forwardBlueprint']);scope=forward.get('resolvedScope',{})
    require(isinstance(scope,dict)and'ordinaryState'in scope and set(scope)<={'ordinaryState','environment','taskCode'},
            'Forward must be an original ordinary UPDATE, without recursive/recovery/context authority')
    before=api['_read_package'](paths['before'],contract)
    require(all(before.metadata[k]==current.metadata[k]for k in('ProcessEnv','ProcessRelease')),'Reverse original/current environment or release differs')
    expected_schema=contract['package']['schemaFingerprint']
    require(api['_schema_fingerprint'](contract,before)==expected_schema==api['_schema_fingerprint'](contract,current),'Reverse source schema differs')
    ordinary.validate_state(forward,before.rows,before.archive_sha256)
    # Do not trust a historical PASS string: replay actual public task semantics.
    forward_report=api['validate_candidate'](contract,paths['forwardTemplate'],paths['before'],paths['forwardBlueprint'],paths['forwardRequirements'],paths['forwardCandidate'])
    require(forward_report.get('status')=='PASS'and not forward_report.get('errors')and not forward_report.get('unresolvedWarnings'),
            'Bound actual forward candidate/requirements do not validate')
    primary=forward['resolvedScope']['ordinaryState']['primaryOperations']
    tables={ordinary.ROOT:ordinary.ROOT_KEYS,ordinary.CODE:ordinary.CODE_KEYS,ordinary.TL:ordinary.TL_KEYS}
    for op in primary:
        original=ordinary._index(before.rows[op['entity']],tables[op['entity']])[tuple(op['targetKey'][k]for k in tables[op['entity']])]
        require(all(ordinary._literal(original[field])for field in op['values']),'Original primary preimage cannot be restored without unqualified Clear/null transport')
    # reverse_design proves every current row/key/non-audit value equals the full
    # forward-applied original and computes only original business preimages.
    expected=ordinary.reverse_design(before.rows,current.rows,forward,current.archive_sha256)
    actual_scope={k:v for k,v in blueprint.get('resolvedScope',{}).items()if k!='ordinaryReverse'}
    ordinary.validate_state({**blueprint,'resolvedScope':actual_scope},current.rows,current.archive_sha256)
    require(blueprint['operations']==expected['operations']and actual_scope['ordinaryState']==expected['resolvedScope']['ordinaryState'],
            'Reverse design differs from exact original preimages and freshly derived current dependency closure')
    spec=importlib.util.spec_from_file_location('_reverse_workbook',Path(__file__).with_name('workbook_intake.py'))
    intake=importlib.util.module_from_spec(spec);spec.loader.exec_module(intake)
    snapshot=json.loads(paths['currentLookupSnapshot'].read_text())
    for candidate_scope in(scope,reverse_scope):
        require(('environment'not in candidate_scope or candidate_scope['environment']==snapshot['environment'])
                and('taskCode'not in candidate_scope or candidate_scope['taskCode']==contract['task']['code']),
                'Forward/reverse scope environment or task identity differs from actual source roles')
    model=intake.read_workbook(paths['reverseWorkbook'])
    current_rows=intake.read_package(current.path,snapshot['environment'])
    result=intake.validate(model,current_rows,snapshot,snapshot['environment'],current.archive_sha256)
    require(result.get('status')=='validated'and not result.get('issues')and not result.get('requestedDescriptionEdits'),
            'Actual reverse workbook/current lookups failed or contain Description/no-op requests')
    require(ordinary.business_operations(result,current_rows)==expected['resolvedScope']['ordinaryState']['primaryOperations'],
            'Actual reverse workbook differs from exact inverse original business values')
    proof={'schemaVersion':'fscr-public-reverse-update-proof-v1','restorationVerified':True,
        'forwardDesignSha256':digest({k:v for k,v in forward.items()if k!='confirmation'}),
        'forwardBlueprintSha256':value['forwardBlueprint']['sha256'],'beforeSha256':before.archive_sha256,
        'forwardCandidateSha256':value['forwardCandidate']['sha256'],'currentSha256':current.archive_sha256,
        'reverseOperationsSha256':digest(blueprint['operations'])}
    for role in ROLES:artifact(value[role])
    require(sha(current.path)==current.archive_sha256,'Current baseline changed during reverse proof')
    return proof


def install(api):
    base_validate=api['_validate_blueprint'];base_candidate=api['validate_candidate'];base_normalize=api['normalize_design']
    base_determinism=api['determinism_check']
    def validate(contract,blueprint,baseline=None):
        base_validate(contract,blueprint,baseline)
        if 'ordinaryReverse'not in blueprint.get('resolvedScope',{}):return
        if baseline is None:raise api['AdapterError']('Reverse proof requires the exact current baseline')
        verify(api,contract,blueprint,baseline)
    def candidate(contract,template_path,baseline_path,blueprint_path,requirements_path,package_path):
        hashes={str(p):sha(p)for p in(template_path,baseline_path,blueprint_path,requirements_path,package_path)}
        result=base_candidate(contract,template_path,baseline_path,blueprint_path,requirements_path,package_path)
        blueprint=api['_read_json'](blueprint_path)
        if 'ordinaryReverse'not in blueprint.get('resolvedScope',{}):return result
        require(result.get('status')=='PASS'and not result.get('errors')and not result.get('unresolvedWarnings'),'Reverse candidate must validate before proof is emitted')
        current=api['_read_package'](baseline_path,contract)
        proof=verify(api,contract,blueprint,current,(blueprint_path,requirements_path,package_path))
        require(all(sha(p)==h for p,h in hashes.items())and result.get('candidateSha256')==hashes[str(package_path)]
                and result.get('baselineSha256')==hashes[str(baseline_path)]and result.get('templateSha256')==hashes[str(template_path)],
                'Reverse validation inputs changed during proof')
        result.update(reverseUpdateProof=proof,rollbackOfDesignSha256=proof['forwardDesignSha256'],
            reverseProofMeaning='Offline reverse-workbook/preimage proof only; no persisted restoration or load authority.')
        return result
    def normalize(contract,baseline_path,request_path,design_path):
        hashes={str(p):sha(p)for p in(baseline_path,request_path,design_path)}
        blueprint,preview,requirements=base_normalize(contract,baseline_path,request_path,design_path)
        if 'ordinaryReverse'not in blueprint.get('resolvedScope',{}):return blueprint,preview,requirements
        require(Path(request_path).absolute()==Path(blueprint['resolvedScope']['ordinaryReverse']['reverseWorkbook']['path']),
                'Actual normalize request must be the bound reverse workbook')
        proof=verify(api,contract,blueprint,api['_read_package'](baseline_path,contract))
        require(all(sha(p)==h for p,h in hashes.items()),'Reverse normalize inputs changed during proof')
        preview['rollbackOfDesignSha256']=proof['forwardDesignSha256']
        preview['reverseProofMeaning']='Offline reverse-workbook/preimage proof; standalone confirmation and native import approval remain separate.'
        return blueprint,preview,requirements
    def guarded(fn):
        def call(*args,**kwargs):
            try:return fn(*args,**kwargs)
            except(ValueError,KeyError,TypeError,AttributeError)as exc:raise api['AdapterError'](str(exc))from exc
        return call
    def determinism(contract,template_path,baseline_path,blueprint_path,requirements_path):
        result=base_determinism(contract,template_path,baseline_path,blueprint_path,requirements_path)
        blueprint=api['_read_json'](blueprint_path)
        if 'ordinaryReverse'in blueprint.get('resolvedScope',{}):
            # Existing public-protocol-v1 consumes `identical`; preserve the
            # native `identicalBytes` evidence and derive the compatibility
            # boolean only from its actual repeated byte hashes.
            result['identical']=result.get('identicalBytes')is True and result.get('firstSha256')==result.get('secondSha256')
        return result
    api.update(_validate_blueprint=guarded(validate),validate_candidate=guarded(candidate),normalize_design=guarded(normalize),determinism_check=guarded(determinism))
