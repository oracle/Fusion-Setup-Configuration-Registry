"""Resumable assisted Classroom + Location orchestration over existing FSCR services.

Preparation is read-only in Fusion. submit requires a later exact-artifact approval.
An interrupted or ambiguous submission is reconciled, never automatically replayed.
"""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

import argparse
from learning_resources_console import configure_console_output
from contextlib import contextmanager
from datetime import date, datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import shutil
import sys
import time
import urllib.parse
import zipfile

ROOT = next(p for p in Path(__file__).resolve().parents if (p / 'core').is_dir())
for directory in ('core/data-loader/scripts', 'core/data-loader/task-hook/scripts', 'core/runbook/scripts'):
    sys.path.insert(0, str(ROOT / directory))
sys.path.insert(0, str(ROOT / 'pillars/hcm/learning-management/learning-management-common/scripts'))
import learning_core
loader = learning_core.loader_module()
import get_data_load_info as status_api
import data_loader_report as report
import resource_load_session as task_hook
import learning_resources_transport as transport
from runbook_guard import require_project_runbook
import learning_resource_workbook as workbook
import classroom_dependencies
import prepare_classroom_location
import prerequisite_gate
import supplier_search
import learning_location_lookup
from learning_resource_template import _select_bundled_writer_runtime
from template_evidence import refresh_plan

TASKS = {'location': ('Manage Locations', 'PER_MANAGE_LOCATIONS', 'Location'),
         'supplier': ('Manage Training Suppliers', 'CUSTOM_MANAGE_TRAINING_SUPPLIERS', 'learningTrainingSuppliers'),
         'instructor': ('Manage Instructors', 'CUSTOM_MANAGE_INSTRUCTORS', 'learningInstructors'),
         'classroom': ('Manage Classrooms', 'CUSTOM_MANAGE_CLASSROOMS', 'learningClassrooms')}
CLASSROOM_FIELDS = {'classroomTitle', 'classroomDescription', 'classroomCapacity', 'contactPersonId',
                    'trainingSupplierId', 'locationId', 'setId'}


class LocationReadbackPending(ValueError):
    """A successful Location load is not yet visible through its read APIs."""


def token_cache_reference(path):
    return 'auto' if str(path) == 'auto' else str(Path(path).resolve())


def require_maintenance_directory(directory, project, private_root=None):
    """Bind external runtime storage explicitly; retain legacy synthetic runs."""
    directory, project = Path(directory).resolve(), Path(project).resolve()
    if directory.exists():
        raise ValueError('Use a new run directory; resume existing runs')
    if private_root is None:
        if not directory.is_relative_to(project / 'artifacts'):
            raise ValueError('External runtime storage requires --private-runtime-root')
        return
    root = Path(private_root).resolve()
    if (root == Path(root.anchor) or root.is_relative_to(ROOT.resolve())
            or root.is_relative_to(project) or directory == root
            or not directory.is_relative_to(root) or directory.is_relative_to(ROOT.resolve())
            or directory.is_relative_to(project)):
        raise ValueError('Private runtime must be inside the selected root and outside the repository and project')


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + '.tmp')
    temporary.write_text(json.dumps(value, indent=2, allow_nan=False) + '\n', encoding='utf-8')
    os.replace(temporary, path)


@contextmanager
def exclusive(directory):
    """OS lock releases on process exit, including a crash; no stale sentinel."""
    with (Path(directory) / '.lock').open('a+b') as handle:
        handle.seek(0)
        if not handle.read(1):
            handle.write(b'0')
            handle.flush()
        handle.seek(0)
        if os.name == 'nt':
            import msvcrt
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            yield
        finally:
            handle.seek(0)
            if os.name == 'nt':
                msvcrt.locking(handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.flock(handle, fcntl.LOCK_UN)


class CoreServices:
    def __init__(self, state, directory):
        self.state, self.directory = state, Path(directory)
        self.options = {'token_cache': state['tokenCache'], 'open_browser': False}

    def config(self):
        config = learning_security.checked_config(loader.read_config(Path(self.state['properties']), **self.options))
        if config['host'].rstrip('/') != self.state['target'] or config['environment'] != self.state['environment']:
            raise ValueError('Selected properties no longer match the pinned environment')
        return config

    def check_principal(self, expected):
        from learning_resources_role_access import _load_runtime
        from learning_resources_identity import resolve_authenticated_principal
        _, auth = _load_runtime()
        properties = learning_security.checked_properties(auth.read_properties(Path(self.state['properties'])))
        token = auth.get_access_token(properties, token_cache=self.state['tokenCache'], open_browser=False)
        resolve_authenticated_principal(properties, token, expected_username=expected)

    def preflight(self, kind, source, directory, *, business_object=None):
        self.config()
        business_object = business_object or TASKS[kind][2]
        return task_hook.preflight(self.state, self.directory, kind, source, directory, business_object, TASKS)

    def submit(self, preflight, envelope):
        self.config()
        return task_hook.submit(preflight, envelope)

    def status(self, identifier, directory):
        self.config()
        result = status_api.get_data_load_info(identifier, Path(self.state['properties']), auth_options=self.options,
            getter=transport.get_json, poster=transport.post_json, bytes_getter=transport.get_bytes)
        status_api.write_non_fsm_error_logs(result, directory)
        print(report.render_status_report(result, status_only=True), flush=True)
        return result

    def collection(self, path, query, *, include_links=False):
        config = self.config()
        if path.rstrip('/').endswith('/learningTrainingSuppliers'):
            def fetch(params):
                return transport.get_json(config['host'] + path + '?' + urllib.parse.urlencode(params),
                                          config['auth'], stage='supplier-reference-read')
            return supplier_search.read_pages(fetch, query, include_links=include_links)
        rows, offset = [], 0
        while True:
            params = {**query, 'limit': '100', 'offset': str(offset)}
            if not include_links:
                params['onlyData'] = 'true'
            page = transport.get_json(config['host'] + path + '?' + urllib.parse.urlencode(params),
                                   config['auth'], stage='classroom-workflow-readback')
            if not isinstance(page.get('items'), list) or type(page.get('hasMore')) is not bool:
                raise ValueError('Readback collection contract is incomplete')
            rows.extend(page['items'])
            if not page['hasMore']:
                return rows
            if not page['items']:
                raise ValueError('Readback pagination did not advance')
            offset += len(page['items'])

    def verify_main_address(self, path, query, parent, expected, when):
        """Use V2 first; the documented locations API can verify its broken address projection."""
        try:
            addresses = self.collection(path, {**query, 'effectiveDate': str(when)})
        except loader.DataLoadError as error:
            # Never turn auth, transport or unrelated API failures into fallback reads.
            detail = str(error) + str(getattr(error, 'response', '') or '')
            malformed = (error.http_status is None
                         and error.stage == 'classroom-workflow-readback'
                         and isinstance(error.__cause__, json.JSONDecodeError))
            server_error = (error.http_status in (None, 400, 500)
                            and any(signature in detail for signature in (
                                'object is not an instance of declaring class',
                                'java.lang.ClassCastException@')))
            if not (malformed or server_error):
                raise
        else:
            main = [a for a in addresses if a.get('AddressUsageType') == 'MAIN']
            if len(main) != 1:
                raise ValueError('MAIN address readback is absent or ambiguous')
            supplied = [key for key in learning_location_lookup.ADDRESS_FIELDS if key in expected]
            if any(main[0].get(key) not in (None, '') and str(main[0][key]) != str(expected[key])
                   for key in supplied):
                raise ValueError('MAIN address readback differs from the approved input')
            if all(str(main[0].get(key, '')) == str(expected[key]) for key in supplied):
                return {'source': 'locationsV2/addresses'}
            # An incomplete projection is not proof that the stored address is missing.
        identifier = learning_location_lookup._identifier(parent.get('LocationId'))
        rows = self.collection(learning_location_lookup.MAIN_ADDRESS_API,
                               {'q': 'LocationId=' + identifier, 'effectiveDate': str(when)})
        return learning_location_lookup.verify_legacy_main_address(rows, parent, expected, when)

    def verify(self, kind, request):
        if kind == 'location':
            expected = request['location']
            code = expected['LocationCode'].replace("'", "''")
            set_code = expected['SetCode'].replace("'", "''")
            rows = self.collection('/hcmRestApi/resources/latest/locationsV2',
                                   {'q': f"LocationCode='{code}' and SetCode='{set_code}'"}, include_links=True)
            rows = [r for r in rows if r.get('LocationCode') == expected['LocationCode']
                    and r.get('SetCode') == expected['SetCode']]
            if not rows:
                raise LocationReadbackPending('Created Location is not visible yet')
            if len(rows) != 1:
                raise ValueError('Created Location readback is ambiguous')
            row = rows[0]
            when = date.fromisoformat(prepare_classroom_location.effective_date('', self.state['timezone'])[0].replace('/', '-'))
            if row.get('ActiveStatus') != 'A' or not (row['EffectiveStartDate'][:10] <= str(when) <= row['EffectiveEndDate'][:10]):
                raise ValueError('Created Location is not active/effective for the requested date')
            if row['EffectiveStartDate'][:10] != expected['EffectiveStartDate'].replace('/', '-'):
                raise ValueError('Created Location effective date differs from the approved date')
            for key in ('LocationName', 'LocationCode', 'SetCode'):
                if row.get(key) != expected[key]:
                    raise ValueError('Location identity readback differs from the approved input')
            links = row.get('links', []) + row.get('@context', {}).get('links', [])
            url = next((l['href'] for l in links if l.get('name') == 'addresses'), None)
            origin, child = urllib.parse.urlsplit(self.state['target']), urllib.parse.urlsplit(url or '')
            def authority(value):
                return value.scheme, value.hostname, value.port or (443 if value.scheme == 'https' else 80)
            if (not url or authority(origin) != authority(child) or child.username or child.password
                    or child.fragment or not child.path.startswith('/hcmRestApi/')):
                raise ValueError('Missing or cross-environment Location addresses link')
            address_verification = self.verify_main_address(
                child.path, dict(urllib.parse.parse_qsl(child.query)), row, expected, when)
            lov = self.collection(learning_location_lookup.API, learning_location_lookup.query(row, when))
            if not lov:
                raise LocationReadbackPending('Created Location is not visible in Learning yet')
            learning_location_lookup.selected(lov, row, when)
            return {'locationId': str(row['LocationId']), 'locationCode': row['LocationCode'],
                    'locationName': row['LocationName'], 'setCode': row['SetCode'], 'verified': True,
                    'addressVerification': address_verification}
        expected = request['classroom']
        rows = self.collection('/hcmRestApi/resources/latest/learningClassrooms',
                               {'finder': 'findByKeyword;Keyword=' + expected['classroomTitle']})
        rows = [r for r in rows if r.get('classroomTitle', '').strip().casefold() == expected['classroomTitle'].strip().casefold()]
        if len(rows) != 1:
            raise ValueError('Classroom title readback is ambiguous; reconcile by stable identity, never replay')
        row = rows[0]
        for key, value in expected.items():
            if str(row.get(key)) != str(value):
                raise ValueError('Classroom readback differs for ' + key)
        if not row.get('classroomId') or not row.get('classroomNumber'):
            raise ValueError('Classroom readback is missing stable identity')
        return {k: row[k] for k in set(expected) | {'classroomId', 'classroomNumber', 'classroomStatus'} if k in row}


class Workflow:
    def __init__(self, directory, services=None):
        self.directory = Path(directory).resolve()
        self.state = read(self.directory / 'checkpoint.json')
        self.services = services or CoreServices(self.state, self.directory)

    def save(self, event, kind=None):
        write(self.directory / 'checkpoint.json', self.state)
        with (self.directory / 'events.jsonl').open('a', encoding='utf-8') as journal:
            journal.write(json.dumps({'at': datetime.now(timezone.utc).isoformat(), 'event': event,
                                      'kind': kind, 'stage': self.state.get(kind, {}).get('stage')}) + '\n')
        if self.state.get('project') and event in {
                'initialized', 'prepared_awaiting_exact_artifact_approval', 'business_object_verified'}:
            project = Path(self.state['project'])
            index_path = project / 'artifacts/artifact-index.json'
            index = read(index_path)
            relative = (self.directory / 'checkpoint.json').relative_to(ROOT).as_posix()
            identifier = 'classroom-workflow-' + hashlib.sha256(relative.encode()).hexdigest()[:16]
            now = datetime.now(timezone.utc).isoformat()
            existing = next((a for a in index['artifacts'] if a['artifact_id'] == identifier), None)
            entry = {'artifact_id': identifier, 'name': 'Resumable Classroom and Location workflow',
                     'artifact_type': 'skill_run', 'skill_id': 'hcm.learning-management.learning-resources.manage-classrooms',
                     'location': relative, 'version': '1.0.0',
                     'status': 'reviewed' if self.state['classroom']['stage'] == 'verified' else 'draft',
                     'change_type': 'initial', 'supersedes': None, 'checksum': None,
                     'created_at': existing['created_at'] if existing else now, 'updated_at': now}
            if existing:
                index['artifacts'][index['artifacts'].index(existing)] = entry
            else:
                index['artifacts'].append(entry)
            index['updated_at'] = now
            write(index_path, index)

    def binding(self):
        if str(Path(sys.executable).resolve()) != self.state['python']:
            raise ValueError('Resume with the Python runtime pinned at initialization')
        if require_project_runbook(Path(self.state['project'])) != self.state['binding']:
            raise ValueError('Run Book binding changed; do not submit or poll against a different project')
        self.services.config()
        self.services.check_principal(self.state['principal'])
        if self.state.get('node'):
            os.environ['DATA_LOADER_ARTIFACT_NODE'] = self.state['node']

    def check_context(self, context):
        if context.get('target') != self.state['target']:
            raise ValueError('Foundation evidence target differs from the pinned workflow')
        identity = {k: context[k] for k in ('runId', 'requestFingerprint')}
        if self.state.get('assessmentIdentity') != identity:
            raise ValueError('Foundation evidence belongs to a different request or run')

    def prepare(self, kind, source, rules, *, context=None, assessment=None, delivery=None):
        self.binding()
        step = self.state[kind]
        if step['stage'] == 'prepared':
            return step  # Frozen preflight; never refresh live validation after approval.
        if step['stage'] != 'pending':
            raise ValueError('Existing submission must be reconciled, not prepared again')
        if kind == 'classroom':
            if self.state['location']['stage'] != 'verified':
                raise ValueError('Location must be created and independently verified first')
            context, assessment, delivery = map(read, (context, assessment, delivery))
            self.check_context(context)
            prerequisite_gate.check(context, assessment, self.directory / 'evidence', 'learningClassrooms', delivery=delivery)
            foundation = prerequisite_gate.foundation.evaluate(context, assessment, self.directory / 'evidence')
            if foundation['status'] != 'assessed':
                raise ValueError('Complete Classroom foundation gate is not satisfied')
        else:
            self.state['planning'] = classroom_dependencies.ensure_location_task(Path(self.state['project']))
        output = self.directory / 'artifacts' / kind
        output.mkdir(parents=True, exist_ok=True)
        if source is None:
            source = self.source(kind)
        if kind == 'location':
            normalized = output / 'Location-Ready.xlsx'
            if not normalized.exists():
                pending = output / 'Location-Ready.pending.xlsx'
                pending.unlink(missing_ok=True)  # Owned, unapproved staging output from a stopped preparation.
                prepared = prepare_classroom_location.prepare(source, pending, self.state['timezone'])
                os.replace(pending, normalized)
                self.state['location']['sourceDefaults'] = prepared['defaults']
            source = normalized
        preflight = self.services.preflight(kind, Path(source), output)
        # Bind task rules and readback to the values actually present in the ZIP.
        captured = task_hook.archive_lines(preflight['archivePath'])
        members = [n for n in captured if n.lower().endswith('.dat')]
        if len(members) != 1:
            raise ValueError('This paired workflow requires one DAT member')
        header, rows = None, []
        for line in captured[members[0]]:
            fields = line.split('|')
            if fields[:2] == ['METADATA', TASKS[kind][2]]:
                header = fields[2:]
            elif fields[:2] == ['MERGE', TASKS[kind][2]]:
                if header is None or len(header) != len(fields[2:]):
                    raise ValueError('Root row shape differs from its metadata')
                rows.append(dict(zip(header, fields[2:])))
        if len(rows) != 1:
            raise ValueError('Use the general multi-row loader workflow for multiple roots')
        actual = {k: v for k, v in rows[0].items() if v != ''}
        if any(str(actual.get(k)) != str(v) for k, v in self.state['request'][kind].items()):
            raise ValueError('Prepared artifact differs from retained business inputs')
        if kind == 'classroom' and actual.get('RestAction') != 'POST':
            raise ValueError('Classroom artifact must retain create-only RestAction POST')
        if kind == 'location' and (actual.get('LocationId') or actual.get('RestAction') not in (None, 'POST')):
            raise ValueError('The new-Location handoff cannot carry an existing LocationId or an update/delete action')
        if kind == 'classroom' and str(actual.get('locationId')) != str(self.state['location']['result']['locationId']):
            raise ValueError('Classroom source must use the independently verified Location ID')
        if kind == 'classroom':
            decisions = {d['enabled'] for d in foundation['setFilteringDecisions']}
            if len(decisions) != 1 or None in decisions:
                raise ValueError('Classroom Set profile evidence is missing or inconsistent')
            from resource_foundation_discovery import Providers
            import learning_resource_sets as resource_sets
            provider = Providers(self.state, output)
            current = resource_sets.assess(provider.get)
            if current['outcome'] != 'satisfied' or current['enabled'] not in decisions:
                raise ValueError('Classroom Set filtering changed or is unverified; refresh evidence and template delivery')
            if decisions == {True}:
                choices = resource_sets.list_sets(provider.get)
                resource_sets.require_accessible_sets(choices, target=self.state['target'],
                    principal={'userName': self.state['principal'], 'active': True})
                resource_sets.selected_set(choices, actual.get('setId'))
                if str(actual.get('setId')) != str(self.state['request']['classroom'].get('setId')):
                    raise ValueError('Captured Set differs from the selected classroom Set')
            elif 'setId' in actual:
                raise ValueError('Classroom Set input conflicts with disabled filtering')
        self.state['request'][kind] = {k: v for k, v in actual.items() if k != 'RestAction'}
        context_path = Path(self.state['project']) / classroom_dependencies.CURRENT / 'task-context.json'
        tasks = [t for t in read(context_path)['tasks'] if t['task_code'] == TASKS[kind][1]]
        if len(tasks) != 1:
            raise ValueError('Task context is missing or ambiguous')
        preview = task_hook.build_data_load_preview({'taskContextPath': str(context_path),
                    'taskName': TASKS[kind][0], 'sequence': tasks[0]['sequence'], 'ruleResults': read(rules) if isinstance(rules, (str, Path)) else rules,
                    'finalData': {'archiveSha256': preflight['archiveSha256'], 'archivePath': preflight['archivePath'],
                                  'environment': self.state['environment'], 'host': self.state['target'],
                                  'operation': 'create', 'businessObject': TASKS[kind][2],
                                  'rows': [self.state['request'][kind]]}})
        write(output / 'preview.json', preview)
        step.update(stage='prepared', preflight=str(output / 'preflight.json'), preview=str(output / 'preview.json'),
                    archive=preflight['archivePath'], archiveSha256=preflight['archiveSha256'])
        self.save('prepared_awaiting_exact_artifact_approval', kind)
        print(report.render_error_report(loader.DataLoadError('approval', 'Exact artifact approval required',
                                                             response={'preflight': preflight})), flush=True)
        return step

    def source(self, kind):
        values = dict(self.state['request'][kind])
        if kind == 'classroom':
            if set(values) - CLASSROOM_FIELDS:
                raise ValueError('Use an explicitly authored source for additional supported classroom fields')
            values['locationId'] = self.state['location']['result']['locationId']
            self.state['request'][kind] = dict(values)
            values = {'RestAction': 'POST', **values}
        source_name = ('source-set-' + str(values['setId']) + '.xlsx') if kind == 'classroom' and 'setId' in values else 'source.xlsx'
        if kind == 'classroom' and 'setId' in values and (not isinstance(values['setId'], str) or not values['setId'].isascii() or not values['setId'].isdigit()):
            raise ValueError('Selected Set ID must be an exact digit string')
        path = self.directory / 'artifacts' / kind / source_name
        path.parent.mkdir(parents=True, exist_ok=True)
        _select_bundled_writer_runtime()
        if not path.exists():
            pending = path.with_name('source.pending.xlsx')
            workbook._write_workbook([workbook._Sheet(TASKS[kind][2], 'visible',
                (tuple(values), tuple(str(v) for v in values.values())))], pending)
            os.replace(pending, path)
        return path

    def submit(self, kind, digest):
        self.binding()
        step = self.state[kind]
        if step['stage'] != 'prepared' or digest != step['archiveSha256']:
            raise ValueError('Approval must name the exact prepared archive SHA256; no replay allowed')
        if kind == 'classroom' and self.state['location']['stage'] != 'verified':
            raise ValueError('Location is not verified')
        approval = task_hook.approve_data_load_preview(read(step['preview']))
        verified = task_hook.verify_approved_data_load_archive(approval, Path(step['archive']))
        directory = self.directory / 'artifacts' / kind
        write(directory / 'validation-result.json', verified)
        envelope = directory / 'approved-envelope.json'
        write(envelope, verified['taskValidationEnvelope'])
        # Persist BEFORE crossing the network boundary. Any crash requires reconciliation.
        step['stage'] = 'submitting'
        self.save('submission_started', kind)
        try:
            result = self.services.submit(step['preflight'], envelope)
            print(report.render_initiation_report(result), flush=True)
            identifier = result.get('RequestId')
            if not identifier:
                raise ValueError('Initiation response has no stable request identity')
            step.update(stage='submitted', requestId=str(identifier), contentId=result.get('ContentId'))
            self.save('submission_accepted', kind)
        except BaseException as error:
            step['stage'] = 'uncertain'
            if isinstance(error, loader.DataLoadError) and error.content_id:
                step['contentId'] = error.content_id
            self.save('submission_outcome_uncertain', kind)
            raise
        return step

    def resume(self, *, monitor=True, interval=30, timeout=1800):
        self.binding()
        if interval < 1 or interval > 60 or timeout < 0:
            raise ValueError('Polling requires interval 1..60 seconds and nonnegative timeout')
        for kind in ('location', 'classroom'):
            step = self.state[kind]
            if kind == 'classroom' and step['stage'] == 'pending':
                from classroom_continuation import continue_classroom
                return continue_classroom(self)
            if step['stage'] in {'submitting', 'uncertain'}:
                if step.get('contentId'):
                    step['requestId'] = step['contentId']  # Core supports UCM Content ID lookup.
                    step['stage'] = 'submitted'
                    self.save('reconcile_by_known_content_id', kind)
                else:
                    return {'nextAction': 'reconcile_submission', 'kind': kind, 'automaticRetry': False}
            started = time.monotonic()
            while step['stage'] == 'submitted':
                result = self.services.status(step['requestId'], self.directory / 'artifacts' / kind)
                datasets = result.get('dataSets', [])
                overall = report._overall_status(datasets)
                step['lastStatus'] = overall
                if 'Failed' in overall or 'Warning' in overall:
                    step['stage'] = 'failed'
                elif datasets and 'Succeeded' in overall:
                    if result.get('errorCount', 0) or any(int(d.get('ObjectErrorCount') or 0) for d in datasets):
                        step['stage'] = 'failed'
                    else:
                        step['stage'] = 'succeeded'
                self.save('status_observed', kind)
                write(self.directory / 'artifacts' / kind / 'status.json',
                      {'requestId': step['requestId'], 'status': overall,
                       'dataSets': [{k: d.get(k) for k in ('DataSetId', 'DataSetName', 'DataSetStatus',
                                    'ObjectTotalCount', 'ObjectLoadedCount', 'ObjectErrorCount')} for d in datasets]})
                if step['stage'] != 'submitted' or not monitor or time.monotonic() - started >= timeout:
                    break
                time.sleep(min(interval, max(0, timeout - (time.monotonic() - started))))
            if step['stage'] == 'succeeded':
                # Eventual-consistency misses retry only readback; an accepted load is never replayed.
                while True:
                    try:
                        verified_result = self.services.verify(kind, self.state['request'])
                        break
                    except LocationReadbackPending:
                        elapsed = time.monotonic() - started
                        self.save('business_object_readback_pending', kind)
                        if kind != 'location' or not monitor or elapsed >= timeout:
                            return {'nextAction': 'await_readback', 'kind': kind,
                                    'requestId': step.get('requestId'), 'lastStatus': step.get('lastStatus'),
                                    'automaticRetry': False}
                        time.sleep(min(interval, max(0, timeout - elapsed)))
                step['result'] = verified_result
                step['stage'] = 'verified'
                step['verifiedAt'] = datetime.now(timezone.utc).isoformat()
                write(self.directory / 'artifacts' / kind / 'result.json', step['result'])
                self.save('business_object_verified', kind)
                if kind == 'location':
                    self.source('classroom')
                    self.save('classroom_source_prepared_from_created_location', 'classroom')
            if step['stage'] != 'verified':
                return {'nextAction': 'await_approval' if step['stage'] == 'prepared' else step['stage'],
                        'kind': kind, 'requestId': step.get('requestId'), 'lastStatus': step.get('lastStatus'),
                        'automaticRetry': False}
        return {'nextAction': 'complete', 'classroom': self.state['classroom']['result']}


def initialize(directory, project, properties, token_cache, environment, target, request, zone,
               *, context_path, assessment_path, delivery_path, evidence_root):
    directory, project = Path(directory).resolve(), Path(project).resolve()
    if not directory.is_relative_to(project / 'artifacts'):
        raise ValueError('Workflow directory must be inside project/artifacts')
    if directory.exists():
        raise ValueError('Workflow already exists; resume it instead')
    binding = require_project_runbook(project)
    if binding['serverUrl'] != target.rstrip('/'):
        raise ValueError('Selected target differs from the active Run Book')
    if not isinstance(request.get('classroom'), dict) or not isinstance(request.get('location'), dict):
        raise ValueError('Preserve classroom and resolved Location business values in the request')
    if set(request) - {'classroom', 'location', 'references', 'provenance', 'sharedDffOffer', 'optionalValuesOffer'}:
        raise ValueError('Use the general task workflow for additional inputs or follow-up materials; never silently omit them')
    for key in ('classroomTitle', 'classroomDescription'):
        if not str(request['classroom'].get(key, '')).strip():
            raise ValueError('Missing classroom business input: ' + key)
    for key in ('LocationName', 'LocationCode', 'SetCode', 'EffectiveStartDate', 'Country'):
        if not str(request['location'].get(key, '')).strip():
            raise ValueError('Missing Location business input: ' + key)
    state = {'schemaVersion': 1, 'project': str(project), 'binding': binding, 'target': target.rstrip('/'),
             'environment': environment, 'properties': str(Path(properties).resolve()),
             'tokenCache': str(Path(token_cache).resolve()), 'python': str(Path(sys.executable).resolve()),
             'timezone': zone, 'request': request, 'location': {'stage': 'pending'}, 'classroom': {'stage': 'pending'}}
    _select_bundled_writer_runtime()
    state['node'] = os.environ.get('DATA_LOADER_ARTIFACT_NODE') or shutil.which('node')
    if not state['node']:
        raise ValueError('The existing XLSX writer Node runtime is required')
    CoreServices(state, directory).config()
    context, assessment, delivery = map(read, (context_path, assessment_path, delivery_path))
    if context['target'] != state['target']:
        raise ValueError('Initial foundation evidence differs from the selected environment')
    prerequisite_gate.check(context, assessment, Path(evidence_root), 'learningClassrooms', delivery=delivery)
    state['assessmentIdentity'] = {k: context[k] for k in ('runId', 'requestFingerprint')}
    state['checks'] = {'context': 'context.json', 'assessment': 'assessment.json', 'delivery': 'delivery.json'}
    directory.mkdir(parents=True)
    (directory / 'evidence').mkdir()
    refs = delivery['evidenceRefs'] + [ref for obs in assessment['observations'] for ref in obs['evidenceRefs']]
    verified = prerequisite_gate.foundation.verify_evidence(
        list({ref['path']: ref for ref in refs}.values()), Path(evidence_root).resolve())
    for path in verified:
        destination = directory / 'evidence' / path.relative_to(Path(evidence_root).resolve())
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, destination)
    for name, value in (('context', context), ('assessment', assessment), ('delivery', delivery)):
        write(directory / 'evidence' / (name + '.json'), value)
    access_observation = next(o for o in assessment['observations'] if o['dependency'] == 'functional_access')
    access_path = directory / 'evidence' / access_observation['evidenceRefs'][0]['path']
    state['principal'] = read(access_path)['principal']['userName']
    (directory / 'run.properties').write_text('runID=' + binding['workerJourneyId'] + '\n', encoding='utf-8')
    write(directory / 'checkpoint.json', state)
    Workflow(directory).save('initialized')


def main(argv=None):
    configure_console_output()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-dir', type=Path, required=True)
    commands = parser.add_subparsers(dest='command', required=True)
    init = commands.add_parser('init')
    for name in ('project', 'properties', 'token-cache', 'request'):
        init.add_argument('--' + name, type=Path, required=True)
    for name in ('environment', 'target', 'timezone'):
        init.add_argument('--' + name, required=True)
    for name in ('context', 'assessment', 'delivery', 'evidence-root'):
        init.add_argument('--' + name, type=Path, required=True)
    prepare = commands.add_parser('prepare')
    prepare.add_argument('--kind', choices=TASKS, required=True)
    prepare.add_argument('--source', type=Path)
    prepare.add_argument('--rules', type=Path, required=True, help='Ordered, evaluated Task Hook ruleResults; never invented')
    for name in ('context', 'assessment', 'delivery'):
        prepare.add_argument('--' + name, type=Path)
    submit = commands.add_parser('submit')
    submit.add_argument('--kind', choices=TASKS, required=True)
    submit.add_argument('--approve-sha256', required=True, help='Internal flag for later explicit user approval of this exact archive')
    submit.add_argument('--submit-only', action='store_true')
    resume = commands.add_parser('resume')
    resume.add_argument('--once', action='store_true')
    resume.add_argument('--interval', type=int, default=30)
    resume.add_argument('--timeout', type=int, default=1800)
    for name in ('refresh-plan', 'record-delivery'):
        cmd = commands.add_parser(name)
        cmd.add_argument('--context', required=True, type=Path)
        cmd.add_argument('--assessment', required=True, type=Path)
        if name == 'record-delivery':
            cmd.add_argument('--workbook', required=True, type=Path)
            cmd.add_argument('--message-ref', required=True)
    args = parser.parse_args(argv)
    try:
        if args.command == 'init':
            initialize(args.run_dir, args.project, args.properties, args.token_cache, args.environment,
                       args.target, read(args.request), args.timezone, context_path=args.context,
                       assessment_path=args.assessment, delivery_path=args.delivery, evidence_root=args.evidence_root)
            return 0
        with exclusive(args.run_dir):
            workflow = Workflow(args.run_dir)
            if args.command == 'prepare':
                result = workflow.prepare(args.kind, args.source, args.rules, context=args.context,
                                          assessment=args.assessment, delivery=args.delivery)
            elif args.command == 'submit':
                result = workflow.submit(args.kind, args.approve_sha256)
                if not args.submit_only:
                    result = workflow.resume()
            elif args.command == 'resume':
                result = workflow.resume(monitor=not args.once, interval=args.interval, timeout=args.timeout)
            else:
                workflow.binding()
                context, assessment = read(args.context), read(args.assessment)
                workflow.check_context(context)
                root = args.run_dir.resolve() / 'evidence'
                if args.command == 'refresh-plan':
                    result = {'refresh': refresh_plan(context, assessment, root)}
                else:
                    prerequisite_gate.check(context, assessment, root, 'learningClassrooms')
                    path = args.workbook.resolve()
                    if not path.is_relative_to(root):
                        raise ValueError('Delivered workbook must be in the workflow evidence directory')
                    result = {k: context[k] for k in ('schemaVersion', 'runId', 'target', 'requestFingerprint')}
                    result.update(resourceType='learningClassrooms', presented=True, messageRef=args.message_ref,
                                  presentedAt=datetime.now(timezone.utc).isoformat(),
                                  contextFingerprint=prerequisite_gate.foundation.fingerprint(context),
                                  assessmentFingerprint=prerequisite_gate.foundation.fingerprint(assessment),
                                  evidenceRefs=[{'path': path.relative_to(root).as_posix(),
                                                'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}])
                    write(root / 'delivery.json', result)
            print(json.dumps(result, indent=2), flush=True)
        return 0
    except (ValueError, OSError, KeyError, TypeError, RuntimeError, subprocess.SubprocessError, loader.DataLoadError) as error:
        # Providers own detailed sanitized diagnostics; never dump arbitrary raw responses.
        import learning_resource_sets as resource_sets
        if isinstance(error, resource_sets.SetAccessBlocked):
            print(json.dumps(error.recovery), file=sys.stderr)
        elif isinstance(error, loader.DataLoadError):
            print(report.render_error_report(error), file=sys.stderr)
        elif isinstance(error, subprocess.SubprocessError):
            print('Packaged provider command failed; retain the checkpoint and correct its prerequisite before resuming.', file=sys.stderr)
        else:
            print('Classroom workflow stopped: ' + str(error), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
