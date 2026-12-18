"""Public task-owned setup-source verifier. Offline reads; never executes export/auth."""
import argparse,csv,hashlib,importlib.util,io,json,os,re,sys,zipfile
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

TASK='EXM_MANAGE_CORPORATE_CARD_EXPENSE_TYPE_MAPPING_RULES'
REL='pillars/erp/financials/expenses/manage-corporate-card-expense-type-mapping-rules'
class SourceError(ValueError):pass
def require(ok,message):
    if not ok:raise SourceError(message)
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def strict_json(raw):
    def pairs(items):
        result={}
        for key,value in items:
            require(key not in result,'Duplicate JSON source field refused');result[key]=value
        return result
    def constant(_):raise SourceError('Nonfinite JSON source value refused')
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=constant)
def safe(path,*,file=True):
    path=Path(path).absolute();require('..'not in path.parts and path.resolve()==path and not any(p.is_symlink()for p in(path,*path.parents)),'Unsafe source path')
    if file:require(path.is_file()and path.stat().st_nlink==1,'Required source is missing or linked')
    return path
def trusted_repository(repo):
    source = Path(__file__).resolve()
    layout = (*Path(REL).parts, 'scripts', source.name)
    selected = safe(repo, file=False)
    require(source.parts[-len(layout):] == layout
            and selected == source.parents[len(layout) - 1],
            'Core and task providers must come from the repository that contains this skill')
    return selected


def reserve_directory(path):
    from artifact_publication import SUPPORTED, _directory

    path = safe(path, file=False)
    if not SUPPORTED:
        raise OSError('Safe directory-relative artifact publication is unavailable')
    parent = _directory(path.parent, create=True)
    try:
        os.mkdir(path.name, mode=0o700, dir_fd=parent)
    finally:
        os.close(parent)


def contract_path():return Path(__file__).resolve().parents[1]/'references/setup-export-source-contract.json'
def module(repo,relative,name,function):
    path=safe(repo/relative);spec=importlib.util.spec_from_file_location(name,path);require(spec is not None and spec.loader is not None,'Source module is unavailable')
    value=importlib.util.module_from_spec(spec);previous=sys.path[:];sys.path.insert(0,str(path.parent))
    try:spec.loader.exec_module(value)
    finally:sys.path[:]=previous
    fn=getattr(value,function,None);require(callable(fn)and getattr(fn,'__code__',None)and Path(fn.__code__.co_filename).resolve()==path and Path(value.__file__).resolve()==path,'Source callable provenance differs')
    return value
def project_context(repo,project,properties,environment):
    repo=trusted_repository(repo);project=safe(project,file=False);properties=safe(properties)
    require(repo.is_dir()and project.parent==repo/'project'and not project.name.startswith('_'),'Select exact initialized repository project')
    require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]*', environment), 'Selected environment is not a file-safe identifier')
    require(properties.is_relative_to(repo/'core/auth')and not properties.is_relative_to(project),'Select core auth profile, not a project copy')
    state=safe(project/'state/project-state.json');require(state.stat().st_size<=1024*1024,'Project state is oversized');value=strict_json(state.read_bytes())
    guard=module(repo,'core/project-mgmt/artifact-registry-manager/scripts/project_artifact_paths.py','setup_source_path_guard','validate_artifact_path')
    require(value.get('project_id')==project.name and value.get('status')in guard.INITIALIZED_STATUSES,'Project identity/status differs')
    auth=module(repo,'core/auth/fusion-oauth-authentication/scripts/fusion_auth.py','setup_source_local_auth','read_properties');props=auth.read_properties(properties)
    require(props.get('environment')==environment and props.get('_rest_service','standard')=='standard'and not props.get('_rest_path_policy'),'Selected profile environment/service differs')
    parsed=urlsplit(props.get('restBaseUrl',''));port=parsed.port if parsed.port is not None else 443
    require(parsed.scheme=='https'and parsed.hostname and not parsed.username and not parsed.password and not parsed.query and not parsed.fragment and parsed.path in('','/')and 1<=port<=65535,'Selected profile origin is unsafe')
    return repo,project,properties
def baseline_check(repo,project,baseline,environment):
    baseline=safe(baseline);require(baseline.is_relative_to(project/'exports')or baseline.is_relative_to(project/'artifacts'),'Setup source escaped project')
    intake=module(repo,REL+'/scripts/workbook_intake.py','setup_source_intake','read_package');intake.read_package(baseline,environment)
    adapter=safe(repo/REL/'e2e-adapter.json');contract=strict_json(adapter.read_bytes());require(contract['task']['code']==TASK and contract['task']['csvSupported']is True,'Task CSV contract differs')
    with zipfile.ZipFile(baseline)as archive:
        package=contract['package'];metadata=ET.fromstring(archive.read(package['metadataMember']));require(bool(metadata.findtext('.//ProcessRelease')),'Setup release identity missing')
        for entity in package['entities']:
            headers=next(csv.reader(io.StringIO(archive.read(entity['member']).decode('utf-8-sig'))));require(headers==entity['headers'],'Setup schema differs')
    return baseline
def checked_ref(project,value):
    require(isinstance(value,dict)and set(value)=={'path','sha256'}and isinstance(value['path'],str),'Source reference shape differs')
    relative=Path(value['path']);require(not relative.is_absolute()and '..'not in relative.parts,'Source reference must be project-relative')
    path=safe(project/relative);require(path.is_relative_to(project/'artifacts')and sha(path)==value['sha256'],'Source reference path/hash differs');return path
def producer_fingerprints(repo):
    spec=strict_json(contract_path().read_bytes());paths=list(spec['producerPaths'])+[REL+'/'+p for p in('scripts/observe_setup_export.py','scripts/setup_source.py','references/setup-export-source-contract.json','scripts/workbook_intake.py','e2e-adapter.json')]
    return {p:sha(safe(repo/p))for p in paths}
def export_argv(*,repo,project,properties,output_directory,wait_seconds=60,poll_interval=10):
    require(type(wait_seconds)is int and 1<=wait_seconds<=60 and type(poll_interval)is int and 1<=poll_interval<=wait_seconds,'Bounded export wait/poll settings required')
    return [sys.executable,'-u',str(Path(repo)/'shared/setup-export/task-level-export/scripts/export_setup_task_csv.py'),'--properties',str(properties),'--task-code',TASK,'--data','--project-id',Path(project).name,'--output-dir',str(output_directory),'--token-cache','auto','--no-open-browser','--wait-seconds',str(wait_seconds),'--poll-interval',str(poll_interval),'--callback-timeout','60']
def source_time(value,now):
    require(isinstance(value,dict)and set(value)=={'kind','startedAt','completedAt'}and value['kind']=='completion-observed','Source observation window shape differs')
    try:start=datetime.fromisoformat(value['startedAt'].replace('Z','+00:00'));end=datetime.fromisoformat(value['completedAt'].replace('Z','+00:00'))
    except Exception:raise SourceError('Source observation time invalid')from None
    require(start.tzinfo is not None and end.tzinfo is not None and start.utcoffset().total_seconds()==0 and end.utcoffset().total_seconds()==0 and start<=end<=now,'Source observation window future/reversed/non-UTC')
    return dict(value)
def verify_setup_source(*,repo,project,properties,environment,baseline,receipt,now=None):
    """Recompute source truth; no freshness, authenticity, runtime or import authority."""
    now=now or datetime.now(timezone.utc);require(now.tzinfo is not None,'Verification clock must be timezone-aware')
    repo=trusted_repository(repo);project=safe(project,file=False);properties=safe(properties);baseline=safe(baseline);receipt=safe(receipt)
    initial={str(p):sha(p)for p in(receipt,baseline,properties,safe(project/'state/project-state.json'),safe(contract_path()),Path(__file__).resolve(),safe(repo/REL/'e2e-adapter.json'),safe(repo/REL/'scripts/workbook_intake.py'),safe(repo/'core/auth/fusion-oauth-authentication/scripts/fusion_auth.py'),safe(repo/'core/project-mgmt/artifact-registry-manager/scripts/project_artifact_paths.py'))}
    repo,project,properties=project_context(repo,project,properties,environment);baseline=baseline_check(repo,project,baseline,environment)
    require(receipt.is_relative_to(project/'artifacts'),'Setup receipt must remain in project artifacts')
    value=strict_json(receipt.read_bytes());require(isinstance(value,dict),'Setup receipt must be an object');artifact=value.get('artifact')
    require(isinstance(artifact,dict)and set(artifact)=={'path','sha256'}and safe(artifact['path'])==baseline and artifact['sha256']==sha(baseline),'Receipt setup ZIP identity differs')
    require(value.get('taskCode')==TASK and value.get('environment')==environment and type(value.get('exitCode'))is int and value['exitCode']==0,'Receipt task/environment/exit differs')
    if 'schemaVersion'not in value:
        require(set(value)<= {'status','environment','taskCode','exitCode','processId','elapsedSeconds','artifact','capturedAt'}and value.get('status')=='COMPLETED'and value.get('capturedAt')is None,'Historical receipt must remain unknown-time identity only')
        if 'processId'in value:require(isinstance(value['processId'],str)and re.fullmatch(r'[0-9]+',value['processId']),'Historical process identity invalid')
        if 'elapsedSeconds'in value:require(type(value['elapsedSeconds'])in(int,float)and value['elapsedSeconds']>=0,'Historical elapsed time invalid')
        kind='legacy-historical-unknown';time={'kind':'unknown','startedAt':None,'completedAt':None};origin_binding='historical-origin-not-attested';producers={}
    else:
        keys={'schemaVersion','outcome','taskCode','environment','projectId','exportKind','criteriaCount','processId','exitCode','retrieved','nativeObservation','completionBasis','observationWindow','artifact','workflowSelection','observer','producerFingerprints','invocationSha256','setupFreshness','profile'}
        require(set(value)==keys and value['schemaVersion']=='card-mapping-setup-export-observation-v1'and value['outcome']=='completion-observed'and value['projectId']==project.name and value['exportKind']=='task-data'and type(value['criteriaCount'])is int and value['criteriaCount']==0 and value['retrieved']=='FileContent'and value['completionBasis']=='cli-success-and-completed-package-metadata'and value['setupFreshness']=='not-attested','Known receipt scope differs')
        require(isinstance(value['processId'],str)and re.fullmatch(r'[0-9]+',value['processId']),'Observed process identity invalid')
        require(value['profile']=={'path':properties.relative_to(repo).as_posix(),'sha256':sha(properties)},'Observed profile path/hash differs')
        native=value['nativeObservation'];require(isinstance(native,dict)and set(native)=={'csvSupported','reportedStatusCode','processCompleted','reportedBytes'}and native['csvSupported']=='Y'and native['reportedStatusCode']in('COMPLETED','(unknown)')and native['processCompleted']is True and type(native['reportedBytes'])is int and native['reportedBytes']==baseline.stat().st_size,'Native completion observation differs')
        producers=producer_fingerprints(repo);require(value['producerFingerprints']==producers,'Observed producer/source/catalog fingerprints changed')
        require(producers[REL+'/scripts/setup_source.py']==sha(Path(__file__))and producers[REL+'/references/setup-export-source-contract.json']==sha(contract_path()),'Executing source verifier/contract differs from selected task')
        require(value['observer']=={'path':'scripts/observe_setup_export.py','sha256':producers[REL+'/scripts/observe_setup_export.py']},'Observer source differs')
        selection_path=checked_ref(project,value['workflowSelection']);initial[str(selection_path)]=sha(selection_path);selection=strict_json(selection_path.read_bytes())
        require(isinstance(selection,dict)and set(selection)=={'schemaVersion','taskCode','environment','projectId','profile','producerFingerprints','invocationSha256','approved','actualUserReply','recordedAt','outputDirectory','coreAuthSelected','sourceAndRouteReviewed','waitSeconds','pollInterval'},'Selected workflow fields differ')
        require(selection.get('schemaVersion')=='card-mapping-setup-export-selection-v1'and selection.get('taskCode')==TASK and selection.get('environment')==environment and selection.get('projectId')==project.name and selection.get('profile')==value['profile']and selection.get('producerFingerprints')==producers and selection.get('invocationSha256')==value['invocationSha256'],'Selected export workflow differs')
        require(selection.get('approved')is True and isinstance(selection.get('actualUserReply'),str)and bool(selection['actualUserReply'].strip()),'Actual selected export approval missing')
        time=source_time(value['observationWindow'],now);require(selection.get('outputDirectory')==str(baseline.parent)and baseline.is_relative_to(project/'exports')and baseline.name==f'{environment}_setup_task_csv_export_{TASK.lower()}_{value["processId"]}.zip','Observed export output differs')
        require(selection.get('coreAuthSelected')is True and selection.get('sourceAndRouteReviewed')is True,'Selected core auth/source workflow missing')
        try:approved_at=datetime.fromisoformat(selection['recordedAt'].replace('Z','+00:00'));started=datetime.fromisoformat(time['startedAt'].replace('Z','+00:00'))
        except Exception:raise SourceError('Selected approval time invalid')from None
        require(approved_at.tzinfo is not None and 0<=(started-approved_at).total_seconds()<=86400,'Selected approval is after source start or stale')
        argv=export_argv(repo=repo,project=project,properties=properties,output_directory=baseline.parent,wait_seconds=selection.get('waitSeconds'),poll_interval=selection.get('pollInterval'))
        require(hashlib.sha256(canonical(argv)).hexdigest()==value['invocationSha256'],'Observed invocation differs from fixed shared route')
        require(isinstance(value['invocationSha256'],str)and re.fullmatch(r'[0-9a-f]{64}',value['invocationSha256']),'Invocation digest invalid')
        initial.update({str(repo/path):digest for path,digest in producers.items()});kind='automated-completion-observation';origin_binding='same-selected-profile-sha256'
    require(all(sha(safe(Path(path)))==digest for path,digest in initial.items()),'Setup source changed during verification')
    return {'schemaVersion':'card-mapping-setup-source-proof-v1','status':'verified_setup_source_integrity','taskCode':TASK,'environment':environment,'projectId':project.name,
        'baselineSha256':sha(baseline),'receipt':{'path':receipt.relative_to(project).as_posix(),'sha256':sha(receipt)},'receiptKind':kind,'sourceTime':time,'setupFreshness':'not-attested',
        'profileSha256':sha(properties),'originBinding':origin_binding,'helperScriptSha256':sha(Path(__file__)),'sourceContractSha256':sha(contract_path()),'sourceFingerprints':initial,
        'authCalls':0,'networkCalls':0,'subprocessCalls':0,'writes':0,'authority':'Source integrity/observation only; no authenticity, setup freshness, candidate or upload authority.'}
def require_source_use(proof,*,use,capture_started_at):
    """Apply shared bounded consumer policy to a freshly recomputed source proof."""
    require(isinstance(proof,dict)and proof.get('schemaVersion')=='card-mapping-setup-source-proof-v1'and proof.get('status')=='verified_setup_source_integrity'and proof.get('setupFreshness')=='not-attested','Recomputed setup-source proof required')
    require(use in('retained-reference-only','offline-verification','actual-preparation'),'Unknown setup-source use')
    try:start=datetime.fromisoformat(capture_started_at.replace('Z','+00:00'))if isinstance(capture_started_at,str)else capture_started_at
    except Exception:raise SourceError('Capture start invalid')from None
    require(isinstance(start,datetime)and start.tzinfo is not None and start.utcoffset().total_seconds()==0 and start<=datetime.now(timezone.utc),'Capture start must be actual UTC, not future')
    if use=='actual-preparation':
        require(proof.get('receiptKind')=='automated-completion-observation'and proof.get('originBinding')=='same-selected-profile-sha256','Actual preparation requires automated same-profile observation')
        time=source_time(proof.get('sourceTime'),start);end=datetime.fromisoformat(time['completedAt'].replace('Z','+00:00'))
        require(0<=(start-end).total_seconds()<=86400,'Source completion observation is older than24hours at capture')
    return {'schemaVersion':'card-mapping-setup-source-use-proof-v1','allowed':True,'sourceUse':use,'captureStartedAt':start.isoformat(),'setupFreshness':'not-attested','authority':'Bounded observation recency policy only, not database snapshot-time or fresh-setup attestation.'}
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in('repo','project','properties','environment','baseline','receipt'):parser.add_argument('--'+key,required=True)
    args=parser.parse_args()
    try:print(json.dumps(verify_setup_source(**vars(args))));return 0
    except Exception:print(json.dumps({'status':'blocked','failureClass':'input_validation','message':'Setup-source verification failed; source values suppressed','authCalls':0,'networkCalls':0,'subprocessCalls':0,'writes':0}));return 2
if __name__=='__main__':raise SystemExit(main())
