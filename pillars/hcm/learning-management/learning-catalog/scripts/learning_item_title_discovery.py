"""Catalog-owned, scoped reference reads; no catalog update/create capability.

The routed host supplies current owner access evidence. Metadata, pagination,
identity and deadline checks are performed here; supplied evidence is not itself
an access grant. Existing Path update and creation collision routes are untouched.
"""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import re
import time
import math
from threading import Lock

import self_paced_search as spl_search
import catalog_event_title as events
import learning_path_duplicate_check as path_titles
from urllib.parse import urlsplit

from catalog_access import binding, fingerprint, validate_envelope, assess_access, assess_scope
from community_create_resolver import resource, VERSION

PROVIDERS = {
    'Course': ('manage-courses', 'learningCourses', 'ORA_COURSE'),
    'Event': ('manage-events', 'learningEvents', 'ORA_EVENT'),
    'Learning Path': ('manage-learning-paths', 'learningPaths', None),
    'Self-Paced': ('manage-self-paced-learning', 'learningSelfPacedItems', None),
}
# FoundationReads loads the shared auth module dynamically. Serialize only local
# construction; independent identity and REST calls remain concurrent.
_READER_INIT_LOCK = Lock()

FIELDS = ('learningItemId', 'learningItemNumber', 'learningItemTitle', 'learningItemStatus')


def child_request(scope, consumer, kind, title):
    if kind not in PROVIDERS or not isinstance(consumer, dict) or set(consumer) != {
            'task', 'operation', 'inputFingerprint', 'resourceIndex'}:
        raise ValueError('Declared reference consumer and kind required')
    if (consumer['task'] != 'CUSTOM_MANAGE_RECOMMENDATION_PROFILES'
            or consumer['operation'] not in ('create', 'resource_reference')
            or not isinstance(consumer['inputFingerprint'], str) or not consumer['inputFingerprint']
            or type(consumer['resourceIndex']) is not int or consumer['resourceIndex'] < 0):
        raise ValueError('Unsupported reference consumer')
    if (not isinstance(title, str) or not title.strip() or len(title) > 250
            or any(ord(c) < 32 or ord(c) == 127 or c in "'\\" for c in title)):
        raise ValueError('Title literal needs a qualified escaping contract or exact reference')
    if not isinstance(scope, dict) or set(scope) != {'environment', 'host', 'principal', 'runbook_ref'}:
        raise ValueError('Exact routed target scope required')
    if kind == 'Learning Path':
        path_titles.title({'inputs': {'learning_path': {'learningItemTitle': title}}})
    request = {**scope, 'task': PROVIDERS[kind][0], 'operation': 'read',
               'inputs': {'title': title, 'kind': kind, 'consumer': deepcopy(consumer)}}
    binding(request)
    return request


class TitleProvider:
    """Real owner-reader adapter, also testable with a transport double."""
    def __init__(self, request, evidence, reads):
        self.request, self.evidence, self.reads = deepcopy(request), deepcopy(evidence), reads
        self.kind = request.get('inputs', {}).get('kind')
        if self.kind not in PROVIDERS:
            raise ValueError('Unsupported catalog kind')
        scope = {k: request[k] for k in ('environment', 'host', 'principal', 'runbook_ref')}
        if request != child_request(scope, request['inputs']['consumer'], self.kind, request['inputs']['title']):
            raise ValueError('Owner request differs from reference-read contract')
        self.task, self.root, self.item_type = PROVIDERS[self.kind]
        self.path = f'/hcmRestApi/resources/{VERSION}/{self.root}'
        self._subtypes = {}
        self._authorize()

    @classmethod
    def from_project(cls, project, request, evidence, *, deadline, clock=time.monotonic):
        # Instantiation checks project binding and configured target in the owner.
        from catalog_foundations import FoundationReads
        from catalog_identity import collect_bounded
        if (isinstance(deadline, bool) or not isinstance(deadline, (int, float))
                or not math.isfinite(deadline) or clock() >= deadline):
            raise ValueError('Title discovery deadline exhausted')
        if not validate_envelope(request, evidence):
            raise ValueError('Fresh consumer-bound owner access envelope required before reads')
        with _READER_INIT_LOCK:
            reads = FoundationReads(project, request['task'])
        current_request, current = collect_bounded(request, properties=reads.properties,
            token_cache=reads.token_cache, deadline=deadline, clock=clock)
        if current_request != request:
            raise ValueError('Current authenticated principal differs')
        # Retain supplied audit/expiry scope but never trust supplied identity.
        evidence = {**deepcopy(evidence), 'identity': current['identity'], 'scim': current['scim']}
        provider = cls(request, evidence, reads)
        # Standard Core authentication may renew between reads. Revalidate the
        # authenticated subject before returning coverage or a selected identity.
        # This callback belongs to the trusted project factory, never JSON input.
        def verify_current(deadline, clock):
            current_request, current = collect_bounded(request, properties=reads.properties,
                token_cache=reads.token_cache, deadline=deadline, clock=clock)
            if current_request != request:
                raise ValueError('Current authenticated principal differs')
            return current
        provider._project_identity_check = verify_current
        return provider

    def _confirm_identity(self, deadline, clock):
        verify = getattr(self, '_project_identity_check', None)
        if verify is not None:
            current = verify(deadline, clock)
            self.evidence = {**self.evidence, 'identity': current['identity'], 'scim': current['scim']}
            self._authorize()
        if clock() >= deadline:
            raise ValueError('Title discovery identity deadline exhausted')

    def _authorize(self):
        from self_paced_search_qualification import QualificationError
        if not validate_envelope(self.request, self.evidence):
            raise QualificationError('owner_access_required', 'Fresh owner access evidence bound to consumer and title required', 'auth/authz')
        access = assess_access(self.request, self.evidence)
        if access['status'] != 'satisfied' or assess_scope(self.request, access,
                self.evidence.get('cap'), self.evidence.get('object_access'))['status'] != 'satisfied':
            raise QualificationError('owner_access_required', 'Owner search scope is unqualified; do not infer access from readability', 'auth/authz')
        if any(self.request[k] != getattr(self.reads, k, None) for k in ('environment', 'host', 'runbook_ref')):
            raise ValueError('Owner reader target or Run Book differs')

    def _get(self, path, query, deadline, clock):
        from self_paced_search_qualification import QualificationError
        self._authorize()
        if (isinstance(deadline, bool) or not isinstance(deadline, (int, float))
                or not math.isfinite(deadline) or clock() >= deadline):
            raise QualificationError('owner_timeout', 'Title discovery deadline exhausted', 'process timeout')
        result = self.reads.get_bounded(path, query, deadline=deadline, clock=clock)
        if clock() >= deadline:
            raise QualificationError('owner_timeout', 'Late title response; coverage incomplete', 'process timeout')
        return result

    def _metadata(self, describe):
        info = resource(describe, self.root)
        if not isinstance(info, dict) or not isinstance(info.get('attributes'), list) or any(
                not isinstance(a, dict) or not isinstance(a.get('name'), str) for a in info['attributes']):
            raise ValueError('Malformed resource metadata')
        attrs = {a['name']: a for a in info['attributes']}
        if len(attrs) != len(info['attributes']):
            raise ValueError('Duplicate resource metadata attributes')
        collection = info.get('collection', {})
        if not isinstance(collection, dict) or any(not isinstance(collection.get(k), list)
                or any(not isinstance(row, dict) for row in collection[k]) for k in ('actions', 'finders')):
            raise ValueError('Malformed collection metadata')
        if (not set(FIELDS) <= set(attrs) or self.kind != 'Self-Paced' and attrs['learningItemTitle'].get('queryable') is not True
                or not any(a.get('method') == 'GET' and not a.get('header') for a in collection.get('actions', []))):
            raise ValueError('Current Describe lacks title query/identity/status/GET contract')
        finder = [f for f in collection.get('finders', []) if f.get('name') == 'findByLearningItemNumber']
        if (len(finder) != 1 or not isinstance(finder[0].get('attributes'), list)
                or any(not isinstance(a, dict) for a in finder[0]['attributes'])
                or len([a for a in finder[0]['attributes'] if a.get('name') == 'learningItemNumber']) != 1):
            raise ValueError('Current Describe lacks exact-number recheck contract')
        if self.item_type and 'learningItemType' not in attrs:
            raise ValueError('Current Describe lacks resource type')
        if self.kind == 'Learning Path':
            path_titles.verify_describe(describe)
        return attrs

    def _row(self, row):
        if (not isinstance(row, dict) or not events.positive_id(row.get('learningItemId')) or any(not isinstance(row.get(k), str) or not row[k] for k in FIELDS[1:])
                or self.item_type and self.kind != 'Event' and row.get('learningItemType') != self.item_type):
            raise ValueError('Incomplete or wrong-kind catalog identity')
        if self.kind == 'Event':
            events.event_identity(row, allow_parent_type=True)
        if self.kind == 'Self-Paced':
            # Public learningItemType is a subtype, not ORA_ELEARNING. The
            # dedicated resource establishes the kind; reject contradictory
            # discriminator/category data when the current resource exposes it.
            for key in ('learningItemCategory', 'LearningItemCategory'):
                if key in row and row[key] != 'ORA_SELF_PACED':
                    raise ValueError('Wrong Self-Paced category')
            if 'DiscrLearningItemType' in row and row['DiscrLearningItemType'] != 'ORA_ELEARNING':
                raise ValueError('Wrong Self-Paced discriminator')
        if self.kind == 'Learning Path' and 'learningItemType' in row and row['learningItemType'] != 'ORA_SPECIALIZATION':
            raise ValueError('Wrong Learning Path discriminator')
        # Path and Self-Paced kind is established by their distinct owner resource,
        # not a guessed common learningItemType code.
        return {'id': str(int(row['learningItemId'])), 'number': row['learningItemNumber'],
                'name': row['learningItemTitle'], 'status': row['learningItemStatus'], 'kind': self.kind}

    def _search_page(self, reads, title, offset, timeout):
        return spl_search.search_page(reads, title, offset, timeout)

    def _discover_self_paced(self, metadata, deadline, clock):
        # The public title q is known to miss real Draft/Active items. Describe
        # queryability never qualifies it. Reuse the owner's reviewed search.
        qualification = self.evidence.get('title_search_qualification')
        def page_reader(reads, title, offset, timeout):
            self._authorize()
            if clock() >= deadline:
                raise ValueError('Title discovery deadline exhausted')
            result = self._search_page(reads, title, offset, min(timeout, deadline - clock()))
            if clock() >= deadline:
                raise ValueError('Late Self-Paced search response')
            return result
        found = spl_search.collect(self.request, self.evidence, self.reads,
            self.request['inputs']['title'], qualification, page_reader=page_reader, clock=clock)
        if not found['complete'] or found['qualification'] != 'qualified':
            from self_paced_search_qualification import QualificationError
            raise QualificationError(found.get('reason_code', 'owner_read_failed'),
                'Self-Paced specialist coverage unavailable or incomplete', found.get('failure_class', 'catalog mismatch'))
        rows, subtypes = [], {}
        for raw in found['candidates']:
            row = self._row(raw)
            subtype = raw.get('learningItemSubType')
            if not isinstance(subtype, str) or not subtype:
                raise ValueError('Indexed Self-Paced subtype is missing')
            # Legacy index ORA_ELEARNING also includes Events. Establish the
            # owner resource before assigning a kind or presenting a choice.
            if not re.fullmatch(r'[A-Za-z0-9_.-]+', row['number']):
                raise ValueError('Indexed number requires qualification')
            page = self._get(self.path, {'finder': 'findByLearningItemNumber;learningItemNumber=' + row['number'],
                'limit': '2', 'offset': '0'}, deadline, clock)
            events.page_items(page, 0, page_size=2)
            if page['hasMore'] or page['count'] > 1:
                raise ValueError('Self-Paced owner classification is incomplete')
            if page['count'] == 0:
                if raw.get('learningItemTypev2') == 'ORA_SELF_PACED':
                    raise ValueError('Explicit Self-Paced index identity is unavailable')
                continue  # Provisional legacy eLearning belongs to another root.
            owner = page['items'][0]
            if self._row(owner) != row or owner.get('learningItemType') != subtype:
                raise ValueError('Indexed identity/subtype differs from Self-Paced owner')
            rows.append(row); subtypes[row['id']] = subtype
        if len(rows) > 200:
            raise ValueError('Self-Paced candidate limit exceeded')
        self._subtypes = subtypes
        # Freshness belongs to these actual search/owner reads, not optional
        # fixture observations from an earlier diagnostic.
        observed = datetime.now(timezone.utc)
        return {'status': 'complete', 'kind': self.kind, 'candidates': rows,
            'binding': binding(self.request), 'observedAt': observed.isoformat(),
            'metadataFingerprint': fingerprint({'describe': metadata, 'route': spl_search.ENDPOINT,
                'finder': spl_search.FINDER}), 'liveReady': False}

    def discover(self, *, deadline, clock=time.monotonic):
        metadata = self._get(self.path + '/describe', None, deadline, clock)
        attrs = self._metadata(metadata)
        if self.kind == 'Self-Paced':
            result = self._discover_self_paced(metadata, deadline, clock)
            self._confirm_identity(deadline, clock)
            return result
        title = self.request['inputs']['title']; rows, seen_ids, seen_numbers, offset = [], set(), set(), 0
        fields = list(FIELDS) + (['learningItemType'] if self.item_type else [])
        if self.kind == 'Event' and 'learningItemCategory' in attrs:
            fields.append('learningItemCategory')
        pages = []
        for _ in range(2):
            if self.kind == 'Learning Path':
                query = path_titles.query(title, offset)
            else:
                query = {'q': events.title_query(title), 'fields': ','.join(fields),
                         'onlyData': 'true', 'limit': '100', 'offset': str(offset)}
            page = self._get(self.path, query, deadline, clock)
            events.page_items(page, offset)
            pages.append(page)
            for item in page['items']:
                row = self._row(item)
                if row['name'] != title or row['id'] in seen_ids or row['number'] in seen_numbers:
                    raise ValueError('Non-exact or duplicate catalog title identity')
                seen_ids.add(row['id']); seen_numbers.add(row['number']); rows.append(row)
            if not page['hasMore']:
                if self.kind == 'Learning Path':
                    path_titles.page_rows(pages, title)
                self._confirm_identity(deadline, clock)
                return {'status': 'complete', 'kind': self.kind, 'candidates': rows,
                        'binding': binding(self.request), 'observedAt': datetime.now(timezone.utc).isoformat(),
                        'metadataFingerprint': fingerprint(metadata), 'liveReady': False}
            offset += page['count']
        raise ValueError('Title coverage exceeds 200 candidates; narrow the reference')

    def recheck(self, candidate, *, deadline, clock=time.monotonic):
        if (not isinstance(candidate, dict) or set(candidate) != {'id', 'number', 'name', 'status', 'kind'}
                or not events.positive_id(candidate.get('id'))
                or candidate['id'] != str(int(candidate['id']))
                or candidate.get('name') != self.request['inputs']['title']
                or not isinstance(candidate.get('status'), str) or not candidate['status']):
            raise ValueError('Candidate does not match the bound title identity')
        number = candidate.get('number', '')
        if candidate.get('kind') != self.kind or not isinstance(number, str) or not re.fullmatch(r'[A-Za-z0-9_.-]+', number):
            raise ValueError('Candidate kind or number requires qualification')
        page = self._get(self.path, {'finder': 'findByLearningItemNumber;learningItemNumber=' + number,
                                   'limit': '2', 'offset': '0'}, deadline, clock)
        events.page_items(page, 0, page_size=2)
        if (not isinstance(page, dict) or not isinstance(page.get('items'), list)
                or page.get('hasMore') is not False or type(page.get('count')) is not int or page['count'] != 1
                or type(page.get('offset')) is not int or page['offset'] != 0 or len(page.get('items', [])) != 1):
            raise ValueError('Exact finder must return one complete identity')
        item = page['items'][0]
        if self.kind == 'Self-Paced' and (candidate['id'] not in self._subtypes
                or item.get('learningItemType') != self._subtypes[candidate['id']]):
            raise ValueError('Indexed Self-Paced subtype differs from exact owner item')
        if self._row(item) != candidate:
            raise ValueError('Selected catalog identity changed')
        if self.kind == 'Event':
            link = events.self_link(item, self.request['host'], self.path)
        else:
            context = item.get('@context', {})
            if not isinstance(context, dict):
                raise ValueError('Malformed item context')
            links = []
            for values in (item.get('links', []), context.get('links', [])):
                if not isinstance(values, list) or any(not isinstance(l, dict) for l in values):
                    raise ValueError('Malformed returned links')
                links.extend(l.get('href') for l in values if l.get('rel') == 'self')
            if any(not isinstance(l, str) for l in links):
                raise ValueError('Malformed returned self link')
            links = set(links)
            if len(links) != 1 or not isinstance(next(iter(links)), str):
                raise ValueError('One returned self link required')
            link = next(iter(links));u, host = urlsplit(link), urlsplit(self.request['host'])
            tail = u.path[len(self.path)+1:]
            if (u.scheme != 'https' or u.hostname != host.hostname or (443 if u.port is None else u.port) != (443 if host.port is None else host.port)
                    or u.username or u.password or u.query or u.fragment or not u.path.startswith(self.path + '/')
                    or not tail or any(c in tail for c in '/%\\') or '..' in tail):
                raise ValueError('Untrusted returned catalog self link')
        exact = self._get(link, None, deadline, clock)
        if self.kind == 'Self-Paced' and exact.get('learningItemType') != self._subtypes[candidate['id']]:
            raise ValueError('Self-Paced subtype drifted on independent read')
        if self._row(exact) != candidate:
            raise ValueError('Selected identity or status drifted on independent read')
        self._confirm_identity(deadline, clock)
        return {'identity': deepcopy(candidate), 'current': exact, 'binding': binding(self.request),
                'observedAt': datetime.now(timezone.utc).isoformat(), 'liveReady': False}
