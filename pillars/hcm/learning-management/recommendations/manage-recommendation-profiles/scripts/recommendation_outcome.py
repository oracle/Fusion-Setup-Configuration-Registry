#!/usr/bin/env python3
"""Plan shared-client reads and compare private recommendation evidence offline.

This resource proves a learner/item outcome, not originating profile lineage.
"""
import argparse
import json
from recommendation_contract import ContractError, date, identifier, require, text

RESOURCE = 'wlfLearningRecommendations'
FIELDS = ('recommendationId', 'recommendationNumber', 'recommendedToId',
          'objectId', 'objectNumber', 'objectCategory', 'recommendationStatus',
          'recommendedDate', 'withdrawnDate')


def read_plan(expected, describe):
    person = identifier(expected['personId'], 'personId')
    number = text(expected['learningItemNumber'], 'learningItemNumber')
    resource = describe['Resources'][RESOURCE]
    attributes = {a['name']: a for a in resource['attributes']}
    require(all(k in attributes for k in FIELDS), 'Missing outcome attributes')
    require(attributes['objectNumber'].get('queryable') is True, 'Item number is not queryable')
    finders = resource['collection'].get('finders', [])
    require(any(f['name'] == 'findByRecommendedToId' and
                any(a['name'] == 'recommendedToId' for a in f.get('attributes', []))
                for f in finders), 'Recipient finder is unavailable')
    return {'endpoint': '/hcmRestApi/resources/11.13.18.05/' + RESOURCE,
            'method': 'GET', 'headers': {'REST-Framework-Version': '9'},
            'query': {'finder': 'findByRecommendedToId;recommendedToId=' + person,
                      'q': "objectNumber='" + number.replace("'", "''") + "'",
                      'fields': ','.join(FIELDS), 'onlyData': 'true', 'limit': '100'},
            'pagination': 'Read offset 0 onward until hasMore=false; fail on repeated pages or limits',
            'profileLineageSupported': False}


def rows(pages, expected):
    require(isinstance(pages, list) and bool(pages), 'Missing outcome pages')
    offset, result = 0, {}
    for index, page in enumerate(pages):
        require(isinstance(page, dict), 'Invalid outcome page')
        items = page.get('items')
        require(isinstance(items, list) and page.get('count') == len(items) and
                page.get('offset') == offset, 'Invalid page count or offset')
        require(page.get('hasMore') is (index < len(pages) - 1), 'Incomplete pagination')
        require(bool(items) or index == len(pages) - 1, 'Empty nonterminal page')
        for item in items:
            key = identifier(item.get('recommendationId'), 'recommendationId')
            require(key not in result, 'Repeated recommendation identity')
            require(item.get('recommendedToId') == expected['personId'] and
                    item.get('objectId') == expected['learningItemId'] and
                    item.get('objectNumber') == expected['learningItemNumber'] and
                    item.get('objectCategory') == 'LEARNING_ITEMS', 'Outcome identity mismatch')
            require(all(k in item for k in FIELDS), 'Incomplete outcome fields')
            result[key] = item
        offset += len(items)
    return result


def verify(request):
    expected = request['expected']
    for field in ('personId', 'learningItemId'):
        identifier(expected[field], field)
    start, end = date(request['windowStart'], 'windowStart'), date(request['windowEnd'], 'windowEnd')
    require(start <= end, 'Invalid observation window')
    before, after = rows(request['beforePages'], expected), rows(request['afterPages'], expected)
    newly_accessible = [row for key, row in after.items() if key not in before and
                  row['recommendationStatus'] == 'ORA_WLF_RECOM_STATUS_NEW' and
                  row['withdrawnDate'] is None]
    candidates = [row for row in newly_accessible if
                  start <= date(row['recommendedDate'], 'recommendedDate') <= end]
    status = 'observed' if len(candidates) == 1 else ('ambiguous' if len(candidates) > 1 else 'not_observed')
    return {'status': status, 'newActiveOutcomeCount': len(candidates),
            'newlyAccessibleActiveCount': len(newly_accessible),
            'outsideWindowCount': len(newly_accessible) - len(candidates),
            'audienceOutcomeObserved': len(candidates) == 1,
            'profileAttributionVerified': False, 'endToEndVerified': False,
            'scope': 'Learner/item delta only; profile lineage and learner UI visibility are not exposed by this read'}


def capture(expected, scope, *, core_get, utcnow, clock=None):
    """Bounded REC-LOOKUPS/post-processing acquisition via the selected Core GET.

    scope and expected pairs come from approved test intent, never result rows.
    The trusted host owns verified identity before/after callbacks and provenance.
    This helper cannot authenticate, grant access, submit, or infer profile lineage.
    """
    import copy
    import time
    from recommendation_discovery import fingerprint, stamp
    from recommendation_withdrawal_guard import origin
    from urllib.parse import urlsplit
    require(isinstance(scope, dict) and set(scope) == {
        'environment', 'host', 'principal', 'runbook', 'task', 'inputFingerprint'}, 'Exact outcome scope required')
    origin(scope['host'])
    for key in scope:
        text(scope[key], key)
    require(scope['task'] == 'CUSTOM_MANAGE_RECOMMENDATION_PROFILES', 'Wrong outcome task')
    require(isinstance(expected, dict) and set(expected) == {'personId', 'learningItemId', 'learningItemNumber'},
            'Independent exact learner/item intent required')
    identifier(expected['learningItemId'], 'learningItemId')
    identifier(expected['personId'], 'personId')
    text(expected['learningItemNumber'], 'learningItemNumber')
    require(callable(core_get) and callable(utcnow), 'Selected Core reader and clock required')
    monotonic = clock or time.monotonic
    deadline = monotonic() + 60
    started = utcnow(); stamp(started)
    host = scope['host'].rstrip('/')
    require(urlsplit(host).path == '', 'Outcome origin must not contain a path')
    path = '/hcmRestApi/resources/11.13.18.05/' + RESOURCE
    def get(endpoint, query):
        remaining = deadline - monotonic()
        require(remaining > 0, 'Outcome read deadline exceeded')
        result = core_get(host + endpoint, query, timeout=min(15, remaining),
                          headers={'REST-Framework-Version': '9'})
        require(monotonic() < deadline, 'Outcome read deadline exceeded')
        return result
    metadata = get(path + '/describe', {})
    plan = read_plan(expected, metadata)
    require(any(a.get('method') == 'GET' for a in metadata['Resources'][RESOURCE]['collection'].get('actions', [])),
            'Outcome collection GET is not advertised')
    pages, offset = [], 0
    for _ in range(20):
        page = get(plan['endpoint'], dict(plan['query'], offset=str(offset)))
        require(isinstance(page, dict) and isinstance(page.get('items'), list)
                and type(page.get('offset')) is int and page['offset'] == offset
                and type(page.get('count')) is int and page['count'] == len(page['items'])
                and type(page.get('hasMore')) is bool, 'Invalid outcome pagination')
        require(len(page['items']) <= 100 and (page['items'] or not page['hasMore']),
                'Outcome page limit or nonadvancing page')
        pages.append(copy.deepcopy(page)); offset += len(page['items'])
        if not page['hasMore']:
            rows(pages, expected)  # Full independent identity/duplicate validation.
            ended = utcnow()
            require(stamp(started) <= stamp(ended), 'Outcome acquisition clock moved backwards')
            value = {'schemaVersion': 1, 'scope': copy.deepcopy(scope), 'expected': copy.deepcopy(expected),
                     'startedAt': started, 'observedAt': ended, 'pages': pages,
                     'metadataFingerprint': fingerprint(metadata), 'profileLineageSupported': False}
            value['fingerprint'] = fingerprint(value)
            return value
    raise ContractError('Outcome page limit exceeded; incomplete results cannot prove absence')


def verify_captures(before, after, *, expected, scope, window_start, window_end):
    """Compare complete, context-bound reads without upgrading their attribution."""
    from recommendation_discovery import fingerprint, stamp
    for value in (before, after):
        require(isinstance(value, dict) and value.get('schemaVersion') == 1
                and value.get('scope') == scope and value.get('expected') == expected
                and value.get('profileLineageSupported') is False
                and value.get('fingerprint') == fingerprint({k: v for k, v in value.items() if k != 'fingerprint'}),
                'Outcome capture changed or belongs to another scope')
        require(stamp(value['startedAt']) <= stamp(value['observedAt']), 'Invalid capture chronology')
    require(before['metadataFingerprint'] == after['metadataFingerprint'], 'Outcome metadata changed')
    require(stamp(before['observedAt']) <= stamp(window_start) <= stamp(window_end) <= stamp(after['observedAt'])
            and stamp(window_start) <= stamp(after['startedAt']), 'Outcome window is not bracketed by captures')
    return verify({'expected': expected, 'beforePages': before['pages'], 'afterPages': after['pages'],
                   'windowStart': window_start, 'windowEnd': window_end})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('read-plan', 'verify'))
    parser.add_argument('--input', required=True, help='Private JSON evidence, outside project/')
    args = parser.parse_args()
    try:
        with open(args.input) as stream:
            request = json.load(stream)
        result = read_plan(request['expected'], request['describe']) if args.command == 'read-plan' else verify(request)
        print(json.dumps(result))
        return 0 if args.command == 'read-plan' or result['status'] == 'observed' else 1
    except (ContractError, KeyError, TypeError, ValueError, OSError):
        print(json.dumps({'status': 'blocked', 'failureClass': 'input validation',
                          'message': 'Incomplete, mismatched or unsupported outcome evidence'}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
