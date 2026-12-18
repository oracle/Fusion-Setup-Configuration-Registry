"""Career Role name discovery through scoped, read-only Core profile LOV reads.

Job model ProfileId is the recommendation JobProfileId. A selected identity is
session-bound evidence for preparation, never approval or recipient eligibility.
"""
import copy
from datetime import datetime, timezone
import hashlib
import hmac
import math
from pathlib import Path
import secrets
import time

import recommendation_contract as C
import recommendation_intake as I
import recommendation_references as references
from recommendation_withdrawal_guard import origin

PATH = '/hcmRestApi/resources/11.13.18.05/profilesLov'
FIELDS = ('ProfileId', 'ProfileCode', 'Description')
CONTRACT = 'career-role-job-model-lov-v1'
MAX_SECONDS = 20
MAX_AGE = 300
_KEY = secrets.token_bytes(32)


class ReadFailure(C.ContractError):
    def __init__(self, failure_class, message):
        super().__init__(message)
        self.failure_class = failure_class


def _seal(body):
    return hmac.new(_KEY, I.digest(body).encode(), hashlib.sha256).hexdigest()


def _signed(body):
    return {**body, 'seal': _seal(body)}


def _verify(value):
    C.require(isinstance(value, dict) and isinstance(value.get('seal'), str), 'Missing Career Role session evidence')
    body = {k: v for k, v in value.items() if k != 'seal'}
    C.require(hmac.compare_digest(value['seal'], _seal(body)), 'Career Role evidence changed or session expired')


def _now(now=None):
    actual = datetime.now(timezone.utc)
    return max(actual, C.date(now.isoformat() if isinstance(now, datetime) else now, 'Verification time')) if now is not None else actual


def _fresh(value, now):
    age = (now - C.date(value, 'Career Role observation time')).total_seconds()
    C.require(0 <= age <= MAX_AGE, 'Career Role evidence expired or future-dated; resolve again')


def _deadline(deadline, clock):
    current = clock()
    C.require(type(current) in (int, float) and math.isfinite(current), 'Invalid Career Role clock')
    C.require(deadline is None or type(deadline) in (int, float) and math.isfinite(deadline) and current < deadline,
              'Career Role read deadline exhausted')
    return min(deadline, current + MAX_SECONDS) if deadline is not None else current + MAX_SECONDS


def _binding(selection, scope, consumer):
    C.require(isinstance(selection, dict) and set(selection) == {'kind', 'resourceType', 'reference'}
              and selection['kind'] == 'Specific resource' and selection['resourceType'] == 'Career Roles',
              'Expected an original specific Career Role selection')
    name = C.text(selection['reference'], 'Career Role name')
    C.require(len(name) <= 250 and not any(ord(c) < 32 or ord(c) == 127 or c in ";,='\\" for c in name),
              'Career Role search literal needs a qualified escaping contract or exact reference')
    C.require(isinstance(scope, dict) and set(scope) == {'environment', 'host', 'principal', 'runbook_ref'},
              'Exact Career Role workflow scope required')
    for key in scope: C.text(scope[key], key)
    origin(scope['host'])
    C.require(isinstance(consumer, dict) and set(consumer) == {'inputFingerprint', 'resourceIndex'}
              and type(consumer['resourceIndex']) is int and consumer['resourceIndex'] >= 0,
              'Exact Career Role consumer binding required')
    C.text(consumer['inputFingerprint'], 'Input fingerprint')
    return {'input': copy.deepcopy(selection), 'scope': copy.deepcopy(scope),
            'consumer': copy.deepcopy(consumer), 'contract': CONTRACT}


def _get(reads, scope, path, query, deadline, clock):
    C.require(reads.host == scope['host'] and reads.principal == scope['principal'],
              'Core reader target or principal changed')
    if clock() >= deadline:
        raise ReadFailure('process_timeout', 'Career Role read deadline exhausted')
    try:
        result = reads.get_before(path, query, deadline)
    except TimeoutError:
        raise ReadFailure('process_timeout', 'Career Role Core GET timed out; no profile was submitted') from None
    except OSError:
        raise ReadFailure('transport_or_environment', 'Career Role Core GET unavailable; check the configured environment and network') from None
    except ValueError:
        raise ReadFailure('fusion_api_error', 'Career Role Core GET failed; check current authentication, privilege and resource support') from None
    if clock() >= deadline:
        raise ReadFailure('process_timeout', 'Late Career Role read; coverage incomplete')
    C.require(reads.host == scope['host'] and reads.principal == scope['principal'],
              'Core reader target or principal changed')
    return result


def _metadata(reads, scope, deadline, clock):
    describe = _get(reads, scope, PATH + '/describe', {}, deadline, clock)
    resources = describe.get('Resources') if isinstance(describe, dict) else None
    resource = resources.get('profilesLov') if isinstance(resources, dict) else None
    C.require(isinstance(resource, dict) and isinstance(resource.get('attributes'), list),
              'Current Describe must expose profilesLov')
    attrs = resource['attributes']
    C.require(all(isinstance(a, dict) and isinstance(a.get('name'), str) for a in attrs), 'Malformed profile attributes')
    names = {a['name']: a for a in attrs}
    C.require(len(names) == len(attrs) and set(FIELDS) <= set(names)
              and names['ProfileId'].get('queryable') is True, 'Missing profile identity or exact-ID query contract')
    collection = resource.get('collection', {})
    C.require(isinstance(collection, dict) and isinstance(collection.get('actions'), list)
              and any(isinstance(a, dict) and a.get('method') == 'GET' and not a.get('header')
                      for a in collection['actions']), 'Profile LOV collection GET unavailable')
    finders = collection.get('finders')
    C.require(isinstance(finders, list) and all(isinstance(f, dict) for f in finders), 'Malformed profile finder metadata')
    matches = [f for f in finders if f.get('name') == 'findByWord']
    C.require(len(matches) == 1 and isinstance(matches[0].get('attributes'), list)
              and all(isinstance(a, dict) for a in matches[0]['attributes']), 'Scoped profile name finder unavailable')
    params = [a.get('name') for a in matches[0]['attributes']]
    C.require(len(params) == len(set(params)) and {'SearchTerms', 'FilterAttributes', 'ProfileTypeId', 'ProfileUsageCode'} <= set(params),
              'Profile name finder lacks Job model scope')
    return {'fingerprint': I.digest(resource),
            'exactNameQueryable': names['Description'].get('queryable') is True,
            'diagnosticFields': list(FIELDS) + (['SetId'] if 'SetId' in names else [])}


def _query(name):
    # Source-qualified Job model scope, not a worker JobId or a Growth guide.
    return {'finder': 'findByWord;FilterAttributes=Description,ProfileTypeId=2,ProfileUsageCode=M,SearchTerms=' + name,
            'fields': ','.join(FIELDS), 'onlyData': 'true', 'limit': '100', 'offset': '0'}


def _row(row):
    C.require(isinstance(row, dict), 'Malformed Career Role row')
    value = row.get('ProfileId')
    C.require(type(value) is int or isinstance(value, str), 'Lossless Job Profile ID required')
    identity = C.identifier(str(value), 'Job Profile ID')
    # Hidden source fields are not required in the public LOV. If returned, they
    # must corroborate the source-qualified finder and active-model predicate.
    for key, expected in (('ProfileTypeId', 2), ('ProfileUsageCode', 'M'), ('ProfileStatusCode', 'A')):
        if key in row:
            C.require(type(row[key]) in (int, str) and row[key] in (expected, str(expected)), 'Career Role is outside active Job model scope')
    return {'id': identity, 'number': C.text(row.get('ProfileCode'), 'Job Profile code'),
            'name': C.text(row.get('Description'), 'Career Role name'), 'kind': 'Career Role',
            'status': 'A'}


def _pages(reads, scope, query, deadline, clock, *, normalize=_row):
    rows, offset, ids, codes = [], 0, set(), set()
    for _ in range(2):
        payload = _get(reads, scope, PATH, {**query, 'offset': str(offset)}, deadline, clock)
        C.require(isinstance(payload, dict) and isinstance(payload.get('items'), list)
                  and type(payload.get('count')) is int and payload['count'] == len(payload['items'])
                  and type(payload.get('offset')) is int and payload['offset'] == offset
                  and type(payload.get('hasMore')) is bool and payload['count'] <= 100,
                  'Incomplete Career Role pagination')
        for raw in payload['items']:
            row = normalize(raw)
            C.require(row['id'] not in ids and row['number'] not in codes, 'Duplicate/conflicting Career Role identity')
            ids.add(row['id']); codes.add(row['number']); rows.append(row)
        if not payload['hasMore']: return rows
        C.require(payload['count'] > 0, 'Career Role pagination made no progress')
        offset += payload['count']
    raise C.ContractError('Career Role search exceeds two pages; coverage incomplete')


def _name_diagnostic(reads, scope, name, metadata, deadline, clock):
    # A broad exact-name read explains an empty finder; it NEVER qualifies a role.
    C.require(metadata['exactNameQueryable'], 'Exact profile-name diagnostic is unsupported by current metadata')
    fields = metadata['diagnosticFields']
    def identity(raw):
        C.require(isinstance(raw, dict), 'Malformed profile-name diagnostic row')
        value = raw.get('ProfileId')
        C.require(type(value) is int or isinstance(value, str), 'Lossless diagnostic Profile ID required')
        result = {'id': C.identifier(str(value), 'Diagnostic Profile ID'),
                  'number': C.text(raw.get('ProfileCode'), 'Diagnostic profile code'),
                  'name': C.text(raw.get('Description'), 'Diagnostic profile name')}
        C.require(result['name'] == name, 'Exact profile-name diagnostic returned a different name')
        if 'SetId' in fields:
            C.require('SetId' in raw, 'Profile-name diagnostic omitted SetId')
            value = raw['SetId']
            C.require(value is None or (type(value) in (int, str) and str(value).isascii()
                      and str(value).isdigit()), 'Malformed diagnostic reference-data set')
            result['setId'] = None if value is None else str(value)
        return result
    rows = _pages(reads, scope, {'q': "Description='" + name + "'", 'fields': ','.join(fields),
                                'onlyData': 'true', 'limit': '100', 'offset': '0'},
                  deadline, clock, normalize=identity)
    return {'status': 'name_present_outside_scope' if rows else 'no_exact_name_observed',
            'profiles': rows, 'qualification': 'diagnostic_only', 'liveReady': False}


def _snapshot(rows, scope, consumer, observed):
    return {'environment': scope['environment'], 'principal': scope['principal'],
            'inputFingerprint': consumer['inputFingerprint'], 'observedAt': observed,
            'sourceReference': PATH + ' / findByWord / Job model scope',
            'pages': [{'offset': 0, 'count': len(rows), 'hasMore': False, 'items': rows}]}


def discover(selection, scope, consumer, reads, *, deadline=None, clock=time.monotonic):
    binding = _binding(selection, scope, consumer)
    deadline = _deadline(deadline, clock); observed = _now().isoformat()
    metadata = _metadata(reads, scope, deadline, clock)
    rows = _pages(reads, scope, _query(selection['reference']), deadline, clock)
    diagnostic = _name_diagnostic(reads, scope, selection['reference'], metadata, deadline, clock) if not rows else None
    snapshot = _snapshot(rows, scope, consumer, observed)
    refscope = {k: snapshot[k] for k in ('environment', 'principal', 'inputFingerprint')}
    review = references.review_name(selection['reference'], 'Career Role', snapshot, refscope, now=_now().isoformat())
    return _signed({**binding, 'review': review, 'snapshot': snapshot,
                    'metadataFingerprint': metadata['fingerprint'], 'diagnostic': diagnostic,
                    'observedAt': observed, 'liveReady': False})


def resolve_selected(review, selection, scope, consumer, reads, *, selected_id=None,
                     reviewed_fingerprint=None, deadline=None, clock=time.monotonic):
    binding = _binding(selection, scope, consumer); _verify(review)
    C.require(all(review.get(k) == v for k, v in binding.items()), 'Career Role review belongs to different input or target')
    _fresh(review['observedAt'], _now())
    refscope = {**{k: scope[k] for k in ('environment', 'principal')}, 'inputFingerprint': consumer['inputFingerprint']}
    chosen = references.select_name(review['review'], review['snapshot'], refscope, now=_now().isoformat(),
                                    selected_id=selected_id, reviewed_fingerprint=reviewed_fingerprint)
    deadline = _deadline(deadline, clock)
    C.require(_metadata(reads, scope, deadline, clock)['fingerprint'] == review['metadataFingerprint'], 'Career Role metadata changed; rediscover')
    query = {**_query(selection['reference']), 'q': 'ProfileId=' + chosen['identity']['id']}
    exact = _pages(reads, scope, query, deadline, clock)
    C.require(len(exact) == 1 and exact[0] == chosen['identity'], 'Career Role disappeared or identity/code/name changed; rediscover')
    _fresh(review['observedAt'], _now())
    return _signed({**binding, 'identity': exact[0], 'identityType': 'JobProfileId',
                    'observedAt': review['observedAt'], 'recheckedAt': _now().isoformat(),
                    'metadataFingerprint': review['metadataFingerprint'], 'reviewFingerprint': review['review']['fingerprint'],
                    'eligibilityStatus': 'processing_unverified', 'liveReady': False})


def qualify_resource(selection, proof, scope, input_fingerprint, resource_index, *, now=None):
    binding = _binding(selection, scope, {'inputFingerprint': input_fingerprint, 'resourceIndex': resource_index})
    _verify(proof)
    C.require(all(proof.get(k) == v for k, v in binding.items()) and proof.get('identityType') == 'JobProfileId'
              and proof.get('liveReady') is False and proof.get('eligibilityStatus') == 'processing_unverified',
              'Career Role identity or consumer binding changed')
    _fresh(proof['observedAt'], _now(now)); _fresh(proof['recheckedAt'], _now(now))
    return {'objectCategory': 'CAREER_ROLES', 'objectId': C.identifier(proof['identity']['id'], 'Job Profile ID')}


def check_proposal(resource, scope, target, input_fingerprint, *, now=None):
    C.require(isinstance(resource, dict) and set(resource) == {'input', 'discovery', 'criterion', 'index', 'position'},
              'Career Role provenance missing or changed')
    C.require(isinstance(scope, dict) and {k: scope.get(k) for k in ('environment', 'principal')} ==
              {k: target.get(k) for k in ('environment', 'principal')} and scope.get('host') == target.get('origin'),
              'Career Role proposal target differs')
    criterion = qualify_resource(resource['input'], resource['discovery'], scope, input_fingerprint, resource['index'], now=now)
    C.require(resource['criterion'] == criterion, 'Career Role mapped criterion changed')
    return criterion


def capture_resources(unit, scope, reads, *, choices=None, reviews=None, deadline=None, clock=time.monotonic):
    """Resolve every specific Career Role selection or retain questions/blockers.

    For choices, pass the retained indexed reviews and exact displayed fingerprint.
    This entry point is selected only at REC-LOOKUPS after workflow access checks.
    """
    import recommendation_mapping as mapping
    C.require(unit.get('status') == 'local_ready' and unit.get('effective', {}).get('type') == 'specific'
              and unit['effective'].get('category') == 'Career role recommendations', 'Expected locally valid specific Career Role profile')
    selections = [r['selection'] for r in unit['selections']]
    C.require(0 < len(selections) <= 200, 'Supply one to 200 Career Role references')
    fingerprint = mapping.unit_fingerprint(unit)
    # Validate all inputs before any request; no partial profile can escape.
    for index, selection in enumerate(selections): _binding(selection, scope, {'inputFingerprint': fingerprint, 'resourceIndex': index})
    C.require(choices is None or isinstance(choices, dict), 'Expected indexed explicit choices')
    C.require(reviews is None or isinstance(reviews, dict), 'Expected indexed retained reviews')
    for values in (choices or {}, reviews or {}):
        C.require(all(type(k) is int and 0 <= k < len(selections) for k in values), 'Invalid Career Role resource index')
    deadline = _deadline(deadline, clock)
    result = {'status': 'resolved_locally', 'resources': [], 'resourceScope': copy.deepcopy(scope),
              'reviews': [], 'questions': [], 'blockers': [], 'liveReady': False}
    ids = set()
    for index, selection in enumerate(selections):
        consumer = {'inputFingerprint': fingerprint, 'resourceIndex': index}
        try:
            review = (reviews or {}).get(index)
            if review is None: review = discover(selection, scope, consumer, reads, deadline=deadline, clock=clock)
            _verify(review)
            C.require(all(review.get(k) == v for k,v in _binding(selection,scope,consumer).items()), 'Foreign Career Role review')
            _fresh(review['observedAt'], _now())
            result['reviews'].append({'index': index, 'review': copy.deepcopy(review)})
            diagnostic = review.get('diagnostic')
            if diagnostic and diagnostic['status'] == 'name_present_outside_scope':
                unset = any('setId' in row and row['setId'] is None for row in diagnostic['profiles'])
                message = ('The exact profile name exists, but the qualified Career Role finder excludes it. '
                           'Check profile type, active status and reference-data set filtering with the profile owner; '
                           'the broader profile ID cannot qualify a Career Role.')
                if unset:
                    message += (' A matching profile has an unset reference-data set; enabled Talent set filtering '
                                'can exclude null sets. Do not change settings or assign a set automatically.')
                result['blockers'].append({'index': index, 'failure_class': 'catalog_or_metadata_mismatch',
                    'code': 'career_role_scope_excluded', 'message': message,
                    'diagnostic': copy.deepcopy(diagnostic)})
                continue
            choice = (choices or {}).get(index, {})
            C.require(isinstance(choice, dict) and set(choice) <= {'selected_id', 'reviewed_fingerprint'}, 'Malformed explicit Career Role choice')
            if review['review']['status'] != 'unique_exact' and 'selected_id' not in choice:
                result['questions'].append({'index': index, 'reference': selection['reference'],
                    'status': review['review']['status'], 'choices': copy.deepcopy(review['review']['choices']),
                    'reviewedFingerprint': review['review']['fingerprint'],
                    'message': 'Choose an accessible active Job model profile or refine the name; no global absence is claimed.'})
                continue
            proof = resolve_selected(review, selection, scope, consumer, reads, deadline=deadline, clock=clock, **choice)
            criterion = qualify_resource(selection, proof, scope, fingerprint, index)
            C.require(criterion['objectId'] not in ids, 'Multiple references resolved to the same Job Profile')
            ids.add(criterion['objectId']); result['resources'].append({'input': copy.deepcopy(selection), 'discovery': proof})
        except ReadFailure as exc:
            result['blockers'].append({'index': index, 'failure_class': exc.failure_class, 'message': str(exc)})
        except C.ContractError as exc:
            result['blockers'].append({'index': index, 'failure_class': 'catalog_or_metadata_mismatch', 'message': str(exc)})
        except (ValueError, OSError, TimeoutError):
            result['blockers'].append({'index': index, 'failure_class': 'catalog_or_metadata_mismatch',
                'message': 'Career Role lookup or exact recheck is unavailable, incomplete, stale or changed; resolve current Core access/metadata and retry reads.'})
    if result['questions'] or result['blockers']:
        result['resources'] = []
        result['status'] = 'blocked' if result['blockers'] else 'needs_user_input'
    return result


# Reuse Recommendations' Core-only transport and principal checks. No HTTP,
# token cache, credential handling or mutating client is introduced here.
from recommendation_discovery import CoreReads as _ProfileReads


class CoreReads(_ProfileReads):
    READ_HEADERS = ('Cache-Control=no-cache', 'Pragma=no-cache')

    def __init__(self, host, *, deadline):
        self._initial_deadline = deadline
        super().__init__(host)

    def _principal(self, deadline=None):
        # Include initial identity collection in the same bounded operation.
        return super()._principal(self._initial_deadline if deadline is None else deadline)

    def get_before(self, path, query, deadline):
        C.require(path in (PATH, PATH + '/describe'), 'Undeclared Career Role GET path')
        self._check_principal(deadline)
        result = self._read(path, query, deadline)
        self._check_principal(deadline)
        return result


def prepare_and_capture_resources(project, unit, scope, *, choices=None, reviews=None, deadline=None):
    """Routed host entry; active project, admin access and Run Book precede this."""
    project = Path(project).resolve()
    C.require((project / 'state/project-state.json').is_file(), 'Existing implementation project required')
    C.require(unit.get('status') == 'local_ready' and unit.get('effective', {}).get('type') == 'specific'
              and unit['effective'].get('category') == 'Career role recommendations', 'Expected locally valid specific Career Role profile')
    selections = [r['selection'] for r in unit['selections']]
    C.require(0 < len(selections) <= 200, 'Supply one to 200 Career Role references')
    import recommendation_mapping as mapping
    for index, selection in enumerate(selections):
        _binding(selection, scope, {'inputFingerprint': mapping.unit_fingerprint(unit), 'resourceIndex': index})
    deadline = _deadline(deadline, time.monotonic)
    reads = CoreReads(scope['host'], deadline=deadline)
    C.require(reads._configuration.get('environment') == scope['environment'], 'Configured Career Role environment differs')
    return capture_resources(unit, scope, reads, deadline=deadline, choices=choices, reviews=reviews)
