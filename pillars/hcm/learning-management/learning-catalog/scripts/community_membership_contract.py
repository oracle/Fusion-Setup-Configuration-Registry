"""Business intent and role safety for individual Community memberships.

This module emits business decisions only, never REST fields or mutation artifacts.
The deployed adapter must independently establish keys, status mapping and access.
"""
from copy import deepcopy
import re
from community_parent_proposal import require, subtype

ACTIONS = {'add_member', 'add_manager', 'change_member_type', 'approve_request',
           'reject_request', 'remove_member', 'remove_manager'}
MEMBER_TYPES = {'required', 'voluntary'}


def text(value, label):
    require(isinstance(value, str) and bool(value) and value == value.strip()
            and all(ord(c) >= 32 and ord(c) != 127 for c in value), label+' must be nonblank text without surrounding whitespace or control characters.')
    return value


def identifier(value, label):
    require(isinstance(value, str) and re.fullmatch(r'[1-9][0-9]{0,17}', value),
            label+' must be a canonical positive ID of at most 18 digits.')
    return value


def validate_rows(rows, resolved=False):
    require(isinstance(rows, list) and 0 < len(rows) <= 100, 'Supply 1–100 member rows.')
    ids = set()
    for row in rows:
        identity_fields = {'person_id', 'parent_id'} if resolved else {'person'}
        allowed = {'row_id', 'operation', 'role_key', 'member_type'} | identity_fields
        require(isinstance(row, dict) and set(row) <= allowed, 'Unknown membership fields.')
        key = row.get('row_id')
        require(isinstance(key, str) and re.fullmatch(r'[A-Za-z0-9_-]{1,80}', key) and key not in ids, 'Unique stable row ID required.')
        ids.add(key)
        action = row.get('operation')
        require(isinstance(action, str) and action in ACTIONS, 'Unsupported individual membership action.')
        if resolved:
            identifier(row.get('person_id'), 'Resolved person ID')
            identifier(row.get('parent_id'), 'Resolved parent ID')
        else:
            person = row.get('person')
            require(isinstance(person, dict) and set(person) == {'kind', 'value'} and
                    isinstance(person.get('kind'), str) and person['kind'] in
                    ('person_id', 'person_number', 'full_name', 'email', 'username'), 'Select an exact person through the person owner.')
            text(person['value'], 'Person selector')
            # Reuse the owner's syntax rules; this does not perform person lookup.
            from community_create_resolver import module
            owner = module('community_membership_person_rules', 'pillars/hcm/learning-management/learning-audience/scripts/person_resolution.py')
            try:
                owner.normalize_reference(person)
            except ValueError as exc:
                require(False, str(exc))
        if action in ('add_member', 'change_member_type'):
            require(isinstance(row.get('member_type'), str) and row['member_type'] in MEMBER_TYPES, 'Choose required or voluntary membership explicitly.')
        else:
            require('member_type' not in row, 'Member type does not apply to this action.')
        if action not in ('add_member', 'add_manager'):
            text(row.get('role_key'), 'Existing role/request key')
        else:
            require('role_key' not in row, 'Add resolves existing roles before selecting a mutation.')


def normalize(value):
    require(isinstance(value, dict) and set(value) == {'task', 'parent', 'rows'}, 'Supply task, parent and rows.')
    require(isinstance(value['task'], str), 'Community task must be text.')
    subtype(value['task'])
    parent = value['parent']
    require(isinstance(parent, dict) and len(parent) == 1 and set(parent) <= {'id', 'number', 'title'}, 'Select one exact community.')
    for key, v in parent.items():
        text(v, 'Community selector')
        if key == 'id': identifier(v, 'Community ID')
    validate_rows(value['rows'])
    return deepcopy(value)



def assess_batch(rows, roles, *, complete, visibility, parent_id=None):
    """Consume canonical owner-resolved roles, not user supplied live-state claims.

Rows contain resolved person_id and parent_id. Roles contain key, parent_id,
person_id, role, status and source. Source is retained as evidence; the UI-style
withdrawal targets the exact active userAccess role regardless of source.
The adapter must bind all rows and roles to one exact parent and complete reads.
"""
    require(complete is True, 'Complete current role pagination is required.')
    identifier(parent_id, 'Selected parent ID')
    require(isinstance(visibility, str) and visibility in ('open', 'closed', 'secret'), 'Unknown canonical visibility.')
    validate_rows(rows, resolved=True)
    require(all(r['parent_id'] == parent_id for r in rows), 'Request rows belong to another parent.')
    require(isinstance(roles, list) and all(isinstance(r, dict) and
            all(isinstance(r.get(k), str) and r[k] for k in ('key', 'person_id', 'parent_id', 'role', 'status', 'source'))
            for r in roles), 'Incomplete resolved role state.')
    for role in roles:
        identifier(role['person_id'], 'Role person ID')
        identifier(role['parent_id'], 'Role parent ID')
        text(role['key'], 'Role key')
        require(role['parent_id'] == parent_id, 'Role snapshot belongs to another parent.')
        require(role['source'] in ('individual', 'externally_managed', 'unknown'), 'Unknown canonical role source.')
    require(len({r['key'] for r in roles}) == len(roles), 'Duplicate role keys.')
    require(all(r['role'] in ('manager', 'required', 'voluntary') and
                r['status'] in ('active', 'pending', 'withdrawn', 'rejected') for r in roles), 'Unknown role or status requires owner mapping.')
    managers = {r['key'] for r in roles if r['role'] == 'manager' and r['status'] == 'active'}
    results, mutations, removals = [], set(), set()
    for row in rows:
        action = row['operation']; person = row['person_id']
        require(isinstance(person, str) and person.isascii() and person.isdecimal(), 'Resolved numeric person ID required.')
        selected = [r for r in roles if r['person_id'] == person]
        if action in ('add_member', 'add_manager'):
            desired = 'manager' if action == 'add_manager' else row['member_type']
            relevant = [r for r in selected if (r['role'] == 'manager') == (desired == 'manager')]
            active = [r for r in relevant if r['status'] == 'active']
            require(len(active) <= 1, 'Multiple active roles require explicit source reconciliation.')
            if active:
                require(active[0]['role'] == desired, 'Use a member-type change for an existing different membership.')
                status = 'no_op'
            else:
                require(not relevant, 'Inactive or pending role needs a confirmed transition; do not create a duplicate.')
                status = 'candidate'
            identity = (person, 'manager' if desired == 'manager' else 'member')
        else:
            matches = [r for r in selected if r['key'] == row['role_key']]
            require(len(matches) == 1, 'Role key does not identify this person under this parent.')
            role = matches[0]; identity = (person, 'manager' if role['role'] == 'manager' else 'member')
            if action in ('approve_request', 'reject_request'):
                require(visibility == 'closed' and role['status'] == 'pending' and role['role'] != 'manager', 'Select a pending Closed-community membership request.')
                status = 'candidate'
            elif action == 'change_member_type':
                require(role['status'] == 'active' and role['role'] in MEMBER_TYPES, 'Only active member types may change.')
                status = 'no_op' if role['role'] == row['member_type'] else 'candidate'
                require(status == 'no_op' or role['source'] == 'individual', 'Source-driven type changes require the owner transition contract.')
            else:
                require(action in ('remove_member', 'remove_manager') and
                        (role['role'] == 'manager') == (action == 'remove_manager'), 'Removal must select the intended role.')
                require(role['status'] in ('active', 'withdrawn'), 'Unsupported withdrawal state.')
                status = 'no_op' if role['status'] == 'withdrawn' else 'candidate'
                if action == 'remove_manager' and status == 'candidate': removals.add(role['key'])
        require(identity not in mutations, 'Conflicting requests for the same person role; separate dependent stages.')
        mutations.add(identity)
        results.append({'row_id': row['row_id'], 'status': status, 'mutation_ready': False})
    if removals:
        require(bool(managers-removals), 'At least one currently verified active manager must remain; pending additions do not count.')
    return results
