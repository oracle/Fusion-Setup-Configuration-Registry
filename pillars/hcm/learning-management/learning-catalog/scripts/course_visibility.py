"""Pure Course business-label intake; live Course metadata remains authoritative."""
from copy import deepcopy

from self_paced_visibility import OVERRIDES, overrides, visibility

FIELDS = frozenset(OVERRIDES.values())
SCOPE = ('catalog_visibility', 'Scope', 'Catalog Visibility -> Scope', 'Catalog Visibility')
SELECTION = ('visibility_overrides', 'Learning Items That Can Override the Selected Visibility')
FLAGS = {label + ' can override visibility': field for label, field in OVERRIDES.items()}


def normalize(inputs):
    """Preserve omitted flags; an explicit selection supplies both independent flags.

    Reuse the Catalog's existing pure Open/Private and override-choice mappings,
    without selecting the Self-Paced Learning audience workflow.
    """
    result = deepcopy(inputs)

    def retain(field, value):
        if field in result and result[field] != value:
            raise ValueError('CRS-VISIBILITY: conflicting choices for ' + field)
        result[field] = value

    if 'learningItemVisibility' in result and result['learningItemVisibility'] not in ('PUBLIC', 'PRIVATE'):
        raise ValueError('CRS-VISIBILITY: resolved Open or Private code required')
    try:
        for alias in SCOPE:
            if alias in result:
                value = result.pop(alias)
                if alias == 'Catalog Visibility' and isinstance(value, dict):
                    if set(value) != {'Scope'}:
                        raise ValueError('CRS-VISIBILITY: Catalog Visibility requires exactly Scope')
                    value = value['Scope']
                retain('learningItemVisibility', visibility(value))
        for alias in SELECTION:
            if alias in result:
                value = result.pop(alias)
                if isinstance(value, str) and not value.strip():
                    raise ValueError('CRS-VISIBILITY: select Specialization, Community, both, or None')
                for field, flag in overrides(value).items():
                    retain(field, flag)
        for alias, field in FLAGS.items():
            if alias in result:
                retain(field, result.pop(alias))
    except ValueError as exc:
        raise ValueError(str(exc).replace('SPL-VISIBILITY:', 'CRS-VISIBILITY:')) from None
    for field in FIELDS & result.keys():
        if result[field] not in ('Y', 'N'):
            raise ValueError('CRS-VISIBILITY: Y or N required for ' + field)
    return result
