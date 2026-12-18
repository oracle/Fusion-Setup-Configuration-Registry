"""Private simultaneous new-parent/TL compiler; no capture or live authority.

Only this typed state interprets its declared canonical empty Description and
new-mapping ToLookupCode scalars as semantic null. General Clear and mixed updates
are never inferred from these mechanics.
"""
import copy
import hashlib
import json
from pathlib import Path
import re

ROOT='EXM_MAP_TYPE';CODE='ORA_EXM_MAP_CODE';TL=ROOT+'_TRANSLATION'
ROOT_KEYS=('FromLookupType','MapTypeCode')
CODE_KEYS=(ROOT+'.FromLookupType',ROOT+'.MapTypeCode','FromLookupCode')
TL_KEYS=(ROOT+'.FromLookupType',ROOT+'.MapTypeCode','Language')
SCHEMA='card-mapping-create-state-v1';MODE='new-parent-independent-language-closure'
SOURCES=['SRC-FW-OA','SRC-FW-CSV','SRC-FW-IDENTITY','SRC-CODE-07','SRC-CODE-08','SRC-CODE-09','SRC-CODE-10','SRC-CODE-21','SRC-CREATE-INDEPENDENT-LANGUAGE-POLICY']
def require(value,message):
    if not value:raise ValueError(message)
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def digest(value):return hashlib.sha256(canonical(value)).hexdigest()
def strict_json(raw):
    def pairs(items):
        result={}
        for key,value in items:
            require(key not in result,'Create JSON contains duplicate fields');result[key]=value
        return result
    def constant(_):raise ValueError('Create JSON contains nonfinite values')
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=constant)
def contract_path():return Path(__file__).resolve().parents[1]/'references/create-state-contract.json'
def literal(value,maximum=240):
    return isinstance(value,str)and bool(value)and value==value.strip()and value!='Clear'and len(value)<=maximum and all(32<=ord(c)<=0x10ffff and not 0xd800<=ord(c)<=0xdfff and ord(c)not in(0xfffe,0xffff)for c in value)
def index(rows,keys):
    result={}
    for row in rows:
        key=tuple(row[k]for k in keys);require(key not in result,'Duplicate baseline identity');result[key]=row
    return result
def installed(rows):
    require(isinstance(rows,list)and rows,'Complete installed language population required')
    result=copy.deepcopy(rows);seen=set()
    for row in result:
        require(isinstance(row,dict)and isinstance(row.get('LanguageCode'),str)and re.fullmatch(r'[A-Za-z0-9_-]{1,4}',row['LanguageCode'])and row.get('InstalledFlag')in('I','B'),'Invalid installed language row')
        require(row['LanguageCode']not in seen,'Duplicate installed language');seen.add(row['LanguageCode'])
    require(result==sorted(result,key=lambda r:r['LanguageCode']),'Installed inventory must be deterministically sorted')
    return result
def logical_requests(baseline,intake,languages):
    language_set={r['LanguageCode']for r in installed(languages)}
    require(isinstance(intake,dict)and not intake.get('issues')and not intake.get('requestedDescriptionEdits'),'Create cannot partially execute corrections or existing Description requests')
    require(intake.get('parsedCreateGroups'),'Lossless grouped workbook Create intent required')
    roots=index(baseline[ROOT],ROOT_KEYS);index(baseline[CODE],CODE_KEYS);index(baseline[TL],TL_KEYS)
    existing_names={r['MapTypeCode'].casefold()for r in baseline[ROOT]};require(len(existing_names)==len(baseline[ROOT]),'Ambiguous baseline casefolded names')
    parents={};children=[];intake_ids=set()
    for operation in intake.get('operations',[]):
        require(isinstance(operation,dict)and set(operation)in({'entity','action','targetKey','values'},{'id','entity','action','targetKey','values'})and operation.get('action')=='create'and operation.get('entity')in(ROOT,CODE),'Create-only request required; mixed/unknown/existing operations are unsupported')
        if 'id'in operation:
            require(isinstance(operation['id'],str)and re.fullmatch(r'OP-[0-9]{3,}',operation['id'])and operation['id']not in intake_ids,'Malformed or duplicate intake operation ID')
            intake_ids.add(operation['id'])
        keys=ROOT_KEYS if operation['entity']==ROOT else CODE_KEYS
        require(set(operation.get('targetKey',{}))==set(keys)and all(literal(v,30)for v in operation['targetKey'].values()),'Exact literal Create identity required')
        if operation['entity']==ROOT:
            key=tuple(operation['targetKey'][k]for k in ROOT_KEYS);values=operation.get('values')
            require(key not in parents and key not in roots and key[1].casefold()not in existing_names,'New parent identity/name already exists or is ambiguous')
            require(isinstance(values,dict)and set(values)=={'DefaultLookupCode','FromApplicationShortName','ToApplicationShortName','ToLookupType'}
                and literal(values['DefaultLookupCode'],30)and values['FromApplicationShortName']==values['ToApplicationShortName']=='EXM'and values['ToLookupType']=='EXM_CARD_EXPENSE_TYPE','Unsupported new-parent values or ownership/domain')
            parents[key]={'targetKey':copy.deepcopy(operation['targetKey']),'values':copy.deepcopy(values),'descriptionRequests':[]};existing_names.add(key[1].casefold())
        else:children.append(copy.deepcopy(operation))
    require(parents,'At least one new parent required')
    groups=intake['parsedCreateGroups'];require(isinstance(groups,list)and len(groups)==len(parents),'Grouped parent inventory differs')
    require({tuple(r['targetKey'][k]for k in ROOT_KEYS)for r in groups}==set(parents),'Grouped parent identities differ')
    for group in groups:
        parent=parents[tuple(group['targetKey'][k]for k in ROOT_KEYS)];defaults=group.get('sharedDefaultValues')
        require(isinstance(defaults,list)and len(defaults)==1 and isinstance(defaults[0],str)and defaults[0]in('',parent['values']['DefaultLookupCode']), 'Grouped shared default is not mathematically unique/consistent')
        require(defaults[0]!=''or parent['values']['DefaultLookupCode']=='MISCELLANEOUS','Omitted default must use the separately qualified Miscellaneous rule')
        parent['defaultRequest']=defaults[0]
    # The retained converter joins parent components without a delimiter.
    require(len({''.join(k)for k in parents})==len(parents),'Converter parent-key concatenation collision')
    seen=set()
    for edit in intake.get('requestedCreateDescriptionEdits',[]):
        require(isinstance(edit,dict)and set(edit)=={'targetKey','language','description','clear'}and set(edit['targetKey'])==set(ROOT_KEYS)
            and edit['clear']is False and literal(edit['description'])and edit['language']in language_set,'Explicit supported installed-language Description literal required')
        parent=tuple(edit['targetKey'][k]for k in ROOT_KEYS);identity=parent+(edit['language'],)
        require(parent in parents and identity not in seen,'Duplicate or unrelated parent/language request');seen.add(identity)
        parents[parent]['descriptionRequests'].append({'language':edit['language'],'description':edit['description']})
    result=[]
    for key,parent in sorted(parents.items()):
        parent['descriptionRequests'].sort(key=lambda r:r['language']);result.append(parent)
    mappings=[];seen=set()
    for operation in children:
        key=tuple(operation['targetKey'][k]for k in CODE_KEYS);values=operation.get('values')
        require(key[:2]in parents and key not in seen and isinstance(values,dict)and set(values)=={'FromLookupType','MapTypeCode','ToLookupCode'}
            and(values['FromLookupType'],values['MapTypeCode'])==key[:2]and(values['ToLookupCode']==''or literal(values['ToLookupCode'],30)),'Unrequested/duplicate/orphan mapping or unsupported mapping value')
        seen.add(key);mappings.append({'entity':CODE,'action':'create','targetKey':copy.deepcopy(operation['targetKey']),'values':copy.deepcopy(values)})
    mappings.sort(key=lambda o:tuple(o['targetKey'][k]for k in CODE_KEYS))
    return result,mappings
def operations(parents,mappings,languages):
    result=[];nulls=[]
    def add(entity,key,values,role,null=False,null_field='Description'):
        op={'id':f'CREATE-{len(result)+1:04d}','entity':entity,'action':'create','targetKey':copy.deepcopy(key),'values':copy.deepcopy(values),
            'operationRole':role,'preserveOtherValues':True,'preserveUnspecifiedRows':True};result.append(op)
        if null:nulls.append({'entity':entity,'targetKey':copy.deepcopy(key),'field':null_field,'semanticValue':None,'csvScalar':'','xmlAttribute':{'null':'true'},'operationId':op['id']})
    for parent in parents:add(ROOT,parent['targetKey'],{**parent['values'],'Description':''},'requested-parent-with-null-carrier',True)
    for parent in parents:
        key=parent['targetKey'];texts={r['language']:r['description']for r in parent['descriptionRequests']}
        for row in languages:
            language=row['LanguageCode'];add(TL,{ROOT+'.'+k:key[k]for k in ROOT_KEYS}|{'Language':language},
                {'Description':texts.get(language,''),'SourceLang':language},'derived-installed-language-closure',language not in texts)
    for mapping in mappings:add(CODE,mapping['targetKey'],mapping['values'],'requested-mapping',mapping['values']['ToLookupCode']=='','ToLookupCode')
    return result,nulls
def create_coverage(state):
    """Describe Create serialization independently of live test coverage."""
    installed_languages = {row['LanguageCode'] for row in state['installedLanguages']}
    if (any({edit['language'] for edit in parent['descriptionRequests']} != installed_languages
            for parent in state['parents'])
            or any(not mapping['values']['ToLookupCode'] for mapping in state['mappings'])):
        return 'create_with_optional_nulls'
    return 'create_with_explicit_values'


def create_design(baseline,intake,languages,baseline_sha256,scope=None):
    require(set(scope or{})<={'environment','taskCode'},'Create scope cannot mix prior authority')
    languages=installed(languages);parents,mappings=logical_requests(baseline,intake,languages);ops,nulls=operations(parents,mappings,languages)
    state={'schemaVersion':SCHEMA,'mode':MODE,'baselineSha256':baseline_sha256,'sourceContractSha256':sha(contract_path()),
        'parents':parents,'mappings':mappings,'installedLanguages':languages,'installedInventorySha256':digest(languages),'nullAssignments':nulls}
    return {'operations':ops,'resolvedScope':{**(scope or{}),'createState':state},'explicitDefaults':[],
        'prerequisites':[{'name':'Create translation and mapping coverage','status':create_coverage(state)}],
        'warnings':[],'evidenceUnresolvedUpdateOverrides':[]}
def validate_state(blueprint,baseline,baseline_sha256):
    scope=blueprint.get('resolvedScope',{});require(set(scope)<={'createState','createInputs','environment','taskCode'},'Create cannot mix unknown, update, reverse or recovery authority')
    state=scope.get('createState');require(isinstance(state,dict)and set(state)=={'schemaVersion','mode','baselineSha256','sourceContractSha256','parents','mappings','installedLanguages','installedInventorySha256','nullAssignments'}
        and state['schemaVersion']==SCHEMA and state['mode']==MODE and state['sourceContractSha256']==sha(contract_path())and state['baselineSha256']==baseline_sha256,'Create source/baseline/state contract differs')
    require(not blueprint.get('explicitDefaults')and not blueprint.get('evidenceUnresolvedUpdateOverrides'),'Create does not accept caller default/override authority')
    # Reconstruct the logical intent and rederive from the unchanged baseline.
    intake={'issues':[],'parsedCreateGroups':[{'targetKey':p['targetKey'],'sharedDefaultValues':[p['defaultRequest']]}for p in state['parents']],
        'operations':[{'entity':ROOT,'action':'create','targetKey':p['targetKey'],'values':p['values']}for p in state['parents']]+state['mappings'],
        'requestedCreateDescriptionEdits':[{'targetKey':p['targetKey'],'language':e['language'],'description':e['description'],'clear':False}for p in state['parents']for e in p['descriptionRequests']]}
    expected=create_design(baseline,intake,state['installedLanguages'],baseline_sha256,{k:scope[k]for k in('environment','taskCode')if k in scope})
    require(canonical(expected['resolvedScope']['createState'])==canonical(state)and canonical(expected['operations'])==canonical(blueprint.get('operations')),'Create logical state/complete physical closure/null transport differs')
    return {'schemaVersion':'card-mapping-public-create-proof-v1','valid':True,'status':'PASS','baselineSha256':baseline_sha256,
        'sourceContractSha256':sha(contract_path()),'createStateSha256':digest(state),'operationsSha256':digest(blueprint['operations']),
        'installedInventorySha256':state['installedInventorySha256'],'parents':len(state['parents']),'translationRows':len(state['parents'])*len(state['installedLanguages']),
        'mappingRows':len(state['mappings']),'createCoverage':create_coverage(state),'liveQualified':False,'workflowReady':False,
        'inputBindingValidated':False,'captureIntegrityVerified':False,'serverReadCapabilityObserved':False,'exactZipLookupValidated':False}

def install(api):
    base_validate=api['_validate_blueprint'];base_normalize=api['normalize_design'];base_requirements=api['_requirements']
    base_candidate=api['validate_candidate'];base_reconcile=api['reconcile'];base_rollback=api['make_rollback'];base_semantic=api['_semantic_issues'];base_build=api['build_candidate']
    base_normalized=api['_normalized_blueprint']
    def selected(bp):return 'createState'in bp.get('resolvedScope',{})
    def validate(contract,bp,baseline=None):
        if selected(bp):
            require(baseline is not None,'Create requires exact baseline');validate_state(bp,baseline.rows,baseline.archive_sha256)
            if 'createInputs'in bp['resolvedScope']:
                require('_verify_create_inputs'in api,'Create source verifier not installed');api['_verify_create_inputs'](contract,bp,baseline)
        base_validate(contract,bp,baseline)
    def requirements(contract,bp):
        result=base_requirements(contract,bp)
        if not selected(bp):return result
        state=bp['resolvedScope']['createState'];parents={tuple(p['targetKey'][k]for k in ROOT_KEYS):p for p in state['parents']}
        for row in result:
            if row.get('entity')==ROOT and row.get('field')=='Description':
                parent=parents[tuple(row['targetKey'][k]for k in ROOT_KEYS)];texts={e['language']:e['description']for e in parent['descriptionRequests']}
                row.update(kind='create_root_projection',allowedDescriptions=sorted({texts.get(l['LanguageCode'],'')for l in state['installedLanguages']}),
                    semanticCandidateValue=None,requirement='Canonical empty root carrier is semantic null; readback must be a same-parent final-TL Description projection.')
            elif row.get('entity')==CODE and row.get('field')=='ToLookupCode'and row.get('requestedValue')=='':
                row.update(semanticCandidateValue=None,requirement='Blank new mapping target is explicit semantic null/unmapped; retain the named canonical CSV scalar and exact empty readback, never infer omission or Clear.')
        first=bp['operations'][0]
        result.append({'id':f'REQ-{len(result)+1:03d}','kind':'create_complete_state','entity':ROOT,'targetKey':first['targetKey'],'operationId':first['id'],
            'requirement':'Reconcile every task identity/non-audit field: original rows unchanged plus exactly requested roots/mappings and full installed TL closure.'})
        return result
    def normalize(contract,baseline_path,request_path,design_path):
        design=api['_read_json'](design_path)
        if selected(design):strict_json(Path(design_path).read_bytes())
        if selected(design)and 'createInputs'in design['resolvedScope']:
            ref=design['resolvedScope']['createInputs']['workbook']
            require(Path(request_path).absolute()==Path(ref['path'])and Path(request_path).resolve()==Path(request_path).absolute()and sha(request_path)==ref['sha256'],'Create actual request workbook path/hash differs')
        bp,preview,req=base_normalize(contract,baseline_path,request_path,design_path)
        if selected(bp):
            state=bp['resolvedScope']['createState']
            preview.update(createState=state,createCoverage=create_coverage(state),createWorkflowReady=False,
                derivedCreateDefaults=[{'targetKey':p['targetKey'],'FromApplicationShortName':'EXM','ToApplicationShortName':'EXM','ToLookupType':'EXM_CARD_EXPENSE_TYPE',
                    'DefaultLookupCode':p['values']['DefaultLookupCode'],'defaultWasOmitted':p['defaultRequest']=='','source':'Retained task ownership/domain and Miscellaneous default declarations'}for p in bp['resolvedScope']['createState']['parents']],
                translationPolicy='The root carries a null Description. Each translation uses its own SourceLang. Omitted descriptions remain null in the candidate.')
        return bp,preview,req
    def normalized(contract,design):
        result=base_normalized(contract,design)
        if selected(result)and'createInputs'in result['resolvedScope']:
            ref=result['resolvedScope']['createInputs']['workbook']
            require('requestSha256'not in design or design['requestSha256']==ref['sha256'],'Create design request identity differs')
            result['requestSha256']=ref['sha256']
        return result
    def semantic(contract,candidate,baseline,bp,req):
        result=base_semantic(contract,candidate,baseline,bp,req)
        if selected(bp):
            # Canonical CSV byte form, including each explicit empty null scalar,
            # is part of this mode's exact transport contract.
            for entity in contract['package']['entities']:
                expected=api['_csv_bytes'](entity['headers'],api['_candidate_rows'](contract,baseline,bp)[entity['name']])
                if candidate.member_bytes[entity['member']]!=expected:result.append({'code':'CREATE_CANONICAL_BYTES','message':'Create candidate CSV/null serialization differs from exact canonical compiler bytes.'})
        return result
    def candidate(contract,template,baseline,bp_path,req_path,package):
        bp=api['_read_json'](bp_path)
        if not selected(bp):return base_candidate(contract,template,baseline,bp_path,req_path,package)
        strict_json(Path(bp_path).read_bytes());strict_json(Path(req_path).read_bytes())
        tracked={str(p):sha(p)for p in(template,baseline,bp_path,req_path,package,contract_path())}
        result=base_candidate(contract,template,baseline,bp_path,req_path,package)
        require(result.get('status')=='PASS'and not result.get('errors'),'Create exact candidate failed base validation')
        before=api['_read_package'](baseline,contract);proof=validate_state(bp,before.rows,before.archive_sha256)
        require('createInputs'in bp['resolvedScope']and '_verify_create_inputs'in api,'Create standard candidate validation requires actual workbook and verified provider capture inputs')
        proof.update(api['_verify_create_inputs'](contract,bp,before))
        from preflight_candidate import check
        refs=api['_read_json'](Path(bp['resolvedScope']['createInputs']['lookupSnapshot']['path']))
        checked=check(package,baseline,refs,refs['environment'],bp_path)
        require(checked.get('status')=='passed','Create exact ZIP lookup/closure preflight failed')
        require(all(sha(p)==h for p,h in tracked.items()),'Create candidate/metadata/design inputs changed during standard validation')
        proof.update(candidateSha256=sha(package),templateSha256=sha(template),blueprintSha256=sha(bp_path),requirementsSha256=sha(req_path),exactZipLookupValidated=True)
        result['createProof']=proof;return result
    def build(contract,template,baseline,bp_path,req_path,output):
        bp=api['_read_json'](bp_path)
        if selected(bp):
            strict_json(Path(bp_path).read_bytes())
            require('createInputs'in bp['resolvedScope']and'_verify_create_inputs'in api,'Create generation requires actual workbook and verified provider capture inputs')
            before=api['_read_package'](baseline,contract);validate_state(bp,before.rows,before.archive_sha256)
            proof=api['_verify_create_inputs'](contract,bp,before)
            require(proof.get('serverReadCapabilityObserved')is True and proof.get('providerTransport')=='core_standard_rest',
                'Create workflow preflight requires actual verified server inventory; synthetic fixtures cannot authorize generation')
        return base_build(contract,template,baseline,bp_path,req_path,output)
    def reconcile(contract,baseline,candidate,bp_path,req_path,export):
        result=base_reconcile(contract,baseline,candidate,bp_path,req_path,export);bp=api['_read_json'](bp_path)
        if not selected(bp):return result
        old=api['_read_package'](baseline,contract);after=api['_read_package'](export,contract);state=bp['resolvedScope']['createState'];required=api['_read_json'](req_path);byid={r['id']:r for r in required}
        expected=copy.deepcopy(old.rows);additions=api['_candidate_rows'](contract,old,bp)
        for entity in contract['package']['entities']:expected[entity['name']].extend(additions[entity['name']])
        projection={tuple(p['targetKey'][k]for k in ROOT_KEYS):{e['description']for e in p['descriptionRequests']}|({''}if len(p['descriptionRequests'])<len(state['installedLanguages'])else set())for p in state['parents']}
        differences=[]
        for entity in contract['package']['entities']:
            keys=entity['keyFields'];left=index(expected[entity['name']],keys);right=index(after.rows[entity['name']],keys)
            if set(left)!=set(right):differences.append({'entity':entity['name'],'kind':'identity_set','missing':sorted(set(left)-set(right)),'extra':sorted(set(right)-set(left))})
            for key in set(left)&set(right):
                for field in entity['headers']:
                    if field in entity['auditFields']:continue
                    value=right[key][field];wanted=left[key][field]
                    valid=value in projection[key]if entity['name']==ROOT and key in projection and field=='Description'else value==wanted
                    if not valid:differences.append({'entity':entity['name'],'targetKey':dict(zip(keys,key)),'field':field,'expected':wanted,'actual':value})
        for row in result['requirementMatrix']:
            requirement=byid[row['requirementId']]
            if requirement['kind']=='create_root_projection':
                key=tuple(requirement['targetKey'][k]for k in ROOT_KEYS);actual=index(after.rows[ROOT],ROOT_KEYS).get(key)
                row.update(passed=actual is not None and actual['Description']in projection[key],persisted=actual.get('Description')if actual else None,
                    allowedDescriptions=sorted(projection[key]),semanticCandidateValue=None,detail='Raw same-parent VL observation retained; no language or cross-parent projection inferred.')
            elif requirement['kind']=='create_complete_state':row.update(passed=not differences,persisted='exact complete non-audit state'if not differences else differences)
        result.update(createCompleteStateDifferences=differences,mismatchCount=sum(r['passed']is not True for r in result['requirementMatrix']))
        result['status']='FAIL'if result['mismatchCount']else'PASS';return result
    def rollback(*args,**kwargs):
        forward=api['_read_json'](args[4]if len(args)>4 else kwargs['forward_blueprint_path'])
        require(not selected(forward),'Create cannot reuse ordinary/Description/recovery rollback authority');return base_rollback(*args,**kwargs)
    def guarded(fn):
        def call(*args,**kwargs):
            try:return fn(*args,**kwargs)
            except(ValueError,KeyError,TypeError,AttributeError)as exc:raise api['AdapterError'](str(exc))from exc
        return call
    api.update(_validate_blueprint=guarded(validate),_normalized_blueprint=guarded(normalized),normalize_design=guarded(normalize),_requirements=guarded(requirements),_semantic_issues=guarded(semantic),
        build_candidate=guarded(build),validate_candidate=guarded(candidate),reconcile=guarded(reconcile),make_rollback=guarded(rollback))
