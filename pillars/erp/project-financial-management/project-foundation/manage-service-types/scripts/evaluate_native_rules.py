#!/usr/bin/env python3
"""Legacy offline capture diagnostic; not a required provider adapter or approval."""
import io
import json
import sys
import zipfile

import native_fsm as fsm


def evaluate(envelope):
    """Check capture and expected rows; return facts and deliberately blocked results.

    expectation is host-supplied in-memory evidence, not proof of its provenance.
    The host must independently verify it and execute the actual rule graph.
    """
    facts, errors = [], []
    plan = envelope.get('taskValidation', {}) if isinstance(envelope, dict) else {}
    resources = plan.get('ruleResources', []) if isinstance(plan, dict) else []
    if not isinstance(resources, list) or not all(isinstance(x, dict) and isinstance(x.get('file'), str) for x in resources):
        resources = []
        errors.append('Invalid captured rule resource plan')
    try:
        fsm.require(isinstance(envelope, dict) and envelope.get('state') == 'awaiting_task_rules', 'Expected awaiting_task_rules capture')
        fsm.require(plan.get('taskCode') == 'PJF_MANAGE_SERVICE_TYPES' and plan.get('taskValidationStatus') == 'ready' and resources, 'Incorrect or unready task plan')
        sources = envelope.get('nativeSources')
        fsm.require(isinstance(sources, list) and len(sources) == 3, 'Expected exactly three captured native members')
        fsm.require(all(isinstance(x, dict) and set(x) == {'source', 'member', 'text'} and isinstance(x['source'], str) and x['source'] and isinstance(x['text'], str) for x in sources), 'Invalid native capture shape or encoding')
        fsm.require(len({x['source'] for x in sources}) == 1 and tuple(x['member'] for x in sources) == fsm.MEMBERS, 'Unexpected captured source or member order')
        fsm.require(envelope.get('records') == [], 'Unexpected structured records alongside native package')
        expected = envelope.get('expectation')
        fsm.require(isinstance(expected, dict) and set(expected) == {'environment', 'parent', 'children'}, 'Missing in-memory expected parent and children')
        fsm.require(isinstance(expected['environment'], str) and expected['environment'], 'Missing expected environment')
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, 'w') as archive:
            for member in sources:
                archive.writestr(member['member'], member['text'].encode('utf-8'))
        captured = fsm.inspect(buffer.getvalue(), expected['environment'])
        fsm.require(isinstance(expected['parent'], list) and isinstance(expected['children'], list), 'Invalid expected rows')
        fsm.require(captured['tables'][fsm.PARENT] == expected['parent'] and captured['tables'][fsm.CHILD] == expected['children'], 'Captured rows differ from expected parent or requested children')
        facts.append('Captured task metadata, exact native members, headers, fixed parent and unique child identities passed structural checks; rows match the supplied in-memory expectation.')
        facts.append('The supplied expectation and its provenance are not independently verified by this evaluator.')
    except (fsm.ContractError, TypeError, KeyError, ValueError, OSError) as exc:
        errors.append(str(exc) or 'Invalid capture')
    reason = 'Captured inspection alone does not execute the rule graph or verify current target, source provenance, business intent, reference state, audit restrictions, or approval.'
    messages = errors + [reason]
    results = [{'source': x['file'], 'status': 'blocked',
                'issues': [{'severity': 'error', 'message': m} for m in messages], 'changes': []}
               for x in resources]
    return {'status': 'blocked', 'facts': facts, 'errors': errors, 'ruleResults': results}


def main():
    try:
        result = evaluate(json.load(sys.stdin))
    except (ValueError, TypeError) as exc:
        result = {'status': 'blocked', 'facts': [], 'errors': ['Invalid JSON input: ' + str(exc)], 'ruleResults': []}
    json.dump(result, sys.stdout)
    sys.stdout.write('\n')
    return 1


if __name__ == '__main__':
    sys.exit(main())
