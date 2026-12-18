"""Existing supplier PATCH through core Data Loader; exact approval and no replay."""
import argparse
from learning_resources_console import configure_console_output
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sys
import time
import zipfile

import classroom_maintenance as maintenance
import classroom_workflow as shared
import contact_search
import related_materials as materials
import supplier_update_intake as intake
import resource_inactivation as inactivation
import supplier_search

require = intake.require
fingerprint = shared.prerequisite_gate.foundation.fingerprint
RESOURCE = 'learningTrainingSuppliers'
API = materials.API + RESOURCE
IDENTITY = {'trainingSupplierId', 'trainingSupplierNumber'}
FIELDS = set(intake.FIELDS.values())
PRESERVE = IDENTITY | FIELDS | {'trainingSupplierStatus', 'setId', 'setCode', 'SetId', 'SetCode'}
CAPABILITY = Path(__file__).resolve().parents[1] / 'references/supplier-clear-capability.json'
RULES = ('ora_input_validation.md', 'ora_reference_lookups.md', 'ora_dependency_readiness.md',
         'ora_design_enforcement.md')


class SelectionRequired(ValueError):
    def __init__(self, message, candidates):
        super().__init__(message)
        self.candidates = candidates


def select(rows, target):
    keys = {'number': 'trainingSupplierNumber', 'id': 'trainingSupplierId', 'name': 'trainingSupplierTitle'}
    matches = [r for r in rows if all(str(r.get(keys[k], '')).strip().casefold() == v.casefold()
                                    for k, v in target.items())]
    if len(matches) != 1:
        raise SelectionRequired('Select exactly one accessible existing supplier; no create on a miss',
                                [{k: r.get(k) for k in (*IDENTITY, 'trainingSupplierTitle', 'trainingSupplierStatus')}
                                 for r in matches])
    row = matches[0]
    require(re.fullmatch(r'[1-9][0-9]*', str(row.get('trainingSupplierId', '')))
            and row.get('trainingSupplierNumber'), 'Supplier identity is incomplete')
    return row


def snapshot_values(row):
    require(all(k in row for k in IDENTITY | FIELDS | {'trainingSupplierStatus'}),
            'Supplier readback omitted core fields; missing is not null')
    return {k: row[k] for k in sorted(PRESERVE | {'LastUpdateDate', 'lastUpdateDate'}) if k in row}


def normalize_changes(request, before, metadata, resolve_contact):
    request = intake.normalize(request)
    require({'GET', 'PATCH'} <= {a.get('method') for a in metadata.get('item', {}).get('actions', [])},
            'Live supplier metadata must advertise GET and PATCH')
    attrs = {a['name']: a for a in metadata.get('attributes', [])}
    changes, references = {}, {}
    for field, spec in request['changes'].items():
        key, action = intake.FIELDS[field], spec['action']
        attr = attrs.get(key, {})
        require(attr.get('updatable') is True and attr.get('allowChanges') == 'always',
                'Field is not mutable in live metadata: ' + key)
        value = None if action == 'clear' else spec['value']
        if field == 'status' and value != before.get(key):
            require(before.get(key) in inactivation.STATUSES, 'Supplier current status is unverified')
        if value is not None and field == 'contact':
            contact = resolve_contact(value)
            value = str(contact['PersonId'])
            require(re.fullmatch(r'[1-9][0-9]*', value), 'Contact must resolve to an accessible person ID')
            references['contact'] = contact
        if value is not None and attr.get('maxLength'):
            require(len(value) <= int(attr['maxLength']), 'Value exceeds live field length: ' + key)
        require(key in before, 'Missing baseline field: ' + key)
        if before[key] != value:
            changes[key] = value
    return changes, references


def wire_values(before, changes, target, *, probe=False):
    """Null is never implicit. Probe is a separately approved, fixed-target test only."""
    capability = shared.read(CAPABILITY)
    if any(v is None for v in changes.values()):
        verified = (capability.get('status') == 'verified' and capability.get('target') == target
                    and capability.get('encoding') == 'empty-dat-cell'
                    and {k for k, v in changes.items() if v is None} <= set(capability.get('verifiedFields', [])))
        candidate = (probe and all(capability.get(k) for k in
                         ('probeTarget', 'probeSupplierId', 'probeSupplierNumber'))
                     and capability.get('candidateStatus') != 'rejected'
                     and capability.get('candidateEncoding') == 'empty-dat-cell'
                     and target == capability.get('probeTarget')
                     and str(before['trainingSupplierId']) == capability.get('probeSupplierId')
                     and before['trainingSupplierNumber'] == capability.get('probeSupplierNumber'))
        require(verified or candidate, 'Clearing is blocked: supplier loader null encoding is not verified for this target')
    return {'trainingSupplierId': str(before['trainingSupplierId']),
            'trainingSupplierNumber': before['trainingSupplierNumber'], 'RestAction': 'PATCH',
            **{k: '' if v is None else str(v) for k, v in changes.items()}}


def validate_archive(path, expected):
    require(expected.get('RestAction') == 'PATCH' and IDENTITY <= set(expected)
            and not set(expected) - (IDENTITY | FIELDS | {'RestAction'}), 'Invalid supplier PATCH fields')
    require(re.fullmatch(r'[1-9][0-9]*', expected['trainingSupplierId'])
            and expected['trainingSupplierNumber'], 'Invalid supplier routing keys')
    members = shared.task_hook.archive_lines(path)
    require(list(members) == [RESOURCE + '.dat'], 'Only one resource DAT is allowed')
    lines = members[RESOURCE + '.dat']
    require(len(lines) == 2, 'Only one metadata line and one PATCH row are allowed')
    header, values = (line.split('|') for line in lines)
    require(header[:2] == ['METADATA', RESOURCE] and values[:2] == ['MERGE', RESOURCE], 'Only MERGE/PATCH is allowed')
    require(len(header) == len(values) and len(set(header[2:])) == len(header[2:]), 'Invalid DAT columns')
    require(dict(zip(header[2:], values[2:])) == expected, 'Archive differs from selected target or approved changes')


class ReadClient(materials.Client):
    """Use the core authenticated network route for supplier reads only."""
    def request(self, method, path, body=None, binary=False):
        require(method == 'GET' and body is None and not binary, 'Supplier read client accepts GET only')
        require(path.startswith(API), 'Request is outside the supplier API')
        url = self.origin + path
        materials.validate_destination(url, self.origin)
        return shared.transport.get_json(url, self.config['auth'], stage='supplier-maintenance-read')


class Services(shared.CoreServices):
    def client(self):
        return ReadClient(self.config())

    def search(self, target):
        # Complete paging, then exact matching. Never equate a failed read with zero matches.
        kind = next(k for k in ('number', 'id', 'name') if target.get(k))
        return select(self.collection(API, supplier_search.query(kind, target[kind]), include_links=True), target)

    def snapshot(self, number, identifier):
        row = self.search({'number': number, 'id': str(identifier)})
        client = self.client()
        path = materials.link_path(client, row, 'self', API + '/')
        require('/' not in path[len(API) + 1:], 'Invalid supplier item path')
        item = client.request('GET', path)
        require(str(item.get('trainingSupplierId')) == str(identifier)
                and item.get('trainingSupplierNumber') == number, 'Supplier finder and item identity differ')
        return {'values': snapshot_values(item), 'path': path}

    def metadata(self):
        return self.client().request('GET', API + '/describe')['Resources'][RESOURCE]

    def status_metadata(self):
        config = self.config()
        return shared.transport.get_json(config['host'] + API + '/describe', config['auth'],
            stage='supplier-status-describe', framework_version=4)['Resources'][RESOURCE]

    def resolve_contact(self, text):
        query = contact_search.search_query(text)
        query.pop('offset')
        query.pop('limit')
        rows = self.collection(contact_search.ENDPOINT, query)
        exact = [r for r in rows if any(str(r.get(k, '')).casefold() == text.casefold()
                                       for k in ('PersonId', 'PersonNumber', 'DisplayName', 'WorkEmailAddress'))]
        # Finder may not search the internal PersonId. Resolve by ID explicitly when needed.
        if not exact and text.isdigit():
            exact = self.collection(contact_search.ENDPOINT, {'q': 'PersonId=' + text, 'fields': contact_search.FIELDS})
            exact = [r for r in exact if str(r.get('PersonId')) == text]
        if len(exact) != 1:
            raise SelectionRequired('Contact must resolve uniquely; select a returned person number or ID',
                                    [{k: r.get(k) for k in ('PersonId', 'PersonNumber', 'DisplayName')} for r in rows])
        require(exact[0].get('PersonId') and exact[0].get('PersonNumber'), 'Incomplete contact identity')
        return {k: exact[0].get(k) for k in ('PersonId', 'PersonNumber', 'DisplayName')}

    def verify(self, expected, number, identifier):
        actual = self.snapshot(number, identifier)['values']
        require(all(k in actual and actual[k] == v for k, v in expected.items()),
                'Supplier readback mismatch; preserve the load result and reconcile without retry')
        return actual


class Maintenance(maintenance.Maintenance):
    """Reuse immutable approval/submission; supplier preparation and readback are explicit."""
    def __init__(self, directory, services=None):
        self.directory = Path(directory).resolve()
        self.state = shared.read(self.directory / 'checkpoint.json')
        self.services = services or Services(self.state, self.directory)

    def save(self, event):
        shared.write(self.directory / 'checkpoint.json', self.state)
        with (self.directory / 'events.jsonl').open('a', encoding='utf-8') as out:
            out.write(json.dumps({'at': datetime.now(timezone.utc).isoformat(), 'event': event,
                                  'stage': self.state['stage']}) + '\n')
            out.flush()
            os.fsync(out.fileno())

    def foundations(self, context, assessment, evidence_root, delivery):
        context, assessment, delivery = (shared.read(p) for p in (context, assessment, delivery))
        require(context['target'] == self.state['target'] and context['runId'] == self.state['runId']
                and context['requestFingerprint'] == fingerprint(self.state['request']), 'Foundation binding mismatch')
        shared.prerequisite_gate.check(context, assessment, evidence_root, RESOURCE, delivery=delivery)
        require(shared.prerequisite_gate.foundation.evaluate(context, assessment, evidence_root)['status'] == 'assessed',
                'Complete current access and foundation evidence is required')
        obs = [o for o in assessment['observations'] if o['dependency'] == 'functional_access']
        require(obs, 'Missing functional access evidence')
        for o in obs:
            evidence = shared.read(Path(evidence_root) / o['evidenceRefs'][0]['path'])
            require(evidence['principal']['userName'] == self.state['principal'], 'Access principal mismatch')
        paths = shared.prerequisite_gate.foundation.verify_evidence(delivery['evidenceRefs'], Path(evidence_root).resolve())
        # Receipt must refer to the update template, not a prior creation workbook.
        workbook = shared.workbook._read_workbook(paths[0])
        require(intake.SHEET in workbook.sheetnames and tuple(workbook.sheet(intake.SHEET).rows[0]) in (intake.HEADERS, intake.LEGACY_HEADERS),
                'Deliver the supplier update template')
        return {'context': context, 'assessment': assessment, 'delivery': delivery}

    def prepare(self, context, assessment, evidence_root, delivery, *, probe=False):
        self.binding()
        require(self.state['stage'] in {'draft', 'blocked'}, 'Revise explicitly; approved or submitted work cannot be replaced')
        try:
            evidence = self.foundations(context, assessment, evidence_root, delivery)
            request = intake.normalize(self.state['request'])
            current = self.services.snapshot(self.state['number'], self.state['id'])
            require(current == self.state['baseline'], 'Supplier changed since selection; review and explicitly rebase')
            # The selected identity remains bound even if a caller revises the target in a draft.
            select([current['values']], request['target'])
            metadata = self.services.metadata()
            changes, references = normalize_changes(request, current['values'], metadata,
                                                    self.services.resolve_contact)
            require(changes.get('trainingSupplierStatus') != 'ORA_INACTIVE'
                    or set(changes) == {'trainingSupplierStatus'},
                    'Supplier inactivation is status-only; prepare other field changes separately')
            if not changes:
                self.state.pop('inactivationAssessment', None)
                self.state.update(stage='no_changes', root={'stage': 'not_requested'}, blocker=None)
                self.save('no_changes_needed')
                return {'status': 'no_changes', 'message': 'No changes needed', 'number': self.state['number']}
            values = wire_values(current['values'], changes, self.state['target'], probe=probe)
            impact = inactivation.prepare(self, RESOURCE, current, metadata, changes)
            if changes.get('trainingSupplierStatus') == 'ORA_ACTIVE':
                require('ORA_ACTIVE' in inactivation.status_codes(self.services, RESOURCE, current, metadata),
                        'Active is not confirmed by the live supplier Status LOV')
            folder = self.directory / 'artifacts'
            folder.mkdir(exist_ok=True)
            expected = {k: v for k, v in current['values'].items() if k in PRESERVE}
            expected.update(changes)
            proposal = {'version': self.state.get('version', 0) + 1, 'operation': 'update',
                        'environment': self.state['environment'], 'target': self.state['target'],
                        'identity': {k: current['values'][k] for k in sorted(IDENTITY)},
                        'before': {k: current['values'][k] for k in changes}, 'changes': changes,
                        'expected': expected, 'references': references, 'requestFingerprint': fingerprint(request),
                        'clearEncodingProbe': probe, 'created': time.time(),
                        'concurrency': 'Preapproval comparison only; no verified atomic revision precondition'}
            if impact:
                proposal['inactivation'] = impact
            source = folder / (RESOURCE + '.dat')
            source.write_text('METADATA|' + RESOURCE + '|' + '|'.join(values) + '\nMERGE|' + RESOURCE
                              + '|' + '|'.join(values.values()) + '\n', encoding='utf-8')
            preflight = self.services.preflight('supplier', source, folder)
            validate_archive(preflight['archivePath'], values)
            task_context = Path(self.state['project']) / shared.classroom_dependencies.CURRENT / 'task-context.json'
            tasks = [t for t in shared.read(task_context)['tasks'] if t['task_code'] == 'CUSTOM_MANAGE_TRAINING_SUPPLIERS']
            require(len(tasks) == 1, 'Canonical supplier task is missing or ambiguous')
            preview = shared.task_hook.build_data_load_preview({'taskContextPath': str(task_context),
                'taskName': 'Manage Training Suppliers', 'sequence': tasks[0]['sequence'],
                'ruleResults': [{'source': r, 'status': 'passed', 'issues': [], 'changes': []} for r in RULES],
                'finalData': {**proposal, 'archiveSha256': preflight['archiveSha256'],
                              'archivePath': preflight['archivePath'], 'host': self.state['target'],
                              'businessObject': RESOURCE, 'rows': [values]}})
            shared.write(folder / 'task-preview.json', preview)
            proposal.update(archive=preflight['archivePath'], archiveSha256=preflight['archiveSha256'],
                            preflightSha256=materials.file_digest(folder / 'preflight.json'),
                            taskPreviewSha256=materials.file_digest(folder / 'task-preview.json'))
            require(self.services.snapshot(self.state['number'], self.state['id']) == current,
                    'Supplier changed during validation; rebase before approval')
            shared.write(self.directory / 'evidence/foundation.json', evidence)
            envelope = {'plan': proposal, 'sha256': fingerprint(proposal)}
            shared.write(folder / 'proposal.json', envelope)
            self.state.update(stage='prepared', proposalSha256=envelope['sha256'], version=proposal['version'],
                              blocker=None, root={'stage': 'prepared'})
            self.save('prepared_awaiting_exact_approval')
            return envelope
        except (ValueError, OSError, shared.loader.DataLoadError) as error:
            self.state.update(stage='blocked', blocker=str(error) if isinstance(error, ValueError)
                              else 'Provider or artifact preparation failed; inspect sanitized diagnostics')
            self.save('preparation_blocked_answers_retained')
            raise

    def summary(self):
        result = {k: self.state.get(k) for k in ('stage', 'number', 'root', 'blocker')}
        assessment = self.state.get('inactivationAssessment') or {}
        if inactivation.is_inactivation_warning(assessment):
            result.update(warnings=assessment['warnings'], dependencyImpact='unverified')
        return result

    def approved_plan(self):
        envelope = shared.read(self.directory / 'artifacts/proposal.json')
        require(envelope['sha256'] == self.state['proposalSha256'] == fingerprint(envelope['plan']),
                'Proposal changed; exact approval is invalid')
        plan = envelope['plan']
        require(plan['target'] == self.state['target'] and plan['environment'] == self.state['environment']
                and str(plan['identity']['trainingSupplierId']) == self.state['id']
                and plan['identity']['trainingSupplierNumber'] == self.state['number']
                and plan['requestFingerprint'] == fingerprint(intake.normalize(self.state['request'])),
                'Approved proposal no longer matches the retained target or request')
        return plan

    def resume(self, monitor=True, interval=15, timeout=1800):
        self.binding()
        require(1 <= interval <= 60 and timeout >= 0, 'Invalid polling interval/timeout')
        if self.state['stage'] == 'prepared':
            approval = self.directory / 'artifacts' / ('approval-' + self.state['proposalSha256'] + '.json')
            if approval.exists():
                record = shared.read(approval)
                require(record['sha256'] == self.state['proposalSha256'] and record['plan'] == self.approved_plan(),
                        'Interrupted approval record mismatch')
                self.state['stage'] = 'approved'
                self.save('interrupted_approval_recovered')
        if self.state['stage'] != 'approved':
            return self.summary()
        plan, step = self.approved_plan(), self.state['root']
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
            raw = ' '.join(str(d.get('DataSetStatus', '')).upper() for d in datasets)
            if 'CANCEL' in raw:
                step['stage'] = 'cancelled'
            elif any(s in status for s in ('Failed', 'Warning')) or result.get('errorCount', 0):
                step['stage'] = 'failed'
            elif datasets and 'Succeeded' in status:
                step['stage'] = ('succeeded' if sum(int(d.get('ObjectLoadedCount') or 0) for d in datasets) == 1
                                 and not any(int(d.get('ObjectErrorCount') or 0) for d in datasets) else 'failed')
            shared.write(self.directory / 'artifacts/load-status.json', {'requestId': step['requestId'],
                         'status': status, 'dataSets': datasets, 'errorCount': result.get('errorCount', 0)})
            self.save('root_status_observed')
            if step['stage'] != 'submitted' or not monitor or time.monotonic() - started >= timeout:
                break
            time.sleep(min(interval, max(0, timeout - (time.monotonic() - started))))
        if step['stage'] in {'succeeded', 'verification_failed', 'failed', 'cancelled'}:
            try:
                step['result'] = self.services.verify(plan['expected'], self.state['number'], self.state['id'])
                preservation = inactivation.verify_preservation(self, plan)
                if preservation is not None:
                    step['preservationVerification'] = preservation
                shared.write(self.directory / 'artifacts/readback.json', step['result'])
                if step['stage'] in {'succeeded', 'verification_failed'}:
                    step['stage'] = 'verified'
            except (ValueError, OSError, shared.loader.DataLoadError) as error:
                if isinstance(error, inactivation.PreservationError):
                    step['preservationVerification'] = error.verification
                step['verificationError'] = str(error) if isinstance(error, ValueError) else 'Readback unavailable'
                if step['stage'] in {'succeeded', 'verification_failed'}:
                    step['stage'] = 'verification_failed'
            self.save('root_readback_checked')
        if step['stage'] == 'verified':
            self.state['stage'] = 'complete'
            self.save('maintenance_complete')
        return {**self.summary(), 'automaticRetry': False,
                'nextAction': 'done' if step['stage'] == 'verified' else
                              'resume_status' if step['stage'] == 'submitted' else 'reconcile_load'}


def initialize(args):
    directory, project = args.run_dir.resolve(), args.project.resolve()
    shared.require_maintenance_directory(directory, project, getattr(args, 'private_runtime_root', None))
    binding = shared.require_project_runbook(project)
    require(binding['serverUrl'] == args.target.rstrip('/'), 'Run Book environment mismatch')
    request = intake.parse(args.request) if args.request.suffix.lower() == '.xlsx' else intake.normalize(shared.read(args.request))
    state = {'schemaVersion': 1, 'runId': directory.name, 'project': str(project), 'binding': binding,
             'target': args.target.rstrip('/'), 'environment': args.environment,
             'properties': str(args.properties.resolve()), 'tokenCache': shared.token_cache_reference(args.token_cache),
             'python': str(Path(sys.executable).resolve()), 'principal': args.principal,
             'request': request, 'stage': 'draft'}
    services = Services(state, directory)
    services.config()
    services.check_principal(args.principal)
    selected = services.search(request['target'])
    state.update(number=selected['trainingSupplierNumber'], id=str(selected['trainingSupplierId']))
    state['baseline'] = services.snapshot(state['number'], state['id'])
    directory.mkdir(parents=True)
    (directory / 'evidence').mkdir()
    (directory / 'run.properties').write_text('runID=' + binding['workerJourneyId'] + '\n', encoding='utf-8')
    shared.write(directory / 'checkpoint.json', state)
    Maintenance(directory).save('existing_supplier_selected')
    return {'runId': state['runId'], 'requestFingerprint': fingerprint(request), 'baseline': state['baseline']}


def main(argv=None):
    configure_console_output()
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run-dir', required=True, type=Path)
    commands = p.add_subparsers(dest='command', required=True)
    init = commands.add_parser('init')
    init.add_argument('--private-runtime-root', type=Path)
    for field in ('project', 'properties', 'token-cache', 'request'):
        init.add_argument('--' + field, type=Path, required=True)
    for field in ('environment', 'target', 'principal'):
        init.add_argument('--' + field, required=True)
    prepare = commands.add_parser('prepare')
    prepare.add_argument('--interactive-session', action='store_true', help='Keep this process open for exact-preview approval')
    for field in ('context', 'assessment', 'evidence-root', 'delivery'):
        prepare.add_argument('--' + field, type=Path, required=True)
    prepare.add_argument('--probe-clear-encoding', action='store_true', help='Explicitly configured test target only; still requires exact archive approval')
    revise = commands.add_parser('revise')
    revise.add_argument('--request', type=Path)
    revise.add_argument('--rebase', action='store_true')
    submit = commands.add_parser('submit')
    submit.add_argument('--approve-sha256', required=True)
    resume = commands.add_parser('resume')
    resume.add_argument('--once', action='store_true')
    resume.add_argument('--interval', type=int, default=15)
    resume.add_argument('--timeout', type=int, default=1800)
    args = p.parse_args(argv)
    try:
        if args.command == 'init':
            result = initialize(args)
        else:
            with shared.exclusive(args.run_dir):
                flow = Maintenance(args.run_dir)
                if args.command == 'prepare':
                    result = flow.prepare(args.context, args.assessment, args.evidence_root, args.delivery,
                                          probe=args.probe_clear_encoding)
                    if args.interactive_session and result.get('sha256'):
                        shared.task_hook.serve(flow, result)
                        return 0
                elif args.command == 'revise':
                    request = intake.normalize(shared.read(args.request)) if args.request else None
                    flow.revise(request, args.rebase)
                    result = flow.summary()
                elif args.command == 'submit':
                    result = flow.submit(args.approve_sha256)
                else:
                    result = flow.resume(not args.once, args.interval, args.timeout)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except SelectionRequired as e:
        print(json.dumps({'status': 'selection_required', 'message': str(e), 'candidates': e.candidates}))
        return 1
    except (ValueError, OSError, shared.loader.DataLoadError) as e:
        print(json.dumps({'status': 'blocked', 'message': str(e) if isinstance(e, ValueError) else
                          'Provider or artifact error; inspect local diagnostics', 'automaticRetry': False}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
