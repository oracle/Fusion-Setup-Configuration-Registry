"""Offline Classroom/Location handoff decisions; no Fusion calls or write approval."""
import argparse
import copy
import hashlib
import json
from pathlib import Path

PROVIDER = 'hcm.global-human-resources.locations.manage-locations'


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def search_directory(directory, query, context):
    """Filter a complete provider directory locally; no invented REST filters."""
    if directory.get('context') != context:
        raise ValueError('Location directory target differs from the classroom')
    result = {'context': copy.deepcopy(context), 'query': copy.deepcopy(query),
              'status': directory.get('status'), 'candidates': []}
    if result['status'] != 'complete':
        return result  # Incomplete/failed reads never establish zero matches.
    candidates = directory.get('candidates')
    if not isinstance(candidates, list):
        raise ValueError('Complete directory requires candidates')
    kind, value = query['kind'], str(query.get('value', '')).strip()
    if kind not in ('name', 'code', 'id', 'search', 'list') or (kind != 'list' and not value):
        raise ValueError('Choose a supported location search and nonblank value')
    for candidate in candidates:
        if candidate.get('accessible') is not True:
            continue
        if kind == 'list':
            matched = True
        elif kind in ('code', 'id'):
            matched = str(candidate.get('code' if kind == 'code' else 'locationId')) == value
        else:
            fields = ('name', 'code') if kind == 'search' else ('name',)
            matched = any(value.casefold() in str(candidate.get(key) or '').casefold() for key in fields)
        if matched:
            result['candidates'].append(copy.deepcopy(candidate))
    return result


def assess(request):
    context = request['context']
    if not all(context.get(k) for k in ('environment', 'projectId', 'rowId')):
        raise ValueError('environment, projectId and rowId are required')
    if not isinstance(request.get('classroom'), dict):
        raise ValueError('Preserved classroom business values are required')
    result = {'context': copy.deepcopy(context), 'classroom': copy.deepcopy(request['classroom']),
              'provider': PROVIDER, 'executionAuthorized': False}
    def outcome(action, **details):
        return dict(result, nextAction=action, **details)
    def scoped(evidence):
        return evidence.get('context') == context
    choice = request.get('choice', {})
    if choice.get('action') not in (None, 'select', 'refine', 'create'):
        raise ValueError('Choose select, refine or create')
    if choice.get('action') == 'refine':
        if not str(choice.get('search', {}).get('value', '')).strip():
            return outcome('request_location', options=['search', 'create'], discardPriorSelection=True)
        return outcome('search_locations', search=choice.get('search', {}),
                       discardPriorSelection=True)
    if choice.get('action') == 'create':
        creation = request.get('creation')
        if not creation:
            return outcome('prepare_location_proposal', locationDetails=copy.deepcopy(request.get('locationDetails', {})))
        if not scoped(creation):
            return outcome('blocked', reason='Location creation context differs from the classroom')
        if creation.get('status') != 'created':
            return outcome('await_location_result' if creation.get('status') in ('submitted', 'running') else 'location_creation_stopped',
                           reason=creation.get('status', 'unknown'), automaticRetry=False)
        selected = creation.get('locationId')
        if not selected:
            return outcome('blocked', reason='Created location identity is missing', locationCreated=True)
        created = True
    else:
        location = request.get('locationInput', {})
        if location.get('kind') != 'list' and not str(location.get('value', '')).strip():
            return outcome('request_location', options=['search', 'create'])
        if location.get('kind') not in ('name', 'code', 'id', 'search', 'list'):
            raise ValueError('Location kind must be name, code, id, search or list')
        search = (search_directory(request['directory'], location, context)
                  if 'directory' in request else request.get('discovery'))
        if search is None:
            return outcome('search_locations', search=copy.deepcopy(location))
        if not scoped(search) or search.get('query') != location:
            return outcome('blocked', reason='Search target or query changed; repeat discovery')
        if search.get('status') != 'complete':
            return outcome('discovery_blocked', reason=search.get('status', 'unknown'), zeroMatchesEstablished=False)
        candidates = search.get('candidates')
        if not isinstance(candidates, list):
            raise ValueError('Complete discovery requires a candidates list')
        ids = [c.get('locationId') for c in candidates]
        if any(not i for i in ids) or len(ids) != len(set(ids)):
            return outcome('blocked', reason='Missing or duplicate candidate identity')
        signature = fingerprint(search)
        options = ['select', 'refine', 'create'] if candidates else ['refine', 'create']
        display = []
        for index, candidate in enumerate(candidates, 1):
            # Do not show identities or inaccessible business details.
            row = {'choice': index}
            if candidate.get('accessible') is True:
                row.update({k: candidate.get(k) for k in ('name', 'code', 'address', 'set')})
                row.update(eligible=eligible(candidate), reason=candidate.get('reason') or eligibility_reason(candidate))
            else:
                row.update(eligible=False, reason='Unavailable in the current access scope')
            display.append(row)
        exact = []
        if location['kind'] in ('code', 'id'):
            key = 'code' if location['kind'] == 'code' else 'locationId'
            exact = [c for c in candidates if str(c.get(key)) == str(location['value'])]
        if len(exact) == 1:
            candidate = exact[0]
        elif choice.get('action') == 'select':
            if choice.get('discoveryFingerprint') != signature:
                return outcome('blocked', reason='Selection is stale; select from the current list')
            matches = [c for c in candidates if c['locationId'] == choice.get('locationId')]
            if len(matches) != 1:
                return outcome('blocked', reason='Selection is not in the returned list')
            candidate = matches[0]
        else:
            return outcome('select_or_create', candidates=display, options=options, discoveryFingerprint=signature)
        # Address discovery follows explicit selection. Unknown address evidence
        # may advance to verification; a known bad address never does.
        address = candidate.get('usableAddress')
        selectable = (all(candidate.get(k) is True for k in ('accessible', 'active', 'effective'))
                      and (address is None or address is True))
        if not selectable:
            return outcome('select_or_create', candidates=display, options=options,
                           discoveryFingerprint=signature, reason='Selected location is not eligible')
        selected = candidate['locationId']
        created = False
    readback = request.get('readback')
    if readback is None:
        return outcome('verify_classroom_location', locationId=selected, locationCreated=created)
    if not scoped(readback) or readback.get('status') != 'complete':
        return outcome('verification_blocked', locationId=selected, locationCreated=created, automaticRetry=False)
    matches = [c for c in readback.get('candidates', []) if c.get('locationId') == selected]
    if len(matches) != 1 or not eligible(matches[0]):
        return outcome('verification_blocked', locationId=selected, locationCreated=created, automaticRetry=False)
    return outcome('resume_classroom', locationId=selected, locationCreated=created,
                   otherClassroomChecksRequired=True)


def eligible(candidate):
    return all(candidate.get(k) is True for k in ('accessible', 'active', 'effective', 'usableAddress'))


def eligibility_reason(candidate):
    missing = [k for k in ('accessible', 'active', 'effective', 'usableAddress') if candidate.get(k) is not True]
    return 'Not verified: ' + ', '.join(missing) if missing else 'Eligible'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    import prerequisite_gate
    prerequisite_gate.add_arguments(parser)
    parser.add_argument('--delivery', type=Path, required=True)
    args = parser.parse_args()
    try:
        request = json.loads(args.input.read_text(encoding='utf-8'))
        foundation = prerequisite_gate.foundation
        context = foundation.load_json(args.context)
        foundation.require(request.get('context', {}).get('environment') == context.get('target'),
                           'Location handoff environment differs from prerequisite target')
        foundation.require(request.get('context', {}).get('rowId') in
                           {row['rowId'] for row in context['rows']},
                           'Location handoff row is outside prerequisite scope')
        prerequisite_gate.from_args(args, 'learningClassrooms', foundation.load_json(args.delivery))
        result = assess(request)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({'nextAction': 'blocked', 'reason': str(exc), 'executionAuthorized': False}))
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
