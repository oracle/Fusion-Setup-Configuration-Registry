"""Business input and evidence-path validation for Manage Audit Types."""
import datetime as dt
import re
from pathlib import Path

LOOKUP = 'ORA_GMS_AWARD_AUDIT_TYPE'
LOOKUP_TYPE_TEXT_LIMITS = {'Meaning': 80, 'Description': 240}
FIELDS = ('Meaning', 'Description', 'EnabledFlag', 'StartDateActive', 'EndDateActive', 'DisplaySequence', 'Tag')
REQUEST_FIELDS = {'operation', 'records'}


class ContractError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise ContractError(message)


def date(value):
    require(isinstance(value, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', value), 'Date must be YYYY-MM-DD')
    dt.date.fromisoformat(value)
    return value


def validate_text(field, value, limit):
    require(isinstance(value, str) and bool(value.strip()) and len(value) <= limit,
            f'{field} must be nonblank text of at most {limit} characters')


def validate_code(code):
    require(isinstance(code, str) and bool(code.strip()) and len(code) <= 30,
            'LookupCode must be nonblank text of at most 30 characters')
    require(not any(ord(char) < 32 or ord(char) == 127 for char in code),
            'Control characters are unsupported in LookupCode')


def validate_code_fields(values, *, require_meaning=False):
    for field, limit in dict(LOOKUP_TYPE_TEXT_LIMITS, Tag=150).items():
        if field in values or (field == 'Meaning' and require_meaning):
            validate_text(field, values.get(field), limit)
    for value in values.values():
        require(not isinstance(value, str) or not any(ord(char) < 32 or ord(char) == 127 for char in value),
                'Control characters are unsupported')
    if 'EnabledFlag' in values:
        require(values['EnabledFlag'] in ('Y', 'N'), 'EnabledFlag must be Y or N')
    for field in ('StartDateActive', 'EndDateActive'):
        if field in values:
            date(values[field])
    if 'StartDateActive' in values and 'EndDateActive' in values:
        require(values['EndDateActive'] >= values['StartDateActive'], 'EndDateActive precedes StartDateActive')
    if 'DisplaySequence' in values:
        sequence = values['DisplaySequence']
        require(type(sequence) is int and 0 <= sequence <= 999999999999999999,
                'Please provide a nonnegative whole number for DisplaySequence, for example 10 or 20 '
                '(at most 18 digits).')


def normalize(request, *, default_enabled=True, existing_codes=()):
    require(isinstance(request, dict) and set(request) <= REQUEST_FIELDS, 'Unsupported request properties')
    require(request.get('operation') in ('create', 'validate'), 'Only create or validate is supported')
    records = request.get('records')
    require(isinstance(records, list) and bool(records), 'A nonempty records list is required')
    result, codes, meanings = [], set(), set()
    for row in records:
        require(isinstance(row, dict) and set(row) <= {'LookupCode', *FIELDS}, 'Unsupported record properties')
        code = row.get('LookupCode')
        validate_code(code)
        if any(c.isspace() for c in code) and code not in existing_codes:
            suggestion = '_'.join(code.split())
            raise ContractError(f'New LookupCode {code!r} contains whitespace. '
                                f'Confirm an underscore-separated replacement such as {suggestion!r}.')
        require(code not in codes, 'Duplicate request LookupCode: ' + code)
        codes.add(code)
        validate_code_fields(row, require_meaning=True)
        require(row['Meaning'] not in meanings, 'Duplicate request Meaning')
        meanings.add(row['Meaning'])
        normalized = dict(row)
        if default_enabled:
            normalized.setdefault('EnabledFlag', 'Y')
        result.append(normalized)
    return result


def observed_value(field, value):
    if field in ('StartDateActive', 'EndDateActive') and value:
        text = str(value).replace('/', '-')
        return text[:10]
    if field == 'DisplaySequence' and value not in (None, ''):
        require(re.fullmatch(r'-?\d+', str(value)), 'Invalid observed DisplaySequence')
        return int(value)
    return value


def project_path(value, project, areas):
    root = Path(__file__).resolve().parents[6]
    require(project not in ('_template', '.', '..') and re.fullmatch(r'[a-z0-9][a-z0-9_-]*', project), 'Unsafe project ID')
    base = root / 'project' / project
    path = Path(value).absolute()
    require(not any(p.is_symlink() for p in (path, *path.parents)), 'Symlink paths are unsupported')
    path = path.resolve()
    require(any(path.is_relative_to(base / area) for area in areas) if hasattr(path, 'is_relative_to') else any(base / area in path.parents for area in areas), 'Path must be in the selected project area')
    return path
