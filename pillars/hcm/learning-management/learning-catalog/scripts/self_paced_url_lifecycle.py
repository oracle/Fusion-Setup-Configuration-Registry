"""URL publication intent and staged handoff; no transport or approval.

Ordinary creation uses current target readiness, not historical success proofs.
Qualification helpers remain available for diagnostic comparisons. Accepted
receipts retain their original readback contract, including failed URL creates.
"""
from copy import deepcopy
from datetime import datetime, timezone

from catalog_access import fingerprint, validate_envelope

SOURCE = 'self_paced_url_lifecycle.qualify'
STAGE = 'url_publication'
CHECKS = ('identity', 'lifecycle', 'content', 'changed_fields', 'preserved_fields')


def url_create(request):
    import self_paced_content_contract as content
    return (request.get('operation') == 'create' and not content.binary_applies(request)
            and content.intent(request)['meaning'] in ('Web URL', 'AICC URL'))


def original(request):
    """Reconstruct the accepted business request, never a submission authority."""
    stage = request.get(STAGE)
    if not isinstance(stage, dict) or set(stage) != {'version', 'strategy', 'phase', 'mode', 'origin'}:
        raise ValueError('SPL-URL-LIFECYCLE: invalid staged publication binding')
    if (stage['version'] != 1 or type(stage['version']) is not int
            or stage['strategy'] != 'draft_then_activate' or stage['phase'] != 'create'
            or stage['mode'] not in ('qualified', 'controlled_acceptance')
            or not url_create(request) or request['inputs'].get('learningItemStatus') != 'ORA_DRAFT'
            or request.get('publication_intent') != 'publish'
            or request.get('final_status_intent', 'ORA_ACTIVE') != 'ORA_ACTIVE'):
        raise ValueError('SPL-URL-LIFECYCLE: staged URL creation must retain final Active intent')
    value = deepcopy(request)
    value.pop(STAGE)
    value['inputs']['learningItemStatus'] = 'ORA_ACTIVE'
    if fingerprint({k: v for k, v in value.items() if k != 'artifact_sha256'}) != stage['origin']:
        raise ValueError('SPL-URL-LIFECYCLE: staged request differs from accepted business intent')
    return value


def draft_request(request, *, controlled_acceptance=False):
    """Prepare a candidate phase; its exact Core preview still needs approval.

    Staging is an explicit optional choice, not the default creation route.
    The retained mode labels preserve historical requests; neither mode grants
    permission or promises that activation will succeed.
    """
    if (type(controlled_acceptance) is not bool or STAGE in request or not url_create(request)
            or request.get('publication_intent') != 'publish'
            or request['inputs'].get('learningItemStatus') != 'ORA_ACTIVE'
            or request.get('artifact_sha256') is not None):
        raise ValueError('SPL-URL-LIFECYCLE: untouched Active URL business request required')
    from self_paced_workflow import publication_status
    publication_status(request)
    value = deepcopy(request)
    value[STAGE] = {'version': 1, 'strategy': 'draft_then_activate', 'phase': 'create',
                    'mode': 'controlled_acceptance' if controlled_acceptance else 'qualified',
                    'origin': fingerprint({k: v for k, v in request.items() if k != 'artifact_sha256'})}
    value['inputs']['learningItemStatus'] = 'ORA_DRAFT'
    original(value)
    return value


def scope(request):
    import self_paced_content_contract as content
    import self_paced_create_linkage as linkage
    values = request['inputs']
    return {**{k: request[k] for k in ('environment', 'host', 'principal')},
            'format': content.intent(request)['meaning'],
            'parent_type': values.get('learningItemType'),
            'visibility': values.get('learningItemVisibility'),
            'cap': values.get('learningItemCatalogProfileNumber'),
            'linkage': request.get('create_linkage') if linkage.selected(request) else 'legacy_number'}


def metadata(facts):
    contract = facts['self_paced_snapshot']['loaderContract']
    return {'registration': contract['registration_contract']['fingerprint'],
            'rest': fingerprint(contract['restAttributes'])}


def readiness_findings(request, evidence, now=None):
    """Evaluate collected loader/CAP reads for URL preparation, without grants.

    Raw observations deliberately are not pass flags. These two evaluations
    depend on the real operation/mapping assessors and exact CAP-owner response.
    Other prerequisite and permission owners retain their checks.
    """
    import self_paced_state as state
    import self_paced_content_contract as content
    import catalog_cap_intake as cap
    if not url_create(request) or not validate_envelope(request, evidence, now):
        return {}
    facts = evidence['foundations']; observations = evidence.get('read_observations', {})
    result = {}
    def finding(observed, provider, names):
        ref = 'self_paced_url_lifecycle.readiness_findings:' + fingerprint(observed)
        return {**{k: deepcopy(observed[k]) for k in ('binding', 'checked_at', 'expires_at')},
                'provider': provider, 'source': 'self_paced_url_lifecycle.readiness_findings',
                'report_reference': ref, 'grantsVerified': False,
                'checks': [{'name': name, 'result': 'pass', 'evidence_ref': ref} for name in names]}
    observed = observations.get('loader_registration', {})
    snapshot = facts.get('self_paced_snapshot', {})
    child = facts.get('child_eligibility', {})
    try:
        registration = snapshot['loaderContract']['registration_contract']
        if (not validate_envelope(request, facts.get('loader_registration'), now)
                and validate_envelope(request, observed, now)
                and observed.get('provider') == 'core.data-loader'
                and observed.get('source') == 'load_business_object_schema'
                and str(observed['business_object_id']) == str(registration['businessObjectId'])
                and observed['registration'].get('BusObjTopDiscriminator') == state.ROOT
                and observed['sections'] == {n: r['headers'] for n, r in registration['serialized_sections'].items()}
                and child['registration_contract'] == registration
                and state.assess(request, snapshot, now)['status'] == 'satisfied'
                and content.assess(request, child, now)['status'] == 'satisfied'):
            result['loader_registration'] = finding(observed, 'core.data-loader',
                ('exact_registration', 'operation_supported', 'all_fields_mapped'))
    except (KeyError, TypeError, ValueError, AttributeError):
        pass  # Incomplete evidence remains an unresolved owner requirement.
    observed = observations.get('cap_readiness', {})
    try:
        response = observed['response']
        cap.owner_response(response, request, 'matched')
        rows = response['matches']
        if (not validate_envelope(request, facts.get('cap_readiness'), now)
                and validate_envelope(request, observed, now) and len(rows) == 1
                and observed.get('provider') == 'hcm.learning-management.learning-catalog.manage-catalog-administration-profiles'
                and str(observed.get('source', '')).startswith('cap_workflow.execute retrieve')
                and rows[0].get('learningCatalogProfileNumber') == request.get('cap_number')
                == request['inputs'].get('learningItemCatalogProfileNumber')
                and rows[0].get('status') == 'ORA_ACTIVE'
                and (request.get('cap_intent') != 'system_default'
                     or cap.default_profile(rows[0]) and rows[0].get('visibility') == 'ORA_EVERYONE')):
            result['cap_readiness'] = finding(observed,
                'hcm.learning-management.learning-catalog.manage-catalog-administration-profiles',
                ('exact_profile', 'usable_state', 'default_when_requested'))
    except (KeyError, TypeError, ValueError, AttributeError):
        pass
    return result


def verified(bundle, now=None):
    """Re-evaluate raw receipt-bound evidence, never consume a supplied pass flag."""
    import self_paced_readback as readback
    report = readback.assess(bundle['request'], bundle['facts'], bundle['submission'],
        bundle['load'], bundle['observed'], bundle.get('processing'), now)
    if (not all(report.get(k) == 'verified' for k in CHECKS)
            or report.get('processing') not in ('verified', 'not_applicable')):
        raise ValueError('SPL-URL-LIFECYCLE: complete independent parent/content verification required')
    return report


def phase_time(bundle, now=None):
    """Use actual completed evidence time, without changing any observation.

    Processing evaluation follows the item read and can be recorded later.
    Rechecking history at only the earlier item timestamp incorrectly treats
    that genuine finding as future evidence.
    """
    from course_parent_readback import timestamp
    times = [timestamp(bundle['observed']['checked_at'])]
    for value in ((bundle.get('processing') or {}).get('checked_at'),
                  bundle['load'].get('observedAt')):
        if value is not None:
            times.append(timestamp(value))
    completed = max(times)
    if completed > (now or datetime.now(timezone.utc)):
        raise ValueError('SPL-URL-LIFECYCLE: Draft phase contains future evidence')
    return completed


def phase_settled(request, report):
    """Only the Draft load has settled; the requested publication is still open."""
    if report.get('outcome') != 'AWAITING_ACTIVATION':
        return False
    original(request)
    return (all(report.get(k) == 'verified' for k in CHECKS)
            and report.get('processing') in ('verified', 'not_applicable'))


def same_chain(first, activation):
    import self_paced_readback as readback
    create = first['request']; parent = first['observed']['parent']
    if (activation['request'].get('operation') != 'activate'
            or any(activation['request'].get(k) != create[k] for k in
                   ('environment', 'host', 'principal', 'runbook_ref'))
            or str(activation['request'].get('object_id')) != str(parent['learningItemId'])
            or activation['request']['inputs'].get('learningItemNumber') != parent['learningItemNumber']
            or activation['facts']['self_paced_snapshot']['parent'] != parent
            or readback.comparable(activation['facts']['self_paced_snapshot']['collections']['content'], content=True)
               != readback.comparable(first['observed']['collections']['content'], content=True)
            or activation['submission']['receipt'] == first['submission']['receipt']
            or readback.timestamp(activation['submission']['validated_at']) < phase_time(first)
            or activation['observed']['parent'].get('learningItemStatus') != 'ORA_ACTIVE'):
        raise ValueError('SPL-URL-LIFECYCLE: Draft and activation controls are not one unchanged item chain')


def qualify(request, envelope, facts, controls, *, strategy='direct_active', counterexamples=(), now=None):
    """Current, format-specific qualification from actual control load evidence.

    The final witness must be freshly observed by the readback owner. Known
    unresolved failures are supplied by the workflow's retained run inventory;
    they cannot be waived with a later successful job or an unrelated control.
    """
    import self_paced_readback as readback
    now = now or datetime.now(timezone.utc)
    if (not validate_envelope(request, envelope, now) or not url_create(request)
            or strategy not in ('direct_active', 'draft_then_activate')
            or not isinstance(controls, list) or len(controls) != (1 if strategy == 'direct_active' else 2)
            or not isinstance(counterexamples, (list, tuple))):
        raise ValueError('SPL-URL-LIFECYCLE: current target and complete lifecycle control chain required')
    first = controls[0]
    create = first['request']
    if (not url_create(create) or scope(create) != scope(request)
            or metadata(first['facts']) != metadata(facts)):
        raise ValueError('SPL-URL-LIFECYCLE: control format, target, creation route or metadata differs')
    expected = 'ORA_ACTIVE' if strategy == 'direct_active' else 'ORA_DRAFT'
    if create['inputs'].get('learningItemStatus') != expected:
        raise ValueError('SPL-URL-LIFECYCLE: control did not exercise the selected initial status')
    if strategy == 'direct_active' and STAGE in create:
        raise ValueError('SPL-URL-LIFECYCLE: staged control cannot qualify direct Active creation')
    # The intermediate Draft no longer exists after activation. Validate that
    # immutable phase at its real observation time; require the final witness
    # fresh now. Never retimestamp a historical Draft to renew qualification.
    reports = [verified(c, phase_time(c, now)
                        if strategy == 'draft_then_activate' and i == 0 else now)
               for i, c in enumerate(controls)]
    if strategy == 'draft_then_activate':
        same_chain(first, controls[1])
    for failure in counterexamples:
        if url_create(failure['request']) and scope(failure['request']) == scope(request):
            # A known failed receipt does not become harmless when it ages.
            result = readback.assess(failure['request'], failure['facts'], failure['submission'],
                failure['load'], failure['observed'], failure.get('processing'),
                phase_time(failure, now))
            if result.get('identity') != 'verified' or result.get('errors'):
                raise ValueError('SPL-URL-LIFECYCLE: retained counterexample could not be independently evaluated')
            if (result.get('outcome') == 'AWAITING_PUBLICATION'
                    or failure['request']['inputs'].get('learningItemStatus') == 'ORA_ACTIVE'
                    and result.get('lifecycle') != 'verified'):
                raise ValueError('SPL-URL-LIFECYCLE: retained publication failure needs owner resolution before reuse')
    return {**{k: deepcopy(envelope[k]) for k in ('binding', 'checked_at', 'expires_at')},
            'source': SOURCE, 'version': 1, 'strategy': strategy, 'scope': scope(request),
            'metadata': metadata(facts), 'controls': deepcopy(controls),
            'counterexamples': deepcopy(list(counterexamples)),
            'verification_fingerprints': [fingerprint(r) for r in reports]}


def require(request, facts, now=None):
    """Check intent/phase integrity without requiring another item's success.

    Current access, metadata, captured input and approval are enforced by their
    existing owners. Publication is established by this item's readback. Never
    use absent/stale developer history to disable ordinary supported creates.
    """
    if request.get('operation') == 'activate' and 'url_activation_origin' in request:
        require_activation(request, facts, now)
        return
    if not url_create(request):
        return
    if STAGE in request:
        original(request)
    from self_paced_workflow import publication_status
    publication_status(request)


def activation_request(create_bundle, now=None):
    """Hand off only a verified Draft from this staged create, preserving its ID.

    The result is intent for fresh existing-item preparation and a new exact
    Core approval. It never patches a Pending Processing parent.
    """
    request = create_bundle['request']
    original(request)
    verified(create_bundle, now)
    import self_paced_state as state
    parent = create_bundle['observed']['parent']
    if (parent.get('learningItemStatus'), parent.get('learningItemDraftExists'),
            parent.get('learningItemPublishedExists')) != ('ORA_DRAFT', 'Y', 'N'):
        raise ValueError('SPL-URL-LIFECYCLE: only verified Draft/Y/N may enter activation')
    return {**{k: request[k] for k in ('environment', 'host', 'principal', 'runbook_ref', 'task')},
            'operation': 'activate', 'execution_route': 'data_loader',
            'row_id': request['row_id'] + '-activate', 'object_key': parent['learningItemNumber'],
            'object_id': str(state.item_id(parent['learningItemId'])),
            'cap_number': parent['learningItemCatalogProfileNumber'],
            'inputs': {'learningItemNumber': parent['learningItemNumber'], 'learningItemStatus': 'ORA_ACTIVE'},
            'scope': {'content_readiness': True},
            'url_activation_origin': {'request_fingerprint': fingerprint(request),
                'receipt_fingerprint': fingerprint(create_bundle['submission']['receipt']),
                'observation_fingerprint': fingerprint(create_bundle['observed'])}}


def require_activation(request, facts, now=None):
    """Validate the real Draft phase and current baseline, not a provenance flag."""
    import self_paced_readback as readback
    control = facts.get('url_activation')
    if not isinstance(control, dict):
        raise ValueError('SPL-URL-LIFECYCLE: retained Draft phase evidence is required for staged activation')
    expected = activation_request(control, phase_time(control, now))
    if {k: v for k, v in request.items() if k != 'artifact_sha256'} != expected:
        raise ValueError('SPL-URL-LIFECYCLE: activation differs from its verified Draft handoff')
    current = facts['self_paced_snapshot']
    if (not validate_envelope(request, current, now)
            or current['parent'] != control['observed']['parent']
            or readback.comparable(current['collections']['content'], content=True)
               != readback.comparable(control['observed']['collections']['content'], content=True)):
        raise ValueError('SPL-BASELINE-DRIFT: refresh the Draft phase and activation preview')


def next_step(create_bundle=None, activation_bundle=None, now=None):
    """Resume the same two phases; a recorded uncertain phase is never replayed."""
    for phase, bundle in (('activation', activation_bundle), ('create', create_bundle)):
        if bundle is not None and not isinstance(bundle.get('submission'), dict):
            return {'status': 'reconciliation_required', 'phase': phase, 'automaticRetry': False}
    if activation_bundle is not None:
        import self_paced_readback as readback
        expected = activation_request(create_bundle, phase_time(create_bundle, now))
        if {k: v for k, v in activation_bundle['request'].items() if k != 'artifact_sha256'} != expected:
            raise ValueError('SPL-URL-LIFECYCLE: activation intent differs from verified Draft handoff')
        verified(activation_bundle, now)
        same_chain(create_bundle, activation_bundle)
        return {'status': 'published', 'automaticRetry': False,
                'identity': {k: activation_bundle['observed']['parent'][k]
                             for k in ('learningItemNumber', 'learningItemId')}}
    if create_bundle is not None:
        return {'status': 'activation_preview_required', 'automaticRetry': False,
                'request': activation_request(create_bundle, now)}
    return {'status': 'draft_preview_required', 'automaticRetry': False}
