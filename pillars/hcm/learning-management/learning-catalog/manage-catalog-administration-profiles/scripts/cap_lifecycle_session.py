"""Disposable lifecycle session integration; core owns preview and submission.

The durable profile reservation contains no payload or approval. Keep it after
process loss or submission until the declared lifecycle reconciliation completes.
"""
import copy
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys
import uuid
import cap_lifecycle_loader as L
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/'learning-management-common/scripts'))
import catalog_import as C
import catalog_session_rules as S


def command(args, request, authorization):
    L.qualification(request,authorization)
    # Validate exact catalog binding with generic overrides disabled first.
    safe=copy.copy(args);safe.waive_task_readiness=False
    result=C.build_command(safe)
    from task_context import resolve_task_context
    task=resolve_task_context(args.task_context,args.task_name,args.sequence)
    L.policy.require(task['task_code']==L.common.cap_workflow.CODE,'Lifecycle requires CAP task.')
    result.append('--allow-readiness-override')
    return result


def evaluate(event, *, request, authorization, mapping, project, config, run_id,
             inspect=L.inspection.inspect):
    plan=S.task_plan(event,'manage-catalog-administration-profiles')
    L.qualification(request,authorization);L.graph()
    guard=L.common._shared_module('cap_lifecycle_session_binding','core/runbook/scripts/runbook_guard.py')
    bound=guard.require_project_runbook(Path(project).resolve())
    L.policy.require(bound['serverUrl']==request['host']==config['host']
        and config['environment']==request['environment']
        and str(bound['workerJourneyId'])==str(run_id),'Lifecycle target or Run Book differs.')
    observed=inspect(request);L.qualification(request,authorization,observed)
    current=copy.deepcopy(mapping)
    checked=datetime.fromisoformat(current['verifiedAt'].replace('Z','+00:00'))
    expires=datetime.fromisoformat(current['expiresAt'].replace('Z','+00:00'))
    L.policy.require(checked.tzinfo is not None and expires.tzinfo is not None
        and checked <= datetime.now(timezone.utc) < expires,'Lifecycle mapping evidence expired.')
    L.candidate_validation.update.validate_privilege_assessment(current.get('checks',{}).get('privileges'))
    # Mapping must be independently obtained; freshness is never renewed here.
    L.policy.require(current.get('baseline')==observed['baseline'],'Mapping baseline changed.')
    candidate=L.candidate_validation.build_candidate(request,observed,current)
    L.policy.require(candidate['status']=='candidate_only','Lifecycle is blocked or no-op.')
    S.compare(event,'manage-catalog-administration-profiles',[("learningCatalogProfiles",[candidate['row']])])
    latest=inspect(request);L.qualification(request,authorization,latest)
    again=L.candidate_validation.build_candidate(request,latest,current)
    L.policy.require(again.get('row')==candidate['row'] and latest['baseline']==observed['baseline'],
                     'Lifecycle state changed during validation.')
    results=[];covered_all=set()
    for resource in plan['ruleResources']:
        covered=[n['id'] for n in resource['nodes'] if n['id'] in L.NODES[:-1]]
        covered_all.update(covered)
        override='CAP-LQ-DESIGN' in covered
        results.append({'source':resource['file'],'status':'overridden' if override else 'passed' if covered else 'not_applicable',
            'changes':[],'issues':[{'severity':'warning' if override else 'info',
            'message':L.WARNING if override else 'Evaluated: '+', '.join(covered)}] if covered else []})
    L.policy.require(covered_all==set(L.NODES[:-1]),'Lifecycle rule coverage incomplete.')
    return {'status':'ready_for_session_preview','ruleResults':results,'write_eligible':False,
            'general_rollout_qualified':False,'observation':copy.deepcopy(latest)}


def start(args, *, request, authorization, project):
    """Start unchanged public CLI with a cross-route profile reservation.

    Host retains the returned process and uses public newline JSON commands.
    Never release the reservation merely because the process exited.
    """
    argv=command(args,request,authorization)
    project=Path(project).resolve(strict=True)
    guard=L.common._shared_module('cap_lifecycle_session_start_binding','core/runbook/scripts/runbook_guard.py')
    bound=guard.require_project_runbook(project)
    L.policy.require(bound['serverUrl']==request['host'],'Project target differs.')
    # All payload/approval state stays in the core process. Only operation identity
    # is recorded to prevent another route replaying an uncertain attempt.
    attempt=uuid.uuid4().hex
    observation={'environment':{'name':request['environment'],'host':request['host']}}
    lock,_,_=L.native.run_paths(project,{'observation':observation,'request':request,'approval_instance':attempt})
    with L.native.profile_guard(lock):
        L.policy.require(not lock.exists(),'Unresolved lifecycle reservation; reconcile before retry.')
        L.submission._save_exclusive(lock,{'route':'cap-lifecycle-session-v1','attempt':attempt,
            'operation':request['operation'],'status':'session_reserved','runID':str(bound['workerJourneyId'])})
        try:
            process=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
        except OSError:
            # Popen failed before a child existed; there was no opportunity to submit.
            lock.unlink()
            raise
    return process, {'reservation':str(lock),'attempt':attempt,'write_eligible':False}


def verify(*, project, request, reservation, initiation, before=None, allow_missing_baseline=False,
           status_getter=None, inspect=L.inspection.inspect):
    """Separately requested status/readback; only correlated success releases lock.

    initiation is the actual core initiation result, before is the independently
    observed pre-load business state. Neither is a saved execution approval.
    """
    environment={'name':request['environment'],'host':request['host']}
    if before is None:
        L.policy.require(allow_missing_baseline is True and bool(request.get('expected_id')),
                         'Missing pre-load observation; use explicit completed-attempt reconciliation.')
    else:
        L.policy.require(before.get('environment')==environment,'Readback baseline target differs.')
    lock,_,_=L.native.run_paths(Path(project).resolve(),{'observation':{'environment':environment},'request':request,
                                                    'approval_instance':reservation['attempt']})
    L.policy.require(str(lock)==reservation['reservation'],'Reservation target differs.')
    marker=L.common._json(lock)
    L.policy.require(marker.get('route')=='cap-lifecycle-session-v1'
        and marker.get('attempt')==reservation['attempt'] and marker.get('operation')==request['operation'],
        'Another attempt owns this reservation.')
    L.policy.require(initiation.get('RequestId') and initiation.get('ContentId') and initiation.get('dataSetName'),
                     'Actual initiation identifiers required; never retry an unknown outcome.')
    if status_getter is None:
        monitor=L.common._shared_module('cap_session_lifecycle_status','core/data-loader/scripts/get_data_load_info.py')
        status_getter=monitor.get_data_load_info
    final={'environment':environment,'operation':request['operation'],'request':request,
           'observation':before,'archiveName':initiation['dataSetName']}
    status=status_getter(initiation['RequestId'])
    loaded=L.load_succeeded(status,initiation,final)
    readback=False
    absent=False
    if loaded:
        observed=inspect({k:v for k,v in request.items() if k!='expected_state'},
                         branch='lifecycle_verify',allow_absent=request['operation']=='delete')
        absent=observed.get('absent') is True
        if before is not None:
            readback=L.readback_matches(final,observed)
        else:
            value=observed.get('baseline',{})
            readback=(observed.get('environment')==environment
                and value.get('learningCatalogProfileNumber')==request['number']
                and str(value.get('learningCatalogProfileId'))==request['expected_id']
                and value.get('status')==L.policy.STATES[request['operation']])
    preservation=readback and before is not None and not absent
    result={'status':('verified_disposable_operation' if preservation else
                     'state_verified_preservation_unverified') if loaded and readback else 'unverified',
            'loaderCompletionVerified':loaded,'readbackVerified':readback,
            'preservationVerified':preservation,
            'baselineAvailable':before is not None,'generalRolloutQualified':False,
            'RequestId':initiation['RequestId'],'attempt':reservation['attempt']}
    if loaded and readback:
        with L.native.profile_guard(lock):
            L.policy.require(L.common._json(lock)==marker,'Reservation changed during verification.')
            L.submission._save_exclusive(lock.parent/(reservation['attempt']+'.session-result.json'),result)
            lock.unlink()
    return result


class SessionOutcome:
    """Host-owned memory across submission and a later user-requested verify.

    No executable payload, preview or baseline is persisted. Keep this object
    alive after core initiation succeeds; a lost host uses explicit recovery.
    """
    def __init__(self, *, project, request, reservation):
        self.project=Path(project)
        self.request=copy.deepcopy(request)
        self.reservation=copy.deepcopy(reservation)
        self.before=None
        self.initiation=None

    def retain_evaluation(self, evaluated):
        L.policy.require(self.initiation is None and evaluated.get('status')=='ready_for_session_preview'
                         and isinstance(evaluated.get('observation'),dict), 'Validated observation required.')
        self.before=copy.deepcopy(evaluated['observation'])

    def accept_initiation(self, event):
        import re
        L.policy.require(self.initiation is None and self.before is not None
                         and event.get('state')=='success', 'One successful core initiation required.')
        markdown=event.get('markdown','')
        sets=re.findall(r'^\| Data Set Name \| ([^|\r\n]+) \|$',markdown,re.M)
        ids=re.findall(r'^\| Content ID \(Request ID\) \| (UCMFA[0-9]+) \(([1-9][0-9]*)\) \|$',markdown,re.M)
        L.policy.require(len(sets)==len(ids)==1, 'Core initiation identifiers are missing or ambiguous.')
        self.initiation={'dataSetName':sets[0].strip(),'ContentId':ids[0][0],'RequestId':ids[0][1]}
        return copy.deepcopy(self.initiation)

    def verify(self, **readers):
        L.policy.require(self.initiation is not None and self.before is not None,
                         'Original observation and accepted initiation required.')
        return verify(project=self.project,request=self.request,reservation=self.reservation,
                      initiation=self.initiation,before=self.before,**readers)
