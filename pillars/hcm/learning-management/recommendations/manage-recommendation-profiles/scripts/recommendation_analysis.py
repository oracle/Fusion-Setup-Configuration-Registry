"""Recommendations adapter for the shared Analysis catalog, never a roster.

The caller supplies its workflow-selected Core reader and verified identity.
No Assignment learning-item context or privilege is borrowed.
"""
from datetime import datetime, timezone
from pathlib import Path
import sys
import recommendation_contract as C

COMMON = Path(__file__).resolve().parents[3] / 'learning-management-common/scripts'
if str(COMMON) not in sys.path:
    sys.path.insert(0, str(COMMON))
import analysis_catalog as catalog

OWNER = 'resolve_recommendation_analysis_report'
FIELDS = ('inputFingerprint',)


def select(audience, *, context, identity, core_query, **options):
    C.require(isinstance(audience, dict) and set(audience) == {'method', 'reference'}
              and audience['method'] == 'Analysis report criteria', 'Exact Analysis audience required')
    observation = catalog.resolve(audience['reference'], owner=OWNER, required_fields=FIELDS,
        context=context, identity=identity, core_query=core_query, identifier_kind='Report name', **options)
    return {'input': dict(audience), 'catalog': observation}


def criterion(audience, proof, *, environment, input_fingerprint, now=None):
    C.require(isinstance(proof, dict) and set(proof) == {'input', 'catalog'} and proof['input'] == audience,
              'Exact Analysis catalog selection required')
    observation = proof['catalog']
    C.require(isinstance(observation, dict) and isinstance(observation.get('context'), dict),
              'Scoped Analysis catalog observation required')
    context = observation['context']
    C.require(context.get('environment') == environment and context.get('inputFingerprint') == input_fingerprint,
              'Analysis selection target or profile input changed')
    C.require(not catalog.validate_observation(observation, owner=OWNER, required_fields=FIELDS,
        context=context, now=now or datetime.now(timezone.utc), max_age_seconds=300),
        'Analysis catalog selection changed or expired')
    C.require(observation['report']['reportName'] == audience['reference'], 'Analysis name changed')
    return {'sourceType': 'ORA_ANALYSIS', 'reportName': observation['report']['reportName']}


def check_proposal(observation, audience, target, input_fingerprint, *, now):
    criterion(audience, {'input': audience, 'catalog': observation}, environment=target['environment'],
              input_fingerprint=input_fingerprint, now=C.date(now, 'now'))
    context = observation['context']
    C.require(all(context.get(k) == target[k] for k in ('origin', 'environment', 'principal')),
              'Analysis catalog target or executing principal changed')
    # Evaluate As remains explicit in the retained observation; catalog identity
    # does not qualify report execution semantics or membership under that user.
