#!/usr/bin/env python3
"""Validate issuer design locally. PASS means static inputs only, never live readiness."""
import argparse
import json
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from issuer_validation import check_inputs as check


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('design', type=Path)
    parser.add_argument('--dry-run', action='store_true', help='Local validation only (also the default).')
    args = parser.parse_args()
    try:
        from prepare_issuer_inputs import read_json
        result = check(read_json(args.design))
    except (OSError, ValueError) as exc:
        result = {'status': 'FAIL', 'errors': [str(exc)], 'submissionReady': False}
    print(json.dumps(result, indent=2))
    return 0 if result['status'] == 'PASS' else 2


if __name__ == '__main__':
    raise SystemExit(main())
