"""Community title intake delegates SPL discovery to its qualified owner route."""
import community_parent_operations as O
import community_learning_target as targets


def self_paced_candidates(provider, title):
    import self_paced_search as search
    import self_paced_state as state
    request = {'task': 'manage-self-paced-learning', 'operation': 'read',
        'environment': provider.environment, 'host': provider.host,
        'runbook_ref': provider.runbook_ref, 'principal': '', 'selector': {'title': title},
        'inputs': {}, 'scope': {}, 'execution_route': 'direct_rest'}
    # Reuse an actually qualified, request-bound envelope; never manufacture
    # successful search controls or treat a false-empty public title q as absence.
    evidence = getattr(provider, 'evidence', {}).get('self_paced_title_search')
    bound, envelope = O.foundations.collect(request, provider.project, evidence)
    reads = O.foundations.FoundationReads(provider.project, 'manage-self-paced-learning')
    result = search.collect(bound, envelope, reads, title,
        envelope.get('foundations', {}).get('title_search_qualification'))
    O.require(result['complete'],
        'Self-paced Learning title discovery is unavailable or unqualified; supply its exact number or ID. '
        'Cross-owner title matching is incomplete; item absence is unverified.', 'catalog mismatch')
    rows = []
    for candidate in result['candidates']:
        item = state.resolve(reads, candidate['learningItemNumber'], candidate['learningItemId'], title=title)
        targets.validate_owner('manage-self-paced-learning', item)
        O.require(item['learningItemType'] == candidate['learningItemSubType'],
                  'Indexed Self-paced Learning format differs from the owner; use its exact number.', 'catalog mismatch')
        rows.append(item)
    return rows
