"""Prepare, approve once, copy and independently verify a Course through Core REST.

Use --dry-run for local input validation. Normal mode emits one live-session
preview and accepts approve/status/cancel on stdin. Saved previews cannot submit.
"""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

import argparse
from copy import deepcopy
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import sys
import uuid

from catalog_access import assess_access, assess_scope, binding, fingerprint, validate_envelope
import catalog_identity
import course_copy_contract as C
import course_child_eligibility as items
import course_parent_create as titles
import course_cap_replacement as caps
from community_create_resolver import REPO, VERSION, module, resource
from community_create_handoff import inside


def projected(value, *, translation=False):
    """Stable visible business metadata, excluding generated keys and signed URLs.

    This is not a binary-content or hidden-profile verifier. Keep duplicate rows
    (multiset comparison), numbers/types and audience sourceTypeId references.
    """
    if isinstance(value, list):
        return sorted((projected(x, translation=translation) for x in value), key=lambda x: json.dumps(x, sort_keys=True))
    if not isinstance(value, dict):
        return value
    return {k: projected(v, translation=translation) for k, v in value.items()
            if k not in ('links', '@context', 'learnRelationNumber', 'CreatedBy', 'LastUpdatedBy',
                         'ObjectVersionNumber', 'objectVersionNumber', 'Position', 'ProcessedDate')
            and not (translation and k in ('learningItemNumber', 'learningItemTitle', 'Name', 'title', 'name'))
            and not k.lower().endswith(('date', 'url', 'link', 'location', 'trackerid'))
            and (not k.lower().endswith('id') or k in ('sourceTypeId', 'instructorId'))}


def identity(course):
    C.require(course.get('learningItemType') == 'ORA_COURSE', 'source is not a Course')
    items.number(course.get('learningItemNumber'))
    items.item_id(course.get('learningItemId'))
    C.require(isinstance(course.get('learningItemStatus'), str) and bool(course['learningItemStatus'])
              and isinstance(course.get('learningItemTitle'), str) and bool(course['learningItemTitle']),
              'complete current Course identity required')
    C.effects(course)


def child_rows(reads, course):
    return {name: reads.pages(items.link(course, 'child', C.PATH, name)) for name in C.COLLECTIONS}


def audiences(reads, course):
    from self_paced_audience import PATH, ROOT, AUDIENCE_FINDER, require_audience_finder
    require_audience_finder(resource(reads.get(PATH + '/describe'), ROOT))
    rows = reads.pages(PATH, {'finder': AUDIENCE_FINDER + ';learningItemId=' + str(course['learningItemId'])})
    for row in rows:
        C.require(str(row.get('learningItemId')) == str(course['learningItemId'])
                  and row.get('sourceType') and row.get('sourceType') != 'ORA_LEARN_ADMIN_CATALOG'
                  and row.get('sourceTypeId') is not None, 'audience finder returned an incomplete or foreign row')
    return projected(rows)


def collect_observation(request, envelope, schema, registration, describe, reads):
    """Only current independently collected observations qualify; never saved flags."""
    titles.require_reads(request, envelope, reads)
    access = assess_access(request, envelope)
    C.require(access['status'] == 'satisfied', 'verify exact Copy functional access before source preparation')
    metadata = C.metadata(describe, schema, registration, reads.host)
    titles.verify_describe(describe)
    course = items.resolve(reads, C.PATH, request['object_key'])
    identity(course)
    C.require(request.get('object_id') is None or items.item_id(course['learningItemId']) == str(request['object_id']), 'source ID differs')
    C.require(course['learningItemTitle'].strip().casefold() != request['inputs']['learningItemTitle'].strip().casefold(),
              'choose a title distinct from the source')
    source_req = {**request, 'cap_number': course.get('learningItemCatalogProfileNumber')}
    # The automatically reviewed Copy mappings are all-items grants. Custom
    # grants still require separately bound security-owner source/destination evidence.
    source_scope = assess_scope(source_req, access, envelope.get('source_cap'), envelope.get('source_object_access'))
    destination_scope = assess_scope(request, access, envelope.get('cap'), envelope.get('object_access'))
    C.require(source_scope['status'] == destination_scope['status'] == 'satisfied', 'source and destination scopes required')
    cap_result = reads.cap(request['cap_number'])
    cap = caps.profile(cap_result, request, request['cap_number'])
    C.require(cap.get('status') == 'ORA_ACTIVE' and (cap.get('processingStatus') == 'ORA_PROCESSING_SUCCEEDED'
        or cap.get('isSystemDefault') in (True, 'Y') and cap.get('visibility') == 'ORA_EVERYONE'
        and 'processingStatus' in cap and cap['processingStatus'] is None), 'destination CAP is not usable')
    collections = child_rows(reads, course)
    # Nonzero source usage does not forbid Copy; it is disclosed and left intact.
    C.metric_values(collections['metrics'], course['learningItemId'])
    matches = titles.page_rows(titles.search(reads, request['inputs']['learningItemTitle']),
                              request['inputs']['learningItemTitle'])
    C.require(not matches, 'new title already exists; reconcile any previous attempt before copying')
    copied = {k: deepcopy(course[k]) for k in C.COPIED_FIELDS if k in course}
    for required in ('learningItemType', 'learningItemFormat', 'learningItemVisibility'):
        C.require(required in copied, 'source business baseline incomplete: ' + required)
    fact = {**{k: deepcopy(envelope[k]) for k in ('binding', 'checked_at', 'expires_at')},
            'provider': C.PROVIDER, 'source': C.SOURCE, 'contract': C.CONTRACT, 'complete': True,
            'course': {k: deepcopy(course.get(k)) for k in ('learningItemId', 'learningItemNumber',
                'learningItemTitle', 'learningItemStatus', 'learningItemVisibility', 'learningItemCatalogProfileNumber',
                'learningItemLastModifiedDate')},
            'copied_fields': copied, 'collections': {k: projected(v, translation=k == 'translations') for k, v in collections.items()},
            'source_metrics': C.metric_values(collections['metrics'], course['learningItemId']),
            'source_audiences': audiences(reads, course) if course['learningItemVisibility'] == 'PRIVATE' else [],
            'copy_effects': C.effects(course), 'no_assignments_contract': C.CONTRACT,
            'duplicate_title_matches': matches, 'payload': C.payload(request), 'metadata': metadata,
            'cap_usable': True, 'destination_cap': cap, 'source_scope': source_scope['status'],
            'destination_scope': destination_scope['status']}
    fact['course']['learningItemId'] = str(course['learningItemId'])
    return fact


def exception_evidence(request, fact):
    return {**{k: deepcopy(fact[k]) for k in ('binding', 'checked_at', 'expires_at')},
            'provider': C.PROVIDER, 'source': C.SOURCE,
            'checks': [{'name': k, 'result': 'pass', 'evidence_ref': C.SOURCE + '#' + k}
                       for k in ('declared_exception', 'loader_operation_unavailable', 'exact_payload', 'current_state')]}


def runbook(project, reads):
    guard = module('course_copy_runbook_guard', 'core/runbook/scripts/runbook_guard.py')
    value = guard.require_project_runbook(project)
    C.require(guard.server_identity(reads.host) == value['serverUrl']
              and reads.runbook_ref == str(value['workerJourneyId']), 'active Run Book target differs')
    context = Path(project) / 'artifacts/shared/runbook/current/task-context.json'
    doc = json.loads(context.read_text())
    rows = [r for r in doc.get('tasks', []) if r.get('task_code') == 'CUSTOM_COURSES']
    expected = Path(__file__).resolve().parents[1] / 'manage-courses'
    C.require(len(rows) == 1 and (REPO / rows[0].get('skill_path', '')).resolve() in (expected, expected / 'SKILL.md'),
              'canonical Manage Courses task context required')
    C.require(rows[0].get('task_name') == 'Manage Courses' and type(rows[0].get('sequence')) is int
              and rows[0]['sequence'] > 0, 'exact Course task name and sequence required')
    return {'runbook': value, 'task_context_fingerprint': fingerprint(doc)}


def source_fingerprint():
    area = Path(__file__).resolve().parents[1]
    files = [Path(__file__), area / 'scripts/course_copy_contract.py', area / 'scripts/catalog_access.py',
             area / 'scripts/catalog_preflight.py', area / 'scripts/catalog_foundations.py',
             area / 'manage-courses/SKILL.md', area / 'manage-courses/references/copy-course.md',
             area / 'manage-courses/references/access-contract.json',
             area / 'manage-courses/references/foundation-contract.json']
    return fingerprint({str(p.relative_to(area)): p.read_text() for p in files})


def stable(fact):
    return fingerprint({k: v for k, v in fact.items() if k not in ('binding', 'checked_at', 'expires_at')})


def save_new(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with path.open('x', encoding='utf-8') as stream:
        path.chmod(0o600)
        json.dump(value, stream, indent=2)
        stream.write('\n')
        stream.flush()
        os.fsync(stream.fileno())


def send_once(reads, action):
    """Core transport once. Existing private cache only; never mutation auth retry."""
    C.require(action['method'] == 'POST' and action['path'] == C.ACTION, 'only the exact Course Copy action is writable')
    auth = module('course_copy_auth', 'core/auth/fusion-oauth-authentication/scripts/fusion_auth.py')
    core = module('course_copy_rest', 'core/fusion-api/rest-api-client/scripts/rest_client_common.py')
    props = learning_security.checked_properties(auth.read_properties(reads.properties))
    C.require(props.get('environment') == reads.environment and props.get('restBaseUrl', '').rstrip('/') == reads.host,
              'configured target changed')
    props = {**props, **auth.oauth_endpoints(props)}
    token = auth.load_file_cached_access_token(auth.token_cache_path(props, str(reads.token_cache)), props)
    C.require(token is not None, 'existing sign-in unavailable; renew through Core before a new preview')
    raw, _, status = core.request_bytes(props, core.build_url(props, C.ACTION, {}), method='POST',
        access_token=token, headers=action['headers'], json_body=action['body'], timeout=45)
    return status, json.loads(raw)


class Session:
    """One in-memory preview. No file-based approval, restore, replay or batch."""
    def __init__(self, request, project, output, *, reads=None, collector=None, sender=send_once):
        from catalog_foundations import FoundationReads, collect
        self.request = C.normalize(request)
        self.project = Path(project).resolve(strict=True)
        self.output = Path(output).resolve()
        C.require(inside(self.project, REPO / 'project') and inside(self.output, self.project)
                  and not self.output.exists(), 'use a new selected-project output directory')
        self.reads = reads or FoundationReads(self.project, 'manage-courses')
        self.collector = collector or (lambda r: collect(r, self.project,
            properties=self.reads.properties, token_cache=self.reads.token_cache))
        self.sender = sender
        self.preview_id = uuid.uuid4().hex
        self.dispatched = self.closed = False
        C.require(Path(getattr(self.reads, 'project', self.project)).resolve() == self.project,
                  'reader belongs to a different project')
        self.context = runbook(self.project, self.reads)
        self.sources = source_fingerprint()
        self.request, self.evidence = self.collector(self.request)
        self.fact = self.evidence.get('foundations', {}).get('copy_snapshot', {})
        self.output.mkdir(mode=0o700, parents=True)
        import catalog_preflight
        readiness = catalog_preflight.assess(self.request, self.evidence, stage='final', artifact_bytes=C.encoded(self.request))
        save_new(self.output / 'readiness.json', readiness)
        self.ready()
        save_new(self.output / 'snapshot.json', self.fact)
        save_new(self.output / 'proposal.json', self.preview())

    def ready(self):
        import catalog_preflight
        check = catalog_preflight.assess(self.request, self.evidence, stage='final', artifact_bytes=C.encoded(self.request))
        C.require(check['execution_approval_ready'], 'copy readiness incomplete; inspect the declared dependency findings')
        return check

    def preview(self):
        return {'state': 'awaiting_approval', 'previewId': self.preview_id,
                'environment': self.request['environment'], 'host': self.request['host'],
                'source': self.fact['course'], 'destination_cap': self.request['cap_number'],
                'action': C.payload(self.request), 'effects': self.fact['copy_effects'],
                'source_usage': self.fact['source_metrics'], 'automaticRetry': False,
                'approval_scope': 'Exactly one Copy POST; independent GET verification only. No activity association, activation, audience edits or ESS submission.'}

    def approve(self, preview_id, *, user_authorized=False):
        C.require(not self.closed and not self.dispatched and user_authorized is True
                  and preview_id == self.preview_id, 'explicit current live-preview approval required')
        self.ready()  # An expired preview cannot silently renew its approval.
        C.require(self.sources == source_fingerprint() and self.context == runbook(self.project, self.reads),
                  'source or Run Book changed; prepare and approve again')
        fresh_request, fresh_evidence = self.collector(self.request)
        fresh_fact = fresh_evidence.get('foundations', {}).get('copy_snapshot', {})
        C.require(fresh_request == self.request and stable(fresh_fact) == stable(self.fact),
                  'source, title, CAP, copy effects or metadata changed; prepare and approve again')
        self.evidence, self.fact = fresh_evidence, fresh_fact
        self.ready()
        C.require(self.sources == source_fingerprint() and self.context == runbook(self.project, self.reads),
                  'execution binding changed during immediate checks')
        folder = self.project / 'state/manage-courses/copy-attempts'
        # Stable source/title key also blocks a newly prepared session after an
        # uncertain request. A failed response may follow the first server commit.
        key = fingerprint({'host': self.request['host'], 'source': self.fact['course']['learningItemId'],
                           'title': self.request['inputs']['learningItemTitle'].strip().casefold()})
        self.attempt = folder / (key + '.json')
        record = {'status': 'dispatching', 'operation': 'copy', 'environment': self.request['environment'],
                  'host': self.request['host'], 'binding': binding(self.request), 'previewId': self.preview_id,
                  'action_fingerprint': fingerprint(C.payload(self.request)), 'source_number': self.request['object_key'],
                  'snapshot_fingerprint': stable(self.fact),
                  'new_title': self.request['inputs']['learningItemTitle'], 'started_at': datetime.now(timezone.utc).isoformat(),
                  'automaticRetry': False, 'proposal_ref': str(self.output / 'proposal.json')}
        save_new(self.attempt, record)  # Persistence must succeed before dispatch.
        self.dispatched = self.closed = True
        result = {**record, 'status': 'outcome_unknown', 'new_course_number': None,
                  'recommended_action': 'Reconcile exact new title and any returned number. Never submit Copy again automatically.'}
        try:
            status, body = self.sender(self.reads, C.payload(self.request))
            result['http_status'] = status
            result['new_course_number'] = C.returned_number(status, body)
            C.require(result['new_course_number'] != self.request['object_key'], 'Copy returned the source identity')
            result['status'] = 'accepted'
        except Exception as exc:
            # Do not retain server bodies, arbitrary exception text or tokens.
            result['failure_class'] = ('process timeout' if isinstance(exc, TimeoutError) else
                'auth/authz' if (getattr(exc, 'status_code', None) or result.get('http_status')) in (401, 403) else
                'transport/environment' if isinstance(exc, (RuntimeError, OSError)) else 'Fusion API')
        save_new(self.output / 'submission.json', result)
        if result['status'] == 'accepted':
            verified = verify(self.request, self.fact, result, self.reads, read_evidence=self.evidence)
            save_new(self.output / 'verification.json', verified)
            return verified
        return result


def verify(request, fact, submission, reads, *, read_evidence=None):
    """Receipt-correlated readback; failure never causes a new write."""
    result = {'outcome': 'UNVERIFIED', 'operation': 'copy', 'checks': {}, 'errors': [],
              'environment': request['environment'], 'automaticRetry': False,
              'verification_limits': fact['copy_effects']['verification_limits']}
    try:
        titles.require_reads(request, read_evidence, reads)
        C.require(submission.get('status') == 'accepted' and submission.get('binding') == binding(request)
                  and submission.get('action_fingerprint') == fingerprint(C.payload(request))
                  and submission.get('snapshot_fingerprint') == stable(fact),
                  'exact accepted copy receipt required')
        C.require(all(getattr(reads, k) == request[k] for k in ('environment', 'host', 'runbook_ref')),
                  'readback target or Run Book changed')
        number = items.number(submission['new_course_number'])
        C.require(number != request['object_key'], 'new number must differ from source')
        target = items.resolve(reads, C.PATH, number)
        identity(target)
        children = child_rows(reads, target)
        checks = result['checks']
        checks['new_identity'] = (str(target['learningItemId']) != fact['course']['learningItemId']
                                  and target['learningItemNumber'] == number)
        checks['draft'] = target['learningItemStatus'] == 'ORA_DRAFT'
        checks['new_title'] = target['learningItemTitle'] == request['inputs']['learningItemTitle']
        checks['destination_cap'] = target.get('learningItemCatalogProfileNumber') == request['cap_number']
        checks['copied_fields'] = all(k in target and target[k] == v for k, v in fact['copied_fields'].items())
        checks['activities_absent'] = children['activities'] == []
        checks['assignments_absent'] = all(v == 0 for v in C.metric_values(children['metrics'], target['learningItemId']).values())
        checks['new_usage_absent'] = children['whereUsed'] == [] and children['changeRequests'] == []
        checks['copied_child_metadata'] = all(projected(children[k], translation=k == 'translations') == fact['collections'][k]
            for k in ('courseDefaultInstructorDetails', 'assets', 'relatedMaterials', 'translations'))
        checks['audience_configuration'] = (audiences(reads, target) == fact['source_audiences']
            if fact['course']['learningItemVisibility'] == 'PRIVATE' else True)
        source = items.resolve(reads, C.PATH, request['object_key'])
        source_children = child_rows(reads, source)
        checks['source_preserved'] = (all(str(source.get(k)) == str(v) for k, v in fact['course'].items())
            and {k: projected(v, translation=k == 'translations') for k, v in source_children.items()} == fact['collections'])
        result.update(new_course_number=number, new_course_id=str(target['learningItemId']),
                      source_course_number=request['object_key'])
        result['outcome'] = 'VERIFIED' if all(checks.values()) else 'ISSUES'
    except Exception:
        result['errors'].append({'failure_class': 'Fusion API', 'message': 'Independent Copy readback incomplete; reconcile the accepted receipt without replay.'})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--request', type=Path, required=True)
    parser.add_argument('--project-root', type=Path)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    session = None
    try:
        request = C.normalize(json.loads(args.request.read_text()))
        if args.dry_run:
            print(json.dumps({'status': 'input_validated', 'action': C.payload(request), 'external_calls': False}))
            return 0
        C.require(args.project_root is not None and args.output is not None, 'project and new output directory required')
        C.require(inside(args.request, args.project_root), 'request must belong to the selected project')
        session = Session(request, args.project_root, args.output)
        print(json.dumps(session.preview()), flush=True)
        for line in sys.stdin:
            command = json.loads(line)
            if command == {'command': 'cancel'}:
                session.closed = True
                print(json.dumps({'state': 'cancelled', 'external_mutation': False}), flush=True)
                return 0
            if command == {'command': 'status'}:
                print(json.dumps(session.preview()), flush=True)
                continue
            C.require(set(command) == {'command', 'previewId', 'user_authorized'} and command['command'] == 'approve',
                      'use approve, status or cancel on this live session')
            result = session.approve(command['previewId'], user_authorized=command['user_authorized'])
            print(json.dumps(result), flush=True)
            return 0 if result.get('outcome') == 'VERIFIED' else 2
        return 2  # EOF invalidates in-memory approval; it never dispatches.
    except Exception as exc:
        result = {'status': 'blocked', 'stage': 'copy_preparation' if session is None else 'copy_execution',
                  'failure_class': ('process timeout' if isinstance(exc, TimeoutError) else
                      'artifact persistence' if isinstance(exc, OSError) else
                      getattr(exc, 'failure_class', 'input validation' if session is None else 'approval blocker')),
                  'message': 'Copy did not complete. Inspect current readiness and any reserved attempt; never replay an uncertain write.',
                  'environment': locals().get('request', {}).get('environment'),
                  'recommended_action': 'Inspect readiness.json and any saved attempt/receipt. Resolve missing evidence or reconcile uncertain effects before preparing another exact approval.',
                  'automaticRetry': False}
        if args.project_root and args.output:
            try:
                C.require(inside(args.output, args.project_root) and inside(args.project_root, REPO / 'project'), 'unsafe diagnostic path')
                save_new(args.output / ('diagnostic-' + uuid.uuid4().hex + '.json'), result)
            except Exception:
                result['diagnostic_persistence'] = 'failed'
        print(json.dumps(result))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
