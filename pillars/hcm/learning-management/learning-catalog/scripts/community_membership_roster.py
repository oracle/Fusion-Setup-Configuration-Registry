"""Read a minimal membership roster for exact Communities using owner reads.

This is a read-only helper for constructing named, approval-gated removals.
It never writes Fusion or persists person-bearing results.
"""
from pathlib import Path

import community_parent_operations as O
import community_association_workflow as W
import community_membership_live as M
from community_create_resolver import module
from community_parent_proposal import require

TASKS = ('manage-official-communities', 'manage-topics', 'manage-categories')
ROLE_LABELS = {
    'ORA_CMNTY_MANAGER': 'Manager',
    'ORA_CMNTY_REQUIRED_MEMBER': 'Required',
    'ORA_CMNTY_REGULAR_MEMBER': 'Voluntary',
}


def inspect(project, targets, preserve_name):
    require(isinstance(preserve_name, str) and preserve_name.strip() == preserve_name
            and bool(preserve_name), 'Supply the exact retained person name.')
    require(isinstance(targets, list) and len(targets) == 3,
            'Supply one exact community title for Official, Topic and Category.')
    require(all(isinstance(x, dict) and set(x) == {'task', 'title'}
                and x['task'] in TASKS and isinstance(x['title'], str) and x['title'].strip() == x['title']
                and x['title'] for x in targets), 'Invalid exact community selection.')
    require({x['task'] for x in targets} == set(TASKS),
            'Select exactly one community for each supported type.')

    first_reads = O.LiveProvider(project, task=TASKS[0])
    owner = module('membership_roster_person_owner',
                   'pillars/hcm/learning-management/learning-audience/scripts/person_lookup.py')
    person_reads = owner.SharedPersonReads(O.R.REPO / 'core/auth/fusionEnv.properties',
                                           first_reads.host, first_reads.environment)
    context = {'origin': first_reads.host, 'environment': first_reads.environment}
    preserved = owner.lookup(person_reads.get, {'kind': 'full_name', 'value': preserve_name}, context)
    require(preserved.get('status') == 'resolved', 'Preserved person did not resolve uniquely.')
    preserved_id = str(preserved['person']['PersonId'])

    results = []
    for target in targets:
        task, title = target['task'], target['title']
        reads = O.LiveProvider(project, task=task)
        binding = W.binding(Path(project).resolve(), reads)
        require(reads.host == first_reads.host and reads.environment == first_reads.environment,
                'Selected Community environment changed.')
        parent = O.find(reads, {'title': title})
        require(parent.get('learningItemStatus') == 'ORA_ACTIVE', 'Selected Community is not Active.')
        roles = M.child_rows(reads, parent, 'userAccess')

        by_person = {}
        unresolved = 0
        for role in roles:
            status = role.get('userAccessStatus')
            person_id = role.get('userAccessPersonId')
            role_code = role.get('userAccessType')
            if status != 'ORA_ASSN_REC_ACTIVE' or role_code not in ROLE_LABELS:
                continue
            require(person_id is not None, 'Active role has no person identity; roster is incomplete.')
            pid = str(person_id)
            person = owner.lookup(person_reads.get, {'kind': 'person_id', 'value': pid}, context)
            if person.get('status') != 'resolved':
                unresolved += 1
                continue
            worker = person['person']
            name = worker.get('DisplayName') or worker.get('FullName')
            require(isinstance(name, str) and bool(name.strip()), 'Resolved person has no display name.')
            item = by_person.setdefault(pid, {'name': name, 'preserve': pid == preserved_id, 'roles': []})
            item['roles'].append(ROLE_LABELS[role_code])
        require(W.binding(Path(project).resolve(), reads) == binding,
                'Project Run Book binding changed during roster read.')
        roster = sorted(
            ({'name': v['name'], 'roles': sorted(set(v['roles'])), 'preserve': v['preserve']}
             for v in by_person.values()), key=lambda x: (x['name'].casefold(), x['roles']))
        results.append({
            'task': task,
            'title': parent.get('learningItemTitle'),
            'number': parent.get('learningItemNumber'),
            'active_role_roster': roster,
            'pending_or_inactive_role_count': sum(1 for r in roles if r.get('userAccessStatus') != 'ORA_ASSN_REC_ACTIVE'),
            'unrecognized_active_role_count': sum(1 for r in roles if r.get('userAccessStatus') == 'ORA_ASSN_REC_ACTIVE'
                                                   and r.get('userAccessType') not in ROLE_LABELS),
            'unresolved_active_people_count': unresolved,
            'member_removal_preflight_possible': unresolved == 0 and not any(
                r.get('userAccessStatus') == 'ORA_ASSN_REC_ACTIVE' and r.get('userAccessType') not in ROLE_LABELS
                for r in roles),
            'manager_count': sum(1 for r in roles if r.get('userAccessType') == 'ORA_CMNTY_MANAGER'
                                 and r.get('userAccessStatus') == 'ORA_ASSN_REC_ACTIVE'),
            'active_role_roster_complete': unresolved == 0 and not any(
                r.get('userAccessStatus') == 'ORA_ASSN_REC_ACTIVE' and r.get('userAccessType') not in ROLE_LABELS
                for r in roles),
            'roster_complete': unresolved == 0 and not any(
                r.get('userAccessStatus') == 'ORA_ASSN_REC_ACTIVE' and r.get('userAccessType') not in ROLE_LABELS
                for r in roles),
            'write_eligible': False,
        })
    require(first_reads.host == O.LiveProvider(project, task=TASKS[0]).host,
            'Selected environment changed during roster read.')
    return {'status': 'read_complete', 'communities': results, 'write_eligible': False}


def main():
    import argparse
    import json
    import sys
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project-root', type=Path, required=True)
    parser.add_argument('--input-stdin', action='store_true', required=True)
    args = parser.parse_args()
    try:
        project = args.project_root.resolve(strict=True)
        require(project.is_relative_to(O.R.REPO / 'project'), 'Select a repository project.')
        request = json.load(sys.stdin)
        require(isinstance(request, dict) and set(request) == {'targets', 'preserve_name'}, 'Input requires exact community targets and retained person name.')
        result = inspect(project, request['targets'], request['preserve_name'])
        # The durable run record is deliberately redacted; person-bearing roster stays in memory/stdout only.
        W.record_run(project, 'membership_roster', 'read_complete', [])
        print(json.dumps(result))
        return 0
    except (OSError, ValueError, KeyError, TypeError):
        print(json.dumps({'status': 'blocked', 'message': 'Read-only roster lookup failed; no preview or mutation.',
                          'write_eligible': False}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
