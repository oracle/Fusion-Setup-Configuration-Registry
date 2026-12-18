"""Bounded private work-ticket input GETs; never imports, approval or delivery.

The active task supplies a trusted owner context reader after its identity and
lookup checks. JSON flags cannot mint a current acquisition result. Unknown
private API support, DSP or person/profile mapping remains an explicit blocker.
"""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import hashlib
import hmac
import re
import secrets
import time
from urllib.parse import quote, unquote

import recommendation_contract as C
import recommendation_discovery as D
import recommendation_intake as I
from recommendation_withdrawal_guard import origin

CATEGORY = 'ORA_WLF_RECOM_SKILL_BY_TICKET'
EVENT = 'ORA_WLF_EXT_TICKET_EVENT'
CONTRACT = 'work-ticket-inputs-v1'
PRIVATE_READ = 'external-recommendations-private-get-v1'
BASE = '/hcmRestApi/resources/11.13.18.05/'
ROOT = BASE + 'wlfExternalRecommendations'
EVENTS = BASE + 'wlfExternalSourceEvents'
SOURCE = 'ora_reference_lookups.md'
TTL = 900
MAX_SECONDS = 180
MAX_PROFILES = 100
MAX_ROWS = 2000
MAX_PAGES = 20
_FIELDS = {
    'wlfExternalRecommendations': ('ExternalRecommendationId', 'ProfileId', 'ExternalId', 'ExternalVendor', 'ActiveFlag'),
    'recommendationItems': ('ExternalRecomItemId', 'ExternalRecommendationId', 'ContentItemId', 'ValidationStatus'),
    'itemSourceRelationships': ('ExternalItemSourceRlatId', 'ExternalRecomItemId', 'ExternalSourceEventId', 'ExternalId'),
    'wlfExternalSourceEvents': ('ExternalSourceEventId', 'ExternalId', 'EventType', 'Source'),
}
_IDS = {name: fields[0] for name, fields in _FIELDS.items()}
_KEY = secrets.token_bytes(32)


class ReadFailure(C.ContractError):
    def __init__(self, failure_class, message):
        super().__init__(message)
        self.failure_class = failure_class


def applies(request):
    return request.get('operation') == 'create' and any(
        row.get('recommendationCategory') == CATEGORY for row in request.get('recommenderConfig', []))


def requirement(request):
    return ([{'phase': 'reference_lookup', 'status': 'pending_observation', 'category': CATEGORY,
              'reader': 'recommendation_external_inputs.capture', 'liveReady': False}]
            if applies(request) else [])


def _id(value):
    C.require(type(value) is int or isinstance(value, str), 'Lossless positive identifier required')
    value = str(value)
    C.require(re.fullmatch(r'[1-9][0-9]{0,17}', value) is not None, 'Invalid identifier')
    return value


def _key(row):
    context = row.get('@context')
    key = context.get('key') if isinstance(context, dict) else None
    C.require(isinstance(key, str) and 0 < len(key) <= 1024 and key not in ('.', '..')
              and not any(c in '/\\%' or ord(c) < 33 or ord(c) == 127 for c in key),
              'Current opaque context key required')
    return quote(key, safe='')


def _path(path):
    C.require(isinstance(path, str) and '?' not in path and '#' not in path, 'Undeclared input GET path')
    part = r'[^/]+'
    pattern = re.escape(ROOT) + r'(?:/' + part + r'(?:/child/recommendationItems(?:/' + part + r'(?:/child/itemSourceRelationships(?:/' + part + r')?)?)?)?)?'
    C.require(re.fullmatch('(?:' + pattern + '|' + re.escape(EVENTS) + r'(?:/' + part + r')?)(?:/describe)?', path),
              'Undeclared input GET path')
    for segment in path.split('/'):
        decoded = unquote(segment)
        C.require(decoded not in ('.', '..') and not any(c in '/\\%' or ord(c) < 32 or ord(c) == 127 for c in decoded),
                  'Unsafe input GET path')
    C.require('/action/' not in path, 'Actions are not an input reader')


def _binding(request, scope):
    C.prepare(request)  # Preserve every existing operation/audience/current-role guard.
    C.require(applies(request), 'Work-ticket create required')
    origin(scope.get('host'))
    return D.binding(request, scope)


def _fresh(value, now):
    start, end = D.stamp(value['checkedAt']), D.stamp(value['validUntil'])
    C.require(start <= now < end <= start + timedelta(seconds=TTL), 'Input evidence expired or future-dated')


def _context(provider, request, scope, now, deadline):
    C.require(provider is not None and callable(getattr(provider, 'qualify', None)),
              'Owned private-read and audience/profile qualification provider unavailable')
    value = provider.qualify(deepcopy(request), deepcopy(scope), deadline=deadline)
    C.require(isinstance(value, dict) and set(value) == {
        'binding', 'checkedAt', 'validUntil', 'privateReadContract', 'category', 'eventType',
        'identityType', 'profileIds', 'audienceCoverage', 'accessScope', 'sourceReference'},
        'Incomplete owner input context')
    C.require(value['binding'] == _binding(request, scope) and value['privateReadContract'] == PRIVATE_READ
              and value['category'] == CATEGORY and value['eventType'] == EVENT
              and value['identityType'] == 'PersonTalentProfileId', 'Unqualified target/category/profile mapping')
    _fresh(value, now)
    ids = value['profileIds']
    C.require(isinstance(ids, list) and 0 < len(ids) <= MAX_PROFILES, 'Bounded person talent profiles required')
    ids = [_id(x) for x in ids]
    C.require(len(set(ids)) == len(ids) and value['audienceCoverage'] in ('sampled', 'complete')
              and value['accessScope'] in ('filtered', 'authoritative'), 'Invalid owner scope or duplicate profile')
    C.text(value['sourceReference'], 'Owner context source')
    return {**deepcopy(value), 'profileIds': ids}


class _Scan:
    def __init__(self, reads, scope, deadline, monotonic):
        self.reads, self.scope, self.deadline, self.clock = reads, scope, deadline, monotonic
        self.rows = 0
        self.schemas = []

    def get(self, path, query=None):
        _path(path)
        C.require(self.reads.host == self.scope['host'] and self.reads.principal == self.scope['principal'],
                  'Input reader target or principal changed')
        if self.clock() >= self.deadline:
            raise ReadFailure('process timeout', 'Work-ticket input read deadline exceeded')
        result = self.reads.get_before(path, query or {}, self.deadline)
        if self.clock() >= self.deadline:
            raise ReadFailure('process timeout', 'Late work-ticket response; input coverage incomplete')
        C.require(self.reads.host == self.scope['host'] and self.reads.principal == self.scope['principal'],
                  'Input reader target or principal changed')
        C.require(isinstance(result, dict), 'Invalid input response')
        return result

    def describe(self, path, name, filters):
        payload = self.get(path + '/describe')
        resources = payload.get('Resources')
        metadata = resources.get(name) if isinstance(resources, dict) else None
        C.require(isinstance(metadata, dict) and isinstance(metadata.get('attributes'), list),
                  'Current input Describe unavailable')
        attrs = metadata['attributes']
        C.require(all(isinstance(x, dict) and isinstance(x.get('name'), str) for x in attrs), 'Malformed input schema')
        names = {x['name']: x for x in attrs}
        C.require(len(names) == len(attrs) and set(_FIELDS[name]) <= set(names), 'Missing input read fields')
        C.require(all(names[f].get('queryable') is True for f in filters), 'Input filter is not queryable')
        for section in ('collection', 'item'):
            C.require(any(a.get('method') == 'GET' and not a.get('header') for a in
                          metadata.get(section, {}).get('actions', []) if isinstance(a, dict)),
                      'Required input GET is not advertised')
        self.schemas.append(I.digest(metadata))

    def pages(self, path, name, query=None):
        rows, seen, offset = [], set(), 0
        for _ in range(MAX_PAGES):
            page = self.get(path, {**(query or {}), 'fields': ','.join(_FIELDS[name]),
                                  'limit': '100', 'offset': str(offset), 'orderBy': _IDS[name] + ':asc'})
            values = page.get('items')
            C.require(isinstance(values, list) and type(page.get('count')) is int
                      and page['count'] == len(values) <= 100 and type(page.get('offset')) is int
                      and page['offset'] == offset and type(page.get('hasMore')) is bool,
                      'Incomplete or nonadvancing input pages')
            self.rows += len(values)
            C.require(self.rows <= MAX_ROWS, 'Work-ticket row budget exceeded')
            for row in values:
                C.require(isinstance(row, dict) and set(_FIELDS[name]) <= set(row), 'Incomplete input row')
                identity = _id(row[_IDS[name]])
                C.require(identity not in seen, 'Duplicate paginated input identity')
                seen.add(identity)
                rows.append(row)
            if not page['hasMore']:
                return rows
            C.require(bool(values), 'Empty nonfinal input page')
            offset += len(values)
        raise C.ContractError('Work-ticket page budget exceeded')

    def reread(self, path, name, expected):
        row = self.get(path, {'fields': ','.join(_FIELDS[name])})
        C.require(all(row.get(k) == expected[k] for k in _FIELDS[name]) and _key(row) == _key(expected),
                  'External input changed during verification')

    def walk(self, context):
        witnesses, mapped, matches, signatures = set(), set(), set(), []
        self.describe(ROOT, 'wlfExternalRecommendations', ('ProfileId',))
        self.describe(EVENTS, 'wlfExternalSourceEvents', ('ExternalSourceEventId',))
        for profile in context['profileIds']:
            for parent in self.pages(ROOT, 'wlfExternalRecommendations', {'q': 'ProfileId=' + profile}):
                C.require(_id(parent['ProfileId']) == profile, 'Foreign profile input')
                pid = _id(parent['ExternalRecommendationId']); parent_path = ROOT + '/' + _key(parent)
                items_path = parent_path + '/child/recommendationItems'
                self.describe(items_path, 'recommendationItems', ())
                for item in self.pages(items_path, 'recommendationItems'):
                    C.require(_id(item['ExternalRecommendationId']) == pid, 'Foreign parent item')
                    iid = _id(item['ExternalRecomItemId']); item_path = items_path + '/' + _key(item)
                    relations_path = item_path + '/child/itemSourceRelationships'
                    self.describe(relations_path, 'itemSourceRelationships', ())
                    for relation in self.pages(relations_path, 'itemSourceRelationships'):
                        C.require(_id(relation['ExternalRecomItemId']) == iid, 'Foreign item relationship')
                        eid = _id(relation['ExternalSourceEventId'])
                        events = self.pages(EVENTS, 'wlfExternalSourceEvents', {'q': 'ExternalSourceEventId=' + eid})
                        C.require(len(events) == 1 and _id(events[0]['ExternalSourceEventId']) == eid
                                  and events[0]['ExternalId'] == relation['ExternalId'], 'Unresolved or conflicting source event')
                        event = events[0]
                        signatures.append(I.digest([parent, item, relation, event]))
                        if event['EventType'] != context['eventType']:
                            continue
                        self.reread(parent_path, 'wlfExternalRecommendations', parent)
                        self.reread(item_path, 'recommendationItems', item)
                        self.reread(relations_path + '/' + _key(relation), 'itemSourceRelationships', relation)
                        self.reread(EVENTS + '/' + _key(event), 'wlfExternalSourceEvents', event)
                        token = I.digest([profile, pid, iid, eid])
                        witnesses.add(token); matches.add(profile)
                        if item['ContentItemId'] is not None:
                            _id(item['ContentItemId']); mapped.add(token)
                # Include empty parents/items in the stability signature too.
                signatures.append(I.digest(parent))
        return {'witnesses': sorted(witnesses), 'mapped': len(mapped), 'matched': len(matches),
                'signature': I.digest(sorted(signatures))}


def _sign(body):
    return {**body, 'seal': hmac.new(_KEY, I.digest(body).encode(), hashlib.sha256).hexdigest()}


def capture(request, scope, *, reads=None, context_reader=None, now=None, monotonic=time.monotonic):
    """REC-LOOKUPS trusted host entry. Never accepts JSON readiness overrides.

    context_reader is the owning workflow provider for private API support,
    current category/PersonTalentProfileId mapping and secured audience scope.
    Its absence blocks before reads/authentication. No production provider is
    invented here for mappings or DSP that have not yet been qualified.
    """
    current = now or D.clock()
    binding = _binding(request, scope)
    body = {'contract': CONTRACT, 'binding': binding, 'checkedAt': current.isoformat(),
            'validUntil': (current + timedelta(seconds=TTL)).isoformat(),
            'status': 'verification_incomplete', 'inputPresence': 'unknown', 'audienceCoverage': 'unknown',
            'mappingReadiness': 'unknown', 'serviceReadiness': 'unverified', 'skillEligibility': 'unverified',
            'witnessCount': 0, 'mappedSkillCount': 0, 'matchedProfileCount': 0,
            'externalCallsMade': False, 'errors': []}
    deadline = monotonic() + MAX_SECONDS
    try:
        context = _context(context_reader, request, scope, current, deadline)
        body['validUntil'] = min(D.stamp(context['validUntil']), D.stamp(body['validUntil'])).isoformat()
        body['audienceCoverage'] = context['audienceCoverage']
        body['externalCallsMade'] = True
        if reads is None:
            reads = CoreReads(scope['host'], deadline=deadline)
            C.require(reads._configuration.get('environment') == scope['environment'], 'Input environment differs')
        scan = _Scan(reads, scope, deadline, monotonic)
        value = scan.walk(context)
        # Requalify immutable owner scope; mapping/target drift invalidates all reads.
        C.require(_context(context_reader, request, scope, current, deadline) == context, 'Owner input scope changed')
        if not value['witnesses']:
            second = scan.walk(context)
            C.require(second == value, 'External input inventory changed')
        C.require(monotonic() < deadline, 'Input deadline exceeded')
        _fresh(body, current + timedelta(seconds=max(0, MAX_SECONDS - (deadline - monotonic()))))
        body.update(witnessCount=len(value['witnesses']), mappedSkillCount=value['mapped'],
                    matchedProfileCount=value['matched'], schemaFingerprint=I.digest(scan.schemas))
        body['inputPresence'] = ('present' if value['witnesses'] else 'absent'
            if context['accessScope'] == 'authoritative' and context['audienceCoverage'] == 'complete' else 'unknown')
        body['mappingReadiness'] = 'verified' if value['mapped'] else 'incomplete'
        if body['inputPresence'] == 'absent':
            body['status'] = 'inputs_absent'
        elif value['mapped'] and context['audienceCoverage'] == 'complete':
            body['status'] = 'verified_inputs'
        if body['status'] == 'verification_incomplete':
            body['errors'].append({'classification': 'catalog mismatch', 'message': 'Input mapping or audience coverage remains incomplete'})
    except (ValueError, KeyError, TypeError, AttributeError, OSError, TimeoutError) as exc:
        failure = getattr(exc, 'failure_class', 'process timeout' if isinstance(exc, TimeoutError) else
                          'auth/authz' if isinstance(exc, PermissionError) else 'transport/environment' if isinstance(exc, OSError) else 'catalog mismatch')
        # Never copy response bodies, URLs, person IDs or exception text into diagnostics.
        body.update(status='verification_incomplete', inputPresence='unknown', mappingReadiness='unknown')
        body['errors'] = [{'classification': failure, 'message': 'Work-ticket reader unavailable, invalid or incomplete; requalify through the owning workflow'}]
    return _sign(body)


def rule(request, scope, observation=None, *, source=SOURCE, now=None):
    """Validate acquired evidence at REC-LOOKUPS and again at REC-GATE."""
    result = {'source': source, 'status': 'not_applicable', 'issues': [], 'changes': []}
    if not applies(request):
        return result
    try:
        binding = _binding(request, scope)
        C.require(isinstance(observation, dict) and isinstance(observation.get('seal'), str), 'Missing session observation')
        body = {k: v for k, v in observation.items() if k != 'seal'}
        C.require(hmac.compare_digest(observation['seal'], _sign(body)['seal']) and body['binding'] == binding
                  and body['contract'] == CONTRACT, 'Changed, foreign or previous-session input observation')
        _fresh(body, now or D.clock())
        C.require(body['status'] == 'verified_inputs' and body['inputPresence'] == 'present'
                  and body['audienceCoverage'] == 'complete' and body['mappingReadiness'] == 'verified'
                  and body['mappedSkillCount'] > 0 and not body['errors'], 'Ticket inputs unverified')
        result.update(status='passed', validUntil=body['validUntil'])
    except (ValueError, TypeError, KeyError):
        result.update(status='blocked', issues=[{'severity': 'error', 'message':
            'Work-ticket inputs require fresh request-bound acquisition with qualified audience/profile mapping; input presence remains unverified'}])
    return result


class CoreReads(D.CoreReads):
    """Separate private-input allowlist over the existing Core-only transport."""
    READ_HEADERS = ('Cache-Control=no-cache', 'Pragma=no-cache')

    def __init__(self, host, *, deadline):
        self._initial_deadline = deadline
        super().__init__(host)

    def _principal(self, deadline=None):
        return super()._principal(self._initial_deadline if deadline is None else deadline)

    def get_before(self, path, query, deadline):
        _path(path)
        C.require(isinstance(query, dict) and set(query) <= {'q', 'fields', 'limit', 'offset', 'orderBy'},
                  'Undeclared input query')
        if 'q' in query:
            C.require(re.fullmatch(r'(?:ProfileId|ExternalSourceEventId)=[1-9][0-9]{0,17}', query['q']),
                      'Undeclared input filter')
        self._check_principal(deadline)
        result = self._read(path, query, deadline)
        self._check_principal(deadline)
        return result


GAP = 'qualified work-ticket external-input reader and selected-audience profile mapping'


class Readiness:
    """In-memory staged task adapter, independent of Core approval/session data.

    Construct in the trusted host with its owner context provider. Run dependency
    capability first, lookup_rule after other lookups, then gate_rule immediately
    before Core findings/preview. The same instance retains acquired evidence.
    """
    def __init__(self, request, scope, *, context_reader, reads=None, now=D.clock):
        self.request, self.scope = deepcopy(request), deepcopy(scope)
        self.binding = _binding(request, scope)
        self.context_reader, self.reads, self.now = context_reader, reads, now
        self.observation = None
        self.attempted = False

    def _check(self, request):
        C.require(_binding(request, self.scope) == self.binding
                  and _binding(self.request, self.scope) == self.binding, 'Work-ticket task binding changed')

    def dependency_rule(self, request):
        self._check(request)
        available = callable(getattr(self.context_reader, 'qualify', None))
        return {'source': 'ora_dependency_readiness.md', 'status': 'passed' if available else 'blocked',
                'issues': [{'severity': 'warning' if available else 'error', 'message':
                    'Work-ticket acquisition is deferred to REC-LOOKUPS and rechecked at REC-GATE'
                    if available else GAP}], 'changes': []}

    def _merge(self, base, observation):
        C.require(isinstance(base, dict) and base.get('source') == observation['source']
                  and base.get('status') in ('passed', 'blocked', 'not_applicable')
                  and isinstance(base.get('issues'), list) and isinstance(base.get('changes'), list),
                  'Existing task findings required')
        result = deepcopy(base)
        result['issues'] += observation['issues']
        if observation['status'] == 'blocked' or any(x.get('severity') == 'error' for x in result['issues']):
            result['status'] = 'blocked'
        if 'validUntil' in observation:
            result['validUntil'] = min(D.stamp(x) for x in
                (result.get('validUntil', observation['validUntil']), observation['validUntil'])).isoformat()
        return result

    def lookup_rule(self, base):
        self._check(self.request)
        # A failed/unknown existing rule never triggers private input reads.
        if base.get('status') != 'passed' or any(x.get('severity') == 'error' for x in base.get('issues', [])):
            return self._merge(base, {'source': SOURCE, 'status': 'blocked', 'issues': [], 'changes': []})
        C.require(not self.attempted, 'Requalify with a new reader; no automatic acquisition replay')
        self.attempted = True
        self.observation = capture(self.request, self.scope, context_reader=self.context_reader,
                                   reads=self.reads, now=self.now())
        return self._merge(base, rule(self.request, self.scope, self.observation, now=self.now()))

    def gate_rule(self, base):
        self._check(self.request)
        return self._merge(base, rule(self.request, self.scope, self.observation,
                                     source='ora_error_handling.md', now=self.now()))


def capability(reader, request):
    C.require(type(reader) is Readiness, 'Trusted work-ticket task adapter required')
    return reader.dependency_rule(request)
