"""Multiple Course creates, updates or activations in one retained Core session.

No transport, approval files, source rereads or create retries live here.
"""
from copy import deepcopy
from pathlib import Path
import json

from catalog_access import binding, fingerprint
import course_capture as capture
import course_load_session as session
import course_submission as submission
import course_write_preflight as write
import course_run_state as state
import course_post_import as post

SOURCE = 'course_create_batch.LiveBatchSession.accept'


def context(members):
    if not isinstance(members, list) or not 1 <= len(members) <= 100:
        raise ValueError('CRS-BATCH: select 1..100 Course requests')
    target = None
    family = None
    seen = {k: set() for k in ('row', 'title', 'number', 'object_id', 'import_key', 'activity')}
    rows = []
    for member in members:
        request = member['request']
        selected = submission.mode(request)
        current_family = 'create' if selected in ('create', 'combined') else selected
        if (current_family not in ('create', 'update', 'activate')
                or request.get('operation') != current_family
                or family is not None and family != current_family):
            raise ValueError('CRS-BATCH: select creates, field updates or activations as separate batches')
        family = current_family
        current = {k: request[k] for k in ('host', 'environment', 'principal', 'runbook_ref', 'task')}
        if target is not None and target != current:
            raise ValueError('CRS-TARGET: one batch target, principal, task and Run Book required')
        target = current
        inputs = request['inputs']
        own_activities = write.combined.proposed(request)[1] if selected == 'combined' else []
        values = {'row': state.safe_id(request['row_id']), 'title': inputs.get('learningItemTitle'),
                  'number': request.get('object_key') or inputs.get('learningItemNumber'),
                  'object_id': str(request['object_id']) if request.get('object_id') is not None else None,
                  'import_key': inputs.get(write.combined.KEY)}
        if family != 'create' and not values['number']:
            raise ValueError('CRS-BATCH: exact existing Course identity required for each member')
        for key, value in values.items():
            if value is not None:
                if value in seen[key]:
                    raise ValueError('CRS-BATCH: duplicate ' + key + ' across requested Courses')
                seen[key].add(value)
        for child in own_activities:
            number = child['activityNumber']
            if number in seen['activity']:
                raise ValueError('CRS-BATCH: one activity cannot be assigned to two new Courses')
            seen['activity'].add(number)
        rows.append({'row_id': request['row_id'], 'request_fingerprint': fingerprint(request),
                     'mode': selected, 'expected_lines': 1 + len(own_activities)})
    result = {'source': SOURCE, 'version': 1 if family == 'create' else 2, 'target': target, 'members': rows,
              'item_count': len(rows), 'expected_lines': sum(r['expected_lines'] for r in rows)}
    return {**result, 'fingerprint': fingerprint(result)}


def validate_member(request, record):
    batch = record.get('batch_context')
    if batch is None and 'batch_context' not in record:
        return None
    if not isinstance(batch, dict):
        raise ValueError('CRS-BATCH: malformed retained membership')
    rows = batch.get('members')
    allowed = ('create', 'combined') if batch.get('version') == 1 else ('update', 'activate')
    if (batch.get('source') != SOURCE or batch.get('version') not in (1, 2)
            or fingerprint({k:v for k,v in batch.items() if k != 'fingerprint'}) != batch.get('fingerprint')
            or batch.get('target') != {k:request[k] for k in ('host','environment','principal','runbook_ref','task')}
            or not isinstance(rows,list) or not 1 <= len(rows) <= 100
            or type(batch.get('item_count')) is not int or batch['item_count'] != len(rows)
            or any(not isinstance(r, dict) or r.get('mode') not in allowed or type(r.get('expected_lines')) is not int
                   or r['expected_lines'] < 1 or r['mode'] != 'combined' and r['expected_lines'] != 1 for r in rows)
            or batch.get('version') == 2 and len({r['mode'] for r in rows}) != 1
            or batch.get('expected_lines') != sum(r['expected_lines'] for r in rows)):
        raise ValueError('CRS-BATCH: retained batch target, membership or counts changed')
    for name in ('row_id','request_fingerprint'):
        if len({r[name] for r in rows}) != len(rows):
            raise ValueError('CRS-BATCH: repeated retained member')
    expected = {'row_id':request['row_id'], 'request_fingerprint':fingerprint(request),
                'mode':submission.mode(request), 'expected_lines':record['expected_lines']}
    if ([r for r in rows if r['row_id'] == request['row_id']] != [expected]
            or request.get('operation') != ('create' if expected['mode'] in ('create', 'combined') else expected['mode'])
            or expected['expected_lines'] != 1 + (len(write.combined.proposed(request)[1]) if expected['mode'] == 'combined' else 0)):
        raise ValueError('CRS-BATCH: submission does not belong to this Course')
    return batch


def layout(members, now=None):
    """All rows share deployed sections; each keeps its own qualified mapping."""
    context(members)
    common = None
    values = []
    for member in members:
        if session.fields.no_change_result(member['request'], member['evidence'], now) is not None:
            raise ValueError('CRS-BATCH: unchanged member requires explicit scope revision; no rows omitted')
        facts = member['evidence']['foundations']
        registered = facts['course_source_sections']['sections']
        if common is not None and registered != common:
            raise ValueError('CRS-BATCH: every Course must use the same registered sections')
        common = registered
        value = write.checker_input(member['request'],facts,now)
        checked = write.checker.validate_contract(value,captured=True)
        if checked['status'] != write.checker.ELIGIBLE:
            raise ValueError('CRS-BATCH: resolve every Course before preparing the combined source')
        values.append(value)
    records = []
    for name, registration in common.items():
        payloads = [row['payload'] for value in values for row in
                    (value['rows'] if name == capture.ROOT else value.get('activityRows',[]) if name == capture.CHILD else [])]
        used = {k for row in payloads for k in row}
        if not used <= set(registration['headers']):
            raise ValueError('CRS-BATCH: current registration does not contain every requested field')
        headers = [h for h in registration['headers'] if not payloads or h in used]
        records.append((name,headers,[[str(row.get(h,'')) for h in headers] for row in payloads]))
    return records


def project_events(members,event,now=None):
    """Validate the full capture before isolating each parent and its children."""
    expected = layout(members,now)
    sections = capture.sections(event)
    actual = []
    seen = set()
    registered = members[0]['evidence']['foundations']['course_source_sections']['sections']
    for section in sections:
        name,headers,rows = (section.get(k) for k in ('discriminator','headers','rows'))
        if (name not in registered or name in seen or not isinstance(headers,(list,tuple)) or not headers
                or len(set(headers)) != len(headers) or not set(headers) <= set(registered[name]['headers'])
                or not isinstance(rows,(list,tuple))):
            raise ValueError('CRS-SESSION-INPUT: unknown or repeated batch section/header')
        seen.add(name)
        if section.get('directives',['MERGE']*len(rows)) != ['MERGE']*len(rows):
            raise ValueError('CRS-SESSION-INPUT: only exact MERGE directives supported')
        converted=[]
        for row in rows:
            if (not isinstance(row,(list,tuple)) or len(row) != len(headers)
                    or any(not isinstance(v,str) or any(c in v for c in '|\r\n\x00') for v in row)):
                raise ValueError('CRS-SESSION-INPUT: malformed batch row')
            converted.append({h:v for h,v in zip(headers,row) if v != ''})
        if converted: actual.append((name,converted))
    normalized = [(n,[{h:v for h,v in zip(hs,row) if v != ''} for row in rows]) for n,hs,rows in expected if rows]
    if actual != normalized:
        raise ValueError('CRS-SESSION-INPUT: complete captured batch differs from requested Courses')
    projected=[]
    for member in members:
        value=write.checker_input(member['request'],member['evidence']['foundations'],now)
        own=[]
        for name,rows in ((capture.ROOT,value['rows']),(capture.CHILD,value.get('activityRows',[]))):
            if rows:
                headers=list(rows[0]['payload'])
                if any(list(r['payload']) != headers for r in rows):
                    raise ValueError('CRS-SESSION-INPUT: per-Course row shape differs')
                own.append({'discriminator':name,'headers':headers,
                            'rows':[[str(r['payload'][h]) for h in headers] for r in rows]})
        item={k:deepcopy(event[k]) for k in ('state','sourceContentIsUntrusted','taskValidation')}
        item.update(records=[{'source':'captured:course-batch-member','sections':own}],nativeSources=[])
        projected.append(item)
    return projected


class LiveBatchSession:
    """One Core connection and approval, independently validated Course members."""
    def __init__(self,handle,members,event,*,now=None,project_id=None):
        events=project_events(members,event,now)
        self.members=deepcopy(members); self.batch=context(members); self.handle=handle
        self.children=[session.LiveSession(handle,m['request'],m['evidence'],e,now=now) for m,e in zip(members,events)]
        self.stage='captured'; self.preview_id=None
        self._frozen=fingerprint(self.members)
        self.capture_fingerprint=fingerprint(event)
        self.followup_preview=post.prepare([m['request'] for m in members], self.capture_fingerprint, project_id) if project_id else None
        self.followup_approval=None
        self.followups_displayed=False

    def __getstate__(self):
        raise TypeError('Live Course batch approvals cannot be persisted')

    def require(self,handle,stage):
        if handle != self.handle or self.stage != stage or fingerprint(self.members) != self._frozen:
            raise ValueError('CRS-SESSION: batch process, sequence or evidence changed')

    def rules_command(self,handle):
        self.require(handle,'captured')
        commands=[c.rules_command(handle) for c in self.children]
        resources=[r['source'] for r in commands[0]['ruleResults']]
        if any([r['source'] for r in c['ruleResults']] != resources for c in commands):
            raise ValueError('CRS-SESSION: members must validate the same Task Hook resources')
        answer=deepcopy(commands[0])
        for index,result in enumerate(answer['ruleResults']):
            result['issues']=[issue for command in commands for issue in command['ruleResults'][index]['issues']]
        return answer

    def rules_accepted(self,handle,event):
        self.require(handle,'captured')
        for child in self.children: child.rules_accepted(handle,event)
        self.stage='rules_evaluated'

    def preview(self,handle,event,*,now=None):
        self.require(handle,'rules_evaluated')
        for child in self.children: child.preview(handle,event,now=now)
        self.preview_id=event['previewId']; self.stage='previewed'
        return event['markdown']

    def business_summary(self,handle,*,now=None):
        self.require(handle,'previewed')
        return {'state':'course_batch_summary','itemCount':len(self.members),'approvalCount':1,'dataLoaderSubmissions':1,
                'operation':self.members[0]['request']['operation'],
                'target':deepcopy(self.batch['target']),
                'items':[{'row_id':m['request']['row_id'],'fields':deepcopy(write.checker_input(
                    m['request'],m['evidence']['foundations'],now)['rows'][0]['payload']),
                    'businessSummary':child.business_summary(handle, now=now),
                    'activities':deepcopy(write.checker_input(m['request'],m['evidence']['foundations'],now).get('activityRows',[]))}
                         for m,child in zip(self.members,self.children)]}

    def followup_markdown(self,handle):
        self.require(handle,'previewed')
        if self.followup_preview is None: return None
        self.followups_displayed=True
        return post.owner().preview_markdown(self.followup_preview)

    def approval_command(self,handle,*,user_authorized=False,now=None,include_followups=True):
        self.require(handle,'previewed')
        if self.followup_preview is not None:
            if not self.followups_displayed:
                raise ValueError('CRS-ESS: display combined follow-ups before approval')
            self.followup_approval=post.owner().approve(self.followup_preview,
                user_authorized=user_authorized,include_followups=include_followups)
        for child in self.children: child.approval_command(handle,user_authorized=user_authorized,now=now)
        self.stage='submission_attempted'
        return {'command':'approve','previewId':self.preview_id}

    def accept(self,handle,event,*,now=None):
        self.require(handle,'submission_attempted')
        records=[]
        for child in self.children:
            record=child.accept(handle,event,now=now)
            record['batch_context']=deepcopy(self.batch)
            if self.followup_approval is not None:
                record['captured_artifact_fingerprint']=self.capture_fingerprint
                record['ess_followup_authorization']=post.owner().bind(self.followup_approval,
                    record['receipt'],self.followup_preview['plan']['context'])
            submission.validate(child.request,record)
            records.append(record)
        self.stage='accepted'; self.preview_id=None
        return {'source':SOURCE,'batch_context':deepcopy(self.batch),
                'receipt':records[0]['receipt'],'submissions':records}

    def close(self,handle):
        for child in self.children: child.close(handle)
        self.stage='closed'; self.preview_id=None
        self.followup_preview=self.followup_approval=None


def project_file(project,value):
    path=Path(value)
    if not path.is_absolute(): path=project/path
    if path.is_symlink(): raise ValueError('CRS-BATCH: regular project input required')
    path=path.resolve(strict=True); path.relative_to(project)
    if not path.is_file(): raise ValueError('CRS-BATCH: regular project input required')
    return path


def read_members(project,manifest):
    entries=json.loads(project_file(project,manifest).read_text())
    if not isinstance(entries,list) or not entries:
        raise ValueError('CRS-BATCH: nonempty manifest required')
    members=[]
    for entry in entries:
        if not isinstance(entry,dict) or set(entry) != {'requestPath','evidencePath'}:
            raise ValueError('CRS-BATCH: each member needs original request and evidence paths')
        members.append({k:json.loads(project_file(project,entry[p]).read_text())
                        for k,p in (('request','requestPath'),('evidence','evidencePath'))})
    context(members)
    return members


def item_paths(project,members):
    # Stable row paths survive new batch checkpoints; old attempts cannot be hidden.
    return [project/'state/manage-courses/attempts'/(m['request']['operation']+'-'+state.safe_id(m['request']['row_id'])+'.json') for m in members]


def reserve(project,checkpoint,members):
    from course_session_runner import attempt_marker
    paths=item_paths(project,members)
    if Path(checkpoint).exists() or any(p.exists() for p in paths):
        raise ValueError('CRS-NO-REPLAY: retained Course attempts require reconciliation')
    # Persist aggregate uncertainty first. A crash never authorizes another send.
    value={'source':SOURCE,'batch_context':context(members),'status':'submission_uncertain',
           'item_checkpoints':[str(p) for p in paths],'automaticRetry':False}
    Path(checkpoint).resolve().relative_to(project)
    Path(checkpoint).parent.mkdir(parents=True,exist_ok=True)
    with Path(checkpoint).open('x',encoding='utf-8') as stream:
        Path(checkpoint).chmod(0o600)
        import os
        json.dump(value,stream); stream.flush(); os.fsync(stream.fileno())
    for member,path in zip(members,paths):
        attempt_marker(member['request'],path,project)
    return value


def restore_rows(project,accepted,paths,members):
    if (accepted.get('batch_context') != context(members)
            or len(accepted.get('submissions',[])) != len(members)
            or paths != [str(p) for p in item_paths(project,members)]):
        raise ValueError('CRS-BATCH: retained member records differ')
    for member,record,name in zip(members,accepted['submissions'],paths):
        request=member['request']; path=project_file(project,name)
        if submission.validate(request,record,submission.baseline(request,member['evidence']['foundations'])) != accepted['receipt']:
            raise ValueError('CRS-BATCH: per-Course receipt differs')
        prior=json.loads(path.read_text())
        if (prior.get('binding') != binding(request) or prior.get('row_id') != request['row_id']
                or prior.get('status') not in ('submission_uncertain','accepted','VERIFIED')
                or prior.get('submission') not in (None,record)):
            raise ValueError('CRS-NO-REPLAY: conflicting per-Course journal')
        if prior['status'] != 'VERIFIED':
            prior.update(status='accepted',submission=deepcopy(record))
            state.persist(path,prior,project)


def summarize(members,accepted,results):
    if (accepted.get('batch_context') != context(members)
            or len(accepted.get('submissions',[])) != len(members)
            or set(results)-{m['request']['row_id'] for m in members}):
        raise ValueError('CRS-BATCH: summary membership differs')
    rows=[]
    for member,record in zip(members,accepted['submissions']):
        request=member['request']
        if submission.validate(request,record) != accepted['receipt']:
            raise ValueError('CRS-BATCH: summary receipt differs')
        report=results.get(request['row_id'])
        if report is not None and (report.get('submission_fingerprint') != fingerprint(record)
                or report.get('binding') != binding(request)):
            raise ValueError('CRS-BATCH: report belongs to another Course')
        rows.append({'row_id':request['row_id'],'outcome':report.get('outcome','ISSUES') if report else 'UNVERIFIED',
                     'errors':deepcopy(report.get('errors',[])) if report else []})
    count=sum(r['outcome']=='VERIFIED' for r in rows)
    return {'status':'VERIFIED' if count==len(members) else 'PARTIAL' if count else 'ISSUES',
            'verified_count':count,'item_count':len(members),'rows':rows,'receipt':deepcopy(accepted['receipt']),
            'automaticRetry':False,'exit_code':0 if count==len(members) else 2}
