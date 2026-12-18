"""Metadata-bound Course preservation; absence is never a null value."""
from copy import deepcopy
from community_create_resolver import attributes, resource

IDENTITY = ('learningItemNumber', 'learningItemId', 'learningItemType', 'learningItemTitle',
            'learningItemStatus', 'learningItemVisibility', 'learningItemCatalogProfileNumber')
SOURCE = 'course_baseline.describe.v1'


def capture(course, describe, supported):
    root = resource(describe, 'learningCourses')
    rows = root.get('attributes', [])
    names = [r.get('name') for r in rows]
    attrs = attributes(root)
    required = set(IDENTITY) | (set(supported) & set(attrs))
    if any(names.count(k) != 1 for k in required):
        raise ValueError('CRS-BASELINE: missing or ambiguous identity/field metadata')
    missing = sorted(required - course.keys())
    if missing:
        raise ValueError('CRS-BASELINE: advertised fields absent from Course response: ' + ', '.join(missing))
    contract = {'source': SOURCE, 'fields': sorted(required),
                'attributes': {k: deepcopy(attrs[k]) for k in sorted(required)}}
    return {k: deepcopy(course[k]) for k in sorted(required)}, contract


def validate(course, contract, legacy_fields):
    if contract is None:
        # Retained pre-migration receipts/observations; new collectors always
        # supply the metadata contract. Never synthesize missing legacy values.
        required = set(legacy_fields)
    else:
        if (contract.get('source') != SOURCE or not isinstance(contract.get('fields'), list)
                or len(contract['fields']) != len(set(contract['fields']))
                or set(contract['fields']) != set(contract.get('attributes', {}))
                or not set(IDENTITY) <= set(contract['fields'])
                or any(a.get('name') != k for k, a in contract['attributes'].items())):
            raise ValueError('CRS-BASELINE: invalid preservation contract')
        required = set(contract['fields'])
    if not isinstance(course, dict) or set(course) != required:
        raise ValueError('CRS-BASELINE: incomplete preservation observation')
    return required
