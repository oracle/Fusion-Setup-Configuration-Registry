#!/usr/bin/env python3
"""Build a local proposal from an assessed workbook and supplied reference maps.

This entry point never authenticates, submits, approves, or opens a browser.
Live Core preview requires independent qualification of the supplied evidence.
"""
import argparse
import json

import recommendation_contract as C
import recommendation_mapping as M
import recommendation_proposal as P
import recommendation_dependencies as D


def prepare(data):
    C.require(isinstance(data, dict) and set(data) == {
        'assessment', 'evidence', 'selectedKeys', 'target', 'version', 'now'}, 'Unexpected preparation fields')
    mapped = M.assess_batch(data['assessment'], data['evidence'])
    proposal = P.build(mapped, data['selectedKeys'], data['target'], data['assessment']['context'],
                       version=data['version'], now=data['now'])
    return {'status': 'local_proposal_prepared', 'liveReady': False, 'executionEnabled': False,
            'mapping': mapped, 'proposal': proposal,
            'savedListAccessRules': {u['profileKey']: u['savedListAccessRule'] for u in proposal['units']},
            'prePreviewDependencyRules': {u['profileKey']: D.evaluate(u['request'], u.get('savedListPolicy'), creation=u.get('nativeCreationContract')) for u in proposal['units']},
            'workTicketInputRules': {u['profileKey']: D.ExternalInputs.rule(u['request'], {})
                                     for u in proposal['units'] if D.ExternalInputs.applies(u['request'])},
            'nextAction': 'Qualify current metadata and references in the selected Core route before immutable preview'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, help='Private assessed input and evidence; do not store under the repository')
    parser.add_argument('--dry-run', required=True, action='store_true')
    args = parser.parse_args()
    try:
        with open(args.input) as stream:
            result = prepare(json.load(stream))
        print(json.dumps(result, indent=2))
        return 0
    except (C.ContractError, ValueError, KeyError, TypeError, OSError):
        print(json.dumps({'status': 'blocked', 'liveReady': False, 'failureClass': 'input validation',
                          'message': 'Invalid, stale or unqualified preparation input'}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
