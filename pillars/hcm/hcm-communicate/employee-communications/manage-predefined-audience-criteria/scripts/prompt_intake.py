"""Validate agent-interpreted prompt data; never infer business meaning here."""
from datetime import date

FIXED = {
    'profile_type': ('PRTP', {'prtp', 'participant'}),
    'profile_usage': ('ORA_EMP_COMMUNICATION', {'ora emp communication', 'employee communications'}),
    'assignment_to_use': ('APS', {'aps', 'specific assignment'}),
}
HEADER = ('Name', 'Description', 'Status', 'Profile Type', 'Profile Usage',
          'Assignment to Use', 'Eligibility - Criteria', 'Sequence', 'Name', 'Exclude')


def text(value, field, *, required=True, limit=None):
    if not isinstance(value, str) or (required and not value.strip()):
        raise ValueError(f'{field} must be a nonblank text value.' if required else f'{field} must be text.')
    value = value.strip()
    if limit and len(value) > limit:
        raise ValueError(f'{field} exceeds {limit} characters.')
    return value


def normalize(spec, xml, *, effective_date=None):
    if not isinstance(spec, dict):
        raise ValueError('Prompt intake must be a JSON object.')
    allowed = {'name', 'description', 'status', 'effective_date', 'criteria', *FIXED}
    if set(spec) - allowed:
        raise ValueError('Unsupported prompt fields; use natural-name criteria only.')
    for field, (code, labels) in FIXED.items():
        if field in spec and xml._normalized(text(spec[field], field)) not in labels:
            raise ValueError(f'Communicate requires {field}={code}; do not substitute a different scope.')
    name = text(spec.get('name'), 'name', limit=240)
    description = text(spec.get('description', ''), 'description', required=False, limit=2000)
    status = xml._mapped_profile_value('status', text(spec.get('status', 'Active'), 'status'))
    supplied_date = spec.get('effective_date')
    if supplied_date is not None:
        supplied_date = date.fromisoformat(text(supplied_date, 'effective_date')).isoformat()
    if effective_date is not None:
        effective_date = date.fromisoformat(effective_date).isoformat()
    if supplied_date and effective_date and supplied_date != effective_date:
        raise ValueError('Prompt and command effective dates conflict.')
    effective = supplied_date or effective_date or date.today().isoformat()
    criteria = spec.get('criteria')
    if not isinstance(criteria, list) or not criteria:
        raise ValueError('Prompt intake requires at least one explicit criterion.')
    criterion_key = getattr(xml, '_criterion_key', xml._normalized)
    rows = [HEADER]
    seen = set()
    for index, criterion in enumerate(criteria):
        if not isinstance(criterion, dict) or set(criterion) - {'kind', 'value', 'sequence', 'exclude'}:
            raise ValueError('Each criterion accepts only kind, value, sequence and exclude.')
        kind = text(criterion.get('kind'), 'criterion kind')
        if criterion_key(kind) not in xml.CRITERION_SPECS:
            raise ValueError(f'Unsupported criterion: {kind}')
        value = text(criterion.get('value'), 'criterion value')
        sequence = criterion.get('sequence', (index + 1) * 10)
        if type(sequence) is not int or sequence < 1:
            raise ValueError('Criterion sequence must be a positive integer.')
        exclude = criterion.get('exclude', False)
        if type(exclude) is bool:
            exclude = 'Y' if exclude else 'N'
        elif isinstance(exclude, str) and exclude.upper() in {'Y', 'N'}:
            exclude = exclude.upper()
        else:
            raise ValueError('Criterion exclude must be boolean or Y/N.')
        key = (criterion_key(kind), value.casefold(), exclude)
        if key in seen:
            raise ValueError('Duplicate prompt criterion; clarify the intended rule.')
        seen.add(key)
        prefix = (name, description, status, 'PRTP', 'ORA_EMP_COMMUNICATION', 'APS') if index == 0 else ('',) * 6
        rows.append((*prefix, kind, str(sequence), value, exclude))
    return rows, effective
