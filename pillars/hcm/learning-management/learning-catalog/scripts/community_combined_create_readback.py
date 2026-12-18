"""Candidate reconciliation; title discovery never proves load provenance."""
import community_parent_operations as O
import community_parent_proposal as P


def candidates(parent, provider):
    title = parent['intended_fields']['learningItemTitle']
    subtype = P.subtype(provider.task)
    query = 'learningItemSubType=' + O.quote(subtype) + ' AND learningItemTitle=' + O.quote(title)
    context = O.administrative_context(parent['intended_fields'])
    if context:
        query += ' AND ' + context['context_field'] + '=' + O.quote(context['security_context'])
    rows = provider.pages(O.R.ROOT, {'q': query})
    P.require(isinstance(rows, list), 'Incomplete candidate collection.', 'catalog mismatch')
    found = []
    for row in rows:
        P.require(isinstance(row, dict) and row.get('learningItemSubType') == subtype
                  and row.get('learningItemTitle') == title and row.get('learningItemId') is not None
                  and row.get('learningItemNumber'), 'Candidate identity or exact selector mismatch.', 'catalog mismatch')
        found.append({'id': str(row['learningItemId']), 'number': str(row['learningItemNumber'])})
    P.require(len({r['id'] for r in found}) == len(found)
              and len({r['number'] for r in found}) == len(found),
              'Duplicate paginated candidate identity.', 'catalog mismatch')
    return sorted(found, key=lambda r: r['id'])


def reconcile(proposal, provider):
    baseline = proposal.get('readback_baseline')
    P.require(isinstance(baseline, list), 'Missing approved readback baseline.', 'catalog mismatch')
    before = {r['id'] for r in baseline}
    new = [r for r in candidates(proposal['parent'], provider) if r['id'] not in before]
    if len(new) != 1:
        return None, {'status': 'reconciliation_required', 'identity_resolution': 'ambiguous' if new else 'unresolved',
                      'candidate_count': len(new), 'creation_correlation': 'unverified',
                      'load_outcome': 'not_assessed_here', 'automatic_retry': False, 'external_mutations': False}
    identity = new[0]
    parent = O.find(provider, {'id': identity['id']}, **O.administrative_context(proposal['parent']['intended_fields']))
    P.require(str(parent.get('learningItemNumber')) == identity['number'], 'Candidate identity changed.', 'catalog mismatch')
    return parent, {'identity_resolution': 'resolved', 'identity_source': 'unique_new_candidate_and_business_state',
                    'creation_correlation': 'unverified', 'load_outcome': 'not_assessed_here', 'automatic_retry': False}
