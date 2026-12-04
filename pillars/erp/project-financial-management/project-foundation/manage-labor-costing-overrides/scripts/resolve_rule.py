"""Resolve an optional direct-rate labor rule from its owning export, without override history."""
from datetime import date, datetime, timezone

from resolve_person_choice import PersonChoiceError, _envelope, _instant


def calendar(value):
    if not isinstance(value, str):
        raise ValueError('Rule dates must be calendar text.')
    normalized = value.replace('/', '-')
    result = date.fromisoformat(normalized)
    if result.isoformat() != normalized:
        raise ValueError('Rule dates must use YYYY-MM-DD or YYYY/MM/DD.')
    return result


def resolve_rule(rule_name, rule_evidence, *, environment, start, end='', now=None, not_before):
    """Resolve one exact rule; native import owns date eligibility and compatibility.

    This helper is for optional rule selection on direct-rate creates. It does
    not choose an override type, authorize extension, validate an update or
    need an existing override using the same rule.
    """
    if rule_name in (None, ''):
        return {'CompRuleSetName': '', 'status': 'omitted_on_create', 'execution_ready': False}
    if not isinstance(rule_name, str) or not rule_name.strip() or rule_name != rule_name.strip():
        raise ValueError('Use an exact nonblank rule name.')
    clock = _instant(now if now is not None else datetime.now(timezone.utc), 'now')
    _envelope(rule_evidence, environment, clock, not_before)
    if rule_evidence.get('task_code') != 'PJF_MANAGE_LABOR_COSTING_RULES' or rule_evidence.get('independent') is not True:
        raise PersonChoiceError('rule_evidence_incomplete', 'Require the independent owning labor-rule export.')
    rows = rule_evidence.get('rows')
    if not isinstance(rows, list) or any(not isinstance(row, dict) for row in rows):
        raise ValueError('Require complete rule parent rows.')
    matches = [row for row in rows if row.get('CompRuleSetName') == rule_name]
    if len(matches) != 1:
        raise ValueError('Require exactly one exact-name labor rule parent.')
    rule = matches[0]
    proposed_start = calendar(start)
    proposed_end = calendar(end) if end not in (None, '') else date.max
    if proposed_end < proposed_start:
        raise ValueError('Requested end must not precede its start.')
    # Exported rule dates are context, not a proven native preparation constraint.
    within_reference_dates = None
    try:
        first = calendar(rule.get('StartDateActive'))
        last = calendar(rule['EndDateActive']) if rule.get('EndDateActive') not in (None, '') else date.max
        if last >= first:
            within_reference_dates = first <= proposed_start <= proposed_end <= last
    except (TypeError, ValueError):
        pass
    return {'CompRuleSetName': rule_name, 'CostingMethod': rule.get('CostingMethod'),
            'status': 'owning_rule_resolved', 'execution_ready': False,
            'requested_interval_within_reference_dates': within_reference_dates,
            'rule_date_eligibility': 'deferred_to_fusion',
            'native_compatibility': 'deferred_to_fusion'}
