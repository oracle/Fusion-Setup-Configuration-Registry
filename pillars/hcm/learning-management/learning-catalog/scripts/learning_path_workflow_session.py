"""Retain a Learning-owned continuation around unchanged Core LoadSessions.

Core owns every load's parser, immutable preview, approval, serialization and
write. This wrapper sequences successful parent/audience loads and Common ESS.
"""
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
import threading
import uuid

from catalog_access import fingerprint
from community_create_handoff import shared
import learning_path_post_import as post
import learning_path_creation_session as task


def now(): return datetime.now(timezone.utc).isoformat()


class AudienceOwner:
    def __init__(self, request, evidence, fact, proposal, schema, reads, project):
        self.request, self.evidence, self.fact = request, evidence, fact
        self.proposal, self.schema, self.reads, self.project = proposal, schema, reads, project
        self.signature = post.audience.loader_schema_fingerprint(schema)
        self.validation = None

    def validate(self, event):
        # Recollect once for the actual Core capture. Further preview/approve
        # validations only compare immutable retained state; no postapproval GET.
        from catalog_access import validate_envelope
        if not validate_envelope(self.request, self.evidence): raise ValueError('LPT-AUDIENCE: evidence expired; restart this stage')
        if self.validation is None:
            current = post.audience.plan(self.request, self.fact, self.evidence, self.reads, schema=self.schema)
            if current['rows'] != self.proposal['rows']: raise ValueError('LPT-AUDIENCE: association state changed; restart this stage')
            schema, _ = self.reads.audience_loader()
            if post.audience.loader_schema_fingerprint(schema) != self.signature:
                raise ValueError('LPT-AUDIENCE: registration changed; restart this stage')
        current = shared('path_audience_task_rules', 'core/data-loader/task-validator/scripts/task_rule_execution.py').resolve_task_rules(
            repository_root=task.REPO, skill_path=task.SKILL, task_name='Manage Learning Paths', task_code=task.TASK)
        if any(event.get('taskValidation', {}).get(k) != current.get(k) for k in ('taskCode', 'taskName', 'skillPath', 'ruleResources')):
            raise ValueError('LPT-AUDIENCE: exact current task required')
        actual = []
        if event.get('nativeSources') or len(event.get('records', [])) != 1:
            raise ValueError('LPT-AUDIENCE: one structured association source required')
        for record in event['records']:
            for section in record.get('sections', []):
                headers = section['headers']; rows = section['rows']
                if (section['discriminator'] != 'learningItemAudiences' or len(headers) != len(set(headers))
                        or section.get('directives', ['MERGE']*len(rows)) != ['MERGE']*len(rows)):
                    raise ValueError('LPT-AUDIENCE: only association MERGE rows allowed')
                for row in rows:
                    if len(row) != len(headers): raise ValueError('LPT-AUDIENCE: malformed capture')
                    actual.append(dict(zip(headers, row)))
        canonical = lambda rows: sorted(json.dumps(r, sort_keys=True) for r in rows)
        if not actual or canonical(actual) != canonical(self.proposal['rows']):
            raise ValueError('LPT-AUDIENCE: changed, duplicate, extra or missing captured association')
        results = []
        for resource in current['ruleResources']:
            if resource['file'] not in task.RESOURCES: raise ValueError('LPT-AUDIENCE: new rule requires evaluation')
            results.append({'source': resource['file'], 'status': 'passed', 'changes': [],
                'issues': [{'severity': 'info', 'message': 'Exact Private path, unique accessible people/active processed groups, audience access, registered create columns and captured association rows validated.'}]})
        self.validation = {'ruleResults': results}
        return self.validation


class Workflow:
    def __init__(self, active, args, core, *, progress=lambda value: None):
        self.active, self.args, self.core = active, args, core
        self.owner = active.learning_path_owner
        self.project, self.reads = self.owner.project, self.owner.reads
        self.sources = active.sources
        self.config, self.plan, self.binding = deepcopy(active.config), deepcopy(active.plan), deepcopy(active.binding)
        self.run_id, self.hook = active.run_id, active.hook
        self.supports, self.override = active.supports_task_code, active.allow_override
        self.poster, self.uploader = active.poster, active.uploader
        self.phase = 'parent'; self.final_state = None; self.accepted = {}; self.history = []; self.upload_history = []
        self._cancellation = threading.Event(); self._connection_alive = lambda: True
        self.progress = progress; self.followup = self.consent = None; self.submit_only = False
        self.path = self.project/'state/manage-learning-paths/workflows'/(uuid.uuid4().hex+'.json')
        self.checkpoint = {'stage': 'validation', 'status': 'pending', 'environment': self.reads.environment,
                           'host': self.reads.host, 'runbook_ref': str(self.reads.runbook_ref),
                           'automaticRetry': False, 'receipts': {}}
        self.parent = None; self.parent_receipt = None; self.final_write_at = None

    def __getattr__(self, key): return getattr(self.active, key)
    @property
    def state(self): return self.final_state or self.active.state
    @property
    def confirmed(self): return self.history + self.active.confirmed
    @property
    def uploaded(self): return self.upload_history + self.active.uploaded
    @property
    def connection_alive(self): return self._connection_alive
    @connection_alive.setter
    def connection_alive(self, callback):
        self._connection_alive = callback; self.active.connection_alive = callback
    def stopped(self): return self._cancellation.is_set() or not self.connection_alive()
    def request_cancel(self): self._cancellation.set(); self.active.request_cancel()
    def finish(self, state):
        self.final_state = state
        if state in ('failure', 'expired', 'cancelled'):
            try:
                failure = ('process timeout' if state == 'expired' else 'Fusion API'
                    if self.checkpoint.get('status') == 'submission_uncertain' else 'catalog_mismatch')
                self.save(stage=self.phase, status=state, failure_class=None if state == 'cancelled' else failure,
                    message='Preserve accepted receipts and the last observed result. Resume remaining verification; never replay successful or uncertain writes.')
            except (OSError, ValueError):
                self.notify({'failure_class': 'artifact_persistence', 'message': 'Could not save continuation outcome; preserve accepted receipt identifiers.'})
        self.active.finish(state)
    def release(self):
        self.active.release(); self.sources = (); self.owner = self.reads = self.consent = self.followup = None
        self.config = self.plan = self.binding = {}; self.parent = None
    def event(self): return self.active.event()
    def save(self, **values):
        self.checkpoint.update(values); post.persist(self.path, self.checkpoint, self.project)
    def notify(self, value):
        self.progress({'state': 'learning_progress', 'phase': self.phase, **value})

    def handle(self, command):
        if not isinstance(command, dict): raise ValueError('LPT-WORKFLOW: command object required')
        if self.final_state == 'awaiting_index_approval':
            if command == {'command': 'cancel'}:
                self.finish('cancelled'); return {'state': 'cancelled'}
            if self.active.clock() - self.active.last_activity >= self.active.timeout:
                self.finish('expired'); return {'state': 'expired', 'message': 'Remaining-job approval expired; prepare it again without repeating loads.'}
            if (command.get('command') != 'approve' or command.get('previewId') != self.followup['plan_sha256']):
                raise ValueError('LPT-ESS: approve the exact remaining-job preview or cancel')
            decision = post.index_owner().approve(self.followup, user_authorized=True, include_followups=command.get('include_followups', True))
            self.consent = post.index_owner().bind(decision, self.parent_receipt, self.followup['plan']['context'])
            self.save(ess_followup_authorization=self.consent)
            self.check_target()
            return self.finish_indexing()
        if command.get('command') == 'approve':
            # Core still validates the exact preview ID before any upload.
            if command.get('previewId') != self.active.preview_id or self.active.state != 'awaiting_approval':
                return self.active.handle(command)
            if self.phase == 'parent':
                include = command.get('include_followups', True)
                self.submit_only = command.get('submit_only', False)
                if type(self.submit_only) is not bool: raise ValueError('LPT-WORKFLOW: submit_only must be boolean')
                self.consent = post.index_owner().approve(self.followup, user_authorized=True, include_followups=include)
            self.save(stage=self.phase, status='submission_uncertain')  # Before any possible write.
            command = {'command': 'approve', 'previewId': command['previewId']}
        if self.phase == 'audience' and command.get('command') in ('rules', 'preview', 'approve'):
            result = self.audience_owner.validate(self.active.event())
            if command['command'] == 'rules':
                if command.get('ruleResults') not in (None, result['ruleResults']): raise ValueError('LPT-AUDIENCE: computed task rules required')
                command = {'command': 'rules', **result}
        answer = self.active.handle(command)
        if answer.get('state') == 'awaiting_approval' and self.phase == 'parent':
            self.followup = post.index_plan(self.owner.bound_request, self.project, fingerprint(self.owner.event['records']))
            answer['followupMarkdown'] = post.index_owner().preview_markdown(self.followup)
            answer['continuation'] = 'Automatic load monitoring, hierarchy verification, and requested User Group association. Each dependent load retains its own Core preview approval. Say stop monitoring to stop local checks; Fusion jobs continue.'
        if answer.get('state') != 'success': return answer
        accepted = post.receipt(answer)
        self.accepted[self.phase] = accepted
        self.checkpoint['receipts'][self.phase] = accepted
        accepted_at = now()
        if self.phase == 'parent':
            self.final_write_at = accepted_at
            self.checkpoint['parent_accepted_at'] = accepted_at
        self.save(stage=self.phase, status='accepted', accepted_at=accepted_at)
        self.notify({'markdown': answer['markdown'], 'message': 'Checking every 30 seconds for up to 30 minutes. Stop local monitoring at any time; Fusion continues.'})
        if self.phase == 'parent':
            self.parent_receipt = accepted
            self.consent = post.index_owner().bind(self.consent, accepted, self.followup['plan']['context'])
            # Separate ESS consent may be durable; Core approval and captures may not.
            self.save(ess_followup_authorization=self.consent)
        if self.submit_only:
            self.final_state = 'success'; self.save(status='submit_only')
            return answer
        return self.advance(accepted)

    def monitor_load(self, accepted):
        # Import status and diagnostics through the same shared provider as SPL.
        provider = shared('path_workflow_status', 'core/data-loader/scripts/get_data_load_info.py')
        def reader(receipt):
            self.check_target()
            raw = provider.get_data_load_info(receipt['RequestId'], config_path=self.args.properties,
                auth_options={'open_browser': False, 'token_cache': self.reads.token_cache})
            provider.write_non_fsm_error_logs(raw, self.project/'artifacts/diagnostics/manage-learning-paths')
            return raw
        return post.monitor(accepted, reader, lambda v: self.save(last_load=v), stopped=self.stopped, notify=self.notify)

    def advance(self, accepted):
        load = self.monitor_load(accepted)
        if self.stopped():
            self.final_state = 'cancelled'; self.save(status='stopped')
            return {'state': 'cancelled', 'receipt': accepted, 'message': 'Local continuation stopped; Fusion jobs continue.'}
        if not load.get('successful'):
            self.final_state = 'cancelled' if self.stopped() else 'failure'
            self.save(status=load.get('monitor_status', load['status']))
            return {'state': self.final_state, 'phase': self.phase, 'receipt': accepted, 'result': load,
                    'message': 'Preserved accepted load. Resume status/readback; never resubmit the path.'}
        self.check_target()
        if self.phase == 'parent':
            self.verify_parents()
            return self.creation_index_stage()
        elif self.phase == 'audience':
            self.verify_audiences()
        return self.completion()

    def verify_parents(self):
        planned = self.owner.evidence['foundations']['creation']['rows']
        self.parent = post.verify(self.owner.bound_request, planned, self.reads)
        self.save(stage='hierarchy', status='verified', learning_item_id=str(self.parent['learningItemId']),
                  learning_item_number=self.parent['learningItemNumber'], warnings=self.parent.get('verificationWarnings', []))

    def verify_audiences(self):
        self.parent = post.audience.current_parent(self.reads, {'parent_number': self.parent['learningItemNumber']})
        observed = post.audience.readback(self.audience_owner.request, self.audience_owner.fact, self.reads, self.parent)
        if observed['status'] != 'verified': raise ValueError('LPT-AUDIENCE: load completed but requested links are missing; never replay')
        self.save(stage='audience', status='verified')

    def creation_index_stage(self):
        if self.stopped():
            self.final_state = 'cancelled'; return {'state': 'cancelled', 'message': 'Local continuation stopped; Fusion jobs continue.'}
        self.phase = 'index'
        if self.consent is None:
            self.followup = post.index_plan(self.owner.request, self.project, fingerprint(self.owner.evidence['foundations']['creation']['rows']))
            self.final_state = 'awaiting_index_approval'
            self.active.last_activity = self.active.clock()
            return {'state': self.final_state, 'previewId': self.followup['plan_sha256'],
                    'markdown': post.index_owner().preview_markdown(self.followup).replace('Approval covers this load and the listed conditional ESS jobs.', 'Approval covers the listed remaining ESS job; the existing load will not be repeated.')}
        return self.finish_indexing()

    def finish_indexing(self):
        result = self.indexing()
        self.save(stage='index', status=result['status'], index_result=result)
        visibility = {'status': 'deferred'}
        if result['status'] == 'succeeded' and not self.stopped():
            try: visibility = self.search_parents()
            except Exception: visibility = {'status': 'unverified', 'reason': 'Specialist search unavailable after indexing'}
        self.save(search=visibility)
        if self.stopped():
            self.final_state = 'cancelled'
            return {'state': 'cancelled', 'indexing': result, 'message': 'Local monitoring stopped; Fusion jobs continue.'}
        if result['status'] not in ('succeeded', 'deferred'):
            self.final_state = 'failure'
            return {'state': 'failure', 'phase': 'index', 'receipt': self.parent_receipt, 'indexing': result,
                'message': 'Reconcile creation indexing before audience processing; preserve all accepted receipts.'}
        self.final_state = None
        return self.prepare_audiences()

    def search_parents(self):
        return post.search(self.parent, self.reads)

    def prepare_audiences(self):
        # Audience processing neither triggers nor re-runs content ingestion.
        if self.owner.request.get('audience_intent'):
            fact = self.owner.evidence['foundations'].get('learner_audience', {})
            if fact.get('status') == 'pending_correction':
                self.save(stage='audience', status='pending_correction')
                return self.completion(audience_status='pending_correction')
            selected, evidence, fact, proposal, schema = post.audience_prepare(self.owner.request, self.parent, self.reads, self.project)
            self.audience_owner = AudienceOwner(selected, evidence, fact, proposal, schema, self.reads, self.project)
            if proposal['rows']: return self.audience_session(proposal, schema)
            self.save(stage='audience', status='verified')
        return self.completion()

    def completion(self, audience_status=None):
        result = self.checkpoint.get('index_result', {'status': 'not_requested'})
        self.final_state = 'success' if result['status'] in ('succeeded', 'deferred', 'not_requested') else 'failure'
        return {'state': self.final_state, 'receipt': self.parent_receipt or self.accepted.get('audience'),
            'learningItemNumber': self.parent['learningItemNumber'], 'hierarchy': 'verified',
            'audiences': audience_status or ('verified' if self.owner.request.get('audience_intent') else 'not_requested'),
            'indexing': result, 'search_visibility': self.checkpoint.get('search', {'status': 'unverified'}),
            'warnings': self.checkpoint.get('warnings', []),
            'message': 'Creation indexing and audience association are separate outcomes. Draft status and Private visibility are preserved.'}

    def check_target(self):
        # Each stage has its own bounded read budget and fresh identity.
        if hasattr(self.reads, 'delegate'): self.reads.delegate.count = 0
        else: self.reads.count = 0
        from catalog_identity import collect
        request, _ = collect(self.owner.request, properties=self.args.properties, token_cache=self.reads.token_cache, no_proxy=True)
        if any(request.get(k) != self.owner.request.get(k) for k in ('principal', 'host', 'environment', 'runbook_ref')):
            raise ValueError('LPT-WORKFLOW: target or authenticated principal changed')
        control = json.loads((self.project/'state/project-state.json').read_text())['runbook_control']
        if (control.get('status') != 'active' or control.get('active_runbook_ref') != self.reads.runbook_ref
                or control.get('server_url', '').rstrip('/') != self.reads.host):
            raise ValueError('LPT-WORKFLOW: active project changed')

    def audience_session(self, proposal, schema):
        rows = proposal['rows']; headers = tuple(rows[0]); data = tuple(tuple(r[h] for h in headers) for r in rows)
        self.core.metadata.validate_source_sections((self.core.metadata.SourceSection('learningItemAudiences', headers),), schema)
        member = self.core.Member('learningItemAudiences.dat', rows=(('learningItemAudiences', headers, data),))
        load = self.core.Load(self.core.loader.timestamped_archive_name('learning-path-audiences.xlsx'),
            tuple(s.name for s in self.sources), members=(member,), account=self.core.loader.UCM_DOCUMENT_ACCOUNT)
        self.history += self.active.confirmed; self.upload_history += self.active.uploaded
        self.active = self.core.LoadSession(self.sources, (load,), self.config, self.run_id, self.plan, self.binding,
            schemas=[schema], supports_task_code=self.supports, hook=self.hook, allow_override=self.override,
            poster=self.poster, uploader=self.uploader)
        self.active.connection_alive = self.connection_alive
        self.phase = 'audience'
        self.save(stage='audience', status='awaiting_approval')
        result = self.audience_owner.validate(self.active.event())
        self.active.handle({'command': 'rules', **result})
        answer = {**self.active.handle({'command': 'preview'}), 'phase': 'audience'}
        return answer

    def indexing(self):
        from learning_path_post_import import index_run
        execution = shared('path_ess_execution', 'pillars/hcm/learning-management/learning-management-common/scripts/learning_ess_execution.py')
        def principal():
            from catalog_identity import collect
            request, _ = collect(self.owner.request, properties=self.args.properties, token_cache=self.reads.token_cache, no_proxy=True)
            return request['principal']
        client = execution.CoreEss(self.project, self.followup['plan']['context'], self.args.properties,
            principal_reader=principal, token_cache=self.reads.token_cache)
        return index_run(self.consent, self.parent_receipt, self.project, client,
            verified=True, accepted_at=self.final_write_at, stopped=self.stopped, notify=self.notify,
            existing_request_id=self.checkpoint.get('index_result', {}).get('request_id'))


def run(args, *, factory, core, output_stream=None, input_stream=None):
    output_stream = output_stream or sys.stdout
    def emit(value):
        output_stream.write(json.dumps(value, ensure_ascii=False)+'\n'); output_stream.flush()
    def create(arguments):
        active = factory(arguments)
        if getattr(active,'learning_path_owner',None) and getattr(active.learning_path_owner,'is_batch',False):
            from learning_path_bulk_workflow import BatchWorkflow
            return BatchWorkflow(active,arguments,core,progress=emit)
        return Workflow(active, arguments, core, progress=emit) if getattr(active, 'learning_path_owner', None) else active
    return core.run_session(args, factory=create, output_stream=output_stream, input_stream=input_stream)
