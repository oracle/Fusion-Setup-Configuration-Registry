"""Private typed CAP contributor intent. Planning only; never resolves or writes.

Keep the returned plan in memory/private storage. Only summarize(plan) is suitable
for project records. Native criteria are never expanded into individual people.
"""
from __future__ import annotations
from copy import deepcopy

# Selector labels describe user intent, not proven Fusion lookup capabilities.
SELECTORS = {
    'individual': {'person_id', 'person_number', 'full_name', 'partial_name', 'work_email'},
    'person_number_file': {'private_file'},
    'work_email_file': {'private_file'},
    'worker_assignment_filter': {'name', 'number', 'id'},
    'learning_assignment_filter': {'name', 'number', 'id'},
    'analysis_report': {'name', 'path', 'id'},
    'manager_hierarchy': {'person_id', 'person_number', 'full_name'},
    'user_group': {'name', 'number', 'id'},
    'directs': {'person_id', 'person_number', 'full_name'},
}
INDIVIDUAL_SELECTORS = {'person_id', 'person_number', 'full_name', 'partial_name'}


def _text(value, label, limit=2000):
    if (not isinstance(value, str) or not value or value != value.strip()
            or len(value) > limit or any(ord(c) < 32 for c in value)):
        raise ValueError('Invalid ' + label)
    return value


def plan(request):
    """Classify reviewed structured input without guessing types from prose.

    No environment or privileges are accepted here: existing route preflight owns
    them. Source records preserve provenance privately and cannot confer authority.
    """
    if not isinstance(request, dict) or set(request) != {'version', 'criteria'} or request['version'] != '1':
        raise ValueError('Expected typed contributor intent version 1')
    rows = request['criteria']
    if not isinstance(rows, list) or not 1 <= len(rows) <= 50:
        raise ValueError('Expected 1..50 explicitly mapped criteria')
    output, refs = [], set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != {'row_ref', 'cap_number', 'type', 'selector', 'source'}:
            raise ValueError('Every criterion needs a row reference, CAP number, type, selector and source')
        ref = _text(row['row_ref'], 'row reference', 128)
        if ref in refs:
            raise ValueError('Duplicate row reference')
        refs.add(ref)
        _text(row['cap_number'], 'CAP number')
        kind = row['type']
        if not isinstance(kind, str) or kind not in SELECTORS:
            raise ValueError('Unknown criterion type; preserve the request for clarification')
        selector = row['selector']
        if (not isinstance(selector, dict) or set(selector) != {'kind', 'value'}
                or not isinstance(selector['kind'], str) or selector['kind'] not in SELECTORS[kind]):
            raise ValueError('Selector is not applicable to the requested criterion type')
        _text(selector['value'], 'selector value')
        source = row['source']
        if (not isinstance(source, dict) or set(source) != {'kind', 'reference'}
                or source['kind'] not in ('conversation', 'file')):
            raise ValueError('Explicit input provenance required')
        _text(source['reference'], 'source reference')
        item = deepcopy(row)
        if kind == 'individual' and selector['kind'] in INDIVIDUAL_SELECTORS:
            item.update(status='requires_existing_person_preflight', route='cap_direct_person',
                        next_action='Resolve through the existing individual-person workflow; exact approval remains required.')
        elif kind == 'individual':
            item.update(status='workflow_gap', route=None,
                        next_action='Qualify an exact work-email resolver; syntax acceptance is not person resolution.')
        elif kind in ('person_number_file', 'work_email_file'):
            item.update(status='workflow_gap', route=None,
                        next_action='Use native-file qualification with reviewed canonical people; arbitrary-file identity mapping remains unqualified. Do not convert to individual rows without a separate explicit request.')
        elif kind == 'user_group':
            item.update(status='workflow_gap', route=None,
                        next_action='CAP User group selection has been observed in the deployed UI. Qualify the CAP-specific group identity mapping, declared write route and contributor readback before execution. Preserve the complete request; changing the group name or reauthenticating does not supply this missing route.')
        else:
            item.update(status='workflow_gap', route=None,
                        next_action='Establish a current CAP-specific product contract, resolver and declared execution route before preparing this criterion.')
        item['write_eligible'] = False
        output.append(item)
    return {'version': '1', 'status': 'workflow_gap' if any(r['status'] == 'workflow_gap' for r in output) else 'requires_person_preflight',
            'criteria': output, 'write_eligible': False}


def summarize(result):
    """Revalidate original input; never copy arbitrary result fields to artifacts."""
    checked = plan({'version': result['version'], 'criteria': [
        {key: row[key] for key in ('row_ref', 'cap_number', 'type', 'selector', 'source')}
        for row in result['criteria']]})
    counts = {}
    for row in checked['criteria']:
        key = row['type']
        counts[key] = counts.get(key, 0) + 1
    return {'version': '1', 'status': checked['status'], 'submitted': len(checked['criteria']),
            'requires_person_preflight': sum(r['route'] is not None for r in checked['criteria']),
            'workflow_gaps': sum(r['route'] is None for r in checked['criteria']),
            'types': counts, 'write_eligible': False}
