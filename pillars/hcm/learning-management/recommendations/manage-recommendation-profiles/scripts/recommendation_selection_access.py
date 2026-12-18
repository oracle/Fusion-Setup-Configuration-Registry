"""Recommendations saved-list access assessment via the selected Core session.

No login, retries, security changes, extraction or writes. Subject verification
belongs to the existing Core/Catalog identity provider, not caller-entered names.
"""
import copy
from datetime import timedelta
import importlib.util
import json
from pathlib import Path

import recommendation_contract as C
import recommendation_intake as I
from recommendation_withdrawal_guard import origin

_spec = importlib.util.spec_from_file_location('recommendation_access_evidence',
    Path(__file__).resolve().parents[3] / 'learning-management-common/scripts/selection_access_evidence.py')
shared = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(shared)

PRIVILEGE = 'WLF_RECOMMEND_BY_FILTERED_LIST_PRIV'
ACTION = '/vbcs/hcm/learning-resources/flows/main/page/recommendation-profile-details/actions/recommend-by-filtered-list'
SCIM = '/hcmRestApi/scim/Users'
# hcmLearn JAZN, Bronze 261118.1700.S: direct grant, not Assignment's duty chain.
MAPPED_ROLES = frozenset({'ORA_WLF_LEARNING_SPECIALIST_JOB'})
WARNING = {'code': 'REC_SAVED_LIST_ACCESS_ASSESSED', 'message':
    'Selection access is assessed from current roles and reviewed Recommendations JAZN; '
    'effective grants and deployment equivalence remain unverified. Fusion enforces the approved operation; stop on denial.'}


def context(scope, target_origin, list_id):
    C.require(isinstance(scope, dict) and set(scope) == {'environment', 'principal', 'inputFingerprint'},
              'Exact selection scope required')
    for k in scope: C.text(scope[k], k)
    origin(target_origin)
    C.identifier(list_id, 'ListId')
    return dict(scope, origin=target_origin.rstrip('/'), listId=list_id)


def observe(*, scope, target_origin, list_id, identity, core_get, observed_at, audit=None):
    """Called at REC-LOOKUPS after prerequisite routing and identity verification.

    core_get is the target-bound existing Core GET callback. It must preserve its
    own denial/transport classifications; this adapter performs no retry/fallback.
    """
    bound = context(scope, target_origin, list_id)
    C.require(identity == {'userName': scope['principal'], 'source': 'verified_oauth_subject'},
              'Require the current session verified subject, not typed identity')
    now = C.date(observed_at, 'access observation')
    if audit is not None:
        try:
            reference, stamp = shared.audit_grant(audit, bound, now, ACTION, PRIVILEGE)
        except (KeyError, TypeError, ValueError, AttributeError, OverflowError) as exc:
            raise C.ContractError('Current exact security-owner audit is denied, stale, incomplete or mismatched') from exc
        facts = {'basis': 'effective_access_audit', 'report_reference': reference,
                 'grants_verified': True, 'deployment_verified': True, 'warnings': [],
                 'audit': copy.deepcopy(audit)}
        decision = 'allowed'
    else:
        C.require(callable(core_get), 'Selected Core GET callback required')
        payload = core_get(bound['origin'] + SCIM,
                           {'filter': 'userName eq ' + json.dumps(scope['principal']), 'count': '2'}, timeout=15)
        try:
            roles = shared.assigned_roles(payload, scope['principal'])
        except (TypeError, ValueError, AttributeError) as exc:
            raise C.ContractError('Require one complete active exact-user role result') from exc
        mapped = sorted(MAPPED_ROLES.intersection(roles))
        C.require(mapped, 'No reviewed Recommendations role grant; obtain current exact security-owner audit')
        stamp = now.isoformat(); decision = 'assessed'
        facts = {'basis': 'documented_role_chain_assessment', 'roles': roles, 'mapped_roles': mapped,
                 'grants_verified': False, 'deployment_verified': False, 'warnings': [copy.deepcopy(WARNING)]}
    body = {'schemaVersion': 1, 'owner': 'recommendations.saved_list_selection_access',
            'context': bound, 'observedAt': stamp, **facts}
    return {'scope': copy.deepcopy(scope), 'origin': bound['origin'], 'listId': list_id,
            'privilege': PRIVILEGE, 'action': ACTION, 'decision': decision, 'observedAt': stamp,
            'sourceReference': 'recommendation_selection_access.observe',
            'assessment': dict(body, fingerprint=I.digest(body))}


def validate(observation, *, scope, target_origin, list_id, now):
    """Validate retained host observations; hashes detect drift, not provenance."""
    bound = context(scope, target_origin, list_id)
    C.require(isinstance(observation, dict) and set(observation) == {
        'scope','origin','listId','privilege','action','decision','observedAt','sourceReference','assessment'},
        'Current provider-owned selection access assessment required; a supplied allow flag is insufficient')
    C.require(observation['scope'] == scope and observation['origin'] == bound['origin']
              and observation['listId'] == list_id and observation['privilege'] == PRIVILEGE
              and observation['action'] == ACTION and observation['sourceReference'] == 'recommendation_selection_access.observe',
              'Selection access binding changed')
    a = observation['assessment']
    C.require(isinstance(a, dict), 'Missing selection assessment')
    body = {k:v for k,v in a.items() if k != 'fingerprint'}
    C.require(a.get('fingerprint') == I.digest(body) and type(a.get('schemaVersion')) is int
              and a['schemaVersion'] == 1 and a.get('context') == bound
              and a.get('owner') == 'recommendations.saved_list_selection_access'
              and a.get('observedAt') == observation['observedAt'], 'Selection assessment changed')
    observed = C.date(a['observedAt'], 'access observation'); instant = C.date(now, 'now')
    C.require(0 <= (instant-observed).total_seconds() < 300, 'Selection access expired or future dated')
    common = {'schemaVersion','owner','context','observedAt','basis','grants_verified','deployment_verified','warnings'}
    if a.get('basis') == 'documented_role_chain_assessment':
        C.require(set(body) == common | {'roles','mapped_roles'} and isinstance(a['roles'], list)
                  and all(isinstance(x,str) and x.strip() for x in a['roles'])
                  and a['roles'] == sorted(set(a['roles'])) and a['mapped_roles'] == sorted(MAPPED_ROLES.intersection(a['roles']))
                  and a['mapped_roles'] and a['grants_verified'] is False and a['deployment_verified'] is False
                  and a['warnings'] == [WARNING] and observation['decision'] == 'assessed',
                  'Invalid documented-role access assessment')
    elif a.get('basis') == 'effective_access_audit':
        C.require(set(body) == common | {'report_reference','audit'} and a['grants_verified'] is True
                  and a['deployment_verified'] is True and a['warnings'] == [] and observation['decision'] == 'allowed',
                  'Invalid effective-access audit assessment')
        try:
            reference, stamp = shared.audit_grant(a['audit'], bound, instant, ACTION, PRIVILEGE)
        except (KeyError, TypeError, ValueError, AttributeError, OverflowError) as exc:
            raise C.ContractError('Security audit no longer qualifies') from exc
        C.require(reference == a['report_reference'] and stamp == a['observedAt'], 'Audit attribution changed')
    else:
        raise C.ContractError('Unknown access assessment basis')
    return {'selectionAccessAssessed': True, 'selectionAccessVerified': a['grants_verified'],
            'basis': a['basis'], 'deploymentVerified': a['deployment_verified'],
            'warnings': copy.deepcopy(a['warnings']),
            'validUntil': (observed + timedelta(seconds=300)).isoformat()}
