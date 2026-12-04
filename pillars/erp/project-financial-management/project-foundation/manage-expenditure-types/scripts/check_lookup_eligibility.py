#!/usr/bin/env python3
"""Check one complete resolved lookup receipt for a requested active interval."""
import argparse
from datetime import date
import json
from pathlib import Path
import sys


def check_lookup(receipt, code, start, end=''):
    if not isinstance(receipt, dict) or not isinstance(receipt.get('items'), list):
        raise ValueError('lookup receipt must contain an items array')
    if receipt.get('hasMore') is not False:
        raise ValueError('lookup receipt is incomplete or lacks hasMore=false')
    if type(receipt.get('offset')) is not int or receipt['offset'] != 0:
        raise ValueError('lookup receipt must start at offset zero')
    if type(receipt.get('count')) is not int or receipt['count'] != len(receipt['items']):
        raise ValueError('lookup receipt count does not match returned rows')
    if any(not isinstance(item, dict) or not isinstance(item.get('LookupCode'), str)
           or not item['LookupCode'].strip() for item in receipt['items']):
        raise ValueError('lookup receipt contains a malformed row')
    if not isinstance(code, str) or not code.strip():
        raise ValueError('requested code must be nonblank')
    try:
        if not isinstance(start, str) or (end is not None and not isinstance(end, str)):
            raise ValueError('requested dates must be strings')
        first = date.fromisoformat(start)
        last = date.fromisoformat(end) if end not in ('', None) else None
    except (TypeError, ValueError) as exc:
        raise ValueError('requested dates must be ISO calendar dates') from exc
    if last and last < first:
        raise ValueError('requested end precedes start')
    matches = [item for item in receipt['items'] if isinstance(item, dict) and item.get('LookupCode') == code]
    if len(matches) != 1:
        raise ValueError('requested lookup code is missing or ambiguous')
    item = matches[0]
    if not {'EnabledFlag', 'Meaning', 'StartDateActive', 'EndDateActive'} <= item.keys():
        raise ValueError('lookup receipt lacks eligibility fields')
    if item.get('EnabledFlag') != 'Y':
        raise ValueError('requested lookup code is not enabled')
    if not isinstance(item.get('Meaning'), str) or not item['Meaning'].strip():
        raise ValueError('requested lookup meaning is missing')
    try:
        def optional_date(value):
            if value is None or value == '':
                return None
            if not isinstance(value, str):
                raise ValueError('date must be a string or null')
            return date.fromisoformat(value)

        begins = optional_date(item['StartDateActive'])
        ends = optional_date(item['EndDateActive'])
    except (TypeError, ValueError) as exc:
        raise ValueError('lookup effective dates are invalid') from exc
    if (begins and begins > first) or (ends and (ends < first or last is None or ends < last)):
        raise ValueError('requested interval exceeds lookup effective dates')
    return item['Meaning']


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--receipt', type=Path, required=True)
    parser.add_argument('--code', required=True)
    parser.add_argument('--start', required=True)
    parser.add_argument('--end', default='')
    args = parser.parse_args()
    try:
        meaning = check_lookup(json.loads(args.receipt.read_text(encoding='utf-8')), args.code, args.start, args.end)
    except (OSError, ValueError) as exc:
        print(f'Lookup eligibility failed: {exc}', file=sys.stderr)
        return 1
    print(json.dumps({'code': args.code, 'meaning': meaning, 'status': 'locally_eligible',
                      'notice': 'Target identity, source provenance and receipt freshness require independent verification.'}))
    return 0


if __name__ == '__main__':
    sys.exit(main())
