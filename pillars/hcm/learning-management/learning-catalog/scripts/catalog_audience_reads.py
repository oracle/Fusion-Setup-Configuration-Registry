"""Shared read-only learner-audience contracts; no business orchestration."""
from catalog_access import fingerprint
from community_create_resolver import VERSION, attributes

ROOT = 'learningItemAudiences'

PATH = f'/hcmRestApi/resources/{VERSION}/{ROOT}'

GROUPS = f'/hcmRestApi/resources/{VERSION}/learningOrganizations'

PEOPLE = f'/hcmRestApi/resources/{VERSION}/publicWorkers'

FIELDS = {'learningItemId', 'learningItemType', 'sourceType', 'sourceTypeId'}

AUDIENCE_FINDER = 'findAudienceByLearningItemId'

DIRECTORIES = {
    'User Group': (GROUPS, 'learningOrganizations', 'learningOrganizationId',
                   {'number': 'learningOrganizationNumber', 'name': 'title'}),
    'Person': (PEOPLE, 'publicWorkers', 'PersonId',
               {'number': 'PersonNumber', 'email': 'WorkEmail', 'name': 'DisplayName'}),
}

def server_defaulted(field, attr):
    """Exact LearnRelationEO defaults, not a waiver for arbitrary required fields.

    LearningAudienceVO maps these names to LearnRelationEO. Its create method
    generates LearnRelationNumber (lines 635-642); current Describe advertises
    default expressions for LearnRelationId and CreatedById. See the task's
    audience source evidence for the reviewed source and metadata contract.
    """
    if field == 'learnRelationNumber':
        return attr.get('type') == 'string' and attr.get('allowChanges') == 'inCreate'
    return (field in {'learnRelationId', 'createdById'}
            and attr.get('hasDefaultValueExpression') is True
            and attr.get('inputRequired') is not True)

def numeric_id(value):
    if isinstance(value, bool) or not str(value).isdecimal() or not 0 < int(value) < 10**18:
        raise ValueError('SPL-AUDIENCE: a positive current source identifier is required')
    return int(value)

def literal(value):
    if any(c in "'\\" or ord(c) < 32 for c in value):
        raise ValueError('SPL-AUDIENCE: use an exact number/email for references with unsupported query characters')
    return "'" + value + "'"

def require_audience_finder(root):
    """The published audience finder excludes CAP contributor relations.

    A plain learningItemId query also returns ORA_LEARN_ADMIN_CATALOG rows.
    LearningAudienceVO.xml lines 664-739 explicitly excludes those rows from
    this finder. Keep unknown or unexpected returned rows subject to readback.
    """
    found = [f for f in root.get('collection', {}).get('finders', [])
             if f.get('name') == AUDIENCE_FINDER]
    if (len(found) != 1 or not any(a.get('name') == 'learningItemId'
                                 for a in found[0].get('attributes', []))):
        raise ValueError('SPL-AUDIENCE: current learner audience finder is unavailable')

def validate_metadata(root):
    """Shared read-only audience REST contract; does not qualify loader transport."""
    require_audience_finder(root)
    attrs = attributes(root)
    for field, attr in attrs.items():
        if (field not in FIELDS and not server_defaulted(field, attr)
                and attr.get('creatable', attr.get('updatable')) is True
                and (attr.get('mandatory') is True or attr.get('nullable') is False)
                and attr.get('defaultValue', attr.get('default')) is None):
            raise ValueError('SPL-AUDIENCE: additional required create field needs owner mapping: ' + field)
    if not any(a.get('name') == 'create' and a.get('method') == 'POST'
               for a in root.get('collection', {}).get('actions', [])):
        raise ValueError('SPL-AUDIENCE: current audience collection does not advertise Create')
    for field in FIELDS:
        attr = attrs.get(field, {})
        numeric = (attr.get('type') in ('integer', 'number')
                   or attr.get('type') == 'string' and attr.get('format') == 'BigInt')
        if (attr.get('creatable', attr.get('updatable')) is not True
                or attr.get('allowChanges') not in ('always', 'inCreate')
                or (not numeric if field.endswith('Id') else attr.get('type') != 'string')):
            raise ValueError('SPL-AUDIENCE: audience create field is unavailable: ' + field)
    if attrs.get('learningItemId', {}).get('queryable') is not True:
        raise ValueError('SPL-AUDIENCE: exact item audience filtering is unavailable')
    return fingerprint(root)
