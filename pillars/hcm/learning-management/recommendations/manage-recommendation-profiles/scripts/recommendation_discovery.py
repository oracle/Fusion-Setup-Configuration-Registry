"""Guarded numberless-profile recovery. Core owns transport, loads and approval.

Evidence is private runtime data supplied by the trusted workflow. Fingerprints
detect drift, not forgery. Discovery verifies state, not creation provenance.
"""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[3] / 'learning-management-common/scripts'))
import learning_security

from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time
import uuid
from urllib.parse import urlsplit

import recommendation_contract as C

FIELDS = ('recommendationProfileTitle', 'recommendationProfileType')
IDENTITY = ('recommendationProfileId', 'recommendationProfileNumber')
TTL = 900


def fingerprint(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def clock():
    return datetime.now(timezone.utc)


def stamp(value):
    parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    C.require(parsed.tzinfo is not None, 'Evidence requires timezone-aware timestamps')
    return parsed


def binding(request, scope):
    C.prepare(request)
    C.require(request['operation'] == 'create' and 'recommendationProfileNumber' not in request['profile'],
              'Discovery applies only to omitted-number creates')
    for key in ('environment', 'host', 'principal', 'runbook', 'task'):
        C.text(scope.get(key), key)
    C.require(scope['task'] == 'CUSTOM_MANAGE_RECOMMENDATION_PROFILES', 'Wrong discovery task')
    return fingerprint({'request': request, 'scope': scope})


def quote(value):
    C.text(value, 'query value')
    C.require(not any(c in "'\\" or ord(c) < 32 for c in value),
              'Query escaping is unqualified for quotes, backslashes or control characters')
    return "'" + value + "'"


def pages(reads, path, query):
    result, ids, numbers = [], set(), set()
    deadline = time.monotonic() + 60
    for _ in range(20):
        C.require(time.monotonic() < deadline, 'Discovery page deadline exceeded; resume reads only')
        params = {**query, 'offset': str(len(result)), 'limit': '100'}
        bounded_get = getattr(reads, 'get_before', None)
        page = bounded_get(path, params, deadline) if bounded_get else reads.get(path, params)
        C.require(time.monotonic() < deadline, 'Discovery page deadline exceeded; resume reads only')
        C.require(isinstance(page, dict) and isinstance(page.get('items'), list), 'Malformed discovery page')
        rows = page['items']
        C.require(type(page.get('count')) is int and page['count'] == len(rows)
                  and type(page.get('offset')) is int and page['offset'] == len(result)
                  and type(page.get('hasMore')) is bool, 'Incomplete or nonadvancing discovery pages')
        for row in rows:
            ident = C.profile_identity(row)
            number = C.text(row.get(IDENTITY[1]), IDENTITY[1])
            C.require(ident not in ids and number not in numbers, 'Duplicate paginated identity')
            ids.add(ident); numbers.add(number)
            result.append(row)
        if not page['hasMore']:
            return result
        C.require(bool(rows), 'Empty nonfinal discovery page')
    raise C.ContractError('Discovery page limit exceeded')


def search(reads, profile):
    selector = {key: profile[key] for key in FIELDS}
    # Scope binds the administrator principal. The transient privilege attribute
    # is null on persisted rows and is not a usable collection predicate.
    query = ' and '.join(key + '=' + quote(value) for key, value in selector.items())
    rows = pages(reads, C.PATH, {'q': query, 'onlyData': 'true'})
    C.require(all(all(row.get(k) == v for k, v in selector.items()) for row in rows),
              'Discovery query returned a non-exact candidate')
    return rows


def by_number(reads, number):
    rows = pages(reads, C.PATH, {'q': IDENTITY[1] + '=' + quote(number), 'onlyData': 'true'})
    C.require(len(rows) == 1 and rows[0].get(IDENTITY[1]) == number, 'Number query is missing or ambiguous')
    return rows[0]


def describe(reads):
    root = reads.get(C.PATH + '/describe').get('Resources', {}).get(C.ROOT, {})
    attrs = {a['name']: a for a in root.get('attributes', [])}
    C.require(any(a.get('method') == 'GET' for a in root.get('collection', {}).get('actions', [])),
              'Profile collection GET is not advertised')
    for key in (*FIELDS, *IDENTITY):
        C.require(attrs.get(key, {}).get('type') == 'string' and attrs[key].get('queryable') is True,
                  'Missing queryable string metadata: ' + key)
    return fingerprint(root)


def qualify(request, scope, reads, controls, now=None):
    """Execute independent positive and negative controls; no supplied pass flag."""
    bound = binding(request, scope)
    C.require(reads.host == scope['host'] and reads.principal == scope['principal'], 'Read target or principal differs from scope')
    C.require(isinstance(controls, list) and len(controls) >= 2 and len(set(controls)) == len(controls),
              'Two distinct known profile numbers are required')
    metadata = describe(reads)
    observed = []
    for number in controls:
        item = by_number(reads, number)
        direct = reads.get(C.PATH + '/' + C.profile_identity(item), {'onlyData': 'true'})
        C.require(all(direct.get(k) == item.get(k) for k in (*FIELDS, *IDENTITY)), 'Independent control read mismatch')
        found = search(reads, item)
        C.require(any(row.get(IDENTITY[0]) == item[IDENTITY[0]] for row in found), 'Positive title control failed')
        observed.append({'number': number, 'id': item[IDENTITY[0]]})
    C.require(len({c['id'] for c in observed}) == len(observed), 'Controls must identify distinct profiles')
    negative = {**request['profile'], 'recommendationProfileTitle': 'FSCR negative ' + uuid.uuid4().hex}
    C.require(not search(reads, negative), 'Negative title control returned records')
    return {'binding': bound, 'metadata': metadata, 'controls': observed,
            'checkedAt': (now or clock()).isoformat(), 'source': 'recommendation_discovery.qualify'}


def validate_qualification(request, scope, qualification, now=None):
    C.require(qualification.get('binding') == binding(request, scope)
              and qualification.get('source') == 'recommendation_discovery.qualify'
              and len(qualification.get('controls', [])) >= 2, 'Wrong request or missing query qualification')
    age = ((now or clock()) - stamp(qualification['checkedAt'])).total_seconds()
    C.require(0 <= age <= TTL, 'Query qualification expired; refresh controls')


def baseline(request, scope, reads, qualification, now=None):
    validate_qualification(request, scope, qualification, now)
    C.require(reads.host == scope['host'] and reads.principal == scope['principal'], 'Read target or principal differs from scope')
    C.require(describe(reads) == qualification['metadata'], 'Profile metadata changed')
    C.require(not search(reads, request['profile']), 'Existing exact-title profile blocks creation')
    return {'binding': binding(request, scope), 'qualification': deepcopy(qualification),
            'matches': [], 'checkedAt': (now or clock()).isoformat()}


def captured_matches(request, record, *, native_schema=None, native_key_mappings=None):
    C.validate_captured(record, native_schema=native_schema, native_key_mappings=native_key_mappings)
    observed = {}
    for section in record['sections']:
        if section['discriminator'] == C.ROOT and 'recommendationProfileNumber' not in request['profile']:
            C.require('recommendationProfileNumber' not in section['headers'],
                      'Generated-number source must omit the number column, not submit a blank value')
        observed[section['discriminator']] = [
            {k: v for k, v in zip(section['headers'], row) if v not in ('', None)}
            for row in section.get('rows', [])]
    expected = C.prepare(request)
    C.require(all(observed.get(k, []) == rows for k, rows in expected.items()),
              'Core captured rows differ from approved request')
    return fingerprint(record)


def bind_submission(request, scope, before, record, receipt, now=None, *,
                    native_schema=None, native_key_mappings=None):
    """Host calls only after Core accepts an approved, unchanged live preview."""
    current = now or clock()
    # Receipt recording is historical bookkeeping, not permission to submit.
    # Core may legitimately accept after an approval delay. Preserve that receipt
    # and the original baseline; recovery still requires fresh query controls.
    observed = stamp(before['checkedAt'])
    validate_qualification(request, scope, before['qualification'], observed)
    C.require(before.get('binding') == binding(request, scope) and before.get('matches') == [], 'Invalid create baseline')
    C.require(observed <= current, 'Create baseline is later than acceptance')
    C.identifier(str(receipt.get('RequestId')), 'RequestId')
    C.text(receipt.get('ContentId'), 'ContentId')
    C.text(receipt.get('dataSetName'), 'dataSetName')
    return {'binding': binding(request, scope), 'before': deepcopy(before),
            'capturedFingerprint': captured_matches(request, record, native_schema=native_schema,
                                                     native_key_mappings=native_key_mappings), 'requestFingerprint': fingerprint(request),
            'expectedLines': sum(len(rows) for rows in C.prepare(request).values()),
            'receipt': deepcopy(receipt), 'acceptedAt': current.isoformat(),
            'baselineFreshAtAcceptance': (current - observed).total_seconds() <= TTL}


def check_load(submission, scope, load, *, expected_roots=1):
    """Consume complete output from Core get_data_load_info.get_data_load_info."""
    C.require(type(expected_roots) is int and 1 <= expected_roots <= 10, 'Invalid expected profile count')
    receipt = submission['receipt']
    C.require(str(load.get('RequestId')) == str(receipt['RequestId'])
              and load.get('dataSetCount') == 1 and len(load.get('dataSets', [])) == 1,
              'Missing or mismatched Core load result')
    row = load['dataSets'][0]
    C.require(str(row.get('DataSetRequestId')) == str(receipt['RequestId'])
              and row.get('UcmContentId') == receipt['ContentId']
              and row.get('DataSetName') == receipt['dataSetName']
              and str(row.get('RunId')) == scope['runbook'] and row.get('RunTaskCode') == scope['task'],
              'Load receipt, Run Book or task mismatch')
    C.require(load.get('queriedDataSetIds') == [str(row.get('DataSetId'))], 'Incomplete dataset diagnostics')
    C.require(load.get('errorCount') == 0 and load.get('dataSetErrors') == []
              and load.get('nonFsmErrorLogs') == [], 'Missing or nonempty Core error diagnostics')
    for key in ('ImportedStatus', 'LoadedStatus', 'TransferStatus'):
        C.require(row.get(key) == 'SUCCESS', 'Load is not successful: ' + key)
    expected = {'ObjectTotalCount': expected_roots, 'ObjectLoadedCount': expected_roots, 'ObjectErrorCount': 0,
                'FileLineTotalCount': submission['expectedLines'], 'FileLineImportSuccessCount': submission['expectedLines'],
                'FileLineImportErrorCount': 0, 'LineLoadedCount': submission['expectedLines'],
                'LineErrorCount': 0, 'LineHeldCount': 0, 'LineUnprocessedCount': 0, 'UnprocessedCount': 0}
    C.require(all(str(row.get(k)) == str(v) for k, v in expected.items()), 'Unexpected load counts or unsettled rows')
    return row


def recover(request, scope, reads, submission, load, qualification, now=None):
    validate_qualification(request, scope, qualification, now)
    C.require(submission.get('binding') == binding(request, scope)
              and submission.get('requestFingerprint') == fingerprint(request), 'Submission belongs to another request')
    before = submission['before']
    C.require(before.get('matches') == [] and before.get('binding') == submission['binding'], 'Original baseline is invalid')
    C.require(stamp(before['checkedAt']) <= stamp(submission['acceptedAt']) <= (now or clock()), 'Invalid evidence chronology')
    C.require(qualification['metadata'] == before['qualification']['metadata'], 'Submitted metadata changed')
    C.require(reads.host == scope['host'] and reads.principal == scope['principal']
              and describe(reads) == qualification['metadata'], 'Read target, principal or metadata changed')
    check_load(submission, scope, load)
    found = search(reads, request['profile'])
    C.require(len(found) == 1, 'Missing or ambiguous post-load candidate; reconcile the same receipt, never recreate')
    candidate = found[0]
    number_row = by_number(reads, candidate[IDENTITY[1]])
    C.require(all(number_row.get(k) == candidate.get(k) for k in IDENTITY), 'Number and title reads disagree')
    expansion = list(C.CHILDREN)
    if any(c.get('sourceType') in ('ORA_PERSON_LIST', 'ORA_PERSON_EMAIL_LIST')
           for c in request.get('profileCriteria', [])):
        expansion = [c if c != 'profileCriteria' else 'profileCriteria.personListAttachment' for c in expansion]
    actual = reads.get(C.PATH + '/' + C.profile_identity(candidate), {'expand': ','.join(expansion)})
    C.require(all(actual.get(k) == candidate.get(k) for k in IDENTITY), 'Independent ID read disagrees')
    # Guarded evidence deliberately does not masquerade as a loader-returned ID.
    verified_request = deepcopy(request)
    verified_request['profile'][IDENTITY[1]] = candidate[IDENTITY[1]]
    verified = C.verify(verified_request, actual)
    verified.update(recovery_method='guarded_discovery', loader_returned_identity=False,
                    creation_correlation='unverified', external_concurrent_creation_risk=True,
                    load_outcome='succeeded', automaticRetry=False)
    return verified


class CoreReads:
    """Read-only CLI adapter; no private HTTP, credentials, or write route."""
    IDENTITY_PATH = '/hcmRestApi/resources/11.13.18.05/selfDetails'

    def __init__(self, host, properties=None):
        self.repo = next(p for p in Path(__file__).resolve().parents if (p / 'schemas/skill-manifest.schema.json').exists())
        self.properties = Path(properties) if properties else self.repo / 'core/auth/fusionEnv.properties'
        target = urlsplit(host)
        C.require(target.scheme == 'https' and target.hostname and not target.username
                  and not target.password and not target.query and not target.fragment
                  and target.path in ('', '/'), 'Expected a configured HTTPS origin')
        self.host = host
        auth_scripts = str(self.repo / 'core/auth/fusion-oauth-authentication/scripts')
        original_path = sys.path[:]
        try:
            sys.path.insert(0, auth_scripts)
            from fusion_auth import read_properties
        finally:
            sys.path[:] = original_path
        self._read_properties = read_properties
        self._configuration = self._configured_identity()
        self.principal = self._principal()

    def _configured_identity(self):
        props = learning_security.checked_properties(self._read_properties(self.properties))
        C.require(props.get('restBaseUrl', '').rstrip('/') == self.host.rstrip('/'), 'Configured target mismatch')
        # Keep the selected OAuth context stable; never retain credentials or tokens.
        return {key: props.get(key) for key in
                ('environment', 'restBaseUrl', 'clientId', 'scope', 'redirectUrl', 'pkce')}

    def _check_configuration(self):
        C.require(self._configured_identity() == self._configuration,
                  'Configured authentication context changed; prepare a fresh session')

    def _principal(self, deadline=None):
        payload = self._read(self.IDENTITY_PATH,
                             {'fields': 'Username', 'onlyData': 'true', 'limit': '2', 'offset': '0'}, deadline)
        rows = payload.get('items')
        C.require(isinstance(rows, list) and len(rows) == 1 and isinstance(rows[0], dict)
                  and payload.get('hasMore') is False
                  and type(payload.get('count')) is int and payload['count'] == 1
                  and type(payload.get('offset')) is int and payload['offset'] == 0,
                  'Expected one complete current-user identity from Core selfDetails')
        username = rows[0].get('Username')
        C.require(isinstance(username, str) and username.strip() == username and bool(username)
                  and not any(ord(char) < 32 or ord(char) == 127 for char in username),
                  'Authenticated principal is unresolved')
        return username

    def _check_principal(self, deadline=None):
        C.require(self._principal(deadline) == self.principal,
                  'Authenticated principal changed; prepare a fresh session')

    def get(self, path, query=None):
        return self.get_before(path, query, time.monotonic() + 60)

    def get_before(self, path, query, deadline):
        C.require(path in (C.PATH, C.PATH + '/describe') or
                  (path.startswith(C.PATH + '/') and path[len(C.PATH) + 1:].isdigit()), 'Undeclared profile GET path')
        self._check_principal(deadline)
        result = self._read(path, query, deadline)
        if (path != C.PATH and path != C.PATH + '/describe' and query
                and 'profileCriteria.personListAttachment' in query.get('expand', '').split(',')):
            import recommendation_native_files as native
            result = native.readback(result, host=self.host,
                                     core_get=lambda child, params: self._read(child, params, deadline))
        # Core may renew authentication during a GET. Discard mixed-principal evidence.
        self._check_principal(deadline)
        return result

    def _read(self, path, query=None, deadline=None):
        self._check_configuration()
        deadline = time.monotonic() + 60 if deadline is None else deadline
        remaining = deadline - time.monotonic()
        C.require(remaining > 0, 'Discovery read deadline exceeded; resume reads only')
        timeout = str(max(1, min(25, int(remaining))))
        command = [sys.executable, '-B', str(self.repo / 'core/fusion-api/rest-api-client/scripts/fusion_rest_client.py'),
                   path, '--method', 'GET', '--header', 'REST-Framework-Version=9', '--properties', str(self.properties),
                   '--timeout', timeout, '--callback-timeout', timeout, '--no-open-browser']
        for header in getattr(self, 'READ_HEADERS', ()):
            command.extend(['--header', header])
        for key, value in (query or {}).items():
            command.extend(['--query', key + '=' + str(value)])
        with tempfile.TemporaryDirectory(prefix='recommendation-read-') as folder:
            output = Path(folder) / 'response.json'
            try:
                result = subprocess.run(command + ['--output', str(output)], capture_output=True,
                                        timeout=max(0.001, deadline - time.monotonic()))
            except subprocess.TimeoutExpired:
                raise C.ContractError('Core GET timed out; no write was attempted') from None
            self._check_configuration()
            C.require(time.monotonic() < deadline, 'Discovery read deadline exceeded; resume reads only')
            C.require(result.returncode == 0 and output.is_file(), 'Core GET failed; resolve authentication or target access through Core')
            try:
                payload = json.loads(output.read_text())
            except (UnicodeError, ValueError):
                raise C.ContractError('Core GET returned malformed JSON') from None
            C.require(isinstance(payload, dict), 'Core GET returned an invalid response shape')
            return payload


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('qualify', 'baseline', 'recover'))
    parser.add_argument('--input', help='Private workflow evidence JSON; stdin when omitted')
    parser.add_argument('--dry-run', action='store_true', help='Validate request/query only; no external reads')
    args = parser.parse_args()
    try:
        payload = json.loads(Path(args.input).read_text()) if args.input else json.load(sys.stdin)
        request, scope = payload['request'], payload['scope']
        binding(request, scope)
        for field in FIELDS:
            quote(request['profile'][field])
        if args.dry_run:
            result = {'status': 'passed', 'liveReady': False, 'externalReads': False}
        else:
            reads = CoreReads(scope['host'])
            if args.command == 'qualify':
                result = qualify(request, scope, reads, payload['controls'])
            elif args.command == 'baseline':
                result = baseline(request, scope, reads, payload['qualification'])
            else:
                result = recover(request, scope, reads, payload['submission'], payload['load'], payload['qualification'])
        print(json.dumps(result, indent=2))
        return 1 if result.get('status') == 'failed' else 0
    except (C.ContractError, KeyError, TypeError, ValueError, OSError, subprocess.TimeoutExpired) as exc:
        print(json.dumps({'status': 'blocked', 'message': str(exc), 'automaticRetry': False}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
