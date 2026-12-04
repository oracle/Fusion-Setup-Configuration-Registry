#!/usr/bin/env python3
"""Inspect a synthetic acceptance fixture; this is not a live loader adapter."""
import argparse
import json


def validate_candidate_parent(expected_name, expected_version, elements):
    """Check candidate ownership against its request, not global baseline joins."""
    if not expected_name or not expected_version or not isinstance(elements, list):
        raise ValueError('candidate request identity and elements required')
    for element in elements:
        if (element.get('RbsHeaderName'), element.get('VersionNumber')) != (expected_name, expected_version):
            raise ValueError('candidate element does not belong to requested parent')


def inspect(fixture):
    if set(fixture) != {'fixture_mode', 'request', 'result'} or fixture['fixture_mode'] is not True:
        raise ValueError('explicit fixture mode and exact fixture schema required')
    request, result = fixture['request'], fixture['result']
    if set(request) != {'name', 'version', 'expected_elements'} or set(result) != {'process_status', 'header', 'version', 'elements'}:
        raise ValueError('invalid fixture schema')
    if not isinstance(request['expected_elements'], list) or not isinstance(result['elements'], list):
        raise ValueError('elements must be arrays')
    if not all(isinstance(x, str) and x for x in [request['name'], request['version']] + request['expected_elements'] + result['elements']):
        raise ValueError('fixture identities must be nonempty strings')
    if len(set(request['expected_elements'])) != len(request['expected_elements']) or len(set(result['elements'])) != len(result['elements']):
        raise ValueError('duplicate element identities')
    if not isinstance(result['header'], bool) or not isinstance(result['version'], bool) or result['process_status'] not in ('FAILED', 'COMPLETED', 'UNKNOWN'):
        raise ValueError('invalid result values')
    missing = [x for x in request['expected_elements'] if x not in result['elements']]
    complete = result['process_status'] == 'COMPLETED' and result['header'] and result['version'] and not missing and set(result['elements']) == set(request['expected_elements'])
    return {'classification': 'COMPLETE' if complete else 'INCOMPLETE', 'header_present': result['header'], 'version_present': result['version'], 'missing_elements': missing, 'automatic_replay': False, 'live_status': 'LIVE_NOT_EXECUTED'}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fixture', required=True)
    args = parser.parse_args()
    with open(args.fixture, encoding='utf-8') as stream:
        print(json.dumps(inspect(json.load(stream)), indent=2))
