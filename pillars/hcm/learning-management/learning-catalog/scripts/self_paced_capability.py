"""Read retained acceptance evidence; refresh observations without rewriting history."""
from copy import deepcopy
from datetime import datetime
import json
from pathlib import Path

from catalog_access import fingerprint
import self_paced_generated_identity as generated


def load(path, root):
    path = Path(path)
    if path.is_symlink():
        raise ValueError('SPL-CAPABILITY: symbolic evidence path is not accepted')
    path.resolve(strict=True).relative_to(root)
    if path.stat().st_size > 4 * 1024 * 1024:
        raise ValueError('SPL-CAPABILITY: oversized evidence')
    return json.loads(path.read_text())


def resolve(request, root, *, registration_fingerprint=None, schema=None, registration=None, describe=None):
    """Only named local acceptance bundles under project artifacts are candidates.

    An acceptance does not expire with its old request. Fresh registration,
    access, controls and current-title checks remain mandatory.
    """
    root = Path(root).resolve(strict=True)
    scope = {k: request[k] for k in ('host', 'environment', 'principal')}
    candidates, rejected = [], []
    paths = sorted(root.glob('*/artifacts/**/*route-acceptance.json'))
    if len(paths) > 1000:
        raise ValueError('SPL-CAPABILITY: retained evidence inventory exceeds limit')
    for path in paths:
        try:
            acceptance = load(path, root)
            if (acceptance.get('scope') != scope or acceptance.get('route') != generated.route(request)
                    or acceptance.get('source') != 'self_paced_generated_identity.accept_route'
                    or acceptance.get('outcome') != 'VERIFIED'):
                continue
            original = load(path.parent / 'request.json', root)
            review = load(path.parent / 'source-qualification.json', root)
            current_fp = registration_fingerprint
            if schema is not None:
                import self_paced_registration as registered
                historical_time = datetime.fromisoformat(review['checked_at'].replace('Z', '+00:00'))
                contract = registered.contract(schema, registration, content=True,
                    binaries=generated.route(request) == 'uploaded_file', all_sections=True,
                    describe=describe, request=original, qualification=review, now=historical_time)
                current_fp = contract['fingerprint']
            if not current_fp:
                raise ValueError('SPL-CAPABILITY: current registration fingerprint required')
            ordinary = deepcopy(request)
            ordinary.pop('numbering_rollout', None)
            generated.require_route(ordinary, {'route_acceptance': acceptance}, {'fingerprint': current_fp})
            if any(original.get(k) != request[k] for k in scope) or generated.route(original) != generated.route(request):
                raise ValueError('SPL-CAPABILITY: original request scope differs')
            controls = original.get('generated_identity_controls', [])
            if (not isinstance(controls, list) or len(controls) < 2 or len(set(controls)) != len(controls)
                    or any(not isinstance(c, str) or not c.strip() for c in controls)):
                raise ValueError('SPL-CAPABILITY: retained query controls missing')
            candidates.append({'request': original, 'source_review': review, 'route_acceptance': acceptance,
                'controls': controls, 'provenance': {'acceptance_ref': str(path.relative_to(root)),
                    'acceptance_fingerprint': fingerprint(acceptance), 'review_fingerprint': fingerprint(review),
                    'original_checked_at': review['checked_at']}})
        except (ValueError, KeyError, TypeError, OSError) as error:
            from self_paced_diagnostics import diagnostic
            rejected.append(diagnostic(error, 'retained_capability'))
    if not candidates:
        return {'status': 'unresolved', 'capability': None, 'fresh_observations': [],
                'unresolved_checks': ['registration_changed_or_evidence_invalid' if rejected else 'retained_capability_missing'],
                'diagnostics': rejected}
    # Stable selection; provenance stays attached, never synthesizes a new acceptance.
    candidates.sort(key=lambda c: (c['route_acceptance']['checked_at'], c['provenance']['acceptance_ref']), reverse=True)
    return {'status': 'capability_found', 'capability': candidates[0], 'fresh_observations': [],
            'unresolved_checks': ['access', 'query_controls', 'current_title', 'capture', 'approval']}


def deployment_observation(request, observation, review, now=None):
    """Legacy compatibility: retain observation data without evaluating it.

    Current capability reuse does not require a deployment observation.
    """
    return deepcopy(observation)
