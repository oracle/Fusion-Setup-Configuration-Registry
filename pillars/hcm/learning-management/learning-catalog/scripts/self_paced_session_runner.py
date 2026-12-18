"""Attached SPL host for Core's public stdin/stdout session; never detached.

Captured inputs, rule commands and preview IDs stay in memory. Only independent
request/readiness files and the attempt/receipt checkpoint are durable. Explicit
host authorization is required at the current preview, not read from a file.
"""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
import json
import hashlib
import re
from pathlib import Path
import subprocess
import sys
from contextlib import ExitStack
import os
import tempfile
from self_paced_platform import acquire_lock, release_lock, retained_terminal, run_configuration

from catalog_access import fingerprint
from community_create_resolver import REPO
import self_paced_execution_manifest as manifest
import self_paced_load_session as session
import self_paced_run_state as monitoring
import self_paced_write_handoff as handoff
import self_paced_create_linkage as linkage
from self_paced_evidence import EvidenceStore, source_check
from self_paced_workflow import MAX_EVENT_BYTES, preflight_source
from self_paced_diagnostics import diagnostic


def read(path, project=None):
    if project is not None:
        return EvidenceStore(project).load(path)
    return json.loads(Path(path).read_text())


def read_core_event(stream):
    """Core's CLI emits one validating progress event before its first data.

    Do not mistake progress for a capture or skip terminal/error events. Bound
    the JSON line read; Core owns request timeouts and the retained connection.
    """
    for index in range(2):
        line = stream.readline(-1 if MAX_EVENT_BYTES is None else MAX_EVENT_BYTES + 1)
        if (not line or not line.endswith('\n')
                or MAX_EVENT_BYTES is not None and len(line.encode('utf-8')) > MAX_EVENT_BYTES):
            raise ValueError('SPL-SESSION: lost or invalid Core event; do not replay')
        event = json.loads(line)
        if index == 0 and event == {'state': 'validating'}:
            continue
        return event
    raise ValueError('SPL-SESSION: Core capture unavailable')


def check_request(row, request):
    expected = deepcopy(row['request'])
    if row.get('identity_from'):
        expected['object_id'] = request.get('object_id')
    if expected != request:
        raise ValueError('SPL-MANIFEST: current request differs from authorized intent')


def pre_submit(args, request):
    if getattr(args, 'mode', 'fixed') == 'ordinary':
        return ordinary_pre_submit(args, request)
    frozen, business = read(args.freeze), read(args.manifest)
    for name, digest in frozen.get('qualification_files', {}).items():
        path = (REPO / name).resolve(strict=True)
        path.relative_to(REPO / 'project')
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError('SPL-SOURCE-DRIFT: retained source qualification changed')
    if 'registration_fingerprints' in frozen:
        evidence = read(args.evidence, getattr(args, 'project', None))
        actual = evidence['foundations']['self_paced_snapshot']['loaderContract']['registration_contract']['fingerprint']
        if actual != frozen['registration_fingerprints'][request['operation']]:
            raise ValueError('SPL-REGISTRATION-DRIFT: fresh preparation and new authorization required')
    current = manifest.source_snapshot(REPO, project_scripts=frozen.get('project_scripts', []),
        **({'relevant_only': True} if frozen['source'].get('scope') == 'spl_execution_dependencies.v1' else {}))
    if getattr(args, 'project', None):
        check = source_check(frozen['source'], current)
        check['checked_at'] = datetime.now(timezone.utc).isoformat()
        monitoring.persist(Path(args.checkpoint).parent / 'source-check.json', check, args.project)
    selected = manifest.next_row(business, read(args.results),
        expected_fingerprint=frozen['manifest_fingerprint'], frozen_source=frozen['source'], current_source=current)
    if selected.get('row_id') != request['row_id']:
        raise ValueError('SPL-MANIFEST: this request is not the next eligible untouched entry')
    row = next(r for r in business['entries'] if r['id'] == request['row_id'])
    check_request(row, request)
    # This complete project inventory includes historical attempts outside this
    # manifest. Do not supply an empty inventory to hide unresolved receipts.
    inventory = read(args.project_rows)
    if inventory.get('complete') is not True or not isinstance(inventory.get('rows'), list):
        raise ValueError('SPL-MONITOR: reconciled complete project receipt inventory required')
    for prior in inventory['rows']:
        if prior.get('host') != request['host'] or prior.get('environment') != request['environment']:
            raise ValueError('SPL-MONITOR: receipt inventory target mismatch')
        if not prior.get('object_key') and not prior.get('generated_title'):
            raise ValueError('SPL-MONITOR: reconcile unknown prior write identity')
        prior_scope = {**prior, 'operation': prior.get('operation') or
                       ('create' if prior.get('generated_title') else None)}
        same = linkage.same_item(request, prior_scope)
        stop_all = business.get('failure_policy', 'stop_on_uncertainty') == 'stop_on_uncertainty'
        if (same or stop_all and prior.get('status') == 'submission_uncertain') and prior.get('execution_settled') is not True:
            raise ValueError('SPL-MONITOR: prior same-item execution remains unsettled')
    if Path(args.checkpoint).exists():
        raise ValueError('SPL-NO-REPLAY: this attempt checkpoint already exists')
    previous = read(args.results).get(request['row_id'])
    if previous is not None and not manifest.unattempted(previous):
        raise ValueError('SPL-NO-REPLAY: no explicit zero-attempt proof for this recorded row')
    return selected.get('results', {}).get(request['row_id'])


def ordinary_pre_submit(args, request):
    """One business request, no test manifest, case IDs or repository-wide freeze."""
    current = manifest.source_snapshot(REPO, relevant_only=True, private_runbook_ref=request['runbook_ref'])
    if getattr(args, 'source_snapshot', None) is None:
        args.source_snapshot = current
    else:
        manifest.require_frozen(args.source_snapshot, current)
    if Path(args.checkpoint).exists():
        raise ValueError('SPL-NO-REPLAY: reconcile or release the existing attempt first')
    if getattr(args, 'proposal', None):
        import self_paced_intake as intake
        intake.validate_request(read(args.proposal), request)
    elif request.get('proposal_binding') or request.get('operation') == 'create':
        raise ValueError('SPL-PROPOSAL: bound proposal must be supplied for validation')
    directory = Path(args.project) / 'state/manage-self-paced-learning/attempts'
    # Include named historical runner checkpoints outside the new ledger. Do
    # not treat a new ordinary mode as permission to forget a fixed-run attempt.
    candidates = set(directory.glob('*.json'))
    for pattern in ('*attempt*.json', '*checkpoint*.json'):
        candidates.update(Path(args.project).rglob(pattern))
    if len(candidates) > 1000:
        raise ValueError('SPL-NO-REPLAY: reconcile the bounded project attempt inventory')
    for path in candidates:
        if path.name in ('diagnostic.json', 'source-check.json'):
            continue
        if path.is_symlink() or path.stat().st_size > 4*1024*1024:
            raise ValueError('SPL-NO-REPLAY: unsafe or oversized attempt inventory record')
        prior = read(path)
        if not isinstance(prior, dict):
            raise ValueError('SPL-NO-REPLAY: malformed attempt inventory record')
        is_attempt = {'request_fingerprint', 'row_id', 'status'} <= prior.keys()
        if not is_attempt:
            if path.parent == directory:
                # The audience owner keeps its completed association journal
                # beside the parent checkpoint. It is not another parent write.
                receipt = prior.get('parent_receipt', {})
                scope = prior.get('scope', {})
                members = prior.get('members')
                if (path.name.endswith('-audiences.json') and prior.get('status') == 'verified'
                        and prior.get('associations_verified') is True
                        and type(prior.get('total')) is int and prior['total'] > 0
                        and prior.get('loaded') == prior['total'] and prior.get('failed') == 0
                        and isinstance(receipt, dict) and set(receipt) == {'ContentId', 'RequestId', 'dataSetName'}
                        and re.fullmatch(r'UCMFA[0-9]+', str(receipt['ContentId']))
                        and str(receipt['RequestId']).isdecimal() and int(receipt['RequestId']) > 0
                        and isinstance(receipt['dataSetName'], str) and receipt['dataSetName']
                        and isinstance(scope, dict) and set(scope) == {'host', 'environment', 'principal', 'runbook_ref'}
                        and all(isinstance(v, str) and v for v in scope.values())
                        and isinstance(members, list) and members
                        and all(isinstance(v, str) and re.fullmatch(r'[0-9a-f]{64}', v) for v in members)):
                    continue
                # The monitor historically saved a load-status observation here.
                # It has no attempt authority and must not block unrelated rows.
                from self_paced_load_result import SOURCE, PROVIDER
                proof = prior.get('data_set_evidence', {})
                if prior.get('provider') != PROVIDER or proof.get('source') != SOURCE:
                    raise ValueError('SPL-NO-REPLAY: malformed attempt inventory record')
            continue
        if prior.get('status') == 'FAILED_NO_CHANGE':
            proof = prior.get('reconciliation', {})
            load = proof.get('load', {})
            if (proof.get('source') != 'self_paced_session_runner.reconcile_date_rejection'
                    or load.get('status') != 'Failed'
                    or tuple(str(load.get(k)) for k in ('total', 'loaded', 'failed')) != ('1', '0', '1')
                    or proof.get('baseline_fingerprint') != prior.get('submission', {}).get('baseline_fingerprint')):
                raise ValueError('SPL-NO-REPLAY: failed deactivation needs attributable no-change reconciliation')
            continue
        if prior.get('status') not in ('released_zero_attempt', 'FAILED_NO_CREATION'):
            scope = prior.get('item_scope') or {
                **prior.get('submission', {}).get('binding', {}),
                **{k: prior[k] for k in ('object_key', 'object_id', 'generated_title') if k in prior},
                'operation': 'create' if prior.get('generated_title') else None,
            }
            if (prior['request_fingerprint'] == fingerprint(request) or prior['row_id'] == request['row_id']
                    or prior.get('status') != 'VERIFIED' and linkage.same_item(request, scope)):
                raise ValueError('SPL-NO-REPLAY: reconcile previous same-item attempt before a new submission')
    if getattr(args, 'project_rows', None):
        inventory = read(args.project_rows)
        if inventory.get('complete') is not True or not isinstance(inventory.get('rows'), list):
            raise ValueError('SPL-NO-REPLAY: complete historical project inventory required')
        if any(r.get('execution_settled') is not True and linkage.same_item(request,
               {**r, 'operation': r.get('operation') or ('create' if r.get('generated_title') else None)})
               for r in inventory['rows']):
            raise ValueError('SPL-NO-REPLAY: historical project inventory remains unsettled')
    return None


def claim_generated_title(project, request, output):
    """Exclusive durable claim; never remove after a possible submission.

    The claim deliberately survives lost processes. Reconciliation must prove
    zero attempts or a terminal pre-load rejection before reusing one; absence of
    a receipt is insufficient.
    """
    if not linkage.generated(request):
        return None
    root = Path(project).resolve(strict=True)
    root.relative_to(REPO / 'project')
    directory = root / 'state/manage-self-paced-learning/generated-titles'
    directory.resolve().relative_to(root)
    directory.mkdir(parents=True, exist_ok=True)
    key = fingerprint({k: request[k] for k in ('host', 'environment')} | {'title': request['inputs']['learningItemTitle']})
    target = directory / (key + '.json')
    lock = directory / '.lock'
    lock.mkdir()
    try:
        for previous in directory.glob('*.json'):
            retained = read(previous)
            if (previous != target and retained.get('status') not in ('released_zero_attempt', 'FAILED_NO_CREATION')
                    and (retained.get('request_fingerprint') == fingerprint(request)
                         or retained.get('row_id') == request['row_id']
                         or retained.get('attempt_identity') == linkage.attempt_identity(request))):
                raise ValueError('SPL-NO-REPLAY: this generated attempt was already reserved')
        if target.exists():
            previous = read(target)
            if previous.get('status') in ('released_zero_attempt', 'FAILED_NO_CREATION'):
                # Keep prior audit history when a reconciled title is reserved again.
                history = previous.get('history', []) + [{k:v for k,v in previous.items() if k != 'history'}]
            else:
                raise ValueError('SPL-NO-REPLAY: this generated title was already used')
        else:
            history = []
        checkpoint(target, {'request_fingerprint': fingerprint(request), 'row_id': request['row_id'],
            'title': request['inputs']['learningItemTitle'], 'checkpoint': str(output),
            'attempt_identity': linkage.attempt_identity(request),
            'status': 'reserved', 'submission_attempts': 0, 'history': history,
            'automaticRetry': False}, create=not target.exists())
    finally:
        lock.rmdir()
    return target


def transition_claim(project, request, claim, status):
    if claim is None:
        return
    root = Path(project).resolve(strict=True)
    target = Path(claim).resolve(strict=True)
    target.relative_to(root / 'state/manage-self-paced-learning/generated-titles')
    lock = target.parent / '.lock'
    lock.mkdir()
    try:
        prior = read(target)
        allowed = {'reserved': {'approval_not_sent', 'submission_started'},
                   'submission_started': {'accepted'}, 'approval_not_sent': {'released_zero_attempt'}}
        if prior.get('request_fingerprint') != fingerprint(request) or status not in allowed.get(prior['status'], set()):
            raise ValueError('SPL-NO-REPLAY: invalid reservation transition')
        if status == 'released_zero_attempt':
            attempt = read(prior['checkpoint'])
            if (attempt.get('request_fingerprint') != fingerprint(request) or attempt.get('status') != 'approval_not_sent'
                    or attempt.get('submission_attempts') != 0 or attempt.get('submission_possible') is not False
                    or any(attempt.get(k) for k in ('receipt', 'submission', 'submission_started_at'))):
                raise ValueError('SPL-NO-REPLAY: positive zero-attempt proof required')
        previous_status = prior['status']
        prior.update(status=status)
        if status == 'submission_started':
            prior['submission_attempts'] = 1
        prior.setdefault('transitions', []).append({'from': previous_status, 'to': status,
            'at': datetime.now(timezone.utc).isoformat(), 'source': 'self_paced_session_runner'})
        monitoring.persist(target, prior, project)
    finally:
        lock.rmdir()


def release_zero_attempt(project, request, claim):
    """Audited recovery, never inferred from a missing receipt or process timeout."""
    transition_claim(project, request, claim, 'released_zero_attempt')


def settle_generated_title(project, request, facts, submission, load, observed, processing, now=None):
    """Settle this title claim only after its retained attempt verifies fully."""
    import self_paced_readback as readback
    result = readback.assess(request, facts, submission, load, observed, processing, now)
    from self_paced_url_lifecycle import phase_settled
    if not linkage.generated(request) or not (result['outcome'] == 'VERIFIED' or phase_settled(request, result)):
        raise ValueError('SPL-NO-REPLAY: generated attempt has not independently verified')
    key = fingerprint({k: request[k] for k in ('host', 'environment')} | {'title': request['inputs']['learningItemTitle']})
    path = Path(project) / 'state/manage-self-paced-learning/generated-titles' / (key + '.json')
    prior = read(path)
    if prior['request_fingerprint'] != fingerprint(request):
        raise ValueError('SPL-NO-REPLAY: title claim belongs to another attempt')
    retained = read(prior['checkpoint'])
    if retained.get('submission') != submission:
        raise ValueError('SPL-NO-REPLAY: completion differs from retained submission')
    monitoring.persist(path, {**prior, 'status': 'VERIFIED', 'receipt': submission['receipt'],
        'verification_fingerprint': fingerprint(result)}, project)
    return result


def settle_attempt(project, checkpoint_path, request, facts, submission, load, observed, processing, now=None, *, qualified_effects=None):
    """Settle an ordinary attempt only from the same independently verified receipt."""
    import self_paced_readback as readback
    path = Path(checkpoint_path).resolve(strict=True)
    path.relative_to(Path(project).resolve(strict=True) / 'state/manage-self-paced-learning/attempts')
    prior = read(path)
    result = readback.assess(request, facts, submission, load, observed, processing, now, qualified_effects=qualified_effects)
    from self_paced_url_lifecycle import phase_settled
    if (not (result['outcome'] == 'VERIFIED' or phase_settled(request, result)) or prior.get('request_fingerprint') != fingerprint(request)
            or prior.get('submission') != submission or prior.get('status') not in ('accepted', 'VERIFIED')):
        raise ValueError('SPL-NO-REPLAY: exact retained submission must independently verify')
    if linkage.generated(request):
        settle_generated_title(project, request, facts, submission, load, observed, processing, now)
    monitor = deepcopy(prior.get('monitor', {}))
    monitor.update(last_load=deepcopy(load), last_check=observed['checked_at'], status='verified',
                   dataset_outcome=load['status'], terminal_outcome=result['outcome'])
    monitoring.persist(path, {**prior, 'status': 'VERIFIED', 'verification_fingerprint': fingerprint(result),
                             'verification': result, 'monitor': monitor}, project)
    return result


def settle_rejected_import(project, checkpoint_path, request, raw, evidence, reads, now=None):
    """Reconcile a terminal header rejection; never approve or retry a write.

    This narrow case requires Core's complete diagnostics, no loaded objects or
    lines, no load phase start, and a fresh qualified empty title query. Preserve
    the failed receipt and history before allowing a separately approved import.
    """
    from self_paced_load_result import observe, validate_observation, integer
    import self_paced_generated_identity as discovery
    import self_paced_state as state
    instant = now or datetime.now(timezone.utc)
    root = Path(project).resolve(strict=True)
    path = Path(checkpoint_path).resolve(strict=True)
    path.relative_to(root / 'state/manage-self-paced-learning/attempts')
    prior = read(path)
    if prior.get('status') != 'accepted' or prior.get('request_fingerprint') != fingerprint(request):
        raise ValueError('SPL-NO-REPLAY: exact accepted attempt required for reconciliation')
    sub = prior['submission']
    load = observe(request, sub['receipt'], raw, instant.isoformat(),
                   reader_target={k: request[k] for k in ('host', 'environment', 'runbook_ref')})
    proof = validate_observation(request, sub['receipt'], load, sub['accepted_at'], instant)
    row = proof['data_set']
    errors = raw.get('dataSetErrors', [])
    if (not linkage.generated(request) or load['status'] != 'Failed'
            or proof.get('diagnostics_complete') is not True
            or raw.get('nonFsmErrorLogErrors')
            or row.get('ImportedStatus') != 'ERROR' or row.get('LoadedStatus') != 'NOT_READY'
            or row.get('TransferStatus') != 'ERROR'
            or any(integer(row.get(k)) != 0 for k in ('ObjectTotalCount', 'ObjectLoadedCount', 'LineLoadedCount'))
            or not any(e.get('GroupByExprVal') == 'HRC:::HRC_DLOAD_TX_INVALID_MD_ATTR'
                       and e.get('OriginatingProcess') == 'IMPORT' for e in errors)):
        raise ValueError('SPL-NO-REPLAY: terminal pre-load metadata rejection not established')
    state.require_reads(request, evidence, reads, instant)
    facts = evidence['foundations']
    baseline = discovery.baseline(request, evidence, reads, facts['generated_identity_registration'],
                                  facts['generated_identity_qualification'], instant)
    key = fingerprint({k: request[k] for k in ('host', 'environment')} | {'title': request['inputs']['learningItemTitle']})
    claim_path = root / 'state/manage-self-paced-learning/generated-titles' / (key + '.json')
    claim = read(claim_path)
    if claim.get('request_fingerprint') != fingerprint(request) or claim.get('checkpoint') != str(path):
        raise ValueError('SPL-NO-REPLAY: title claim belongs to another attempt')
    reconciliation = {'reason': 'terminal_import_header_rejection', 'load': load,
                      'empty_title_baseline_fingerprint': fingerprint(baseline),
                      'checked_at': instant.isoformat(), 'automaticRetry': False}
    # A crash between these writes leaves at least one barrier in place.
    monitoring.persist(path, {**prior, 'status': 'FAILED_NO_CREATION', 'reconciliation': reconciliation}, root)
    monitoring.persist(claim_path, {**claim, 'status': 'FAILED_NO_CREATION', 'reconciliation': reconciliation}, root)
    return reconciliation


def reconcile_date_rejection(project, checkpoint_path, request, raw, authority, reads, now=None):
    """Reconcile one explicit server date rejection; never approve or retry it."""
    from self_paced_load_result import observe, validate_observation, integer
    from self_paced_state import require_reads, snapshot, baseline_digest
    instant = now or datetime.now(timezone.utc)
    root = Path(project).resolve(strict=True)
    path = Path(checkpoint_path).resolve(strict=True)
    path.relative_to(root / 'state/manage-self-paced-learning/attempts')
    prior = read(path)
    sub = prior.get('submission', {})
    if (request.get('operation') != 'deactivate' or prior.get('status') != 'accepted'
            or prior.get('request_fingerprint') != fingerprint(request)
            or session.validate_record(request, sub) != sub.get('receipt')):
        raise ValueError('SPL-NO-REPLAY: original accepted deactivation required')
    load = observe(request, sub['receipt'], raw, instant.isoformat(),
        reader_target={k:request[k] for k in ('host','environment','runbook_ref')}, submission=sub)
    proof = validate_observation(request, sub['receipt'], load, sub['accepted_at'], instant)
    row = proof['data_set']
    rejected = []
    for log in raw.get('nonFsmErrorLogs', []):
        for error in log.get('dataSetAllObjects', []):
            if error.get('UIUserKey') != request['object_key']:
                continue
            for key in ('Message', 'MessageText'):
                message = error.get(key)
                if not isinstance(message, str) or len(message) > 16384:
                    continue
                try:
                    body, _ = json.JSONDecoder().raw_decode(message.partition('Message details:')[2].lstrip())
                    if (str(body.get('status')) == '400' and body.get('o:errorDetails') ==
                            [{'title':'learningItemInactiveDate cannot be set to past date'}]):
                        rejected.append(error['UIUserKey']); break
                except (ValueError, TypeError):
                    continue
    if (load['status'] != 'Failed' or proof.get('diagnostics_complete') is not True or proof.get('missing_fields')
            or tuple(integer(load[k]) for k in ('total','loaded','failed')) != (1,0,1)
            or tuple(row.get(k) for k in ('TransferStatus','ImportedStatus','LoadedStatus')) != ('SUCCESS','SUCCESS','ERROR')
            or tuple(integer(row[k]) for k in ('FileLineTotalCount','FileLineImportSuccessCount','LineErrorCount')) != (1,1,1)
            or any(integer(row[k]) for k in ('LineLoadedCount','LineUnprocessedCount','LineHeldCount','UnprocessedCount','SkippedCount'))
            or rejected != [request['object_key']]):
        raise ValueError('SPL-NO-REPLAY: exact terminal past-date rejection not established')
    require_reads(request, authority, reads, instant)
    observed = snapshot(reads, request['object_key'], request['object_id'], preserve_content=True)
    baseline = baseline_digest(observed)
    if baseline != sub['baseline_fingerprint']:
        raise ValueError('SPL-NO-REPLAY: original item/content baseline changed; reconcile partial effects')
    reconciliation = {'source':'self_paced_session_runner.reconcile_date_rejection',
        'checked_at':instant.isoformat(), 'load':load, 'baseline_fingerprint':baseline,
        'receipt':sub['receipt'], 'automaticRetry':False}
    checkpoint(path, {**prior, 'status':'FAILED_NO_CHANGE', 'reconciliation':reconciliation})
    return reconciliation


def checkpoint(path, value, *, create=False):
    path = Path(path)
    if path.is_symlink():
        raise ValueError('SPL-NO-REPLAY: unsafe checkpoint path')
    fd, temporary = tempfile.mkstemp(prefix='.checkpoint-', dir=path.parent)
    try:
        with os.fdopen(fd, 'w') as out:
            json.dump(value, out, indent=2)
            out.write('\n')
            out.flush()
            os.fsync(out.fileno())
        if create:
            os.link(temporary, path)  # atomic, never overwrites another host's claim
        else:
            os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def terminal_diagnostic(event):
    """Retain public partial identifiers as clues, never as accepted receipts."""
    uploads = event.get('confirmedUploads', [])
    if not isinstance(uploads, list):
        uploads = []
    content = sorted({x['contentId'] for x in uploads if isinstance(x, dict)
                      and re.fullmatch(r'UCMFA[0-9]+', str(x.get('contentId', '')))})
    report = event.get('markdown', '')
    pairs = re.findall(r'^\| Content ID \(Request ID\) \| (UCMFA[0-9]+) \(([1-9][0-9]*)\) \|$',
                       report[:32768] if isinstance(report, str) else '', re.M)
    return {'core_state': event.get('state') if event.get('state') in ('failure','cancelled','expired') else 'unknown',
            'submission_started': event.get('submissionStarted') is True,
            'confirmed_upload_content_ids': content,
            'reported_request_identifiers': [{'ContentId': c, 'RequestId': r} for c, r in pairs],
            'receipt_acceptance': 'unresolved', 'automaticRetry': False}


def complete_single(project, checkpoint_path, request_path, evidence_path, *, dry_run=False, owner=None, emit=None):
    """Use the same completion engine for a retained single-item receipt."""
    from self_paced_completion import run, summary
    from self_paced_evidence import EvidenceStore
    project=Path(project).resolve(strict=True)
    paths=[Path(p).resolve(strict=True) for p in (checkpoint_path,request_path,evidence_path)]
    for p in paths: p.relative_to(project)
    saved=read(paths[0]); request=read(paths[1]); evidence=EvidenceStore(project).load(paths[2])
    if saved.get('status') not in ('accepted','VERIFIED') or saved.get('request_fingerprint')!=fingerprint(request):
        raise ValueError('SPL-COMPLETION-BINDING: exact accepted single-item attempt required')
    sub=saved['submission']
    accepted={'receipt':sub['receipt'],'submissions':[sub],
              'ess_followup_authorization':sub.get('ess_followup_authorization')}
    members=[{'request':request,'evidence':evidence}]
    if owner is None and not dry_run:
        from self_paced_completion_owner import Owner
        owner=Owner(project,paths[0],{'accepted':accepted,'item_checkpoints':[str(paths[0])]},emit=emit)
    def save(progress):
        # Settlement can update the same attempt. Preserve its latest contents.
        latest=read(paths[0]); latest['completion']=deepcopy(progress); checkpoint(paths[0],latest)
    result=run(members,accepted,owner,save,prior=saved.get('completion'),project_id=project.name,dry_run=dry_run)
    if not dry_run and hasattr(owner, 'publish_report'):
        result['customer_report'] = owner.publish_report(result)
        save(result)
    (emit or (lambda value:print(json.dumps(value),flush=True)))(summary(result))
    return 0 if result['status'] in ('completed','planned','processing_deferred') else 2


def _main(argv=None):
    if '--batch-manifest' in (sys.argv[1:] if argv is None else argv):
        from self_paced_batch_runner import main as batch_main
        return batch_main(argv)
    if '--complete' in (sys.argv[1:] if argv is None else argv):
        parser=argparse.ArgumentParser(description='Complete a single accepted SPL receipt without recreating it')
        parser.add_argument('--complete',action='store_true')
        for name in ('project','checkpoint','request','evidence'):
            parser.add_argument('--'+name,required=True,type=Path)
        parser.add_argument('--dry-run',action='store_true')
        args=parser.parse_args(argv)
        from self_paced_monitor import exclusive_checkpoint
        with exclusive_checkpoint(args.checkpoint):
            return complete_single(args.project,args.checkpoint,args.request,args.evidence,dry_run=args.dry_run)
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('request', 'evidence', 'source', 'task-context', 'checkpoint'):
        parser.add_argument('--' + name, required=True)
    parser.add_argument('--mode', choices=('ordinary', 'fixed'), default='ordinary')
    for name in ('manifest', 'results', 'freeze', 'project-rows', 'proposal'):
        parser.add_argument('--' + name)
    parser.add_argument('--sequence', required=True, type=int)
    args = parser.parse_args(argv)
    if args.mode == 'fixed' and not all((args.manifest, args.results, args.freeze, args.project_rows)):
        parser.error('fixed mode requires manifest, results, freeze and project-rows')
    request = read(args.request)
    # Only project evidence paths may be written by this adapter.
    output = Path(args.checkpoint).resolve()
    output.relative_to(REPO / 'project')
    output.parent.mkdir(parents=True, exist_ok=True)
    task_path = Path(args.task_context).resolve(strict=True)
    project = REPO / 'project' / task_path.relative_to(REPO / 'project').parts[0]
    args.project = project
    output.relative_to(project)
    if args.mode == 'ordinary':
        expected_directory = project / 'state/manage-self-paced-learning/attempts'
        if output.parent != expected_directory:
            parser.error('ordinary checkpoints belong under project/state/manage-self-paced-learning/attempts')
    evidence = read(args.evidence, project)
    _, _, task, _ = handoff.selected(project, task_path, request)
    if task['sequence'] != args.sequence:
        raise ValueError('SPL-SESSION: exact selected Run Book task sequence required')
    handoff.configured_target(project, request)
    pre_submit(args, request)
    size_check = preflight_source(args.source)
    lock_path = project / 'state/manage-self-paced-learning/session.lock'
    lock_path.parent.mkdir(parents=True, exist_ok=True)
    lock_stream = lock_path.open('a')
    command = [sys.executable, '-B', str(REPO / 'pillars/hcm/learning-management/learning-management-common/scripts/learning_data_loader.py'),
               '--interactive-session', args.source, '--task-context', args.task_context,
               '--task-name', 'Manage Self-Paced Learning', '--sequence', str(args.sequence)]
    # Core independently verifies this ID against the selected project. Do not
    # rely on the repository-global loader config, which may be blank or belong
    # to another project. This temporary file contains only the nonsecret ID.
    run_config = ExitStack()
    try:
        acquire_lock(lock_stream)
        pre_submit(args, request)  # recheck while holding the project submission lock
        command.extend(['--run-config', run_config.enter_context(run_configuration(request['runbook_ref']))])
        core = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
    except BaseException:
        run_config.close()
        lock_stream.close()
        raise
    adapter, attempt, claim = None, None, None
    def event():
        return read_core_event(core.stdout)
    def send(value):
        core.stdin.write(json.dumps(value) + '\n')
        core.stdin.flush()
        return event()
    def emit(value):
        print(json.dumps(value), flush=True)
    try:
        first = event()
        adapter = session.LiveSession(core, request, evidence, first, project_id=project.name)
        emit(first)  # Task Hook evaluation consumes this event, never source rereads.
        for line in sys.stdin:
            incoming = json.loads(line)
            operation = incoming.get('command')
            if operation == 'rules':
                if set(incoming) != {'command', 'ruleResults'}:
                    raise ValueError('SPL-SESSION: exact Core rules command required')
                answer = send(incoming)
                adapter.rules_accepted(core, answer)
                emit(answer)
            elif operation == 'preview':
                answer = send({'command': 'preview'})
                displayed = adapter.preview(core, answer)
                emit({**answer, 'markdown': displayed})
            elif operation == 'approve':
                # Preview ID belongs only to this adapter's retained Core event.
                # The trusted host must first have explicit user authorization.
                if (not {'command', 'user_authorized'} <= set(incoming)
                        or set(incoming) - {'command', 'user_authorized', 'include_followups'}):
                    raise ValueError('SPL-SESSION: current host authorization required')
                if incoming['user_authorized'] is not True:
                    raise ValueError('SPL-SESSION: explicit current approval required')
                adapter.require_current_approval()
                prior_outcome = pre_submit(args, request)
                if preflight_source(args.source) != size_check:
                    raise ValueError('SPL-SOURCE-DRIFT: prepared source changed since capture')
                handoff.configured_target(project, request)
                handoff.recheck_registration(project, request, evidence['foundations'])
                # Reserve before the final title read, so overlapping hosts cannot
                # both pass an empty baseline for the same project title.
                claim = claim_generated_title(project, request, output)
                attempt = {'row_id': request['row_id'], 'status': 'reserved', 'submission_attempts': 0,
                           'submission_possible': False, 'request_fingerprint': fingerprint(request), 'automaticRetry': False,
                           'item_scope': linkage.item_scope(request)}
                checkpoint(output, attempt, create=True)
                # Existing-item operations also refresh their exact baseline
                # through the task reader before Core receives approval.
                needs_reads = linkage.generated(request) or request.get('operation') in ('update', 'activate', 'deactivate')
                reads = handoff.FoundationReads(project, 'manage-self-paced-learning') if needs_reads else None
                approval = adapter.approval_command(core, user_authorized=incoming['user_authorized'], reads=reads,
                    include_followups=incoming.get('include_followups', True))
                attempt.update(status='submission_uncertain', submission_attempts=1, submission_possible=True,
                               started_at=datetime.now(timezone.utc).isoformat())
                if linkage.generated(request):
                    attempt.update(generated_title=request['inputs']['learningItemTitle'],
                                   recovery_method='guarded_discovery')
                if prior_outcome is not None:
                    attempt['prior_outcome'] = prior_outcome
                checkpoint(output, attempt)  # durable before the first possible write
                transition_claim(project, request, claim, 'submission_started')
                answer = send(approval)
                if answer.get('state') != 'success':
                    attempt['diagnostic'] = terminal_diagnostic(answer)
                    checkpoint(output, attempt)
                submission = adapter.accept(core, answer)
                attempt.update(status='accepted', submission=submission,
                               monitor=monitoring.start(request, submission['receipt'], submission['accepted_at'], submission=submission))
                checkpoint(output, attempt)
                transition_claim(project, request, claim, 'accepted')
                emit({'state': 'accepted', 'receipt': submission['receipt'], 'checkpoint': str(output),
                      'markdown': answer['markdown']})
                return 0
            elif operation == 'cancel':
                emit(send({'command': 'cancel'}))
                return 0
            else:
                raise ValueError('SPL-SESSION: unsupported host command')
        return 2  # stdin loss cancels pending validation, never restarts it
    except (ValueError, KeyError, TypeError, OSError) as error:
        possible = bool(attempt and attempt.get('submission_possible'))
        detail = diagnostic(error, adapter.stage if adapter else 'session_capture', submission_possible=possible)
        if attempt is not None:
            attempt['diagnostic'] = detail
            if not possible:
                attempt['status'] = 'approval_not_sent'
            checkpoint(output, attempt)
            if not possible and claim:
                transition_claim(project, request, claim, 'approval_not_sent')
                release_zero_attempt(project, request, claim)
                attempt['status'] = 'released_zero_attempt'
                checkpoint(output, attempt)
            elif not possible:
                attempt['status'] = 'released_zero_attempt'
                checkpoint(output, attempt)
        monitoring.persist(output.parent / 'diagnostic.json', detail, project)
        emit({'state': 'submission_uncertain' if possible else 'blocked', **detail})
        return 2
    finally:
        if adapter is not None:
            adapter.close(core)
        if core.stdin:
            core.stdin.close()
        try:
            core.wait(timeout=5)
        except subprocess.TimeoutExpired:
            core.terminate()
        if core.stdout:
            core.stdout.close()
        release_lock(lock_stream)
        lock_stream.close()
        run_config.close()


def main(argv=None):
    """Keep startup failures classified, including those before Core exists."""
    try:
        return _main(argv)
    except (ValueError, KeyError, TypeError, OSError) as error:
        detail = diagnostic(error, 'session_preflight')
        # Persist only to a validated project path; never overwrite an attempt.
        parser = argparse.ArgumentParser(add_help=False)
        parser.add_argument('--checkpoint')
        args, _ = parser.parse_known_args(argv)
        try:
            output = Path(args.checkpoint).resolve()
            relative = output.relative_to(REPO / 'project')
            project = REPO / 'project' / relative.parts[0]
            if output.is_file() and read(output).get('submission_possible') is True:
                detail = diagnostic(error, 'session_preflight', submission_possible=True)
            monitoring.persist(output.parent / 'diagnostic.json', detail, project)
        except (ValueError, TypeError, OSError, IndexError):
            pass  # An unsafe or unavailable destination is never a fallback path.
        print(json.dumps({'state':'blocked', **detail}), flush=True)
        return 2


if __name__ == '__main__':
    with retained_terminal(sys.stdin):
        raise SystemExit(main())
