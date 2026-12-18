#!/usr/bin/env python3
"""Validate an owned sparse configuration delta locally; no network or loader calls."""
import argparse
import json
import re
import math
from pathlib import Path

AREA = Path(__file__).resolve().parents[1]
TASKS = {'defaults': 'configure-learning-defaults', 'background': 'configure-background-processing'}


def require_capability(name, field, capabilities):
    if name.startswith('evaluation'):
        raise ValueError(f'{name}: Configure Evaluation is excluded from updates')
    if field.get('updatable') is False:
        raise ValueError(f'{name}: read-only server property; PATCH is not supported')
    if field.get('availability', {}).get('status') != 'supported':
        raise ValueError(f'{name}: unclassified configuration field')


def validate_effective(delta, current):
    effective = {**current, **delta}
    for prefix in ('catalogManager', 'learnerCommunity'):
        expiration = prefix + 'CourseCompletionExpirationRule'
        conflict = prefix + 'CourseCompletionConflictRule'
        if {expiration, conflict} & delta.keys():
            pairs = {'ORA_EXEMPT_LEARNING': 'ORA_ALLOW_LEARNER_CLAIM_COMPL',
                     'ORA_RETAKE_LEARNING': 'ORA_FORCE_RETAKE_EXP_COMPL_DD'}
            if effective.get(expiration) not in pairs or effective.get(conflict) != pairs[effective[expiration]]:
                raise ValueError(f'{prefix}: expiration/conflict pair requires an explicit consistent choice')
    # Assign As is not a dependency of unrelated community-created conflict rules.
    learner_fields = [k for k in delta if k.startswith('learner') and not k.startswith('learnerCommunity')]
    if learner_fields and not effective.get('learnerAssignAs'):
        raise ValueError('learnerAssignAs: valid effective value required for confirmed learner-management save')


def prepare(task, request, current, lookups=None, capabilities=None):
    fields = {f['name']: f for f in json.loads(
        (AREA / TASKS[task] / 'references/fields.json').read_text())['fields']}
    if set(request) != {'configKeyId', 'changes'} or not isinstance(request['changes'], dict):
        raise ValueError('Expected configKeyId and a changes object only')
    identity = request['configKeyId']
    if isinstance(identity, bool) or not re.fullmatch(r'[0-9]+', str(identity)):
        raise ValueError('configKeyId must be an integer identity from current readback')
    if str(identity) != str(current.get('configKeyId')):
        raise ValueError('Configuration identity does not match baseline')
    delta, unchanged = {}, []
    for name, value in request['changes'].items():
        if name not in fields:
            raise ValueError(f'{name}: unknown, read-only or owned by another task')
        if name not in current:
            raise ValueError(f'{name}: missing current baseline value')
        if value is None:
            raise ValueError(f'{name}: explicit clearing requires verified nullable and loader semantics')
        if value == '':
            unchanged.append(name)
            continue
        f = fields[name]
        if value == current[name]:
            unchanged.append(name)
            continue
        require_capability(name, f, capabilities)
        evidence = (capabilities or {}).get(name, {})
        wire_type = f['type']
        if evidence.get('wire_type') == 'boolean' and evidence.get('loader_boolean_verified') is True:
            wire_type = 'boolean'
        lookup = f.get('lookup_type')
        if lookup == 'YES_NO':
            choices = {'yes': 'Y', 'y': 'Y', 'no': 'N', 'n': 'N'}
            value = choices.get(str(value).lower(), value)
            if value not in ('Y', 'N'):
                raise ValueError(f'{name}: expected Y or N')
        elif lookup:
            if value not in (lookups or {}).get(lookup, []):
                raise ValueError(f'{name}: code requires current {lookup} lookup evidence')
        numeric = (name.startswith('processing') and
                   any(x in name for x in ('MaximumParallelJobs','MaximumThreads','MaximumConcurrentProcesses')))
        if numeric:
            if isinstance(value, bool) or not re.fullmatch(r'[0-9]+', str(value)) or int(value) < 1:
                raise ValueError(f'{name}: positive whole number required')
            limits = {'processingVideoTranscodingMaximumConcurrentProcesses': 5,
                      'processingCoverArtMaximumConcurrentProcesses': 50,
                      'processingElearningPackageMaximumConcurrentProcesses': 50,
                      'processingLearningIndexMaximumConcurrentProcesses': 20}
            maximum = limits.get(name)
            if name.startswith(('processingElearningUI', 'processingElearningBulk')):
                maximum = 5 if 'Video' in name else 50
            evidence = (capabilities or {}).get(name, {})
            if name.startswith(('processingAssignments', 'processingUserAccess')):
                mode = evidence.get('execution_mode')
                if mode in ('bulk', 'on_demand'):
                    maximum = 200 if mode == 'bulk' else 20
            elif not maximum:
                bound = evidence.get('maximum')
                if bound is not None:
                    if isinstance(bound, bool) or not isinstance(bound, int) or bound < 1:
                        raise ValueError(f'{name}: supported maximum must be a positive whole number')
                    maximum = bound
            if maximum and int(value) > maximum:
                raise ValueError(f'{name}: maximum is {maximum}')
            value = str(value)
        if name == 'alertInstructorLedReminderDays':
            if isinstance(value, bool) or not re.fullmatch(r'[0-9]+', str(value)):
                raise ValueError(f'{name}: nonnegative whole days required; zero means same-day')
            value = str(value) if f['type'] == 'string' else int(value)
        if name == 'alertCalendarOrganizerEmail':
            if not isinstance(value, str) or not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+', value):
                raise ValueError(f'{name}: valid organizer email required')
        if name == 'catalogVILTAutomaticCompletionPercent':
            if isinstance(value, bool) or not re.fullmatch(r'\d+(\.\d+)?', str(value)) or not 0 <= float(value) <= 100:
                raise ValueError(f'{name}: percentage must be between 0 and 100')
            value = str(value)
        if wire_type == 'number' and (isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value)):
            raise ValueError(f'{name}: expected number wire value')
        if wire_type == 'boolean' and not isinstance(value, bool):
            raise ValueError(f'{name}: expected Boolean wire value')
        if wire_type == 'string' and not isinstance(value, str):
            raise ValueError(f'{name}: expected string wire value')
        if isinstance(value, str) and f.get('maxLength') and len(value) > int(f['maxLength']):
            raise ValueError(f'{name}: exceeds maximum length')
        if value == current[name]:
            unchanged.append(name)
        else:
            delta[name] = value
    validate_effective(delta, current)
    return {'businessObject':'learningConfigurations','operation':'update','configKeyId':identity,
            'changes':delta,'unchanged':unchanged,'status':'prepared' if delta else 'unchanged'}



def prepare_combined(request, current, lookups=None, capabilities=None):
    """Partition one record by ownership; return sparse delta and validation scopes.

    Field validation only: task rule plans still enforce references and semantics.
    """
    if set(request) != {'configKeyId', 'changes'} or not isinstance(request['changes'], dict):
        raise ValueError('Expected configKeyId and a changes object only')
    owners = {}
    for task, folder in TASKS.items():
        for field in json.loads((AREA / folder / 'references/fields.json').read_text())['fields']:
            name = field['name']
            if name in owners:
                raise ValueError(f'{name}: ambiguous field ownership')
            owners[name] = task
    partitions = {task: {} for task in TASKS}
    for name, value in request['changes'].items():
        if name not in owners:
            raise ValueError(f'{name}: unknown or read-only field')
        partitions[owners[name]][name] = value
    results = {task: prepare(task, {'configKeyId': request['configKeyId'], 'changes': values},
                             current, lookups, capabilities) for task, values in partitions.items() if values}
    if not results:
        prepare('defaults', request, current, lookups, capabilities)
    delta = {name: value for result in results.values() for name, value in result['changes'].items()}
    return {'businessObject': 'learningConfigurations', 'operation': 'update',
            'configKeyId': request['configKeyId'], 'changes': delta,
            'unchanged': [name for result in results.values() for name in result['unchanged']],
            'taskResults': results, 'status': 'prepared' if delta else 'unchanged'}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--task', required=True, choices=[*TASKS, 'combined'])
    p.add_argument('--input', type=Path, required=True)
    p.add_argument('--current', type=Path, required=True)
    p.add_argument('--lookups', type=Path)
    p.add_argument('--capabilities', type=Path, help='Trusted current target applicability/mapping evidence; never derive from workbook input')
    p.add_argument('--output', type=Path)
    p.add_argument('--dry-run', action='store_true')
    a = p.parse_args()
    try:
        args = (json.loads(a.input.read_text()), json.loads(a.current.read_text()),
                json.loads(a.lookups.read_text()) if a.lookups else None,
                json.loads(a.capabilities.read_text()) if a.capabilities else None)
        result = prepare_combined(*args) if a.task == 'combined' else prepare(a.task, *args)
        text = json.dumps(result, indent=2) + '\n'
        if a.output and not a.dry_run:
            # Exclusive creation protects prior execution inputs from accidental overwrite.
            with a.output.open('x', encoding='utf-8') as stream:
                stream.write(text)
        else:
            print(text, end='')
        return 0
    except (ValueError, OSError, TypeError, KeyError) as exc:
        print(json.dumps({'status':'error','message':str(exc)}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
