"""Approval-bound, resumable maintenance of one existing Learning classroom.

Root writes use core Data Loader only. No update sample generation, upsert,
implicit clears, or replay of an uncertain submission is permitted.
"""
import argparse
from learning_resources_console import configure_console_output
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import time
import zipfile

import classroom_workflow as shared
import related_materials as materials
import resource_inactivation as inactivation

ROOT = shared.ROOT
RESOURCE = 'learningClassrooms'
API = materials.API + RESOURCE
FIELDS = (shared.CLASSROOM_FIELDS - {'setId'}) | {'classroomStatus'}
IDENTITY = {'classroomId', 'classroomNumber'}
RULES = ('ora_input_validation.md', 'ora_reference_lookups.md',
         'ora_dependency_readiness.md', 'ora_defaulting_rules.md', 'ora_design_enforcement.md')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def fingerprint(value):
    return materials.digest(value)


def select(rows, number, identifier=None):
    matches = [r for r in rows if r.get('classroomNumber') == number
               and (identifier is None or str(r.get('classroomId')) == str(identifier))]
    require(len(matches) == 1 and matches[0].get('classroomId'),
            'Select exactly one accessible existing classroom by stable number and ID; never create on a miss')
    return matches[0]


def editable_snapshot(row):
    # Includes immutable Set values and revision evidence when returned.
    keys = FIELDS | IDENTITY | {'setId', 'setCode', 'SetId', 'SetCode', 'LastUpdateDate', 'lastUpdateDate'}
    return {k: row[k] for k in sorted(keys) if k in row}


def normalize_changes(request, current, metadata):
    require(isinstance(request, dict) and not set(request) - {'changes', 'dff', 'materials', 'references'},
            'Use changes, dff, materials and references; shared address changes require the Location workflow')
    changes = request.get('changes', {})
    require(isinstance(changes, dict), 'Changes must be an object')
    require(not set(changes) - FIELDS, 'Identity and Set are immutable; unknown fields and shared addresses cannot be edited')
    attrs = {a['name']: a for a in metadata.get('attributes', [])}
    require({'GET', 'PATCH'} <= {a.get('method') for a in metadata.get('item', {}).get('actions', [])},
            'Live classroom metadata must advertise item GET and PATCH')
    result = {}
    for key, value in changes.items():
        require(key in current, 'Current value unavailable: baseline omitted ' + key)
        attr = attrs.get(key, {})
        require(attr.get('updatable') is True and attr.get('allowChanges') == 'always',
                'Field is not updateable in live metadata: ' + key)
        require(value is not None, 'Explicit clear retained but blocked: this loader has no verified null encoding for ' + key)
        require(not isinstance(value, (dict, list, bool)), 'Invalid scalar value for ' + key)
        if key == 'classroomCapacity':
            require(type(value) is int and value >= 0, 'Capacity must be a nonnegative whole number; never round')
        elif key in {'locationId', 'contactPersonId', 'trainingSupplierId'}:
            require(re.fullmatch(r'[1-9][0-9]*', str(value)), 'Use an accessible, resolved positive ID for ' + key)
            value = str(value)
        else:
            require(isinstance(value, str) and value.strip(), 'Text must be nonblank; use explicit null to request clearing')
            value = value.strip()
        if key == 'classroomStatus':
            require(value in inactivation.STATUSES and current[key] in inactivation.STATUSES,
                    'Classroom status transition must use verified Active/Inactive values')
        require(not any(c in str(value) for c in ('|', '\n', '\r', '\x00')),
                'DAT delimiters/control characters are not supported in maintenance values')
        if attr.get('maxLength'):
            require(len(str(value)) <= int(attr['maxLength']), 'Value exceeds live field length: ' + key)
        if str(current.get(key)) != str(value):
            result[key] = value
    return result


def booking_sensitive(current, changes):
    risks = []
    if 'locationId' in changes:
        risks.append('locationId')
    if 'classroomCapacity' in changes:
        old = current.get('classroomCapacity')
        if old is None or int(changes['classroomCapacity']) < int(old):
            risks.append('classroomCapacity')
    return risks


def validate_archive(path, expected):
    """Check exact semantics after core conversion; extra roots/children block."""
    require(expected.get('classroomId') and expected.get('classroomNumber'),
            'Classroom maintenance requires both the verified ID and classroom number PATCH key')
    members = shared.task_hook.archive_lines(path)
    require(len(members) == 1 and next(iter(members)).endswith('.dat'), 'Maintenance requires exactly one DAT member')
    lines = next(iter(members.values()))
    lines = [line for line in lines if line.strip()]
    require(len(lines) == 2, 'Unexpected additional rows, children or directives in maintenance archive')
    header, values = (line.split('|') for line in lines)
    require(header[:2] == ['METADATA', RESOURCE] and values[:2] == ['MERGE', RESOURCE],
            'Only the registered classroom root MERGE/PATCH is permitted')
    require(len(header) == len(values) and len(set(header[2:])) == len(header[2:]), 'Invalid DAT shape')
    actual = dict(zip(header[2:], values[2:]))
    require(actual == {k: str(v) for k, v in expected.items()} and actual.get('RestAction') == 'PATCH',
            'Archive differs from approved changes or attempts a create/upsert')


class Services(shared.CoreServices):
    def client(self):
        return materials.Client(self.config())

    def search(self, value, *, number=False):
        require(isinstance(value, str) and value.strip() and not any(c in value for c in ';\r\n'),
                'Supply one search term without finder separators')
        finder = ('findByClassroomNumber;classroomNumber=' if number else 'findByKeyword;Keyword=') + value
        return self.collection(API, {'finder': finder}, include_links=True)

    def snapshot(self, number, identifier=None):
        row = select(self.search(number, number=True), number, identifier)
        client = self.client()
        path = materials.link_path(client, row, 'self', API + '/')
        require('/' not in path[len(API) + 1:], 'Invalid classroom item link')
        item = client.request('GET', path)
        require(str(item.get('classroomId')) == str(row['classroomId'])
                and item.get('classroomNumber') == number, 'Item and finder identity differ')
        return {'values': editable_snapshot(item), 'path': path}

    def metadata(self):
        return self.client().request('GET', API + '/describe')['Resources'][RESOURCE]

    def details(self, snapshot):
        client, metadata = self.client(), self.metadata()
        result = {}
        for name in ('resourcesDFF', *materials.CHILDREN.values()):
            child = metadata.get('children', {}).get(name, {})
            methods = {a.get('method') for a in child.get('collection', {}).get('actions', [])}
            if 'GET' not in methods:
                result[name] = {'status': 'unavailable', 'reason': 'Collection GET not advertised'}
                continue
            rows = materials.collection(client, snapshot['path'] + '/child/' + name)
            fields = ({a['name'] for a in child.get('attributes', [])} if name == 'resourcesDFF' else
                      {'AttachedDocumentId', 'DatatypeCode', 'Title', 'Description', 'Url', 'FileName', 'LastUpdateDate'})
            items = []
            for row in rows:
                values = {k: v for k, v in row.items() if k in fields}
                values['itemPath'] = materials.link_path(client, row, 'self', snapshot['path'] + '/child/' + name + '/')
                items.append(values)
            result[name] = {'status': 'read', 'items': items}
        return result

    def references(self, changes, request):
        if 'contactPersonId' in changes:
            import contact_search
            number = request.get('references', {}).get('contactPersonNumber')
            require(number, 'Retain the selected contact person number for visibility verification')
            rows = self.collection(contact_search.ENDPOINT, contact_search.search_query(number))
            matches = [r for r in rows if str(r.get('PersonId')) == changes['contactPersonId']
                       and r.get('PersonNumber') == number]
            require(len(matches) == 1, 'Selected contact is not uniquely accessible')
        if 'trainingSupplierId' in changes:
            rows = self.collection(materials.API + 'learningTrainingSuppliers',
                                   shared.supplier_search.query('id', str(changes['trainingSupplierId'])))
            matches = [r for r in rows if str(r.get('trainingSupplierId')) == changes['trainingSupplierId']]
            require(len(matches) == 1 and matches[0].get('trainingSupplierStatus') == 'ORA_ACTIVE',
                    'Selected supplier must be uniquely accessible and Active')
        # Location changes remain blocked before here until booking impact is supported.
        if 'classroomStatus' in changes:
            rows = self.collection('/fscmRestApi/resources/11.13.18.05/commonLookupsLOV',
                                  {'finder': 'LookupTypeFinder;LookupType=ORA_WLF_LI_STATUS'})
            require(any(r.get('LookupCode') == changes['classroomStatus'] for r in rows),
                    'Requested status is absent from the live status lookup')

    def verify(self, expected, number, identifier):
        actual = self.snapshot(number, identifier)['values']
        require(all(k in actual and str(actual[k]) == str(v) for k, v in expected.items()),
                'Classroom readback differs from approved changes; retain successful load and reconcile')
        return actual


class Maintenance:
    def __init__(self, directory, services=None):
        self.directory = Path(directory).resolve()
        self.state = shared.read(self.directory / 'checkpoint.json')
        self.services = services or Services(self.state, self.directory)

    def save(self, event):
        shared.write(self.directory / 'checkpoint.json', self.state)
        with (self.directory / 'events.jsonl').open('a', encoding='utf-8') as stream:
            stream.write(json.dumps({'at': datetime.now(timezone.utc).isoformat(), 'event': event,
                                     'stage': self.state['stage']}) + '\n')
            stream.flush()
            os.fsync(stream.fileno())
        if event in {'existing_classroom_selected', 'prepared_awaiting_exact_approval', 'maintenance_complete'}:
            index_path = Path(self.state['project']) / 'artifacts/artifact-index.json'
            if index_path.exists() and self.directory.is_relative_to(ROOT):
                index = shared.read(index_path)
                location = (self.directory / 'checkpoint.json').relative_to(ROOT).as_posix()
                identifier = 'classroom-maintenance-' + hashlib.sha256(location.encode()).hexdigest()[:16]
                existing = next((a for a in index['artifacts'] if a['artifact_id'] == identifier), None)
                stamp = datetime.now(timezone.utc).isoformat()
                entry = {'artifact_id': identifier, 'name': 'Classroom maintenance checkpoint',
                         'artifact_type': 'skill_run', 'skill_id': 'hcm.learning-management.learning-resources.manage-classrooms',
                         'location': location, 'version': '1.0.0', 'status': 'reviewed' if self.state['stage'] == 'complete' else 'draft',
                         'change_type': 'initial', 'supersedes': None, 'checksum': None,
                         'created_at': existing['created_at'] if existing else stamp, 'updated_at': stamp}
                if existing:
                    index['artifacts'][index['artifacts'].index(existing)] = entry
                else:
                    index['artifacts'].append(entry)
                index['updated_at'] = stamp
                shared.write(index_path, index)

    def binding(self):
        shared.Workflow.binding(self)

    def foundations(self, context_path, assessment_path, evidence_root):
        context, assessment = shared.read(context_path), shared.read(assessment_path)
        require(context['target'] == self.state['target'], 'Foundation target mismatch')
        require(context['requestFingerprint'] == fingerprint(self.state['request']), 'Foundation request fingerprint mismatch')
        require(context['runId'] == self.state['runId'], 'Foundation run mismatch')
        shared.prerequisite_gate.check(context, assessment, evidence_root, RESOURCE)
        result = shared.prerequisite_gate.foundation.evaluate(context, assessment, evidence_root)
        require(result['status'] == 'assessed', 'Complete applicable security, DFF and reference foundations are required')
        access = next(o for o in assessment['observations'] if o['dependency'] == 'functional_access')
        evidence = shared.read(Path(evidence_root) / access['evidenceRefs'][0]['path'])
        require(evidence['principal']['userName'] == self.state['principal'], 'Access principal mismatch')
        return {'context': context, 'assessment': assessment}

    def prepare(self, context, assessment, evidence_root):
        self.binding()
        require(self.state['stage'] in {'draft', 'blocked'}, 'Resume the existing proposal; do not replace approved or submitted work')
        evidence = self.foundations(context, assessment, evidence_root)
        request = self.state['request']
        current = self.services.snapshot(self.state['number'], self.state['id'])
        if current != self.state['baseline']:
            self.state.update(stage='blocked', blocker='source_changed', observed=current)
            self.save('source_changed_before_approval')
            raise ValueError('Classroom changed since selection. Review observed values and explicitly rebase; answers are retained')
        metadata = self.services.metadata()
        try:
            changes = normalize_changes(request, current['values'], metadata)
            require(changes.get('classroomStatus') != 'ORA_INACTIVE'
                    or set(changes) == {'classroomStatus'},
                    'Classroom inactivation is status-only; prepare other changes separately')
            risks = booking_sensitive(current['values'], changes)
            require(not risks, 'Booking impact cannot be verified: blocked fields ' + ', '.join(risks)
                    + '. Revise the request to explicitly defer them or resolve the booking provider contract')
            require(not request.get('dff'), 'DFF values retained but blocked: no verified loader child update mapping/value-set adapter; configuration and deferred DFF code remain separate')
            self.services.references(changes, request)
            require(changes.get('classroomStatus') != 'ORA_INACTIVE' or not request.get('materials'),
                    'Inactivation preserves materials; prepare material changes as a separate maintenance request')
            impact = inactivation.prepare(self, RESOURCE, current, metadata, changes)
            material_request = request.get('materials', [])
            material_preview = None
            if material_request:
                material_preview = materials.preview_maintenance(self.services.client(), {
                    'resource': 'classroom', 'parentKey': current['path'].rsplit('/', 1)[1],
                    'operations': material_request})
            if not changes and not material_preview:
                self.state.update(stage='no_changes', root={'stage': 'not_requested'},
                                  materials={'stage': 'not_requested'}, blocker=None)
                self.save('no_changes_needed')
                return {'status': 'no_changes', 'message': 'No changes needed', 'number': self.state['number']}
            folder = self.directory / 'artifacts'
            folder.mkdir(exist_ok=True)
            proposal = {'version': 1, 'operation': 'update', 'environment': self.state['environment'],
                        'target': self.state['target'], 'identity': {'classroomId': self.state['id'],
                        'classroomNumber': self.state['number']}, 'changes': changes,
                        'before': {k: current['values'].get(k) for k in changes},
                        'expected': {**{k: v for k, v in current['values'].items()
                                        if k in FIELDS | IDENTITY | {'setId', 'setCode', 'SetId', 'SetCode'}},
                                     **changes},
                        'materials': material_preview, 'requestFingerprint': fingerprint(request),
                        'concurrency': 'Preapproval comparison only; this loader has no verified revision precondition',
                        'bookingImpact': 'No booking-sensitive change included', 'created': time.time()}
            if impact:
                proposal.update(inactivation=impact, bookingImpact=impact['reason'])
            if changes:
                # Fusion resolves the PATCH item through classroomNumber, even when
                # the internal classroomId is supplied. Retain both verified keys.
                values = {'RestAction': 'PATCH', 'classroomId': str(self.state['id']),
                          'classroomNumber': self.state['number'], **changes}
                source = folder / 'learningClassrooms.dat'
                source.write_text('METADATA|' + RESOURCE + '|' + '|'.join(values) + '\nMERGE|' + RESOURCE
                                  + '|' + '|'.join(str(v) for v in values.values()) + '\n', encoding='utf-8')
                preflight = self.services.preflight('classroom', source, folder)
                validate_archive(preflight['archivePath'], values)
                task_context = Path(self.state['project']) / shared.classroom_dependencies.CURRENT / 'task-context.json'
                tasks = [t for t in shared.read(task_context)['tasks'] if t['task_code'] == 'CUSTOM_MANAGE_CLASSROOMS']
                require(len(tasks) == 1, 'Canonical classroom task is missing or ambiguous')
                rules = [{'source': r, 'status': 'not_applicable' if r == 'ora_defaulting_rules.md' else 'passed',
                          'issues': [], 'changes': []} for r in RULES]
                preview = shared.task_hook.build_data_load_preview({'taskContextPath': str(task_context),
                    'taskName': 'Manage Classrooms', 'sequence': tasks[0]['sequence'], 'ruleResults': rules,
                    'finalData': {**proposal, 'archiveSha256': preflight['archiveSha256'],
                                  'archivePath': preflight['archivePath'], 'host': self.state['target'],
                                  'businessObject': RESOURCE, 'rows': [values]}})
                shared.write(folder / 'task-preview.json', preview)
                proposal.update(archive=preflight['archivePath'], archiveSha256=preflight['archiveSha256'],
                                preflightSha256=materials.file_digest(folder / 'preflight.json'),
                                taskPreviewSha256=materials.file_digest(folder / 'task-preview.json'))
            # Catch changes during potentially slow validation before requesting approval.
            require(self.services.snapshot(self.state['number'], self.state['id']) == current,
                    'Classroom changed during validation; review and rebase before approval')
            shared.write(self.directory / 'evidence' / 'foundation.json', evidence)
            envelope = {'plan': proposal, 'sha256': fingerprint(proposal)}
            shared.write(folder / 'proposal.json', envelope)
            self.state.update(stage='prepared', proposalSha256=envelope['sha256'],
                              blocker=None,
                              root={'stage': 'prepared' if changes else 'not_requested'},
                              materials={'stage': 'prepared' if material_preview else 'not_requested'})
            self.save('prepared_awaiting_exact_approval')
            return envelope
        except (ValueError, OSError, shared.loader.DataLoadError) as error:
            self.state['stage'] = 'blocked'
            self.state['blocker'] = str(error) if isinstance(error, ValueError) else 'Provider or artifact preparation failed; inspect sanitized diagnostics'
            self.save('preparation_blocked_answers_retained')
            raise

    def revise(self, request=None, rebase=False):
        require(self.state['stage'] in {'draft', 'blocked', 'prepared'}, 'Submitted work cannot be revised or replayed')
        if self.state.get('proposalSha256'):
            invalidated_before_upload = (self.state.get('inactivationInvalidated') is True
                                         and self.state.get('root', {}).get('stage') == 'prepared')
            require(invalidated_before_upload or not (self.directory / 'artifacts' / ('approval-' + self.state['proposalSha256'] + '.json')).exists(),
                    'Recorded approval exists; resume/reconcile before revising')
        self.binding()
        if request is not None:
            self.state['request'] = request
        if rebase:
            self.state['baseline'] = self.services.snapshot(self.state['number'], self.state['id'])
        self.state.update(stage='draft', proposalSha256=None, blocker=None, inactivationInvalidated=False)
        self.save('proposal_invalidated_by_explicit_revision')

    def check_inactivation(self, plan):
        try:
            inactivation.revalidate(self, plan)
        except ValueError as error:
            # Keep the approval journal, but it cannot authorize a stale load.
            # This path runs before root_submission_started; attempted work stays immutable.
            if plan.get('inactivation') and self.state.get('root', {}).get('stage') == 'prepared':
                self.state.update(stage='blocked', blocker=str(error), inactivationInvalidated=True)
                self.save('inactivation_invalidated_before_upload')
            raise

    def approved_plan(self):
        envelope = shared.read(self.directory / 'artifacts/proposal.json')
        require(envelope['sha256'] == self.state['proposalSha256'] == fingerprint(envelope['plan']),
                'Proposal changed; exact approval is invalid')
        return envelope['plan']

    def submit(self, approved):
        self.binding()
        require(self.state['stage'] == 'prepared' and approved == self.state['proposalSha256'],
                'Approve the current exact proposal; a submitted or uncertain update cannot be replayed')
        plan = self.approved_plan()
        require(0 <= time.time() - plan['created'] <= 3600, 'Proposal expired; revise and prepare a fresh proposal before approval')
        self.check_inactivation(plan)
        folder = self.directory / 'artifacts'
        if plan.get('archive'):
            require(materials.file_digest(folder / 'preflight.json') == plan['preflightSha256']
                    and materials.file_digest(folder / 'task-preview.json') == plan['taskPreviewSha256'],
                    'Loader envelopes changed after approval')
            approved_task = shared.task_hook.approve_data_load_preview(shared.read(folder / 'task-preview.json'))
            checked = shared.task_hook.verify_approved_data_load_archive(approved_task, Path(plan['archive']))
            shared.write(folder / 'approved-task.json', checked['taskValidationEnvelope'])
        # New approval records are never overwritten; captured loader input stays immutable.
        with (folder / ('approval-' + approved + '.json')).open('x', encoding='utf-8') as stream:
            json.dump({'sha256': approved, 'at': datetime.now(timezone.utc).isoformat(), 'plan': plan}, stream)
        self.state['stage'] = 'approved'
        self.save('exact_proposal_approved')
        if plan.get('archive'):
            self.submit_root()
        return self.summary()

    def submit_root(self):
        step, folder = self.state['root'], self.directory / 'artifacts'
        require(step['stage'] == 'prepared' and self.state['stage'] == 'approved', 'Root write already attempted')
        plan = self.approved_plan()
        self.check_inactivation(plan)
        require(materials.file_digest(folder / 'preflight.json') == plan['preflightSha256']
                and materials.file_digest(folder / 'task-preview.json') == plan['taskPreviewSha256'],
                'Approved loader envelopes changed')
        shared.task_hook.require_live_receipt(folder / 'preflight.json')
        step['stage'] = 'submitting'
        self.save('root_submission_started')
        try:
            result = self.services.submit(folder / 'preflight.json', folder / 'approved-task.json')
            if result.get('ContentId'):
                step['contentId'] = result['ContentId']
            require(result.get('RequestId'), 'No accepted request ID; reconcile before any further write')
            step.update(stage='submitted', requestId=str(result['RequestId']), contentId=result.get('ContentId'))
            self.save('root_submission_accepted')
        except BaseException as error:
            step['stage'] = 'uncertain'
            # Retain only structured diagnostics: exception text and response bodies
            # can contain credentials or business data. Never authorize a replay.
            step['failure'] = {'exceptionType': type(error).__name__, 'automaticRetry': False}
            if isinstance(error, shared.loader.DataLoadError):
                step['failure'].update(stage=error.stage, httpStatus=error.http_status)
            if isinstance(error, shared.loader.DataLoadError) and error.content_id:
                step['contentId'] = error.content_id
            self.save('root_submission_uncertain')
            raise

    def summary(self):
        result = {k: self.state.get(k) for k in ('stage', 'number', 'root', 'materials', 'blocker')}
        assessment = self.state.get('inactivationAssessment') or {}
        if inactivation.is_inactivation_warning(assessment):
            result.update(warnings=assessment['warnings'], dependencyImpact='unverified')
        return result

    def resume(self, monitor=True, interval=30, timeout=1800):
        self.binding()
        require(1 <= interval <= 60 and timeout >= 0, 'Invalid bounded polling interval/timeout')
        if self.state['stage'] == 'prepared':
            approval_path = self.directory / 'artifacts' / ('approval-' + self.state['proposalSha256'] + '.json')
            if approval_path.exists():
                record = shared.read(approval_path)
                require(record['sha256'] == self.state['proposalSha256']
                        and record['plan'] == self.approved_plan(), 'Interrupted approval record mismatch')
                self.state['stage'] = 'approved'
                self.save('interrupted_approval_recovered')
        if self.state['stage'] not in {'approved', 'complete'}:
            return self.summary()
        plan = self.approved_plan()
        step = self.state['root']
        if step['stage'] == 'prepared':
            self.submit_root()
        if step['stage'] in {'submitting', 'uncertain'}:
            if not step.get('contentId'):
                return {**self.summary(), 'nextAction': 'reconcile_submission', 'automaticRetry': False}
            step.update(stage='submitted', requestId=step['contentId'])
            self.save('reconciling_known_content_id')
        started = time.monotonic()
        while step['stage'] == 'submitted':
            result = self.services.status(step['requestId'], self.directory / 'artifacts')
            datasets = result.get('dataSets', [])
            status = shared.report._overall_status(datasets)
            step['lastStatus'] = status
            if 'Failed' in status or 'Warning' in status or result.get('errorCount', 0):
                step['stage'] = 'failed'
            elif datasets and 'Succeeded' in status:
                # One selected classroom: zero loaded is never verification success.
                if (sum(int(d.get('ObjectLoadedCount') or 0) for d in datasets) == 1
                        and not any(int(d.get('ObjectErrorCount') or 0) for d in datasets)):
                    step['stage'] = 'succeeded'
                else:
                    step['stage'] = 'failed'
            shared.write(self.directory / 'artifacts/terminal.json', {'requestId': step['requestId'],
                         'status': status, 'dataSets': [{k: d.get(k) for k in ('DataSetId', 'DataSetStatus',
                         'ObjectLoadedCount', 'ObjectErrorCount')} for d in datasets]})
            self.save('root_status_observed')
            if step['stage'] != 'submitted' or not monitor or time.monotonic() - started >= timeout:
                break
            time.sleep(min(interval, max(0, timeout - (time.monotonic() - started))))
        if step['stage'] in {'succeeded', 'verification_failed'}:
            expected = plan.get('expected')
            if expected is None:
                # Resume older immutable proposals without rewriting their approval.
                expected = {k: v for k, v in self.state['baseline']['values'].items()
                            if k in FIELDS | IDENTITY | {'setId', 'setCode', 'SetId', 'SetCode'}}
                expected.update(plan['changes'])
            try:
                step['result'] = self.services.verify(expected, self.state['number'], self.state['id'])
                preservation = inactivation.verify_preservation(self, plan)
                if preservation is not None:
                    step['preservationVerification'] = preservation
                step['stage'] = 'verified'
                step.pop('verificationError', None)
                self.save('root_readback_verified')
            except (ValueError, OSError, shared.loader.DataLoadError) as error:
                if isinstance(error, inactivation.PreservationError):
                    step['preservationVerification'] = error.verification
                step.update(stage='verification_failed', verificationError=str(error) if isinstance(error, ValueError)
                            else 'Readback unavailable; reconcile without replay')
                self.save('root_readback_failed')
        if step['stage'] not in {'verified', 'not_requested'}:
            return {**self.summary(), 'automaticRetry': False, 'environment': self.state['environment'],
                    'elapsedSeconds': round(time.monotonic() - started, 1),
                    'nextAction': 'resume_status' if step['stage'] == 'submitted' else 'reconcile_failed_load'}
        child = self.state['materials']
        if child['stage'] == 'prepared':
            child['stage'] = 'executing'
            self.save('materials_execution_started')
            try:
                child['result'] = materials.execute_maintenance(self.services.client(), plan['materials'],
                    plan['materials']['sha256'], self.directory / 'materials-attempt.jsonl')
                child['stage'] = 'verified'
                self.save('materials_verified')
            except BaseException:
                child['stage'] = 'uncertain'
                self.save('materials_reconciliation_required')
                raise
        if child['stage'] in {'executing', 'uncertain'}:
            # Resume performs GET-only reconciliation, never reissues an attachment write.
            child['result'] = materials.reconcile_maintenance(self.services.client(), plan['materials'],
                                                            self.directory / 'materials-attempt.jsonl')
            if child['result']['status'] == 'verified':
                child['stage'] = 'verified'
                self.save('materials_reconciled')
        if child['stage'] in {'verified', 'not_requested'}:
            self.state['stage'] = 'complete'
            self.save('maintenance_complete')
        return self.summary()


def initialize(args):
    directory, project = args.run_dir.resolve(), args.project.resolve()
    shared.require_maintenance_directory(directory, project, getattr(args, 'private_runtime_root', None))
    binding = shared.require_project_runbook(project)
    require(binding['serverUrl'] == args.target.rstrip('/'), 'Run Book environment mismatch')
    request = shared.read(args.request)
    state = {'schemaVersion': 1, 'runId': directory.name, 'project': str(project), 'binding': binding,
             'target': args.target.rstrip('/'), 'environment': args.environment,
             'properties': str(args.properties.resolve()), 'tokenCache': shared.token_cache_reference(args.token_cache),
             'python': str(Path(sys.executable).resolve()), 'principal': args.principal,
             'request': request, 'number': args.number, 'id': args.id, 'stage': 'draft'}
    services = Services(state, directory)
    services.config()
    services.check_principal(args.principal)
    baseline = services.snapshot(args.number, args.id)
    state.update(baseline=baseline, id=str(baseline['values']['classroomId']), details=services.details(baseline))
    directory.mkdir(parents=True)
    (directory / 'evidence').mkdir()
    (directory / 'run.properties').write_text('runID=' + binding['workerJourneyId'] + '\n', encoding='utf-8')
    shared.write(directory / 'checkpoint.json', state)
    Maintenance(directory).save('existing_classroom_selected')
    return {'runId': state['runId'], 'requestFingerprint': fingerprint(request), 'baseline': baseline}


def main(argv=None):
    configure_console_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-dir', required=True, type=Path)
    commands = parser.add_subparsers(dest='command', required=True)
    init = commands.add_parser('init')
    init.add_argument('--private-runtime-root', type=Path)
    for field in ('project', 'properties', 'token-cache', 'request'):
        init.add_argument('--' + field, type=Path, required=True)
    for field in ('environment', 'target', 'principal', 'number'):
        init.add_argument('--' + field, required=True)
    init.add_argument('--id')
    prepare = commands.add_parser('prepare')
    prepare.add_argument('--interactive-session', action='store_true', help='Keep this process open for exact-preview approval')
    for field in ('context', 'assessment', 'evidence-root'):
        prepare.add_argument('--' + field, required=True, type=Path)
    revise = commands.add_parser('revise')
    revise.add_argument('--request', type=Path)
    revise.add_argument('--rebase', action='store_true')
    submit = commands.add_parser('submit')
    submit.add_argument('--approve-sha256', required=True)
    submit.add_argument('--submit-only', action='store_true')
    resume = commands.add_parser('resume')
    resume.add_argument('--once', action='store_true')
    resume.add_argument('--interval', type=int, default=30)
    resume.add_argument('--timeout', type=int, default=1800)
    search = commands.add_parser('search')
    search.add_argument('--term', required=True)
    search.add_argument('--number', action='store_true')
    args = parser.parse_args(argv)
    try:
        if args.command == 'init':
            result = initialize(args)
        else:
            with shared.exclusive(args.run_dir):
                flow = Maintenance(args.run_dir)
                if args.command == 'prepare':
                    result = flow.prepare(args.context, args.assessment, args.evidence_root)
                    if args.interactive_session and result.get('sha256'):
                        shared.task_hook.serve(flow, result)
                        return 0
                elif args.command == 'revise':
                    flow.revise(shared.read(args.request) if args.request else None, args.rebase)
                    result = flow.summary()
                elif args.command == 'submit':
                    result = flow.submit(args.approve_sha256)
                    if not args.submit_only:
                        result = flow.resume()
                elif args.command == 'search':
                    flow.binding()
                    rows = flow.services.search(args.term, number=args.number)
                    result = [{k: r.get(k) for k in ('classroomId', 'classroomNumber', 'classroomTitle',
                                                   'locationId', 'classroomStatus')} for r in rows]
                else:
                    result = flow.resume(not args.once, args.interval, args.timeout)
        print(json.dumps(result, indent=2))
        if isinstance(result, dict) and (result.get('stage') == 'blocked'
                or (result.get('root') or {}).get('stage') in {'failed', 'uncertain', 'submitting'}
                or (result.get('materials') or {}).get('stage') in {'uncertain', 'executing'}):
            return 1
        return 0
    except ValueError as error:
        print('Classroom maintenance blocked: ' + str(error), file=sys.stderr)
        return 1
    except (OSError, KeyError, TypeError, RuntimeError, shared.loader.DataLoadError):
        print('Classroom maintenance blocked or unverified. Retain checkpoint and inspect evidence; never replay uncertain writes.', file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
