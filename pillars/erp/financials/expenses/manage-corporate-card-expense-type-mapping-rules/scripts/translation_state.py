"""Validate complete explicit translation restoration, without guessing a locale.

This narrow extension does not authorize execution, accept direct workbook
translation edits, or reinterpret a prior failed preservation requirement.
"""
import copy
import hashlib
import json
from pathlib import Path

ROOT='EXM_MAP_TYPE'
TL=ROOT+'_TRANSLATION'
ROOT_KEYS=('FromLookupType','MapTypeCode')
TL_KEYS=tuple(ROOT+'.'+k for k in ROOT_KEYS)+('Language',)
FIELDS=('Description','SourceLang')
STATE_SCHEMA='card-mapping-complete-translation-state-v1'


class TranslationStateError(ValueError):
    """An incomplete or inconsistent translation restoration plan."""


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def contract_path():
    return Path(__file__).resolve().parents[1]/'references/translation-state-contract.json'


def _index(rows,keys):
    result={}
    for row in rows:
        key=tuple(row.get(k) for k in keys)
        if any(not _literal(v) for v in key) or key in result:
            raise TranslationStateError('Translation state has incomplete or duplicate identities')
        result[key]=row
    return result


def _selected(rows,parent,*,allow_blank_description=False):
    indexed=_index(rows[TL],TL_KEYS)
    selected={key:row for key,row in indexed.items() if key[:2]==parent}
    if not selected:
        raise TranslationStateError('Complete translation rows for the selected parent are required')
    languages={k[-1] for k in selected}
    for row in selected.values():
        for field in FIELDS:
            value=row.get(field)
            if field == 'Description' and allow_blank_description and value == '':
                continue
            if not _literal(value):
                raise TranslationStateError('Translation preservation requires supported single-line literal values')
        if row['SourceLang'] not in languages:
            raise TranslationStateError('Source language must resolve in the complete parent translation inventory')
    return selected


def _literal(value):
    return isinstance(value,str) and bool(value) and value==value.strip() and all(32<=ord(c)<=0xD7FF or 0xE000<=ord(c)<=0xFFFD or 0x10000<=ord(c)<=0x10FFFF for c in value)


def expected_restore(baseline,original,parent):
    current_roots=_index(baseline[ROOT],ROOT_KEYS)
    original_roots=_index(original[ROOT],ROOT_KEYS)
    if parent not in current_roots or parent not in original_roots:
        raise TranslationStateError('Restoration parent must exist exactly once in both exports')
    old_tl=_selected(original,parent);current_tl=_selected(baseline,parent)
    if set(old_tl)!=set(current_tl):
        raise TranslationStateError('Restoration cannot add, remove or rekey translations')
    description=original_roots[parent]['Description']
    if not _literal(description):
        raise TranslationStateError('Original root Description is outside the literal restoration contract')
    if description not in {r['Description'] for r in old_tl.values()}:
        raise TranslationStateError('Original root Description must agree with its translation view')
    result=[{'entity':ROOT,'action':'update','targetKey':dict(zip(ROOT_KEYS,parent)),'values':{'Description':description}}]
    result += [{'entity':TL,'action':'update','targetKey':dict(zip(TL_KEYS,key)),'values':{f:row[f] for f in FIELDS}} for key,row in sorted(old_tl.items())]
    return result


def restore_design(baseline,original,parent,baseline_sha256,original_export,scope=None):
    operations=expected_restore(baseline,original,tuple(parent))
    for i,op in enumerate(operations,1):op['id']=f'RESTORE-{i:03d}'
    resolved=copy.deepcopy(scope or {})
    resolved['translationState']={'schemaVersion':STATE_SCHEMA,'mode':'restore','baselineSha256':baseline_sha256,'originalExport':dict(original_export),'sourceContractSha256':sha(contract_path())}
    return {'operations':operations,'resolvedScope':resolved,'prerequisites':[{'name':'complete translation state','status':'validated','sourceIds':['SRC-FW-OA','SRC-FW-CSV'],'originalExportSha256':original_export['sha256']}],'warnings':[]}


def validate_state(blueprint,baseline,baseline_sha256,read_original,baseline_metadata=None):
    state=blueprint.get('resolvedScope',{}).get('translationState')
    if not isinstance(state,dict) or set(state)!={'schemaVersion','mode','baselineSha256','originalExport','sourceContractSha256'}:
        raise TranslationStateError('A complete hash-bound translation restoration plan is required')
    if state['schemaVersion']!=STATE_SCHEMA or state['mode']!='restore' or state['baselineSha256']!=baseline_sha256 or state['sourceContractSha256']!=sha(contract_path()):
        raise TranslationStateError('Translation plan, baseline or source contract binding changed')
    original_ref=state['originalExport']
    if not isinstance(original_ref,dict) or set(original_ref)!={'path','sha256'}:
        raise TranslationStateError('Original export requires an exact path and hash')
    original_path=Path(original_ref['path'])
    if original_path.is_symlink() or not original_path.is_file() or sha(original_path)!=original_ref['sha256']:
        raise TranslationStateError('Original translation preimage is missing or changed')
    original_package=read_original(original_path)
    if original_package.archive_sha256!=original_ref['sha256']:
        raise TranslationStateError('Original translation preimage changed while reading')
    if baseline_metadata is not None and any(original_package.metadata.get(k)!=baseline_metadata.get(k) for k in ('ProcessEnv','ProcessRelease')):
        raise TranslationStateError('Original export environment or release differs from the current baseline')
    original=original_package.rows
    operations=blueprint.get('operations',[])
    if not operations or operations[0].get('entity')!=ROOT or set(operations[0].get('targetKey',{}))!=set(ROOT_KEYS):
        raise TranslationStateError('Restoration must begin with one exact existing root')
    parent=tuple(operations[0]['targetKey'][k] for k in ROOT_KEYS)
    expected=expected_restore(baseline,original,parent)
    if len(operations)!=len(expected):
        raise TranslationStateError('Restoration must include exactly the root and every parent translation')
    for actual,wanted in zip(operations,expected):
        if any(actual.get(k)!=wanted[k] for k in ('entity','action','targetKey','values')) or actual.get('preserveOtherValues',True) is not True or actual.get('preserveUnspecifiedRows',True) is not True:
            raise TranslationStateError('Restoration differs from the complete literal preimage')
    if blueprint.get('explicitDefaults') or blueprint.get('evidenceUnresolvedUpdateOverrides'):
        raise TranslationStateError('Translation restoration permits no defaults or field overrides')
    return {'status':'passed','mode':'complete-translation-state','parent':dict(zip(ROOT_KEYS,parent)),'translationRows':len(expected)-1,'originalExportSha256':original_ref['sha256'],'sourceContractSha256':state['sourceContractSha256']}


def install(api):
    """Attach strict optional semantics while preserving the native protocol."""
    base_validate=api['_validate_blueprint'];base_requirements=api['_requirements'];base_reconcile=api['reconcile']
    def validate(contract,blueprint,baseline=None):
        base_validate(contract,blueprint,baseline)
        selected=blueprint.get('resolvedScope',{}).get('translationState') is not None
        if not selected:
            # Preserve the generic offline field contract. The mandatory exact
            # candidate preflight separately refuses execution without this
            # derived plan; field acceptance alone is not an execution grant.
            return
        if baseline is None:raise api['AdapterError']('Complete translation validation requires the current baseline')
        def original(p):
            package=api['_read_package'](p,contract)
            if api['_schema_fingerprint'](contract,package)!=contract['package']['schemaFingerprint']:
                raise api['AdapterError']('Original preimage schema differs from the qualified task contract')
            return package
        try:
            validate_state(blueprint,baseline.rows,baseline.archive_sha256,original,baseline.metadata)
        except TranslationStateError as e:raise api['AdapterError'](str(e)) from e
    def requirements(contract,blueprint):
        result=base_requirements(contract,blueprint)
        if blueprint.get('resolvedScope',{}).get('translationState'):
            root=blueprint['operations'][0]
            result.append({'id':f'REQ-{len(result)+1:03d}','kind':'complete_rowsets','entity':ROOT,'operationId':root['id'],'targetKey':root['targetKey'],'requirement':'Preserve the exact complete business row identity sets in every task member.'})
        return result
    def reconcile(contract,baseline_path,candidate_path,blueprint_path,requirements_path,export_path):
        result=base_reconcile(contract,baseline_path,candidate_path,blueprint_path,requirements_path,export_path)
        blueprint=api['_read_json'](blueprint_path)
        if not blueprint.get('resolvedScope',{}).get('translationState'):return result
        before=api['_read_package'](baseline_path,contract);after=api['_read_package'](export_path,contract)
        differences={}
        for entity in contract['package']['entities']:
            left=set(api['_row_index'](before,entity));right=set(api['_row_index'](after,entity))
            if left!=right:differences[entity['name']]={'missing':sorted(left-right),'added':sorted(right-left)}
        row=result['requirementMatrix'][-1]
        row.update(passed=not differences,requested='identical complete row sets',candidate='exact selected root and complete translations',persisted='unchanged' if not differences else differences,detail='Literal row identities; no additions, removals or rekeys permitted.')
        result['mismatchCount']=sum(not r['passed'] for r in result['requirementMatrix'])
        result['status']='FAIL' if result['mismatchCount'] else 'PASS'
        return result
    api.update(_validate_blueprint=validate,_requirements=requirements,reconcile=reconcile)
