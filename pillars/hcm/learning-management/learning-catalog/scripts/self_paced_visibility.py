"""Catalog visibility business choices. No transport or execution authorization."""
from copy import deepcopy

OVERRIDES = {'Specialization': 'learningItemLearningPathOverridesVisibility',
             'Community': 'learningItemCommunityOverridesVisibility'}
INPUTS = {'catalog_visibility', 'visibility_overrides', 'audience_criteria',
          'audience_reference_kind', 'audience'}
SOURCE_TYPES = {'User Group': 'ORA_LEARNING_ORGANIZATION', 'Person': 'ORA_PERSON'}


def visibility(value):
    if not isinstance(value, str) or value.strip().casefold() not in ('open', 'public', 'private'):
        raise ValueError('SPL-VISIBILITY: choose Open or Private')
    return 'PRIVATE' if value.strip().casefold() == 'private' else 'PUBLIC'


def overrides(value):
    if isinstance(value, str):
        value = [] if value.strip().casefold() == 'none' else [v.strip() for v in value.split(';') if v.strip()]
    if not isinstance(value, list) or any(not isinstance(v, str) or v not in OVERRIDES for v in value) or len(set(value)) != len(value):
        raise ValueError('SPL-VISIBILITY: select Specialization, Community, both, or neither')
    return {field: 'Y' if label in value else 'N' for label, field in OVERRIDES.items()}


def audience(value, criteria=None, kind=None):
    """Workbook columns or structured conversation criteria; never internal IDs."""
    if isinstance(value, str):
        if not isinstance(criteria, str) or criteria not in SOURCE_TYPES:
            raise ValueError('SPL-AUDIENCE: choose User Group or Person for the audience')
        kind = kind or ('name' if criteria == 'User Group' else 'number')
        value = [{'type': criteria, 'reference': {'kind': kind, 'value': v.strip()}}
                 for v in value.split(';')]
    if not isinstance(value, list) or not value or len(value) > 100:
        raise ValueError('SPL-AUDIENCE: select between 1 and 100 audience references')
    seen = set()
    for row in value:
        if (not isinstance(row, dict) or set(row) != {'type', 'reference'}
                or not isinstance(row['type'], str) or row['type'] not in SOURCE_TYPES):
            raise ValueError('SPL-AUDIENCE: each selection needs User Group or Person and an exact reference')
        ref = row['reference']
        if (not isinstance(ref, dict) or set(ref) != {'kind', 'value'}
                or ref['kind'] not in (('name', 'number') if row['type'] == 'User Group' else ('name', 'number', 'email'))
                or not isinstance(ref['value'], str) or not ref['value'].strip()
                or ref['value'] != ref['value'].strip() or any(ord(c) < 32 or c == '|' for c in ref['value'])
                or criteria is not None and criteria != row['type']
                or kind is not None and kind != ref['kind']):
            raise ValueError('SPL-AUDIENCE: use an exact group name/number or person number/email/name')
        key = (row['type'], ref['kind'], ref['value'])
        if key in seen:
            raise ValueError('SPL-AUDIENCE: duplicate audience selection')
        seen.add(key)
    return deepcopy(value)


def choices(values, options):
    code = visibility(values.get('catalog_visibility', options['visibility']))
    flags = overrides(values['visibility_overrides']) if 'visibility_overrides' in values else {}
    for field in OVERRIDES.values():
        if field in values:
            value = values[field]
            if value not in ('Y', 'N') or field in flags and flags[field] != value:
                raise ValueError('SPL-VISIBILITY: conflicting override choices')
            flags[field] = value
    selected = audience(values['audience'], values.get('audience_criteria'), values.get('audience_reference_kind')) if 'audience' in values else []
    if not selected and any(k in values for k in ('audience_criteria', 'audience_reference_kind')):
        raise ValueError('SPL-AUDIENCE: supply the selected audience references')
    if selected and code != 'PRIVATE':
        raise ValueError('SPL-AUDIENCE: audience selection is available when catalog visibility is Private; retain the selections and correct visibility')
    return code, flags, selected


def validate(request):
    """Validate even raw callers; scope hints never disable audience checks."""
    inputs = request.get('inputs', {})
    code = inputs.get('learningItemVisibility')
    if (request.get('operation') == 'create' or code is not None) and code not in ('PUBLIC', 'PRIVATE'):
        raise ValueError('SPL-VISIBILITY: resolved Open or Private code required')
    selected = request.get('audience_intent')
    if selected is not None:
        if code != 'PRIVATE' or request.get('operation') != 'create':
            raise ValueError('SPL-AUDIENCE: only a new Private item may use this audience creation route')
        audience(selected)
    return selected or []
