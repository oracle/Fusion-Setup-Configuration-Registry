"""Candidate saved-list extraction adapter; deployment qualification is pending.

Uses the existing Core REST client and its bound session. Calling this module is
not a workflow route: the owner must first qualify the target's subscriber,
security and terminal semantics. Never print returned private exchanges/cursors.
"""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[5]
CLIENT = ROOT / 'core/fusion-api/rest-api-client/scripts/fusion_rest_client.py'
PATH = '/hcmRestApi/redwood/11.13.18.05/workerListSearches'


class ExtractionError(ValueError):
    def __init__(self, category, message):
        self.category = category
        super().__init__(message)


def fail(category, message):
    raise ExtractionError(category, message)


class CoreExtractionReads:
    """Bounded Core request with standard authentication; no adapter replay.

    The selected workflow owns authentication. Existing Core GET authentication
    renewal may run inside the same deadline; POSTs are never replayed here.
    """
    def __init__(self, properties, environment, origin, *, run=subprocess.run):
        self.properties = Path(properties).resolve()
        self.environment, self.origin, self.run = environment, origin.rstrip('/'), run

    def exchange(self, request, timeout):
        # Import lazily: test discovery must not initialize Core/auth modules.
        if str(CLIENT.parent) not in sys.path:
            sys.path.insert(0, str(CLIENT.parent))
        import rest_client_common as core
        props = learning_security.checked_properties(core.read_properties(self.properties))
        if (not self.environment or not self.origin
                or props.get('environment') != self.environment
                or props.get('restBaseUrl', '').rstrip('/') != self.origin):
            fail('input_validation', 'Extraction target differs from the selected environment.')
        method, path = request.get('method'), request.get('path', '')
        if method == 'POST':
            if (set(request) != {'method', 'path', 'body'} or path != PATH
                    or not isinstance(request['body'], dict) or set(request['body']) != {'listId'}
                    or type(request['body']['listId']) is not int or request['body']['listId'] <= 0):
                fail('input_validation', 'Only exact saved-list extraction POST is supported.')
        elif method == 'GET':
            segment = path.removeprefix(PATH + '/')
            if (set(request) != {'method', 'path'} or not path.startswith(PATH + '/')
                    or not segment or not re.fullmatch(r'(?:[A-Za-z0-9_.~-]|%[0-9A-F]{2})+', segment)
                    or segment in ('.', '..', 'describe')):
                fail('input_validation', 'Only an encoded extraction cursor GET is supported.')
        else:
            fail('input_validation', 'Unsupported extraction method.')
        if timeout <= 0:
            fail('process_timeout', 'Extraction deadline exhausted.')
        core.build_url(props, path, {})
        command = [sys.executable, str(CLIENT), path, '--method', method,
                   '--properties', str(self.properties),
                   '--no-open-browser', '--timeout', str(max(1, int(timeout)))]
        if method == 'POST':
            command += ['--body', json.dumps(request['body'])]
        try:
            with tempfile.TemporaryDirectory(prefix='fscr-list-extraction-') as folder:
                output = Path(folder) / 'response.json'
                result = self.run([*command, '--output', str(output)], cwd=ROOT,
                                  capture_output=True, text=True, timeout=timeout)
                if result.returncode:
                    category = 'auth_authz' if re.search(r'\b(?:401|403)\b', result.stderr or '') else 'transport_environment'
                    fail(category, 'Extraction failed; the adapter did not replay the request. Reconcile before restarting.')
                status = re.fullmatch(r'HTTP (\d{3})\s*', result.stdout or '')
                if not status or not output.is_file() or output.stat().st_size > 8 * 1024 * 1024:
                    fail('fusion_api', 'Extraction returned missing or oversized response metadata.')
                content = output.read_bytes()
                code = int(status[1])
                if code == 204 and not content.strip():
                    return code, None
                try:
                    return code, json.loads(content)
                except (ValueError, UnicodeError):
                    fail('fusion_api', 'Extraction returned invalid JSON.')
        except subprocess.TimeoutExpired:
            fail('process_timeout', 'Extraction timed out; no request was retried.')


def collect(exchange, list_id, *, clock=time.monotonic,
            utcnow=lambda: datetime.now(timezone.utc).isoformat(),
            max_pages=100, max_rows=10000, seconds=120):
    """Collect the actual cursor chain; final qualification belongs to consumer.

    This candidate interprets a noninitial empty 204 as terminal. Until the
    target's runtime confirms that interpretation, output is not live readiness.
    """
    if (not isinstance(list_id, str) or not re.fullmatch(r'[1-9][0-9]{0,17}', list_id)
            or type(max_pages) is not int or not 2 <= max_pages <= 100
            or type(max_rows) is not int or not 1 <= max_rows <= 10000
            or not 0 < seconds <= 120):
        fail('input_validation', 'Invalid extraction identity or bounds.')
    deadline = clock() + seconds
    request = {'method': 'POST', 'path': PATH, 'body': {'listId': int(list_id)}}
    events, assignments, previous = [], set(), None
    for _ in range(max_pages):
        remaining = deadline - clock()
        if remaining <= 0 or (previous is not None and clock() - previous >= 60):
            fail('process_timeout', 'Extraction deadline or cursor lifetime exhausted.')
        code, body = exchange(request, min(remaining, 55))
        completed = clock()
        if completed >= deadline or (previous is not None and completed - previous >= 60):
            fail('process_timeout', 'Extraction response exceeded the deadline or cursor lifetime.')
        event = {'request': request, 'httpStatus': code, 'body': body, 'observedAt': utcnow()}
        if type(code) is not int:
            fail('fusion_api', 'Extraction did not return a numeric HTTP status.')
        if code == 204 and body in (None, '') and assignments:
            return [*events, event]
        if code != 200 or not isinstance(body, dict) or not isinstance(body.get('items'), list) or not body['items']:
            fail('fusion_api', 'Extraction failed or returned an ambiguous empty page.')
        cursor = body.get('extractionId')
        if (not isinstance(cursor, str) or not 0 < len(cursor) <= 16384
                or any(ord(c) < 33 or ord(c) == 127 for c in cursor)
                or cursor in ('.', '..', 'describe')):
            fail('fusion_api', 'Extraction returned an invalid cursor.')
        for item in body['items']:
            if not isinstance(item, dict):
                fail('fusion_api', 'Malformed extracted worker.')
            ids = [item.get(key) for key in ('PersonId', 'AssignmentId')]
            if any(type(v) not in (str, int) or not re.fullmatch(r'[1-9][0-9]{0,17}', str(v)) for v in ids):
                fail('fusion_api', 'Malformed extracted worker identity.')
            assignment = str(ids[1])
            if assignment in assignments or len(assignments) >= max_rows:
                fail('fusion_api', 'Extraction repeated an assignment or exceeded its row bound.')
            assignments.add(assignment)
        events.append(event)
        previous = completed
        request = {'method': 'GET', 'path': PATH + '/' + quote(cursor, safe='')}
    fail('process_timeout', 'Extraction page bound reached before a terminal response.')
