"""Check complete Learning Path load scope before preparing any partial import.

Read-only planning aid. Core owns metadata, conversion, approval and execution.
An audience REST resource is not evidence of a registered loader component.
"""
from catalog_component_contract import component_path


def assess(schema, *, section_count, audience_count, audience_component=None, evaluation=False):
    """Inspect a Core-resolved schema; never infer or invent a DAT discriminator.

The registration owner supplies audience_component only after verifying its
endpoint, parent key derivation, field mapping and payload exclusions. Presence
here establishes template coverage only, not that those mappings were verified.
"""
    blockers = []
    if type(evaluation) is not bool:
        raise ValueError("Evaluation selection must be an explicit boolean")
    if (type(section_count) is not int or section_count < 1
            or type(audience_count) is not int or audience_count < 0):
        raise ValueError('Require positive section count and nonnegative audience count')
    if schema.discriminator != 'learningPaths':
        raise ValueError('Use the current learningPaths business object schema')
    expected = {'learningPaths': ('learningPaths', {'PathImportKey', 'RestAction'}),
                'activitySections': ('learningPaths/activitySections',
                    {'PathImportKey', 'PathSectionImportKey', 'activitySectionStatus',
                     'activitySectionDisplayOrder', 'activitySectionCompletionAccessRequirement', 'RestAction'}),
                'activities': ('learningPaths/activitySections/activities',
                    {'PathSectionImportKey', 'elearnId', 'RestAction'})}
    if evaluation:
        expected['learnerFeedback'] = ('learningPaths/learnerFeedback',
            {'PathImportKey', 'RestAction', 'feedbackType', 'questionnaireCode',
             'requireFeedback', 'feedbackCondition'})
    if audience_count:
        if not audience_component:
            blockers.append({'code': 'audience_registration_missing',
                             'message': 'Resolve a registered Learning Paths audience component and generated-parent correlation before preparing the complete load.'})
        elif audience_component in expected:
            raise ValueError('Audience component must be distinct from path, sections and activities')
        else:
            # Verify ancestry without assuming the discriminator is a REST name.
            expected[audience_component] = ('learningPaths/' + audience_component,
                                            {'RestAction'})
    for name, (ancestry, fields) in expected.items():
        try:
            if component_path(schema, name) != ancestry:
                raise ValueError('Unexpected ancestry')
            section = schema.sections_by_discriminator[name]
            missing = fields - set(section.attribute_names)
            if missing:
                raise ValueError('Missing template fields: ' + ', '.join(sorted(missing)))
            if schema.components[name].get('SupportedActionsCode') not in ('MERGE', 'MERGE_DELETE'):
                raise ValueError('Create is not supported')
        except (ValueError, KeyError) as exc:
            blockers.append({'code': 'component_mapping_missing', 'component': name, 'message': str(exc)})
    return {'status': 'blocked' if blockers else 'requires_task_validation',
            'blockers': blockers, 'section_count': section_count, 'audience_count': audience_count,
            'required_components': list(expected), 'execution_approval_ready': False,
            'required_checks': ['current_identity_and_access', 'audience_endpoint_fields_and_parent_correlation',
                                'exact_group_resolution', 'dependency_rules_and_graph',
                                'complete_live_capture', 'core_exact_load_approval', 'independent_readback']}


def section_access(rule, *, position, predecessor_number=None):
    """Serialize already selected section rule; do not reinterpret specific as previous.

Codes must additionally pass the current target lookup. A specific new-section
reference needs a separately verified loader reference contract, not a guessed
number or a temporary key placed in a Number field.
"""
    if type(position) is not int or position < 1:
        raise ValueError('Section position must be positive')
    codes = {'anytime': 'ORA_SECTION_ANYTIME', 'previous': 'ORA_SECTION_PREVIOUS',
             'specific': 'ORA_SECTION_AFTER_COMPL'}
    if rule not in codes:
        raise ValueError('Select anytime, previous or specific')
    if rule == 'previous' and position == 1:
        raise ValueError('First section cannot depend on a previous section')
    if rule != 'specific' and predecessor_number is not None:
        raise ValueError('Explicit predecessor conflicts with the selected access rule')
    row = {'activitySectionCompletionAccessRequirement': codes[rule]}
    if rule == 'specific':
        if not isinstance(predecessor_number, str) or not predecessor_number.strip():
            raise ValueError('Resolve the specific predecessor mapping before preparing the load')
        row['activitySectionCompletionAccessPredecessorNumber'] = predecessor_number
    return row
