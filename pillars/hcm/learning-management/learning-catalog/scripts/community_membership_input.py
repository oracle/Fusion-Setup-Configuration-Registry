"""Individual Community member intake. No lookup, payload or approval authority."""
from copy import deepcopy
from community_parent_proposal import require
from community_create_resolver import module

LIMIT = 20
KINDS = {'Full Name': 'full_name', 'Person Number': 'person_number',
         'Email': 'email', 'Username': 'username', 'Person ID': 'person_id'}


def reference(value):
    ref = {'kind': 'full_name', 'value': value} if isinstance(value, str) else deepcopy(value)
    require(isinstance(ref, dict) and set(ref) == {'kind', 'value'}
            and ref.get('kind') in KINDS.values(),
            'Select an individual by full name, person number, email, username or person ID; group selection is a separate workflow.')
    owner = module('community_member_person_rules',
                   'pillars/hcm/learning-management/learning-audience/scripts/person_resolution.py')
    return owner.normalize_reference(ref)


def people(values, limit=LIMIT):
    require(isinstance(values, list) and 0 < len(values) <= limit,
            f'Supply 1–{limit} individual people per load; partition larger requests.')
    return [reference(v) for v in values]


def role(value):
    require(isinstance(value, str) and value.strip().lower() in ('required', 'voluntary', 'manager'),
            'Choose Required, Voluntary or Manager.')
    return value.strip().lower()
