"""Bounded objective record verification; no customer execution route.

The existing Core exact-record reader exposes recipient, recommender category
and status, but hides resource identity/category and originating profile.
Historical log correlation must never become current relationship verification.
Source qualification is retained in private project evidence, outside runtime
distribution.
"""
import hashlib
import re

import recommendation_variants as V
import recommendation_withdrawal_targets as W

CREATE = re.compile(r'WlfRecommendationsAMImpl: Creating recommendation for  PersonId: (\d+) '
                    r'ObjectId: (\d+) ObjectCategory: (\w+) RecommendationProfileId: (\d+)\s*$')
CONTEXT = re.compile(r'WlfRecommendationsAMImpl: Creating recommendation context for RecommendationId:(\d+)\s*$')
STATUS = 'ORA_WLF_RECOM_STATUS_'
KNOWN_STATUSES = frozenset(STATUS + value for value in
                         ('NEW', 'IN_VIEW', 'VIEWED', 'READ', 'WITHDRAWN', 'ENGAGED', 'NOT_INTR'))
POSITIVE_STATUSES = frozenset(STATUS + value for value in ('NEW', 'IN_VIEW', 'VIEWED', 'READ'))


def expectation(value):
    W.require(isinstance(value, dict), 'input_validation', 'Objective expectation required.')
    for field in ('recommendationId', 'recommendedToId', 'objectId', 'recommendationProfileId', 'workerRequestId'):
        W.require(W.identifier(value.get(field)), 'input_validation', 'Exact objective identities required.')
    W.require(value.get('objectCategory') in ('SKILLS', 'CAREER_ROLES') and
              V.OBJECTIVE_CATEGORIES.get(value.get('recommendationCategory')) == value['objectCategory'],
              'input_validation', 'Objective resource category and recommender category disagree.')
    W.require(value.get('identifierSemantics') == 'recommendation_primary_key_source_verified' and
              isinstance(value.get('logSha256'), str) and
              re.fullmatch(r'[0-9a-f]{64}', value['logSha256']),
              'input_validation', 'Source-qualified recommendation identity and historical log digest required.')
    return {key: value[key] for key in ('recommendationId', 'recommendedToId', 'recommendationCategory')}


def creation_expectations(log_text, *, profile_id, object_category, recommendation_category, worker_id):
    """Extract adjacent creation/context events from one retained worker log.

    The selected developer workflow owns source provenance and file integrity.
    This digest detects changed evidence; it does not authenticate a log.
    """
    W.require(isinstance(log_text, str) and W.identifier(profile_id) and W.identifier(worker_id),
              'input_validation', 'Worker log and exact profile/worker IDs required.')
    W.require(object_category in ('SKILLS', 'CAREER_ROLES') and
              V.OBJECTIVE_CATEGORIES.get(recommendation_category) == object_category,
              'input_validation', 'Unsupported objective category pairing.')
    lines = log_text.splitlines()
    result, seen = [], set()
    digest = hashlib.sha256(log_text.encode()).hexdigest()
    for i, line in enumerate(lines):
        match = CREATE.search(line)
        if not match or match[4] != profile_id:
            continue
        W.require(match[3] == object_category, 'conflicting_selector', 'Logged profile category differs.')
        # Existing qualified workers log the context immediately after creation;
        # never skip another creation/update to borrow its identifier.
        following = next((text for text in lines[i + 1:] if text.strip()), '')
        context = CONTEXT.search(following)
        W.require(context is not None, 'incomplete', 'Creation has no adjacent recommendation-ID event.')
        ident = context[1]
        W.require(ident not in seen, 'ambiguous', 'Repeated creation identity cannot prove distinct results.')
        seen.add(ident)
        row = {'recommendationId': ident, 'recommendedToId': match[1], 'objectId': match[2],
               'objectCategory': match[3], 'recommendationProfileId': match[4],
               'recommendationCategory': recommendation_category, 'workerRequestId': worker_id,
               'logSha256': digest, 'identifierSemantics': 'recommendation_primary_key_source_verified'}
        expectation(row)
        result.append(row)
    W.require(bool(result), 'absent_or_inaccessible', 'No exact-profile creation evidence found.')
    return result


def assess(expected, resolved, scope, *, now):
    """Assess a fresh reader observation without weakening Learning Items checks."""
    selector = expectation(expected)
    snap = W.validate_snapshot(resolved, selector, scope, now=now)
    record = snap.get('record', {})
    W.require(all(record.get(k) == v for k, v in selector.items()),
              'conflicting_selector', 'Current record identity, recipient or recommender differs.')
    W.require(all(k in record for k in W.FIELDS), 'incomplete', 'Current record projection is incomplete.')
    W.require(record.get('recommendationStatus') in KNOWN_STATUSES,
              'catalog_mismatch', 'Unknown current recommendation status; do not infer active delivery.')
    return {'status': 'partial', 'currentRecordVerified': True,
            'observedAt': snap['observedAt'], 'currentStatus': record['recommendationStatus'],
            'currentPositiveStatus': record['recommendationStatus'] in POSITIVE_STATUSES,
            'exactRecipientVerified': True, 'recommenderCategoryVerified': True,
            'historicalObjectCategory': expected['objectCategory'],
            'historicalCorrelationVerified': True,
            'currentObjectIdVerified': False, 'currentObjectCategoryVerified': False,
            'currentProfileLinkVerified': False, 'learnerUIVerified': False,
            'completeAudienceVerified': False, 'endToEndVerified': False,
            'recordFingerprint': W.I.digest(record), 'historicalLogSha256': expected['logSha256'],
            'limitation': 'Current REST projection hides objectId, objectCategory and RecommendationProfileId.',
            'executionEnabled': False, 'action': None}


def verify(reads, expected, scope, *, now=W.clock):
    """Explicit developer workflow only; reuses the existing GET-only Core reader."""
    resolved = W.resolve(reads, expectation(expected), scope, now=now)
    return assess(expected, resolved, scope, now=now().isoformat())
