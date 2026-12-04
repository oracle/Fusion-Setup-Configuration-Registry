#!/usr/bin/env python3
"""Local compatibility and reference-capture handoff; performs no network calls."""
import argparse
from datetime import datetime, timezone
from pathlib import Path
import re
import json
import fsm_task_adapter as adapter
from prepare_issuer_inputs import read_json
from issuer_validation import check_inputs, records, design_digest, origin, digest, timestamp

# Resource API version is independent of Fusion quarterly release. A changed
# resource contract needs a reviewed adapter update, not blind URL substitution.
API = '/crmRestApi/resources/11.13.18.05/'
UNRESOLVED = ['global-site-ownership', 'country-address-requiredness', 'tenant-geography',
              'FSM-field-length-units', 'module-and-create-status', 'identity-and-read-visibility']


def compatibility(contract, template_path, baseline_path, target):
    if not isinstance(target, dict) or set(target) != {'environment', 'baseUrl', 'exportEnvironment', 'release'}:
        raise ValueError('Target must contain exactly environment, baseUrl, exportEnvironment and release; credentials belong to core authentication.')
    if any(not isinstance(v, str) or not v.strip() or v != v.strip() for v in target.values()):
        raise ValueError('Target values must be nonblank, unpadded strings.')
    origin(target['baseUrl'])
    template = adapter._read_package(template_path, contract)
    baseline = adapter._read_package(baseline_path, contract)
    adapter._validate_source_pair(contract, template, baseline)
    errors = []
    if baseline.metadata['ProcessEnv'] != target['exportEnvironment']:
        errors.append('Export environment does not match the independently verified target export identity.')
    if baseline.metadata['ProcessRelease'] != target['release']:
        errors.append('Export release does not match the independently verified target release.')
    expected = contract['package']['schemaFingerprint']
    fingerprints = {n: adapter._schema_fingerprint(contract, p) for n, p in [('template', template), ('baseline', baseline)]}
    if any(v != expected for v in fingerprints.values()):
        errors.append('Schema drift: requalify member names, node paths, headers and types before building a candidate.')
    return {'status': 'BLOCKED' if errors else 'PASS', 'scope': 'package-compatibility-only',
            'target': target, 'templateSha256': template.archive_sha256,
            'baselineSha256': baseline.archive_sha256, 'schemaFingerprints': fingerprints,
            'errors': errors, 'submissionReady': False, 'approvalGranted': False,
            'qualification': 'Matching schema permits offline generation only; it does not prove importer semantics or tenant readiness.'}


def read_plan(design, environment, base_url):
    if check_inputs(design)['status'] != 'PASS':
        raise ValueError('Input design must pass check_issuer_inputs.py first.')
    if not isinstance(environment, str) or not environment.strip() or environment != environment.strip():
        raise ValueError('A nonblank unpadded environment is required.')
    base_url = origin(base_url)
    requests, blocked = [], []
    for category, field, endpoint, keys in [
        ('parties', 'PartyNumber', 'hubOrganizations', sorted({r['PartyNumber'] for r in records(design)})),
        ('countries', 'TerritoryCode', 'fndTerritories', sorted({r['Country'] for r in records(design)}))]:
        for key in keys:
            # Do not invent escaping rules for the Fusion q expression grammar.
            if not re.fullmatch(r'[A-Za-z0-9_.:-]+', key):
                blocked.append({'category': category, 'key': key, 'reason': 'Identifier needs a source-qualified query escaping contract; no lookup emitted.'})
                continue
            query = {'q': f"{field}='{key}'", 'onlyData': 'true', 'limit': '100', 'offset': '0'}
            requests.append({'category': category, 'key': key, 'method': 'GET', 'endpoint': API+endpoint, 'query': query})
    result = {'status': 'BLOCKED' if blocked else 'PASS', 'scope': 'partial-read-plan',
              'environment': environment, 'baseUrl': base_url, 'designSha256': design_digest(design),
              'executionOwner': 'core.fusion-api.rest-api-client', 'requests': requests,
              'blockedRequests': blocked, 'unresolvedChecks': list(UNRESOLVED),
              'submissionReady': False, 'approvalGranted': False}
    result['planSha256'] = digest(result)
    return result


def normalize_captures(design, environment, base_url, captures, max_age_seconds=3600, now=None):
    """Convert audited core GET pages; never manufacture absence or visibility."""
    plan = read_plan(design, environment, base_url)
    if plan['status'] != 'PASS':
        raise ValueError('Resolve blocked lookup identifiers before collecting evidence.')
    if not isinstance(captures, dict) or set(captures) != {'planSha256', 'pages'} or captures['planSha256'] != plan['planSha256']:
        raise ValueError('Capture must bind exactly this plan and contain only planSha256 and pages.')
    if not isinstance(captures['pages'], list):
        raise ValueError('Captured pages must be an array.')
    if type(max_age_seconds) is not int or not 1 <= max_age_seconds <= 86400:
        raise ValueError('Freshness window must be 1..86400 seconds.')
    now = now or datetime.now(timezone.utc)
    pending = list(captures['pages']); rows = {'parties': [], 'countries': []}; sources = []; times = []
    for request in plan['requests']:
        offset = 0
        while True:
            expected = dict(request, query=dict(request['query'], offset=str(offset)))
            matches = [p for p in pending if isinstance(p, dict) and p.get('request') == expected]
            if len(matches) != 1:
                raise ValueError('Exactly one capture is required for each planned request/page; missing, duplicate or incomplete pages cannot prove absence.')
            page = matches[0]; pending.remove(page)
            if page.get('environment') != environment or page.get('baseUrl') != plan['baseUrl'] or type(page.get('httpStatus')) is not int or page['httpStatus'] != 200:
                raise ValueError('Capture target or HTTP status mismatch; unauthorized/error responses cannot prove absence.')
            if not isinstance(page.get('sourceRef'), str) or not page['sourceRef'].strip():
                raise ValueError('A core audit sourceRef is required for every page.')
            captured = timestamp(page.get('capturedAt')); age = (now - captured).total_seconds()
            if age < -60 or age > max_age_seconds: raise ValueError('Captured page is stale or future-dated.')
            body = page.get('response')
            if not isinstance(body, dict) or not isinstance(body.get('items'), list) or not all(isinstance(i, dict) for i in body['items']):
                raise ValueError('Malformed response collection.')
            if type(body.get('count')) is not int or body['count'] != len(body['items']) or type(body.get('offset')) is not int or body['offset'] != offset or type(body.get('hasMore')) is not bool:
                raise ValueError('Invalid response pagination; count, offset and hasMore are required.')
            for item in body['items']:
                if request['category'] == 'parties':
                    if item.get('PartyNumber') != request['key']: raise ValueError('Out-of-scope or masked party identity.')
                    rows['parties'].append({'PartyNumber': item['PartyNumber']})
                else:
                    if item.get('TerritoryCode') != request['key']: raise ValueError('Out-of-scope or masked territory identity.')
                    if item.get('EnabledFlag') not in ('Y', 'N') or item.get('ObsoleteFlag') not in ('Y', 'N'):
                        raise ValueError('Territory enabled/obsolete flags are missing or unrecognized.')
                    rows['countries'].append({'Country': item['TerritoryCode'], 'enabled': item['EnabledFlag'] == 'Y' and item['ObsoleteFlag'] == 'N'})
            sources.append(page['sourceRef']); times.append(captured)
            if not body['hasMore']: break
            if not body['count']: raise ValueError('Empty nonterminal page cannot advance pagination.')
            offset += body['count']
    if pending: raise ValueError('Unexpected or duplicate captures remain outside the exact plan.')
    result = {'status': 'INCOMPLETE', 'environment': environment, 'baseUrl': plan['baseUrl'],
              'designSha256': plan['designSha256'], 'capturedAt': min(times).isoformat(),
              'planSha256': plan['planSha256'], 'sourceRefs': sources, 'unresolvedChecks': list(UNRESOLVED),
              'submissionReady': False, 'approvalGranted': False}
    for category, items in rows.items():
        result[category] = {'scope': sorted({r['key'] for r in plan['requests'] if r['category'] == category}),
                            'complete': True, 'visibilityConfirmed': False,
                            'sourceRef': 'core-capture-plan:' + plan['planSha256'],
                            'pages': [{'items': items, 'offset': 0, 'count': len(items), 'hasMore': False}]}
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest='command', required=True)
    c = sub.add_parser('compatibility'); c.add_argument('--contract', type=Path, default=Path(__file__).resolve().parents[1]/'e2e-adapter.json')
    for field in ('template', 'baseline', 'target'): c.add_argument('--'+field, type=Path, required=True)
    for name in ('read-plan', 'normalize-captures'):
        s = sub.add_parser(name); s.add_argument('--blueprint', type=Path, required=True); s.add_argument('--environment', required=True); s.add_argument('--base-url', required=True)
        if name == 'normalize-captures':
            s.add_argument('--captures', type=Path, required=True); s.add_argument('--max-age-seconds', type=int, default=3600)
    for parser in (c, *[x for x in sub.choices.values() if x is not c]):
        parser.add_argument('--report', type=Path); parser.add_argument('--dry-run', action='store_true', help='Local evaluation only; do not write a report.')
    args = p.parse_args()
    try:
        if args.command == 'compatibility': result = compatibility(adapter._load_contract(args.contract), args.template, args.baseline, read_json(args.target))
        elif args.command == 'read-plan': result = read_plan(read_json(args.blueprint), args.environment, args.base_url)
        else: result = normalize_captures(read_json(args.blueprint), args.environment, args.base_url, read_json(args.captures), args.max_age_seconds)
        if args.report and not args.dry_run:
            with args.report.open('x', encoding='utf-8') as f: f.write(json.dumps(result, indent=2)+'\n')
    except (ValueError, TypeError, KeyError, OSError, adapter.AdapterError) as exc:
        result = {'status': 'BLOCKED', 'stage': args.command, 'failureClass': 'input validation', 'errors': [str(exc)], 'submissionReady': False, 'approvalGranted': False}
    print(json.dumps(result, indent=2))
    return 0 if result['status'] == 'PASS' else 2


if __name__ == '__main__': raise SystemExit(main())
