#!/usr/bin/env python3
"""Check exact effective privileges using an owner-verified read-only provider.

Provider contracts belong in references/providers.json, never in workbook data.
An unconfigured provider is blocked, not a denied or successful grant check.
"""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

import argparse
import hashlib
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlsplit, unquote

SKILL = Path(__file__).resolve().parents[1]
ROOT = next(p for p in SKILL.parents if (p / 'core/auth/fusionEnv.properties').is_file())
sys.path.insert(0, str(ROOT / 'core/auth/fusion-oauth-authentication/scripts'))
from fusion_auth import read_properties
from learning_rest_response import parse_core_json


class AccessError(ValueError):
    def __init__(self, failure_class, message):
        super().__init__(message)
        self.failure_class = failure_class


def pointer(document, path):
    if path == '':
        return document
    if not isinstance(path, str) or not path.startswith('/'):
        raise AccessError('catalog mismatch', 'Invalid provider response pointer')
    try:
        for segment in path[1:].split('/'):
            segment = segment.replace('~1', '/').replace('~0', '~')
            document = document[int(segment)] if isinstance(document, list) else document[segment]
        return document
    except (KeyError, IndexError, TypeError, ValueError):
        raise AccessError('Fusion API', 'Required provider evidence is missing') from None


def origin(url):
    try:
        parsed = urlsplit(url)
        if parsed.scheme != 'https' or not parsed.hostname or parsed.username or parsed.password or parsed.query or parsed.fragment:
            raise ValueError()
        return (parsed.hostname.lower(), parsed.port or 443)
    except ValueError:
        raise AccessError('input validation', 'Expected a trusted HTTPS target origin') from None


def validate_provider(provider, host):
    required = {'origin', 'service', 'identityEndpoint', 'identityPointer', 'decisionEndpoint',
                'principalPointer', 'decisionsPointer', 'privilegePointer', 'grantedPointer',
                'evaluatedAtPointer', 'privilegeQueryParameter', 'contractReference', 'verifiedBy'}
    if set(provider) != required:
        raise AccessError('catalog mismatch', 'Provider contract is incomplete or has unknown fields')
    if origin(provider['origin']) != origin(host) or urlsplit(provider['origin']).path not in ('', '/'):
        raise AccessError('catalog mismatch', 'Provider is not bound to the configured environment')
    if provider['service'] not in ('standard', 'fusion-common'):
        raise AccessError('catalog mismatch', 'Unsupported provider service')
    if not provider['verifiedBy'] or not provider['contractReference']:
        raise AccessError('catalog mismatch', 'Owner-verified effective-grant contract required')
    if not re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', provider['privilegeQueryParameter']):
        raise AccessError('catalog mismatch', 'Invalid privilege query parameter')
    for name in ('identityEndpoint', 'decisionEndpoint'):
        path = provider[name]
        parsed = urlsplit(path)
        decoded = unquote(parsed.path)
        if (not path.startswith('/') or path.startswith('//') or parsed.scheme or parsed.netloc
                or parsed.query or parsed.fragment or '\\' in decoded or '..' in decoded.split('/')
                or any(ord(c) < 32 for c in path)):
            raise AccessError('catalog mismatch', 'Provider must use fixed relative read-only endpoints')
        if path.startswith('/api/fusion-common/') != (provider['service'] == 'fusion-common'):
            raise AccessError('catalog mismatch', 'Provider service and endpoint do not match')
    for name in ('identityPointer', 'principalPointer', 'decisionsPointer', 'privilegePointer',
                 'grantedPointer', 'evaluatedAtPointer'):
        if not isinstance(provider[name], str) or not provider[name].startswith('/'):
            raise AccessError('catalog mismatch', 'Provider response mapping is incomplete')


def core_get(provider, path, privileges=None):
    if origin(learning_security.checked_properties(read_properties(ROOT / 'core/auth/fusionEnv.properties'))['restBaseUrl']) != origin(provider['origin']):
        raise AccessError('auth/authz', 'Configured environment changed during access checking')
    command = [sys.executable, '-B', str(ROOT / 'core/fusion-api/rest-api-client/scripts/fusion_rest_client.py'),
               path, '--method', 'GET', '--raw', '--timeout', '30']
    if provider['service'] != 'standard':
        command += ['--service', provider['service']]
    if privileges:
        command += ['--query', provider['privilegeQueryParameter'] + '=' + ','.join(privileges)]
    try:
        result = subprocess.run(command, text=True, capture_output=True, timeout=360)
    except subprocess.TimeoutExpired:
        raise AccessError('process timeout', 'Core access read timed out; no update was attempted') from None
    if result.returncode:
        # Never echo raw service errors, tokens, callback URLs or response bodies.
        raise AccessError('transport/environment', 'Core access read failed; use Core authentication diagnostics')
    if origin(learning_security.checked_properties(read_properties(ROOT / 'core/auth/fusionEnv.properties'))['restBaseUrl']) != origin(provider['origin']):
        raise AccessError('auth/authz', 'Configured environment changed during access checking')
    try:
        return parse_core_json(result.stdout)
    except ValueError:
        raise AccessError('Fusion API', 'Provider did not return a JSON access decision') from None


def check(provider, host, privileges, reader=core_get, now=None):
    validate_provider(provider, host)
    if not privileges or any(not re.fullmatch(r'[A-Z][A-Z0-9_]*', p) for p in privileges):
        raise AccessError('input validation', 'Exact required privilege codes must be supplied')
    required = sorted(set(privileges))
    principal = pointer(reader(provider, provider['identityEndpoint']), provider['identityPointer'])
    if not isinstance(principal, str) or not principal.strip():
        raise AccessError('auth/authz', 'Authenticated principal is unresolved')
    response = reader(provider, provider['decisionEndpoint'], required)
    if pointer(response, provider['principalPointer']) != principal:
        raise AccessError('auth/authz', 'Privilege decision belongs to a different principal')
    checked_at = now or datetime.now(timezone.utc)
    try:
        evaluated = datetime.fromisoformat(pointer(response, provider['evaluatedAtPointer']).replace('Z', '+00:00'))
        if evaluated.tzinfo is None or not 0 <= (checked_at - evaluated).total_seconds() <= 60:
            raise ValueError()
    except (ValueError, TypeError, AttributeError):
        raise AccessError('auth/authz', 'Privilege decision is stale or lacks an authoritative evaluation time') from None
    decisions = pointer(response, provider['decisionsPointer'])
    if not isinstance(decisions, list):
        raise AccessError('Fusion API', 'Expected explicit privilege decisions')
    found = {}
    for decision in decisions:
        code = pointer(decision, provider['privilegePointer'])
        granted = pointer(decision, provider['grantedPointer'])
        if not isinstance(code, str) or code in found or type(granted) is not bool:
            raise AccessError('Fusion API', 'Ambiguous or non-Boolean privilege decision')
        found[code] = granted
    if set(found) != set(required):
        raise AccessError('Fusion API', 'Provider did not return exactly the requested privilege decisions')
    return {'status': 'passed' if all(found.values()) else 'denied', 'environmentOrigin': provider['origin'],
            'principalFingerprint': hashlib.sha256(principal.encode()).hexdigest(),
            'checkedAt': checked_at.isoformat(), 'evaluatedAt': evaluated.isoformat(),
            'privileges': found, 'externalMutation': False}


def permission_requests(permissions):
    """One stripe and one action per decision avoids response stripe ambiguity."""
    if not permissions:
        raise AccessError('input validation', 'At least one exact resource permission is required')
    requests, results, stripes = [], [], set()
    for value in permissions:
        match = re.fullmatch(r'([a-z][a-z0-9_-]*)::([A-Za-z][A-Za-z0-9_]*):([a-z][a-z0-9_]*):([A-Za-z][A-Za-z0-9_./-]*)', value)
        if not match:
            raise AccessError('input validation', 'Permission must be stripe::ResourceType:action:resource')
        stripe, resource_type, action, resource = match.groups()
        stripes.add(stripe)
        requests.append(f'{stripe}::type:{resource_type};name:{resource};actions:{action}')
        results.append(f'{resource_type}:{action}:{resource}')
    if len(stripes) != 1 or len(set(results)) != len(results):
        raise AccessError('input validation', 'Use unique permissions in a single security stripe per check')
    return requests, results


def acs_result(principal, response, expected):
    if not isinstance(principal, str) or not principal.strip():
        raise AccessError('auth/authz', 'Authenticated principal is unresolved')
    if not isinstance(response, dict) or not isinstance(response.get('userId'), str) or response['userId'].casefold() != principal.casefold():
        raise AccessError('auth/authz', 'Access decision principal mismatch')
    granted = response.get('privileges')
    if (not isinstance(granted, list) or any(not isinstance(v, str) for v in granted)
            or len(set(granted)) != len(granted) or not set(granted) <= set(expected)):
        raise AccessError('Fusion API', 'Malformed or unexpected authorization result')
    decisions = {permission: permission in granted for permission in expected}
    return {'status': 'passed' if all(decisions.values()) else 'denied',
            'principalFingerprint': hashlib.sha256(principal.casefold().encode()).hexdigest(),
            'permissions': decisions, 'checkedAt': datetime.now(timezone.utc).isoformat(),
            'externalMutation': False}


def check_acs(props, permissions, dry_run=False):
    requests, expected = permission_requests(permissions)
    endpoint = props.get('roleAccessAuthorizationEndpoint') or '/fscmRestApi/mobileServices/atkRestAcs/authorization'
    parsed = urlsplit(endpoint)
    if (not endpoint.startswith('/') or endpoint.startswith('//') or parsed.query or parsed.fragment
            or not parsed.path.endswith('/mobileServices/atkRestAcs/authorization')
            or '..' in unquote(endpoint).split('/') or '\\' in unquote(endpoint)
            or any(ord(c) < 32 for c in endpoint)):
        raise AccessError('catalog mismatch', 'Verified deployment binding roleAccessAuthorizationEndpoint is missing or invalid')
    host = props['restBaseUrl']
    origin(host)
    if dry_run:
        return {'status': 'contract_validated', 'accessVerified': False, 'externalCalls': False,
                'endpoint': endpoint, 'permissions': expected}
    provider = {'origin': host, 'service': 'standard'}
    self_details = core_get(provider, '/hcmRestApi/resources/11.13.18.05/selfDetails?fields=Username')
    rows = self_details.get('items')
    if not isinstance(rows, list) or len(rows) != 1 or self_details.get('hasMore') is not False:
        raise AccessError('auth/authz', 'Expected one unambiguous current-user identity')
    principal = rows[0].get('Username')
    if not isinstance(principal, str) or not principal.strip():
        raise AccessError('auth/authz', 'Authenticated principal is unresolved')
    # This POST evaluates authorization only. It does not update setup or grants.
    command = [sys.executable, '-B', str(ROOT / 'core/fusion-api/rest-api-client/scripts/fusion_rest_client.py'),
               endpoint, '--method', 'POST', '--raw', '--timeout', '30', '--body',
               json.dumps({'userId': principal, 'filterMask': ['privilege'], 'privilegeFilter': requests})]
    if origin(learning_security.checked_properties(read_properties(ROOT / 'core/auth/fusionEnv.properties'))['restBaseUrl']) != origin(host):
        raise AccessError('auth/authz', 'Configured environment changed during access checking')
    try:
        result = subprocess.run(command, text=True, capture_output=True, timeout=360)
    except subprocess.TimeoutExpired:
        raise AccessError('process timeout', 'Authorization evaluation timed out; no update was attempted') from None
    if result.returncode:
        raise AccessError('transport/environment', 'Authorization evaluation failed; no setup update was attempted')
    try:
        response = parse_core_json(result.stdout)
    except ValueError:
        raise AccessError('Fusion API', 'Authorization endpoint did not return JSON') from None
    if origin(learning_security.checked_properties(read_properties(ROOT / 'core/auth/fusionEnv.properties'))['restBaseUrl']) != origin(host):
        raise AccessError('auth/authz', 'Configured environment changed during access checking')
    # Bind again after a possible Core OAuth renewal, before returning evidence.
    again = core_get(provider, '/hcmRestApi/resources/11.13.18.05/selfDetails?fields=Username')
    if again.get('hasMore') is not False or len(again.get('items', [])) != 1 or again['items'][0].get('Username', '').casefold() != principal.casefold():
        raise AccessError('auth/authz', 'Authenticated principal changed during access checking')
    return {**acs_result(principal, response, expected), 'environmentOrigin': host, 'endpoint': endpoint}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--provider', required=True, help='Exact owner-verified registry provider name')
    parser.add_argument('--privilege', action='append', help='Exact code for a registered grant-decision provider')
    parser.add_argument('--permission', action='append', help='fusion-acs: stripe::ResourceType:action:resource')
    parser.add_argument('--dry-run', action='store_true', help='Validate contract only; no authentication or requests')
    args = parser.parse_args()
    try:
        props = learning_security.checked_properties(read_properties(ROOT / 'core/auth/fusionEnv.properties'))
        if args.provider == 'fusion-acs':
            if args.privilege:
                raise AccessError('input validation', 'fusion-acs evaluates resource permissions, not privilege-code labels')
            result = check_acs(props, args.permission, args.dry_run)
            print(json.dumps(result, indent=2))
            return 0 if result['status'] in ('passed', 'contract_validated') else 2
        if args.permission or not args.privilege:
            raise AccessError('input validation', 'Registered grant providers require --privilege')
        registry = json.loads((SKILL / 'references/providers.json').read_text())
        provider = registry['providers'].get(args.provider)
        if registry.get('schemaVersion') != 1 or not provider:
            raise AccessError('catalog mismatch', 'No verified access-decision provider is registered for this selection')
        validate_provider(provider, props['restBaseUrl'])
        if args.dry_run:
            result = {'status': 'contract_validated', 'accessVerified': False, 'externalCalls': False}
        else:
            result = check(provider, props['restBaseUrl'], args.privilege)
        print(json.dumps(result, indent=2))
        return 0 if result['status'] in ('passed', 'contract_validated') else 2
    except (AccessError, KeyError, OSError, ValueError) as exc:
        print(json.dumps({'status': 'blocked', 'failure_class': getattr(exc, 'failure_class', 'input validation'),
                          'message': str(exc) if isinstance(exc, AccessError) else 'Invalid access-check configuration',
                          'externalMutation': False}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
