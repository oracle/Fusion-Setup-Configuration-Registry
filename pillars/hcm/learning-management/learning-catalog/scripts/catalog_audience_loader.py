"""Pure checks for the standalone audience BO. Core owns all load operations."""
from catalog_access import fingerprint
from catalog_component_contract import component_path

ROOT = 'learningItemAudiences'
CREATE_COLUMNS = frozenset({'RestAction', 'learningItemId', 'learningItemType', 'sourceTypeId', 'sourceType'})


def schema_fingerprint(schema):
    return fingerprint({'id': schema.business_object_id, 'type': schema.object_type,
                        'sections': {s.discriminator: list(s.attribute_names) for s in schema.sections},
                        'components': schema.components, 'attributes': schema.attributes})


def validate_schema(schema):
    try:
        return _validate_schema(schema)
    except (AttributeError, KeyError, TypeError, ValueError) as error:
        if isinstance(error, ValueError) and str(error).startswith('SPL-AUDIENCE-REGISTRATION:'):
            raise
        raise ValueError('SPL-AUDIENCE-REGISTRATION: incomplete or inconsistent standalone audience schema') from None


def _validate_schema(schema):
    if schema.discriminator != ROOT or schema.object_type != 'ADF_REST' or component_path(schema, ROOT) != ROOT:
        raise ValueError('SPL-AUDIENCE-REGISTRATION: resolve the standalone ADF_REST learningItemAudiences BO')
    section = schema.sections_by_discriminator.get(ROOT)
    if section is None or not CREATE_COLUMNS.issubset(section.attribute_names):
        raise ValueError('SPL-AUDIENCE-REGISTRATION: published template lacks audience create fields')
    if schema.components[ROOT].get('SupportedActionsCode') not in ('MERGE', 'MERGE_DELETE'):
        raise ValueError('SPL-AUDIENCE-REGISTRATION: published registration does not support create')
    return {'business_object': ROOT, 'schema_fingerprint': schema_fingerprint(schema)}
