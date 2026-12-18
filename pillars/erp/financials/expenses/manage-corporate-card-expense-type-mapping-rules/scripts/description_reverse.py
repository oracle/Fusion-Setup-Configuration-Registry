"""Bounded explicit-language inverse workbook proof; no execution authority."""
import copy
import importlib.util
import json
from pathlib import Path

def load(name,file):
    spec=importlib.util.spec_from_file_location(name,Path(__file__).with_name(file));module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
desc=load('_reverse_description_state','description_state.py')
inputs=load('_reverse_description_inputs','description_inputs.py')
paths=load('_description_reverse_paths','ordinary_reverse.py')
ROLES=paths.ROLES
SCHEMA='card-mapping-description-reverse-lineage-v1'
require,sha,digest,artifact=paths.require,paths.sha,paths.digest,paths.artifact
def contract_path():return Path(__file__).resolve().parents[1]/'references/description-reverse-contract.json'
def without_lineage(blueprint):
    value=copy.deepcopy(blueprint);value['resolvedScope'].pop('descriptionReverse',None);return value

def attach_lineage(design,lineage):
    require(isinstance(lineage,dict)and set(lineage)=={'schemaVersion','sourceContractSha256',*ROLES}
            and lineage['schemaVersion']==SCHEMA and lineage['sourceContractSha256']==sha(contract_path()),'Description reverse exact lineage/source contract differs')
    value=copy.deepcopy(design);scope=value.get('resolvedScope',{})
    require('descriptionState'in scope and set(scope)<={'descriptionState','environment','taskCode'},'Description reverse requires a new isolated Description design')
    scope['descriptionReverse']=copy.deepcopy(lineage);return value

def eligible(forward):
    state=forward['resolvedScope']['descriptionState'];edit=state['requestedEdit'];language=edit['language']
    affected=[r for r in state['baselineTranslations']if r['targetKey']['Language']==language or r['values']['SourceLang']==language]
    require(affected and all(r['values']['SourceLang']==language for r in affected),'Description reverse would change original SourceLang ownership')
    texts={r['values']['Description']for r in affected}
    require(len(texts)==1,'Description reverse has nonuniform affected physical preimages')
    original=next(iter(texts));desc.requested_edit([{**edit,'description':original}])
    require(original!=edit['description'],'Description reverse cannot qualify a no-op')
    return {**edit,'description':original},affected

def eligibility(blueprint,baseline,contract):
    value=blueprint['resolvedScope']['descriptionState'];edit=value['requestedEdit']
    affected=[r for r in value['baselineTranslations']if r['targetKey']['Language']==edit['language']or r['values']['SourceLang']==edit['language']]
    parent=tuple(edit['targetKey'][k]for k in desc.ROOT_KEYS)
    final={tuple(r['targetKey'][k]for k in desc.TL_KEYS):r['values']for r in value['finalTranslations']}
    def physical(after):
        result={}
        for entity in contract['package']['entities']:
            rows=[]
            for row in baseline.rows[entity['name']]:
                row={k:v for k,v in row.items()if k not in entity['auditFields']}
                key=tuple(row[k]for k in entity['keyFields'])
                if entity['name']==desc.ROOT and key==parent:row.pop('Description')
                if after and entity['name']==desc.TL and key in final:row.update(final[key])
                rows.append(row)
            result[entity['name']]=sorted(rows,key=lambda r:tuple(r[k]for k in entity['keyFields']))
        return result
    identities={e['name']:sorted(tuple(row[k]for k in e['keyFields'])for row in baseline.rows[e['name']])for e in contract['package']['entities']}
    result={'schemaVersion':'card-mapping-description-bounded-inverse-eligibility-v1','eligible':False,
        'parent':edit['targetKey'],'language':edit['language'],'originalDescription':None,
        'affectedTranslationKeys':[r['targetKey']for r in affected],
        'baselineTranslationsSha256':digest(value['baselineTranslations']),'finalTranslationsSha256':digest(value['finalTranslations']),
        'physicalBeforeSha256':digest(physical(False)),'physicalAfterSha256':digest(physical(True)),
        'identitySetSha256':digest(identities),'reverseContractSha256':sha(contract_path())}
    try:
        inverse,_=eligible(blueprint);result.update(eligible=True,originalDescription=inverse['description'])
    except ValueError:pass
    return result

def compare(api,contract,expected,current,parent,allowed):
    """Every identity/non-audit literal exact, except one declared VL projection."""
    observed=None
    for entity in contract['package']['entities']:
        left=api['_row_index'](expected,entity);right=api['_row_index'](current,entity)
        require(set(left)==set(right),'Description reverse source row identity sets differ')
        for key,row in left.items():
            for field,value in row.items():
                if field in entity['auditFields']:continue
                actual=right[key][field]
                if entity['name']==desc.ROOT and key==parent and field=='Description':
                    require(actual in allowed,'Description root projection is absent from exact same-parent final TL state')
                    observed={'beforeContext':value,'observedCurrent':actual,'changed':actual!=value,'allowedDescriptions':sorted(allowed),'infersExportLanguage':False}
                else:require(actual==value,'Description reverse current has an unexpected non-audit field difference: '+entity['name']+'.'+field)
    return observed

def verify(api,contract,blueprint,current,mutable_paths=()):
    scope=blueprint.get('resolvedScope',{})
    require(isinstance(scope,dict)and set(scope)<={'descriptionState','descriptionReverse','environment','taskCode'},'Description reverse contains unknown or mixed authority')
    value=scope.get('descriptionReverse')
    require(isinstance(value,dict)and set(value)=={'schemaVersion','sourceContractSha256',*ROLES}
            and value['schemaVersion']==SCHEMA and value['sourceContractSha256']==sha(contract_path()),'Exact Description reverse lineage is required')
    require(blueprint.get('requestSha256')==value['reverseWorkbook']['sha256'],'Normalized Description inverse request identity differs from its actual workbook')
    refs={};projects=set()
    for role in ROLES:
        path,project=artifact(value[role]);refs[role]=path;projects.add(project)
    require(len(projects)==1 and len(set(refs.values()))==len(ROLES),'Description reverse roles must be distinct artifacts in one exact project')
    current_ref={'path':str(current.path),'sha256':current.archive_sha256};_,project=artifact(current_ref)
    require(project==next(iter(projects))and current.path not in refs.values(),'Current Description baseline must be a distinct source in the same project')
    require(not set(refs.values())&{Path(p).absolute()for p in mutable_paths},'Description lineage aliases mutable output')
    forward=api['_read_json'](refs['forwardBlueprint']);fs=forward.get('resolvedScope',{})
    require(isinstance(fs,dict)and 'descriptionState'in fs and 'descriptionInputs'in fs and set(fs)<={'descriptionState','descriptionInputs','environment','taskCode'},'Forward must be an original workbook-bound explicit-language Description design without reverse/recovery authority')
    before=api['_read_package'](refs['before'],contract)
    require(all(before.metadata[k]==current.metadata[k]for k in('ProcessEnv','ProcessRelease')),'Description reverse source environment/release differs')
    require(all(api['_schema_fingerprint'](contract,p)==contract['package']['schemaFingerprint']for p in(before,current)),'Description reverse source schema differs')
    forward_state=copy.deepcopy(forward);forward_state['resolvedScope'].pop('descriptionInputs')
    inputs.verify(forward,before,contract)
    desc.validate_state(forward_state,before.rows,before.archive_sha256)
    inverse,affected=eligible(forward)
    report=api['validate_candidate'](contract,refs['forwardTemplate'],refs['before'],refs['forwardBlueprint'],refs['forwardRequirements'],refs['forwardCandidate'])
    require(report.get('status')=='PASS'and not report.get('errors')and not report.get('unresolvedWarnings')and report.get('descriptionUpdateProof',{}).get('inputBindingValidated')is True
            and report.get('descriptionUpdateProof',{}).get('exactZipLookupValidated')is True,'Actual workbook-bound forward candidate/requirements/exact-ZIP lookups failed validation')
    state=fs['descriptionState'];parent=tuple(inverse['targetKey'][k]for k in desc.ROOT_KEYS)
    # Apply the independently rederived full forward TL graph to original rows;
    # its serialized root context remains original, while readback is typed VL.
    expected=copy.deepcopy(before)
    values={tuple(r['targetKey'][k]for k in desc.TL_KEYS):r['values']for r in state['finalTranslations']}
    for row in expected.rows[desc.TL]:
        key=tuple(row[k]for k in desc.TL_KEYS)
        if key in values:row.update(values[key])
    projection=compare(api,contract,expected,current,parent,{r['values']['Description']for r in state['finalTranslations']})
    actual=without_lineage(blueprint);desc.validate_state(actual,current.rows,current.archive_sha256)
    wanted=desc.description_design(current.rows,[inverse],current.archive_sha256,{k:v for k,v in scope.items()if k in('environment','taskCode')})
    require(actual['operations']==wanted['operations']and actual['resolvedScope']==wanted['resolvedScope'],'Inverse differs from exact physical preimages and current complete TL closure')
    require(wanted['resolvedScope']['descriptionState']['finalTranslations']==state['baselineTranslations'],'Inverse cannot restore every original physical translation')
    intake=load('_description_reverse_intake','workbook_intake.py');snapshot=json.loads(refs['currentLookupSnapshot'].read_text())
    for item in(fs,scope):
        require(('environment'not in item or item['environment']==snapshot['environment'])and('taskCode'not in item or item['taskCode']==contract['task']['code']),'Description reverse environment/task context differs')
    result=intake.validate(intake.read_workbook(refs['reverseWorkbook']),intake.read_package(current.path,snapshot['environment']),snapshot,snapshot['environment'],current.archive_sha256)
    require(result.get('status')=='validated'and not result.get('issues')and not result.get('operations')and result.get('requestedDescriptionEdits')==[inverse],'Actual inverse workbook/lookups differ from the exact bounded Description request')
    proof={'schemaVersion':'fscr-public-reverse-update-proof-v1','restorationVerified':True,
        'forwardDesignSha256':digest({k:v for k,v in forward.items()if k!='confirmation'}),'forwardBlueprintSha256':value['forwardBlueprint']['sha256'],
        'beforeSha256':before.archive_sha256,'forwardCandidateSha256':value['forwardCandidate']['sha256'],
        'currentSha256':current.archive_sha256,'reverseOperationsSha256':digest(blueprint['operations'])}
    bounded={'schemaVersion':'card-mapping-bounded-description-reverse-proof-v1','sourceContractSha256':sha(contract_path()),
        'language':inverse['language'],'originalDescription':inverse['description'],'affectedOriginalRowsSha256':digest(affected),
        'affectedRows':len(affected),'physicalPreimagesRestorable':True,'currentRootProjection':projection,
        'meaning':'Offline bounded inverse/preimage validation only; no persisted restoration, tester admission or native approval.'}
    for role in ROLES:artifact(value[role])
    artifact(current_ref)
    require(value['sourceContractSha256']==sha(contract_path()),'Description reverse source contract changed during proof')
    require(state['sourceContractSha256']==sha(desc.contract_path()),'Description forward source contract changed during reverse proof')
    return proof,bounded

def install(api):
    candidate=api['validate_candidate'];normalize=api['normalize_design'];determinism=api['determinism_check'];public=api['validate_description_state']
    normalized=api['_normalized_blueprint']
    def checked(contract,blueprint,baseline):return verify(api,contract,blueprint,baseline)
    api['_verify_description_reverse']=checked
    api['_bounded_description_eligibility']=eligibility
    api['_verify_description_inputs']=inputs.verify
    def reverse_input_proof(bp):
        value=bp['resolvedScope']['descriptionReverse']
        return {'inputBindingSchema':'card-mapping-description-workbook-proof-v1','inputBindingValidated':True,
            'workbookSha256':value['reverseWorkbook']['sha256'],'lookupSnapshotSha256':value['currentLookupSnapshot']['sha256']}
    def request_ref(design):
        scope=design.get('resolvedScope',{})
        require(not('descriptionInputs'in scope and'descriptionReverse'in scope),'Description forward and inverse input authorities cannot mix')
        if 'descriptionInputs'in scope:return scope['descriptionInputs']['workbook']
        if 'descriptionReverse'in scope:return scope['descriptionReverse']['reverseWorkbook']
        return None
    def normalized_blueprint(contract,design):
        result=normalized(contract,design);ref=request_ref(design)
        if ref is not None:
            require('requestSha256'not in design or design['requestSha256']==ref['sha256'],'Design declares a different Description request identity')
            result['requestSha256']=ref['sha256']
        return result
    def exact_lookup(result,template_path,baseline_path,blueprint_path,requirements_path,package_path,blueprint):
        proof=result.get('descriptionUpdateProof')
        if proof is None:return result
        proof.update(exactZipLookupValidated=False,exactZipLookupProof=None)
        if proof.get('inputBindingValidated')is not True:return result
        scope=blueprint['resolvedScope']
        snapshot_ref=scope['descriptionReverse']['currentLookupSnapshot']if'descriptionReverse'in scope else scope['descriptionInputs']['lookupSnapshot']
        snapshot_path,_=artifact(snapshot_ref)
        if 'descriptionReverse'in scope:
            source_refs=[scope['descriptionReverse'][role]for role in ROLES]
            forward=api['_read_json'](Path(scope['descriptionReverse']['forwardBlueprint']['path']))
            source_refs.extend(forward['resolvedScope']['descriptionInputs'][role]for role in('workbook','lookupSnapshot'))
        else:source_refs=[scope['descriptionInputs'][role]for role in('workbook','lookupSnapshot')]
        source_paths=[artifact(ref)[0]for ref in source_refs]
        tracked=(template_path,baseline_path,blueprint_path,requirements_path,package_path,snapshot_path,desc.contract_path(),contract_path(),*source_paths)
        hashes={str(p):sha(p)for p in tracked}
        snapshot=json.loads(snapshot_path.read_text())
        from preflight_candidate import check
        check_result=check(package_path,baseline_path,snapshot,snapshot['environment'],blueprint_path)
        require(check_result.get('status')=='passed'and check_result.get('networkRequests')==0,'Description exact-ZIP lookup preflight did not pass offline')
        for ref in source_refs:artifact(ref)
        require(all(sha(p)==h for p,h in hashes.items()),'Description exact-ZIP candidate/source changed during lookup preflight')
        require(proof['sourceContractSha256']==sha(desc.contract_path()),'Description contract changed before exact-ZIP proof')
        require(all(proof.get(field)==hashes[str(path)]for field,path in(
            ('candidateSha256',package_path),('baselineSha256',baseline_path),('blueprintSha256',blueprint_path),
            ('templateSha256',template_path),('requirementsSha256',requirements_path),('lookupSnapshotSha256',snapshot_path))),
            'Description validation/input proof differs from exact-ZIP source bindings')
        proof.update(exactZipLookupValidated=True,exactZipLookupProof={'schemaVersion':'card-mapping-description-exact-zip-lookup-proof-v1','status':'PASS',
            'candidateSha256':hashes[str(package_path)],'baselineSha256':hashes[str(baseline_path)],
            'lookupSnapshotSha256':hashes[str(snapshot_path)],'blueprintSha256':hashes[str(blueprint_path)]})
        return result
    def validate_candidate(contract,template_path,baseline_path,blueprint_path,requirements_path,package_path):
        hashes={str(p):sha(p)for p in(template_path,baseline_path,blueprint_path,requirements_path,package_path)}
        result=candidate(contract,template_path,baseline_path,blueprint_path,requirements_path,package_path)
        blueprint=api['_read_json'](blueprint_path)
        if 'descriptionReverse'not in blueprint.get('resolvedScope',{}):return exact_lookup(result,template_path,baseline_path,blueprint_path,requirements_path,package_path,blueprint)
        require(result.get('status')=='PASS'and not result.get('errors')and not result.get('unresolvedWarnings'),'Description inverse candidate must pass standard validation')
        proof,bounded=verify(api,contract,blueprint,api['_read_package'](baseline_path,contract),(blueprint_path,requirements_path,package_path))
        require(all(sha(p)==h for p,h in hashes.items()),'Description reverse candidate/source changed during proof')
        result.update(reverseUpdateProof=proof,boundedDescriptionReverseProof=bounded,rollbackOfDesignSha256=proof['forwardDesignSha256'])
        result['descriptionUpdateProof'].update(reverse_input_proof(blueprint))
        return exact_lookup(result,template_path,baseline_path,blueprint_path,requirements_path,package_path,blueprint)
    def normalize_design(contract,baseline_path,request_path,design_path):
        hashes={str(p):sha(p)for p in(baseline_path,request_path,design_path)}
        design=api['_read_json'](design_path);ref=request_ref(design)
        if ref is not None:
            bound,_=artifact(ref)
            require(Path(request_path).absolute()==bound and hashes[str(request_path)]==ref['sha256'],'Normalize request must be the exact canonical bound Description workbook, not an alias or different request')
        result=normalize(contract,baseline_path,request_path,design_path);blueprint,preview,_=result
        if 'descriptionReverse'in blueprint.get('resolvedScope',{}):
            require(Path(request_path).absolute()==Path(blueprint['resolvedScope']['descriptionReverse']['reverseWorkbook']['path']),'Normalize must use the bound actual inverse workbook')
            proof,bounded=verify(api,contract,blueprint,api['_read_package'](baseline_path,contract))
            preview.update(rollbackOfDesignSha256=proof['forwardDesignSha256'],boundedDescriptionReverse=bounded)
        require(all(sha(p)==h for p,h in hashes.items()),'Description normalize request/design/baseline changed during proof')
        if ref is not None:require(blueprint.get('requestSha256')==preview.get('requestSha256')==ref['sha256'],'Normalized Description request/preview/workbook identities differ')
        return result
    def repeat(*args,**kwargs):
        result=determinism(*args,**kwargs)
        bp=api['_read_json'](args[3]if len(args)>3 else kwargs['blueprint_path'])
        if 'descriptionReverse'in bp.get('resolvedScope',{}):result['identical']=result.get('identicalBytes')is True and result.get('firstSha256')==result.get('secondSha256')
        return result
    def validate_public(contract,baseline_path,blueprint_path):
        result=public(contract,baseline_path,blueprint_path);bp=api['_read_json'](blueprint_path)
        if 'descriptionReverse'in bp.get('resolvedScope',{}):
            proof,bounded=verify(api,contract,bp,api['_read_package'](baseline_path,contract));result.update(reverseUpdateProof=proof,boundedDescriptionReverseProof=bounded,**reverse_input_proof(bp))
        return result
    def guarded(fn):
        def call(*args,**kwargs):
            try:return fn(*args,**kwargs)
            except(ValueError,KeyError,TypeError,AttributeError)as exc:raise api['AdapterError'](str(exc))from exc
        return call
    api.update(_normalized_blueprint=guarded(normalized_blueprint),validate_candidate=guarded(validate_candidate),normalize_design=guarded(normalize_design),determinism_check=guarded(repeat),validate_description_state=guarded(validate_public))
