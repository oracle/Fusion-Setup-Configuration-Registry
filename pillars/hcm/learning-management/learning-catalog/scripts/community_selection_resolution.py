"""Read-only native Community list and hierarchy-anchor qualification.

Use existing Audience paging/person owners. The Community backend supplies the
versioned hcmLists resource; no runtime path is guessed and no list is authored.
Returned identity evidence does not authorize a criterion or ESS submission.
"""
from pathlib import Path

import community_group_membership_live as G
import community_selection_contract as C

require, fingerprint = C.require, C.fingerprint
ROOT = '/hcmRestApi/resources/' + G.M.O.R.VERSION + '/hcmLists'
SCOPES = {
    'Worker assignment filtered list': ('ORA_HCM_LIST', 'LEARNING', 'WORKER_ASSIGNMENT_EXTRACT'),
    'Learning assignment filtered list': ('ORA_LEARNING_RECORD_LIST', 'LEARNING_AUDIENCE', 'LEARNING_RECORDS'),
}


class Reads(G.M.O.LiveProvider):
    read_roots = G.M.O.LiveProvider.read_roots + (ROOT,)


def filtered_list(reads, intent):
    intent, defaults = C.normalize(intent)
    require(intent['method'] in SCOPES, 'Use the existing-list qualification route for an exact list method.')
    owner = G.M.O.R.module('community_existing_list_owner',
        'pillars/hcm/learning-management/learning-audience/scripts/filtered_list_lookup.py')
    source, subscriber, object_name = SCOPES[intent['method']]
    rows = owner.collect(lambda query, timeout: reads.get(ROOT, query), source)
    ref = intent['reference']
    field = 'Name' if ref['kind'] == 'name' else 'ListId'
    matches = [r for r in rows if r.get(field) == ref['value']
               and r.get('Subscriber') == subscriber and r.get('ObjectName') == object_name]
    require(len(matches) == 1, 'The existing list must resolve exactly once in its subscriber/object scope.')
    row = matches[0]
    require(row.get('Active') == 'Y' and C.positive_id(row.get('ListId')),
            'The selected list is inactive or has an invalid ListId.')
    C.text(row.get('Name'))
    result = {'status': 'identity_resolved', 'method': intent['method'], 'intent': intent,
        'defaults': defaults, 'selection_id': row['ListId'],
        'selected': {k: row.get(k) for k in ('ListId', 'Name', 'Active', 'ListScope', 'Subscriber', 'ObjectName')},
        'source': ROOT, 'complete': True, 'population_verified': False, 'write_eligible': False}
    return {**result, 'snapshot_fingerprint': fingerprint(result)}


def hierarchy_anchor(reads, intent, *, lookup=None):
    intent, defaults = C.normalize(intent)
    require(intent['method'] in C.HIERARCHY_METHODS, 'Select Hierarchy manager or Directs.')
    context = {'origin': reads.host, 'environment': reads.environment}
    if lookup is None:
        owner = G.M.O.R.module('community_hierarchy_anchor_owner',
            'pillars/hcm/learning-management/learning-audience/scripts/person_lookup.py')
        client = owner.SharedPersonReads(reads.properties, reads.host, reads.environment)
        lookup = lambda reference, target: owner.lookup(client.get, reference, target)
    resolved = lookup(intent['reference'], context)
    person = resolved.get('person', {})
    require(resolved.get('status') == 'resolved' and C.positive_id(person.get('PersonId')),
            'Resolve the hierarchy anchor to one accessible person.')
    # The shared lookup verifies the exact submitted selector. Its roster is not
    # the hierarchy population; never report selecting the anchor as expansion.
    result = {'status': 'identity_resolved', 'method': intent['method'], 'intent': intent,
        'defaults': defaults, 'selection_id': person['PersonId'], 'person': person,
        'source': 'learning-audience.person_lookup', 'complete': True,
        'population_verified': False, 'manager_role_requested': False, 'write_eligible': False}
    return {**result, 'snapshot_fingerprint': fingerprint(result)}


def inspect(project, task, intent, factory=Reads):
    """Declared readiness read only; native criteria still need qualification."""
    intent, _ = C.normalize(intent)
    require(intent['method'] in (*SCOPES, *C.HIERARCHY_METHODS),
            'CSV and report qualification require their separate document/catalog readers.')
    reads = factory(Path(project).resolve(), task=task)
    binding = G.M.W.binding(Path(project).resolve(), reads)
    result = (filtered_list(reads, intent) if intent['method'] in SCOPES
              else hierarchy_anchor(reads, intent))
    require(G.M.W.binding(Path(project).resolve(), reads) == binding,
            'Selection target or Run Book changed during readiness checks.')
    return {**result, 'task': task, 'binding': binding, 'environment': reads.environment}
