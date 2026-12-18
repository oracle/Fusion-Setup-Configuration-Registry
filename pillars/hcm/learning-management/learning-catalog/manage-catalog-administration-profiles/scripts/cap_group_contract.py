"""CAP-native group payload qualification. Offline; no execution authority.

The reviewed UI sends sourceNumber; the reviewed CAP create resolver also
accepts canonical sourceId. Development evidence records the source revisions.
Select either contract explicitly; never fall back automatically after a failure.
Neither source inspection nor compatible metadata establishes deployed behavior.
"""
import re
from cap_contributor_loader_validation import require, ROOT, CHILD

SOURCE_TYPE = 'ORA_LEARNING_ORGANIZATION'
FIELDS = ('RestAction', 'sourceType', 'sourceNumber', 'learningCatalogProfileNumber')
ID_FIELDS = ('RestAction', 'sourceType', 'sourceId', 'learningCatalogProfileNumber')
SOURCE_COMMIT = 'b0d84dac0cb796a571d1f83db2eaa869c72dcade'
BACKEND_SOURCE = 'LearningCatalogAdminProfilesCriteriaVORowImpl.resolveUserGroupSourceId'


def identity_fields(identity):
    require(identity in ('number', 'id'), 'Select the group number or ID contract explicitly')
    return FIELDS if identity == 'number' else ID_FIELDS


def assess(schema, description, *, identity='number'):
    fields = identity_fields(identity)
    source_field = fields[2]
    require(isinstance(description, dict) and isinstance(description.get('attributes'), list),
            'Complete contributor Describe required')
    attrs = {}
    for a in description['attributes']:
        require(isinstance(a, dict) and isinstance(a.get('name'), str) and a['name'] not in attrs,
                'Malformed or duplicate contributor attributes')
        attrs[a['name']] = a
    gaps = []
    def gap(code, field):
        gaps.append({'code': code, 'field': field})
    actions = description.get('collection', {}).get('actions', [])
    if not any(isinstance(a, dict) and a.get('method') == 'POST' for a in actions):
        gap('CHILD_CREATE_NOT_ADVERTISED', CHILD)
    for name in ('sourceType', source_field):
        a = attrs.get(name, {})
        if a.get('type') != 'string' or a.get('updatable') is not True or a.get('allowChanges') not in ('always', 'inCreate'):
            gap('GROUP_FIELD_NOT_CREATE_WRITABLE', name)
    for name, a in attrs.items():
        required = any(a.get(flag) is True for flag in ('required', 'mandatory', 'inputRequired'))
        if required and name not in ('sourceType', source_field):
            # The source-backed generated criterion ID is the only key omission.
            if name == 'criteriaId' and a.get('hasDefaultValueExpression') is True:
                continue
            if a.get('defaultValue') is not None or a.get('hasDefaultValueExpression') is True:
                continue
            gap('UNRESOLVED_REQUIRED_GROUP_FIELD', name)
    if (schema.discriminator != ROOT or schema.schema_source != 'UCM_TEMPLATE'
            or schema.template_file_name != ROOT + '.dat'):
        gap('EXACT_UCM_TEMPLATE_REQUIRED', ROOT)
    section = schema.sections_by_discriminator.get(CHILD)
    if section is None or not set(fields) <= set(section.attribute_names):
        gap('GROUP_TEMPLATE_FIELDS_MISSING', CHILD)
    component = schema.components.get(CHILD, {})
    if component.get('ParentBusObjFileDiscriminator') != ROOT:
        gap('GROUP_PARENT_COMPONENT_MISMATCH', CHILD)
    rows = schema.attributes.get(CHILD, [])
    require(all(isinstance(a, dict) and isinstance(a.get('AttributeName'), str) for a in rows),
            'Malformed loader attributes')
    loader = {a['AttributeName']: a for a in rows}
    require(len(loader) == len(rows), 'Duplicate loader attributes')
    for name in fields:
        if loader.get(name, {}).get('DataType') != 'String':
            gap('GROUP_LOADER_FIELD_TYPE', name)
    for kind, expected in (('PARENT', ['learningCatalogProfileNumber']), ('LOCAL', ['criteriaId'])):
        if sorted(n for n,a in loader.items() if a.get('AttributeMapKeyReferenceType') == kind) != expected:
            gap('GROUP_LOADER_KEY_MAPPING', kind)
    for name,a in loader.items():
        if a.get('MandatoryStatusCode') in ('ORA_W','ORA_Y') and name not in (*fields, 'criteriaId'):
            # LearningOrgRelCriteriaEO.CreatedById defaults from HcmSessionUtil.
            # Require the target to advertise that default too; never apply this
            # exception to sourceId or arbitrary additional required attributes.
            if (name == 'createdById' and a.get('DataType') == 'String'
                    and attrs.get(name, {}).get('type') == 'string'
                    and attrs[name].get('hasDefaultValueExpression') is True):
                continue
            gap('UNRESOLVED_REQUIRED_LOADER_FIELD', name)
    return {'status': 'contract_blocked' if gaps else 'metadata_compatible', 'gaps': gaps,
            'source_commit': SOURCE_COMMIT, 'write_eligible': False,
            'identity_field': source_field, 'backend_source_ref': BACKEND_SOURCE,
            'backend_mapping_verified': False,
            'execution_ready': False, 'remaining': ['backend group resolution and processing contract',
                'fresh identity and baseline', 'privileges',
                'declared session route and approval', 'processing and membership verification']}


def build_rows(number, canonical_key, groups, schema, description, *, identity='number'):
    """Offline rows for one explicitly selected source contract; no write route."""
    fields = identity_fields(identity)
    source_field = fields[2]
    require(assess(schema, description, identity=identity)['status'] == 'metadata_compatible',
            'Selected CAP group identity contract does not match target metadata')
    safe = lambda x: isinstance(x,str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,29}',x)
    require(safe(number) and canonical_key == number, 'Qualified number-only CAP parent required')
    require(isinstance(groups,list) and 1 <= len(groups) <= 20, 'One to twenty resolved groups required')
    values = []
    group_field = 'learningOrganizationNumber' if identity == 'number' else 'learningOrganizationId'
    for group in groups:
        require(isinstance(group,dict), 'Canonical group required')
        value = group.get(group_field)
        valid = safe(value) if identity == 'number' else (
            isinstance(value,str) and re.fullmatch(r'[1-9][0-9]{0,17}',value))
        require(valid, 'Safe canonical group identity required')
        values.append(value)
    require(len(set(values)) == len(values), 'Resolve duplicate group aliases before preparation')
    return [{'RestAction':'POST','sourceType':SOURCE_TYPE,source_field:value,
             'learningCatalogProfileNumber':number} for value in values]
