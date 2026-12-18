"""Production, Core-only selected-group to person-talent-profile context reads.

Public audience/profile observations do not confer private service approval.
The service owner supplies that separate trusted qualification capability.
"""
import re
import time
from urllib.parse import unquote

import recommendation_contract as C
import recommendation_discovery as D
import recommendation_external_inputs as X

GROUPS = X.BASE + 'learningOrganizations'
PROFILES = X.BASE + 'talentPersonProfiles'
GROUP_FIELDS = ('learningOrganizationId', 'learningOrganizationNumber', 'title', 'status',
                'processingStatus', 'participantsCount')
PERSON_FIELDS = ('PersonId', 'PersonNumber', 'ProfileId')


def _complete(body):
    C.require(isinstance(body, dict) and isinstance(body.get('items'), list)
              and type(body.get('count')) is int and body['count'] == len(body['items'])
              and type(body.get('offset')) is int and body['offset'] == 0
              and body.get('hasMore') is False, 'Incomplete selected-group context')
    return body['items']


class CoreContextReads(D.CoreReads):
    """Separate allowlist; never widens the existing recommendation reader."""
    def get_before(self, path, query, deadline):
        group = re.escape(GROUPS) + r'(?:/describe|/[^/]+/child/(?:participantCriteria|participantPersonList)(?:/describe)?)?'
        profiles = re.escape(PROFILES) + r'(?:/describe|/[^/]+)?'
        C.require(isinstance(path, str) and re.fullmatch('(?:' + group + '|' + profiles + ')', path),
                  'Undeclared context GET')
        for segment in path.split('/'):
            if segment not in ('', 'hcmRestApi', 'resources', '11.13.18.05', 'learningOrganizations',
                               'talentPersonProfiles', 'describe', 'child', 'participantCriteria', 'participantPersonList'):
                C.require(X._key({'@context': {'key': unquote(segment)}}) == segment, 'Unsafe context key')
        self._check_principal(deadline)
        body = self._read(path, query, deadline)
        self._check_principal(deadline)
        return body


class ContextProvider:
    def __init__(self, reads, *, group_name=None, private_owner=None, clock=D.clock, monotonic=time.monotonic):
        self.reads, self.private_owner, self.group_name = reads, private_owner, group_name
        self.clock, self.monotonic = clock, monotonic

    def _get(self, scope, path, query, deadline):
        C.require(self.monotonic() < deadline, 'Context deadline exceeded')
        C.require(self.reads.host == scope['host'] and self.reads.principal == scope['principal'],
                  'Context target or principal changed')
        body = self.reads.get_before(path, query, deadline)
        C.require(self.monotonic() < deadline and self.reads.host == scope['host']
                  and self.reads.principal == scope['principal'], 'Context deadline or identity changed')
        return body

    def _describe(self, scope, path, name, fields, deadline):
        body = self._get(scope, path + '/describe', {}, deadline)
        meta = body.get('Resources', {}).get(name, {})
        attrs = meta.get('attributes', [])
        C.require(isinstance(attrs, list) and all(isinstance(a, dict) for a in attrs), 'Malformed context metadata')
        names = {a.get('name'): a for a in attrs}
        C.require(set(fields) <= set(names), 'Required context fields unavailable')
        C.require(any(a.get('method') == 'GET' and not a.get('header')
                      for a in meta.get('collection', {}).get('actions', [])), 'Context GET unavailable')
        return meta, names

    def inspect_group(self, name, scope, *, deadline):
        """Read-only qualification of one explicit small direct-person group.

        Returns private in-memory identities, never a readiness/approval seal.
        A second complete snapshot detects group and profile-mapping drift.
        """
        C.text(name, 'Selected group name')
        D.quote(name)
        C.require(not any(c in name for c in ';=,'), 'Unsupported finder delimiter')
        for field in ('environment', 'host', 'principal', 'runbook', 'task'):
            C.text(scope.get(field), field)
        C.require(scope['task'] == 'CUSTOM_MANAGE_RECOMMENDATION_PROFILES', 'Wrong context task')
        meta, _ = self._describe(scope, GROUPS, 'learningOrganizations', GROUP_FIELDS, deadline)
        C.require({'participantCriteria', 'participantPersonList'} <= set(meta.get('children', {})),
                  'Selected-group children unavailable')
        finders = meta.get('collection', {}).get('finders', [])
        C.require(any(f.get('name') == 'findByWord' and any(v.get('name') == 'SearchTerms'
                      for v in f.get('attributes', [])) for f in finders), 'Group name finder unavailable')
        candidates = []
        search_deadline = min(deadline, self.monotonic() + 20)
        for offset in (0, 100):
            body = self._get(scope, GROUPS, {'finder': 'findByWord;SearchTerms=' + name,
                'fields': ','.join(GROUP_FIELDS), 'limit': '100', 'offset': str(offset)}, search_deadline)
            C.require(type(body.get('count')) is int and isinstance(body.get('items'), list)
                      and body['count'] == len(body['items']) <= 100 and type(body.get('offset')) is int
                      and body['offset'] == offset and type(body.get('hasMore')) is bool,
                      'Incomplete group discovery')
            candidates.extend(body['items'])
            if not body['hasMore']:
                break
            C.require(body['count'] == 100 and offset == 0, 'Group discovery budget exceeded')
        exact = [r for r in candidates if r.get('title') == name]
        C.require(len(exact) == 1, 'Selected group name is missing or ambiguous')
        selected = exact[0]
        group_id = X._id(selected.get('learningOrganizationId'))
        C.require(any(f.get('name') == 'findByLearningOrgId' for f in finders), 'Exact group finder unavailable')
        def snapshot():
            rows = _complete(self._get(scope, GROUPS,
                {'finder': 'findByLearningOrgId;learningOrganizationId=' + group_id,
                 'fields': ','.join(GROUP_FIELDS), 'limit': '2', 'offset': '0'}, deadline))
            C.require(len(rows) == 1, 'Exact group unresolved')
            group = rows[0]
            C.require(X._id(group.get('learningOrganizationId')) == group_id and group.get('title') == name
                      and group.get('learningOrganizationNumber') == selected.get('learningOrganizationNumber')
                      and group.get('status') == 'ORA_ACTIVE'
                      and group.get('processingStatus') == 'ORA_PROCESSING_SUCCEEDED', 'Group identity/status drift')
            key = X._key(group)
            child = GROUPS + '/' + key + '/child/'
            criteria = _complete(self._get(scope, child + 'participantCriteria', {'limit':'100', 'offset':'0'}, deadline))
            members = _complete(self._get(scope, child + 'participantPersonList', {'limit':'100', 'offset':'0'}, deadline))
            C.require(1 <= len(members) <= 5, 'Supported pilot requires one to five complete members')
            people = {}
            for row in members:
                pid = X._id(row.get('personId'))
                C.require(pid not in people and row.get('status') == 'ORA_ACTIVE'
                          and 'removedOnDate' in row and row['removedOnDate'] is None, 'Unsettled group member')
                people[pid] = C.text(row.get('personNumber'), 'personNumber')
            ids = [X._id(row.get('sourceId')) for row in criteria if row.get('sourceType') == 'ORA_PERSON']
            C.require(len(ids) == len(criteria) == len(set(ids)) and set(ids) == set(people)
                      and str(group.get('participantsCount')) == str(len(people)), 'Incomplete or dynamic group coverage')
            _, attrs = self._describe(scope, PROFILES, 'talentPersonProfiles', PERSON_FIELDS, deadline)
            C.require(attrs['PersonId'].get('queryable') is True, 'Person profile filter unavailable')
            profiles = {}
            for pid, number in people.items():
                rows = _complete(self._get(scope, PROFILES, {'q':'PersonId=' + pid,
                    'fields':','.join(PERSON_FIELDS), 'limit':'2', 'offset':'0'}, deadline))
                C.require(len(rows) == 1 and X._id(rows[0].get('PersonId')) == pid
                          and rows[0].get('PersonNumber') == number, 'Missing or ambiguous person profile')
                profiles[pid] = X._id(rows[0].get('ProfileId'))
            C.require(len(set(profiles.values())) == len(profiles), 'Shared person talent profile identity')
            return {'groupId':group_id, 'groupKey':key, 'people':people, 'profiles':profiles}
        before = snapshot()
        C.require(snapshot() == before, 'Audience or talent-profile mapping changed during verification')
        return before

    def qualify(self, request, scope, *, deadline):
        X._binding(request, scope)  # Existing guards remain authoritative.
        C.require(callable(getattr(self.private_owner, 'qualify', None)),
                  'Service-owner target private-read/category qualification unavailable')
        audience = self.inspect_group(self.group_name, scope, deadline=deadline)
        C.require(request.get('profileCriteria') == [{'sourceType':'ORA_LEARNING_ORGANIZATION',
                  'sourceId': audience['groupId']}], 'Exact selected-group criterion required')
        owner = X._context(self.private_owner, request, scope, self.clock(), deadline)
        C.require(owner['audienceCoverage'] == 'complete'
                  and set(owner['profileIds']) == set(audience['profiles'].values()),
                  'Owner scope differs from fresh selected-group talent profiles')
        return owner
