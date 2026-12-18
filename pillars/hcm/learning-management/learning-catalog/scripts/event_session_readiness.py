"""Evaluate missing session findings from independent owner observations only."""
from catalog_access import result, validate_envelope
import event_capture as capture


def assess(request, evidence, rule, event, now=None):
    name = rule['id']
    def answer(status, reason):
        return result(name, status, 'event_session_readiness.' + name, reason)
    if not validate_envelope(request, evidence, now):
        return answer('unverified', 'Collect fresh request-bound evidence')
    if name == 'event_graph':
        try:
            capture.validate(request, evidence['foundations'], event, now)
            return answer('satisfied', 'Exact captured parent and activities match validated intent')
        except (ValueError, KeyError, TypeError, AttributeError):
            return answer('unverified', 'Resolve captured Event graph')
    fact = evidence.get('read_observations', {}).get(name, {})
    if (not validate_envelope(request, fact, now) or fact.get('provider') != rule['provider']
            or not fact.get('source')):
        return answer('unverified', 'Collect current exact owner observations')
    if name == 'loader_registration':
        registration = fact.get('registration', {})
        sections = evidence.get('foundations', {}).get('event_source_sections', {}).get('sections', {})
        if (fact.get('source') != 'load_business_object_schema'
                or not fact.get('business_object_id')
                or str(registration.get('BusinessObjectId')) != str(fact['business_object_id'])
                or registration.get('BusObjTopDiscriminator') != capture.ROOT
                or registration.get('RestTopResource') != capture.ROOT
                or registration.get('ObjectType') != 'ADF_REST'
                or fact.get('sections') != {k: v['headers'] for k, v in sections.items()}):
            return answer('unverified', 'Resolve exact Event ADF REST registration and template')
        try:
            capture.validate(request, evidence['foundations'], event, now)
        except (ValueError, KeyError, TypeError, AttributeError):
            return answer('unverified', 'Validate every captured operation and field')
        return answer('satisfied', 'Current registered operation and all captured fields verified')
    if name == 'cap_readiness':
        response = fact.get('response', {})
        matches = response.get('matches', [])
        if (response.get('status') != 'matched' or response.get('pagination_completed') is not True
                or response.get('match_count') != 1 or len(matches) != 1
                or response.get('host') != request['host'] or response.get('environment') != request['environment']
                or response.get('side_effects') != []
                or response.get('outcomes', {}).get('CAP-R-GET') != 'complete'
                or matches[0].get('learningCatalogProfileNumber') != request.get('cap_number')):
            return answer('unverified', 'Resolve complete exact CAP owner read')
        row = matches[0]
        if row.get('status') != 'ORA_ACTIVE' or row.get('visibility') != 'ORA_EVERYONE':
            return answer('missing', 'Selected CAP must be active and visible to Everyone')
        default_intent = request.get('cap_intent') == 'system_default'
        if request.get('operation') == 'activate':
            from event_activation import assess as assess_activation
            snapshot = evidence.get('foundations', {}).get('event_activation_snapshot')
            default_intent = (assess_activation(request, snapshot, now)['status'] == 'satisfied'
                              and snapshot['parent'].get('learningItemCatalogProfileNumber') == request.get('cap_number'))
        if not default_intent or row.get('isSystemDefault') not in (True, 'Y'):
            return answer('unverified', 'Custom CAP usability requires complete owner findings')
        if request.get('inputs', {}).get('event', {}).get('learningItemCatalogProfileNumber') != request['cap_number']:
            return answer('missing', 'Retained Event and selected CAP differ')
        return answer('satisfied', 'Exact active system-default CAP verified; access is assessed separately')
    return answer('unverified', 'Unimplemented owner evaluation')
