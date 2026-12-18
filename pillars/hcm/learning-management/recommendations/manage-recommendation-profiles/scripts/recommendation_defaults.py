#!/usr/bin/env python3
"""Qualify administrator creation defaults locally against supplied lookup reads.

The source create contract supplies defaults; lookup rows only qualify their
codes in the selected target. This helper does not fetch/authenticate evidence,
establish deployed source parity, or authorize execution.
"""
import argparse
import copy
from datetime import datetime
import json

import recommendation_intake as I

ADMIN_PRIVILEGE = 'ORA_ADMIN'
CONTRACT = 'administrator-profile-create-v1'
DEFAULTS = {
    'processingRule': ('ORA_WLF_RECOM_PROCESS_RULE', 'ORA_WLF_RECOM_PRULE_RECURRING'),
    'priority': ('ORA_WLF_RECOM_PRIORITY', 'ORA_WLF_RECOM_PRIORITY_DEFAULT'),
}


def timestamp(value):
    I.require(I.nonblank(value), 'Evidence timestamp required')
    try:
        parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    except ValueError as exc:
        raise I.IntakeError('Invalid evidence timestamp') from exc
    I.require(parsed.tzinfo is not None, 'Evidence timestamp needs a timezone')
    return parsed


def lookup_default(snapshot, lookup_type, code):
    I.require(isinstance(snapshot, dict) and set(snapshot) == {'lookupType', 'pages'}
              and snapshot['lookupType'] == lookup_type, 'Wrong default lookup type')
    pages = snapshot['pages']
    I.require(isinstance(pages, list) and pages, 'Complete lookup pagination required')
    values, offset = {}, 0
    for index, page in enumerate(pages):
        I.require(isinstance(page, dict) and set(page) == {'offset', 'count', 'hasMore', 'items'},
                  'Malformed lookup page')
        I.require(type(page['offset']) is int and page['offset'] == offset
                  and type(page['count']) is int and isinstance(page['items'], list)
                  and page['count'] == len(page['items']), 'Lookup pagination discontinuity')
        I.require(type(page['hasMore']) is bool and page['hasMore'] == (index < len(pages) - 1)
                  and (page['count'] > 0 or not page['hasMore']), 'Incomplete lookup pagination')
        for row in page['items']:
            I.require(isinstance(row, dict) and set(row) == {'LookupCode', 'Meaning'}
                      and all(I.nonblank(v) for v in row.values()), 'Malformed lookup row')
            I.require(row['LookupCode'] not in values, 'Duplicate lookup code')
            values[row['LookupCode']] = row['Meaning']
        offset += page['count']
    I.require(code in values, 'Source default is unavailable in the supplied target lookup')
    # Mapping uses meanings for input; ambiguous labels must not select a code.
    I.require(list(values.values()).count(values[code]) == 1, 'Ambiguous default lookup meaning')
    return values[code]


def qualify(request, target, evidence, *, now):
    """Return a new local assessment request, retaining explicit user choices.

    The selected mapping must explicitly use ORA_ADMIN. The signed-in user's
    role or recommender identity does not establish that request context.
    """
    I.assess(request)
    I.require(isinstance(target, dict) and set(target) == {'environment', 'principal'}
              and all(I.nonblank(v) for v in target.values()), 'Exact target and principal required')
    I.require(isinstance(evidence, dict) and set(evidence) == {
        'target', 'requestFingerprint', 'observedAt', 'sourceReference',
        'dataSecurityPrivilege', 'lookups'}, 'Unexpected default evidence fields')
    I.require(evidence['target'] == target and evidence['requestFingerprint'] == I.digest(request),
              'Default evidence belongs to another target, principal or input')
    I.require(evidence['dataSecurityPrivilege'] == ADMIN_PRIVILEGE,
              'Defaults require the explicit administrator profile mapping')
    I.require(I.nonblank(evidence['sourceReference']), 'Lookup reader reference required')
    age = (timestamp(now) - timestamp(evidence['observedAt'])).total_seconds()
    I.require(0 <= age <= 300, 'Stale or future-dated lookup evidence')
    lookups = evidence['lookups']
    I.require(isinstance(lookups, dict) and set(lookups) == set(DEFAULTS),
              'Processing-rule and priority lookup evidence required')
    values = {field: lookup_default(lookups[field], *definition)
              for field, definition in DEFAULTS.items()}
    I.require(values['processingRule'] == 'Recurring',
              'Processing-rule meaning does not match the supported business mapping')
    result = copy.deepcopy(request)
    evidence_fingerprint = I.digest(evidence)
    applied = {}
    for profile in result['profiles']:
        if not isinstance(profile, dict) or profile.get('include') != 'Yes' or not I.nonblank(profile.get('profileKey')):
            continue
        key = profile['profileKey']
        for field, value in values.items():
            if field in profile and not I.blank(profile[field]):
                continue  # Includes explicit null/false/zero: let intake report them.
            defaults = result.setdefault('defaults', {}).setdefault(key, {})
            I.require(isinstance(defaults, dict) and field not in defaults,
                      'Resolve competing default evidence before qualification')
            defaults[field] = {
                'value': value, 'applicable': True,
                'basis': CONTRACT + '; dataSecurityPrivilege=' + ADMIN_PRIVILEGE
                         + '; source create default with supplied target lookup ' + DEFAULTS[field][1]
                         + '; evidence=' + evidence_fingerprint
                         + '; deployed omission behavior not verified',
            }
            applied.setdefault(key, {})[field] = {'value': value, 'code': DEFAULTS[field][1]}
    return {'status': 'source_contract_lookup_supported', 'contract': CONTRACT,
            'liveReady': False, 'executionEnabled': False, 'liveBehaviorVerified': False,
            'evidenceFingerprint': evidence_fingerprint, 'sourceReference': evidence['sourceReference'],
            'target': copy.deepcopy(target), 'dataSecurityPrivilege': ADMIN_PRIVILEGE,
            'checkedAt': now, 'applied': applied, 'request': result,
            'assessment': I.assess(result)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, help='Private request, target, evidence and now JSON')
    parser.add_argument('--dry-run', required=True, action='store_true')
    args = parser.parse_args()
    try:
        with open(args.input) as stream:
            data = json.load(stream)
        I.require(isinstance(data, dict) and set(data) == {'request', 'target', 'evidence', 'now'},
                  'Unexpected qualification input')
        result = qualify(data['request'], data['target'], data['evidence'], now=data['now'])
        print(json.dumps(result, indent=2))
        return 1 if result['assessment']['status'] != 'local_ready' else 0
    except (ValueError, TypeError, KeyError, OSError):
        print(json.dumps({'status': 'blocked', 'liveReady': False, 'executionEnabled': False,
                          'failureClass': 'input validation',
                          'message': 'Invalid, stale or unqualified default evidence'}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
