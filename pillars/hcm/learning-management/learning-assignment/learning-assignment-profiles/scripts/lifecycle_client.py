"""Narrow lifecycle adapter over Core OAuth/HTTPS; no independent credentials.

Authenticate before preparation/approval. A write uses the pinned token exactly
once; errors, expired credentials and ambiguous responses never cause replay.
Owner audience/catalog resolvers use their existing separately selected adapters.
"""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[3] / 'learning-management-common/scripts'))
import learning_security

import importlib.util
import sys
from pathlib import Path
import json
import re
import time
import math
from contextlib import contextmanager
from datetime import date, datetime, timezone
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlsplit

from lifecycle_rules import (BASE, ROOT, CRITERIA, RECORDS, METADATA,
    CHOICE_ALIASES, LifecycleError, require, link, common, configuration, policy,
    comparable_profile)
import profile_choices
from worker_filtered_lists import _assigned_roles

SCIM = '/hcmRestApi/scim/Users'
SPECIALIST = 'ORA_WLF_LEARNING_SPECIALIST_JOB'
REST_ALL = 'ORA_WLF_REST_SERVICE_ACCESS_ALL_LEARNING_ASSIGNMENT_PROFILES'
MANAGE = frozenset({'ORA_WLF_LEARNING_ASSIGNMENT_MANAGEMENT_DUTY',
                    'ORA_WLF_MANAGE_LEARNING_ASSIGNMENT_PROFILES'})
VIEW_ALL = frozenset({'ORA_WLF_LEARNING_CATALOG_ALL_ITEMS_MANAGEMENT_DUTY',
                      'ORA_WLF_VIEW_ALL_LEARNING_CATALOG_ITEMS'})

def mapped_roles(roles):
    roles = set(roles)
    if SPECIALIST in roles: return [SPECIALIST]
    if REST_ALL in roles: return [REST_ALL]
    if roles & MANAGE and roles & VIEW_ALL:
        return sorted((roles & MANAGE) | (roles & VIEW_ALL))
    return []


LOOKUP = '/fscmRestApi/resources/11.13.18.05/commonLookupsLOV'
LOOKUP_SETUP = '/fscmRestApi/resources/11.13.18.05/commonLookups'
ELIGIBILITY_FIELDS = ('EnabledFlag', 'StartDateActive', 'EndDateActive')
DISCOVERY_TIMESTAMPS = frozenset({'lastModifiedDate', 'lastProcessedDate'})
CANCEL_OUTCOMES = {'ORA_ASSN_REC_WITHDRAWN': 'Withdrawn', 'ORA_ASSN_REC_INCOMPLETE': 'Incomplete'}


class LifecycleClient:
    def __init__(self, *args, effective_date=None, read_progress=lambda: None, **kwargs):
        kwargs.setdefault('timeout', 30)
        self._initialize_core(*args, **kwargs)
        self._lookups = set()
        self._reason_routes = {}
        self._etags = {}
        self._deadline = None
        require(effective_date is None or type(effective_date) is date,
                'PRODUCT_DATE_REQUIRED')
        self._effective_date = effective_date.isoformat() if effective_date is not None else None
        self.read_progress = read_progress

    def _initialize_core(self, properties, context, *, token_cache='auto', open_browser=False,
                 timeout=60, core=None):
        if core is None:
            name = 'profile_lifecycle_core_rest'
            if name not in sys.modules:
                spec = importlib.util.spec_from_file_location(name,
                    common.REPO_ROOT / 'core/fusion-api/rest-api-client/scripts/rest_client_common.py')
                module = importlib.util.module_from_spec(spec)
                sys.modules[name] = module; spec.loader.exec_module(module)
            core = sys.modules[name]
        self.core, self.context = core, common.context(context)
        self.properties = Path(properties)
        self.props = learning_security.checked_properties(core.read_properties(self.properties))
        if (self.props.get('environment') != self.context['environment']
                or self.props.get('restBaseUrl', '').rstrip('/') != self.context['origin']):
            raise common.ProfileError('CONFIGURED_TARGET_MISMATCH')
        if type(timeout) is not int or not 1 <= timeout <= 120:
            raise common.ProfileError('BOUNDED_TIMEOUT_REQUIRED')
        self.token_cache, self.open_browser, self.timeout = token_cache, open_browser, timeout
        self._token = None


    def authenticate(self):
        self._token = self.core.get_access_token(self.props, token_cache=self.token_cache,
                                                open_browser=self.open_browser)


    def _ready(self):
        if self._token is None: raise common.ProfileError('AUTHENTICATE_BEFORE_APPROVAL', 'auth/authz')
        props = learning_security.checked_properties(self.core.read_properties(self.properties))
        if props != self.props:
            raise common.ProfileError('CONFIGURATION_CHANGED', 'auth/authz')


    def get(self, path, query=None):
        return self._request('GET', path, query=query)


    def pages(self, path, query=None):
        rows, seen, offset = [], set(), 0
        for _ in range(100):
            page = self.get(path, {**(query or {}), 'offset': str(offset), 'limit': '100'})
            items = page.get('items')
            if (not isinstance(items, list) or len(items) > 100 or type(page.get('hasMore')) is not bool
                    or page.get('offset') != offset or page.get('count') != len(items)):
                raise common.ProfileError('INCOMPLETE_PAGINATION', 'fusion_api')
            for item in items:
                if not isinstance(item, dict): raise common.ProfileError('INVALID_RESPONSE', 'fusion_api')
                key = common.digest(item)
                if key in seen: raise common.ProfileError('REPEATED_PAGE_ROW', 'fusion_api')
                seen.add(key); rows.append(item)
            if not page['hasMore']: return rows
            if not items: raise common.ProfileError('EMPTY_NONTERMINAL_PAGE', 'fusion_api')
            offset += len(items)
        raise common.ProfileError('PAGINATION_LIMIT', 'process_timeout')


    @property
    def effective_date(self):
        """The host pins one product-calendar date before profile discovery."""
        return self._effective_date

    @contextmanager
    def _read_window(self):
        previous = self._deadline
        self._deadline = min(previous, time.monotonic() + 60) if previous else time.monotonic() + 60
        try:
            yield
        finally:
            self._deadline = previous

    def _target(self, value, query):
        u = urlsplit(value)
        if u.scheme or u.netloc:
            trusted = urlsplit(self.context['origin'])
            require(u.scheme == 'https' and not u.username and not u.password and not u.fragment
                    and (u.hostname, u.port or 443) == (trusted.hostname, trusted.port or 443),
                    'READ_TARGET_MISMATCH', 'catalog_mismatch')
        require(not u.fragment, 'UNSELECTED_ENDPOINT')
        parsed = parse_qs(u.query, keep_blank_values=True)
        require(all(len(v) == 1 for v in parsed.values()) and not set(parsed) & set(query or {}),
                'AMBIGUOUS_QUERY')
        return u.path, {**{k: v[0] for k, v in parsed.items()}, **(query or {})}

    def _request(self, method, path, *, query=None, payload=None, **unused):
        self._ready()
        remaining = self._deadline - time.monotonic() if self._deadline else self.timeout
        require(remaining > 0, 'READ_BUDGET_EXHAUSTED', 'process_timeout')
        path, query = self._target(path, query)
        parent = re.escape(ROOT) + '/' + common.KEY
        allowed = '(?:' + '|'.join((re.escape(ROOT), re.escape(ROOT + '/describe'),
            parent, parent + '/child/(?:' + CRITERIA + '|' + RECORDS + ')',
            re.escape(SCIM), re.escape(LOOKUP))) + ')'
        require((method == 'GET' and (re.fullmatch(allowed, path) or path in self._reason_routes)) or
                (method == 'POST' and path == BASE and not query), 'UNSELECTED_ENDPOINT')
        # Effective dating is a REST query context, not the profile's business
        # start/due date or the row's last-modified timestamp. Apply it to every
        # page and advertised item/child read, but not Describe/SCIM/lookups.
        if method == 'GET' and path != ROOT + '/describe' and (path == ROOT or re.fullmatch(parent +
                '(?:/child/(?:' + CRITERIA + '|' + RECORDS + '))?', path)):
            require(self.effective_date is not None, 'PROFILE_EFFECTIVE_DATE_REQUIRED')
            require(query.get('effectiveDate', self.effective_date) == self.effective_date,
                    'PROFILE_EFFECTIVE_DATE_MISMATCH')
            query = {**query, 'effectiveDate': self.effective_date}
        if path in self._reason_routes:
            expected, paged = self._reason_routes[path]
            require(all(query.get(k) == v for k, v in expected.items()) and
                    set(query) == set(expected) | ({'limit', 'offset'} if paged else set()) and
                    (not paged or query.get('limit') == '100' and
                     isinstance(query.get('offset'), str) and query['offset'].isascii() and
                     query['offset'].isdigit()), 'UNSELECTED_REASON_SETUP_QUERY', 'catalog_mismatch')
        if path == SCIM:
            require(query == {'filter': 'userName eq ' + json.dumps(self.context['principal']), 'count': '2'},
                    'EXACT_OPERATOR_ROLE_READ_REQUIRED', 'auth/authz')
        if path == LOOKUP:
            require(query.get('finder') in self._lookups and
                    set(query) <= {'finder', 'limit', 'offset', 'onlyData'}, 'UNADVERTISED_LOOKUP')
        try:
            url = self.core.build_url(self.core.request_context(self.props), path, query)
            headers = {'REST-Framework-Version': '9', 'Accept': 'application/json'}
            if method == 'POST':
                headers['Content-Type'] = 'application/vnd.oracle.adf.batch+json'
                headers['Accept'] = 'application/vnd.oracle.adf.batch+json'
            raw, response_headers, status = self.core.request_bytes(self.props, url,
                method=method, access_token=self._token, headers=headers,
                json_body=payload, timeout=min(self.timeout, max(1, math.ceil(remaining))))
            require(status in ((200,) if method == 'GET' else (200, 201, 204)),
                    'UNEXPECTED_HTTP_STATUS', 'fusion_api')
            if method == 'GET':
                self._etags[path] = next((v for k, v in response_headers.items()
                                          if k.lower() == 'etag'), None)
                self.read_progress()
            data = json.loads(raw) if raw else {}
            require(isinstance(data, dict), 'INVALID_RESPONSE', 'fusion_api')
            return data
        except LifecycleError:
            raise
        except Exception as error:
            status = (error.code if isinstance(error, HTTPError) else
                      getattr(error, 'status_code', getattr(error, 'code', None)))
            raise LifecycleError('CORE_REQUEST_FAILED',
                'auth/authz' if status in (401, 403) else
                'process_timeout' if isinstance(error, TimeoutError) else
                'fusion_api' if isinstance(status, int) else 'transport/environment') from None

    def access(self, identity):
        require(identity == {'userName': self.context['principal'], 'source': 'verified_oauth_subject'},
                'VERIFIED_OPERATOR_REQUIRED', 'auth/authz')
        try:
            roles = _assigned_roles(self.get(SCIM, {
                'filter': 'userName eq ' + json.dumps(self.context['principal']), 'count': '2'}),
                self.context['principal'])
        except (ValueError, TypeError, KeyError):
            raise LifecycleError('COMPLETE_ROLE_READ_REQUIRED', 'auth/authz') from None
        require(mapped_roles(roles), 'LIFECYCLE_ACCESS_UNVERIFIED', 'auth/authz')
        return {'basis': 'documented_role_chain_assessment', 'roles': sorted(roles),
                'effective_grants_verified': False}

    def snapshot(self, number):
        with self._read_window():
            return self._snapshot(number)

    def _profile_candidates(self, number):
        require(self.effective_date is not None, 'PROFILE_EFFECTIVE_DATE_REQUIRED')
        # Root discovery may repeat a logical resource within a page. Retain
        # every candidate for identity/conflict checks rather than silently
        # dropping rows. Replayed rows across pages still indicate bad paging.
        rows, seen, offset = [], set(), 0
        for _ in range(100):
            page = self.get(ROOT, {'q': "assignmentProfileNumber='" + number.replace("'", "''") + "'",
                                   'offset': str(offset), 'limit': '100'})
            items = page.get('items')
            require(isinstance(items, list) and len(items) <= 100 and
                    all(isinstance(row, dict) for row in items) and
                    type(page.get('hasMore')) is bool and page.get('offset') == offset and
                    page.get('count') == len(items), 'INCOMPLETE_PROFILE_PAGINATION', 'fusion_api')
            keys = {common.digest(row) for row in items}
            require(not keys & seen, 'REPEATED_PROFILE_PAGE_ROW', 'fusion_api')
            seen.update(keys)
            rows.extend(items)
            if not page['hasMore']:
                return rows
            require(items, 'EMPTY_NONTERMINAL_PROFILE_PAGE', 'fusion_api')
            offset += len(items)
        raise LifecycleError('PROFILE_PAGINATION_LIMIT', 'process_timeout')

    def _snapshot(self, number):
        require(common.text(number, 30), 'EXACT_PROFILE_NUMBER_REQUIRED')
        # Collection rows discover identity, not a current business baseline.
        # One logical profile can have differing date-effective representations.
        # Let the dated item GET resolve its state; never choose a list row by
        # position, modified timestamp or ETag.
        rows = self._profile_candidates(number)
        require(rows and all(row.get('assignmentProfileNumber') == number and
                policy.positive_id(row.get('assignmentProfileId')) and
                str(row.get('learningItemId')) == self.context['learning_item'] for row in rows),
                'PROFILE_NOT_FOUND_OR_AMBIGUOUS', 'fusion_api')
        paths = {link(row, self.context, collection=ROOT) for row in rows}
        require(len(paths) == 1 and len({str(row['assignmentProfileId']) for row in rows}) == 1,
                'PROFILE_NOT_FOUND_OR_AMBIGUOUS', 'fusion_api')
        keys = {common.digest(row.get('@context', {}).get('key')) for row in rows
                if row.get('@context', {}).get('key') is not None}
        require(len(keys) <= 1, 'PROFILE_DISCOVERY_CONFLICT', 'fusion_api')
        path = paths.pop()
        profile = self.get(path)
        require(profile.get('assignmentProfileNumber') == number and
                str(profile.get('assignmentProfileId')) == str(rows[0].get('assignmentProfileId')) and
                str(profile.get('learningItemId')) == self.context['learning_item'] and
                link(profile, self.context, collection=ROOT) == path,
                'PROFILE_IDENTITY_MISMATCH', 'fusion_api')
        item_key = profile.get('@context', {}).get('key')
        require(not keys or item_key is None or common.digest(item_key) in keys,
                'PROFILE_IDENTITY_MISMATCH', 'fusion_api')
        etag = self._etags.get(path)
        criteria = self.pages(link(profile, self.context, child=CRITERIA))
        records = self.pages(link(profile, self.context, child=RECORDS))
        # A fresh complete item read brackets the children. Include the item
        # version/ETag and all fields, so accepting collection history never
        # weakens the baseline/concurrency checks used before a write.
        confirmed = self.get(path)
        require(common.digest(comparable_profile(confirmed)) == common.digest(comparable_profile(profile))
                and self._etags.get(path) == etag,
                'PROFILE_CHANGED_DURING_READ', 'fusion_api')
        return {'profile': profile, 'criteria': criteria, 'records': records,
                'etag': etag, 'effective_date': self.effective_date}

    def _advertise(self, endpoint):
        path, query = self._target(endpoint, {})
        require(path == LOOKUP and set(query) == {'finder'} and re.fullmatch(
            r'LookupTypeFinder;LookupType=[A-Za-z0-9_]+', query['finder']),
            'UNQUALIFIED_CHOICE_ENDPOINT', 'catalog_mismatch')
        self._lookups.add(query['finder'])
        return query['finder'].split('=', 1)[1]

    def _reason_definitions(self, lookup_type):
        """Follow the exact Common Lookup owner; scoped GET grants never survive the read."""
        finder = 'LookupTypeFinder;LookupType=' + lookup_type
        require(finder in self._lookups, 'UNADVERTISED_LOOKUP', 'catalog_mismatch')
        previous = self._reason_routes
        self._reason_routes = {LOOKUP_SETUP: ({'finder': finder}, True)}
        try:
            parents = self.pages(LOOKUP_SETUP, {'finder': finder})
            require(len(parents) == 1 and parents[0].get('LookupType') == lookup_type,
                    'CANCEL_REASON_SETUP_IDENTITY_REQUIRED', 'catalog_mismatch')
            item = link(parents[0], self.context, collection=LOOKUP_SETUP)
            self._reason_routes[item] = ({}, False)
            parent = self.get(item)
            require(parent.get('LookupType') == lookup_type and
                    link(parent, self.context, collection=LOOKUP_SETUP) == item,
                    'CANCEL_REASON_SETUP_IDENTITY_REQUIRED', 'catalog_mismatch')
            codes = common.owner_link(parent, self.context, 'child', 'lookupCodes',
                                      exact=item + '/child/lookupCodes')
            self._reason_routes[codes] = ({}, True)
            definitions = {}
            for row in self.pages(codes):
                code = row.get('LookupCode')
                require(common.text(code) and code not in definitions and
                        row.get('LookupType', lookup_type) == lookup_type,
                        'INVALID_REASON_SETUP_ROWS', 'fusion_api')
                definitions[code] = row
            return definitions, codes
        except common.ProfileError as error:
            raise LifecycleError(error.code, error.failure_class) from None
        finally:
            self._reason_routes = previous

    @staticmethod
    def _reason_eligibility(row):
        require(all(k in row for k in ELIGIBILITY_FIELDS),
                'CANCEL_REASON_ELIGIBILITY_REQUIRED', 'catalog_mismatch')
        require(row['EnabledFlag'] in ('Y', 'N'), 'INVALID_CHOICE_ELIGIBILITY', 'fusion_api')
        dates = []
        for field in ELIGIBILITY_FIELDS[1:]:
            value = row[field]
            require(value is None or isinstance(value, str) and
                    re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', value),
                    'INVALID_CHOICE_ELIGIBILITY', 'fusion_api')
            try:
                dates.append(date.fromisoformat(value) if value is not None else None)
            except ValueError:
                raise LifecycleError('INVALID_CHOICE_ELIGIBILITY', 'fusion_api') from None
        start, end = dates
        require(not (start and end and start > end), 'INVALID_CHOICE_ELIGIBILITY', 'fusion_api')
        return row['EnabledFlag'], start, end

    def _choice_observation(self, describe, field, today):
        selected = CHOICE_ALIASES.get(field, field)
        if selected in profile_choices.CONTRACTS or selected in profile_choices.SOURCE_LOOKUPS:
            endpoint = profile_choices.advertised_lookup(describe, selected, origin=self.context['origin'])['endpoint']
            self._advertise(endpoint)
            observation = profile_choices.read_choices(describe, selected, core_get=self.get,
                origin=self.context['origin'], product_date=today)
            return observation
        root = describe['Resources']['learningAssignmentProfiles']
        attr = common.attributes(root)[field]
        lov = attr.get('lov')
        if not lov:
            require(field != 'statusChangeReasonCode', 'CANCEL_REASON_LOOKUP_REQUIRED', 'catalog_mismatch')
            return None
        require({'source': 'LookupCode', 'target': field} in lov.get('attributeMap', []),
                'CHOICE_MAPPING_CHANGED', 'catalog_mismatch')
        links = [v['href'] for v in root.get('item', {}).get('links', [])
                 if v.get('rel') == 'lov' and v.get('name') == lov.get('childRef')]
        require(len(links) == 1, 'CHOICE_LINK_REQUIRED', 'catalog_mismatch')
        lookup_type = self._advertise(links[0])
        rows = self.pages(links[0])
        choices, seen = [], set()
        eligibility_fields_exposed, enabled_flags_verified = True, True
        reason = field == 'statusChangeReasonCode'
        definitions, setup_path = self._reason_definitions(lookup_type) if reason else ({}, None)
        evidence = []
        for row in rows:
            require(row.get('LookupType') == lookup_type and common.text(row.get('LookupCode'))
                    and row['LookupCode'] not in seen, 'INVALID_CHOICE_ROWS', 'fusion_api')
            seen.add(row['LookupCode'])
            eligibility_fields_exposed &= all(k in row for k in ELIGIBILITY_FIELDS)
            if reason:
                definition = definitions.get(row['LookupCode'])
                require(definition is not None, 'CANCEL_REASON_SETUP_CODE_REQUIRED', 'catalog_mismatch')
                flag, start, end = self._reason_eligibility(definition)
                require(all(row[k] == definition[k] for k in ELIGIBILITY_FIELDS if k in row),
                        'CANCEL_REASON_ELIGIBILITY_CONFLICT', 'catalog_mismatch')
                evidence.append({'code': row['LookupCode'], 'meaning': row.get('Meaning'),
                                 **{k: definition[k] for k in ELIGIBILITY_FIELDS}})
            else:
                flag = row.get('EnabledFlag')
                require(flag in ('Y', 'N', None), 'INVALID_CHOICE_ELIGIBILITY', 'fusion_api')
                start = date.fromisoformat(row['StartDateActive'][:10]) if row.get('StartDateActive') else None
                end = date.fromisoformat(row['EndDateActive'][:10]) if row.get('EndDateActive') else None
            if flag == 'N':
                continue
            if start and start > today:
                continue
            if end and end < today:
                continue
            require(common.text(row.get('Meaning')), 'CHOICE_MEANING_REQUIRED', 'catalog_mismatch')
            enabled_flags_verified &= flag == 'Y'
            choices.append({'code': row['LookupCode'], 'meaning': row['Meaning']})
        return {'attribute': field, 'lookup_type': lookup_type, 'complete': True,
                'choices': choices, 'origin': self.context['origin'],
                'eligibility_fields_exposed': eligibility_fields_exposed,
                'enabled_flags_verified': enabled_flags_verified,
                'eligibility_source': 'common_lookup_setup' if reason else 'advertised_lov',
                'eligibility_sha256': common.digest({'lookup_type': lookup_type, 'setup_path': setup_path,
                    'rows': sorted(evidence, key=lambda v: v['code'])}) if reason else None,
                'product_date': today.isoformat(), 'observed_at': datetime.now(timezone.utc).isoformat()}

    def _choices(self, describe, field, today):
        observation = self._choice_observation(describe, field, today)
        return None if observation is None else {v['code'] for v in observation['choices']}

    def cancellation_options(self, identity, *, today):
        """Read current display choices before requesting a cancellation reason.

        The host first selects the ready task and verifies the exact profile.
        This read establishes neither a payload nor permission to cancel it.
        """
        require(type(today) is date, 'PRODUCT_DATE_REQUIRED')
        require(self.effective_date == today.isoformat(), 'PROFILE_EFFECTIVE_DATE_MISMATCH')
        with self._read_window():
            self.access(identity)
            describe = self.get(ROOT + '/describe')
            try:
                root = describe['Resources']['learningAssignmentProfiles']
                require('PATCH' in {a.get('method') for a in root['item']['actions']},
                        'UPDATE_ACTION_REQUIRED', 'catalog_mismatch')
                attrs = common.attributes(root)
                for field in policy.CANCEL_FIELDS - {'statusChangeComments'}:
                    require(attrs.get(field, {}).get('updatable') is True and
                            attrs[field].get('allowChanges') == 'always',
                            'FIELD_NOT_UPDATABLE', 'catalog_mismatch', [field])
                reason = self._choice_observation(describe, 'statusChangeReasonCode', today)
                outcomes = self._choice_observation(describe, 'targetAssignmentStatus', today)
                # The two supported outcomes are source-backed. An advertised
                # LOV further restricts them; absence never adds new outcomes.
                available = (outcomes['choices'] if outcomes is not None else
                             [{'code': code, 'meaning': meaning} for code, meaning in CANCEL_OUTCOMES.items()])
                available = [row for row in available if row['code'] in CANCEL_OUTCOMES]
                require(reason['choices'] and available, 'NO_ELIGIBLE_CANCELLATION_CHOICES', 'catalog_mismatch')
                return {'context': dict(self.context), 'product_date': today.isoformat(),
                        'observed_at': datetime.now(timezone.utc).isoformat(),
                        'describe_sha256': common.digest(describe),
                        'comments_required': attrs.get('statusChangeComments', {}).get('mandatory') is True,
                        'reason_eligibility_fields_exposed': reason['eligibility_fields_exposed'],
                        'reason_enabled_flags_verified': reason['enabled_flags_verified'],
                        'reason_eligibility_source': reason['eligibility_source'],
                        'reason': reason['choices'], 'outcome': available}
            except (KeyError, TypeError, ValueError) as error:
                if isinstance(error, LifecycleError):
                    raise
                raise LifecycleError('CURRENT_CANCELLATION_CHOICES_REQUIRED', 'catalog_mismatch') from None

    def metadata(self, preview, today):
        require(type(today) is date and self.effective_date == today.isoformat(),
                'PROFILE_EFFECTIVE_DATE_MISMATCH')
        with self._read_window():
            return self._metadata(preview, today)

    def edit_options(self, identity, fields, *, today):
        """Read only the requested existing configuration LOVs for edit menus.

        These are the same owner reads used by immediate metadata validation;
        discovering choices never prepares or approves a write.
        """
        require(type(today) is date and self.effective_date == today.isoformat(),
                'PROFILE_EFFECTIVE_DATE_MISMATCH')
        require(isinstance(fields, (list, tuple)) and fields and
                all(isinstance(field, str) and field in METADATA | configuration.FIELDS
                    for field in fields) and len(set(fields)) == len(fields),
                'SELECTED_EDIT_FIELDS_REQUIRED')
        with self._read_window():
            self.access(identity)
            describe = self.get(ROOT + '/describe')
            try:
                root = describe['Resources']['learningAssignmentProfiles']
                require('PATCH' in {a.get('method') for a in root['item']['actions']},
                        'UPDATE_ACTION_REQUIRED', 'catalog_mismatch')
                attrs, choices = common.attributes(root), {}
                for field in fields:
                    require(attrs.get(field, {}).get('updatable') is True and
                            attrs[field].get('allowChanges') == 'always',
                            'FIELD_NOT_UPDATABLE', 'catalog_mismatch', [field])
                    observation = self._choice_observation(describe, field, today)
                    require(observation is not None and observation.get('choices'),
                            'CURRENT_EDIT_CHOICES_REQUIRED', 'catalog_mismatch', [field])
                    choices[field] = observation['choices']
                return {'context': dict(self.context), 'product_date': today.isoformat(),
                        'observed_at': datetime.now(timezone.utc).isoformat(),
                        'describe_sha256': common.digest(describe), 'choices': choices}
            except (KeyError, TypeError, ValueError) as error:
                if isinstance(error, LifecycleError):
                    raise
                raise LifecycleError('CURRENT_EDIT_CHOICES_REQUIRED', 'catalog_mismatch') from None

    def _metadata(self, preview, today):
        describe = self.get(ROOT + '/describe')
        try:
            root = describe['Resources']['learningAssignmentProfiles']
            require('PATCH' in {v.get('method') for v in root['item']['actions']},
                    'UPDATE_ACTION_REQUIRED', 'catalog_mismatch')
            attrs = common.attributes(root)
            values = preview['payload']['parts'][0]['payload']
            choice_codes, selected_choices, choice_evidence = {}, {}, {}
            for field, value in values.items():
                if field == CRITERIA:
                    continue
                attr = attrs.get(field, {})
                require(attr.get('updatable') is True and attr.get('allowChanges') == 'always',
                        'FIELD_NOT_UPDATABLE', 'catalog_mismatch', [field])
                require(not (attr.get('mandatory') and value is None), 'REQUIRED_FIELD_CLEAR', fields=[field])
                limit = attr.get('maxLength', attr.get('precision'))
                require(not (isinstance(value, str) and limit and len(value) > int(limit)),
                        'FIELD_LENGTH', fields=[field])
                if value is not None:
                    selected = CHOICE_ALIASES.get(field, field)
                    if selected not in selected_choices:
                        observed = self._choice_observation(describe, field, today)
                        selected_choices[selected] = (None if observed is None else
                                                      {v['code'] for v in observed['choices']})
                        if observed and observed.get('eligibility_sha256'):
                            choice_evidence[selected] = observed['eligibility_sha256']
                    choices = selected_choices[selected]
                    if choices is not None:
                        require(value in choices, 'CURRENT_CHOICE_REQUIRED', 'catalog_mismatch', [field])
                        choice_codes[field] = sorted(choices)
            if values.get(CRITERIA) or len(preview['payload']['parts']) > 1:
                child = root['children'][CRITERIA]
                child_attrs = common.attributes(child)
                if values.get(CRITERIA):
                    require('POST' in {v.get('method') for v in child['collection']['actions']},
                            'CRITERIA_CREATE_ACTION_REQUIRED', 'catalog_mismatch')
                if len(preview['payload']['parts']) > 1:
                    require('DELETE' in {v.get('method') for v in child['item']['actions']},
                            'CRITERIA_DELETE_ACTION_REQUIRED', 'catalog_mismatch')
                for row in values.get(CRITERIA, []):
                    for field in row:
                        require(child_attrs.get(field, {}).get('updatable') is True,
                                'CRITERION_FIELD_UNWRITABLE', 'catalog_mismatch', [field])
            # The loader adds addressing attributes that are not in the
            # semantic delta. Retain their current REST contract so the task
            # can qualify the complete emitted root body, including its key.
            contract_fields = ('updatable', 'allowChanges', 'type', 'format')
            return {'describe_sha256': common.digest(describe), 'choice_codes': choice_codes,
                    'root_attribute_contract': {name: {key: attr.get(key) for key in contract_fields}
                                                for name, attr in attrs.items()},
                    'choice_evidence': choice_evidence}
        except (KeyError, TypeError, ValueError) as error:
            if isinstance(error, LifecycleError):
                raise
            raise LifecycleError('CURRENT_LIFECYCLE_METADATA_REQUIRED', 'catalog_mismatch') from None

    def batch(self, payload):
        require(isinstance(payload, dict) and set(payload) == {'parts'}
                and isinstance(payload['parts'], list) and 1 <= len(payload['parts']) <= 201,
                'EXACT_LIFECYCLE_BATCH_REQUIRED')
        parts = payload['parts']
        parent = parts[0].get('path', '')
        require(re.fullmatch('/learningAssignmentProfiles/' + common.KEY, parent), 'EXACT_PARENT_REQUIRED')
        for index, part in enumerate(parts):
            require(set(part) <= {'id', 'path', 'operation', 'effectiveOf', 'payload', 'ifMatch'}, 'INVALID_BATCH_PART')
            if index == 0:
                require(part.get('operation') == 'update' and part.get('effectiveOf') == 'RangeMode=UPDATE'
                        and isinstance(part.get('payload'), dict) and set(part['payload']) <=
                        METADATA | configuration.FIELDS | policy.CANCEL_FIELDS | {CRITERIA}, 'UPDATE_ONLY')
            else:
                require(part.get('operation') == 'delete' and part.get('effectiveOf') == 'RangeMode=DELETE_CHANGES'
                        and part.get('payload') == {} and re.fullmatch(re.escape(parent + '/child/' + CRITERIA + '/')
                            + common.KEY, part.get('path', '')), 'CRITERIA_DELETE_ONLY')
        return self._request('POST', BASE, payload=payload)
