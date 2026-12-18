"""Task-owned Create workbook/provider replay boundary; no auth or GET fallback."""
import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

def load(name,file):
    spec=importlib.util.spec_from_file_location(name,Path(__file__).with_name(file));module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
paths=load('_create_paths','ordinary_reverse.py');state=load('_create_state','create_state.py')
SCHEMA='card-mapping-create-inputs-v1'
ROLES=('workbook','lookupSnapshot','installedSnapshot','installedCaptureResult')
def verify_setup_bound(*,repository,project,properties,environment,baseline,receipt,capture_started_at):
    """Replay the fixed shared verifier; never consume caller-authored proof JSON."""
    task=Path(__file__).resolve().parents[1]
    source=state.strict_json(state.contract_path().read_bytes())['setupSourceVerifier']
    paths.require(source.get('status')=='SOURCE_BOUND_HELPER_V3'and source.get('sourceUse')=='actual-preparation'
        and source.get('entrypoint')=='scripts/setup_source.py'and source.get('contract',{}).get('path')=='references/setup-export-source-contract.json',
        'Create shared setup verifier declaration differs')
    runtime=task/source['entrypoint'];declaration=task/source['contract']['path']
    paths.require(all(p.resolve()==p and p.is_file()and not any(a.is_symlink()for a in(p,*p.parents))for p in(runtime,declaration))
        and paths.sha(runtime)==source['sha256']and paths.sha(declaration)==source['contract']['sha256'],
        'Create shared setup verifier source/hash differs')
    schema=state.strict_json(declaration.read_bytes());before={str(p):paths.sha(p)for p in(runtime,declaration,state.contract_path(),Path(baseline),Path(receipt),Path(properties))}
    helper=load('_create_setup_source','setup_source.py')
    proof=helper.verify_setup_source(repo=repository,project=project,properties=properties,environment=environment,baseline=baseline,receipt=receipt)
    paths.require(isinstance(proof,dict)and set(proof)==set(schema['proofFields'])and proof['schemaVersion']==source['proofSchema']
        and proof['status']=='verified_setup_source_integrity'and proof['taskCode']==schema['taskCode']and proof['environment']==environment
        and proof['projectId']==Path(project).name and proof['baselineSha256']==paths.sha(baseline)
        and proof['profileSha256']==paths.sha(properties)and proof['helperScriptSha256']==source['sha256']
        and proof['sourceContractSha256']==source['contract']['sha256']and proof['setupFreshness']=='not-attested'
        and proof['receipt']=={'path':Path(receipt).relative_to(project).as_posix(),'sha256':paths.sha(receipt)},
        'Recomputed setup-source proof does not bind actual Create target/source')
    policy=helper.require_source_use(proof,use=source['sourceUse'],capture_started_at=capture_started_at)
    paths.require(policy.get('schemaVersion')==source['useProofSchema']and policy.get('allowed')is True
        and policy.get('sourceUse')=='actual-preparation'and policy.get('setupFreshness')=='not-attested',
        'Actual Create setup-source observation policy failed')
    paths.require(all(paths.sha(p)==h for p,h in before.items())and all(paths.sha(p)==h for p,h in proof['sourceFingerprints'].items()),
        'Create setup source changed during actual preparation policy replay')
    return proof,policy
def attach(design,workbook,lookups,languages,capture_result,repository,properties):
    result=copy.deepcopy(design);scope=result['resolvedScope']
    paths.require(set(scope)<={'createState','environment','taskCode'}and'createState'in scope,'Create input scope must be new and isolated')
    ref=lambda p:{'path':str(Path(p).absolute()),'sha256':paths.sha(p)}
    scope['createInputs']={'schemaVersion':SCHEMA,'sourceContractSha256':paths.sha(state.contract_path()),
        **{role:ref(path)for role,path in zip(ROLES,(workbook,lookups,languages,capture_result))},
        'verificationContext':{'repositoryPath':str(Path(repository).absolute()),'propertiesPath':str(Path(properties).absolute())}}
    return result
def verify(contract,blueprint,baseline):
    scope=blueprint.get('resolvedScope',{});value=scope.get('createInputs')
    paths.require(set(scope)<={'createState','createInputs','environment','taskCode'}and'createState'in scope,'Create cannot mix other authority')
    paths.require(isinstance(value,dict)and set(value)=={'schemaVersion','sourceContractSha256','verificationContext',*ROLES}
        and value['schemaVersion']==SCHEMA and value['sourceContractSha256']==paths.sha(state.contract_path()),'Create input/source schema differs')
    sources={};projects=set()
    for role in ROLES:
        path,project=paths.artifact(value[role]);sources[role]=path;projects.add(project)
    _,project=paths.artifact({'path':str(baseline.path),'sha256':baseline.archive_sha256});projects.add(project)
    paths.require(len(projects)==1 and len(set(sources.values())|{baseline.path})==5,'Create sources must be distinct same-project artifacts')
    paths.require(blueprint.get('requestSha256')==value['workbook']['sha256'],'Create normalized request SHA differs from bound actual workbook')
    context=value['verificationContext']
    paths.require(isinstance(context,dict)and set(context)=={'repositoryPath','propertiesPath'},'Create verifier context differs')
    repository=Path(context['repositoryPath']);properties=Path(context['propertiesPath'])
    paths.require(repository.is_absolute()and repository.resolve()==repository and project.parent==repository/'project'
        and properties.is_absolute()and properties.resolve()==properties and properties.is_relative_to(repository/'core/auth')
        and not any(p.is_symlink()for p in(properties,*properties.parents)),'Create verifier repository/profile/project identity differs')
    spec=state.strict_json(state.contract_path().read_bytes())['installedLanguageVerifier']
    paths.require(spec.get('status')=='SOURCE_BOUND'and isinstance(spec.get('sha256'),str)and spec.get('proofLocation')=='top-level',
        'Installed-language verifier-v5 source/packaging is not frozen; no Create capture qualification is available')
    task=Path(__file__).resolve().parents[1];runtime=task/spec['entrypoint']
    workflow_path=task/spec['workflowContract']['path'];provider_path=task/spec['providerContract']['path']
    paths.require(all(p.resolve()==p and p.is_file()and p.is_relative_to(task)for p in(runtime,workflow_path,provider_path))and paths.sha(runtime)==spec['sha256']
        and paths.sha(workflow_path)==spec['workflowContract']['sha256']and paths.sha(provider_path)==spec['providerContract']['sha256']
        and spec['entrypoint']=='scripts/refresh_installed_languages.py'
        and spec['workflowContract']['path']=='references/installed-language-workflow-contract.json'
        and spec['providerContract']['path']=='references/installed-language-source-contract.json'
        and spec['commandFlag']=='--verify-capture','Create verifier source differs from exact declared customer runtime')
    workflow=state.strict_json(workflow_path.read_bytes());public=workflow['offlineVerification']
    paths.require(public['entrypoint']=='scripts/refresh_installed_languages.py'and public['mode']=='--verify-capture'
        and public['requiredArguments']==['repo','project','properties','environment','baseline','output'],'Create provider public verification protocol differs')
    before={str(p):paths.sha(p)for p in(*sources.values(),baseline.path,state.contract_path(),runtime,workflow_path,provider_path,properties)}
    refs=state.strict_json(sources['lookupSnapshot'].read_bytes());languages=state.strict_json(sources['installedSnapshot'].read_bytes());capture=state.strict_json(sources['installedCaptureResult'].read_bytes())
    paths.require(isinstance(refs,dict)and isinstance(refs.get('environment'),str)and isinstance(languages,dict)
        and isinstance(languages.get('pages'),list)and languages['pages']and isinstance(capture,dict)
        and isinstance(capture.get('workflowPreflight'),dict)and isinstance(capture.get('setupSource'),dict),
        'Create provider inputs lack actual target/page/workflow/source receipts; JSON shape markers are insufficient')
    paths.require(sources['installedSnapshot'].parent==sources['installedCaptureResult'].parent,'Installed snapshot/capture receipt directory differs')
    environment=refs['environment'];paths.require(scope.get('environment')==environment and scope.get('taskCode')==contract['task']['code'],'Create environment/task differs')
    def project_ref(ref):
        paths.require(isinstance(ref,dict)and set(ref)=={'path','sha256'}and isinstance(ref['path'],str)
            and not Path(ref['path']).is_absolute()and Path(ref['path']).as_posix()==ref['path']and '..'not in Path(ref['path']).parts,'Create provider receipt reference differs')
        path,owner=paths.artifact({'path':str(project/ref['path']),'sha256':ref['sha256']})
        paths.require(owner==project,'Create provider receipt belongs to a foreign project');before[str(path)]=paths.sha(path);return path
    for page in languages['pages']:project_ref(page['responseArtifact'])
    selected_workflow=project_ref(capture['workflowPreflight'])
    setup=capture['setupSource'];setup_keys={'role','setupFreshness','dependentUse','baselineSha256','sourceTime','sourceReceipt','receiptKind','originBinding','sourceUse','sourceVerifierSha256','sourceContractSha256','sourceProofSha256'}
    paths.require(isinstance(setup,dict)and set(setup)==setup_keys,'Create capture setup-source metadata fields differ')
    setup_receipt=project_ref(setup['sourceReceipt'])
    command=[sys.executable,'-B',str(runtime),'--repo',str(repository),'--project',str(project),'--properties',str(properties),'--environment',environment,
        '--baseline',str(baseline.path),'--output',str(sources['installedCaptureResult'].parent),spec['commandFlag']]
    try:completed=subprocess.run(command,capture_output=True,text=True,timeout=120)
    except(OSError,subprocess.TimeoutExpired):raise ValueError('Declared installed-language offline verifier unavailable; no fallback or retry')from None
    paths.require(completed.returncode==0,'Actual installed-language capture/raw receipt verification failed')
    try:verified=state.strict_json(completed.stdout)
    except ValueError:raise ValueError('Installed-language verifier did not return its declared structured proof')from None
    proof=verified;paths.require(isinstance(proof,dict)and set(proof)==set(public['proofFields'])and proof.get('schemaVersion')==public['proofSchema']and proof.get('status')=='verified_capture_integrity',
        'Typed installed-language provider capture proof missing; JSON shape alone is insufficient')
    paths.require(proof['snapshotSha256']==value['installedSnapshot']['sha256']and proof['inventorySha256']==state.digest(languages['languages'])
        and languages.get('baselineSha256')==baseline.archive_sha256 and languages.get('environment')==environment
        and proof['taskCode']==contract['task']['code']and proof['environment']==environment and proof['baselineSha256']==baseline.archive_sha256
        and proof['captureDirectory']==str(sources['installedCaptureResult'].parent)and proof['snapshotPath']==str(sources['installedSnapshot'])
        and proof['captureResultSha256']==value['installedCaptureResult']['sha256']and proof['rawPageReceiptsSha256']==state.digest(languages['pages'])
        and proof['workflowPreflightSha256']==paths.sha(selected_workflow)and proof['verifierScriptSha256']==spec['sha256']
        and proof['workflowContractSha256']==spec['workflowContract']['sha256']and proof['sourceContractSha256']==spec['providerContract']['sha256']
        and proof['sourceReceipt']==setup['sourceReceipt']and proof['sourceUse']==setup['sourceUse']=='actual-preparation'
        and proof['setupFreshness']==setup['setupFreshness']=='not-attested'and proof['baselineRole']==setup['role']=='retained-setup-source'
        and type(proof['serverReadCapabilityObserved'])is bool
        and all(type(proof[k])is int for k in('languages','pages','authCalls','networkCalls','writes'))
        and proof['languages']==len(languages['languages'])and proof['pages']==len(languages['pages'])and proof['authCalls']==proof['networkCalls']==proof['writes']==0,
        'Installed provider proof does not bind exact workbook target/baseline/inventory')
    source_proof,source_policy=verify_setup_bound(repository=repository,project=project,properties=properties,environment=environment,
        baseline=baseline.path,receipt=setup_receipt,capture_started_at=capture['captureStartedAt'])
    paths.require(proof['setupSourceProofSha256']==setup['sourceProofSha256']==state.digest(source_proof)
        and setup['sourceTime']==source_proof['sourceTime']and setup['receiptKind']==source_proof['receiptKind']and setup['originBinding']==source_proof['originBinding']
        and setup['sourceVerifierSha256']==source_proof['helperScriptSha256']and setup['sourceContractSha256']==source_proof['sourceContractSha256']
        and setup['baselineSha256']==baseline.archive_sha256 and setup['dependentUse']=='reference-membership-only',
        'Create language proof differs from recomputed actual setup receipt/source policy')
    intake=load('_create_input_intake','workbook_intake.py')
    parsed=intake.validate(intake.read_workbook(sources['workbook']),intake.read_package(baseline.path,environment),refs,environment,baseline.archive_sha256,languages)
    paths.require(not parsed.get('issues')and parsed.get('parsedCreateGroups')and not parsed.get('requestedDescriptionEdits'),'Actual Create workbook is invalid/mixed or has no grouped parents')
    expected=state.create_design(baseline.rows,parsed,languages['languages'],baseline.archive_sha256,{'environment':environment,'taskCode':contract['task']['code']})
    paths.require(state.canonical(expected['resolvedScope']['createState'])==state.canonical(scope['createState'])and expected['operations']==blueprint['operations'],
        'Actual grouped workbook/provider inventory differs from logical Create state or physical closure')
    paths.require(all(paths.sha(p)==h for p,h in before.items()),'Create source/workbook/provider bytes changed during replay')
    server=verified.get('transport')=='core_standard_rest'and proof.get('serverReadCapabilityObserved')is True
    return {'inputBindingSchema':'card-mapping-create-workbook-proof-v1','inputBindingValidated':True,'captureIntegrityVerified':True,
        'workbookSha256':value['workbook']['sha256'],'lookupSnapshotSha256':value['lookupSnapshot']['sha256'],
        'installedSnapshotSha256':value['installedSnapshot']['sha256'],'installedCaptureResultSha256':value['installedCaptureResult']['sha256'],
        'providerTransport':verified.get('transport'),'serverReadCapabilityObserved':server,'setupFreshness':proof.get('setupFreshness'),
        'setupSourceProofSha256':state.digest(source_proof),'setupSourceUseProof':source_policy,
        'workflowReady':False,'readinessLimit':'Private compiler technical policy pending fresh semantic review; provider integrity does not qualify setup freshness, lookup coverage or live lifecycle.'}
