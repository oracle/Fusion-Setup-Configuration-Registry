"""One immutable multi-item SPL load; Core owns approval, serialization and writes.

Business checks and recovery remain per item. No transport lives in this module.
"""
from copy import deepcopy
from datetime import datetime, timezone

from catalog_access import binding, fingerprint, validate_envelope
from course_parent_readback import timestamp
import self_paced_create_linkage as linkage
import self_paced_content_contract as content
import self_paced_state as state
import self_paced_load_session as session
import self_paced_post_import as post

SOURCE = 'self_paced_batch.LiveBatchSession.accept'


def update_member(request):
    if request.get('operation') not in ('update', 'activate') or linkage.selected(request):
        raise ValueError('SPL-BATCH: existing-item updates or activations must use exact number/ID, without create keys')
    payload = state.proposed(request, verify_content=False)
    return {'row_id': request['row_id'], 'request_fingerprint': fingerprint(request),
            'number': payload['learningItemNumber'], 'object_id': state.item_id(request.get('object_id')),
            'binary': False, 'expected_lines': 1, 'operation': request['operation']}


def context(members, *, verify_content=True):
    """Keep the complete membership, unique parent/content keys and one target."""
    if not isinstance(members, list) or not members:
        raise ValueError('SPL-BATCH: nonempty item list required')
    operations = {m['request'].get('operation') for m in members}
    if len(operations) == 1 and operations <= {'update', 'activate'}:
        rows = [update_member(m['request']) for m in members]
        target = {k: members[0]['request'][k] for k in ('host', 'environment', 'principal', 'runbook_ref', 'task')}
        if any({k: m['request'][k] for k in target} != target for m in members):
            raise ValueError('SPL-BATCH: one target, principal, task and Run Book required')
        for key in ('row_id', 'number', 'object_id', 'request_fingerprint'):
            if len({r[key] for r in rows}) != len(rows):
                raise ValueError('SPL-BATCH: duplicate existing-item ' + key)
        result = {'source': SOURCE, 'version': 2, 'target': target, 'members': rows,
                  'item_count': len(rows), 'expected_lines': len(rows)}
        return {**result, 'fingerprint': fingerprint(result)}
    if operations != {'create'}:
        raise ValueError('SPL-BATCH: use a homogeneous create, update or activation batch')
    target, seen, rows = None, {k: set() for k in ('row', 'key', 'title', 'number', 'content_key')}, []
    for member in members:
        request = member['request']
        if request.get('operation') != 'create' or not linkage.selected(request):
            raise ValueError('SPL-BATCH: initialize each new item and its import key before preparation')
        current = {k: request[k] for k in ('host', 'environment', 'principal', 'runbook_ref', 'task')}
        if target is not None and current != target:
            raise ValueError('SPL-BATCH: one target, principal, task and Run Book required')
        target = current
        inputs = request['inputs']
        values = {'row': request['row_id'], 'key': inputs[linkage.KEY],
                  'title': inputs['learningItemTitle'], 'number': inputs.get('learningItemNumber'),
                  'content_key': ((content.intent(request).get('import_key') if verify_content else
                      member['evidence']['foundations']['child_eligibility']['selected']['import_key'])
                      if content.binary_applies(request) else None)}
        for name, value in values.items():
            if value is not None:
                if value in seen[name]:
                    raise ValueError('SPL-BATCH: duplicate ' + name + '; resolve before a combined preview')
                seen[name].add(value)
        binary = content.binary_applies(request)
        rows.append({'row_id': request['row_id'], 'request_fingerprint': fingerprint(request),
                     'import_key': inputs[linkage.KEY], 'binary': binary,
                     'format': inputs['content_format_intent'], 'expected_lines': 3 if binary else 2})
    result = {'source': SOURCE, 'version': 1, 'target': target, 'members': rows,
              'item_count': len(rows), 'expected_lines': sum(r['expected_lines'] for r in rows)}
    return {**result, 'fingerprint': fingerprint(result)}


def validate_member(request, submission):
    """Validate aggregate counts and membership without changing the raw receipt."""
    batch = submission.get('batch_context')
    if batch is None:
        return None
    if not isinstance(batch, dict):
        raise ValueError('SPL-BATCH: invalid retained membership')
    unsigned = {k: v for k, v in batch.items() if k != 'fingerprint'}
    rows = batch.get('members')
    if (batch.get('source') != SOURCE or batch.get('version') not in (1, 2)
            or fingerprint(unsigned) != batch.get('fingerprint')
            or batch.get('target') != {k: request[k] for k in ('host','environment','principal','runbook_ref','task')}
            or not isinstance(rows, list) or not rows or batch.get('item_count') != len(rows)):
        raise ValueError('SPL-BATCH: retained batch, target or membership changed')
    if batch['version'] == 2:
        for key in ('row_id', 'number', 'object_id', 'request_fingerprint'):
            if len({r[key] for r in rows}) != len(rows):
                raise ValueError('SPL-BATCH: duplicate retained update member')
        if (any(set(r) != set(update_member(request)) or r['operation'] != request['operation']
                or r['binary'] is not False or r['expected_lines'] != 1 for r in rows)
                or batch['expected_lines'] != len(rows)
                or [r for r in rows if r['row_id'] == request['row_id']] != [update_member(request)]):
            raise ValueError('SPL-BATCH: retained update membership/counts changed')
        return batch
    for key in ('row_id', 'request_fingerprint', 'import_key'):
        if len({r[key] for r in rows}) != len(rows):
            raise ValueError('SPL-BATCH: duplicate retained member')
    if (any(type(r['binary']) is not bool or r['expected_lines'] != (3 if r['binary'] else 2) for r in rows)
            or batch.get('expected_lines') != sum(r['expected_lines'] for r in rows)):
        raise ValueError('SPL-BATCH: retained aggregate counts changed')
    selected = [r for r in rows if r['row_id'] == request['row_id']]
    expected = {'row_id': request['row_id'], 'request_fingerprint': fingerprint(request),
                'import_key': request['inputs'][linkage.KEY], 'binary': content.binary_applies(request),
                'format': request['inputs']['content_format_intent'],
                'expected_lines': 3 if content.binary_applies(request) else 2}
    if selected != [expected]:
        raise ValueError('SPL-BATCH: item does not belong to this retained submission')
    return batch


def layout(members, now=None):
    """Check every item's own registration; share only identical deployed metadata."""
    context(members)
    rows, common, registration, classes = [], None, None, set()
    for member in members:
        request = member['request']; facts = member.get('foundations', member.get('evidence', {}).get('foundations', {}))
        create = request['operation'] == 'create'
        from self_paced_url_lifecycle import require as require_url_lifecycle
        require_url_lifecycle(request, facts, now)
        decision = content.assess(request, facts.get('child_eligibility'), now) if create else None
        if (create and decision['status'] != 'satisfied'
                or state.assess(request, facts.get('self_paced_snapshot'), now)['status'] != 'satisfied'):
            raise ValueError('SPL-BATCH: every item needs current parent and content readiness')
        contract = facts['self_paced_snapshot']['loaderContract']['registration_contract']
        if create and facts['child_eligibility']['registration_contract'] != contract:
            raise ValueError('SPL-BATCH: parent and content registration differ')
        metadata = {k: contract[k] for k in ('businessObjectId', 'templateId', 'serialized_sections')}
        metadata['semantic_fingerprint'] = contract.get('qualification', {}).get('fingerprint', contract['fingerprint'])
        if common is not None and metadata != common:
            raise ValueError('SPL-BATCH: all items must use the same deployed registration and template')
        common, registration = metadata, contract
        rows.append((state.ROOT, linkage.parent_row(request, state.proposed(request))))
        if not create:
            continue
        if content.binary_applies(request):
            import self_paced_binary_contract as binary
            child, attachment = binary.child_rows(decision)
            rows.extend((('content', child), ('contentBinaries', attachment)))
            classes.add(decision['ess_content_type'])
        else:
            rows.append(('content', linkage.content_row(request, decision)))
    return rows, registration, classes


def build(members, now=None):
    """One private DAT with all root/content/binary rows; no approval or upload."""
    import hashlib
    from self_paced_binary_batch import _encoded
    rows, registration, classes = layout(members, now)
    # Union headers retain template order; blank cells are omitted values, not clears.
    data = _encoded(rows, {n: e['headers'] for n,e in registration['serialized_sections'].items()})
    parsed = content.artifact_rows(data)
    if len(parsed) != len(rows) or any(a != 'MERGE' for a, _, _ in parsed):
        raise ValueError('SPL-BATCH: DAT round trip failed')
    meta = context(members)
    return {'data': data, 'sha256': hashlib.sha256(data).hexdigest(),
            'itemCount': len(members), 'processingClasses': sorted(classes),
            'binding': tuple(meta['target'][k] for k in ('environment','host','runbook_ref','principal')),
            'itemNumbers': [m['request']['inputs'].get('learningItemNumber') for m in members]}


def projected_events(members, event, now=None):
    """Validate the entire capture, then project exact immutable rows to each owner.

    A child cannot borrow another member's key. Only empty union-column cells
    are omitted; explicit nulls and unsupported fields remain visible to checks.
    """
    rows, registration, _ = layout(members, now)
    actual = session._captured_rows(event, registration['serialized_sections'])
    normalize = lambda row: {k:str(v) for k,v in row.items() if v != ''}
    actual = [(name, normalize(row)) for name,row in actual]
    expected = [(name, normalize(row)) for name in registration['serialized_sections']
                for section,row in rows if section == name]
    if actual != expected:
        raise ValueError('SPL-BATCH: captured rows differ from the complete approved item list')
    events = []
    for member in members:
        request = member['request']; facts = member['evidence']['foundations']
        import self_paced_write_handoff as handoff
        own = handoff.source_rows(request, facts, now)
        contract = facts['self_paced_snapshot']['loaderContract']['registration_contract']
        sparse = (not linkage.generated(request) or contract.get('qualification', {}).get('source') == 'self_paced_registration_audit.observe_deployed')
        sections = []
        for name, definition in contract['serialized_sections'].items():
            row = own.get(name)
            headers = [h for h in definition['headers'] if not sparse or row is None or h in row]
            sections.append({'discriminator': name, 'headers': headers,
                             'rows': [[str(row.get(h,'')) for h in headers]] if row is not None else []})
        projected = {k:deepcopy(event[k]) for k in ('state','sourceContentIsUntrusted','taskValidation')}
        projected.update(records=[{'source':'captured:batch-member', 'sections':sections}], nativeSources=[])
        if session.validate_captured(request, member['evidence'], projected, now)['status'] != 'inputs_validated':
            raise ValueError('SPL-BATCH: per-item captured-input readiness failed')
        events.append(projected)
    return events


def followup_preview(members, capture, project_id):
    """Deduplicate media classes and indexing within the one batch approval."""
    formats = [m['request']['inputs']['content_format_intent'] for m in members if content.binary_applies(m['request'])]
    eligible = any(post.index_eligible(m['request'], m['evidence']['foundations']['self_paced_snapshot']) for m in members)
    if not formats and not eligible:
        return None
    plan = post.processing_jobs(formats) if formats else {'processingClasses': []}
    jobs=[]; predecessors=[]
    for typ in plan['processingClasses']:
        name='media_' + ('video' if typ == 'ORA_VIDEO_CONTENT_TYPE' else 'other')
        jobs.append({'id':name, 'purpose':'Process Learning Catalog Items',
            'scope':'Global eligible pending ORA_BULK ' + typ,
            'trigger':'Every affected uploaded member verified, including qualified terminal reconciliation',
            'after':[], 'payload':post.process_payload(typ)})
        predecessors.append(name)
    jobs.append({'id':'oscs','purpose':'OSCS Learning item ingest','scope':'Global fa-hcm-learningitem index',
        'trigger':'Media predecessors completed and all affected items independently verified',
        'after':predecessors, 'payload':post.ingest_payload()})
    batch=context(members)
    owner_context={'skill_id':'hcm.learning-management.learning-catalog.manage-self-paced-learning',
        'task_name':'Manage Self-Paced Learning','task_code':'CUSTOM_SELF_PACED_LEARNING',
        'project_id':project_id,'operation_ref':'batch-' + batch['fingerprint'][:24],
        'setup_fingerprint':capture, **{k:batch['target'][k] for k in ('host','environment','principal','runbook_ref')}}
    return post.followup_owner().prepare(owner_context,jobs)


class LiveBatchSession:
    """One retained Core process, one preview, one affirmative, one receipt."""
    def __init__(self, handle, members, event, *, now=None, project_id=None):
        now=now or datetime.now(timezone.utc)
        events=projected_events(members,event,now)
        self.members=deepcopy(members); self.batch=context(members); self.handle=handle
        self.children=[session.LiveSession(handle,m['request'],m['evidence'],e,now=now,project_id=project_id)
                       for m,e in zip(members,events)]
        self.capture=fingerprint(event)
        for child in self.children:
            child.capture_fingerprint=self.capture
            child.followup_preview=None  # Only the deduplicated batch plan is approved.
        self.followups=followup_preview(members,self.capture,project_id)
        self.followup_approval=None; self.stage='validated'; self.preview_id=None

    def __getstate__(self):
        raise TypeError('SPL-BATCH: live approvals and captures must not be persisted')

    def rules_accepted(self, handle, event):
        for child in self.children: child.rules_accepted(handle,event)
        self.stage='rules_accepted'

    def preview(self, handle, event):
        # Core's unchanged validation Markdown is appended exactly once.
        for child in self.children: child.preview(handle,event)
        self.preview_id=event['previewId']; self.stage='awaiting_approval'
        from self_paced_workflow import business_summary
        summary='Self-paced learning batch: ' + str(len(self.members)) + ' items; one Data Loader submission.\n\n'
        summary+='\n\n'.join(business_summary(m['request'], m['evidence']['foundations']['self_paced_snapshot']) for m in self.members)
        earliest = min(self.children, key=lambda child: timestamp(child.evidence['expires_at']))
        summary += '\n\n' + earliest.approval_window()
        if self.followups: summary+='\n\n'+post.followup_owner().preview_markdown(self.followups)
        return summary+'\n\n'+event['markdown']

    def approval_command(self, handle, *, user_authorized=False, reads=None, now=None, include_followups=True):
        if handle != self.handle or self.stage != 'awaiting_approval' or user_authorized is not True:
            raise ValueError('SPL-BATCH: one current explicit batch approval required')
        self.require_current_approval(now)
        for child in self.children:
            child.approval_command(handle,user_authorized=True,reads=reads,now=now)
        # Earlier baselines cannot age while later members are checked.
        instant=now or datetime.now(timezone.utc)
        for child in self.children:
            child.require_current_approval(instant)
            if linkage.generated(child.request) and (instant-timestamp(child.pre_submit_discovery['checked_at'])).total_seconds()>60:
                raise ValueError('SPL-BATCH: generated title baselines expired; refresh before any write')
            if child.request.get('operation') in ('update', 'activate') and (instant-timestamp(child.pre_submit_existing['checked_at'])).total_seconds()>60:
                raise ValueError('SPL-BATCH: existing-item baselines expired; refresh before any write')
        self.followup_approval=(post.followup_owner().approve(self.followups,user_authorized=True,
            include_followups=include_followups) if self.followups else None)
        self.stage='submission_uncertain'
        return {'command':'approve','previewId':self.preview_id}

    def require_current_approval(self, now=None):
        for child in self.children:
            child.require_current_approval(now)

    def accept(self, handle, event, *, now=None):
        if handle != self.handle or self.stage != 'submission_uncertain':
            raise ValueError('SPL-BATCH: invalid retained submission state')
        receipt=session.receipt_from_report(event); records=[]
        for child in self.children:
            record=child.accept(handle,event,now=now); record['batch_context']=deepcopy(self.batch)
            session.validate_record(child.request,record); records.append(record)
        authorization=(post.followup_owner().bind(self.followup_approval,receipt,self.followups['plan']['context'])
                       if self.followup_approval is not None else None)
        self.stage='accepted'; self.preview_id=None
        return {'source':SOURCE,'batch_context':deepcopy(self.batch),'receipt':receipt,
                'submissions':records,'ess_followup_authorization':authorization}

    def close(self, handle):
        for child in self.children: child.close(handle)
        self.stage='closed'; self.preview_id=None; self.followup_approval=None


def followup_handoff(members, accepted, project_id, job_id, prerequisites, *, uploads=None, verifications=None, **progress):
    """Consume the one retained batch ESS consent after row-specific checks.

    The caller still performs Core duplicate-job checks and submits/journals once.
    """
    if accepted.get('batch_context') != context(members) or len(accepted.get('submissions',[])) != len(members):
        raise ValueError('SPL-BATCH: accepted membership differs')
    for member,record in zip(members,accepted['submissions']):
        if session.validate_record(member['request'],record) != accepted['receipt']:
            raise ValueError('SPL-BATCH: follow-up receipt differs')
    capture=accepted['submissions'][0]['captured_artifact_fingerprint']
    if any(record['captured_artifact_fingerprint'] != capture for record in accepted['submissions']):
        raise ValueError('SPL-BATCH: aggregate capture differs')
    preview=followup_preview(members,capture,project_id)
    if preview is None: return {'status':'not_applicable'}
    job=next((j for j in preview['plan']['jobs'] if j['id']==job_id),None)
    if job is None: raise ValueError('SPL-BATCH: job was not disclosed in the batch preview')
    if job_id=='oscs':
        summary=summarize(members,accepted,verifications or {})
        if summary['verified_count'] != len(members):
            raise ValueError('SPL-BATCH: every affected item must verify before indexing')
    else:
        typ=job['payload']['requestParameters'][1]['value']
        import self_paced_readback as readback
        import self_paced_binary_readback as binary_readback
        import self_paced_load_result as load_result
        from self_paced_binary_contract import FORMATS
        for member,record in zip(members,accepted['submissions']):
            request=member['request']
            if not content.binary_applies(request) or FORMATS[request['inputs']['content_format_intent']][4]!=typ:
                continue
            row=(uploads or {}).get(request['row_id'],{})
            load,observed=row.get('load'),row.get('observed')
            if not isinstance(load,dict) or not isinstance(observed,dict):
                raise ValueError('SPL-BATCH: verify every affected upload before media processing')
            facts=member['evidence']['foundations']; receipt=readback.validate_submission(request,facts,record)
            if not load_result.completed(request,receipt,load,record['accepted_at'],submission=record):
                readback.verify_warning_upload(request,facts,record,load,observed)
            else:
                if (observed.get('source')!=readback.SOURCE or observed.get('binding')!=binding(request)
                        or observed.get('submission_fingerprint')!=fingerprint(record)
                        or observed.get('load_fingerprint')!=fingerprint(load) or observed.get('errors')!=[]
                        or not 0 <= (datetime.now(timezone.utc)-timestamp(observed['checked_at'])).total_seconds() <= 900
                        or timestamp(observed['checked_at']) < timestamp(load['observedAt'])):
                    raise ValueError('SPL-BATCH: fresh receipt-bound upload readback required')
                binary_readback.verify_attachment(observed,facts['child_eligibility']['selected'],
                    observed.get('binary_identity',{}),allow_pending_zip=True,
                    qualified_draft=binary_readback.qualified_draft_upload(request,facts,record['validated_at']))
    authorization=accepted.get('ess_followup_authorization')
    if authorization is None: return {'status':'approval_required','preview':preview}
    return post.followup_owner().handoff(authorization,preview['plan']['context'],accepted['receipt'],
        preview['plan']['jobs'],job_id,prerequisites,**progress)


def summarize(members, accepted, verifications):
    """Retain partial successes and unresolved rows; this is never replay authority."""
    if accepted.get('batch_context') != context(members):
        raise ValueError('SPL-BATCH: summary membership differs')
    expected={m['request']['row_id'] for m in members}
    if set(verifications)-expected: raise ValueError('SPL-BATCH: unknown row verification')
    results=[]
    for member in members:
        request=member['request']; report=verifications.get(request['row_id'])
        if report is None:
            results.append({'row_id':request['row_id'],'outcome':'UNVERIFIED'}); continue
        if (report.get('binding')!=binding(request)
                or report.get('receipt_fingerprint')!=fingerprint(accepted['receipt'])):
            raise ValueError('SPL-BATCH: verification belongs to another item or receipt')
        results.append({'row_id':request['row_id'],'outcome':report['outcome'],
                        'errors':deepcopy(report.get('errors',[]))})
    count=sum(r['outcome']=='VERIFIED' for r in results)
    return {'status':'VERIFIED' if count==len(members) else 'PARTIAL' if count else 'ISSUES',
            'receipt':deepcopy(accepted['receipt']),'verified_count':count,'item_count':len(members),
            'rows':results,'errors':[r for r in results if r['outcome']!='VERIFIED'],
            'automaticRetry':False,'next_action':None if count==len(members) else
            'Reconcile unresolved rows against the same receipt; never replay the whole batch'}
