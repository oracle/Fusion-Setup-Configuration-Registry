"""Operation-scoped qualification observations, never persisted authorization.

Only trusted workflow adapters call observe with an owner read/validation
callback. JSON reports and user flags cannot be converted into observations.
Core's live captured-file validation and approval remain authoritative.
"""
from copy import deepcopy
from datetime import datetime, timezone, timedelta
import re

from catalog_access import fingerprint

STATES = ('Unverified', 'Ready for acceptance', 'Qualified', 'Requires owner change', 'Failed')
KINDS = frozenset({'transport', 'keys', 'capture', 'adapter', 'eligibility', 'impact',
                   'null', 'cleanup', 'acceptance', 'readback', 'fixture'})
OPERATIONS = frozenset({'parent_patch', 'parent_upsert', 'activity_patch', 'nested_activity_upsert',
    'activity_add', 'activity_remove', 'audience_maintenance', 'media_maintenance',
    'materials_maintenance', 'dff', 'translations', 'feedback', 'lifecycle', 'duplicate', 'concurrency'})
_SEAL = object()
MAX_AGE = timedelta(minutes=15)


def metadata_fingerprint(schema, describe, *, registration=None, overrides=None, ui_source=None):
    def clean(value):
        if isinstance(value, dict):
            return {k: clean(v) for k, v in value.items() if k not in ('@context',)}
        if isinstance(value, (list, tuple)):
            return [clean(v) for v in value]
        return value
    return fingerprint(clean({'business_object_id': str(getattr(schema, 'business_object_id', '')),
        'sections': {k: list(v.attribute_names) for k, v in schema.sections_by_discriminator.items()},
        'components': getattr(schema, 'components', {}), 'attributes': getattr(schema, 'attributes', {}),
        'describe': describe, 'registration': registration, 'overrides': overrides, 'ui_source': ui_source}))


def target(request, schema, describe, *, scope=None, **metadata):
    required = ('environment', 'host', 'principal', 'runbook_ref')
    if any(not isinstance(request.get(k), str) or not request[k].strip() for k in required):
        raise ValueError('EVT-QUALIFY: verified environment, host, principal and Run Book required')
    identity = str(getattr(schema, 'business_object_id', '') or '')
    if not identity:
        raise ValueError('EVT-QUALIFY: exact business-object identity required')
    return {**{k: request[k] for k in required}, 'business_object_id': identity,
            'metadata_fingerprint': metadata_fingerprint(schema, describe, **metadata),
            'schema_fingerprint': metadata_fingerprint(schema, describe),
            'scope_fingerprint': fingerprint(scope or {}), 'event_number': request.get('object_key'),
            'fixture_manifest': request.get('fixture_manifest')}


class Observation:
    def __init__(self, seal, operation, kind, context, checked_at, result):
        if seal is not _SEAL:
            raise TypeError('EVT-QUALIFY: observations must come from an owner callback')
        self._seal = seal
        self.operation, self.kind = operation, kind
        self._context, self.checked_at, self._result = deepcopy(context), checked_at, deepcopy(result)

    def __getstate__(self):
        raise TypeError('Qualification observations cannot be persisted or replayed')

    def valid(self, operation, context, now):
        return (self._seal is _SEAL and self.operation == operation and self._context == context
                and self.checked_at.tzinfo is not None
                and timedelta(0) <= now - self.checked_at <= MAX_AGE)

    def snapshot(self):
        return {'operation': self.operation, 'kind': self.kind,
                'checked_at': self.checked_at.isoformat(), **deepcopy(self._result)}


def observe(operation, kind, context, read_and_validate, *, now=None):
    """Internal adapter boundary, not a JSON/file-evidence import interface."""
    if (operation not in OPERATIONS and not operation.startswith('clear:')) or kind not in KINDS:
        raise ValueError('EVT-QUALIFY: unsupported operation or evidence kind')
    if not callable(read_and_validate):
        raise TypeError('EVT-QUALIFY: live owner read/validation callback required')
    result = read_and_validate()
    if (not isinstance(result, dict) or set(result) != {'outcome', 'evidence_ref', 'checks'}
            or result['outcome'] not in ('passed', 'failed', 'unsupported')
            or not isinstance(result['evidence_ref'], str) or not result['evidence_ref'].strip()
            or not isinstance(result['checks'], dict) or not result['checks']):
        raise ValueError('EVT-QUALIFY: attributable owner checks required; status flags are not evidence')
    if result['outcome'] == 'passed' and any(not v for v in result['checks'].values()):
        raise ValueError('EVT-QUALIFY: failed/unknown checks cannot attest success')
    if any(re.search('token|secret|password|authorization', str(k), re.I) for k in result['checks']):
        raise ValueError('EVT-QUALIFY: credential/payload contents do not belong in qualification checks')
    checked = now or datetime.now(timezone.utc)
    if checked.tzinfo is None:
        raise ValueError('EVT-QUALIFY: offset-aware observation time required')
    return Observation(_SEAL, operation, kind, context, checked, result)


def assess(operation, context, observations=(), *, now=None):
    now = now or datetime.now(timezone.utc)
    if operation not in OPERATIONS and not operation.startswith('clear:'):
        raise ValueError('EVT-QUALIFY: unknown operation')
    if (any(not isinstance(context.get(k), str) or not context[k].strip()
            for k in ('environment', 'host', 'principal', 'runbook_ref', 'business_object_id'))
            or any(not re.fullmatch('[0-9a-f]{64}', str(context.get(k, '')))
                   for k in ('metadata_fingerprint', 'scope_fingerprint'))):
        return {'operation': operation, 'status': 'Unverified', 'write_authorized': False,
                'missing': ['Fresh verified target, scope and metadata binding'], 'evidence': []}
    required = {'transport', 'keys', 'capture', 'adapter', 'eligibility', 'impact'}
    if operation.startswith('clear:'):
        required |= {'null', 'cleanup'}
    current, rejected = {}, []
    for item in observations:
        if isinstance(item, Observation) and item.operation != operation:
            continue
        if not isinstance(item, Observation) or not item.valid(operation, context, now):
            rejected.append('Non-owner, stale or differently bound evidence')
            continue
        if item.kind in current:
            return {'operation': operation, 'status': 'Unverified', 'write_authorized': False,
                    'missing': ['One unambiguous observation per owner kind'], 'evidence': []}
        current[item.kind] = item.snapshot()
    failed = [k for k, v in current.items() if v['outcome'] == 'failed']
    unsupported = [k for k, v in current.items() if v['outcome'] == 'unsupported']
    missing = sorted(required - {k for k, v in current.items() if v['outcome'] == 'passed'})
    if failed:
        status = 'Failed'
    elif unsupported:
        status = 'Requires owner change'
    elif missing or rejected:
        status = 'Unverified'
    elif all(current.get(k, {}).get('outcome') == 'passed' for k in ('acceptance', 'readback')):
        status = 'Qualified'
    else:
        status = 'Ready for acceptance'
        missing = [k for k in ('acceptance', 'readback') if k not in current]
    return {'operation': operation, 'status': status, 'write_authorized': False,
            'missing': missing, 'failed': failed, 'unsupported': unsupported,
            'rejected_evidence': rejected, 'binding': deepcopy(context),
            'evidence': list(current.values()),
            'next_action': ('Obtain exact fixture approval through Core; this report grants none'
                            if status == 'Ready for acceptance' else
                            'Resolve the listed owner contracts and collect fresh evidence')}


def require_execution(operation, context, observations, *, mode='normal', now=None):
    """A second gate for new adapters; never replaces Core's final checks."""
    observations = tuple(observations)
    report = assess(operation, context, observations, now=now)
    if mode == 'normal' and report['status'] == 'Qualified':
        return report
    if mode == 'acceptance' and report['status'] in ('Ready for acceptance', 'Qualified'):
        fixtures = [p for p in observations if isinstance(p, Observation) and p.kind == 'fixture'
                    and p.valid(operation, context, now or datetime.now(timezone.utc))]
        if (len(fixtures) == 1 and fixtures[0]._result['outcome'] == 'passed'
                and context.get('fixture_manifest')
                and str(context.get('event_number', '')).upper() != 'OLC579085'
                and fixtures[0]._result['checks'].get('event_number') == context.get('event_number')
                and fixtures[0]._result['checks'].get('manifest_sha256') == context['fixture_manifest']):
            return report
    raise ValueError('EVT-QUALIFY: ' + report['status'] + '; current acceptance/readback or exact fixture scope required')
