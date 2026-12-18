"""Explicit feature deferral for Public Draft creation, never an access waiver."""
from catalog_access import validate_envelope

CODE = 'ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD'
IMPACTS = {
    'unified_catalog': 'Unified Redwood Learning Catalog administration is not enabled by this load; do not promise its listing experience.',
    'cap_administration': 'Unified CAP-based administration and intended-administrator UI access are not certified while this profile is off. CAP identity and access checks still apply.',
    'catalog_visibility': 'Successful Data Loader creation does not guarantee administrator catalog/search visibility. Report persisted data separately from UI outcomes.',
    'backend_enforcement': 'Creation with the profile off is not yet live-certified. Fusion may reject the operation; preserve diagnostics and do not retry or switch to direct REST.',
}


def defer(request, evidence, checks, now=None):
    """Retain the observed missing check, exempt only this feature prerequisite."""
    decision = request.get('catalog_profile_decision', {})
    if (not isinstance(decision, dict) or decision.get('choice') != 'continue_without_enabling'
            or decision.get('user_confirmed') is not True or decision.get('profile') != CODE
            or decision.get('observed_values') != {'site': 'N', 'effective': 'N'}
            or not isinstance(decision.get('acknowledged_impacts'), list)
            or set(decision['acknowledged_impacts']) != set(IMPACTS)
            or request.get('task') != 'manage-events' or request.get('operation') != 'create'
            or request.get('execution_route', 'data_loader') != 'data_loader'
            or request.get('scope', {}).get('unified_listing') is not True
            or request.get('inputs', {}).get('event', {}).get('learningItemVisibility') != 'PUBLIC'
            or request.get('inputs', {}).get('event', {}).get('learningItemStatus') != 'ORA_DRAFT'
            or not validate_envelope(request, evidence, now)):
        return []
    fact = evidence.get('foundations', {}).get('unified_listing', {})
    if (not validate_envelope(request, fact, now)
            or fact.get('provider') != 'core.fusion-api.apps-common.profile-options'
            or not fact.get('source')):
        return []
    observations = fact.get('observations', [])
    if (len(observations) != 1 or observations[0].get('code') != CODE
            or observations[0].get('site') != 'N' or observations[0].get('effective') != 'N'
            or observations[0].get('evidenceState', 'complete') != 'complete'):
        return []
    selected = [c for c in checks if c['requirement'] == 'unified_listing']
    if len(selected) != 1 or selected[0]['status'] != 'missing':
        return []
    selected[0].update(feature_deferred_by_user=True, profile=CODE,
                       observed_values={'site': 'N', 'effective': 'N'},
                       limitations=list(IMPACTS.values()))
    return list(IMPACTS.values())
