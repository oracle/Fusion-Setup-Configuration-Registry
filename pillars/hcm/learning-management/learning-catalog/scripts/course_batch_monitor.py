"""Monitor one accepted multi-Course load with one Core read per polling cycle."""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import signal
import time

from catalog_foundations import FoundationReads
from community_create_handoff import shared, read_json, REPO
from self_paced_monitor import exclusive_checkpoint
import course_create_batch as batch
import course_monitor as monitor
import course_load_result as result
import course_run_state as state
import course_write_handoff as handoff


def run(project, checkpoint, members, reader, *, clock=lambda: datetime.now(timezone.utc),
        sleep=time.sleep, monotonic=time.monotonic, stopped=lambda: False, resume=False, check_once=False):
    """Reuse Course timing, stop and diagnostic rules; retain every row's counts."""
    checkpoint=batch.project_file(project,checkpoint)
    saved=read_json(checkpoint); accepted=saved['accepted']
    batch.restore_rows(project,accepted,saved['item_checkpoints'],members)
    request=members[0]['request']; record=accepted['submissions'][0]
    current=saved.get('monitor') or monitor.start(request,record,submit_only=check_once or resume)
    if resume:
        current=state.resume(request,current,clock())
    elif not check_once and current['status'] != 'monitoring':
        raise ValueError('CRS-BATCH: explicitly resume the same stopped receipt')
    pending=[]
    def read(receipt):
        raw=reader(receipt); seen=clock().isoformat()
        pending.clear()
        for member,sub in zip(members,accepted['submissions']):
            r=member['request']
            pending.append(result.observe(r,sub,raw,seen,
                reader_target={k:r[k] for k in ('host','environment','runbook_ref')},
                registration_evidence=member['evidence'].get('read_observations',{}).get('loader_registration')))
        return pending[0]
    def save(value):
        saved['monitor']=value
        if pending and value.get('last_load') == pending[0] and value.get('status') not in ('stopped','interrupted'):
            saved['loads']=deepcopy(pending)
        state.persist(checkpoint,saved,project)
    current=(monitor.check_once(request,current,read,save,clock=clock) if check_once else
             monitor.run(request,current,read,save,clock=clock,sleep=sleep,monotonic=monotonic,stopped=stopped))
    return saved


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('project','batch-manifest','checkpoint','task-context','properties','run-config'):
        parser.add_argument('--'+name,type=Path,required=True)
    choice=parser.add_mutually_exclusive_group(required=True)
    choice.add_argument('--monitor',action='store_true')
    choice.add_argument('--check-once',action='store_true')
    choice.add_argument('--resume',action='store_true')
    args=parser.parse_args(argv)
    try:
        project=args.project.resolve(strict=True); project.relative_to(REPO/'project')
        if project == REPO/'project': raise ValueError('CRS-TARGET: select one project')
        batch.project_file(project,args.task_context)
        members=batch.read_members(project,args.batch_manifest)
        request=members[0]['request']
        _,_,_,runbook=handoff.selected(project,args.task_context,request)
        reads=FoundationReads(project,'manage-courses',properties=args.properties)
        metadata=shared('course_batch_monitor_metadata','core/data-loader/scripts/data_loader_metadata.py')
        if (any(str(getattr(reads,k)) != request[k] for k in ('host','environment','runbook_ref'))
                or str(metadata.read_run_id(args.run_config)) != runbook['workerJourneyId']):
            raise ValueError('CRS-TARGET: monitor target or Run Book differs')
        provider=shared('course_batch_monitor_core','core/data-loader/scripts/get_data_load_info.py')
        def reader(receipt):
            return provider.get_data_load_info(receipt['RequestId'],config_path=args.properties,
                                               auth_options={'open_browser':False})
        with exclusive_checkpoint(args.checkpoint):
            def interrupt(*_): raise KeyboardInterrupt()
            previous=signal.signal(signal.SIGTERM,interrupt)
            try:
                saved=run(project,args.checkpoint,members,reader,resume=args.resume,check_once=args.check_once)
            finally:
                signal.signal(signal.SIGTERM,previous)
        current=saved['monitor']; accepted=saved['accepted']
        report={'state':current['status'],'receipt':accepted['receipt'],'itemCount':len(members),
                'last_status':(current.get('last_load') or {}).get('status'),
                'last_check':current.get('last_check'),'environment':request['environment'],
                'operation':request['operation'],'elapsed_wait_seconds':max(0,(datetime.now(timezone.utc)-
                    datetime.fromisoformat(current['window_started_at'])).total_seconds()),
                'next_action':'Continue independent Course readback or explicitly resume this receipt; never resubmit the batch',
                'business_verified':False,'automaticRetry':False}
        print(json.dumps(report))
        observations=saved.get('loads',[])
        return 0 if len(observations)==len(members) and all(result.completed(m['request'],sub,load)
            for m,sub,load in zip(members,accepted['submissions'],observations)) else 2
    except Exception as error:
        request=locals().get('request',{'row_id':'unresolved','operation':'create'})
        diagnostic=state.diagnostic(request,'monitor',error)
        if 'project' in locals() and project != REPO/'project' and project.is_relative_to(REPO/'project'):
            try:
                state.persist(project/'state/manage-courses/diagnostics/batch-monitor.json',diagnostic,project)
            except (ValueError,OSError):
                pass
        print(json.dumps({'state':'blocked','diagnostic':diagnostic,'automaticRetry':False}))
        return 2


if __name__=='__main__':
    raise SystemExit(main())
