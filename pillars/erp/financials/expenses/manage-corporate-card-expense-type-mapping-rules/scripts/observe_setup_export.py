"""Task-owned observation adapter; delegates existing shared export CLI once only."""
import argparse,hashlib,json,os,queue,re,subprocess,sys,threading,time
from datetime import datetime,timezone
from pathlib import Path
import setup_source as source
from artifact_publication import _directory, publish_json

MAX_CONSOLE=2_000_000
STATUS={'COMPLETED','COMPLETED_WARNINGS','COMPLETED_ERRORS','(unknown)','(no result yet)'}
def clock():return datetime.now(timezone.utc)
def persist(path,value):
    publish_json(source.safe(path, file=False), value)


def retain_unqualified(receipt):
    parent = _directory(receipt.parent, create=False)
    try:
        os.link(receipt.name, 'unqualified-observation.json', src_dir_fd=parent,
                dst_dir_fd=parent, follow_symlinks=False)
        os.unlink(receipt.name, dir_fd=parent)
    finally:
        os.close(parent)
def parse_console(raw,*,partial=False):
    source.require(isinstance(raw,bytes)and len(raw)<=MAX_CONSOLE,'Console bounds exceeded')
    if partial and not raw.endswith(b'\n'):raw=raw.rsplit(b'\n',1)[0]+b'\n'if b'\n'in raw else b''
    text=raw.decode('utf-8',errors='replace');tasks=[];ids=[];writes=[];statuses=[];retrieved=[];polls=[]
    for line in text.splitlines():
        if line.startswith('TaskCode:'):
            match=re.fullmatch(r'TaskCode: ([A-Z0-9_]+) \(.{1,1000}\); CSVExportImportSupportedFlag: (Y|N|\(unknown\))',line);source.require(match,'Malformed task identity anchor');tasks.append((match[1],match[2]))
        elif line.startswith('Started setup task '):
            match=re.fullmatch(r'Started setup task CSV export process: ([1-9][0-9]{0,31})',line);source.require(match,'Malformed/non-data process identity anchor');ids.append(match[1])
        elif line.startswith('Wrote '):
            match=re.fullmatch(r'Wrote (.{1,4096}) \(([0-9]{1,15}) bytes\)',line);source.require(match,'Malformed artifact identity anchor');writes.append((match[1],int(match[2])))
        elif line.startswith('StatusCode: '):
            value=line[len('StatusCode: '):];source.require(value in STATUS,'Unknown final status token');statuses.append(value)
        elif line.startswith('Retrieved: '):
            value=line[len('Retrieved: '):];source.require(value in('FileContent','ProcessLog'),'Unknown retrieval type');retrieved.append(value)
        elif line.startswith('ProcessCompletedFlag: '):
            match=re.fullmatch(r'ProcessCompletedFlag: (True|False|true|false|Y|N|yes|no|1|0|None); StatusCode: (COMPLETED|COMPLETED_WARNINGS|COMPLETED_ERRORS|\(unknown\)|\(no result yet\)); ResultCount: ([0-9]{1,9})',line)
            source.require(match and len(polls)<128,'Poll timeline malformed or oversized');polls.append({'completed':match[1].casefold()in('true','y','yes','1'),'status':match[2]})
    source.require(len(tasks)<=1 and len(ids)<=1 and len(writes)<=1 and len(statuses)<=1 and len(retrieved)<=1,'Conflicting or duplicate identity anchors')
    return {'task':tasks[0]if tasks else None,'processId':ids[0]if ids else None,'write':writes[0]if writes else None,'status':statuses[0]if statuses else(polls[-1]['status']if polls else None),'retrieved':retrieved[0]if retrieved else None,'processCompleted':polls[-1]['completed']if polls else False}
def run_child(argv,timeout):
    """One unbuffered child; memory-only console, bounded size/time, no retry."""
    # Shared token logging resolves its workspace from cwd; keep it on the same
    # exact repository already bound into the fixed shared CLI invocation.
    working_directory=Path(argv[2]).parents[4]
    proc=subprocess.Popen(argv,cwd=working_directory,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={**os.environ,'PYTHONUNBUFFERED':'1','PYTHONDONTWRITEBYTECODE':'1','PYTHONIOENCODING':'utf-8'})
    buffers={'stdout':bytearray(),'stderr':bytearray()};events=queue.Queue(maxsize=32);stop=threading.Event();threads=[]
    def read_pipe(name,stream):
        try:
            while not stop.is_set():
                chunk=os.read(stream.fileno(),65536)
                while not stop.is_set():
                    try:events.put((name,chunk),timeout=.2);break
                    except queue.Full:continue
                if not chunk:break
        except(OSError,ValueError):pass
    # Reader threads support ordinary subprocess pipes on Windows as well as
    # POSIX; select()/selectors cannot monitor Windows anonymous pipes.
    for name,stream in(('stdout',proc.stdout),('stderr',proc.stderr)):
        thread=threading.Thread(target=read_pipe,args=(name,stream),daemon=True);thread.start();threads.append(thread)
    deadline=time.monotonic()+timeout;reason=None
    try:
        ended=set()
        while len(ended)<2:
            if time.monotonic()>=deadline:reason='process_timeout';break
            try:name,chunk=events.get(timeout=.2)
            except queue.Empty:continue
            if not chunk:ended.add(name);continue
            buffers[name].extend(chunk)
            if sum(len(value)for value in buffers.values())>MAX_CONSOLE:reason='console_limit';break
        if reason:
            if proc.poll()is None:proc.terminate()
            try:proc.wait(timeout=5)
            except subprocess.TimeoutExpired:proc.kill();proc.wait(timeout=5)
        else:proc.wait(timeout=5)
        return {'returncode':proc.returncode,'stdout':bytes(buffers['stdout']),'reason':reason}
    finally:
        stop.set()
        for thread in threads:thread.join(timeout=.5)
        for stream in(proc.stdout,proc.stderr):stream.close()
def context(*,repo,project,properties,environment,export_dir,output,wait_seconds=60,poll_interval=10):
    repo,project,properties=source.project_context(repo,project,properties,environment);export_dir=source.safe(export_dir,file=False);output=source.safe(output,file=False)
    source.require(export_dir.is_relative_to(project/'exports')and export_dir!=project/'exports'and not export_dir.exists(),'Export directory must be a new exclusive same-project exports descendant')
    guard=source.module(repo,'core/project-mgmt/artifact-registry-manager/scripts/project_artifact_paths.py','setup_observer_paths','validate_artifact_path');guard.validate_artifact_path(output,project)
    argv=source.export_argv(repo=repo,project=project,properties=properties,output_directory=export_dir,wait_seconds=wait_seconds,poll_interval=poll_interval)
    return {'repo':repo,'project':project,'properties':properties,'environment':environment,'export_dir':export_dir,'output':output,'argv':argv,'waitSeconds':wait_seconds,'pollInterval':poll_interval,'guard':guard}
def plan(ctx):
    spec=source.strict_json(source.contract_path().read_bytes());expected=list(spec['producerPaths'])+[source.REL+'/'+x for x in('scripts/observe_setup_export.py','scripts/setup_source.py','references/setup-export-source-contract.json','scripts/workbook_intake.py','e2e-adapter.json')]
    missing=[p for p in expected if not(ctx['repo']/p).is_file()]
    return {'status':'plan-only','taskCode':source.TASK,'environment':ctx['environment'],'exportDirectory':str(ctx['export_dir']),'observationDirectory':str(ctx['output']),'invocationSha256':hashlib.sha256(source.canonical(ctx['argv'])).hexdigest(),'missingPackagedSources':missing,'executionReady':False,'approvalRequired':True,'subprocessCalls':0,'authCalls':0,'networkCalls':0,'writes':0}
def selected(ctx,path):
    path=source.safe(path);source.require(path.is_relative_to(ctx['project']/'artifacts'),'Selected export workflow must remain in project artifacts');value=source.strict_json(path.read_bytes());fingerprints=source.producer_fingerprints(ctx['repo'])
    expected={'schemaVersion':'card-mapping-setup-export-selection-v1','taskCode':source.TASK,'environment':ctx['environment'],'projectId':ctx['project'].name,'profile':{'path':ctx['properties'].relative_to(ctx['repo']).as_posix(),'sha256':source.sha(ctx['properties'])},'producerFingerprints':fingerprints,'invocationSha256':hashlib.sha256(source.canonical(ctx['argv'])).hexdigest(),'outputDirectory':str(ctx['export_dir']),'waitSeconds':ctx['waitSeconds'],'pollInterval':ctx['pollInterval']}
    source.require(isinstance(value,dict)and set(value)==set(expected)|{'approved','actualUserReply','recordedAt','coreAuthSelected','sourceAndRouteReviewed'}and all(value.get(k)==v for k,v in expected.items()),'Selected export identity/source/invocation differs')
    source.require(value['approved']is True and value['coreAuthSelected']is True and value['sourceAndRouteReviewed']is True and isinstance(value['actualUserReply'],str)and bool(value['actualUserReply'].strip()),'Actual immediate selected export approval/auth readiness missing')
    stamp=datetime.fromisoformat(value['recordedAt'].replace('Z','+00:00'));source.require(stamp.tzinfo is not None and 0<=(clock()-stamp).total_seconds()<=86400,'Selected export approval stale/future')
    source.require(fingerprints[source.REL+'/scripts/observe_setup_export.py']==source.sha(Path(__file__))and fingerprints[source.REL+'/scripts/setup_source.py']==source.sha(Path(source.__file__))and fingerprints[source.REL+'/references/setup-export-source-contract.json']==source.sha(source.contract_path()),'Actual export requires final packaged observer/helper/contract')
    watched={str(ctx['repo']/p):h for p,h in fingerprints.items()};watched.update({str(p):source.sha(p)for p in(path,ctx['properties'],ctx['project']/'state/project-state.json')})
    return value,watched
def unchanged(watched):source.require(all(source.sha(source.safe(Path(p)))==h for p,h in watched.items()),'Selected export source/profile/state changed')
def observe(ctx,workflow,runner=None):
    selection,watched=selected(ctx,workflow);unchanged(watched);ctx['guard'].validate_artifact_path(ctx['output'],ctx['project'])
    source.reserve_directory(ctx['output'])
    source.reserve_directory(ctx['export_dir'])
    started=clock().isoformat();attempted=False;summary={}
    try:
        unchanged(watched);attempted=True;result=(runner or run_child)(ctx['argv'],ctx['waitSeconds']+70);summary=parse_console(result['stdout'][:MAX_CONSOLE],partial=bool(result.get('reason')));unchanged(watched)
        if result.get('reason')or result['returncode']!=0:
            outcome={'status':'pending'if result.get('reason')=='process_timeout'or result['returncode']==3 else'failed','failureClass':'process_timeout'if result.get('reason')=='process_timeout'or result['returncode']==3 else'catalog_mismatch'if result.get('reason')=='console_limit'else'process_failed','taskCode':source.TASK,'environment':ctx['environment'],'processId':summary.get('processId'),'lastStatus':summary.get('status'),'startedAt':started,'observedAt':clock().isoformat(),'elapsedSeconds':(clock()-datetime.fromisoformat(started)).total_seconds(),'workflowSelection':{'path':Path(workflow).relative_to(ctx['project']).as_posix(),'sha256':source.sha(workflow)},'invocationSha256':selection['invocationSha256'],'automaticRetry':False,'resubmitAllowed':False,'identityUnknown':not bool(summary.get('processId')),'nextRoute':'shared.setup-export.task-level-export existing-process result helper only; separately selected'}
            persist(ctx['output']/'export-observation-failure.json',outcome);return outcome
        source.require(summary['task']==(source.TASK,'Y')and summary['processId']and summary['retrieved']=='FileContent'and summary['status']in('COMPLETED','(unknown)')and summary['processCompleted']is True and summary['write'],'Export completion observation incomplete or inconsistent')
        expected=ctx['export_dir']/f'{ctx["environment"]}_setup_task_csv_export_{source.TASK.lower()}_{summary["processId"]}.zip';source.require(source.safe(summary['write'][0])==expected and summary['write'][1]==expected.stat().st_size,'Actual Wrote path/size differs from process identity')
        source.baseline_check(ctx['repo'],ctx['project'],expected,ctx['environment']);unchanged(watched)
        value={'schemaVersion':'card-mapping-setup-export-observation-v1','outcome':'completion-observed','taskCode':source.TASK,'environment':ctx['environment'],'projectId':ctx['project'].name,'exportKind':'task-data','criteriaCount':0,'processId':summary['processId'],'exitCode':0,'retrieved':'FileContent','nativeObservation':{'csvSupported':'Y','reportedStatusCode':summary['status'],'processCompleted':summary['processCompleted'],'reportedBytes':summary['write'][1]},'completionBasis':'cli-success-and-completed-package-metadata','observationWindow':{'kind':'completion-observed','startedAt':started,'completedAt':clock().isoformat()},'artifact':{'path':str(expected),'sha256':source.sha(expected)},'workflowSelection':{'path':Path(workflow).relative_to(ctx['project']).as_posix(),'sha256':source.sha(workflow)},'observer':{'path':'scripts/observe_setup_export.py','sha256':source.sha(Path(__file__))},'producerFingerprints':selection['producerFingerprints'],'invocationSha256':selection['invocationSha256'],'setupFreshness':'not-attested','profile':selection['profile']}
        receipt=ctx['output']/'setup-export-observation.json';persist(receipt,value)
        try:proof=source.verify_setup_source(repo=ctx['repo'],project=ctx['project'],properties=ctx['properties'],environment=ctx['environment'],baseline=expected,receipt=receipt)
        except Exception:
            retain_unqualified(receipt);raise
        unchanged(watched);return {'status':'completion-observed','receipt':{'path':str(receipt),'sha256':source.sha(receipt)},'processId':summary['processId'],'setupFreshness':'not-attested','sourceProofSha256':hashlib.sha256(source.canonical(proof)).hexdigest(),'automaticRetry':False}
    except Exception:
        failure={'status':'failed','failureClass':'catalog_mismatch','message':'Export observation failed its bounded contract; console/values suppressed','taskCode':source.TASK,'processId':summary.get('processId'),'lastStatus':summary.get('status'),'submissionAttempted':attempted,'identityUnknown':not bool(summary.get('processId')),'automaticRetry':False,'resubmitAllowed':False}
        persist(ctx['output']/'export-observation-failure.json',failure);return failure
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in('repo','project','properties','environment','export-dir','output'):parser.add_argument('--'+key,required=True)
    parser.add_argument('--wait-seconds',type=int,default=60);parser.add_argument('--poll-interval',type=int,default=10);parser.add_argument('--workflow-selection');parser.add_argument('--execute-export',action='store_true');args=parser.parse_args()
    try:
        ctx=context(repo=args.repo,project=args.project,properties=args.properties,environment=args.environment,export_dir=args.export_dir,output=args.output,wait_seconds=args.wait_seconds,poll_interval=args.poll_interval)
        if not args.execute_export:result=plan(ctx)
        else:
            source.require(args.workflow_selection is not None,'Actual selected export workflow required');result=observe(ctx,args.workflow_selection)
        print(json.dumps(result));return 0 if result['status']in('plan-only','completion-observed')else 2
    except Exception:print(json.dumps({'status':'blocked','failureClass':'input_validation','message':'Export observer preflight failed; values suppressed','automaticRetry':False}));return 2
if __name__=='__main__':raise SystemExit(main())
