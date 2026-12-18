"""Pure registration checks shared by profile create and edit preparation.

Loader keys address REST resources; saved numeric IDs still identify business
records. This module neither reads metadata nor changes registration.
"""
ROOT = 'learningAssignmentProfiles'
IMPORT_KEY = 'AssignmentProfileImportKey'
PROFILE_KEYS = ('assignmentProfileNumber', 'assignmentProfileId')
CRITERIA = 'learningAssignmentProfileCriteria'
FILE_KEY = 'assignmentProfileCriteriaId'


def is_file_source_key(value):
    """An import-only token can never be a numeric Learning primary key."""
    import re
    return isinstance(value, str) and re.fullmatch(r'F[0-9a-f]{16}', value) is not None


def file_source_contract(schema):
    """Check current text LOCAL/PARENT mappings, without historical evidence.

    Public metadata can omit payload flags. The nonnumeric source key is the
    safety boundary: an included key cannot be accepted as an int64 entity ID.
    Explicitly contradictory flags still stop preparation before upload.
    """
    try:
        if schema.discriminator != ROOT or schema.object_type != 'ADF_REST':
            raise ValueError()
        for component, parent, reference, typ in (
                (CRITERIA, ROOT, 'LOCAL', 'ORA_SURROGATE_KEY'),
                ('personAttachment', CRITERIA, 'PARENT', 'ORA_PARENT_SURROGATE_KEY')):
            if schema.components[component]['ParentBusObjFileDiscriminator'] != parent:
                raise ValueError()
            attributes = [a for a in schema.attributes[component] if a.get('AttributeName') == FILE_KEY]
            if (len(attributes) != 1 or attributes[0].get('AttributeMapKeyReferenceType') != reference
                    or attributes[0].get('AttributeType') != typ
                    or attributes[0].get('AttributeDatatype') != 'ORA_VARCHAR'
                    or int(attributes[0].get('DataLength', 0)) < 17):
                raise ValueError()
            for field in ('INCLUDE_IN_PAYLOAD', 'IncludeInPayload'):
                if field in attributes[0] and attributes[0][field] != 'N':
                    raise ValueError('FILE_SOURCE_PAYLOAD_EXCLUSION_CONFLICT')
    except (KeyError, AttributeError, TypeError, ValueError) as error:
        if str(error) == 'FILE_SOURCE_PAYLOAD_EXCLUSION_CONFLICT':
            raise
        raise ValueError('FILE_TEXT_SOURCE_MAPPING_REQUIRED') from None


def new_file_source_key(schema):
    """Allocate once per FILE criterion; retain the token through Core capture.

    This is a 17-character staging token, not a generated business identity.
    Mixed-profile and batch validation also reject duplicate tokens.
    """
    import secrets
    file_source_contract(schema)
    return 'F' + secrets.token_hex(8)


def root_key(schema):
    keys = [a for a in schema.attributes[ROOT]
            if a.get('AttributeMapKeyReferenceType') == 'LOCAL']
    if (schema.discriminator != ROOT or schema.object_type != 'ADF_REST'
            or len(keys) != 1 or keys[0].get('AttributeName') not in PROFILE_KEYS
            or keys[0].get('AttributeType') != 'ORA_SURROGATE_KEY'
            or keys[0].get('UserKeyAttrNames') != IMPORT_KEY):
        raise ValueError('PROFILE_ROOT_KEY_MAPPING_REQUIRED')
    if (keys[0]['AttributeName'] == 'assignmentProfileNumber'
            and keys[0].get('AttributeDatatype') not in (None, 'ORA_VARCHAR')):
        raise ValueError('PROFILE_NUMBER_STRING_MAPPING_REQUIRED')
    return keys[0]['AttributeName']


def parent_key(schema, component='learningAssignmentProfileCriteria'):
    keys = [a for a in schema.attributes[component]
            if a.get('AttributeMapKeyReferenceType') == 'PARENT']
    if (schema.discriminator != ROOT or schema.object_type != 'ADF_REST'
            or schema.components[component]['ParentBusObjFileDiscriminator'] != ROOT
            or len(keys) != 1 or keys[0].get('AttributeName') not in PROFILE_KEYS
            or keys[0].get('UserKeyAttrNames') != IMPORT_KEY):
        raise ValueError('PROFILE_PARENT_KEY_MAPPING_REQUIRED')
    # Some pure source-builder callers supply only child metadata. When the
    # root is supplied, require the entire current root/parent contract to agree.
    if ROOT in schema.attributes and root_key(schema) != keys[0]['AttributeName']:
        raise ValueError('PROFILE_ROOT_PARENT_KEY_MISMATCH')
    if (keys[0]['AttributeName'] == 'assignmentProfileNumber'
            and keys[0].get('AttributeDatatype') not in (None, 'ORA_VARCHAR')):
        raise ValueError('PROFILE_NUMBER_STRING_MAPPING_REQUIRED')
    return keys[0]


def profile_key_contract(schema):
    """Bind retained create evidence to the actual profile and parent mappings."""
    field = root_key(schema)
    root = next(a for a in schema.attributes[ROOT] if a['AttributeName'] == field)
    parent = parent_key(schema)
    fields = ('AttrMapId', 'AttributeName', 'AttributeType', 'AttributeDatatype',
              'AttributeMapKeyReferenceType', 'UserKeyAttrNames')
    return {name: {key: attr.get(key) for key in fields}
            for name, attr in (('root', root), ('criteria_parent', parent))}


def local_identity(component, field, value):
    """Normalize collision keys without treating a profile number as a DB ID."""
    import assignment_policy as policy
    if component == CRITERIA and field == FILE_KEY:
        if not is_file_source_key(value):
            raise ValueError('PROFILE_BATCH_FILE_STAGING_KEY_REQUIRED')
        return value
    if component == ROOT and field == 'assignmentProfileNumber':
        if (not isinstance(value, str) or not value.strip() or len(value) > 30
                or any(ord(c) < 32 or ord(c) == 127 for c in value)):
            raise ValueError('PROFILE_BATCH_LOCAL_KEY_REQUIRED')
        return value
    if not policy.positive_id(value):
        raise ValueError('PROFILE_BATCH_LOCAL_KEY_REQUIRED')
    return str(int(value))
