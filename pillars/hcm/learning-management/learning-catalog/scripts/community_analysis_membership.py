"""Native Analysis criteria with server-generated source identities.

Catalog lookup qualifies a report name, not its audience. Fusion validates and
executes the report; exact criterion/profile records establish the saved result.
"""
from copy import deepcopy
from pathlib import Path

import community_analysis_report as A
import community_hierarchy_membership as Q

N, C, M = Q.N, Q.C, Q.M
require, fingerprint = Q.require, Q.fingerprint
METHOD = 'Analysis report'


class Reads(A.Reads):
    read_roots = Q.Reads.read_roots


def selection(reads, intent):
    result = A.select(A.catalog(reads.exchange), intent['reference']['value'])
    # Unrelated catalog entries do not change this selected report's identity.
    result.pop('catalog_fingerprint')
    result.update(intent=deepcopy(intent), selection_id=result['report_name'], complete=True)
    return {**result, 'snapshot_fingerprint': fingerprint(result)}


def select(criteria, report_name, intent):
    same = [r for r in criteria if r.get('membershipCriteriaType') == 'ORA_DEST_ANALYSIS'
            and r.get('membershipType') == C.G.CRITERIA_TYPES[intent['role']]]
    require(all(isinstance(r.get('reportName'), str) and r['reportName'] for r in same),
            'An existing Analysis criterion has no report name; reconcile it before another create.')
    matches = [r for r in same if r['reportName'] == report_name]
    if not matches:
        return {'status': 'candidate'}
    require(len(matches) == 1 and C.positive_id(str(matches[0].get('membershipCriteriaId')))
            and C.positive_id(str(matches[0].get('membershipCriteriaTypeId'))),
            'Resolve one saved Analysis criterion and its generated source ID.')
    row = matches[0]
    withdrawal = (row.get('withdrawOnProcessing') in (None, 'N') if intent['evaluation'] == 'Once'
                  else row.get('withdrawOnProcessing') == ('Y' if intent['withdraw'] == 'Yes' else 'N'))
    require(row.get('processingRule') == C.G.EVALUATIONS[intent['evaluation']] and withdrawal,
            'Existing Analysis criterion settings differ; reconcile without overwriting.')
    require(row.get('membershipCriteriaStatus') in ('ORA_ASSIGN_NEW', 'ORA_ASSIGN_ACTIVE'),
            'Existing Analysis criterion is inactive or unknown; reconcile it.')
    return {'status': 'no_op' if row['membershipCriteriaStatus'] == 'ORA_ASSIGN_ACTIVE' else 'pending',
            'criterion_id': str(row['membershipCriteriaId'])}


def report_names(criteria):
    return {str(c['membershipCriteriaId']): c.get('reportName') for c in criteria}


def prepare(discovery, parent, roles, criteria, intent, selected, route):
    intent, notes = C.normalize(intent)
    require(intent['method'] == METHOD and selected.get('intent') == intent
            and selected.get('complete') is True and selected.get('population_verified') is False
            and selected.get('selection_id') == intent['reference']['value']
            and selected.get('source') == A.PATH
            and selected.get('snapshot_fingerprint') == fingerprint(
                {k: v for k, v in selected.items() if k != 'snapshot_fingerprint'}),
            'Use the current exact Analysis report catalog selection.')
    require(route.get('qualified') is True and route.get('resource') == Q.ROOT,
            'Qualify the native profile readback route before creation.')
    existing = select(criteria, selected['selection_id'], intent)
    mapping, section = N.criterion_section(discovery, parent, intent, selected['selection_id'])
    return {'intent': intent, 'notes': notes, 'mapping': mapping, 'selection': existing,
            'source': {'selection': deepcopy(selected)}, 'readback_route': route,
            'baseline': N.baseline(parent, roles, criteria), 'baseline_report_names': report_names(criteria),
            'load_row_count': 1, 'write_eligible': False, 'advance_population_verified': False,
            'status': 'ready_for_session_validation' if existing['status'] == 'candidate' else 'requires_reconciliation',
            'section': section if existing['status'] == 'candidate' else None}


def prepare_membership(project, task, number, intent, *, factory=Reads):
    intent, _ = C.normalize(intent)
    require(intent['method'] == METHOD, 'Select Analysis report for this route.')
    project = Path(project).resolve(); reads = factory(project, task=task)
    binding = M.W.binding(project, reads)
    parent = M.O.find(reads, {'number': number})
    require(parent.get('learningItemStatus') == 'ORA_ACTIVE', 'An active Community is required.')
    roles, criteria = M.child_rows(reads, parent, 'userAccess'), M.child_rows(reads, parent, 'membershipCriteria')
    request = {'task': task, 'operation': 'membership', 'membership_operation': 'add_member',
               'environment': reads.environment, 'host': reads.host, 'runbook_ref': reads.runbook_ref,
               'principal': '', 'object_key': str(parent['learningItemId']), 'inputs': intent,
               'scope': {}, 'execution_route': 'data_loader'}
    bound, evidence = M.O.foundations.collect(request, project)
    M.authorize(bound, evidence, reads.session_person(bound['principal']), roles)
    schema, registration = reads.loader()
    discovery = M.M.assess(schema, registration, reads.get(M.O.R.ROOT + '/describe'))
    evidence.setdefault('read_observations', {})['loader_registration'] = M.O.preflight.loader_observation(evidence, schema, registration)
    access = M.O.preflight.assess_loader_access(bound, evidence)
    require(access['status'] == 'satisfied' or M.O.preflight.permits_loader_assessment(access),
            'Loader access assessment incomplete.', 'auth/authz')
    selected = selection(reads, intent)
    route = Q.qualify_result_route(reads, parent, intent['role'])
    result = prepare(discovery, parent, roles, criteria, intent, selected, route)
    require(M.W.binding(project, reads) == binding, 'Analysis environment or Run Book changed.')
    return reads, {**result, 'task': task, 'number': number, 'binding': binding,
                   'environment': reads.environment, 'loader_access': access}


def verify(case, parent, roles, criteria, result):
    local = deepcopy(case)
    local['source']['population'] = {'person_ids': result['person_ids']}
    observed = N.verify(local, parent, roles, criteria, selector=select)
    current_names = report_names(criteria)
    names_preserved = all(k in current_names and current_names[k] == v
                          for k, v in case['baseline_report_names'].items())
    preserved = observed['preserved'] and names_preserved
    done = preserved and observed['status'] == result['status'] == 'verified'
    return {**observed, 'status': 'verified' if done else 'preservation_conflict'
            if not preserved else 'processing_failed' if result['error_count'] else 'pending',
            'preserved': preserved, 'roles_verified': done,
            'server_audience_count': result['server_count'], 'observed_records': result['observed_count'],
            'active_record_count': result['active_record_count'], 'assignment_error_count': result['error_count'],
            'awaiting_profile': result.get('awaiting_profile', False),
            'audience_count_known': result.get('audience_count_known', True),
            'displayed_source_count': result.get('displayed_source_count'),
            'audience_count_basis': result.get('count_basis'),
            'verification_basis': result['verification_basis'], 'advance_population_verified': False,
            'independent_report_execution_verified': False}
