"""Conditional Learning Path DFF intake. No transport or implicit loader approval."""
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

CONTEXTS = ('WLF_LEARNING_ITEM', 'WLF_LI_SPECIALIZATION')
INHERITED = {'LearningItemId', 'LearningItemType', 'SpecializationId',
             'EffectiveStartDate', 'EffectiveEndDate', '__FLEX_Context_DisplayValue'}


def inspect(describe, context_children, values=None, *, operation='create'):
    """Present deployed global segments; never interpret absent metadata as disabled."""
    values = {} if values is None else values
    if not isinstance(values, dict) or operation not in ('create', 'update'):
        raise ValueError('DFF values must be a child-to-segment mapping for create/update')
    children = describe.get('Resources', {}).get('learningPaths', {}).get('children', {})
    context_children = dict(context_children)
    if 'learningItemDFF' in children:
        context_children.setdefault('WLF_LEARNING_ITEM', 'learningItemDFF')
    expected = {context_children.get(c) for c in CONTEXTS}
    if None in expected or len(expected) != len(CONTEXTS):
        raise ValueError('Complete deployed metadata for both Learning Path flexfields is required')
    if set(values) - expected:
        raise ValueError('Unknown DFF child')
    fields, supplied, missing = [], {}, []
    for context in CONTEXTS:
        child_name = context_children[context]
        node = children.get(child_name, {})
        attrs = node.get('attributes')
        if not isinstance(attrs, list) or any(not isinstance(a, dict) or not a.get('name') for a in attrs):
            raise ValueError('Incomplete DFF attributes')
        names = [a['name'] for a in attrs]
        if len(names) != len(set(names)):
            raise ValueError('Duplicate DFF attributes')
        selected = values.get(child_name, {})
        if not isinstance(selected, dict):
            raise ValueError('Segment values must be an object')
        known = set()
        for attr in attrs:
            name = attr['name']; props = attr.get('properties', {})
            if name in INHERITED:
                if name == 'SpecializationId' and not (
                        (attr.get('type') == 'integer' or attr.get('type') == 'string' and attr.get('format') == 'BigInt')
                        and attr.get('hasDefaultValueExpression') is True
                        and props.get('DISPLAYHINT') == 'Hide'):
                    raise ValueError('SpecializationId requires hidden generated-key metadata before it can be excluded from DFF segments')
                continue
            if name == '__FLEX_Context':
                if selected.get(name) or attr.get('defaultValue') or attr.get('hasDefaultValueExpression'):
                    raise ValueError('Context-specific metadata must be resolved before selecting this context')
                if attr.get('mandatory') or attr.get('inputRequired'):
                    raise ValueError('Required DFF context needs context-specific discovery')
                continue
            if not props.get('FND_ACFF_SegmentName') or props.get('FND_ACFF_IsGlobal') not in ('true', True):
                raise ValueError('Unclassified/context-sensitive DFF segment requires current context metadata')
            if type(attr.get('mandatory')) is not bool:
                raise ValueError('Segment requiredness is unavailable')
            known.add(name)
            required = attr['mandatory'] or attr.get('inputRequired') is True
            has_default = attr.get('defaultValue') is not None or attr.get('hasDefaultValueExpression') is True
            value_set = props.get('FND_ACFF_ValueSetInfo', '')
            choice = bool(attr.get('lov')) or not str(value_set).endswith('#FORMAT_ONLY')
            fields.append({'child': child_name, 'segment': name, 'label': attr.get('title', props['FND_ACFF_SegmentName']),
                           'required': required, 'defaulted': has_default, 'type': attr.get('type'),
                           'input': 'choice_requires_resolution' if choice else 'value'})
            if name not in selected:
                if operation == 'create' and required and not has_default:
                    missing.append(child_name + '.' + name)
                continue  # Updates preserve every unspecified segment.
            value = selected[name]
            if value is None or value == '' or isinstance(value, (dict, list, bool)):
                raise ValueError('Supply a nonempty literal segment value; clearing needs a separate contract')
            if attr.get('updatable', attr.get('creatable')) is not True or attr.get('allowChanges') not in ('always', 'inCreate') or operation == 'update' and attr.get('allowChanges') != 'always':
                raise ValueError('Segment is not writable for the requested operation')
            if choice:
                raise ValueError('Resolve the advertised DFF value set before accepting a selected value')
            typ = attr.get('type'); text = str(value)
            if typ in ('number', 'integer'):
                try:
                    number = Decimal(text)
                except InvalidOperation:
                    raise ValueError('Invalid numeric DFF value') from None
                if not number.is_finite() or typ == 'integer' and number != number.to_integral_value():
                    raise ValueError('Invalid numeric DFF value')
                for key, lower in (('FND_ACFF_MinimumValue', True), ('FND_ACFF_MaximumValue', False)):
                    if key in props and (number < Decimal(str(props[key])) if lower else number > Decimal(str(props[key]))):
                        raise ValueError('DFF value outside configured range')
                if 'FND_ACFF_Scale' in props and number.as_tuple().exponent < -int(props['FND_ACFF_Scale']):
                    raise ValueError('DFF value exceeds configured scale')
            elif typ == 'date':
                if date.fromisoformat(text).isoformat() != text:
                    raise ValueError('DFF date must use YYYY-MM-DD')
            elif typ != 'string':
                raise ValueError('Unsupported DFF data type')
            if attr.get('format') == 'date':
                date.fromisoformat(text)
            elif attr.get('format') == 'date-time':
                datetime.fromisoformat(text.replace('Z', '+00:00'))
            limit = props.get('FND_ACFF_MaximumLength', attr.get('maxLength'))
            if limit is not None and len(text) > int(limit):
                raise ValueError('DFF value exceeds maximum length')
            supplied.setdefault(child_name, {})[name] = text
        if set(selected) - known:
            raise ValueError('Unknown, inherited or unsupported DFF segment')
    return {'status': 'missing' if missing else 'unverified' if supplied else 'satisfied',
            'fields': fields, 'prompt_required': bool(fields), 'missing_required': missing,
            'validated_values': supplied, 'write_eligible': False,
            'reason': ('Supply required DFF values' if missing else
                       'Validated segment values require qualified Data Loader mapping and exact capture' if supplied else
                       'No unresolved required DFF values; optional fields may be omitted')}
