"""Read-only qualification of later Analysis population changes.

Separate from initial-addition verification and ESS submission. Callers supply
the independently checked report populations; these functions authorize no
report edit, load, or processing request. Missing records never prove withdrawal.
"""
import community_analysis_membership as A

Q, N, C = A.Q, A.N, A.C
require, fingerprint = A.require, A.fingerprint
ACTIVE = N.B.ACTIVE
WITHDRAWN = 'ORA_ASSN_REC_WITHDRAWN'
RECORD_FIELDS = ('assignmentRecordId', 'assignmentProfileId', 'learningItemId',
                 'assignedToId', 'assignmentType', 'assignmentStatus',
                 'assignmentProcessingStatus')


def _people(values):
    require(isinstance(values, list) and all(isinstance(p, str) and C.positive_id(p)
            for p in values) and len(values) == len(set(values)),
            'Provide an exact, duplicate-free report population of person IDs.')
    return set(values)


def capture(reads, number, intent):
    """Read complete bounded profiles and roles through the existing adapter."""
    intent, _ = C.normalize(intent)
    require(intent['method'] == A.METHOD, 'Select an Analysis report criterion.')
    binding = A.M.W.binding(reads.project, reads)
    parent = A.M.O.find(reads, {'number': number})
    roles = A.M.child_rows(reads, parent, 'userAccess')
    criteria = A.M.child_rows(reads, parent, 'membershipCriteria')
    selected = A.select(criteria, intent['reference']['value'], intent)
    require(selected['status'] == 'no_op', 'The baseline criterion must be active.')
    criterion = next(c for c in criteria if str(c['membershipCriteriaId']) == selected['criterion_id'])
    matches, alternatives = [], []
    for profile in Q.profiles(reads, parent, intent['role']):
        children = Q.child(reads, profile, 'learningAssignmentProfileCriteria',
                           'assignmentProfileCriteriaId', Q.MAX_PROFILES)
        records = Q.child(reads, profile, 'assignmentProfileRecords',
                          'assignmentRecordId', Q.MAX_RECORDS)
        exact = [c for c in children if str(c.get('assignmentProfileCriteriaId'))
                 == str(criterion['membershipCriteriaId'])]
        if not exact:
            alternatives.extend(str(r['assignedToId']) for r in records
                if r.get('assignmentStatus') == ACTIVE and C.positive_id(str(r.get('assignedToId'))))
            continue
        require(len(children) == len(exact) == 1,
                'Isolate the selected criterion from other profile audiences.')
        child = exact[0]
        require(str(child.get('assignmentProfileId')) == str(profile['assignmentProfileId'])
                and child.get('assignmentProfileCriteriaType') == criterion['membershipCriteriaType']
                and str(child.get('assignmentProfileCriteriaTypeId')) == str(criterion['membershipCriteriaTypeId'])
                and profile.get('processingRule') == criterion['processingRule']
                and profile.get('withdrawOnProcessing') == criterion['withdrawOnProcessing'],
                'Analysis profile identity or evaluation settings differ.')
        matches.append((profile, records))
    require(len(matches) == 1, 'Resolve exactly one profile for this Analysis criterion.')
    profile, records = matches[0]
    for row in records:
        require(str(row.get('assignmentProfileId')) == str(profile['assignmentProfileId']),
                'A returned record belongs to another profile.')
        # Pending records can lack generated identities; keep them unverified.
        if row.get('assignmentStatus') in (ACTIVE, WITHDRAWN):
            require(C.positive_id(str(row.get('assignmentRecordId')))
                    and C.positive_id(str(row.get('assignedToId')))
                    and str(row.get('learningItemId')) == str(parent['learningItemId'])
                    and row.get('assignmentType') == C.G.CRITERIA_TYPES[intent['role']],
                    'A terminal record has a different person, Community or role.')
    require(A.M.W.binding(reads.project, reads) == binding, 'Environment or Run Book changed.')
    result = {'binding': binding, 'number': number, 'intent': intent,
              'baseline': N.baseline(parent, roles, criteria),
              'report_names': A.report_names(criteria),
              'criterion_id': str(criterion['membershipCriteriaId']),
              'source_id': str(criterion['membershipCriteriaTypeId']),
              'profile_id': str(profile['assignmentProfileId']),
              'profile_status': profile.get('assignmentProfileStatus'),
              'records': [{k: r.get(k) for k in RECORD_FIELDS} for r in records],
              'alternative_active_person_ids': sorted(set(alternatives)),
              'complete': True}
    return {**result, 'snapshot_fingerprint': fingerprint(result)}


def _check(snapshot):
    require(snapshot.get('complete') is True and snapshot.get('snapshot_fingerprint')
            == fingerprint({k: v for k, v in snapshot.items() if k != 'snapshot_fingerprint'}),
            'Use an intact, complete transition snapshot.')


def verify(before, after, *, report_before, report_after):
    """Compare explicit report populations with exact assignment/role evidence.

The qualification target must start with exactly the report baseline in the
selected profile. Other profiles cannot retain a selected removed membership.
Such overlap requires its own acceptance case, never a false withdrawal pass.
"""
    _check(before); _check(after)
    initial, changed = _people(report_before), _people(report_after)
    require(initial, 'A nonempty independently checked baseline is required.')
    require(all(before[k] == after[k] for k in
                ('binding', 'number', 'intent', 'criterion_id', 'source_id', 'profile_id')),
            'Selected report, profile, Community or evaluation changed.')
    intent = before['intent']
    require(intent['method'] == A.METHOD, 'Only Analysis transitions are qualified here.')
    expected = (initial if intent['evaluation'] == 'Once' else changed
                if intent['withdraw'] == 'Yes' else initial | changed)
    removed = initial - expected
    require(not removed.intersection(before['alternative_active_person_ids'])
            and not removed.intersection(after['alternative_active_person_ids']),
            'Another active profile may retain the removed person; isolate this test.')

    def records(snapshot, *, allow_unresolved=False):
        result, unresolved = {}, []
        for row in snapshot['records']:
            # Fusion can return a failed/pending assignment before generating
            # its person and record identities. Retain it as unsuccessful
            # processing evidence, never as a missing or withdrawn person.
            if (allow_unresolved and row.get('assignedToId') is None
                    and row.get('assignmentRecordId') is None
                    and row.get('assignmentStatus') not in (ACTIVE, WITHDRAWN)):
                unresolved.append(row)
                continue
            person = str(row.get('assignedToId'))
            require(C.positive_id(person) and person not in result,
                    'Missing or repeated result person; reconcile before qualification.')
            result[person] = row
        return result, unresolved

    prior, _ = records(before)
    current, unresolved = records(after, allow_unresolved=True)
    require(set(prior) == initial and all(r['assignmentStatus'] == ACTIVE
            and r['assignmentProcessingStatus'] == 'ORA_CREATED' for r in prior.values()),
            'The exact profile must have a fully active, isolated initial population.')
    role_type = C.G.ROLES[intent['role']]
    prior_roles = before['baseline']['roles']
    current_roles = after['baseline']['roles']
    current_by_key = {r['userAccessNumber']: r for r in current_roles}
    require(all(sum(r['userAccessPersonId'] == p and r['userAccessType'] == role_type
                    and r['userAccessStatus'] == ACTIVE for r in prior_roles) == 1 for p in initial),
            'The initial Community roles must match the report baseline.')
    allowed_removed_keys = {r['userAccessNumber'] for r in prior_roles
        if r['userAccessPersonId'] in removed and r['userAccessType'] == role_type}
    preserved = (before['baseline']['parent'] == after['baseline']['parent']
        and before['baseline']['settings'] == after['baseline']['settings']
        and before['baseline']['criteria'] == after['baseline']['criteria']
        and before['report_names'] == after['report_names']
        and all(current_by_key.get(r['userAccessNumber']) == r for r in prior_roles
                if r['userAccessNumber'] not in allowed_removed_keys))
    outcomes = []
    for person in sorted(expected | removed):
        record = current.get(person)
        roles = [r for r in current_roles if r['userAccessPersonId'] == person
                 and r['userAccessType'] == role_type and r['userAccessStatus'] == ACTIVE]
        if person in removed:
            done = bool(record and record['assignmentStatus'] == WITHDRAWN and not roles
                        and record['assignmentProcessingStatus'] == 'ORA_CREATED'
                        and str(record['assignmentRecordId']) == str(prior[person]['assignmentRecordId']))
            state = 'withdrawn' if done else 'withdrawal_unverified'
        else:
            done = bool(record and record['assignmentStatus'] == ACTIVE
                        and record['assignmentProcessingStatus'] == 'ORA_CREATED' and len(roles) == 1)
            state = 'active' if done else 'membership_unverified'
        outcomes.append({'person_id': person, 'status': state, 'verified': done})
    errors = sum(r.get('assignmentStatus') == 'ORA_ASSN_REC_ERRORED'
                 or r.get('assignmentProcessingStatus') == 'ORA_ERROR' for r in after['records'])
    unexpected = set(current) - (expected | removed)
    known_keys = {r['userAccessNumber'] for r in prior_roles}
    unexpected_roles = [r for r in current_roles if r['userAccessNumber'] not in known_keys
                        and not (r['userAccessPersonId'] in expected - initial
                                 and r['userAccessType'] == role_type and r['userAccessStatus'] == ACTIVE)]
    done = (preserved and not errors and not unexpected and not unexpected_roles and not unresolved
            and after['profile_status'] == 'ORA_ASSIGN_ACTIVE'
            and all(r['verified'] for r in outcomes))
    return {'status': 'verified' if done else 'preservation_conflict' if not preserved
            or unexpected_roles else 'processing_failed' if errors else 'pending',
            'preserved': preserved and not unexpected_roles,
            'outcomes': outcomes, 'assignment_error_count': errors,
            'unexpected_record_count': len(unexpected), 'unresolved_record_count': len(unresolved),
            'expected_added_count': len(expected - initial), 'expected_withdrawn_count': len(removed),
            'report_population_verified_by_caller': True, 'write_eligible': False,
            'ess_attribution_verified': False}
