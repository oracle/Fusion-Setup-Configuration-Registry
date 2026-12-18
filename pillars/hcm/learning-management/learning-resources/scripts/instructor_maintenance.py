"""Existing Instructor maintenance over core Data Loader, never a direct writer.

Supplier replacement and validated status transitions. Inactivation additionally
requires the shared qualified dependency assessment. Person changes, DFF updates,
clears and provider-account writes remain separate or unsupported.
"""
import argparse
from learning_resources_console import configure_console_output
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import sys
import time
import urllib.parse
import zipfile

import classroom_workflow as shared
import related_materials as materials
import supplier_maintenance as common
import instructor_update_intake as intake
import resource_inactivation as inactivation

require = intake.require
fingerprint = shared.prerequisite_gate.foundation.fingerprint
RESOURCE = 'learningInstructors'
API = materials.API + RESOURCE
IDENTITY = {'instructorId', 'instructorNumber', 'personId'}
FIELDS = set(intake.FIELDS.values())
PRESERVE = IDENTITY | FIELDS | {'setId', 'setCode', 'SetId', 'SetCode'}
RULES = ('ora_input_validation.md', 'ora_reference_lookups.md',
         'ora_dependency_readiness.md', 'ora_design_enforcement.md', 'ora_error_handling.md')
PERSON_FINDER = ('findByWord;AssignmentType=E C N,PrimaryAssignmentOnly=true,'
                 'AssignmentStatusType=ACTIVE SUSPENDED,DataSecurityPrivilege=PublicPerson,'
                 'FilterAttributes=DisplayName PersonNumber DepartmentName')


class SelectionRequired(common.SelectionRequired):
    pass


def select(rows, target):
    target = intake.normalize({'operation': 'update', 'target': target, 'changes': {}})['target']
    keys = {'number': 'instructorNumber', 'id': 'instructorId', 'personId': 'personId'}
    matches = [row for row in rows if all(str(row.get(keys[key], '')) == value for key, value in target.items())]
    if len(matches) != 1:
        raise SelectionRequired('Select exactly one accessible existing instructor; never create on a miss',
                                [{k: row.get(k) for k in (*IDENTITY, 'personDisplayName', 'instructorStatus')}
                                 for row in matches])
    row = matches[0]
    require(all(re.fullmatch(r'[1-9][0-9]*', str(row.get(k, ''))) for k in ('instructorId', 'personId'))
            and isinstance(row.get('instructorNumber'), str)
            and re.fullmatch(r'[A-Za-z0-9_-]+', row['instructorNumber']), 'Incomplete or unsafe instructor identity')
    return row


def snapshot_values(item):
    require(IDENTITY | FIELDS <= set(item), 'Instructor item omitted core fields; missing is not null')
    return {key: item[key] for key in sorted(PRESERVE | {'LastUpdateDate', 'lastUpdateDate'}) if key in item}


def dff_values(rows):
    """Compare business values, not changing ADF hypermedia/ETag annotations."""
    require(isinstance(rows, list) and all(isinstance(row, dict) for row in rows), 'Incomplete DFF readback')
    return [{k: v for k, v in row.items() if k not in {'@context', 'links'}} for row in rows]


def resolve_supplier(value, rows):
    keys = ('trainingSupplierId', 'trainingSupplierNumber', 'trainingSupplierTitle')
    matches = [r for r in rows if any(str(r.get(k, '')).casefold() == value.casefold() for k in keys)]
    if len(matches) != 1:
        raise SelectionRequired('Select one exact accessible Training Supplier by returned number or ID',
                                [{k: r.get(k) for k in ('trainingSupplierId', 'trainingSupplierNumber',
                                  'trainingSupplierTitle', 'trainingSupplierStatus')} for r in matches])
    found = matches[0]
    require(found.get('trainingSupplierStatus') == 'ORA_ACTIVE', 'Training Supplier must be Active')
    require(re.fullmatch(r'[1-9][0-9]*', str(found.get('trainingSupplierId', '')))
            and found.get('trainingSupplierNumber'), 'Incomplete supplier identity')
    return {k: found.get(k) for k in ('trainingSupplierId', 'trainingSupplierNumber',
                                    'trainingSupplierTitle', 'trainingSupplierStatus')}


def normalize_changes(request, before, metadata, supplier_resolver, status_codes):
    request = intake.normalize(request)
    require({'GET', 'PATCH'} <= {a.get('method') for a in metadata.get('item', {}).get('actions', [])},
            'Live instructor metadata must advertise GET and PATCH')
    attrs = {a['name']: a for a in metadata.get('attributes', [])}
    changes, refs = {}, {}
    for field, spec in request['changes'].items():
        require(spec['action'] != 'clear', 'Clearing is blocked: instructor loader null encoding is unverified')
        key, value = intake.FIELDS[field], spec['value']
        attr = attrs.get(key, {})
        require(attr.get('updatable') is True and attr.get('allowChanges') == 'always',
                'Field is not mutable in live metadata: ' + key)
        require(key in before, 'Current value unavailable: ' + key)
        if field == 'supplier':
            selected = supplier_resolver(value)
            value = str(selected['trainingSupplierId'])
            refs['supplier'] = selected
        elif value != before[key]:
            require(value in inactivation.STATUSES and before[key] in inactivation.STATUSES,
                    'Instructor status transition requires verified Active/Inactive values')
            require(value in status_codes(), 'Requested instructor status is not confirmed by the current Status LOV')
        if attr.get('maxLength'):
            require(len(value) <= int(attr['maxLength']), 'Value exceeds live field length: ' + key)
        if before[key] != value:
            changes[key] = value
    return changes, refs


def wire_values(before, changes):
    require(changes and set(changes) <= FIELDS, 'Only supported effective changes may be loaded')
    require(all(isinstance(v, str) and v and not any(c in v for c in ('|', '\n', '\r', '\x00'))
                for v in changes.values()), 'Invalid PATCH value; clearing is not enabled')
    if 'trainingSupplierId' in changes:
        require(re.fullmatch(r'[1-9][0-9]*', changes['trainingSupplierId']), 'Invalid supplier ID')
    if 'instructorStatus' in changes:
        require(changes['instructorStatus'] in inactivation.STATUSES, 'Unsupported instructor status')
    return {'instructorId': str(before['instructorId']), 'instructorNumber': before['instructorNumber'],
            'RestAction': 'PATCH', **changes}


def validate_archive(path, expected):
    require(expected.get('RestAction') == 'PATCH' and {'instructorId', 'instructorNumber'} <= set(expected)
            and bool(set(expected) & FIELDS) and not set(expected) - (FIELDS | {'instructorId', 'instructorNumber', 'RestAction'}),
            'Invalid instructor PATCH fields or missing routing keys')
    intake.normalize({'operation': 'update', 'target': {'number': expected['instructorNumber'], 'id': expected['instructorId']}, 'changes': {}})
    if 'trainingSupplierId' in expected:
        require(re.fullmatch(r'[1-9][0-9]*', expected['trainingSupplierId']), 'Invalid supplier ID')
    if 'instructorStatus' in expected:
        require(expected['instructorStatus'] in inactivation.STATUSES, 'Unsupported instructor status')
    members = shared.task_hook.archive_lines(path)
    require(list(members) == [RESOURCE + '.dat'], 'Only one resource DAT is allowed')
    lines = members[RESOURCE + '.dat']
    require(len(lines) == 2, 'Require one metadata line and one PATCH row')
    header, values = (line.split('|') for line in lines)
    require(header[:2] == ['METADATA', RESOURCE] and values[:2] == ['MERGE', RESOURCE], 'Only MERGE/PATCH is allowed')
    require(len(header) == len(values) and len(set(header[2:])) == len(header[2:]), 'Invalid DAT columns')
    require(dict(zip(header[2:], values[2:])) == expected, 'Archive differs from exact approved instructor changes')


ACTIVE_DIRECTORY_FIELDS = ('instructorId', 'instructorNumber', 'personId', 'personDisplayName',
                           'personNumber', 'instructorStatus', 'trainingSupplierId',
                           'trainingSupplierName', 'trainingSupplierNumber')


def active_page(rows, *, target, environment, principal, term='', offset=0, page_size=10):
    """Filter existing instructor records, never a person LOV or invented resource."""
    require(isinstance(term, str) and len(term) <= 200 and not any(ord(c) < 32 for c in term),
            'Use a readable instructor name or number search of at most 200 characters')
    require(type(offset) is int and offset >= 0 and type(page_size) is int and 1 <= page_size <= 10,
            'Use a nonnegative offset and page size from 1 to 10')
    require(all(isinstance(v, str) and v for v in (target, environment, principal)), 'Missing verified directory context')
    query, active, seen = term.strip().casefold(), [], {}
    for row in rows:
        require(isinstance(row, dict) and isinstance(row.get('instructorStatus'), str)
                and row['instructorStatus'], 'Incomplete instructor list: Status unavailable')
        if row['instructorStatus'] != 'ORA_ACTIVE':
            continue
        selected = select([row], {'number': row.get('instructorNumber'), 'id': str(row.get('instructorId', ''))})
        record = {key: selected[key] for key in ACTIVE_DIRECTORY_FIELDS if key in selected}
        key = str(record['instructorId'])
        if key in seen:
            require(seen[key] == record, 'Conflicting duplicate instructor identity; refine using exact instructor number')
            continue
        seen[key] = record
        if query and not any(query in str(record.get(k) or '').casefold()
                             for k in ('personDisplayName', 'personNumber', 'instructorNumber')):
            continue
        active.append(record)
    active.sort(key=lambda row: (str(row.get('personDisplayName') or '').casefold(), row['instructorNumber'], str(row['instructorId'])))
    require(offset == 0 or offset < len(active), 'Active instructor page is no longer available; restart listing')
    items = [{'label': 'I' + str(offset + i + 1), **row} for i, row in enumerate(active[offset:offset + page_size])]
    has_more = offset + len(items) < len(active)
    body = {'schemaVersion': 1, 'resourceType': RESOURCE, 'target': target, 'environment': environment,
            'principal': principal, 'term': term.strip(), 'offset': offset, 'pageSize': page_size,
            'total': len(active), 'hasMore': has_more, 'nextOffset': offset + len(items) if has_more else None,
            'observedAt': datetime.now(timezone.utc).isoformat(), 'items': items}
    return {**body, 'version': fingerprint(body)}


def select_active_candidate(page, version, label, *, target, environment, principal):
    """Validate an explicit displayed choice; exact item/person readback follows."""
    keys = {'schemaVersion', 'resourceType', 'target', 'environment', 'principal', 'term', 'offset',
            'pageSize', 'total', 'hasMore', 'nextOffset', 'observedAt', 'items', 'version'}
    require(isinstance(page, dict) and set(page) == keys, 'Invalid active instructor page')
    body = {k: v for k, v in page.items() if k != 'version'}
    require(page['version'] == version == fingerprint(body), 'Active instructor page changed; list again')
    require(page['schemaVersion'] == 1 and page['resourceType'] == RESOURCE
            and (page['target'], page['environment'], page['principal']) == (target, environment, principal),
            'Active instructor selection context changed; list again')
    stamp = datetime.fromisoformat(page['observedAt'].replace('Z', '+00:00'))
    require(stamp.tzinfo is not None and 0 <= (datetime.now(timezone.utc) - stamp).total_seconds() <= 3600,
            'Active instructor list expired; list again')
    require(isinstance(label, str), 'Select one displayed instructor label')
    matches = [row for row in page['items'] if row.get('label') == label]
    require(len(matches) == 1 and matches[0].get('instructorStatus') == 'ORA_ACTIVE', 'Select one displayed Active instructor')
    row = matches[0]
    return intake.normalize({'operation': 'update', 'target': {'number': row['instructorNumber'],
        'id': str(row['instructorId']), 'personId': str(row['personId'])}, 'changes': {}})['target']


class ReadClient(materials.Client):
    def request(self, method, path, body=None, binary=False):
        require(method == 'GET' and body is None and not binary and path.startswith(API), 'Instructor client accepts declared GETs only')
        url = self.origin + path
        materials.validate_destination(url, self.origin)
        return shared.transport.get_json(url, self.config['auth'], stage='instructor-maintenance-read')


class Services(shared.CoreServices):
    def client(self):
        return ReadClient(self.config())

    def collection(self, path, query, *, include_links=False, strict_paging=False):
        config, rows, offset, start = self.config(), [], 0, time.monotonic()
        seen_pages = set()
        for _ in range(20):
            require(time.monotonic() - start <= 120, 'Incomplete lookup: exceeded 120-second paging limit')
            params = {**query, 'limit': '100', 'offset': str(offset)}
            if not include_links:
                params['onlyData'] = 'true'
            page = shared.transport.get_json(config['host'] + path + '?' + urllib.parse.urlencode(params), config['auth'], stage='instructor-maintenance-lookup')
            require(isinstance(page.get('items'), list) and type(page.get('hasMore')) is bool, 'Malformed lookup response')
            if strict_paging:
                require(type(page.get('offset')) is int and page['offset'] == offset
                        and len(page['items']) <= 100 and all(isinstance(row, dict) for row in page['items']),
                        'Incomplete directory: invalid offset or page shape')
                signature = fingerprint(page['items'])
                require(not page['items'] or signature not in seen_pages, 'Incomplete directory: repeated page')
                seen_pages.add(signature)
            require(time.monotonic() - start <= 120, 'Incomplete lookup: exceeded 120-second paging limit')
            rows.extend(page['items'])
            if not page['hasMore']:
                return rows
            require(page['items'], 'Incomplete lookup: pagination did not advance')
            offset += len(page['items'])
        raise ValueError('Incomplete lookup: exceeded 20-page limit')

    def browse_active(self, *, term='', offset=0, page_size=10):
        # Complete bounded existing-resource reads; filtering is local, so no
        # unverified status/name query or person-picker semantics are assumed.
        require(isinstance(term, str) and len(term) <= 200 and not any(ord(c) < 32 for c in term), 'Invalid search term')
        require(type(offset) is int and offset >= 0 and type(page_size) is int and 1 <= page_size <= 10, 'Invalid list page')
        self.check_principal(self.state['principal'])
        rows = self.collection(API, {'fields': ','.join(ACTIVE_DIRECTORY_FIELDS)}, strict_paging=True)
        return active_page(rows, target=self.state['target'], environment=self.state['environment'],
                           principal=self.state['principal'], term=term, offset=offset, page_size=page_size)

    def selected_active_snapshot(self, page, version, label):
        self.check_principal(self.state['principal'])
        target = select_active_candidate(page, version, label, target=self.state['target'],
                    environment=self.state['environment'], principal=self.state['principal'])
        snapshot = self.snapshot(target['number'], target['id'])
        require(str(snapshot['values']['personId']) == target['personId']
                and snapshot['values']['instructorStatus'] == 'ORA_ACTIVE',
                'Selected instructor identity or Active status changed; review current values before continuing')
        self.person_visibility(target['personId'])
        return snapshot

    def search(self, target):
        target = intake.normalize({'operation': 'update', 'target': target, 'changes': {}})['target']
        query = ({'finder': 'findByInstructorNumber;instructorNumber=' + target['number']} if 'number' in target
                 else {'q': 'personId=' + target['personId']})
        return select(self.collection(API, query, include_links=True), target)

    def snapshot(self, number, identifier):
        row = self.search({'number': number, 'id': str(identifier)})
        client = self.client()
        path = materials.link_path(client, row, 'self', API + '/')
        require('/' not in path[len(API) + 1:], 'Invalid instructor item link')
        item = client.request('GET', path)
        require(str(item.get('instructorId')) == str(identifier) and item.get('instructorNumber') == number
                and str(item.get('personId')) == str(row['personId']), 'Instructor item identity differs from finder')
        dff_path = materials.link_path(client, item, 'child', path + '/child/', name='resourcesDFF')
        dff = dff_values(self.collection(dff_path, {}))
        return {'values': snapshot_values(item), 'path': path, 'dff': dff}

    def metadata(self):
        return self.client().request('GET', API + '/describe')['Resources'][RESOURCE]

    def resolve_supplier(self, value):
        return resolve_supplier(value, self.collection(materials.API + 'learningTrainingSuppliers',
                                shared.supplier_search.reference_query(value)))

    def status_codes(self):
        rows = self.collection('/fscmRestApi/resources/11.13.18.05/commonLookupsLOV',
                               {'finder': 'LookupTypeFinder;LookupType=ORA_WLF_LI_STATUS'})
        return {r.get('LookupCode') for r in rows}

    def person_visibility(self, person_id, *, require_active=True):
        require(re.fullmatch(r'[1-9][0-9]*', str(person_id)), 'Invalid retained person identity')
        finder = PERSON_FINDER if require_active else PERSON_FINDER.replace('AssignmentStatusType=ACTIVE SUSPENDED,', '')
        rows = self.collection(materials.API + 'workersLov', {'finder': finder, 'q': 'PersonId=' + str(person_id),
                               'fields': 'PersonId,PersonNumber,DisplayName,AssignmentStatusType'})
        exact = [r for r in rows if str(r.get('PersonId')) == str(person_id)]
        require(len(exact) == 1 and exact[0].get('PersonNumber')
                and (not require_active or exact[0].get('AssignmentStatusType') == 'ACTIVE'),
                'Retained instructor person must be uniquely visible; reactivation requires an ACTIVE assignment')
        return {'personId': str(person_id), 'personNumber': exact[0]['PersonNumber'], 'status': 'satisfied', 'source': 'workersLov'}

    def preflight(self, kind, source, directory):
        return super().preflight(kind, source, directory, business_object=RESOURCE)

    def verify(self, expected, number, identifier):
        current = self.snapshot(number, identifier)
        require(all(k in current['values'] and current['values'][k] == v for k, v in expected['values'].items())
                and current['dff'] == expected['dff'], 'Instructor readback mismatch; retain loader success and reconcile without replay')
        return current['values']


class Maintenance(common.Maintenance):
    """Reuse the existing immutable submission and GET-only recovery machinery."""
    def __init__(self, directory, services=None):
        self.directory = Path(directory).resolve()
        self.state = shared.read(self.directory / 'checkpoint.json')
        self.services = services or Services(self.state, self.directory)

    def foundations(self, context, assessment, evidence_root):
        context, assessment = shared.read(context), shared.read(assessment)
        require(context['target'] == self.state['target'] and context['runId'] == self.state['runId']
                and context['requestFingerprint'] == fingerprint(self.state['request']), 'Foundation binding mismatch')
        shared.prerequisite_gate.check(context, assessment, evidence_root, RESOURCE)
        require(shared.prerequisite_gate.foundation.evaluate(context, assessment, evidence_root)['status'] == 'assessed',
                'Current access, person visibility and configuration foundations are required')
        observations = [o for o in assessment['observations'] if o['dependency'] == 'functional_access']
        require(observations, 'Missing instructor access evidence')
        for obs in observations:
            evidence = shared.read(Path(evidence_root) / obs['evidenceRefs'][0]['path'])
            require(evidence['principal']['userName'] == self.state['principal'] and evidence['resourceType'] == RESOURCE,
                    'Access identity or resource mismatch')
        return {'context': context, 'assessment': assessment}

    def prepare(self, context, assessment, evidence_root):
        self.binding()
        require(self.state['stage'] in {'draft', 'blocked'}, 'Revise explicitly; never replace approved or attempted work')
        try:
            evidence = self.foundations(context, assessment, evidence_root)
            request = intake.normalize(self.state['request'])
            current = self.services.snapshot(self.state['number'], self.state['id'])
            require(current == self.state['baseline'], 'Instructor changed since selection; review and explicitly rebase')
            select([current['values']], request['target'])
            inactive_intent = request['changes'].get('status', {}).get('value') == 'ORA_INACTIVE'
            person = (self.services.person_visibility(current['values']['personId'], require_active=False)
                      if inactive_intent else self.services.person_visibility(current['values']['personId']))
            metadata = self.services.metadata()
            changes, refs = normalize_changes(request, current['values'], metadata,
                                               self.services.resolve_supplier, self.services.status_codes)
            require(changes.get('instructorStatus') != 'ORA_INACTIVE'
                    or set(changes) == {'instructorStatus'},
                    'Instructor inactivation is status-only; prepare other changes separately')
            if not changes:
                self.state.pop('inactivationAssessment', None)
                self.state.update(stage='no_changes', root={'stage': 'not_requested'}, blocker=None)
                self.save('no_changes_needed')
                return {'status': 'no_changes', 'number': self.state['number']}
            values = wire_values(current['values'], changes)
            impact = inactivation.prepare(self, RESOURCE, current, metadata, changes)
            folder = self.directory / 'artifacts'; folder.mkdir(exist_ok=True)
            expected = {k: v for k, v in current['values'].items() if k in PRESERVE}; expected.update(changes)
            proposal = {'version': self.state.get('version', 0) + 1, 'operation': 'update',
                        'environment': self.state['environment'], 'target': self.state['target'],
                        'identity': {k: current['values'][k] for k in sorted(IDENTITY)},
                        'before': {k: current['values'][k] for k in changes}, 'changes': changes,
                        'expected': {'values': expected, 'dff': current['dff']}, 'references': refs,
                        'requestFingerprint': fingerprint(request), 'created': time.time(),
                        'concurrency': 'Preapproval comparison only; no verified atomic revision precondition'}
            if impact:
                proposal['inactivation'] = impact
            source = folder / (RESOURCE + '.dat')
            source.write_text('METADATA|' + RESOURCE + '|' + '|'.join(values) + '\nMERGE|' + RESOURCE + '|'
                              + '|'.join(values.values()) + '\n', encoding='utf-8')
            preflight = self.services.preflight('instructor', source, folder)
            validate_archive(preflight['archivePath'], values)
            task_context = Path(self.state['project']) / shared.classroom_dependencies.CURRENT / 'task-context.json'
            tasks = [t for t in shared.read(task_context)['tasks'] if t['task_code'] == 'CUSTOM_MANAGE_INSTRUCTORS']
            require(len(tasks) == 1, 'Canonical instructor task is missing or ambiguous')
            preview = shared.task_hook.build_data_load_preview({'taskContextPath': str(task_context),
                'taskName': 'Manage Instructors', 'sequence': tasks[0]['sequence'],
                'ruleResults': [{'source': r, 'status': 'passed', 'issues': [], 'changes': []} for r in RULES],
                'finalData': {**proposal, 'archiveSha256': preflight['archiveSha256'], 'archivePath': preflight['archivePath'],
                              'host': self.state['target'], 'businessObject': RESOURCE, 'rows': [values]}})
            shared.write(folder / 'task-preview.json', preview)
            proposal.update(archive=preflight['archivePath'], archiveSha256=preflight['archiveSha256'],
                            preflightSha256=materials.file_digest(folder / 'preflight.json'),
                            taskPreviewSha256=materials.file_digest(folder / 'task-preview.json'))
            require(self.services.snapshot(self.state['number'], self.state['id']) == current,
                    'Instructor changed during validation; review and rebase')
            shared.write(folder / 'person-visibility.json', person)
            shared.write(self.directory / 'evidence/foundation.json', evidence)
            envelope = {'plan': proposal, 'sha256': fingerprint(proposal)}
            shared.write(folder / 'proposal.json', envelope)
            self.state.update(stage='prepared', proposalSha256=envelope['sha256'], version=proposal['version'],
                              blocker=None, root={'stage': 'prepared'})
            self.save('prepared_awaiting_exact_approval')
            return envelope
        except (ValueError, OSError, shared.loader.DataLoadError) as error:
            self.state.update(stage='blocked', blocker=str(error) if isinstance(error, ValueError) else 'Provider or artifact error; inspect sanitized diagnostics')
            self.save('preparation_blocked_answers_retained')
            raise

    def approved_plan(self):
        envelope = shared.read(self.directory / 'artifacts/proposal.json')
        require(envelope['sha256'] == self.state['proposalSha256'] == fingerprint(envelope['plan']), 'Proposal changed after approval')
        plan = envelope['plan']
        require(plan['target'] == self.state['target'] and plan['environment'] == self.state['environment']
                and str(plan['identity']['instructorId']) == self.state['id']
                and plan['identity']['instructorNumber'] == self.state['number']
                and str(plan['identity']['personId']) == str(self.state['baseline']['values']['personId'])
                and plan['requestFingerprint'] == fingerprint(intake.normalize(self.state['request'])),
                'Proposal no longer matches retained instructor or request')
        return plan


def initialize(args):
    directory, project = args.run_dir.resolve(), args.project.resolve()
    shared.require_maintenance_directory(directory, project, getattr(args, 'private_runtime_root', None))
    binding = shared.require_project_runbook(project)
    require(binding['serverUrl'] == args.target.rstrip('/'), 'Run Book environment mismatch')
    request = intake.normalize(shared.read(args.request))
    state = {'schemaVersion': 1, 'runId': directory.name, 'project': str(project), 'binding': binding,
             'target': args.target.rstrip('/'), 'environment': args.environment, 'properties': str(args.properties.resolve()),
             'tokenCache': shared.token_cache_reference(args.token_cache), 'python': str(Path(sys.executable).resolve()),
             'principal': args.principal, 'request': request, 'stage': 'draft'}
    services = Services(state, directory); services.config(); services.check_principal(args.principal)
    selected = services.search(request['target'])
    state.update(number=selected['instructorNumber'], id=str(selected['instructorId']))
    state['baseline'] = services.snapshot(state['number'], state['id'])
    directory.mkdir(parents=True); (directory / 'evidence').mkdir()
    (directory / 'run.properties').write_text('runID=' + binding['workerJourneyId'] + '\n', encoding='utf-8')
    shared.write(directory / 'checkpoint.json', state); Maintenance(directory).save('existing_instructor_selected')
    return {'runId': state['runId'], 'requestFingerprint': fingerprint(request), 'baseline': state['baseline']}


def main(argv=None):
    configure_console_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-dir', type=Path, help='Required after selecting an instructor; browse does not create a run')
    commands = parser.add_subparsers(dest='command', required=True)
    browse = commands.add_parser('browse', help='List/search actual Active instructor records before update intake')
    for field in ('project', 'properties', 'token-cache'):
        browse.add_argument('--' + field, required=True, type=Path)
    for field in ('environment', 'target', 'principal'):
        browse.add_argument('--' + field, required=True)
    browse.add_argument('--term', default='')
    browse.add_argument('--offset', type=int, default=0)
    browse.add_argument('--page-size', type=int, default=10)
    init = commands.add_parser('init')
    init.add_argument('--private-runtime-root', type=Path)
    for field in ('project', 'properties', 'token-cache', 'request'):
        init.add_argument('--' + field, required=True, type=Path)
    for field in ('environment', 'target', 'principal'):
        init.add_argument('--' + field, required=True)
    prepare = commands.add_parser('prepare')
    prepare.add_argument('--interactive-session', action='store_true', help='Keep this process open for exact-preview approval')
    for field in ('context', 'assessment', 'evidence-root'):
        prepare.add_argument('--' + field, required=True, type=Path)
    revise = commands.add_parser('revise'); revise.add_argument('--request', type=Path); revise.add_argument('--rebase', action='store_true')
    submit = commands.add_parser('submit'); submit.add_argument('--approve-sha256', required=True)
    resume = commands.add_parser('resume'); resume.add_argument('--once', action='store_true')
    resume.add_argument('--interval', type=int, default=15); resume.add_argument('--timeout', type=int, default=1800)
    args = parser.parse_args(argv)
    try:
        if args.command == 'browse':
            binding = shared.require_project_runbook(args.project.resolve())
            require(binding['serverUrl'] == args.target.rstrip('/'), 'Run Book environment mismatch')
            state = {'properties': str(args.properties.resolve()), 'tokenCache': shared.token_cache_reference(args.token_cache),
                     'environment': args.environment, 'target': args.target.rstrip('/'), 'principal': args.principal}
            result = Services(state, args.project).browse_active(term=args.term, offset=args.offset, page_size=args.page_size)
        elif args.command == 'init':
            require(args.run_dir is not None, '--run-dir is required after selecting an instructor')
            result = initialize(args)
        else:
            require(args.run_dir is not None, '--run-dir is required after selecting an instructor')
            with shared.exclusive(args.run_dir):
                flow = Maintenance(args.run_dir)
                if args.command == 'prepare':
                    result = flow.prepare(args.context, args.assessment, args.evidence_root)
                    if args.interactive_session and result.get('sha256'):
                        shared.task_hook.serve(flow, result)
                        return 0
                elif args.command == 'revise':
                    flow.revise(intake.normalize(shared.read(args.request)) if args.request else None, args.rebase)
                    result = flow.summary()
                elif args.command == 'submit':
                    result = flow.submit(args.approve_sha256)
                else:
                    result = flow.resume(not args.once, args.interval, args.timeout)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 1 if result.get('stage') == 'blocked' or result.get('root', {}).get('stage') in {
            'failed', 'cancelled', 'uncertain', 'submitting', 'verification_failed'} else 0
    except SelectionRequired as error:
        print(json.dumps({'status': 'selection_required', 'message': str(error), 'candidates': error.candidates}))
        return 1
    except ValueError as error:
        print(json.dumps({'status': 'blocked', 'message': str(error), 'automaticRetry': False}))
        return 1
    except (OSError, KeyError, TypeError, RuntimeError, shared.loader.DataLoadError):
        print(json.dumps({'status': 'blocked', 'message': 'Instructor maintenance validation/provider failure; retain checkpoint and inspect sanitized diagnostics', 'automaticRetry': False}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
