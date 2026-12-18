"""Native Community selection intake and metadata readiness, without execution.

Keep file/report/list/hierarchy semantics separate from individual membership and
User Groups. UI saveMemberChain/onMemberSelectionChain and UserAccessGroupVOImpl
establish these destination fields. Mapping availability is not load acceptance.
"""
from copy import deepcopy
from pathlib import PurePath

import community_group_membership_contract as G
import community_membership_input as P
from community_intake_defaults import criteria
from community_parent_proposal import require, fingerprint

METHODS = {
    'CSV': ('ORA_DEST_PERSON_FILE', None),
    'Worker assignment filtered list': ('ORA_WORKER_ASGN_FLTRD_LST', 'membershipCriteriaTypeId'),
    'Learning assignment filtered list': ('ORA_LEARNER_ASGN_FLTRD_LST', 'membershipCriteriaTypeId'),
    'Analysis report': ('ORA_DEST_ANALYSIS', 'reportName'),
    'Hierarchy manager': ('ORA_DEST_ORG', 'membershipCriteriaTypeId'),
    'Directs': ('ORA_DEST_DIRECT', 'membershipCriteriaTypeId'),
}
LIST_METHODS = tuple(name for name in METHODS if 'filtered list' in name)
HIERARCHY_METHODS = ('Hierarchy manager', 'Directs')
DEPENDENCIES = {
    'CSV': ['Qualify the document upload and personAttachment linkage through Data Loader.',
            'Verify the saved file criterion and the resulting membership population.'],
    'Analysis report': ['Resolve one accessible report in its current catalog path.',
                        'Verify report-result identity semantics and resulting membership.'],
    'Hierarchy manager': ['Resolve the exact anchor person and verify full-hierarchy semantics.',
                          'Verify a controlled population containing direct and indirect reports.'],
    'Directs': ['Resolve the exact anchor person and verify direct-report semantics.',
                'Verify direct reports separately from indirect reports and the anchor.'],
}
for name in LIST_METHODS:
    DEPENDENCIES[name] = ['Resolve one active existing list in its correct subscriber/object scope.',
                        'Verify native criterion readback and the resulting membership population.']


def text(value):
    require(isinstance(value, str) and bool(value) and value == value.strip()
            and all(ord(c) >= 32 and ord(c) != 127 for c in value),
            'Use an exact nonblank selection value without surrounding whitespace.')
    return value


def positive_id(value):
    return (isinstance(value, str) and value.isascii() and value.isdecimal()
            and 0 < len(value) <= 18 and int(value) > 0)


def normalize(value):
    require(isinstance(value, dict) and {'method', 'reference', 'role'} <= set(value)
            and not set(value) - {'method', 'reference', 'role', 'evaluation', 'withdraw'},
            'Supply one selection method, reference and role, with optional evaluation and withdrawal.')
    result = deepcopy(value)
    method = result['method']
    require(method in METHODS, 'Select an exact supported native method; distinguish worker and learning filtered lists.')
    require(result['role'] in G.CRITERIA_TYPES,
            'Native criteria support Required or Voluntary. Manager grants retain their separate workflow.')
    ref = result['reference']
    require(isinstance(ref, dict) and set(ref) == {'kind', 'value'}, 'Supply one typed selection reference.')
    text(ref['value'])
    if method in HIERARCHY_METHODS:
        P.reference(ref)
    elif method in LIST_METHODS:
        require(ref['kind'] in ('name', 'id') and (ref['kind'] != 'id' or positive_id(ref['value'])),
                'Select an existing filtered list by exact name or positive ListId.')
    elif method == 'Analysis report':
        require(ref['kind'] == 'name', 'Select the exact catalog report name; Fusion derives its internal source ID.')
    else:
        require(ref['kind'] == 'file' and PurePath(ref['value']).name == ref['value']
                and '\\' not in ref['value'] and ref['value'].lower().endswith('.csv'),
                'Reference a supplied CSV filename; workbook cells cannot select filesystem paths.')
    result.setdefault('withdraw', '')
    result['evaluation'], result['withdraw'], notes = criteria(result.get('evaluation'), result['withdraw'])
    require(result['evaluation'] in G.EVALUATIONS, 'Choose Once or Continuous.')
    require((result['evaluation'] == 'Once' and result['withdraw'] == '') or
            (result['evaluation'] == 'Continuous' and result['withdraw'] in ('Yes', 'No')),
            'Continuous requires an explicit withdrawal choice; leave withdrawal blank for Once.')
    return result, notes


def assess(discovery, method, mode):
    """Assess direct criterion mapping independently of unresolved source readers.

    Reports and files must omit membershipCriteriaTypeId: the backend generates
    it. An attachment's mere registration does not qualify its document route.
    """
    require(discovery.get('status') == 'discovery_complete' and method in METHODS
            and mode in G.EVALUATIONS, 'Use current complete discovery and an exact native method/evaluation.')
    component = discovery.get('components', {}).get('membershipCriteria', {})
    code, identity = METHODS[method]
    fields = ['learningItemNumber', 'RestAction', 'membershipCriteriaType', 'membershipType', 'processingRule']
    if identity:
        fields.append(identity)
    if mode == 'Continuous':
        fields.append('withdrawOnProcessing')
    attrs = component.get('attributes', [])
    names = [a.get('AttributeName') for a in attrs]
    described = component.get('describe_attributes', [])
    gaps = list(component.get('issues', []))
    if component.get('registered') is not True or component.get('parent') != 'learningCommunities':
        gaps.append('Confirm membershipCriteria directly under learningCommunities.')
    if component.get('key_candidates') != {'PARENT': ['learningItemNumber'], 'LOCAL': ['membershipCriteriaId']}:
        gaps.append('Confirm direct criterion parent/local key mapping.')
    if component.get('supported_actions') not in ('MERGE', 'MERGE_DELETE') or 'POST' not in component.get('collection_methods', []):
        gaps.append('Confirm registered MERGE and described collection POST.')
    missing = [f for f in fields if names.count(f) != 1 or component.get('template_columns', []).count(f) != 1]
    if missing:
        gaps.append('Missing or ambiguous loader fields: '+', '.join(missing)+'.')
    if names.count('processingRule') == 1:
        gaps.extend(G.processing_rule_gaps(G.EVALUATIONS[mode],
            next(a for a in attrs if a['AttributeName'] == 'processingRule'),
            next((a for a in described if a.get('name') == 'processingRule'), None)))
    for field in fields[2:]:
        matches = [a for a in described if a.get('name') == field]
        if len(matches) != 1 or matches[0].get('updatable') is not True or matches[0].get('allowChanges') not in (None, 'always', 'inCreate'):
            gaps.append('Confirm create writability: '+field+'.')
    for attr in attrs:
        field = attr.get('AttributeName')
        if attr.get('MandatoryStatusCode') == 'ORA_W' and field not in fields:
            gaps.append('Resolve additional mandatory create mapping: '+str(field)+'.')
    attachment = discovery.get('components', {}).get('personAttachment', {})
    dependencies = list(DEPENDENCIES[method])
    if method == 'CSV' and (attachment.get('registered') is not True or attachment.get('parent') != 'membershipCriteria'):
        gaps.append('Confirm personAttachment directly under membershipCriteria.')
    if mode == 'Continuous':
        dependencies.append('Verify subsequent population changes and the requested withdrawal behavior.')
    return {'status': 'registration_incomplete' if gaps else 'mapping_available',
            'method': method, 'evaluation': mode, 'component': 'membershipCriteria',
            'selection_type': code, 'reference_field': identity, 'fields': fields,
            'missing_registered_fields': missing, 'gaps': gaps, 'qualification_dependencies': dependencies,
            'metadata_fingerprint': fingerprint({'component': component, 'fields': fields,
                'selection_type': code, 'attachment': attachment if method == 'CSV' else None}),
            'write_eligible': False, 'execution_ready': False, 'live_acceptance': 'not_verified'}


def matrix(discovery):
    return {method: {mode: assess(discovery, method, mode) for mode in G.EVALUATIONS}
            for method in METHODS}
