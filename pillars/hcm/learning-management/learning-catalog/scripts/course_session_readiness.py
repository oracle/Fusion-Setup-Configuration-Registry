"""Assess current Course owner observations; never manufacture or renew evidence."""
from catalog_access import result, validate_envelope, assess_access, assess_scope, contract
import course_capture as capture
import course_parent_create as parent
import course_field_update as fields
import course_child_eligibility as children
import course_association_contract as association
import course_activation_contract as activation
import course_combined_create as combined
import course_cap_replacement as cap
import catalog_cap_intake as cap_intake


def preserved_catalog(request, evidence, now):
    """Establish unchanged CAP from the exact operation's independently read Course."""
    facts = evidence.get('foundations', {})
    snapshot = facts.get('field_update_snapshot')
    before = None
    if fields.applies(request) and fields.assess(request, snapshot, now)['status'] == 'satisfied':
        before = snapshot['course']
    elif request.get('operation') == 'update' and children.applies(request):
        eligibility = facts.get('child_eligibility')
        if association.assess(request, facts.get('association_execution'), eligibility, now)['status'] == 'satisfied':
            before = eligibility.get('membership', {}).get('catalog_context')
    elif activation.applies(request):
        snapshot = facts.get('activation_snapshot')
        if (activation.assess(request, snapshot, facts.get('content_readiness'), facts.get('assignment_impact'), now)['status'] == 'satisfied'
                and snapshot.get('preservation_complete') is True):
            before = snapshot.get('preserved_fields')
    return (isinstance(before, dict) and before.get('learningItemNumber') == request.get('object_key')
            and str(before.get('learningItemId')) == str(request.get('object_id'))
            and before.get('learningItemType') == 'ORA_COURSE'
            and before.get('learningItemStatus') in ('ORA_DRAFT', 'ORA_ACTIVE')
            and before.get('learningItemVisibility') in ('PUBLIC', 'PRIVATE')
            and before.get('learningItemCatalogProfileNumber') == request.get('cap_number')
            and 'learningItemCatalogProfileNumber' not in request.get('inputs', {}))


def assess(request, evidence, rule, event, now=None):
    name = rule['id']
    source = 'course_session_readiness.' + name
    def answer(status, reason, **details):
        return result(name, status, source, reason, **details)
    fact = evidence.get('read_observations', {}).get(name, {})
    if (request.get('task') != 'manage-courses' or not validate_envelope(request, evidence, now)
            or not validate_envelope(request, fact, now) or fact.get('provider') != rule['provider']
            or not fact.get('source')):
        return answer('unverified', 'Collect current target/request-bound owner observations')
    if name == 'loader_registration':
        if rule.get('checks') != ['exact_registration', 'operation_supported', 'all_fields_mapped']:
            return answer('unverified', 'New registration checks require Course evaluator coverage')
        registration = fact.get('registration', {})
        sections = evidence.get('foundations', {}).get('course_source_sections', {}).get('sections', {})
        if (fact.get('source') != 'load_business_object_schema'
                or not fact.get('business_object_id')
                or str(registration.get('BusinessObjectId')) != str(fact['business_object_id'])
                or registration.get('BusObjTopDiscriminator') != capture.ROOT
                or registration.get('RestTopResource') != capture.ROOT
                or registration.get('ObjectType') != 'ADF_REST'
                or fact.get('sections') != {k: v['headers'] for k, v in sections.items()}):
            return answer('unverified', 'Resolve exact current Course ADF REST registration and template')
        try:
            capture.validate(request, evidence['foundations'], event, now)
        except (KeyError, TypeError, ValueError, AttributeError):
            return answer('unverified', 'Validate operation, mapping and every captured Course field')
        return answer('satisfied', 'Current registration and exact captured operation/fields validated; no write grant inferred',
                      checked_at=fact['checked_at'], checks=rule['checks'])
    if name == 'cap_readiness':
        if rule.get('checks') != ['exact_profile', 'usable_state', 'default_when_requested']:
            return answer('unverified', 'New CAP checks require Course evaluator coverage')
        if cap.applies(request):
            snapshot = evidence.get('foundations', {}).get('field_update_snapshot')
            assessment = fields.assess(request, snapshot, now)
            return answer(assessment['status'], assessment['reason'])
        response = fact.get('response', {})
        if not isinstance(response, dict):
            return answer('unverified', 'Resolve the exact CAP owner response')
        matches = response.get('matches', [])
        if (response.get('status') != 'matched' or response.get('pagination_completed') is not True
                or response.get('match_count') != 1 or not isinstance(matches, list) or len(matches) != 1
                or not isinstance(matches[0], dict)
                or response.get('host') != request['host'] or response.get('environment') != request['environment']
                or response.get('taskCode') != 'CUSTOM_MANAGE_CATALOG_ADMINISTRATION_PROFILES'
                or response.get('outcomes', {}).get('CAP-R-GET') != 'complete'
                or response.get('side_effects') != []
                or matches[0].get('learningCatalogProfileNumber') != request.get('cap_number')):
            return answer('unverified', 'Resolve one complete exact CAP through its owner on the selected target')
        row = matches[0]
        # Parent-create or exact unchanged Course/CAP state. Readability alone
        # never establishes contributor access.
        facts = evidence.get('foundations', {})
        combined_ready = (combined.applies(request) and combined.assess(request, facts.get('association_execution'),
                          facts.get('child_eligibility'), now)['status'] == 'satisfied')
        creating = ((parent.applies(request) or combined_ready)
                    and request.get('inputs', {}).get('learningItemCatalogProfileNumber') == request.get('cap_number')
                    and request.get('inputs', {}).get('learningItemStatus') == 'ORA_DRAFT'
                    and request.get('inputs', {}).get('learningItemVisibility') in ('PUBLIC', 'PRIVATE'))
        access = assess_access(request, evidence, now)
        scoped = (access.get('status') == 'satisfied'
                  and assess_scope(request, access, evidence.get('cap'), evidence.get('object_access'), now)['status'] == 'satisfied')
        # New parents and ordinary scalar updates use the same CAP state rules
        # as replacement. Their independent access gate may establish all-items
        # authority or exact contributor scope; a CAP GET never establishes it.
        field_preserving = fields.applies(request) and preserved_catalog(request, evidence, now)
        if creating or field_preserving:
            if not scoped:
                return answer('unverified', 'Resolve Course operation authority and exact selected CAP scope')
            if (request.get('cap_intent') not in (None, 'system_default')
                    or request.get('cap_intent') == 'system_default' and not cap_intake.default_profile(row)):
                return answer('unverified', 'Selected profile differs from the requested CAP intent')
            try:
                basis = cap.usability(row, draft_create=creating)
            except ValueError as exc:
                return answer('unverified', str(exc))
            return answer('satisfied', 'Exact usable CAP qualified for Draft creation' if creating else
                          'Exact usable CAP preserved during field update',
                          checked_at=fact['checked_at'], checks=rule['checks'],
                          observed_processing_status=row.get('processingStatus'), usability_basis=basis)
        preserving = (scoped and access.get('privilege') in contract('manage-courses')['all_items_privileges']
                      and preserved_catalog(request, evidence, now))
        if (preserving and request.get('cap_intent') is None
                and (row.get('isSystemDefault') is False or row.get('isSystemDefault') == 'N')):
            if row.get('status') != 'ORA_ACTIVE' or row.get('processingStatus') != 'ORA_PROCESSING_SUCCEEDED':
                return answer('unverified', 'Unchanged custom CAP must be Active with successful processing')
            if row.get('visibility') not in ('ORA_EVERYONE', 'ORA_CONTRIBUTORS'):
                return answer('unverified', 'Resolve custom CAP visibility compatibility through the owner')
            return answer('satisfied', 'Existing Active custom CAP preserved under all-items maintenance access; no CAP replacement or contributor grant inferred',
                          checked_at=fact['checked_at'], checks=rule['checks'],
                          observed_processing_status=row['processingStatus'],
                          usability_basis='unchanged_processed_custom_profile')
        if request.get('cap_intent') != 'system_default' or not (creating or preserving):
            return answer('unverified', 'Obtain complete operation-specific CAP owner findings')
        if row.get('status') != 'ORA_ACTIVE' or row.get('isSystemDefault') not in (True, 'Y'):
            return answer('missing', 'Requested default CAP must be Active and system-default')
        if row.get('visibility') != 'ORA_EVERYONE':
            return answer('unverified', 'Resolve CAP visibility compatibility through the owner')
        return answer('satisfied', ('Existing Active default CAP preserved under all-items maintenance access'
                      if preserving else 'Active default CAP usable for Draft parent create')
                      + '; processing and contributor access remain separate',
                      checked_at=fact['checked_at'], checks=rule['checks'],
                      observed_processing_status=row.get('processingStatus'))
    return answer('unverified', 'No Course observation evaluator for this requirement')
