"""Template/type definition guards; no transport, persistence or import approval."""
from copy import deepcopy
from decimal import Decimal, InvalidOperation
import re


class DefinitionError(ValueError):
    """Invalid or unsupported definition input."""


SET_FIELDS = {'Operation', 'Name', 'BuName', 'Description'}
RULE_FIELDS = {'Operation', 'ExpRuleSetName', 'BuName', 'ExpTemplateName',
               'ExpTypeName', 'CurrencyCode', 'Amount', 'CumulativeAmount', 'Period'}
MUTABLE_RULE_FIELDS = ('CurrencyCode', 'Amount', 'CumulativeAmount')


def text(value, field, required=False, limit=None):
    if value in (None, ''):
        if required:
            raise DefinitionError(f'{field} is required.')
        return ''
    if (not isinstance(value, str) or not value.strip()
            or re.search(r'[\x00-\x1f]', value) or (limit and len(value) > limit)):
        raise DefinitionError(f'{field} must be literal text'+(f' of at most {limit} characters.' if limit else '.'))
    return value  # significant spaces are never silently normalized


def positive(value, field):
    if value in (None, ''):
        return ''
    if isinstance(value, bool) or not isinstance(value, (str, int, float, Decimal)):
        raise DefinitionError(f'{field} must be a positive finite number.')
    try:
        number = Decimal(str(value))
    except InvalidOperation as exc:
        raise DefinitionError(f'{field} must be a positive finite number.') from exc
    if not number.is_finite() or number <= 0:
        raise DefinitionError(f'{field} must be a positive finite number.')
    digits, exponent = len(number.as_tuple().digits), number.as_tuple().exponent
    if max(digits + max(exponent, 0), max(-exponent, 0) + 2) > 10_000:
        # Resource bound, not a claimed Fusion business range. A short source
        # exponent must not expand into gigabytes during literal serialization.
        raise DefinitionError(f'{field} exceeds the safe decimal text limit; review the source amount.')
    return format(number, 'f')


def set_key(row):
    return text(row.get('Name'), 'Name', True, 60), text(row.get('BuName'), 'Business Unit', True)


def rule_key(row):
    return (text(row.get('ExpRuleSetName'), 'Rule Set Name', True, 60),
            text(row.get('BuName'), 'Business Unit', True),
            text(row.get('ExpTemplateName'), 'Expense Template', True),
            text(row.get('ExpTypeName'), 'Expense Type'), text(row.get('Period'), 'Period', limit=30))


def _indexed(rows, key, label):
    result = {}
    for row in rows:
        identity = key(row)
        if identity in result:
            raise DefinitionError(f'Ambiguous or duplicate {label}; refresh and resolve exact matches.')
        result[identity] = deepcopy(row)
    return result


def reconcile(rule_sets, rules, baseline_sets, baseline_rules, references):
    """Apply explicit create/edit changes to a copied definition inventory.

    Reference provenance, current UI edit eligibility, native baseline freshness
    and eventual import qualification remain responsibilities of the workflow.
    Names/BU and template/type/period keys cannot be changed or cleared here.
    Omitted and blank mutable Edit fields preserve the exact saved values.
    """
    if not isinstance(rule_sets, list) or not isinstance(rules, list) or not (rule_sets or rules):
        raise DefinitionError('Supply rule-set or criteria Create/Edit rows.')
    if len(rule_sets) > 500 or len(rules) > 500:
        raise DefinitionError('Split more than 500 rows per table into reviewed batches.')
    sets = _indexed(baseline_sets, set_key, 'rule set')
    criteria = _indexed(baseline_rules, rule_key, 'template/type/period criterion')
    # The entity and import service resolve the rule-set alternate key by Name.
    names = {}
    for key in sets:
        if key[0] in names:
            raise DefinitionError('Rule-set Name matches more than one native parent.')
        names[key[0]] = key
    seen_sets, seen_rules, changed_sets, changed_rules = set(), set(), set(), set()

    def editable(key):
        observed = references['rule_sets'].get(key)
        if observed is None or observed.get('edit_allowed') is not True:
            raise DefinitionError('Rule is not verified editable in the current FSM UI; do not bypass View-only state.')

    for request in rule_sets:
        if not isinstance(request, dict) or set(request) - SET_FIELDS:
            raise DefinitionError('Unsupported rule-set fields; retain source-only data as evidence.')
        operation = request.get('Operation')
        if operation not in ('Create', 'Edit'):
            raise DefinitionError('Operation must be Create or Edit.')
        key = set_key(request)
        if key in seen_sets:
            raise DefinitionError('Conflicting changes identify the same rule set.')
        seen_sets.add(key)
        if key[1] not in references['business_units']:
            raise DefinitionError('Business Unit is not an exact active target choice.')
        description = text(request.get('Description'), 'Description', limit=240)
        if operation == 'Create':
            if key[0] in names or any(k[0] == key[0] for k in references['rule_sets']):
                raise DefinitionError('Create collides with an existing rule-set Name.')
            sets[key] = {'Name': key[0], 'BuName': key[1], 'Description': description}
            names[key[0]] = key
        else:
            if key not in sets:
                raise DefinitionError('Edit requires one exact existing Name and Business Unit; renaming or moving is unsupported.')
            editable(key)
            if description:
                sets[key]['Description'] = description
        changed_sets.add(key)

    for request in rules:
        if not isinstance(request, dict) or set(request) - RULE_FIELDS:
            raise DefinitionError('Unsupported criterion fields; retain source-only data as evidence.')
        operation = request.get('Operation')
        if operation not in ('Create', 'Edit'):
            raise DefinitionError('Operation must be Create or Edit.')
        supplied = dict(request)
        # Accept a unique UI period meaning or exact code; persist only its code.
        period = text(supplied.get('Period'), 'Period')
        if period:
            matches = {code for code, meaning in references['periods'].items() if period in (code, meaning)}
            if len(matches) != 1:
                raise DefinitionError('Period must match one exact current target option.')
            supplied['Period'] = next(iter(matches))
        key = rule_key(supplied)
        parent = key[:2]
        if parent[1] not in references['business_units']:
            raise DefinitionError('Business Unit is not an exact active target choice.')
        if key in seen_rules:
            raise DefinitionError('Conflicting changes identify the same template/type/period criterion.')
        seen_rules.add(key)
        if parent not in sets:
            raise DefinitionError('Criterion requires an exact existing or explicitly created rule set.')
        if parent in {set_key(r) for r in baseline_sets}:
            editable(parent)
        if operation == 'Create':
            if key in criteria:
                raise DefinitionError('Create collides with an existing template/type/period criterion.')
            row = dict(zip(('ExpRuleSetName', 'BuName', 'ExpTemplateName', 'ExpTypeName', 'Period'), key))
        else:
            if key not in criteria:
                raise DefinitionError('Edit requires an exact template/type/period key; key changes and deletion are unsupported.')
            row = dict(criteria[key])
        for field in MUTABLE_RULE_FIELDS:
            value = supplied.get(field)
            if operation == 'Create' or value not in (None, ''):
                row[field] = positive(value, field) if field in ('Amount', 'CumulativeAmount') else text(value, field, limit=15)
        if not row.get('Amount') or not row.get('CurrencyCode'):
            raise DefinitionError('Amount and Currency are required for this criterion.')
        positive(row['Amount'], 'Amount')
        cumulative = positive(row.get('CumulativeAmount'), 'Cumulative Amount')
        if bool(cumulative) != bool(key[-1]):
            raise DefinitionError('Cumulative Amount requires Period; Period is unavailable without Cumulative Amount.')
        template = references['templates'].get((parent[1], key[2]))
        if template is None:
            raise DefinitionError('Expense Template is not an exact current choice for the Business Unit.')
        if key[3] and key[3] not in template:
            raise DefinitionError('Expense Type is not an exact choice within the selected template.')
        if row['CurrencyCode'] not in references['currencies']:
            raise DefinitionError('Currency is not a verified enabled monetary target choice.')
        criteria[key] = row
        changed_rules.add(key)
    return {'rule_sets': list(sets.values()), 'rules': list(criteria.values()),
            'changed_set_keys': sorted(changed_sets), 'changed_rule_keys': sorted(changed_rules),
            'import_ready': False}
