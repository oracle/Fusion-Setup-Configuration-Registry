"""Self-paced learning CAP replacement intent and owner evidence; no writes or access inference."""
from copy import deepcopy

from catalog_access import assess_access, assess_scope, contract, validate_envelope
import catalog_cap_intake as intake

FIELD = intake.FIELD
SOURCE = 'self_paced_cap_replacement.collect'


def applies(request):
    return (request.get('task') == 'manage-self-paced-learning' and request.get('operation') == 'update'
            and (isinstance(request.get('inputs'), dict) and FIELD in request['inputs'] or 'cap_name' in request
                 or 'replacement_cap_intent' in request))


def resolve(request, reads):
    """Reuse create selection without confusing the current and destination CAP."""
    selected = deepcopy(request)
    if 'cap_name' in selected and (not isinstance(selected['cap_name'], str) or not selected['cap_name'].strip()):
        raise ValueError('SPL-CAP: a nonblank replacement profile name is required')
    if not isinstance(selected.get('inputs', {}), dict):
        raise ValueError('SPL-CAP: Self-paced learning inputs must be an object')
    if FIELD in selected.get('inputs', {}):
        from self_paced_fields import scalar
        scalar(FIELD, selected['inputs'][FIELD])
    current = selected.get('cap_number')
    if not isinstance(current, str) or not current.strip():
        raise ValueError('SPL-CAP: retain the observed current CAP number separately')
    if 'replacement_cap_intent' in selected and selected['replacement_cap_intent'] != 'system_default':
        raise ValueError('SPL-CAP: unsupported replacement CAP intent')
    selected.pop('cap_intent', None)
    if selected.get('replacement_cap_intent'):
        selected['cap_intent'] = selected['replacement_cap_intent']
    selected['operation'] = 'create'
    selected.pop('cap_number')
    selected, response = intake.resolve(selected, reads)
    selected['operation'], selected['cap_number'] = 'update', current
    selected.pop('cap_intent', None)
    if 'cap_intent' in request:
        selected['cap_intent'] = request['cap_intent']
    return selected, response


def profile(response, request, number):
    intake.owner_response(response, request, 'matched')
    rows = response.get('matches')
    if (response.get('taskCode') != 'CUSTOM_MANAGE_CATALOG_ADMINISTRATION_PROFILES'
            or response.get('match_count') != 1 or not isinstance(rows, list) or len(rows) != 1
            or not isinstance(rows[0], dict) or rows[0].get('learningCatalogProfileNumber') != number
            or not isinstance(rows[0].get('name'), str) or not rows[0]['name'].strip()):
        raise ValueError('SPL-CAP: exact named profile owner response required')
    return rows[0]


def collect(request, evidence, reads):
    return {**{k: deepcopy(evidence[k]) for k in ('binding', 'checked_at', 'expires_at')},
            'source': SOURCE, 'current': reads.cap(request['cap_number']),
            'destination': reads.cap(request['inputs'][FIELD]),
            'access_evidence': {k: deepcopy(evidence[k]) for k in
                ('binding', 'checked_at', 'expires_at', 'identity', 'scim', 'access_audit', 'cap', 'object_access')
                if k in evidence}}


def assess(request, fact, destination_access=None, now=None):
    """Validate current object authority and independent destination eligibility."""
    if (not validate_envelope(request, fact, now) or fact.get('source') != SOURCE):
        raise ValueError('SPL-CAP: current request-bound replacement observations required')
    old = profile(fact.get('current'), request, request['cap_number'])
    new = profile(fact.get('destination'), request, request['inputs'][FIELD])
    access_evidence = fact.get('access_evidence', {})
    access = assess_access(request, access_evidence, now)
    if (access.get('status') != 'satisfied' or assess_scope(request, access,
            access_evidence.get('cap'), access_evidence.get('object_access'), now)['status'] != 'satisfied'):
        raise ValueError('SPL-CAP-ACCESS: current Self-paced learning update authority is unresolved')
    if 'cap_name' in request and request['cap_name'] != new['name']:
        raise ValueError('SPL-CAP: replacement name disagrees with the exact destination')
    if request.get('replacement_cap_intent') == 'system_default' and not intake.default_profile(new):
        raise ValueError('SPL-CAP: destination is no longer the requested system default')
    if old['learningCatalogProfileNumber'] == new['learningCatalogProfileNumber']:
        return {'before': old, 'after': new, 'changed': False}
    # The seeded default is Active/Everyone and exposes an explicit null
    # processingStatus on the target. The shared CAP owner resolves Active
    # profiles; it does not require a processing job for the seeded default.
    # Preserve null as observed, never convert it to successful processing.
    default_ready = (intake.default_profile(new) and new.get('visibility') == 'ORA_EVERYONE'
                     and 'processingStatus' in new and new['processingStatus'] is None)
    if new.get('status') != 'ORA_ACTIVE' or (new.get('processingStatus') != 'ORA_PROCESSING_SUCCEEDED' and not default_ready):
        raise ValueError('SPL-CAP: destination must be Active with successful processing or the verified Active system-default contract')
    # Root processing does not prove effective contributor membership. Scoped
    # destination eligibility comes from the security owner's attributable report.
    if destination_access is not None:
        if (not validate_envelope(request, destination_access, now)
                or destination_access.get('owner') != 'hcm-security'
                or not destination_access.get('report_reference')
                or destination_access.get('principal') != request['principal']
                or destination_access.get('cap_number') != new['learningCatalogProfileNumber']
                or destination_access.get('operation') != 'self_paced_cap_replacement'
                or destination_access.get('decision') not in ('allow', 'deny')):
            raise ValueError('SPL-CAP-ACCESS: invalid destination access findings')
        if destination_access['decision'] == 'deny':
            raise ValueError('SPL-CAP-ACCESS: destination access denied')
    elif access.get('privilege') not in contract('manage-self-paced-learning')['all_items_privileges']:
        raise ValueError('SPL-CAP-ACCESS: obtain destination eligibility from the security owner')
    return {'before': old, 'after': new, 'changed': True,
            'usability_basis': 'active_system_default' if default_ready else 'processed_active_profile',
            'observed_processing_status': new.get('processingStatus')}


def summary(request, snapshot, now=None):
    delta = assess(request, snapshot.get('cap_replacement'),
                   snapshot.get('owner_findings', {}).get('cap_replacement_access'), now)
    return {'before': {k: delta['before'][k] for k in ('name', 'learningCatalogProfileNumber')},
            'after': {k: delta['after'][k] for k in ('name', 'learningCatalogProfileNumber')},
            'status': 'replace' if delta['changed'] else 'already_set',
            'usability_basis': delta.get('usability_basis', 'unchanged_profile'),
            'observed_processing_status': delta['after'].get('processingStatus')}
