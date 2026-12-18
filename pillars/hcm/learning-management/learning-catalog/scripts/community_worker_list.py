"""Bounded, read-only worker-list extraction through the unchanged Core client.

The Fusion search POST opens a search cursor, not a membership mutation. Keep
the native list ID in the eventual criterion; extracted people are readback
expectations only. No list creation, updates or automatic search restart.
"""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
from urllib.parse import quote

import community_selection_resolution as S

require, fingerprint = S.require, S.fingerprint
PATH = '/hcmRestApi/redwood/' + S.G.M.O.R.VERSION + '/workerListSearches'
MAX_PEOPLE, MAX_ROWS, MAX_PAGES = 100, 500, 20


def extract(exchange, list_id, *, clock=time.monotonic):
    """A terminal 204, not totalResults or an empty page, proves completion."""
    require(S.C.positive_id(list_id), 'Resolve the exact worker ListId first.')
    request = {'method': 'POST', 'path': PATH, 'body': {'listId': int(list_id)}}
    people, assignments = set(), set()
    started = previous = clock()
    for index in range(MAX_PAGES):
        require(clock() - started < 180 and clock() - previous < 60,
                'Worker-list extraction expired; do not treat a partial audience as complete.')
        status, body = exchange(**request)
        previous = clock()
        if status == 204:
            require(index > 0 and body in (None, '') and people,
                    'An empty initial search does not qualify a membership test.')
            result = {'list_id': list_id, 'person_ids': sorted(people),
                      'assignment_count': len(assignments), 'complete': True,
                      'source': PATH, 'verification_basis': 'native_saved_list_search'}
            return {**result, 'snapshot_fingerprint': fingerprint(result)}
        require(status == 200 and isinstance(body, dict) and isinstance(body.get('items'), list),
                'Worker-list extraction failed or returned an incomplete response.')
        cursor = body.get('extractionId')
        require(isinstance(cursor, str) and 0 < len(cursor) <= 16384
                and all(32 < ord(c) != 127 for c in cursor), 'Invalid worker-list search cursor.')
        for row in body['items']:
            require(isinstance(row, dict), 'Invalid worker-list search row.')
            ids = []
            for field in ('PersonId', 'AssignmentId'):
                value = row.get(field)
                require(type(value) in (int, str) and S.C.positive_id(str(value)),
                        'Worker-list search requires exact person and assignment identities.')
                ids.append(str(value))
            person, assignment = ids
            require(assignment not in assignments, 'Duplicate assignment in worker-list search.')
            people.add(person); assignments.add(assignment)
            require(len(people) <= MAX_PEOPLE and len(assignments) <= MAX_ROWS,
                    'Select a smaller list for this bounded Community qualification.')
        request = {'method': 'GET', 'path': PATH + '/' + quote(cursor, safe=''), 'body': None}
    require(False, 'Worker-list search exceeded its page limit; audience remains incomplete.')


class Reads(S.Reads):
    search_path = PATH

    def exchange(self, *, method, path, body):
        base = self.search_path
        require((method == 'POST' and path == base and isinstance(body, dict)
                 and set(body) == {'listId'} and type(body['listId']) is int and body['listId'] > 0)
                or (method == 'GET' and path.startswith(base + '/') and body is None
                    and re.fullmatch(r'[A-Za-z0-9_.%~-]+', path[len(base) + 1:])),
                'Only the declared list search and returned cursor are allowed.')
        require(S.G.M.W.binding(self.project, self)['serverUrl'].rstrip('/') == self.host,
                'Search target differs from the active Run Book.')
        core = S.G.M.O.R.module('community_worker_search_core',
                               'core/fusion-api/rest-api-client/scripts/rest_client_common.py')
        props = learning_security.checked_properties(core.read_properties(self.properties))
        require(props.get('restBaseUrl', '').rstrip('/') == self.host
                and props.get('environment') == self.environment, 'Search environment changed.')
        command = [sys.executable, str(S.G.M.O.R.REPO / 'core/fusion-api/rest-api-client/scripts/fusion_rest_client.py'),
                   path, '--method', method, '--properties', str(self.properties),
                   '--header', 'REST-Framework-Version=9', '--timeout', '25',
                   '--callback-timeout', '25', '--no-open-browser', '--token-cache', str(self.token_cache)]
        if body is not None:
            command += ['--body', json.dumps(body)]
        with tempfile.TemporaryDirectory(prefix='community-worker-search-') as folder:
            output = Path(folder) / 'response'
            try:
                run = subprocess.run([*command, '--output', str(output)], capture_output=True,
                                     timeout=50, text=True, cwd=S.G.M.O.R.REPO)
                if run.returncode or not output.is_file():
                    diagnostic = (run.stdout + run.stderr).lower()
                    auth = 'oauth' in diagnostic or 'callback' in diagnostic or re.search(r'http(?: error)? (401|403)', diagnostic)
                    require(False, 'List search failed; restore Core authentication before retrying.'
                            if auth else 'List search failed; inspect the Core transport/API diagnostic.',
                            'auth/authz' if auth else 'transport/environment')
                codes = re.findall(r'^HTTP ([0-9]{3})$', run.stdout, re.M)
                require(len(codes) == 1, 'Core search response is missing its HTTP status.')
                data = output.read_bytes()
                return int(codes[0]), json.loads(data) if data else None
            except (subprocess.TimeoutExpired, UnicodeError, json.JSONDecodeError):
                require(False, 'List search timed out or returned invalid data.', 'transport/environment')


def snapshot(reads, intent):
    source = S.filtered_list(reads, intent)
    require(source['method'] == 'Worker assignment filtered list',
            'Learning-assignment lists require their own population reader.')
    population = extract(reads.exchange, source['selection_id'])
    return {'selection': source, 'population': population}
