#!/usr/bin/env python3
"""RW-AT-01 target resolution. No withdrawal, reason selection or write transport.

The CLI is local intake only. A declared developer workflow can supply CoreReads
to resolve(). Snapshots contain private record context and stay in memory; only
summary() is suitable for the sanitized audit record. A fingerprint detects drift,
not forged evidence, and never authorizes execution.
"""
import argparse
from copy import deepcopy
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'learning-management-common/scripts'))
import learning_security
import recommendation_intake as I

PATH = '/hcmRestApi/resources/11.13.18.05/wlfRecommendations'
SELF = '/hcmRestApi/resources/11.13.18.05/selfDetails'
IDENTITY = ('recommendationId', 'recommendationNumber')
CROSS_CHECKS = ('recommendedToId', 'recommenderType', 'recommenderId',
                'recommendationCategory', 'recommendedDate', 'objectDescription')
FIELDS = (*IDENTITY, *CROSS_CHECKS, 'recommendationStatus')
QUESTION = 'Which exact recommendation should be withdrawn? Provide its recommendation number or ID; a learner or profile alone does not identify one recommendation.'


class TargetError(ValueError):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def require(condition, code, message):
    if not condition:
        raise TargetError(code, message)


def clock():
    return datetime.now(timezone.utc)


def stamp(value):
    try:
        result = datetime.fromisoformat(value.replace('Z', '+00:00'))
        require(result.tzinfo is not None, 'input_validation', 'Timestamp must include a timezone.')
        return result
    except (AttributeError, ValueError):
        raise TargetError('input_validation', 'Invalid timestamp.') from None


def origin(value):
    try:
        p = urlsplit(value)
        require(p.scheme == 'https' and p.hostname and p.port in (None, 443)
                and not p.username and not p.password and p.path in ('', '/')
                and not p.query and not p.fragment, 'input_validation', 'Expected an HTTPS service origin.')
        return 'https://' + p.hostname.lower()
    except (TypeError, ValueError):
        raise TargetError('input_validation', 'Invalid service origin.') from None


def text(value):
    return isinstance(value, str) and bool(value.strip()) and value == value.strip() and not any(ord(c) < 32 for c in value)


def identifier(value):
    return isinstance(value, str) and re.fullmatch(r'[1-9][0-9]{0,17}', value) is not None


def intake(selector):
    require(isinstance(selector, dict) and set(selector) <= set(IDENTITY + CROSS_CHECKS),
            'input_validation', 'Unknown target field; use an exact recommendation number or ID and explicit cross-checks.')
    for key, value in selector.items():
        require(text(value), 'input_validation', 'Target fields must be nonblank text without control characters.')
        if key.endswith('Id'):
            require(identifier(value), 'input_validation', 'Target IDs must be positive decimal text.')
    if not any(k in selector for k in IDENTITY):
        return {'status': 'needs_input', 'question': QUESTION, 'externalReads': False, 'action': None}
    if 'recommendationNumber' in selector:
        require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,149}', selector['recommendationNumber']) is not None,
                'input_validation', 'This number format is not qualified for the exact finder; provide the recommendation ID.')
    return {'status': 'ready_for_target_read', 'inputFingerprint': I.digest(selector),
            'externalReads': False, 'action': None}


def scope_check(scope):
    require(isinstance(scope, dict) and set(scope) == {'environment', 'origin', 'principal'},
            'input_validation', 'Exact environment, origin and authenticated principal scope required.')
    require(all(text(v) for v in scope.values()), 'input_validation', 'Invalid target scope.')
    require(origin(scope['origin']) == scope['origin'], 'input_validation', 'Use the normalized service origin.')


def principal(reads):
    body = reads.get(SELF, {'fields': 'Username', 'onlyData': 'true', 'limit': '2', 'offset': '0'})
    require(isinstance(body, dict) and body.get('hasMore') is False and body.get('offset') == 0
            and type(body.get('count')) is int and body['count'] == 1
            and isinstance(body.get('items'), list) and len(body['items']) == 1
            and isinstance(body['items'][0], dict) and text(body['items'][0].get('Username')),
            'auth_authz', 'Authenticated principal could not be uniquely established.')
    return body['items'][0]['Username']


def metadata(reads, selector):
    body = reads.get(PATH + '/describe')
    root = body.get('Resources', {}).get('wlfRecommendations', {})
    require(all(any(a.get('method') == 'GET' for a in root.get(section, {}).get('actions', []))
                for section in ('collection', 'item')), 'catalog_mismatch', 'Both target GET operations must be advertised.')
    attrs = {a['name']: a for a in root.get('attributes', [])}
    require(all(k in attrs for k in FIELDS), 'catalog_mismatch', 'Required target fields are not advertised.')
    key = 'recommendationNumber' if 'recommendationNumber' in selector else 'recommendationId'
    finder = 'findByRecommendationNumber' if key == 'recommendationNumber' else 'PrimaryKey'
    matches = [f for f in root.get('collection', {}).get('finders', []) if f.get('name') == finder]
    require(len(matches) == 1 and [a.get('name') for a in matches[0].get('attributes', [])] == [key],
            'catalog_mismatch', 'Exact target finder is not qualified.')
    return I.digest(root), {'finder': finder + ';' + key + '=' + selector[key],
                            'limit': '2', 'offset': '0'}


def canonical(url, expected_origin):
    require(text(url), 'fusion_api', 'Missing canonical target URL.')
    p = urlsplit(url)
    require(origin(p.scheme + '://' + p.netloc) == expected_origin and not p.query and not p.fragment
            and p.path.startswith(PATH + '/') and re.fullmatch(r'[A-Za-z0-9_-]+', p.path[len(PATH)+1:]),
            'fusion_api', 'Canonical target is outside the exact approved resource.')
    return expected_origin + p.path


def normalize(row, expected_origin):
    require(isinstance(row, dict) and 'items' not in row, 'fusion_api', 'Expected a singular recommendation record.')
    require(identifier(row.get('recommendationId')) and text(row.get('recommendationNumber'))
            and identifier(row.get('recommendedToId')) and text(row.get('recommendationStatus')),
            'fusion_api', 'Record identity, recipient or status is unverified.')
    require(all(k in row for k in FIELDS), 'fusion_api', 'Incomplete target projection.')
    context = row.get('@context', {})
    require(isinstance(context, dict) and isinstance(context.get('headers'), dict),
            'fusion_api', 'Record version context is missing.')
    tags = [v for k, v in context['headers'].items() if isinstance(k, str) and k.lower() == 'etag']
    # Fusion JSON context uses an unquoted opaque ETag, whereas HTTP headers
    # use quotes. Compare their opaque values; never weaken to wildcard/weak tags.
    require(tags and all(isinstance(t, str) and re.fullmatch(r'(?:[A-Za-z0-9_-]{1,512}|"[A-Za-z0-9_-]{1,512}")', t)
                        for t in tags) and len({t.strip('"') for t in tags}) == 1,
            'fusion_api', 'One strong record ETag is required.')
    require(isinstance(row.get('links', []), list) and isinstance(context.get('links', []), list),
            'fusion_api', 'Malformed target links.')
    links = row.get('links', []) + context.get('links', [])
    targets = [canonical(link.get('href'), expected_origin) for link in links
               if isinstance(link, dict) and link.get('rel') in ('canonical', 'self')]
    require(targets and len(set(targets)) == 1, 'fusion_api', 'Missing or conflicting canonical/self target links.')
    return {'record': {k: deepcopy(row[k]) for k in FIELDS}, 'etag': tags[0].strip('"'), 'canonical': targets[0]}


def resolve(reads, selector, scope, *, now=clock):
    """Resolve within one principal's visible scope; no status eligibility claim."""
    check = intake(selector)
    if check['status'] == 'needs_input':
        return check
    scope_check(scope)
    require(reads.environment == scope['environment'] and reads.origin == scope['origin'],
            'scope_mismatch', 'Reader and requested environment differ.')
    started = now()
    require(principal(reads) == scope['principal'], 'auth_authz', 'Signed-in principal changed; restart target selection.')
    metadata_fingerprint, query = metadata(reads, selector)
    body = reads.get(PATH, query)
    require(isinstance(body, dict) and isinstance(body.get('items'), list)
            and type(body.get('count')) is int and body['count'] == len(body['items'])
            and type(body.get('offset')) is int and body['offset'] == 0
            and type(body.get('hasMore')) is bool, 'fusion_api', 'Malformed target lookup page.')
    require(body['hasMore'] is False, 'incomplete', 'Target lookup is incomplete; narrow the selector before continuing.')
    require(len(body['items']) > 0, 'absent_or_inaccessible', 'No accessible exact match. Confirm the number/ID and administrator access; global absence is unverified.')
    require(len(body['items']) == 1, 'ambiguous', 'Multiple targets matched. Provide one exact recommendation ID; no record was selected.')
    selected = normalize(body['items'][0], scope['origin'])
    require(all(selected['record'].get(k) == v for k, v in selector.items()),
            'conflicting_selector', 'The target conflicts with supplied identity or cross-checks; correct the request.')
    direct = normalize(reads.get(selected['canonical']), scope['origin'])
    require(direct == selected, 'target_changed', 'The exact record changed during resolution; refresh target selection.')
    require(principal(reads) == scope['principal'], 'auth_authz', 'Signed-in principal changed during target resolution.')
    finished = now()
    require(0 <= (finished - started).total_seconds() <= 60, 'process_timeout', 'Target-resolution freshness window expired; repeat reads only.')
    snapshot = {'scope': deepcopy(scope), 'selector': deepcopy(selector), 'inputFingerprint': I.digest(selector),
                'metadataFingerprint': metadata_fingerprint, 'observedAt': finished.isoformat(),
                'sourceReference': 'Core GET exact finder + canonical item + selfDetails', **direct}
    return {'status': 'resolved', 'snapshot': snapshot, 'snapshotFingerprint': I.digest(snapshot),
            'action': None, 'executionEnabled': False, 'withdrawalEligibilityVerified': False,
            'evidenceStatus': 'reader_observed'}


def validate_snapshot(result, selector, scope, *, now):
    """Detect stale/drifting candidate context before a later workflow handoff."""
    require(intake(selector)['status'] == 'ready_for_target_read', 'input_validation', 'Exact target required.')
    scope_check(scope)
    require(result.get('status') == 'resolved' and isinstance(result.get('snapshot'), dict),
            'input_validation', 'No resolved target snapshot.')
    snap = result['snapshot']
    require(I.digest(snap) == result.get('snapshotFingerprint') and snap.get('scope') == scope
            and snap.get('selector') == selector and snap.get('inputFingerprint') == I.digest(selector),
            'scope_mismatch', 'Snapshot, principal, environment or requested target changed.')
    require(0 <= (stamp(now) - stamp(snap.get('observedAt'))).total_seconds() <= 60,
            'stale_snapshot', 'Target snapshot expired; refresh the exact read.')
    return deepcopy(snap)


def resolve_many(reads, requests, scope, *, now=clock):
    """Bounded explicit target list; keep failures and duplicate source keys visible."""
    require(isinstance(requests, list) and 1 <= len(requests) <= 10,
            'input_validation', 'Provide one to ten explicit withdrawal targets; no open-ended selection.')
    keys = set()
    for request in requests:
        require(isinstance(request, dict) and set(request) == {'requestKey', 'selector'}
                and text(request['requestKey']) and request['requestKey'] not in keys,
                'input_validation', 'Every target requires a unique request key and selector.')
        keys.add(request['requestKey'])
    results, targets = [], {}
    for request in requests:
        try:
            result = resolve(reads, request['selector'], scope, now=now)
        except TargetError as exc:
            result = {'status': 'blocked', 'failureClass': exc.code, 'message': str(exc), 'action': None}
        row = {'requestKey': request['requestKey'], **result}
        results.append(row)
        if result['status'] != 'resolved':
            continue
        snap = result['snapshot']
        ident = snap['record']['recommendationId']
        if ident in targets:
            previous = targets[ident]
            old = previous['snapshot']
            if previous['status'] != 'resolved' or any(old[k] != snap[k] for k in ('record', 'etag', 'canonical', 'scope', 'metadataFingerprint')):
                for source in results:
                    if source.get('snapshot', {}).get('record', {}).get('recommendationId') == ident:
                        source.update(status='blocked', failureClass='target_changed',
                                      message='Repeated target has conflicting observations; refresh all its rows.')
            elif previous['status'] == 'resolved':
                row.update(status='duplicate', duplicateOf=previous['requestKey'])
        else:
            targets[ident] = row
    # Earlier rows must still be fresh when the complete bounded list is handed off.
    finished = now().isoformat()
    for row in results:
        if row['status'] in ('resolved', 'duplicate'):
            try:
                validate_snapshot({**row, 'status': 'resolved'}, row['snapshot']['selector'], scope, now=finished)
            except TargetError as exc:
                row.update(status='blocked', failureClass=exc.code, message=str(exc))
    for row in results:
        if row['status'] == 'duplicate' and not any(r['requestKey'] == row['duplicateOf'] and r['status'] == 'resolved' for r in results):
            row.update(status='blocked', failureClass='stale_snapshot', message='Original target row is no longer resolved.')
    return {'status': 'targets_resolved' if all(r['status'] in ('resolved', 'duplicate') for r in results) else 'incomplete',
            'results': results, 'targetCount': sum(r['status'] == 'resolved' for r in results),
            'duplicateCount': sum(r['status'] == 'duplicate' for r in results),
            'action': None, 'executionEnabled': False}


def summary(result):
    """No identities, usernames, URLs, business text or ETags in durable output."""
    out = {k: result[k] for k in ('status', 'question', 'executionEnabled', 'withdrawalEligibilityVerified',
                                'evidenceStatus', 'snapshotFingerprint') if k in result}
    out['action'] = None
    if result.get('status') == 'resolved':
        out.update(targetCount=1, observedAt=result['snapshot']['observedAt'],
                   recordFingerprint=I.digest(result['snapshot']['record']),
                   versionObserved=True, canonicalReadMatched=True)
    return out


class CoreReads:
    """GET-only adapter to the unchanged Core CLI; keeps response data in memory."""
    def __init__(self, properties, environment, expected_origin, *, run=subprocess.run):
        self.root = next(p for p in Path(__file__).resolve().parents if (p/'schemas/skill-manifest.schema.json').exists())
        self.properties = Path(properties).resolve()
        self.environment, self.origin, self.run = environment, origin(expected_origin), run
        self.check_target()

    def check_target(self):
        selected = {}
        for line in self.properties.read_text().splitlines():
            if '=' in line and not line.lstrip().startswith('#'):
                key, value = line.split('=', 1)
                learning_security.checked_properties({key.strip(): value.strip()})
                if key.strip() in ('environment', 'restBaseUrl'):
                    selected[key.strip()] = value.strip()
        require(selected.get('environment') == self.environment and origin(selected.get('restBaseUrl')) == self.origin,
                'scope_mismatch', 'Configured environment differs from the approved target.')

    def get(self, path, query=None):
        self.check_target()
        if path not in (SELF, PATH, PATH+'/describe'):
            path = canonical(path, self.origin)
        if path == PATH:
            require(isinstance(query, dict) and set(query) == {'finder', 'limit', 'offset'}
                    and query['limit'] == '2' and query['offset'] == '0'
                    and re.fullmatch(r'(findByRecommendationNumber;recommendationNumber=[A-Za-z0-9][A-Za-z0-9_.-]{0,149}|PrimaryKey;recommendationId=[1-9][0-9]{0,17})', query['finder']),
                    'input_validation', 'Unbounded or unqualified target lookup rejected.')
        elif path == SELF:
            require(query == {'fields': 'Username', 'onlyData': 'true', 'limit': '2', 'offset': '0'},
                    'input_validation', 'Only the current-principal projection is selected.')
        else:
            require(not query, 'input_validation', 'No additional query parameters selected.')
        cmd = [sys.executable, '-B', str(self.root/'core/fusion-api/rest-api-client/scripts/fusion_rest_client.py'),
               path, '--method', 'GET', '--properties', str(self.properties), '--header', 'REST-Framework-Version=9',
               '--timeout', '30', '--callback-timeout', '60']
        for k, v in (query or {}).items():
            cmd += ['--query', k+'='+v]
        try:
            result = self.run(cmd, capture_output=True, text=True, timeout=100)
        except subprocess.TimeoutExpired:
            raise TargetError('process_timeout', 'Core GET timed out; no target selected.') from None
        if result.returncode:
            error = result.stderr or ''
            code = ('auth_authz' if any(v in error for v in ('401', '403', 'OAuth', 'callback', 'token'))
                    else 'fusion_api' if re.search(r'\b[45][0-9]{2}\b', error) else 'transport_environment')
            raise TargetError(code, 'Core GET failed; a denied or failed request is not an empty result.')
        try:
            # Core login may precede the pretty JSON with a banner. Never emit it.
            start = re.search(r'^\{', result.stdout, re.MULTILINE)
            require(start is not None, 'fusion_api', 'Core returned no JSON object.')
            body = json.loads(result.stdout[start.start():])
            require(isinstance(body, dict), 'fusion_api', 'Core returned an invalid response shape.')
            return body
        except (ValueError, TypeError):
            raise TargetError('fusion_api', 'Core response was not valid JSON; raw response suppressed.') from None


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--input', required=True, help='Local JSON selector; contains no credentials.')
    p.add_argument('--dry-run', action='store_true', required=True, help='Local target intake only; no external reads.')
    args = p.parse_args()
    try:
        result = intake(json.loads(Path(args.input).read_text()))
        print(json.dumps(result, indent=2))
        return 0
    except (TargetError, OSError, ValueError) as exc:
        print(json.dumps({'status': 'blocked', 'failureClass': getattr(exc, 'code', 'input_validation'),
                          'message': str(exc) if isinstance(exc, TargetError) else 'Invalid local input.', 'action': None}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
