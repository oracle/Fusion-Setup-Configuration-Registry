"""Read-only orchestration over an owner-supplied canonical provider.

No endpoints, credentials, persistence or mutation authority. The live owner must
supply authorized, normalized responses after deployed mapping verification.
"""
from copy import deepcopy
import community_membership_contract as C
from community_parent_proposal import require, subtype


def pages(fetch, *, max_pages=1000):
    """Consume canonical {items, next} pages; cursors are opaque owner values."""
    require(type(max_pages) is int and max_pages > 0, 'Invalid page bound.')
    cursor, seen, keys, result = None, set(), set(), []
    for _ in range(max_pages):
        page = fetch(cursor)
        require(isinstance(page, dict) and set(page) == {'items', 'next'} and
                isinstance(page['items'], list), 'Malformed owner page.')
        for item in page['items']:
            require(isinstance(item, dict), 'Malformed owner record.')
            key = C.text(item.get('key'), 'Owner record key')
            require(key not in keys, 'Duplicate records or repeated pages.')
            keys.add(key); result.append(deepcopy(item))
        next_cursor = page['next']
        if next_cursor is None:
            return result
        C.text(next_cursor, 'Continuation cursor')
        require(page['items'] and next_cursor not in seen, 'Stalled or repeated pagination.')
        seen.add(next_cursor); cursor = next_cursor
    require(False, 'Pagination bound exceeded; snapshot is incomplete.')


def snapshot(provider, parent, *, include_criteria=True):
    """Read a complete role set and, when needed, the independent criterion set."""
    parent_id = C.identifier(parent.get('id'), 'Parent ID')
    current_parent = provider.parents({'id': parent_id}, parent['subtype'])
    require(isinstance(current_parent, list) and len(current_parent) == 1 and
            isinstance(current_parent[0], dict) and all(current_parent[0].get(k) == parent.get(k)
            for k in ('id', 'subtype', 'visibility')), 'Parent identity or visibility changed.')
    roles = pages(lambda cursor: provider.roles(parent_id, cursor))
    criteria = pages(lambda cursor: provider.criteria(parent_id, cursor)) if include_criteria else []
    for role in roles:
        require(role.get('parent_id') == parent_id, 'Role belongs to another parent.')
        C.identifier(role.get('person_id'), 'Role person ID')
        require(role.get('role') in ('manager', 'required', 'voluntary') and
                role.get('status') in ('active', 'pending', 'withdrawn', 'rejected') and
                role.get('source') in ('individual', 'externally_managed', 'unknown'), 'Unmapped role state.')
    for criterion in criteria:
        C.identifier(criterion['key'], 'Criterion ID')
        C.identifier(criterion.get('person_id'), 'Criterion person ID')
        require(criterion.get('parent_id') == parent_id, 'Criterion belongs to another parent.')
        require(criterion.get('resource') == 'membershipCriteria' and
                criterion.get('ancestry') == ['learningCommunities', 'membershipCriteria'] and
                criterion.get('source') in ('individual', 'externally_managed', 'unknown') and
                criterion.get('status') in ('active', 'inactive'), 'Unmapped criterion ancestry or state.')
        # Explicit linkage must be established by the provider, never inferred from PersonId alone.
        require(isinstance(criterion.get('role_keys'), list) and criterion['role_keys'] and
                all(isinstance(k, str) and k in {r['key'] for r in roles if r['person_id'] == criterion['person_id']}
                    for k in criterion['role_keys']) and
                len(set(criterion['role_keys'])) == len(criterion['role_keys']), 'Unresolved criterion role ownership.')
    for criterion in criteria:
        if len(criterion['role_keys']) != 1:
            criterion['source'] = 'externally_managed'
    for role in roles:
        role['criteria_complete'] = True
        role['criteria'] = [deepcopy(c) for c in criteria if role['key'] in c['role_keys'] and c['status'] == 'active']
    return {'parent': deepcopy(parent), 'roles': roles, 'criteria': criteria, 'complete': True}


def resolve(request, provider):
    """Provider parent/person methods return complete exact-match candidate lists.

The provider is an internal dependency, never selected by a user request. No
live adapter is supplied until metadata and permission contracts are established.
"""
    request = C.normalize(request)
    parents = provider.parents(deepcopy(request['parent']), subtype(request['task']))
    require(isinstance(parents, list) and len(parents) == 1 and isinstance(parents[0], dict),
            'Select one unambiguous community.')
    parent = deepcopy(parents[0])
    C.identifier(parent.get('id'), 'Parent ID')
    require(parent.get('subtype') == subtype(request['task']) and
            parent.get('visibility') in ('open', 'closed', 'secret'), 'Wrong parent subtype or visibility.')
    for field, value in request['parent'].items():
        require(parent.get(field) == value, 'Resolved parent does not match selector.')
    rows = []
    for row in request['rows']:
        people = provider.people(deepcopy(row['person']))
        require(isinstance(people, list) and len(people) == 1 and isinstance(people[0], dict),
                'Select one unambiguous eligible person.')
        person = people[0]
        C.identifier(person.get('id'), 'Person ID')
        require(person.get('eligible') is True, 'Person eligibility is unconfirmed.')
        if row['person']['kind'] == 'person_id':
            require(person['id'] == row['person']['value'], 'Resolved person ID differs from selector.')
        resolved = {k: deepcopy(v) for k, v in row.items() if k != 'person'}
        resolved.update(parent_id=parent['id'], person_id=person['id']); rows.append(resolved)
    include_criteria = any(r['operation'] in ('add_member', 'change_member_type') for r in request['rows'])
    before = snapshot(provider, parent, include_criteria=include_criteria)
    assessments = C.assess_batch(rows, before['roles'], complete=True,
                                visibility=parent['visibility'], parent_id=parent['id'])
    return {'task': request['task'], 'rows': rows, 'baseline': before,
            'assessments': assessments, 'mutation_ready': False}
