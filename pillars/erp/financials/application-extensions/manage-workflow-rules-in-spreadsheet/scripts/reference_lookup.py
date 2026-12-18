#!/usr/bin/env python3
"""Resolve declared SRC business references through read-only core Fusion REST."""
import argparse
from datetime import date, datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

from runtime_safety import import_helper, write_artifact, reject_links
import workflow_selection
import policy_workflow

ROOT = Path(__file__).resolve().parents[6]
CONTRACT = ROOT / 'pillars/erp/project-financial-management/project-costing-base/references/workflows/labor-schedule-cost-distribution-derivation/reference-lookups.json'


class LookupFailure(ValueError):
    def __init__(self, message, failure_class='input_validation', **details):
        super().__init__(message)
        self.details = dict(message=message, failure_class=failure_class, **details)


def literal(value):
    if not isinstance(value, str) or not value.strip() or value != value.strip() or any(ord(c) < 32 for c in value):
        raise LookupFailure('Reference names require nonempty text without control characters')
    return "'" + value.replace("'", "''") + "'"


def build_plan(profile, organization_name, expenditure_type_name, effective_date, environment, origin):
    selected = workflow_selection.load_profile(profile)
    if (selected['workflowName'] != 'PrjPjcLaborDistTxnDrv'
            or Path(profile).resolve() != CONTRACT.parent):
        raise LookupFailure('No registered business-reference lookup contract for this workflow', 'catalog_or_metadata_mismatch')
    day = date.fromisoformat(effective_date).isoformat()
    contract_bytes = reject_links(CONTRACT).read_bytes()
    declarations = json.loads(contract_bytes)
    if declarations.get('workflowCode') != selected['workflowName']:
        raise LookupFailure('Reference contract workflow identity mismatch', 'catalog_or_metadata_mismatch')
    names = {'organization': organization_name, 'expenditureType': expenditure_type_name}
    requests = []
    for item in declarations['lookups']:
        query = {**item.get('query', {}), 'q': item['nameField'] + '=' + literal(names[item['key']])}
        if item.get('classification'):
            query['q'] += ";ClassificationCode=" + literal(item['classification'])
        if item.get('effectiveDateParameter'):
            query[item['effectiveDateParameter']] = day
        query.update(onlyData='true', fields=','.join(item['fields']), limit='100')
        requests.append({**item, 'name': names[item['key']], 'query': query})
    return {'workflowCode': selected['workflowName'], 'fsmTaskCode': selected['fsmTaskCode'],
            'environment': environment, 'origin': origin, 'effectiveDate': day,
            'contractSha256': hashlib.sha256(contract_bytes).hexdigest(), 'requests': requests}


def collect(get, spec, receipts):
    rows, offset, fingerprints = [], 0, set()
    for _ in range(100):
        query = {**spec['query'], 'offset': str(offset)}
        body, status = get(spec['endpoint'], query)
        if not isinstance(body, dict) or not isinstance(body.get('items'), list):
            raise LookupFailure('Lookup response is not a collection', 'fusion_api_error')
        items = body['items']
        if (type(body.get('hasMore')) is not bool or type(body.get('count')) is not int
                or body['count'] != len(items) or body.get('offset', offset) != offset
                or any(not isinstance(row, dict) for row in items)):
            raise LookupFailure('Lookup pagination is incomplete or inconsistent', 'fusion_api_error')
        projected = [{k: row.get(k) for k in spec['fields']} for row in items]
        digest = hashlib.sha256(json.dumps(projected, sort_keys=True).encode()).hexdigest()
        receipts.append({'key': spec['key'], 'endpoint': spec['endpoint'], 'query': query,
                         'httpStatus': status, 'count': len(items), 'hasMore': body['hasMore'],
                         'rows': projected, 'responseSha256': digest})
        if digest in fingerprints and items:
            raise LookupFailure('Lookup repeated a page; completeness is unverified', 'fusion_api_error')
        fingerprints.add(digest)
        rows.extend(projected)
        if not body['hasMore']:
            return rows
        if not items:
            raise LookupFailure('Lookup returned an empty nonterminal page', 'fusion_api_error')
        offset += len(items)
    raise LookupFailure('Lookup exceeded the bounded pagination limit', 'process_timeout')


def unique_reference(rows, spec, day):
    matches = {}
    for row in rows:
        # Do not trust server-side filters or select an arbitrary first match.
        if row.get(spec['nameField']) != spec['name']:
            raise LookupFailure('Lookup returned a name outside the exact requested filter', 'fusion_api_error')
        if spec.get('classification') and row.get('ClassificationCode') != spec['classification']:
            raise LookupFailure('Lookup returned the wrong organization classification', 'fusion_api_error')
        identifier = row.get(spec['idField'])
        if isinstance(identifier, bool) or not re.fullmatch(r'[1-9][0-9]*', str(identifier)):
            raise LookupFailure('Lookup returned an invalid or missing identifier', 'fusion_api_error')
        start, end = row.get(spec['startField']), row.get(spec['endField'])
        try:
            if not start:
                raise ValueError()
            active = date.fromisoformat(start) <= day and (end is None or date.fromisoformat(end) >= day)
        except (TypeError, ValueError):
            raise LookupFailure('Lookup effective dates are missing or malformed', 'fusion_api_error') from None
        if not active:
            raise LookupFailure('Requested reference is not effective on the selected date')
        matches[str(identifier)] = row
    if len(matches) != 1:
        raise LookupFailure('Reference is missing or ambiguous in the visible target data', distinctMatches=len(matches))
    identifier, row = next(iter(matches.items()))
    return {'displayName': row[spec['nameField']], 'storedValue': identifier,
            'valueType': 'String', 'effectiveStartDate': row[spec['startField']],
            'effectiveEndDate': row[spec['endField']]}


def resolve(plan, get):
    result = {k: plan[k] for k in ('workflowCode', 'fsmTaskCode', 'environment', 'origin', 'effectiveDate', 'contractSha256')}
    result.update(observedAt=datetime.now(timezone.utc).isoformat(), bindings={}, receipts=[], errors=[],
                  nativeSpreadsheetImportVerified=False, deploymentReady=False)
    for spec in plan['requests']:
        try:
            result['bindings'][spec['key']] = unique_reference(
                collect(get, spec, result['receipts']), spec, date.fromisoformat(plan['effectiveDate']))
        except LookupFailure as exc:
            result['errors'].append({'key': spec['key'], **exc.details})
    result['status'] = 'resolved' if not result['errors'] else 'blocked'
    return result


def core_getter(props, *, no_open_browser=False):
    rest = import_helper('rest_client_common', ROOT / 'core/fusion-api/rest-api-client/scripts/rest_client_common.py')
    auth = rest.props_with_scope_property(props, 'scope')
    args = argparse.Namespace(access_token=None, redirect_url=None, auth_code=None, open_browser=not no_open_browser,
                              callback_timeout=300, token_cache='auto', force_login=False)
    token = None
    refreshed = False

    def get(endpoint, query):
        nonlocal token, refreshed
        url = rest.build_url(auth, endpoint, query)
        stage = 'authentication'
        try:
            if token is None:
                token = rest.get_token(auth, args)
            stage = 'request'
            try:
                raw, _, status = rest.request_bytes(auth, url, method='GET', access_token=token,
                                                    headers={}, json_body=None, timeout=60)
            except rest.FusionHttpError as exc:
                if exc.status_code not in (401, 403) or refreshed:
                    raise
                refreshed = True
                stage = 'authentication'
                token = rest.get_token(auth, args, force_login=True)
                stage = 'request'
                raw, _, status = rest.request_bytes(auth, url, method='GET', access_token=token,
                                                    headers={}, json_body=None, timeout=60)
            return json.loads(raw), status
        except rest.FusionHttpError as exc:
            category = ('auth_expired_or_invalid' if exc.status_code == 401 else
                        'authorization_or_privilege' if exc.status_code == 403 else 'fusion_api_error')
            raise LookupFailure('Read-only reference request failed', category, httpStatus=exc.status_code) from None
        except (ValueError, RuntimeError, OSError) as exc:
            raise LookupFailure('Core authentication or transport failed',
                                'auth_expired_or_invalid' if stage == 'authentication' else 'transport_or_environment',
                                stage=stage, errorType=type(exc).__name__) from None
    return get


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile', type=Path, required=True)
    parser.add_argument('--organization-name', required=True)
    parser.add_argument('--expenditure-type-name', required=True)
    parser.add_argument('--effective-date', required=True)
    parser.add_argument('--expected-environment', required=True)
    parser.add_argument('--expected-origin', required=True)
    parser.add_argument('--project-root', type=Path, required=True)
    parser.add_argument('--output-dir', type=Path, required=True)
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--no-open-browser', action='store_true')
    args = parser.parse_args()
    try:
        output = policy_workflow.output_destination(args.output_dir, project_root=args.project_root)
        rest = import_helper('rest_client_common', ROOT / 'core/fusion-api/rest-api-client/scripts/rest_client_common.py')
        props = rest.read_properties(rest.DEFAULT_PROPERTIES_PATH)
        rest.require_props(props, ['environment', 'restBaseUrl', 'scope'])
        url = urlsplit(rest.build_url(props, '/', {}))
        origin = url.scheme + '://' + url.netloc
        if props['environment'] != args.expected_environment or origin != args.expected_origin:
            raise LookupFailure('Configured environment differs from the selected project target')
        plan = build_plan(args.profile, args.organization_name, args.expenditure_type_name,
                          args.effective_date, props['environment'], origin)
        if args.dry_run:
            print(json.dumps({'status': 'dry-run', 'method': 'GET', 'plan': plan}, indent=2))
            return 0
        output.mkdir(parents=True)
        write_artifact(output / 'lookup-plan.json', json.dumps(plan, indent=2) + '\n')
        result = resolve(plan, core_getter(props, no_open_browser=args.no_open_browser))
        write_artifact(output / 'reference-bindings.json', json.dumps(result, indent=2) + '\n')
        print(json.dumps({'status': result['status'], 'resolvedReferences': list(result['bindings']),
                          'errors': result['errors'], 'projectRegistrationRequired': True}))
        return 0 if result['status'] == 'resolved' else 2
    except (ValueError, OSError):
        print(json.dumps({'status': 'blocked', 'failure_class': 'input_validation',
                          'message': 'Reference preflight failed; verify profile, target, date and fresh project artifact path'}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
