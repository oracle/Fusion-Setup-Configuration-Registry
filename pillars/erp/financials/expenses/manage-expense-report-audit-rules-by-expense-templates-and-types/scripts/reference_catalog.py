"""Validate current-request workflow evidence; makes no live calls."""
from datetime import datetime, timezone
import hashlib
from definition_semantics import DefinitionError, text


class ReferenceEvidenceError(ValueError):
    """Unavailable/unverified reference evidence, not an invalid business value."""


def catalog(evidence, raw_ui, *, environment, request_id, request_started_at,
            baseline_sha256=None, now=None):
    now = datetime.now(timezone.utc) if now is None else now
    if not isinstance(evidence, dict):
        raise ReferenceEvidenceError('Supply current-request target reference evidence.')
    if evidence.get('status') != 'verified':
        raise ReferenceEvidenceError('Reference verification failed or is unavailable; retain its auth, transport or Fusion diagnostic. No business value is declared invalid.')
    try:
        captured = datetime.fromisoformat(evidence['captured_at'].replace('Z', '+00:00'))
        started = datetime.fromisoformat(request_started_at.replace('Z', '+00:00'))
        valid_time = (captured.utcoffset() is not None and started.utcoffset() is not None
                      and started <= captured <= now and (now-captured).total_seconds() <= 3600)
    except (ValueError, TypeError, KeyError):
        valid_time = False
    if (evidence.get('schema_version') != '1.0' or evidence.get('environment') != environment
            or not environment or evidence.get('request_id') != request_id or not request_id
            or evidence.get('complete') is not True or not valid_time
            or not isinstance(raw_ui, bytes) or not 0 < len(raw_ui) <= 20_000_000
            or evidence.get('ui_sha256') != hashlib.sha256(raw_ui).hexdigest()
            or (baseline_sha256 is not None and evidence.get('baseline_sha256') != baseline_sha256)):
        raise ReferenceEvidenceError('Refresh complete same-target, current-request UI/reference evidence and its exact baseline binding.')
    result = {'business_units': {}, 'templates': {}, 'currencies': {}, 'periods': {}, 'rule_sets': {}}
    try:
        for field in result:
            if not isinstance(evidence.get(field), list):
                raise ValueError('Missing reference collection')
        seen_units, seen_currencies = set(), set()
        for row in evidence['business_units']:
            name = text(row['name'], 'Business Unit', True)
            if name in seen_units or type(row.get('active')) is not bool:
                raise ValueError('Duplicate or unverified Business Unit')
            seen_units.add(name)
            if row['active']:
                result['business_units'][name] = row
        for row in evidence['templates']:
            key = (text(row['business_unit'], 'Business Unit', True), text(row['name'], 'Expense Template', True))
            types = row['types']
            if (key in result['templates'] or not isinstance(types, list)
                    or len(set(types)) != len(types) or any(not text(t, 'Expense Type', True) for t in types)):
                raise ValueError('Ambiguous dependent choices')
            result['templates'][key] = types
        for row in evidence['currencies']:
            code = text(row['code'], 'Currency', True, 15)
            if code in seen_currencies or any(type(row.get(f)) is not bool for f in ('enabled', 'currency')):
                raise ValueError('Duplicate or unverified currency flags')
            seen_currencies.add(code)
            if row['enabled'] and row['currency']:
                result['currencies'][code] = text(row['name'], 'Currency Name', True)
        for row in evidence['periods']:
            code, meaning = text(row['code'], 'Period Code', True, 30), text(row['meaning'], 'Period', True)
            if code in result['periods'] or meaning in result['periods'].values():
                raise ValueError('Ambiguous periods')
            result['periods'][code] = meaning
        for row in evidence['rule_sets']:
            key = (text(row['name'], 'Name', True, 60), text(row['business_unit'], 'Business Unit', True))
            if key in result['rule_sets'] or type(row.get('edit_allowed')) is not bool:
                raise ValueError('Ambiguous or unverified edit status')
            result['rule_sets'][key] = row
        if not result['business_units'] or not result['currencies'] or not result['periods']:
            raise ValueError('Missing required target choices')
    except (DefinitionError, KeyError, TypeError, ValueError) as exc:
        raise ReferenceEvidenceError('Reference collections are incomplete, ambiguous or structurally invalid.') from exc
    return result
