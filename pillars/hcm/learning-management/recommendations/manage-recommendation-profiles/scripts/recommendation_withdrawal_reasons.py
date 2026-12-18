#!/usr/bin/env python3
"""Local explicit reason selection from supplied recommendation-record lookups.

No default, live lookup, authentication, approval or withdrawal transport. The
caller must qualify the current UI/service catalog through its declared route.
"""
import argparse
from copy import deepcopy
from datetime import date, datetime
import json

import recommendation_contract as C
import recommendation_intake as I

LOOKUP_TYPE = 'ORA_WLF_RECOM_REC_RSN'


def _date(value):
    C.require(isinstance(value, str), 'Expected an ISO date')
    try:
        result = date.fromisoformat(value)
    except ValueError:
        raise C.ContractError('Expected an ISO date') from None
    C.require(result.isoformat() == value, 'Expected an ISO date')
    return result


def intake(catalog, *, environment, effective_on, selection=None, reviewed_fingerprint=None):
    """List enabled/effective choices, then resolve an explicit code or label.

    A supplied catalog and fingerprint are local assertions, never proof of a
    live read or approval. Refresh catalog evidence before a later execution.
    """
    C.text(environment, 'environment')
    today = _date(effective_on)
    required = {'environment', 'lookupType', 'observedAt', 'sourceReference',
                'hasMore', 'count', 'items'}
    C.require(isinstance(catalog, dict) and required <= set(catalog),
              'Complete scoped reason catalog required')
    C.require(catalog['environment'] == environment, 'Reason catalog belongs to another environment')
    C.require(catalog['lookupType'] == LOOKUP_TYPE,
              'Use the individual recommendation record reason catalog, not profile or assignment reasons')
    C.text(catalog['sourceReference'], 'catalog source')
    try:
        observed = datetime.fromisoformat(catalog['observedAt'].replace('Z', '+00:00'))
        C.require(observed.tzinfo is not None, 'Catalog observation needs a timezone')
    except (AttributeError, TypeError, ValueError):
        raise C.ContractError('Catalog observation needs a timestamp with timezone') from None
    C.require(catalog['hasMore'] is False and type(catalog['count']) is int
              and isinstance(catalog['items'], list) and catalog['count'] == len(catalog['items'])
              and type(catalog.get('offset', 0)) is int and catalog.get('offset', 0) == 0,
              'Reason catalog is incomplete; capture all pages before asking for a selection')
    choices, seen = [], set()
    for row in catalog['items']:
        C.require(isinstance(row, dict), 'Malformed reason row')
        code, meaning = row.get('LookupCode'), row.get('Meaning')
        C.text(code, 'lookup code'); C.text(meaning, 'reason label')
        C.require(code not in seen, 'Duplicate reason code in catalog')
        seen.add(code)
        C.require(row.get('EnabledFlag') in ('Y', 'N'), 'Unknown reason enabled state')
        start = _date(row['StartDateActive']) if row.get('StartDateActive') else date.min
        end = _date(row['EndDateActive']) if row.get('EndDateActive') else date.max
        C.require(start <= end, 'Invalid reason effective-date range')
        sequence = row.get('DisplaySequence')
        C.require(sequence is None or (type(sequence) is int and sequence >= 0)
                  or (isinstance(sequence, str) and sequence.isdecimal()), 'Invalid reason display order')
        if row['EnabledFlag'] == 'Y' and start <= today <= end:
            choices.append({'code': code, 'label': meaning,
                            '_order': int(sequence) if sequence is not None else 2147483647})
    choices.sort(key=lambda row: (row['_order'], row['code']))
    for row in choices:
        del row['_order']
    C.require(choices, 'No enabled effective reason is available; refresh the catalog or contact its owner')
    fingerprint = I.digest({'catalog': catalog, 'environment': environment, 'effectiveOn': effective_on})
    C.require(reviewed_fingerprint is None or reviewed_fingerprint == fingerprint,
              'Reason choices changed; review the current list again')
    result = {'status': 'needs_reason_selection', 'question': 'Choose the withdrawal reason from the current list.',
              'choices': choices, 'selectedReason': None, 'defaultSelection': None,
              'catalogFingerprint': fingerprint, 'evidenceStatus': 'supplied_not_live_verified',
              'executionEnabled': False, 'liveReady': False, 'action': None,
              'nextStep': 'Wait for the customer to select a reason; do not infer one.'}
    if selection is None:
        return result
    C.text(selection, 'selected reason')
    matches = [row for row in choices if selection in (row['code'], row['label'])]
    C.require(len(matches) == 1, 'Selected reason is absent, disabled, ineffective or ambiguous; choose an exact current code')
    result.update(status='reason_selected', selectedReason=dict(matches[0]),
                  nextStep='Capture optional comments or explicit omission, then rebuild exact withdrawal review.')
    return result


def review(request, catalog):
    """Bind a workbook request to supplied choices, without live qualification.

    The host projects enabled/effective choices from ``intake`` into this local
    workbook interface. A projected list alone never proves its live provenance.
    """
    C.require(isinstance(request, dict) and
              {'requestKey', 'include', 'reference'} <= set(request) and
              set(request) <= {'requestKey', 'include', 'reference', 'reason', 'comments'},
              'Malformed withdrawal request')
    C.require(request['include'] == 'Yes', 'Only an explicitly included request can be reviewed')
    for field in ('requestKey', 'reference'):
        C.text(request[field], field)
    C.require(isinstance(catalog, dict) and
              set(catalog) == {'environment', 'sourceReference', 'choices'},
              'Expected scoped supplied reason choices')
    C.text(catalog['environment'], 'environment')
    C.text(catalog['sourceReference'], 'source reference')
    C.require(isinstance(catalog['choices'], list), 'Expected reason choices')
    choices, codes, meanings = [], set(), set()
    for row in catalog['choices']:
        C.require(isinstance(row, dict) and set(row) == {'code', 'meaning', 'enabled'},
                  'Malformed reason choice')
        C.text(row['code'], 'reason code'); C.text(row['meaning'], 'reason meaning')
        C.require(type(row['enabled']) is bool, 'Reason enabled state must be boolean')
        C.require(row['code'] not in codes and row['meaning'] not in meanings,
                  'Duplicate or ambiguous reason choices')
        codes.add(row['code']); meanings.add(row['meaning'])
        if row['enabled']:
            choices.append(deepcopy(row))
    C.require(choices, 'No enabled reason choices supplied')
    matches = [r for r in choices if request.get('reason') in (r['code'], r['meaning'])]
    result = {'status': 'reason_supplied' if len(matches) == 1 else 'needs_reason_selection',
              'request': deepcopy(request), 'catalog': deepcopy(catalog), 'choices': choices,
              'selectedReason': deepcopy(matches[0]) if len(matches) == 1 else None,
              'defaultReason': None, 'reasonPrompt': None,
              'evidenceStatus': 'supplied_not_live_verified', 'executionEnabled': False,
              'liveReady': False, 'approvalVerified': False, 'action': None}
    if not matches:
        result['reasonPrompt'] = {'required': True, 'selectedCode': None,
                                  'question': 'Choose the withdrawal reason from the current list.',
                                  'choices': deepcopy(choices)}
        if 'reason' in request:
            result['inputIssue'] = 'Supplied reason is not a unique enabled choice; select a current reason.'
    result['fingerprint'] = I.digest(result)
    return result


def select(reviewed, selected_code, *, reviewed_fingerprint):
    """Capture the customer's exact choice in an unchanged local request review."""
    C.require(isinstance(reviewed, dict), 'Expected a reason review')
    current = review(reviewed.get('request'), reviewed.get('catalog'))
    C.require(reviewed == current and reviewed_fingerprint == current['fingerprint'],
              'Reason review changed; review the current request and choices again')
    C.text(selected_code, 'selected reason code')
    matches = [row for row in current['choices'] if row['code'] == selected_code]
    C.require(len(matches) == 1, 'Select an exact enabled code from the reviewed list')
    request = deepcopy(current['request'])
    request['reason'] = selected_code
    result = review(request, current['catalog'])
    result.update(status='reason_selected', selectionBasis='explicit_customer_selection',
                  reviewedFingerprint=reviewed_fingerprint)
    result.pop('fingerprint')
    result['fingerprint'] = I.digest(result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', nargs='?', choices=('intake', 'review', 'select'), default='intake')
    parser.add_argument('--input', required=True, help='Scoped supplied catalog and optional explicit selection')
    parser.add_argument('--dry-run', action='store_true', required=True)
    args = parser.parse_args()
    try:
        with open(args.input) as stream:
            data = json.load(stream)
        if args.operation == 'review':
            result = review(data['request'], data['catalog'])
        elif args.operation == 'select':
            result = select(data['review'], data['selectedCode'],
                            reviewed_fingerprint=data['reviewedFingerprint'])
        else:
            result = intake(**data)
        print(json.dumps(result, indent=2))
        return 0
    except (C.ContractError, TypeError, KeyError, ValueError, OSError):
        print(json.dumps({'status': 'blocked', 'executionEnabled': False, 'action': None,
                          'message': 'Correct the scoped catalog or explicit reason selection; no withdrawal performed.'}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
