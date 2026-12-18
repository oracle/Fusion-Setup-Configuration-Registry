"""One reference preflight for native HDL, FSCR HDL and REST owner handoffs."""
from copy import deepcopy

from library_goal_references import (ReferenceReader, ReferenceResolutionError,
    resolve_rows, validate_resolution, digest, SCOPE, CODE_LOOKUPS, FIXED_MEANINGS, CONTRACT_FIELDS)
from goal_assignment_references import apply_assignment_scopes


def prepare(rows, *, get, environment, run_id, variant, provider, operation='create',
            hcm_root='/hcmRestApi/resources/latest', field_contracts=None,
            assignment_scopes=None, mappings=None, writable_fields=None):
    if provider not in {'native_hdl', 'fscr_hdl', 'rest'}:
        raise ReferenceResolutionError('REFERENCE_PROVIDER_INVALID')
    reader = ReferenceReader(get, environment=environment, run_id=run_id,
                             hcm_root=hcm_root, field_contracts=field_contracts)
    source = apply_assignment_scopes(rows, assignment_scopes or {}, reader)
    result = resolve_rows(source, reader=reader, variant=variant, operation=operation)
    result['originalInputDigest'] = digest(rows)
    result['assignmentSelections'] = deepcopy(assignment_scopes or {})
    canonical = result['rows']
    captured = map_rows(canonical, provider=provider, mappings=mappings, writable_fields=writable_fields)
    return {'provider': provider, 'resolution': result, 'canonicalRows': canonical,
            'capturedRows': captured, 'mappings': deepcopy(mappings or {})}


def map_rows(rows, *, provider, mappings=None, writable_fields=None):
    """Native physical mappings must come from the full template/owner crosswalk."""
    if provider not in {'native_hdl', 'fscr_hdl', 'rest'}:
        raise ReferenceResolutionError('REFERENCE_PROVIDER_INVALID')
    output = []
    for row in rows:
        mapped = {}
        for name, value in row.items():
            target = (mappings or {}).get(name, name if provider != 'native_hdl' else None)
            if not target or target in mapped:
                raise ReferenceResolutionError('REFERENCE_TRANSPORT_MAPPING_REQUIRED: ' + name)
            if writable_fields is not None and target not in writable_fields:
                raise ReferenceResolutionError('REFERENCE_TRANSPORT_FIELD_UNSUPPORTED: ' + name)
            mapped[target] = deepcopy(value)
        output.append(mapped)
    return output


def validate_capture(capture, *, environment, run_id, variant, actual_rows=None):
    if not isinstance(capture, dict) or capture.get('provider') not in {'native_hdl', 'fscr_hdl', 'rest'}:
        raise ReferenceResolutionError('REFERENCE_CAPTURE_REQUIRED')
    rows = capture.get('canonicalRows')
    if not isinstance(rows, list) or not rows:
        raise ReferenceResolutionError('REFERENCE_CAPTURE_ROWS_REQUIRED')
    stable = validate_resolution(capture.get('resolution'), rows=rows,
                                environment=environment, run_id=run_id, variant=variant)
    expected = map_rows(rows, provider=capture['provider'], mappings=capture.get('mappings'))
    if capture.get('capturedRows') != expected or actual_rows is not None and actual_rows != expected:
        raise ReferenceResolutionError('REFERENCE_TRANSPORT_CAPTURE_CHANGED')
    return {**deepcopy(capture), 'resolution': stable}
