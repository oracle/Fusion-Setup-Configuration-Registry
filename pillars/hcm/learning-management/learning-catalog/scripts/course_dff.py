"""Target-metadata Course DFF validation and loader-mapping diagnostics.

The saved loader has no courseDFF section. Never invent tenant segments, a
context or a child key. Validation is distinct from certified serialization.
"""
from decimal import Decimal, InvalidOperation
import course_fields as fields
from catalog_component_contract import component_path

CONTEXTS = {'learningItemDFF': 'WLF_LEARNING_ITEM', 'courseDFF': 'WLF_LI_COURSE'}
INHERITED = {'LearningItemId', 'CourseId', 'LearningItemType', 'EffectiveStartDate', 'EffectiveEndDate'}


def metadata_children(describe):
    children = describe.get('Resources', {}).get('learningCourses', {}).get('children', {})
    result = {}
    for context in CONTEXTS.values():
        matches = []
        for name, child in children.items():
            props = child.get('properties', {})
            model = props.get('FND_ACFF_ModelID', '').replace('_5F', '_')
            if (props.get('FND_ACFF_Type') == 'DFF' and props.get('FND_ACFF_ApplicationShortName') == 'WLF'
                    and '_' + context + '_' in model):
                matches.append(name)
        if len(matches) != 1:
            raise ValueError('CRS-DFF-CONTEXT: missing or ambiguous deployed ' + context)
        result[context] = matches[0]
    return result


def validate(values, describe, schema=None):
    """Validate global segments and preserve exact target loader header names.

    Context-dependent/value-set validation needs its provider's executable
    contract. Reject it explicitly instead of accepting a free-form value.
    """
    if not isinstance(values, dict):
        raise ValueError('CRS-DFF-INPUT: use a child-to-segments mapping')
    resolved = metadata_children(describe)
    if set(values) - set(resolved.values()):
        raise ValueError('CRS-DFF-CONTEXT: unknown deployed child')
    result = {}
    for context, child_name in resolved.items():
        child = describe['Resources']['learningCourses']['children'][child_name]
        attrs = {a['name']: a for a in child.get('attributes', [])}
        supplied = values.get(child_name, {})
        if not isinstance(supplied, dict):
            raise ValueError('CRS-DFF-INPUT: segment object required')
        for name, attr in attrs.items():
            if name in INHERITED or attr.get('hasDefaultValueExpression') is True:
                continue
            if (attr.get('mandatory') is True or attr.get('inputRequired') is True) and name not in supplied:
                raise ValueError('CRS-DFF-REQUIRED: ' + child_name + '.' + name)
        mapped = {}
        for name, value in supplied.items():
            attr = attrs.get(name, {})
            props = attr.get('properties', {})
            if (not attr or name in INHERITED or props.get('FND_ACFF_IsGlobal') != 'true'
                    or not props.get('FND_ACFF_SegmentName')):
                raise ValueError('CRS-DFF-SEGMENT: unknown, inherited or context-dependent segment')
            text = fields.scalar(name, value) if attr.get('type') not in ('integer', 'number') else str(fields.number(value))
            fields.metadata(name, text, attr, 'PATCH')
            value_set = props.get('FND_ACFF_ValueSetInfo')
            if not isinstance(value_set, str) or not value_set.endswith('#FORMAT_ONLY') or attr.get('lov'):
                raise ValueError('CRS-DFF-VALUESET: executable value-set resolution required for ' + name)
            if 'FND_ACFF_MaximumLength' in props and len(text) > int(props['FND_ACFF_MaximumLength']):
                raise ValueError('CRS-DFF-LENGTH: ' + name)
            if attr.get('type') in ('number', 'integer'):
                num = fields.number(value)
                for key, low in (('FND_ACFF_MinimumValue', True), ('FND_ACFF_MaximumValue', False)):
                    if key in props and (num < Decimal(props[key]) if low else num > Decimal(props[key])):
                        raise ValueError('CRS-DFF-RANGE: ' + name)
                if 'FND_ACFF_Scale' in props and num.as_tuple().exponent < -int(props['FND_ACFF_Scale']):
                    raise ValueError('CRS-DFF-SCALE: ' + name)
            if schema is not None:
                if child_name not in schema.sections_by_discriminator or component_path(schema, child_name) != 'learningCourses/' + child_name:
                    raise ValueError('CRS-DFF-MAPPING: current loader section missing for ' + child_name)
                columns = list(schema.sections_by_discriminator[child_name].attribute_names)
                candidates = [c for c in columns if c == name or c == name + '(' + context + '=Global Data Elements)']
                if len(candidates) != 1:
                    raise ValueError('CRS-DFF-MAPPING: exact target segment mapping missing or ambiguous for ' + name)
                mapped[name] = {'column': candidates[0], 'value': text}
            else:
                mapped[name] = {'value': text}
        if mapped:
            result[child_name] = {'context': context, 'segments': mapped}
    return result


def execution_blocker(values, describe, schema=None):
    try:
        plan = validate(values, describe, schema)
    except (ValueError, KeyError, TypeError, AttributeError, InvalidOperation) as exc:
        return {'status': 'missing' if str(exc).startswith('CRS-DFF-REQUIRED:') else 'blocked',
                'reason': str(exc), 'write_eligible': False}
    if plan:
        return {'status': 'blocked', 'reason': 'CRS-DFF-ENCODING: metadata/segment validation passed; registered child key, effective-date and parent-create linking serialization require loader-owner qualification',
                'validated_segments': plan, 'write_eligible': False}
    return {'status': 'satisfied', 'reason': 'Both deployed DFF contexts have no unresolved required values', 'write_eligible': False}
