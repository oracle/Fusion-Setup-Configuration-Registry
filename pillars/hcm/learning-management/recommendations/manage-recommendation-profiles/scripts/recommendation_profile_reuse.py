"""Explicit, local no-change profile reuse review; no lookup, update or load.

Supplied observations remain unverified. A live workflow must obtain independent
identity and current state through the declared existing discovery/Core route.
The session captures an explicit caller decision, not authenticated user consent.
"""
from copy import deepcopy
import secrets

import recommendation_contract as C
import recommendation_intake as I
import recommendation_withdrawal_guard as G


def observed(value, *, environment, now):
    C.require(isinstance(value, dict) and set(value) == {
        'environment', 'observedAt', 'sourceReference', 'profile'}, 'Exact supplied observation required')
    C.require(G.origin(value['environment']) == G.origin(environment), 'Wrong environment')
    C.text(value['sourceReference'], 'observation source')
    C.require(0 <= (G.timestamp(now) - G.timestamp(value['observedAt'])).total_seconds() <= 60,
              'Fresh profile observation required')
    C.profile_identity(value['profile'])
    C.text(value['profile'].get('recommendationProfileNumber'), 'profile number')
    for child in C.CHILDREN: C.child_items(value['profile'], child)


def review(request, observations, *, environment, now):
    C.require(request.get('operation') == 'create', 'Reuse belongs to create intake, not maintenance')
    C.prepare(request)
    C.require(isinstance(observations, list) and observations, 'Existing candidate observations required')
    rows, ids, numbers = [], set(), set()
    for obs in observations:
        observed(obs, environment=environment, now=now)
        actual = obs['profile']; ident = C.profile_identity(actual); number = actual['recommendationProfileNumber']
        C.require(ident not in ids and number not in numbers, 'Duplicate/conflicting profile candidates')
        ids.add(ident); numbers.add(number)
        comparison = deepcopy(request)
        # Bind a comparison to the observed existing number. Never fabricate a
        # loader receipt, modify the original request or send this as a payload.
        comparison['profile'].setdefault('recommendationProfileNumber', number)
        match = C.verify(comparison, actual)
        rows.append({'id': ident, 'number': number, 'match': match,
                     'observation': deepcopy(obs), 'comparisonFingerprint': I.digest(actual)})
    result = {'status': 'needs_explicit_reuse_choice', 'environment': environment,
              'request': deepcopy(request), 'reviewedAt': now, 'candidates': rows,
              'executionEnabled': False, 'liveReady': False, 'approvalVerified': False,
              'evidenceStatus': 'supplied_not_live_verified'}
    result['fingerprint'] = I.digest(result)
    return result


class Decisions:
    def __init__(self): self._choices = {}

    def choose(self, reviewed, ident, *, decision, actor, now):
        expected = review(reviewed['request'], [r['observation'] for r in reviewed['candidates']],
                          environment=reviewed['environment'], now=reviewed['reviewedAt'])
        C.require(reviewed == expected, 'Reuse review changed')
        C.require(decision == 'reuse_without_changes', 'Explicit no-change reuse decision required')
        C.text(actor, 'decision actor')
        C.require(0 <= (G.timestamp(now) - G.timestamp(reviewed['reviewedAt'])).total_seconds() <= 300,
                  'Reuse review expired')
        selected = [r for r in reviewed['candidates'] if r['id'] == ident]
        C.require(len(selected) == 1 and selected[0]['match']['status'] == 'passed',
                  'Select one matching profile; differences require separate maintenance')
        token = secrets.token_urlsafe(32)
        self._choices[token] = (deepcopy(reviewed), deepcopy(selected[0]), now)
        return token

    def confirm(self, token, current, *, now):
        saved = self._choices.pop(token, None)
        C.require(saved is not None, 'Missing or consumed reuse decision')
        reviewed, selected, chosen_at = saved
        C.require(0 <= (G.timestamp(now) - G.timestamp(chosen_at)).total_seconds() <= 300, 'Decision expired')
        observed(current, environment=reviewed['environment'], now=now)
        C.require(G.timestamp(current['observedAt']) >= G.timestamp(chosen_at)
                  and current['sourceReference'] != selected['observation']['sourceReference'],
                  'Independent post-choice profile read required')
        C.require(I.digest(current['profile']) == selected['comparisonFingerprint'],
                  'Profile changed after choice; review again')
        return {'status': 'local_reuse_decision_confirmed', 'profileId': selected['id'],
                'profileNumber': selected['number'], 'decision': 'reuse_without_changes',
                'reviewFingerprint': reviewed['fingerprint'], 'writes': 0,
                'executionEnabled': False, 'approvalVerified': False,
                'evidenceStatus': 'supplied_not_live_verified'}
