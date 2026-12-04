#!/usr/bin/env python3
"""Offline Check assignment planner; writes require a qualified Data Loader contract.

The core REST client provides read-only qualification and readback. Data Loader
owns assignment preparation, preview, approval and submission; execution remains
blocked until its registered assignment contract is qualified.
"""
import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path
from urllib.parse import urlsplit

BASE = '/fscmRestApi/resources/11.13.18.05/paymentsExternalPayees'
FIELDS = ('ExternalPartyPaymentMethodsId', 'PayeeId', 'PaymentMethodCode', 'PrimaryIndicator', 'FromDate', 'ToDate')

class Blocked(ValueError):
    pass

def require(condition, message):
    if not condition:
        raise Blocked(message)

def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()

def identifier(value):
    require(type(value) is int and value > 0, 'Expected a positive integer identity')
    return value

def collection(value):
    require(isinstance(value, dict) and isinstance(value.get('items'), list), 'Invalid collection')
    require(value.get('hasMore') is False and value.get('offset') == 0 and value.get('count') == len(value['items']), 'Incomplete collection: collect every page and preserve provenance')
    require(all(isinstance(row, dict) for row in value['items']), 'Invalid collection row')
    return value['items']

def active(row, day, end='ToDate'):
    start = dt.date.fromisoformat(row['FromDate']) if row.get('FromDate') else None
    finish = dt.date.fromisoformat(row[end]) if row.get(end) else None
    return (start is None or start <= day) and (finish is None or finish >= day)

def validate_snapshot(data, now):
    require(data.get('requiredRoute') == 'REST', 'REST route not selected; FSM payment assignment remains unqualified')
    origin = data.get('environment', '')
    u = urlsplit(origin)
    require(u.scheme == 'https' and u.hostname and not u.username and not u.password and u.path in ('', '/') and not u.query and not u.fragment, 'Expected trusted HTTPS environment origin')
    stamp = dt.datetime.fromisoformat(data['observedAt'])
    require(stamp.tzinfo is not None and 0 <= (now - stamp).total_seconds() <= 1800, 'Evidence is stale or future-dated; recollect within 30 minutes')
    require(isinstance(data.get('evidenceRefs'), list) and data['evidenceRefs'] and all(isinstance(x, str) and x for x in data['evidenceRefs']), 'Missing workflow evidence references')
    target = data['target']
    for key in ('partyId', 'partySiteId'):
        identifier(target[key])
    for key in ('partyNumber', 'partySiteNumber', 'partyName'):
        require(isinstance(target.get(key), str) and target[key].strip(), 'Incomplete issuer identity')
    require(target.get('usageCode') == 'CREDIT_CARD_PROVIDER' and target.get('partyStatus') == 'A' and target.get('siteStatus') == 'A', 'Issuer/address must be independently verified active with provider usage')
    rows = collection(data['payees'])
    matches = [x for x in rows if x.get('PayeePartyIdentifier') == target['partyId'] and x.get('PayeePartySiteIdentifier') == target['partySiteId'] and x.get('PaymentFunctionCode') == 'PAYABLES_DISB' and x.get('SupplierSiteIdentifier') in (None, '') and x.get('OrganizationIdentifier') in (None, '')]
    require(len(matches) == 1, 'Missing or ambiguous address-level PAYABLES_DISB payee; do not create a supplier/payee as a fallback')
    payee = matches[0]
    require(all(k in payee for k in ('SupplierSiteIdentifier', 'OrganizationIdentifier', 'DefaultPaymentMethodCode')), 'Incomplete payee context/default fields')
    identifier(payee['PayeeId'])
    require(payee.get('PayeePartyNumber') == target['partyNumber'] and payee.get('PayeePartySiteNumber') == target['partySiteNumber'] and payee.get('PartyName') == target['partyName'], 'Payee portable identity mismatch')
    # End-dated parent payees are not silently revived.
    require(not payee.get('InactiveDate'), 'Inactive/end-dated payee requires review')
    assignments = collection(data['assignments'])
    seen = set()
    for row in assignments:
        key = identifier(row['ExternalPartyPaymentMethodsId'])
        require(key not in seen and row.get('PayeeId') == payee['PayeeId'], 'Duplicate assignment ID or wrong payee')
        require(row.get('PrimaryIndicator') in ('Y', 'N'), 'Unknown primary indicator')
        require(all(k in row for k in FIELDS), 'Incomplete assignment preservation fields')
        active(row, now.date())
        seen.add(key)
    return target, payee, assignments

def plan(data, now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    target, payee, assignments = validate_snapshot(data, now)
    request = data['request']
    require(set(request) <= {'methodLabel', 'methodCode'}, 'Unsupported payment request fields')
    require(request.get('methodLabel') == 'Check', 'Only Check is qualified for planning; bank-dependent methods require a separate contract')
    methods = [m for m in collection(data['methods']) if m.get('PaymentMethodName') == request['methodLabel'] and m.get('ApplicationId') == 200 and active(m, now.date(), 'EndDate')]
    require(len(methods) == 1, 'Method not uniquely resolved and active for Payables application 200')
    require('FromDate' in methods[0] and 'EndDate' in methods[0], 'Missing method activity dates')
    code = methods[0].get('PaymentMethodCode')
    require(code == 'CHECK' and request.get('methodCode', code) == code, 'Check label/code mismatch; no invented or arbitrary code mapping')
    require(not methods[0].get('PaymentModeCode'), 'Unexpected payment mode requires review')
    selected = [x for x in assignments if x.get('PaymentMethodCode') == code]
    require(len(selected) <= 1, 'Duplicate method assignments')
    require(not selected or active(selected[0], now.date()), 'Inactive/future assignment requires explicit date-change qualification')
    primaries = [x for x in assignments if x['PrimaryIndicator'] == 'Y' and active(x, now.date())]
    require(len(primaries) <= 1 and all(x['PaymentMethodCode'] == code for x in primaries), 'Another primary exists; replacement transaction semantics are unqualified')
    endpoint = f"{BASE}/{payee['PayeeId']}/child/externalPartyPaymentMethods"
    if selected and selected[0]['PrimaryIndicator'] == 'Y':
        operation, body = 'NOOP', None
        require(payee.get('DefaultPaymentMethodCode') == code, 'Primary assignment and parent default disagree')
    elif selected:
        operation, body = 'PATCH', {'PrimaryIndicator': 'Y'}
        endpoint += '/' + str(selected[0]['ExternalPartyPaymentMethodsId'])
    else:
        operation, body = 'POST', {'PaymentMethodCode': code, 'PrimaryIndicator': 'Y'}
    require(payee.get('DefaultPaymentMethodCode') in (None, '', code), 'Parent has a different default; replacement is not qualified')
    result = {'schemaVersion': 'issuer-payment-plan-v1', 'status': 'NO_CHANGE' if operation == 'NOOP' else 'READY_FOR_REVIEW', 'environment': data['environment'], 'target': target, 'payeeId': payee['PayeeId'], 'methodCode': code, 'operation': operation, 'endpoint': endpoint, 'body': body, 'snapshotSha256': digest(data), 'approvalRequired': operation != 'NOOP', 'liveVerified': False}
    result['planSha256'] = digest(result)
    return result

def verify(before, proposed, after, now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    # Verify an immutable planner output, without requiring the old snapshot to stay fresh after a long operation.
    old_time = dt.datetime.fromisoformat(before['observedAt'])
    require(plan(before, old_time) == proposed, 'Plan or source evidence changed')
    target, payee, rows = validate_snapshot(after, now)
    require(after['environment'] == proposed['environment'] and target == proposed['target'] and payee['PayeeId'] == proposed['payeeId'], 'Readback target mismatch')
    require(dt.datetime.fromisoformat(after['observedAt']) > old_time, 'Readback must be independently collected after planning/execution')
    require(after['evidenceRefs'] != before['evidenceRefs'], 'Readback must reference newly collected responses')
    old = {x['ExternalPartyPaymentMethodsId']: x for x in collection(before['assignments'])}
    current = {x['ExternalPartyPaymentMethodsId']: x for x in rows}
    code = proposed['methodCode']
    require(len(rows) == len(old) + (proposed['operation'] == 'POST'), 'Unexpected added/removed assignment')
    for key, row in old.items():
        require(key in current, 'Existing assignment removed')
        for field in FIELDS:
            if field == 'PrimaryIndicator' and row['PaymentMethodCode'] == code and proposed['operation'] == 'PATCH':
                continue
            require(row[field] == current[key][field], 'Existing assignment unexpectedly changed')
    selected = [x for x in rows if x['PaymentMethodCode'] == code and active(x, now.date()) and x['PrimaryIndicator'] == 'Y']
    require(len(selected) == 1 and sum(x['PrimaryIndicator'] == 'Y' and active(x, now.date()) for x in rows) == 1, 'Requested method is not the unique active primary')
    require(payee.get('DefaultPaymentMethodCode') == code, 'Parent default does not match requested method')
    return {'status': 'VERIFIED', 'environment': after['environment'], 'payeeId': payee['PayeeId'], 'methodCode': code, 'verifiedAt': after['observedAt'], 'planSha256': proposed['planSha256'], 'evidenceRefs': after['evidenceRefs']}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--snapshot', type=Path, required=True)
    p.add_argument('--dry-run', action='store_true', help='Plan only (all invocations are offline)')
    p.add_argument('--plan', type=Path, help='Immutable plan to verify; requires --after')
    p.add_argument('--after', type=Path, help='New independent readback snapshot')
    p.add_argument('--output', type=Path, required=True, help='New private-project artifact; existing files are never overwritten')
    args = p.parse_args()
    require(bool(args.plan) == bool(args.after), '--plan and --after must be supplied together')
    try:
        data = json.loads(args.snapshot.read_text())
        result = verify(data, json.loads(args.plan.read_text()), json.loads(args.after.read_text())) if args.after else plan(data)
        rc = 0
    except (ValueError, KeyError, TypeError) as exc:
        result = {'status': 'BLOCKED', 'failureClass': 'input_validation', 'message': str(exc), 'liveVerified': False}
        rc = 2
    with args.output.open('x') as out:
        json.dump(result, out, indent=2)
        out.write('\n')
    return rc

if __name__ == '__main__':
    raise SystemExit(main())
