"""Evaluate SPL create and existing-item loader/CAP reads; no writes, grants or pass-flag inputs."""
from catalog_access import result, validate_envelope, assess_access, assess_scope, contract
import self_paced_state as state
import self_paced_cap_replacement as cap
import catalog_cap_intake as intake


def assess(request, evidence, rule, now=None):
    name = rule['id']
    def answer(status, reason):
        return result(name, status, 'self_paced_update_readiness.' + name, reason)
    facts = evidence.get('foundations', {})
    snapshot = facts.get('self_paced_snapshot', {})
    observed = evidence.get('read_observations', {}).get(name, {})
    if (request.get('task') != 'manage-self-paced-learning' or request.get('operation') not in ('create', 'update', 'activate', 'deactivate')
            or not validate_envelope(request, evidence, now)
            or not validate_envelope(request, observed, now)
            or observed.get('provider') != rule['provider']):
        return answer('unverified', 'Current request-bound owner observations required')
    checked = state.assess(request, snapshot, now)
    if checked['status'] != 'satisfied':
        return answer('unverified', checked['reason'])
    if name == 'loader_registration':
        registration = observed.get('registration', {})
        mapping = snapshot['loaderContract']['registration_contract']
        from self_paced_workbook import core_metadata
        core = core_metadata()
        try:
            sections = {k: [core.normalize_attribute_name(v) for v in headers
                            if not core.is_source_reference_attribute(core.normalize_attribute_name(v))]
                        for k, headers in observed['sections'].items()}
        except (KeyError, TypeError, AttributeError, ValueError):
            return answer('unverified', 'Complete registered template headers required')
        if (rule.get('checks') != ['exact_registration', 'operation_supported', 'all_fields_mapped']
                or observed.get('source') != 'load_business_object_schema'
                or str(registration.get('BusinessObjectId')) != str(mapping['businessObjectId'])
                or str(observed.get('business_object_id')) != str(mapping['businessObjectId'])
                or registration.get('ObjectType') != 'ADF_REST'
                or registration.get('BusObjTopDiscriminator') != state.ROOT
                or registration.get('RestTopResource') != state.ROOT
                or sections != {k: v['headers'] for k, v in mapping['serialized_sections'].items()}):
            return answer('unverified', 'Current registration and snapshot template must identify the same SPL mapping')
        return answer('satisfied', 'Current registration, ' + ('POST' if request['operation'] == 'create' else 'PATCH') + ' operation and requested field mappings verified; capture remains required')
    if name == 'cap_readiness':
        if rule.get('checks') != ['exact_profile', 'usable_state', 'default_when_requested']:
            return answer('unverified', 'New CAP checks require owner evaluator coverage')
        try:
            row = cap.profile(observed.get('response'), request, request['cap_number'])
            if cap.applies(request):
                cap.assess(request, snapshot.get('cap_replacement'),
                    snapshot.get('owner_findings', {}).get('cap_replacement_access'), now)
                return answer('satisfied', 'Current and replacement CAP independently qualified')
            access = assess_access(request, evidence, now)
            if (access['status'] != 'satisfied'
                    or access.get('privilege') not in contract(request['task'])['all_items_privileges']
                    or assess_scope(request, access, evidence.get('cap'), evidence.get('object_access'), now)['status'] != 'satisfied'):
                raise ValueError('Selected CAP needs current all-items authority or explicit owner findings')
            if request.get('cap_intent') not in (None, 'system_default'):
                raise ValueError('Unsupported CAP intent')
            default = intake.default_profile(row)
            if request.get('cap_intent') == 'system_default' and not default:
                raise ValueError('Requested default CAP differs from current profile')
            if (row.get('status') != 'ORA_ACTIVE' or row.get('visibility') != 'ORA_EVERYONE'
                    or (row.get('processingStatus') != 'ORA_PROCESSING_SUCCEEDED'
                        and not (default and 'processingStatus' in row and row['processingStatus'] is None))):
                raise ValueError('Selected CAP must be Active and processed, or the observed seeded default')
            return answer('satisfied', 'Exact usable CAP verified under current all-items authority')
        except (ValueError, TypeError, KeyError, AttributeError) as exc:
            return answer('unverified', str(exc))
    return answer('unverified', 'No evaluator for this requirement')
