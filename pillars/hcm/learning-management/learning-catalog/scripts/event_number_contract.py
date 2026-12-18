"""Exact custom Event number existence checks through the declared owner GET."""
from copy import deepcopy
from catalog_access import validate_envelope
from community_create_resolver import VERSION

SOURCE = 'event_number_contract.collect'


def collect(request, envelope, reads):
    number = request['inputs']['event']['learningItemNumber']
    rows = reads.pages(f'/hcmRestApi/resources/{VERSION}/learningEvents',
                       {'finder': 'findByLearningItemNumber;learningItemNumber=' + number})
    if any(row.get('learningItemNumber') != number for row in rows):
        raise ValueError('EVT-NUMBER: existence finder returned an unrelated identity')
    return {**{k: deepcopy(envelope[k]) for k in ('binding', 'checked_at', 'expires_at')},
            'source': SOURCE, 'number': number, 'match_count': len(rows), 'complete': True}


def validate(request, fact, now=None):
    if (not validate_envelope(request, fact, now) or fact.get('source') != SOURCE
            or fact.get('number') != request['inputs']['event'].get('learningItemNumber')
            or fact.get('complete') is not True or fact.get('match_count') != 0):
        raise ValueError('EVT-NUMBER: custom number needs a fresh, complete absence check; existing numbers block creation')
