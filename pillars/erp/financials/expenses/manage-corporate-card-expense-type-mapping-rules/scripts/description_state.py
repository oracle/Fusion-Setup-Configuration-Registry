"""Explicit named-language Description proposal; no execution authority.

Final physical TL state is derived simultaneously from the complete baseline.
Only the selected parent's root VL Description gets typed projection semantics.
Reverse execution stays blocked pending exact-preimage cleanup qualification.
"""
import copy
import hashlib
import importlib.util
import json
from pathlib import Path

_spec=importlib.util.spec_from_file_location('_description_literals',Path(__file__).with_name('translation_state.py'))
_literal_module=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(_literal_module)
ROOT,TL,ROOT_KEYS,TL_KEYS,FIELDS=(_literal_module.ROOT,_literal_module.TL,_literal_module.ROOT_KEYS,_literal_module.TL_KEYS,_literal_module.FIELDS)
_index,_selected,_literal,sha=(_literal_module._index,_literal_module._selected,_literal_module._literal,_literal_module.sha)
SCHEMA='card-mapping-description-state-v1'
MODE='explicit-language-description'
SOURCE_IDS=['SRC-FW-OA','SRC-FW-CSV','SRC-FW-IDENTITY','SRC-CODE-21','SRC-CODE-24','SRC-CODE-25','SRC-EXPLICIT-LANGUAGE-DESCRIPTION-POLICY']


class DescriptionStateError(ValueError):pass
def require(value,message):
    if not value:raise DescriptionStateError(message)
def contract_path():return Path(__file__).resolve().parents[1]/'references/description-state-contract.json'
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()


def requested_edit(edits):
    require(isinstance(edits,list)and len(edits)==1,'This Description proposal requires exactly one explicit existing-parent language edit')
    edit=copy.deepcopy(edits[0])
    require(isinstance(edit,dict)and set(edit)=={'targetKey','language','description','clear'},'Description request schema differs')
    require(isinstance(edit['targetKey'],dict)and set(edit['targetKey'])==set(ROOT_KEYS)and all(_literal(v)for v in edit['targetKey'].values()),'Description target must be complete existing identity')
    require(edit['clear']is False and edit['description']!='Clear'and _literal(edit['language'])and len(edit['language'])<=4
            and _literal(edit['description'])and len(edit['description'])<=240,'Description Clear/null/multiline/untrimmed/oversize values are not qualified')
    return edit


def derive(baseline,edit):
    parent=tuple(edit['targetKey'][k]for k in ROOT_KEYS);roots=_index(baseline[ROOT],ROOT_KEYS)
    require(parent in roots,'Description parent is missing from exact current baseline')
    source=_selected(baseline,parent,allow_blank_description=True);language=edit['language'];description=edit['description']
    require(any(key[-1]==language for key in source),'Selected Description Language is not an existing translation of this parent')
    root_description=roots[parent].get('Description')
    require(root_description in {r['Description']for r in source.values()},'Baseline root projection is absent from its own complete TL state')
    before=[];after=[];changed=False
    for key,row in sorted(source.items()):
        pre={'targetKey':dict(zip(TL_KEYS,key)),'values':{f:row[f]for f in FIELDS}}
        final=copy.deepcopy(pre)
        # Always evaluate the original baseline graph, never a partially edited row.
        if row['Language']==language or row['SourceLang']==language:
            final['values']={'Description':description,'SourceLang':language}
        changed|=final!=pre;before.append(pre);after.append(final)
    require(changed,'Explicit Description request makes no physical TL state change')
    context={'targetKey':dict(edit['targetKey']),'values':{'Description':root_description}}
    operations=[{'entity':ROOT,'action':'update',**context,'operationRole':'parent-context'}]
    operations +=[{'entity':TL,'action':'update',**row,'operationRole':'derived-language-effect'if row!=prior else'derived-preservation'}for row,prior in zip(after,before)]
    for index,op in enumerate(operations,1):op.update(id=f'DESC-{index:03d}',preserveOtherValues=True,preserveUnspecifiedRows=True)
    return context,before,after,operations


def description_design(baseline,requested_edits,baseline_sha256,scope=None,business_operations=None):
    require(not business_operations,'Mixed default/child and Description business requests are outside this proposal')
    resolved=copy.deepcopy(scope or{})
    require(set(resolved)<={'environment','taskCode'},'Description cannot mix unknown/preservation/recovery/reverse authorities')
    edit=requested_edit(requested_edits);context,before,after,operations=derive(baseline,edit)
    resolved['descriptionState']={'schemaVersion':SCHEMA,'mode':MODE,'baselineSha256':baseline_sha256,'sourceContractSha256':sha(contract_path()),
        'requestedEdit':edit,'rootContext':context,'baselineTranslations':before,'finalTranslations':after}
    return {'operations':operations,'resolvedScope':resolved,'prerequisites':[{'name':'explicit-language complete final TL state','status':'validated','sourceIds':SOURCE_IDS},
        {'name':'Description reverse qualification','status':'unqualified','contextOnly':True}], 'warnings':[]}


def validate_state(blueprint,baseline,baseline_sha256):
    scope=blueprint.get('resolvedScope',{});value=scope.get('descriptionState')
    require(isinstance(scope,dict)and set(scope)<={'descriptionState','environment','taskCode'},'Mixed Description and unknown/preservation/recovery/reverse state is prohibited')
    require(isinstance(value,dict)and set(value)=={'schemaVersion','mode','baselineSha256','sourceContractSha256','requestedEdit','rootContext','baselineTranslations','finalTranslations'},'Exact Description state is required')
    require(value['schemaVersion']==SCHEMA and value['mode']==MODE and value['baselineSha256']==baseline_sha256 and value['sourceContractSha256']==sha(contract_path()),'Description source/baseline binding changed')
    edit=requested_edit([value['requestedEdit']]);context,before,after,operations=derive(baseline,edit)
    require(value['rootContext']==context and value['baselineTranslations']==before and value['finalTranslations']==after and blueprint.get('operations')==operations,
            'Description plan differs from simultaneous exact baseline graph and complete final TL closure')
    require(not blueprint.get('explicitDefaults')and not blueprint.get('evidenceUnresolvedUpdateOverrides'),'Description permits no defaults or field overrides')
    return {'status':'passed','mode':MODE,'baselineSha256':baseline_sha256,'sourceContractSha256':value['sourceContractSha256'],
        'language':edit['language'],'translationRows':len(after),'affectedRows':sum(a!=b for a,b in zip(after,before)),
        'finalTranslationsSha256':digest(after),'rootProjectionKind':'translation_view_projection','reverseQualified':False}


def install(api):
    base_validate=api['_validate_blueprint'];base_requirements=api['_requirements'];base_reconcile=api['reconcile'];base_rollback=api['make_rollback']
    base_candidate=api['validate_candidate']
    def validate(contract,blueprint,baseline=None):
        base_validate(contract,blueprint,baseline)
        if 'descriptionState'not in blueprint.get('resolvedScope',{}):return
        if baseline is None:raise api['AdapterError']('Description requires exact current baseline')
        try:
            checked=blueprint
            if 'descriptionInputs'in blueprint.get('resolvedScope',{}):
                require('_verify_description_inputs'in api,'Description input verifier is not installed')
                api['_verify_description_inputs'](blueprint,baseline,contract)
                checked=copy.deepcopy(blueprint);checked['resolvedScope'].pop('descriptionInputs')
            if 'descriptionReverse'in blueprint.get('resolvedScope',{}):
                require('_verify_description_reverse'in api,'Description reverse verifier is not installed')
                api['_verify_description_reverse'](contract,blueprint,baseline)
                checked=copy.deepcopy(blueprint);checked['resolvedScope'].pop('descriptionReverse')
            validate_state(checked,baseline.rows,baseline.archive_sha256)
        except ValueError as exc:raise api['AdapterError'](str(exc))from exc
    def requirements(contract,blueprint):
        result=base_requirements(contract,blueprint)
        state=blueprint.get('resolvedScope',{}).get('descriptionState')
        if state is None:return result
        root=blueprint['operations'][0]
        matching=[r for r in result if r.get('kind')=='value'and r.get('operationId')==root['id']and r.get('field')=='Description']
        require(len(matching)==1,'Expected one exact root Description context requirement')
        matching[0].pop('requestedValue',None)
        matching[0].update(kind='translation_view_projection',requirement='Root Description is a same-parent final TL view projection; physical TL values remain exact.',
            allowedDescriptions=sorted({r['values']['Description']for r in state['finalTranslations']}),finalTranslationsSha256=digest(state['finalTranslations']),
            sourceContractSha256=state['sourceContractSha256'],sourceIds=SOURCE_IDS,candidateContextValue=state['rootContext']['values']['Description'])
        result.append({'id':f'REQ-{len(result)+1:03d}','kind':'description_complete_rowsets','entity':ROOT,'operationId':root['id'],'targetKey':root['targetKey'],
            'requirement':'Preserve exact complete identity sets across all task entities.'})
        return result
    def reconcile(contract,baseline_path,candidate_path,blueprint_path,requirements_path,export_path):
        result=base_reconcile(contract,baseline_path,candidate_path,blueprint_path,requirements_path,export_path)
        blueprint=api['_read_json'](blueprint_path);state=blueprint.get('resolvedScope',{}).get('descriptionState')
        if state is None:return result
        before=api['_read_package'](baseline_path,contract);candidate=api['_read_package'](candidate_path,contract);after=api['_read_package'](export_path,contract)
        req=api['_read_json'](requirements_path);byid={r['id']:r for r in req};entity=next(e for e in contract['package']['entities']if e['name']==ROOT)
        key=tuple(state['requestedEdit']['targetKey'][k]for k in ROOT_KEYS);allowed={r['values']['Description']for r in state['finalTranslations']}
        actual=api['_row_index'](after,entity).get(key);carried=api['_row_index'](candidate,entity).get(key);original=state['rootContext']['values']['Description']
        for row in result['requirementMatrix']:
            if byid[row['requirementId']]['kind']=='translation_view_projection':
                value=actual.get('Description')if actual else None
                row.update(passed=bool(carried and carried['Description']==original and value in allowed),requested=sorted(allowed),candidate=carried.get('Description')if carried else None,
                    persisted=value,detail='Typed view projection from exact same-parent final TL state; no language inferred or value canonicalized.',
                    projection={'kind':'translation_view_projection','sameParent':state['requestedEdit']['targetKey'],'changed':value!=original,
                        'finalTranslationsSha256':digest(state['finalTranslations']),'sourceContractSha256':state['sourceContractSha256']})
        differences={}
        for e in contract['package']['entities']:
            left=set(api['_row_index'](before,e));right=set(api['_row_index'](after,e))
            if left!=right:differences[e['name']]={'missing':sorted(left-right),'added':sorted(right-left)}
        result['requirementMatrix'][-1].update(passed=not differences,requested='identical complete identity sets',candidate='complete selected-parent TL closure',persisted='unchanged'if not differences else differences,detail='No added, deleted or rekeyed row is permitted.')
        result['mismatchCount']=sum(not r['passed']for r in result['requirementMatrix']);result['status']='FAIL'if result['mismatchCount']else'PASS'
        return result
    def public_validate(contract,baseline_path,blueprint_path):
        bh=sha(baseline_path);dh=sha(blueprint_path);baseline=api['_read_package'](baseline_path,contract);blueprint=api['_read_json'](blueprint_path)
        validate(contract,blueprint,baseline)
        checked=copy.deepcopy(blueprint);checked.get('resolvedScope',{}).pop('descriptionReverse',None)
        checked.get('resolvedScope',{}).pop('descriptionInputs',None)
        proof=validate_state(checked,baseline.rows,bh)
        require(bh==baseline.archive_sha256==sha(baseline_path)and dh==sha(blueprint_path),'Description inputs changed during validation')
        result={**proof,'schemaVersion':'card-mapping-public-description-proof-v1','status':'PASS','valid':True,'blueprintSha256':dh,
            'designSha256':digest({k:v for k,v in blueprint.items()if k!='confirmation'}),'descriptionStateSha256':digest(blueprint['resolvedScope']['descriptionState'])}
        if '_bounded_description_eligibility'in api:result['boundedInverseEligibility']=api['_bounded_description_eligibility'](checked,baseline,contract)
        result.update(inputBindingSchema='card-mapping-description-workbook-proof-v1',inputBindingValidated=False,workbookSha256=None,lookupSnapshotSha256=None)
        result.update(exactZipLookupValidated=False,exactZipLookupProof=None)
        if 'descriptionInputs'in blueprint.get('resolvedScope',{}):result.update(api['_verify_description_inputs'](blueprint,baseline,contract))
        return result
    base_normalize=api['normalize_design']
    def normalize(contract,baseline_path,request_path,design_path):
        blueprint,preview,requirements=base_normalize(contract,baseline_path,request_path,design_path)
        value=blueprint.get('resolvedScope',{}).get('descriptionState')
        if value is not None:
            preview['descriptionRequest']=value['requestedEdit']
            preview['derivedTranslationEffects']=[{'targetKey':after['targetKey'],'before':before['values'],'after':after['values'],'changed':before['values']!=after['values']}
                for before,after in zip(value['baselineTranslations'],value['finalTranslations'])]
            preview['rootDescriptionProjection']={'kind':'translation_view_projection','sameParent':value['requestedEdit']['targetKey'],
                'candidateContext':value['rootContext']['values']['Description'],'allowedPersistedValues':sorted({r['values']['Description']for r in value['finalTranslations']}),
                'infersExportLanguage':False}
            preview['descriptionReverseQualified']=False
        return blueprint,preview,requirements
    def rollback(*args,**kwargs):
        forward=api['_read_json'](args[4]if len(args)>4 else kwargs['forward_blueprint_path'])
        if 'descriptionState'in forward.get('resolvedScope',{}):raise api['AdapterError']('Description reverse is unqualified: an inverse language edit can fail to restore original SourceLang ownership and distinct preimages. A separately qualified complete-preimage ordinary cleanup is required.')
        return base_rollback(*args,**kwargs)
    def guarded(fn):
        def call(*args,**kwargs):
            try:return fn(*args,**kwargs)
            except(ValueError,KeyError,TypeError,AttributeError)as exc:raise api['AdapterError'](str(exc))from exc
        return call
    def candidate(contract,template_path,baseline_path,blueprint_path,requirements_path,package_path):
        hashes={str(p):sha(p)for p in(template_path,baseline_path,blueprint_path,requirements_path,package_path)}
        result=base_candidate(contract,template_path,baseline_path,blueprint_path,requirements_path,package_path)
        blueprint=api['_read_json'](blueprint_path)
        if 'descriptionState'not in blueprint.get('resolvedScope',{}):return result
        require(result.get('status')=='PASS'and not result.get('errors')and not result.get('unresolvedWarnings'),'Description candidate must pass all standard validation before proof')
        proof=public_validate(contract,baseline_path,blueprint_path)
        require(all(sha(p)==h for p,h in hashes.items())and result.get('candidateSha256')==hashes[str(package_path)],'Description candidate/source changed during public validation')
        result['descriptionUpdateProof']={**proof,'candidateSha256':hashes[str(package_path)],'templateSha256':hashes[str(template_path)],
            'requirementsSha256':hashes[str(requirements_path)],'authority':'Static source/candidate validation only; no prior approval transfer or live cleanup qualification.'}
        return result
    api.update(_validate_blueprint=guarded(validate),_requirements=guarded(requirements),reconcile=guarded(reconcile),
        validate_description_state=guarded(public_validate),make_rollback=guarded(rollback),normalize_design=guarded(normalize),validate_candidate=guarded(candidate))
