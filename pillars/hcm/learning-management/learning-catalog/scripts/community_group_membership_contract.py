"""Existing User Group intake and independent direct-criteria capability checks.

Source: Community saveMemberChain.js maps ORA_LEARNING_ORGANIZATION to the
selected learningOrganizationId, sends membershipType and processingRule, and
requires an explicit withdrawOnProcessing choice for automatic evaluation.
This is not the separate memberGroup resource. No submission is enabled here.
"""
from copy import deepcopy
from community_parent_proposal import require, fingerprint
from community_membership_preparation import TYPES

TYPE = 'ORA_LEARNING_ORGANIZATION'
ROLES = {name.title(): code for name, code in TYPES.items()}
# Criteria use assignment events; userAccess readback uses the role codes above.
CRITERIA_TYPES = {'Required': 'ORA_REQUIRE_ASSIGNMENT', 'Voluntary': 'ORA_JOIN_ASSIGNMENT'}
EVALUATIONS = {'Once': 'ORA_WLF_ASSGN_PRULE_ONE_TIME', 'Continuous': 'ORA_WLF_ASSGN_PRULE_AUTOMATIC'}
ONCE_SOURCE = 'UserAccessGroupVORowImpl.create: omitted processingRule sets processingRule=N and withdrawOnProcessing=N'


def processing_rule_gaps(code, attribute, described=None):
    """Validate only membershipCriteria.processingRule's public string enum.

    UserAccessGroupVORowImpl translates the two public codes to DynEnabled N/Y.
    Metadata can inherit that storage attribute's precision of one. Preserve the
    captured length and full public code; other short/invalid lengths still fail.
    See tests/development/community-processing-rule-qualification.md.
    """
    if code not in EVALUATIONS.values():
        return ['Use a supported public membershipCriteria.processingRule code; do not supply N/Y.']
    if attribute.get('AttributeName') != 'processingRule':
        return ['The public-code length policy applies only to membershipCriteria.processingRule.']
    described = described or {}
    string_types = {'DataType': ('String', 'string'),
                    'AttributeDatatype': ('ORA_VARCHAR', 'ORA_VARCHAR2', 'VARCHAR', 'VARCHAR2')}
    if (any(attribute.get(key) is not None and attribute[key] not in allowed
            for key, allowed in string_types.items())
            or described.get('type') not in (None, 'string')):
        return ['Confirm string metadata for membershipCriteria.processingRule.']
    length = attribute.get('DataLength')
    if length is None:
        return []
    if (isinstance(length, bool) or not str(length).isascii()
            or not str(length).isdecimal() or int(length) <= 0):
        return ['Confirm a positive registered DataLength for membershipCriteria.processingRule.']
    if int(length) == 1 or int(length) >= len(code):
        return []
    return ['membershipCriteria.processingRule has registered DataLength ' + str(length)
            + ', but the selected public code requires ' + str(len(code))
            + ' characters. Check the current mapping; only the known storage precision of 1 '
            'has a public-code interpretation. Do not substitute N/Y or truncate the code.']


def group_reference(ref):
    require(isinstance(ref, dict) and set(ref) == {'kind', 'value'} and ref['kind'] in ('name', 'number')
            and isinstance(ref['value'], str) and bool(ref['value'].strip())
            and ref['value'] == ref['value'].strip() and not any(ord(c) < 32 for c in ref['value']),
            'Select an existing User Group by exact Name or Number.')
    return deepcopy(ref)


def normalize(value):
    require(isinstance(value, dict) and {'group', 'role'} <= set(value)
            and not set(value) - {'group', 'role', 'evaluation', 'withdraw'},
            'Supply User Group and role, with supported evaluation and withdrawal choices.')
    from community_intake_defaults import criteria
    value = deepcopy(value)
    value.setdefault('withdraw', '')
    value['evaluation'], value['withdraw'], _ = criteria(value.get('evaluation'), value['withdraw'])
    group_reference(value['group'])
    require(value['role'] in ROLES, 'User Groups support Required or Voluntary; Managers remain individual assignments.')
    require(value['evaluation'] in EVALUATIONS, 'Choose Once or Continuous evaluation.')
    require((value['evaluation'] == 'Once' and value['withdraw'] == '') or
            (value['evaluation'] == 'Continuous' and value['withdraw'] in ('Yes', 'No')),
            'Continuous requires Yes or No for removing members who leave the group; leave it blank for Once.')
    return deepcopy(value)


def assess(discovery, evaluation):
    """Report exact missing registration independently of individual operations."""
    require(discovery.get('status') == 'discovery_complete' and evaluation in EVALUATIONS,
            'Use complete current metadata and an explicit evaluation choice.')
    component = discovery.get('components', {}).get('membershipCriteria', {})
    fields = ['learningItemNumber', 'RestAction', 'membershipCriteriaType',
              'membershipCriteriaTypeId', 'membershipType', 'processingRule']
    if evaluation == 'Continuous': fields.append('withdrawOnProcessing')
    attributes = component.get('attributes', [])
    attrs = {a['AttributeName']: a for a in attributes}
    desc = {a['name']: a for a in component.get('describe_attributes', [])}
    gaps = list(component.get('issues', []))
    if component.get('registered') is not True or component.get('parent') != 'learningCommunities':
        gaps.append('Register membershipCriteria directly under learningCommunities.')
    if component.get('key_candidates') != {'PARENT': ['learningItemNumber'], 'LOCAL': ['membershipCriteriaId']}:
        gaps.append('Confirm the direct criteria parent/local key mapping.')
    if component.get('supported_actions') not in ('MERGE', 'MERGE_DELETE') or 'POST' not in component.get('collection_methods', []):
        gaps.append('Confirm registered MERGE and described collection POST support.')
    missing = sorted(set(fields) - (set(component.get('template_columns', [])) & set(attrs)))
    missing_message = 'Current Data Loader attributes/template omit direct membershipCriteria fields: '+', '.join(missing)+'.'
    if missing: gaps.append(missing_message)
    for field in fields:
        if (sum(a['AttributeName'] == field for a in attributes) > 1
                or component.get('template_columns', []).count(field) > 1):
            gaps.append('Ambiguous group metadata field: '+field+'.')
    if 'processingRule' in attrs:
        gaps.extend(processing_rule_gaps(EVALUATIONS[evaluation], attrs['processingRule'],
                                        desc.get('processingRule')))
    for field in fields[2:]:
        if (sum(a['name'] == field for a in component.get('describe_attributes', [])) != 1
                or desc.get(field, {}).get('updatable') is not True
                or desc[field].get('allowChanges') not in (None, 'always', 'inCreate')):
            gaps.append('Confirm create writability: '+field+'.')
    for field, attr in attrs.items():
        if attr.get('MandatoryStatusCode') == 'ORA_W' and field not in fields:
            gaps.append('Map additional required create field: '+field+'.')
    # The direct criteria source defaults an omitted processingRule to Once.
    # Report this qualification option without treating an unverified deployed
    # default as metadata, or silently discarding a Continuous business choice.
    default_candidate = (evaluation == 'Once' and missing == ['processingRule']
                         and gaps == [missing_message])
    # The group contract has its own fingerprint. Existing person/manager
    # operations and their metadata fingerprints are never widened here.
    contract = {'component': component, 'fields': fields, 'evaluation': evaluation, 'selection_type': TYPE}
    return {'status': 'server_default_qualification_required' if default_candidate
            else 'registration_incomplete' if gaps else 'mapping_available',
        'component': 'membershipCriteria', 'parent': 'learningCommunities', 'method': 'POST',
        'fields': fields, 'missing_registered_fields': missing, 'gaps': gaps,
        'metadata_fingerprint': fingerprint(contract), 'write_eligible': False,
        'execution_ready': False,
        'server_default_candidate': {'evaluation': 'Once', 'source': ONCE_SOURCE,
                                     'deployed_verified': False} if default_candidate else None,
        'next_step': 'Qualify the source-backed Once default through a dedicated Core session and verify the criterion and expanded roles; explicit processingRule registration is the alternative.'
            if default_candidate else 'Compare existing registration, publication/reconciliation results and harvested loader metadata; do not duplicate fields already registered. Qualify group expansion after the mapping is available.'
            if gaps else 'Qualify exact group identity, expansion/readback and the dedicated Core session adapter before enabling submission.'}
