"""REC-LOOKUPS Directs manager identity; reuses Learning Audience/Core GETs.

No profile writes, audience expansion, eligibility assertions or load approval.
Retain reviews in the current process; never reconstruct choices from disk.
"""
import copy
from datetime import datetime, timezone
import hashlib
import hmac
import json
from pathlib import Path
import secrets
import sys
import time

import recommendation_contract as C
import recommendation_mapping as M
from recommendation_withdrawal_guard import origin

_OWNER = Path(__file__).resolve().parents[3] / 'learning-audience/scripts'
# Same owner module names used by Learning Audience's supported CLI.
_previous_path = list(sys.path)
try:
    sys.path.insert(0, str(_OWNER))
    import person_lookup as owner
finally:
    sys.path[:] = _previous_path

_KEY = secrets.token_bytes(32)
MAX_AGE = 300
MAX_SECONDS = 120
TASK = 'CUSTOM_MANAGE_RECOMMENDATION_PROFILES'


def _now():
    return datetime.now(timezone.utc)


def _seal(value):
    body = {k: v for k, v in value.items() if k != 'seal'}
    return hmac.new(_KEY, json.dumps(body, sort_keys=True).encode(), hashlib.sha256).hexdigest()


def _binding(unit, scope):
    C.require(isinstance(scope, dict) and set(scope) == {'environment', 'host', 'principal', 'runbook', 'task'},
              'Exact Directs target, principal, Run Book and task required')
    for field in scope: C.text(scope[field], field)
    origin(scope['host'])
    C.require(scope['task'] == TASK,
              'Invalid Directs target or task')
    C.identifier(scope['runbook'], 'Run Book')
    C.require(unit.get('status') == 'local_ready' and not unit.get('errors'), 'Locally valid profile required')
    values = [(i, row['audience']) for i, row in enumerate(unit['audiences'])
              if row['audience'].get('method') == 'Directs']
    C.require(values and len(values) <= 200, 'Expected one to 200 Directs references')
    for _, audience in values:
        C.require(set(audience) == {'method', 'reference'}, 'Directs requires an exact manager name')
        owner.rules.normalize_reference({'kind': 'full_name', 'value': audience['reference']})
    return {'scope': copy.deepcopy(scope), 'inputFingerprint': M.unit_fingerprint(unit)}, values


class BoundReads:
    """Pin owner transport and authenticated principal within a shared deadline."""
    def __init__(self, reads, scope, *, clock=time.monotonic):
        self.reads, self.scope, self.clock = reads, scope, clock
        self.deadline = clock() + MAX_SECONDS

    def _read(self, resource, query, timeout=60):
        C.require(self.reads.origin == self.scope['host'] and self.reads.environment == self.scope['environment'],
                  'Directs reader target changed')
        remaining = self.deadline - self.clock()
        if remaining <= 0: owner.rules.fail('process_timeout', 'Directs lookup deadline exhausted')
        body = self.reads.get(resource, query, min(timeout, remaining))
        if self.clock() >= self.deadline: owner.rules.fail('process_timeout', 'Late Directs response')
        return body

    def principal(self):
        body = self._read('selfDetails', {'fields': 'Username', 'onlyData': 'true', 'limit': 2, 'offset': 0})
        items = body.get('items')
        if not (isinstance(items, list) and len(items) == 1 and body.get('hasMore') is False
                and body.get('offset', 0) == 0 and isinstance(items[0], dict)
                and items[0].get('Username') == self.scope['principal']):
            owner.rules.fail('auth_authz', 'Signed-in Fusion principal differs; repeat identity qualification')

    def get(self, resource, query, timeout):
        C.require(resource == 'workersLov', 'Only the existing worker identity lookup is selected')
        self.principal()
        result = self._read(resource, query, timeout)
        self.principal()
        return result


def capture_audiences(unit, scope, reads, *, choices=None, reviews=None):
    """Return existing mapper rows for Directs only; other audience routes stay separate.

    choices[index] = {'label': 'C2', 'version': displayed_version}.
    reviews[index] is the original in-memory review, bound to input/target/index.
    Unique exact names require no question. Technical failures are blockers.
    """
    binding, audiences = _binding(unit, scope)
    choices, reviews = choices or {}, reviews or {}
    indexes = {i for i, _ in audiences}
    C.require(isinstance(choices, dict) and isinstance(reviews, dict)
              and all(type(i) is int and i in indexes for i in set(choices) | set(reviews)),
              'Unknown Directs choice/review index')
    bound = BoundReads(reads, scope)
    result = {'status': 'resolved_locally', 'audiences': [], 'reviews': {}, 'questions': [],
              'blockers': [], 'identities': [], 'liveReady': False, **binding}
    context = {**scope, 'inputFingerprint': binding['inputFingerprint']}
    for index, audience in audiences:
        try:
            expected = {**binding, 'index': index, 'input': audience}
            review = reviews.get(index)
            if review is not None:
                C.require(isinstance(review, dict) and isinstance(review.get('seal'), str)
                          and hmac.compare_digest(review['seal'], _seal(review))
                          and all(review.get(k) == v for k, v in expected.items()),
                          'Directs review changed or belongs to another input/session')
                age = (_now() - datetime.fromisoformat(review['observedAt'])).total_seconds()
                C.require(0 <= age <= MAX_AGE, 'Directs review expired; repeat name lookup')
                found = review['found']
            else:
                C.require(index not in choices, 'Retained Directs review required for a choice')
                found = owner.lookup(bound.get, {'kind': 'full_name', 'value': audience['reference']}, context)
                review = {**copy.deepcopy(expected), 'found': found, 'observedAt': _now().isoformat()}
                review['seal'] = _seal(review)
            result['reviews'][index] = copy.deepcopy(review)
            if found['status'] == 'selection_required':
                choice = choices.get(index)
                if choice is None:
                    display = [{k: row.get(k) for k in ('label', 'DisplayName', 'PersonNumber',
                               'DepartmentName', 'LocationName', 'AssignmentStatusType')}
                               for row in found['candidates']]
                    result['questions'].append({'index': index, 'reference': audience['reference'],
                        'status': 'ambiguous', 'choices': display, 'version': found['version'],
                        'message': 'More than one person has this name. Which manager do you mean?'})
                    continue
                C.require(isinstance(choice, dict) and set(choice) == {'label', 'version'}, 'Explicit displayed choice required')
                person_id = owner.rules.select_candidate(found, choice['version'], choice['label'], context)
                prior = next(p for p in found['people'] if p['PersonId'] == person_id)
            else:
                C.require(found['status'] == 'resolved' and index not in choices, 'Unexpected Directs lookup state or choice')
                prior = found['person']; person_id = prior['PersonId']
            fresh = owner.lookup(bound.get, {'kind': 'person_id', 'value': person_id}, context)['person']
            C.require(fresh == prior, 'Manager identity changed during recheck; repeat name lookup')
            C.require(0 <= (_now() - datetime.fromisoformat(review['observedAt'])).total_seconds() <= MAX_AGE,
                      'Directs review expired during recheck; repeat name lookup')
            result['audiences'].append({'input': copy.deepcopy(audience), 'id': C.identifier(person_id, 'Manager PersonId'),
                                       'sourceType': 'ORA_DIRECTS', 'identityType': 'ManagerPersonId'})
            result['identities'].append({'index': index, 'person': fresh, 'recheckedAt': _now().isoformat(),
                                         'identityType': 'ManagerPersonId'})
        except owner.rules.PersonResolutionError as exc:
            if exc.code == 'no_match':
                result['questions'].append({'index': index, 'reference': audience['reference'], 'status': 'not_found',
                    'message': 'No accessible exact manager name matched. Check the name; global absence is unverified.'})
            else:
                result['blockers'].append({'index': index, 'failureClass': exc.code, 'message': str(exc)})
        except (C.ContractError, OSError, TimeoutError, ValueError) as exc:
            result['blockers'].append({'index': index, 'failureClass': 'identity_or_transport',
                                      'message': str(exc) if isinstance(exc, C.ContractError) else 'Manager lookup unavailable; inspect Core diagnostics'})
    if result['questions'] or result['blockers']:
        result['audiences'] = []; result['identities'] = []
        result['status'] = ('needs_user_input_and_blocked' if result['questions'] and result['blockers'] else
                            'blocked' if result['blockers'] else 'needs_user_input')
    return result


def prepare_and_capture_audiences(project, unit, scope, *, choices=None, reviews=None):
    """Ordinary REC-LOOKUPS entry, not an offline intake or write shortcut."""
    _binding(unit, scope)
    state = json.loads((Path(project) / 'state/project-state.json').read_text())
    control = state.get('runbook_control', {})
    C.require(control.get('status') == 'active' and control.get('active_runbook_ref') == scope['runbook']
              and control.get('server_url', '').rstrip('/') == scope['host'], 'Active matching Run Book required')
    root = next(p for p in Path(__file__).resolve().parents if (p/'schemas/skill-manifest.schema.json').exists())
    reads = owner.SharedPersonReads(root/'core/auth/fusionEnv.properties', scope['host'], scope['environment'])
    reads.check_target()
    return capture_audiences(unit, scope, reads, choices=choices, reviews=reviews)
