#!/usr/bin/env python3
"""Apply the task's create defaults without treating blank values as omission."""
import argparse
from datetime import date
import json
from pathlib import Path
import re
import sys


def normalize_create_defaults(record):
    if not isinstance(record, dict):
        raise ValueError('record must be an object')
    result = dict(record)
    start = record.get('start')
    if not isinstance(start, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', start):
        raise ValueError('parent start date is required')
    try:
        date.fromisoformat(start)
    except ValueError as exc:
        raise ValueError('parent start must be an ISO calendar date') from exc
    for key in ('cost_rate', 'proceeds'):
        if key not in record:
            result[key] = 'N'
            continue
        value = record[key]
        if not isinstance(value, str) or value not in ('Y', 'N', 'Yes', 'No'):
            raise ValueError(f'{key} must be Y, N, Yes or No when supplied')
        result[key] = {'Yes': 'Y', 'No': 'N'}.get(value, value)
    if 'class_start' not in record:
        result['class_start'] = start
    else:
        value = record['class_start']
        if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
            raise ValueError('class start must be a valid date when supplied')
        try:
            date.fromisoformat(value)
        except ValueError as exc:
            raise ValueError('class start must be an ISO calendar date') from exc
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True, help='New-record JSON object')
    args = parser.parse_args()
    try:
        normalized = normalize_create_defaults(json.loads(args.input.read_text(encoding='utf-8')))
    except (OSError, ValueError) as exc:
        print(f'Defaulting failed: {exc}', file=sys.stderr)
        return 1
    print(json.dumps({'status': 'normalized_only', 'record': normalized,
                      'notice': 'Other input, target, reference, design and approval checks remain required.'}))
    return 0


if __name__ == '__main__':
    sys.exit(main())
