#!/usr/bin/env python3
"""Check native parent unit mappings against independently resolved meanings."""
import argparse
import json
from pathlib import Path
import sys
import zipfile

import prepare_native_input as native


def check_units(parent_csv, expected):
    """Check an already-resolved name-to-meaning map; do not resolve references."""
    if not isinstance(expected, dict) or not expected or any(
        not isinstance(k, str) or not k.strip() or not isinstance(v, str) or not v.strip()
        for k, v in expected.items()
    ):
        raise ValueError('expected units must be a nonempty name-to-meaning object')
    rows = native.csv_rows(parent_csv, native.PARENT)
    header = rows[0]
    positions = {key: header.index(key) for key in ('ExpenditureTypeName', 'UnitOfMeasure1', 'PjfUomIndicator')}
    found = set()
    for row in rows[1:]:
        name = row[positions['ExpenditureTypeName']]
        if name not in expected or name in found:
            raise ValueError('parent identity is unexpected or duplicated')
        found.add(name)
        if row[positions['UnitOfMeasure1']] != expected[name] or row[positions['PjfUomIndicator']] != 'Y':
            raise ValueError(f'{name}: native unit meaning or Projects indicator differs from resolved evidence')
    if found != set(expected):
        raise ValueError('expected parent identity missing from native input')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True, help='Prepared native input ZIP')
    parser.add_argument('--expected', type=Path, required=True, help='Name-to-meaning JSON from separately resolved target references')
    args = parser.parse_args()
    try:
        expected = json.loads(args.expected.read_text(encoding='utf-8'))
        data, _ = native.read_zip(args.input)
        check_units(data[native.PARENT], expected)
    except (OSError, ValueError, KeyError, zipfile.BadZipFile) as exc:
        print(f'Native unit validation failed: {exc}', file=sys.stderr)
        return 1
    print('Native unit mapping matches supplied meanings and Projects indicator; target-reference provenance remains independently required.')
    return 0


if __name__ == '__main__':
    sys.exit(main())
