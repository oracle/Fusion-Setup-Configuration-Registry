#!/usr/bin/env python3
"""Offline business-request checks. No authentication, transport or execution."""
from __future__ import annotations
import argparse
import copy
import datetime
import json
import os
import re
import stat
import sys

TASK = 'IEX_MANAGE_COLLECTIONS_TASK_STANDARD_LOOKUPS'
FIELDS = {'Meaning': 80, 'Description': 240, 'Tag': 150,
          'EnabledFlag': None, 'StartDateActive': None,
          'EndDateActive': None, 'DisplaySequence': None}
MAX_INPUT_BYTES = 2 * 1024 * 1024  # Local parser bound, not a product volume limit.


def _identifier(value):
    return (isinstance(value, str) and 0 < len(value) <= 30
            and value == value.strip() and not any(ord(c) < 32 for c in value))


def _view(value):
    if type(value) is int and value >= 0:
        return value
    if isinstance(value, str) and re.fullmatch(r'[0-9]{1,18}', value):
        return int(value)
    return None


def _value(field, value):
    if field not in FIELDS or value is None:
        raise ValueError('UNSUPPORTED_FIELD_OR_CLEAR')
    if field in ('StartDateActive', 'EndDateActive'):
        if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
            raise ValueError('INVALID_DATE')
        try:
            datetime.date.fromisoformat(value)
        except ValueError:
            raise ValueError('INVALID_DATE') from None
    elif field == 'EnabledFlag':
        if value not in ('Y', 'N'):
            raise ValueError('INVALID_ENABLED_FLAG')
    elif field == 'DisplaySequence':
        if type(value) is not int or len(str(abs(value))) > 18:
            raise ValueError('INVALID_SEQUENCE')
    elif (not isinstance(value, str) or not value.strip()
          or len(value) > FIELDS[field] or any(ord(c) < 32 for c in value)):
        raise ValueError('INVALID_TEXT_OR_CLEAR')
    return value


def validate_request(request, observation=None):
    """Return consistency checks, never an executable or approved candidate.

    Observation is a caller-provided offline input. Its booleans are not
    authentication, privilege evidence or proof of provenance. The routed
    workflow must independently establish fresh trusted evidence and approvals.
    """
    issues = []
    pending = []
    normalized = []

    def issue(row, code):
        issues.append({'row': row, 'code': code})

    if (not isinstance(request, dict) or set(request) - {'taskCode', 'operations'}
            or request.get('taskCode') != TASK):
        issue(0, 'INVALID_TASK_OR_REQUEST')
        rows = []
    else:
        rows = request.get('operations')
        if not isinstance(rows, list) or not rows:
            issue(0, 'OPERATIONS_REQUIRED')
            rows = []
    identities, ids = set(), set()
    for n, row in enumerate(rows, 1):
        start = len(issues)
        allowed = {'id', 'action', 'lookupType', 'viewApplicationId', 'lookupCode', 'setCode', 'values'}
        if not isinstance(row, dict) or set(row) - allowed:
            issue(n, 'INVALID_OPERATION_SHAPE')
            continue
        action = row.get('action')
        if action not in ('create', 'update'):
            issue(n, 'UNSUPPORTED_OPERATION')
        if 'id' in row:
            if not _identifier(row['id']) or row['id'] in ids:
                issue(n, 'INVALID_OR_DUPLICATE_ROW_ID')
            else:
                ids.add(row['id'])
        if not all(_identifier(row.get(k)) for k in ('lookupType', 'lookupCode', 'setCode')):
            issue(n, 'EXPLICIT_IDENTITY_REQUIRED')
        view = _view(row.get('viewApplicationId'))
        if view is None:
            issue(n, 'INVALID_VIEW_APPLICATION_ID')
        if action == 'create' and isinstance(row.get('lookupCode'), str) and any(c.isspace() for c in row['lookupCode']):
            issue(n, 'NEW_CODE_CONTAINS_WHITESPACE')
        values = row.get('values')
        checked = {}
        if not isinstance(values, dict) or not values:
            issue(n, 'VALUES_REQUIRED')
        else:
            for field, value in values.items():
                try:
                    checked[field] = _value(field, value)
                except ValueError as exc:
                    issue(n, str(exc))
        if action == 'create' and not {'Meaning', 'EnabledFlag'} <= set(checked):
            issue(n, 'CREATE_MEANING_AND_ENABLED_REQUIRED')
        if len(issues) != start:
            continue
        key = (row['lookupType'], view, row['lookupCode'], row['setCode'])
        if key in identities:
            issue(n, 'CONFLICTING_IDENTITY')
            continue
        identities.add(key)
        normalized.append({**copy.deepcopy(row), 'viewApplicationId': view, 'values': checked})

    trusted_shape = (isinstance(observation, dict) and observation.get('taskCode') == TASK
                     and all(observation.get(k) is True for k in
                             ('current', 'taskScopeVerified', 'consumerVerified', 'writePrivilegeVerified'))
                     and isinstance(observation.get('parents'), list))
    if normalized and not trusted_shape:
        pending.append('FRESH_SCOPE_CONSUMER_PRIVILEGE_OBSERVATION_REQUIRED')
    for n, row in enumerate(normalized, 1):
        values = row['values']
        merged = dict(values)
        if trusted_shape:
            parents = [p for p in observation['parents'] if isinstance(p, dict)
                       and p.get('lookupType') == row['lookupType']
                       and _view(p.get('viewApplicationId')) == row['viewApplicationId']
                       and p.get('setCode') == row['setCode']]
            if len(parents) != 1:
                pending.append('UNIQUE_PARENT_AND_SET_REQUIRED')
                continue
            parent = parents[0]
            if (parent.get('moduleApplicationCode') != 'IEX'
                    or parent.get('setIdVerified') is not True
                    or _view(parent.get('setId')) is None
                    or parent.get('codesComplete') is not True
                    or not isinstance(parent.get('codes'), list)):
                pending.append('COMPLETE_IEX_PARENT_SET_AND_CODE_OBSERVATION_REQUIRED')
                continue
            level = parent.get('customizationLevel')
            if level == 'S':
                issue(n, 'SYSTEM_LOOKUP_PROTECTED')
                continue
            if level not in ('U', 'E'):
                pending.append('CUSTOMIZATION_RULE_REQUIRED')
                continue
            if level == 'E' and 'Tag' in values:
                issue(n, 'EXTENSIBLE_TAG_PROTECTED')
            codes = [c for c in parent['codes'] if isinstance(c, dict)
                     and c.get('lookupCode') == row['lookupCode']]
            if len(codes) > 1:
                pending.append('AMBIGUOUS_CODE_OBSERVATION')
                continue
            if row['action'] == 'create' and codes:
                issue(n, 'DUPLICATE_CREATE')
            if row['action'] == 'update':
                if not codes:
                    issue(n, 'UPDATE_TARGET_MISSING')
                    continue
                baseline = codes[0].get('values')
                if not isinstance(baseline, dict) or not set(values) <= set(baseline):
                    pending.append('COMPLETE_UPDATE_BASELINE_REQUIRED')
                    continue
                if level == 'E' and codes[0].get('predefined') is not False:
                    # Restrict to description/meaning for predefined extensible
                    # values; identity changes are never supported here.
                    if set(values) - {'Meaning', 'Description'}:
                        issue(n, 'PREDEFINED_EXTENSIBLE_FIELD_PROTECTED')
                # Framework 9 advertises BigInt as JSON strings. Compare
                # observed sequence values canonically without changing inputs.
                comparable = dict(baseline)
                sequence = comparable.get('DisplaySequence')
                if isinstance(sequence, str) and re.fullmatch(r'-?[0-9]{1,18}', sequence):
                    comparable['DisplaySequence'] = int(sequence)
                if all(comparable[k] == v for k, v in values.items()):
                    issue(n, 'NO_OP_UPDATE')
                merged = {**baseline, **values}
        dates = []
        for field in ('StartDateActive', 'EndDateActive'):
            value = merged.get(field)
            if value is not None:
                try:
                    dates.append((field, _value(field, value)))
                except ValueError:
                    pending.append('VALID_BASELINE_DATE_REQUIRED')
        if len(dates) == 2 and dates[0][1] > dates[1][1]:
            issue(n, 'REVERSED_DATES')
        if row['action'] == 'update' and not trusted_shape:
            pending.append('COMPLETE_UPDATE_BASELINE_REQUIRED')
    return {'status': 'INVALID' if issues else 'NEEDS_CONTEXT' if pending else 'READY_FOR_REVIEW',
            'issues': issues, 'pending': sorted(set(pending)),
            'normalizedDesign': normalized if not issues else [],
            'executionAuthorized': False, 'httpRequests': 0,
            'workflowChecksRequired': ['trusted-fresh-evidence', 'business-design-confirmation',
                                       'exact-execution-approval', 'fresh-readback', 'consumer-verification']}


def _pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('DUPLICATE_JSON_KEY')
        result[key] = value
    return result


def load_json(path):
    """Bounded regular-file or stdin intake; no symlinks or output files."""
    if path == '-':
        data = sys.stdin.buffer.read(MAX_INPUT_BYTES + 1)
    else:
        fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, 'rb') as handle:
            info = os.fstat(handle.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ValueError('REGULAR_SINGLE_LINK_INPUT_REQUIRED')
            data = handle.read(MAX_INPUT_BYTES + 1)
    if len(data) > MAX_INPUT_BYTES:
        raise ValueError('INPUT_TOO_LARGE')
    return json.loads(data, object_pairs_hook=_pairs,
                      parse_constant=lambda _: (_ for _ in ()).throw(ValueError('INVALID_JSON_NUMBER')))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('request', help='Business-request JSON file, or - for stdin')
    parser.add_argument('--observation', help='Offline observation input; never authorization')
    args = parser.parse_args()
    try:
        result = validate_request(load_json(args.request), load_json(args.observation) if args.observation else None)
    except (ValueError, OSError, UnicodeError, RecursionError):
        result = {'status': 'INVALID', 'issues': [{'row': 0, 'code': 'INVALID_OR_UNSAFE_INPUT'}],
                  'executionAuthorized': False, 'httpRequests': 0}
    print(json.dumps(result, ensure_ascii=True, allow_nan=False))
    return 2 if result['status'] == 'INVALID' else 0


if __name__ == '__main__':
    sys.exit(main())
