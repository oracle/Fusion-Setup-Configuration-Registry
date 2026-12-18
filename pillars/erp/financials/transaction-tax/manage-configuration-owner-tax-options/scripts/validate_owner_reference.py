#!/usr/bin/env python3
"""Validate captured COTO owner evidence against the current native resolver. No I/O except CLI input/stdout."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

ENDPOINT = '/fscmRestApi/resources/11.13.18.05/partyTaxProfiles'


def validate(evidence, origin, party_id, party_type, now=None):
    errors = []

    def require(condition, message):
        if not condition:
            errors.append(message)

    matches = []
    try:
        u = urlsplit(origin)
        require(u.scheme == 'https' and bool(u.hostname) and not u.username
                and not u.password and u.path in ('', '/') and not u.query
                and not u.fragment, 'Invalid selected HTTPS origin')
        require(bool(re.fullmatch(r'[1-9][0-9]*', party_id)), 'Invalid target PartyId')
        require(party_type in ('OU', 'FIRST_PARTY'), 'Unsupported COTO owner type')
        require(evidence.get('environmentOrigin') == origin.rstrip('/'), 'Environment mismatch')
        require(evidence.get('sourceKind') == 'REST' and evidence.get('endpoint') == ENDPOINT,
                'Declared REST evidence required')
        require(evidence.get('httpStatus') == 200, 'Owner lookup unavailable')
        require(evidence.get('context') == {'partyId': party_id, 'partyTypeCode': party_type},
                'Owner context mismatch')
        # A type-filtered finder hides the cross-type ID collision in PartyVVO.
        require(evidence.get('query') == {'q': 'PartyId=' + party_id},
                'Complete all-type PartyId query required; a type-filtered lookup is insufficient')
        captured = datetime.fromisoformat(evidence['capturedAt'].replace('Z', '+00:00'))
        require(captured.tzinfo is not None, 'Timezone required for captured evidence')
        age = ((now or datetime.now(timezone.utc)) - captured).total_seconds()
        require(0 <= age <= 1800, 'Stale or future owner evidence; refresh before preview')
        response = evidence['response']
        items = response.get('items')
        require(isinstance(items, list), 'Missing profile rows')
        require(response.get('hasMore') is False and response.get('offset') == 0
                and not isinstance(response.get('offset'), bool), 'Incomplete owner lookup')
        require(type(response.get('count')) is int and isinstance(items, list)
                and response['count'] == len(items), 'Profile count mismatch')
        if isinstance(items, list):
            for item in items:
                require(isinstance(item, dict), 'Invalid profile row')
                if not isinstance(item, dict):
                    continue
                require(str(item.get('PartyId')) == party_id, 'Returned PartyId mismatch')
                require(bool(re.fullmatch(r'[1-9][0-9]*', str(item.get('PartyTaxProfileId')))),
                        'Missing or invalid profile ID')
                require(isinstance(item.get('PartyTypeCode'), str)
                        and bool(item['PartyTypeCode']), 'Missing stored profile type')
                if item.get('PartyTypeCode') == party_type:
                    matches.append(item)
            require(len(matches) == 1, 'Expected exactly one profile of the selected owner type')
            require(len(items) <= 1,
                    'Native owner lookup is ambiguous across stored profile types; block import')
    except (ValueError, TypeError, KeyError, AttributeError, OverflowError):
        errors.append('Malformed owner evidence')
    return {'status': 'BLOCKED' if errors else 'PASS', 'errors': errors,
            'partyTaxProfileId': str(matches[0]['PartyTaxProfileId']) if not errors else None,
            'firstPtyOrgId': str(matches[0]['PartyTaxProfileId']) if not errors else None,
            'scope': 'Current PartyVVO native owner uniqueness; independent owner-name validation still required',
            'nativeImportValidated': False, 'submit': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('evidence', 'origin', 'party-id', 'party-type'):
        parser.add_argument('--' + arg, required=True)
    args = parser.parse_args()
    try:
        result = validate(json.loads(Path(args.evidence).read_text()), args.origin,
                          args.party_id, args.party_type)
    except (OSError, ValueError):
        result = {'status': 'BLOCKED', 'errors': ['Unreadable owner evidence'], 'submit': False}
    print(json.dumps(result, indent=2))
    return 0 if result['status'] == 'PASS' else 1


if __name__ == '__main__':
    raise SystemExit(main())
