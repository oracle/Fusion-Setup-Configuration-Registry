"""Validate live criteria URL-key metadata before preparing an existing-group load.

Pure preflight only. Caller owns fresh target-bound metadata, published URL/payload
exclusion evidence, business validation and the Core Data Loader live session.
"""
import re


KEY = 'learningOrganizationItemKey'
ROLES = ('managerCriteria', 'participantCriteria')


def validate_criteria_registration(schema, *, role, operation, url, excluded_payload):
    if role not in ROLES or operation not in ('POST', 'PATCH', 'DELETE'):
        raise ValueError('Require an exact criterion role and supported operation.')
    sections = [s for s in schema.sections if s.discriminator == role]
    if len(sections) != 1:
        raise ValueError('Criterion component is missing or ambiguous in live metadata.')
    headers = sections[0].attribute_names
    required = {KEY, 'RestAction'} | ({'criteriaId'} if operation != 'POST' else set())
    if not required.issubset(headers):
        raise ValueError('Live criterion template lacks required fields: ' + ', '.join(sorted(required - set(headers))))
    attrs = [a for a in schema.attributes.get(role, []) if a.get('AttributeName') == KEY]
    if len(attrs) != 1 or attrs[0].get('AttributeDatatype') != 'ORA_VARCHAR':
        raise ValueError('The opaque parent URL key must have one String mapping; numeric or missing mapping blocks loading.')
    component = schema.components.get(role, {})
    actions = component.get('SupportedActionsCode', '')
    if actions not in (('MERGE_DELETE',) if operation == 'DELETE' else ('MERGE', 'MERGE_DELETE')):
        raise ValueError('Live component does not advertise the requested loader operation.')
    expected = '/learningOrganizations/<' + KEY + '>/child/' + role
    if operation != 'POST':
        expected += '/<criteriaId>'
    if url != expected:
        raise ValueError('Registered URL does not match the parent and criterion role; PATCH URL also serves DELETE.')
    if not set(re.findall(r'<([^<>]+)>', url)).issubset(headers):
        raise ValueError('Registered URL contains a field absent from the criterion template.')
    if KEY not in excluded_payload:
        raise ValueError('Exclude the URL-only parent key from the REST payload before loading.')
    return {'status': 'registration_validated', 'component': role, 'operation': operation,
            'execution_route': 'data-loader', 'submission_approved': False}
