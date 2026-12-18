"""Prepare or execute one multi-item SPL load through a retained Core session.

No approval files, per-item uploads, background listeners or automatic replays.
"""
import argparse
from contextlib import ExitStack
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
import time
from types import SimpleNamespace

from catalog_access import fingerprint
from community_create_resolver import REPO
from community_create_handoff import shared
from self_paced_evidence import EvidenceStore
from self_paced_workflow import preflight_source
import self_paced_batch as batch
import self_paced_session_runner as host
import self_paced_run_state as state
import self_paced_write_handoff as handoff
import self_paced_create_linkage as linkage
import self_paced_load_result as loads
from self_paced_platform import acquire_lock, release_lock, run_configuration


def project_file(project, value):
    path=Path(value)
    if not path.is_absolute():
        resolved=path.resolve()
        path=resolved if resolved.is_relative_to(project) else project/path
    if path.is_symlink(): raise ValueError('SPL-BATCH: no symlink project input')
    path=path.resolve(strict=True); path.relative_to(project)
    if not path.is_file(): raise ValueError('SPL-BATCH: regular project input required')
    return path


def read_members(project, manifest_path, proposal_path=None, *, completing=False):
    entries=json.loads(project_file(project,manifest_path).read_text())
    if not isinstance(entries,list) or not entries:
        raise ValueError('SPL-BATCH: nonempty manifest list required')
    members=[]; proposal_paths=[]; proposal_rows={}; selected_rows={}
    from self_paced_intake import validate_request
    for row in entries:
        if (not isinstance(row,dict) or not {'requestPath','evidencePath'} <= set(row)
                or set(row)-{'requestPath','evidencePath','proposalPath'}):
            raise ValueError('SPL-BATCH: exact request/evidence/proposal paths required per item')
        request=json.loads(project_file(project,row['requestPath']).read_text())
        evidence=EvidenceStore(project).load(project_file(project,row['evidencePath']))
        proposal_ref = row.get('proposalPath') or proposal_path
        if request.get('operation') in ('update', 'activate') and not proposal_ref and not request.get('proposal_binding'):
            members.append({'request': request, 'evidence': evidence}); proposal_paths.append(None)
            continue
        proposal=project_file(project,proposal_ref)
        business=json.loads(proposal.read_text())
        if completing:
            # The accepted submission validates the entire request/facts below.
            # Reopening a pre-upload staging file would break receipt recovery.
            if (business.get('fingerprint')!=fingerprint({k:v for k,v in business.items() if k!='fingerprint'})
                    or request.get('proposal_binding',{}).get('fingerprint')!=business['fingerprint']):
                raise ValueError('SPL-PROPOSAL: accepted proposal changed')
        else:
            validate_request(business,request)
        proposal_rows[proposal]={r['row_ref'] for r in business['rows']}
        selected_rows.setdefault(proposal,set()).add(request['proposal_binding']['row_ref'])
        members.append({'request':request,'evidence':evidence}); proposal_paths.append(proposal)
    if any(selected_rows[path]!=rows for path,rows in proposal_rows.items()):
        raise ValueError('SPL-BATCH: include every requested proposal row or explicitly revise the scope')
    batch.context(members,verify_content=not completing)
    return members,proposal_paths


def item_paths(project, members, attempt_ref=None):
    key=fingerprint({'batch':batch.context(members)['fingerprint'], 'attempt':str(attempt_ref or '')})[:20]
    return [project/'state/manage-self-paced-learning/attempts'/
            ('batch-'+key+'-'+fingerprint(m['request']['row_id'])[:16]+'.json') for m in members]


def guards(project, members, proposals, paths, freezes=None):
    args=[]
    for index,(member,proposal,path) in enumerate(zip(members,proposals,paths)):
        selected=SimpleNamespace(project=project,checkpoint=path,proposal=proposal,project_rows=None)
        if freezes: selected.source_snapshot=freezes[index]
        host.ordinary_pre_submit(selected,member['request']); args.append(selected)
    return [arg.source_snapshot for arg in args]


def execute(args, project, members, proposals, *, emit=None, incoming=None):
    """All members reserve before the first possible send; one send for the batch."""
    emit=emit or (lambda value: print(json.dumps(value),flush=True))
    incoming=sys.stdin if incoming is None else incoming
    output=Path(args.checkpoint).resolve(); output.relative_to(project/'state/manage-self-paced-learning/batches')
    output.parent.mkdir(parents=True,exist_ok=True)
    if output.exists(): raise ValueError('SPL-NO-REPLAY: reconcile the retained batch; never resubmit it')
    paths=item_paths(project,members,output)
    for path in paths: path.parent.mkdir(parents=True,exist_ok=True)
    for member in members:
        request=member['request']; _,_,task,_=handoff.selected(project,args.task_context,request)
        if task['sequence']!=args.sequence: raise ValueError('SPL-BATCH: selected task sequence differs')
        handoff.configured_target(project,request)
    freezes=guards(project,members,proposals,paths)
    source=preflight_source(args.source)
    lock_path=project/'state/manage-self-paced-learning/session.lock'; lock_path.parent.mkdir(parents=True,exist_ok=True)
    lock=lock_path.open('a'); locked=False; run_config=None; core=None; adapter=None; reservations=[]; possible=False
    try:
        acquire_lock(lock); locked=True
        guards(project,members,proposals,paths,freezes)
        run_config=ExitStack()
        config_path=run_config.enter_context(run_configuration(members[0]['request']['runbook_ref']))
        command=[sys.executable,'-B',str(REPO/'pillars/hcm/learning-management/learning-management-common/scripts/learning_data_loader.py'),
            '--interactive-session',str(args.source),'--task-context',str(args.task_context),
            '--task-name','Manage Self-Paced Learning','--sequence',str(args.sequence),'--run-config',config_path]
        core=subprocess.Popen(command,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
        def send(value):
            core.stdin.write(json.dumps(value)+'\n'); core.stdin.flush()
            return host.read_core_event(core.stdout)
        first=host.read_core_event(core.stdout)
        adapter=batch.LiveBatchSession(core,members,first,project_id=project.name)
        emit(first)  # Host consumes the actual captured data in memory, never source rereads.
        for line in incoming:
            command=json.loads(line); operation=command.get('command')
            if operation=='rules':
                if set(command)!={'command','ruleResults'}: raise ValueError('SPL-BATCH: exact rule command required')
                answer=send(command); adapter.rules_accepted(core,answer); emit(answer)
            elif operation=='preview':
                answer=send({'command':'preview'}); emit({**answer,'markdown':adapter.preview(core,answer)})
            elif operation=='cancel':
                emit(send({'command':'cancel'})); return 0
            elif operation=='approve':
                if (not {'command','user_authorized'} <= set(command)
                        or set(command)-{'command','user_authorized','include_followups'}
                        or command['user_authorized'] is not True):
                    raise ValueError('SPL-BATCH: explicit approval of the current complete preview required')
                adapter.require_current_approval()
                guards(project,members,proposals,paths,freezes)
                if preflight_source(args.source)!=source: raise ValueError('SPL-BATCH: captured source changed')
                current_members,current_proposals=read_members(project,args.batch_manifest,getattr(args,'proposal',None))
                if current_members!=members or current_proposals!=proposals:
                    raise ValueError('SPL-BATCH: request, evidence, proposal or membership changed since capture')
                for member in members:
                    handoff.configured_target(project,member['request'])
                reads=handoff.recheck_registrations(project,members)
                for member,path in zip(members,paths):
                    r=member['request']; claim=host.claim_generated_title(project,r,path)
                    attempt={'row_id':r['row_id'],'request_fingerprint':fingerprint(r),
                        'item_scope':linkage.item_scope(r),'status':'reserved','submission_attempts':0,
                        'submission_possible':False,'automaticRetry':False,'batch_checkpoint':str(output)}
                    if linkage.generated(r): attempt['generated_title']=r['inputs']['learningItemTitle']
                    host.checkpoint(path,attempt,create=True); reservations.append((r,path,claim,attempt))
                approval=adapter.approval_command(core,user_authorized=True,reads=reads,
                    include_followups=command.get('include_followups',True))
                # Record all rows and the aggregate uncertainty before any write.
                retained={'batch_context':adapter.batch,'status':'submission_uncertain','submission_possible':True,
                          'automaticRetry':False,'item_checkpoints':[str(p) for p in paths],
                          'manifest':str(project_file(project,args.batch_manifest)),
                          'submission_started_at':datetime.now(timezone.utc).isoformat()}
                host.checkpoint(output,retained,create=True); possible=True
                for r,path,claim,attempt in reservations:
                    attempt.update(status='submission_uncertain',submission_attempts=1,submission_possible=True)
                    host.checkpoint(path,attempt); host.transition_claim(project,r,claim,'submission_started')
                answer=send(approval)  # The only approval and upload/initiation call.
                if answer.get('state')!='success':
                    retained['diagnostic']=host.terminal_diagnostic(answer); host.checkpoint(output,retained)
                accepted=adapter.accept(core,answer)
                # Persist the single receipt and ALL row records before individual updates.
                retained.update(status='accepted',accepted=accepted); host.checkpoint(output,retained)
                for (r,path,claim,attempt),sub in zip(reservations,accepted['submissions']):
                    attempt.update(status='accepted',submission=sub,
                        monitor=state.start(r,sub['receipt'],sub['accepted_at'],submission=sub))
                    host.checkpoint(path,attempt); host.transition_claim(project,r,claim,'accepted')
                emit({'state':'accepted','receipt':accepted['receipt'],'itemCount':len(members),
                      'checkpoint':str(output),'markdown':answer['markdown']}); return 0
            else:
                raise ValueError('SPL-BATCH: unsupported live command')
        return 2
    except (ValueError,KeyError,TypeError,OSError) as error:
        from self_paced_diagnostics import diagnostic
        detail=diagnostic(error,'batch_session',submission_possible=possible)
        for r,path,claim,attempt in reservations:
            if not possible:
                attempt.update(status='approval_not_sent',diagnostic=detail); host.checkpoint(path,attempt)
                if claim:
                    host.transition_claim(project,r,claim,'approval_not_sent'); host.release_zero_attempt(project,r,claim)
                attempt['status']='released_zero_attempt'; host.checkpoint(path,attempt)
        emit({'state':'submission_uncertain' if possible else 'blocked',**detail}); return 2
    finally:
        if adapter: adapter.close(core)
        if core:
            if core.stdin: core.stdin.close()
            try: core.wait(timeout=5)
            except subprocess.TimeoutExpired: core.terminate(); core.wait(timeout=5)
            if core.stdout: core.stdout.close()
        if run_config: run_config.close()
        try:
            if locked: release_lock(lock)
        finally:
            lock.close()


def restore_rows(project, saved, members):
    """Recover per-item acceptance after a crash using the already retained receipt.

    This performs only local journal repair; it never sends another create.
    """
    import self_paced_readback as readback
    accepted=saved['accepted']; paths=saved.get('item_checkpoints')
    if (accepted.get('batch_context')!=batch.context(members,verify_content=False)
            or len(accepted.get('submissions',[]))!=len(members)
            or not isinstance(paths,list) or len(paths)!=len(members) or len(set(paths))!=len(paths)):
        raise ValueError('SPL-BATCH: incomplete retained acceptance journal')
    for member,sub,name in zip(members,accepted['submissions'],paths):
        r=member['request']; path=project_file(project,name)
        path.relative_to(project/'state/manage-self-paced-learning/attempts')
        if readback.validate_submission(r,member['evidence']['foundations'],sub)!=accepted['receipt']:
            raise ValueError('SPL-BATCH: original per-item acceptance differs')
        prior=json.loads(path.read_text())
        if (prior.get('request_fingerprint')!=fingerprint(r)
                or prior.get('status') not in ('submission_uncertain','accepted','VERIFIED')
                or prior.get('submission') not in (None,sub)):
            raise ValueError('SPL-BATCH: reconcile conflicting per-item acceptance')
        if prior['status']=='VERIFIED': continue
        if prior.get('submission') is None:
            prior.update(status='accepted',submission=deepcopy(sub),
                         monitor=state.start(r,sub['receipt'],sub['accepted_at'],submission=sub))
            host.checkpoint(path,prior)
        if linkage.generated(r):
            key=fingerprint({k:r[k] for k in ('host','environment')} | {'title':r['inputs']['learningItemTitle']})
            claim=project/'state/manage-self-paced-learning/generated-titles'/(key+'.json')
            if not claim.is_file(): raise ValueError('SPL-BATCH: reconcile missing generated title journal')
            if json.loads(claim.read_text())['status']=='submission_started':
                host.transition_claim(project,r,claim,'accepted')


def monitor(project, checkpoint, members, *, reader=None, clock=lambda:datetime.now(timezone.utc),
            sleep=time.sleep, monotonic=time.monotonic, emit=None, resume=False):
    """One Core status read per 30-second poll for the entire accepted receipt."""
    emit=emit or (lambda value:print(json.dumps(value),flush=True))
    selected=project_file(project,checkpoint); saved=json.loads(selected.read_text())
    accepted=saved['accepted']
    restore_rows(project,saved,members)
    if accepted['batch_context']!=batch.context(members,verify_content=False): raise ValueError('SPL-BATCH: retained membership changed')
    previous=saved.get('monitor',{}).get('status')
    if previous=='terminal':
        raise ValueError('SPL-BATCH: terminal load retained; continue row readback, never replay it')
    if previous in ('timed_out','interrupted') and not resume:
        raise ValueError('SPL-BATCH: explicitly resume the same receipt with --resume')
    if resume:
        saved['monitor_window_started_at']=clock().isoformat()
        saved['monitor']={'status':'monitoring'}
    for member,sub in zip(members,accepted['submissions']):
        from self_paced_load_session import validate_record
        if validate_record(member['request'],sub)!=accepted['receipt']: raise ValueError('SPL-BATCH: receipt differs')
    if len(accepted['submissions'])!=len(members): raise ValueError('SPL-BATCH: missing retained rows')
    reads=handoff.FoundationReads(project,'manage-self-paced-learning')
    target={k:str(getattr(reads,k)) for k in ('host','environment','runbook_ref')}
    if any(target!={k:m['request'][k] for k in target} for m in members):
        raise ValueError('SPL-BATCH: status reader target differs')
    provider=shared('spl_batch_monitor','core/data-loader/scripts/get_data_load_info.py')
    reader=reader or (lambda receipt:provider.get_data_load_info(receipt['RequestId'],auth_options={'open_browser':False}))
    elapsed=(clock()-datetime.fromisoformat(saved.get('monitor_window_started_at') or accepted['submissions'][0]['accepted_at'])).total_seconds()
    end=monotonic()+max(0,state.DEADLINE-elapsed); next_poll=monotonic()+max(0,state.INTERVAL-elapsed)
    saved.setdefault('monitor',{'status':'monitoring'})
    try:
        while monotonic()<end:
            sleep(max(0,min(1,next_poll-monotonic())))
            if monotonic()<next_poll: continue
            dispatched=clock().isoformat(); saved['monitor']={'status':'monitoring','dispatched_at':dispatched}
            saved.setdefault('polling_history',[]).append({'dispatched_at':dispatched,'status':'in_flight'})
            host.checkpoint(selected,saved)
            raw=reader(accepted['receipt']); seen=clock().isoformat(); observations=[]
            for m,sub in zip(members,accepted['submissions']):
                observations.append(loads.observe(m['request'],accepted['receipt'],raw,seen,reader_target=target,
                    submission=sub,registration_evidence=m['evidence'].get('read_observations',{}).get('loader_registration')))
            saved['loads']=observations; status=observations[0]['status']
            for m,o,path in zip(members,observations,saved['item_checkpoints']):
                item=json.loads(Path(path).read_text())
                if item['status']!='VERIFIED':
                    item['monitor']=state.record(m['request'],item['monitor'],o,seen,dispatched_at=dispatched)
                    host.checkpoint(path,item)
            saved['polling_history'][-1].update(observed_at=seen,status=status)
            saved['monitor'].update(last_status=status,observed_at=seen)
            emit({'state':status,'receipt':accepted['receipt'],'itemCount':len(members)})
            if status in ('Succeeded','Failed','Warning','Cancelled'):
                saved['monitor']['status']='terminal'; host.checkpoint(selected,saved)
                return 0 if all(loads.completed(m['request'],accepted['receipt'],o,sub['accepted_at'],
                    now=clock(),submission=sub) for m,sub,o in zip(members,accepted['submissions'],observations)) else 2
            host.checkpoint(selected,saved); next_poll=monotonic()+max(0,state.INTERVAL-(clock()-datetime.fromisoformat(dispatched)).total_seconds())
        saved['monitor']['status']='timed_out'
    except KeyboardInterrupt:
        saved['monitor']['status']='interrupted'
    except Exception as error:
        from self_paced_diagnostics import diagnostic
        detail=diagnostic(error,'batch_monitor',submission_possible=True)
        saved['monitor'].update(status='interrupted',diagnostic=detail)
        emit({'state':'interrupted',**detail})
    host.checkpoint(selected,saved)
    emit({'state':saved['monitor']['status'],'receipt':accepted['receipt'],
          'last_status':saved['monitor'].get('last_status'),'environment':members[0]['request']['environment'],
          'operation':'create','elapsed_wait_seconds':max(0,(clock()-datetime.fromisoformat(accepted['submissions'][0]['accepted_at'])).total_seconds()),
          'next_action':'Reconcile or explicitly resume checks for this same request; never resubmit the batch'})
    return 2


def complete(project, checkpoint, members, *, dry_run=False, owner=None, emit=None):
    """Resume a receipt, never an import. Caller holds the checkpoint lock."""
    from self_paced_completion import run, summary
    selected=project_file(project,checkpoint); saved=json.loads(selected.read_text())
    if saved.get('status')!='accepted':
        raise ValueError('SPL-COMPLETION-BINDING: an accepted receipt is required')
    if not dry_run:
        restore_rows(project,saved,members)
        if owner is None:
            from self_paced_completion_owner import Owner
            owner=Owner(project,selected,saved,emit=emit)
    def save(progress):
        saved['completion']=deepcopy(progress); host.checkpoint(selected,saved)
    result=run(members,saved['accepted'],owner,save,prior=saved.get('completion'),
               project_id=project.name,dry_run=dry_run)
    if not dry_run and hasattr(owner, 'publish_report'):
        result['customer_report'] = owner.publish_report(result)
        save(result)
    (emit or (lambda event: print(json.dumps(event),flush=True)))(summary(result))
    return 0 if result['status'] in ('completed','planned','processing_deferred') else 2


def _main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--batch-manifest',required=True,type=Path)
    parser.add_argument('--project-root',type=Path)
    parser.add_argument('--proposal',type=Path)
    parser.add_argument('--task-context',type=Path)
    parser.add_argument('--sequence',type=int)
    parser.add_argument('--source',type=Path)
    parser.add_argument('--checkpoint',type=Path)
    parser.add_argument('--prepare',action='store_true')
    parser.add_argument('--output-dir',type=Path)
    parser.add_argument('--dry-run',action='store_true')
    parser.add_argument('--monitor',action='store_true')
    parser.add_argument('--complete',action='store_true',help='Complete an accepted receipt, including approved ESS jobs; never recreate items')
    parser.add_argument('--resume',action='store_true',help='Explicitly resume read-only checks for the same accepted receipt')
    args=parser.parse_args(argv)
    if args.project_root: project=args.project_root.resolve(strict=True)
    elif args.task_context:
        selected=args.task_context.resolve(strict=True).relative_to(REPO/'project'); project=REPO/'project'/selected.parts[0]
    else: parser.error('project-root or task-context required')
    project.relative_to(REPO/'project')
    if project==REPO/'project': parser.error('select one project')
    members,proposals=read_members(project,args.batch_manifest,args.proposal,completing=args.monitor or args.complete)
    if args.dry_run and not (args.prepare or args.complete):
        parser.error('--dry-run requires --prepare or --complete')
    if args.prepare:
        result=batch.build(members)
        if args.dry_run:
            print(json.dumps({'status':'validated','itemCount':len(members),'dataLoaderSubmissions':1,
                              'approvalCount':1,'processingClasses':result['processingClasses']})); return 0
        if not args.output_dir: parser.error('output-dir required for private preparation')
        from self_paced_binary_batch import private_source
        path=private_source(result,args.output_dir)
        print(json.dumps({'sourcePath':str(path),'itemCount':len(members),'dataLoaderSubmissions':1})); return 0
    if args.monitor or args.complete:
        if not args.checkpoint: parser.error('accepted batch checkpoint required')
        from self_paced_monitor import exclusive_checkpoint
        selected=project_file(project,args.checkpoint)
        with exclusive_checkpoint(selected):
            if args.monitor and json.loads(selected.read_text()).get('monitor',{}).get('status')!='terminal':
                monitor(project,selected,members,resume=args.resume)
                if json.loads(selected.read_text()).get('monitor',{}).get('status')!='terminal':
                    return 2
            return complete(project,selected,members,dry_run=args.dry_run)
    if not all((args.source,args.checkpoint,args.task_context,args.sequence)):
        parser.error('source, checkpoint, task-context and positive sequence required for a live session')
    with host.retained_terminal(sys.stdin):
        return execute(args,project,members,proposals)


def main(argv=None):
    try:
        return _main(argv)
    except (ValueError, KeyError, TypeError, OSError) as error:
        from self_paced_diagnostics import diagnostic
        detail=diagnostic(error,'batch_preflight')
        parser=argparse.ArgumentParser(add_help=False)
        parser.add_argument('--project-root'); parser.add_argument('--checkpoint'); parser.add_argument('--task-context')
        args,_=parser.parse_known_args(argv)
        try:
            if args.project_root: project=Path(args.project_root).resolve(strict=True)
            else:
                selected=Path(args.task_context).resolve(strict=True).relative_to(REPO/'project')
                project=REPO/'project'/selected.parts[0]
            project.relative_to(REPO/'project')
            if project==REPO/'project': raise ValueError('Select a project')
            folder=project/'state/manage-self-paced-learning/batches'
            folder.mkdir(parents=True,exist_ok=True)
            # A diagnostic never overwrites an accepted/uncertain batch receipt.
            state.persist(folder/'diagnostic.json',detail,project)
        except (ValueError, TypeError, OSError):
            pass
        print(json.dumps({'state':'blocked',**detail}),flush=True)
        return 2


if __name__=='__main__':
    raise SystemExit(main())
