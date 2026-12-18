"""Read the initial people selected by an existing Learning-record list.

Fusion HcmListObjectEnum/HcmListsUtil select this search; the destination's
LearningRecordPersonDetailObjectHandler reads assignedToId as PersonId. Keep
the native list criterion; do not turn its people into individual access rows.
"""
import time
from urllib.parse import quote

import community_worker_list as W

S, require, fingerprint = W.S, W.require, W.fingerprint
METHOD = 'Learning assignment filtered list'
PATH = '/hcmRestApi/indexSearch/learningRecordListSearches'
MAX_PEOPLE, MAX_ROWS, MAX_PAGES = 100, 500, 20


def extract(exchange, list_id, *, clock=time.monotonic):
    require(S.C.positive_id(list_id), 'Resolve the exact Learning ListId first.')
    request = {'method': 'POST', 'path': PATH, 'body': {'listId': int(list_id)}}
    people, pages, count = set(), set(), 0
    started = previous = clock()
    for index in range(MAX_PAGES):
        require(clock() - started < 180 and clock() - previous < 60,
                'Learning-list extraction expired; partial results are not a complete audience.')
        status, body = exchange(**request)
        previous = clock()
        if status == 204:
            require(index > 0 and body in (None, '') and people,
                    'An empty initial search does not qualify a membership test.')
            result = {'list_id': list_id, 'person_ids': sorted(people),
                      'record_count': count, 'complete': True, 'source': PATH,
                      'verification_basis': 'native_learning_record_list_search'}
            return {**result, 'snapshot_fingerprint': fingerprint(result)}
        require(status == 200 and isinstance(body, dict) and isinstance(body.get('items'), list),
                'Learning-list extraction failed or returned an incomplete response.')
        cursor = body.get('extractionId')
        require(isinstance(cursor, str) and 0 < len(cursor) <= 16384
                and all(32 < ord(c) != 127 for c in cursor), 'Invalid learning-list search cursor.')
        # A repeated nonempty page cannot prove progress. Multiple different
        # learning records for the same person are otherwise valid and deduped.
        if body['items']:
            page = fingerprint(body['items'])
            require(page not in pages, 'Repeated learning-list page; audience remains incomplete.')
            pages.add(page)
        for row in body['items']:
            require(isinstance(row, dict), 'Invalid learning-list search row.')
            person = row.get('assignedToId')
            require(type(person) in (int, str) and S.C.positive_id(str(person)),
                    'Learning-list search requires an exact assignedToId, not a worker assignment ID.')
            people.add(str(person)); count += 1
            require(len(people) <= MAX_PEOPLE and count <= MAX_ROWS,
                    'Select a smaller learning list for this bounded Community qualification.')
        request = {'method': 'GET', 'path': PATH + '/' + quote(cursor, safe=''), 'body': None}
    require(False, 'Learning-list search exceeded its page limit; audience remains incomplete.')


class Reads(W.Reads):
    search_path = PATH


def snapshot(reads, intent):
    source = S.filtered_list(reads, intent)
    require(source['method'] == METHOD, 'Use the worker-list reader for worker-assignment lists.')
    return {'selection': source, 'population': extract(reads.exchange, source['selection_id'])}
