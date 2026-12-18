"""Exact business-label and public-person resolution through Core-owned reads.

No learner URL reads, fuzzy matching, inferred people, writes, or approvals.
The publicWorkers contract returns current active workers. Only the fields
needed for a supplied author/instructor are retained in private evidence.
"""
from copy import deepcopy
from datetime import datetime

from catalog_access import binding, fingerprint, validate_envelope
from community_create_resolver import VERSION, ResolutionError, attributes, resource

ROOT = 'learningSelfPacedItems'
PATH = f'/hcmRestApi/resources/{VERSION}/{ROOT}'
PEOPLE = f'/hcmRestApi/resources/{VERSION}/publicWorkers'
CODES = frozenset(('learningItemPublisher', 'learningItemBusinessDriver',
                   'learningItemLearningLevel', 'learningItemNotificationPattern'))
ROLES = {'author': ('learningItemAuthorPersonNumber', 'learningItemAuthorType'),
         'instructor': ('learningItemInstructorPersonNumber', 'learningItemInstructorType')}
SOURCE = 'self_paced_business_references.collect'
DOC = 'https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-publicworkers-get.html'


def needed(request):
    return bool(CODES & request.get('reference_intents', {}).keys() or request.get('person_intents'))


def _literal(value):
    if (not isinstance(value, str) or not value.strip()
            or any(c in "'\\|" or ord(c) < 32 for c in value)):
        raise ResolutionError('Use an exact person number, email or name with query-safe characters; retain and clarify other names.')
    return "'" + value + "'"


def collect(request, reads, now):
    from self_paced_content_contract import lookup_route
    from self_paced_references import _active, _text, select
    root = resource(reads.get(PATH + '/describe'), ROOT)
    fields, routes, intent = {}, {}, request.get('reference_intents', {})
    required_codes = {k: intent[k] for k in CODES & intent.keys()}
    if request.get('person_intents'):
        if set(request['person_intents']) - ROLES.keys():
            raise ResolutionError('Only author and instructor references are supported.')
        required_codes.update({ROLES[role][1]: 'ORA_PERSON' for role in request['person_intents']})
    for field, value in sorted(required_codes.items()):
        path, query = lookup_route(root, reads.host, field)
        typ = query['finder'].split('=', 1)[1]
        eligible = reads.pages(path, query)
        definitions = reads.pages(f'/fscmRestApi/resources/{VERSION}/commonLookups/{typ}/child/lookupCodes')
        selected = select(eligible, value, 'LookupCode', 'Meaning')
        matches = [r for r in definitions if r.get('LookupCode') == selected['LookupCode']]
        if len(matches) != 1 or not _active(matches[0], now.date()):
            raise ResolutionError('The selected ' + field + ' is not uniquely enabled and effective.')
        fields[field] = {k: deepcopy(matches[0][k]) for k in
                         ('LookupCode', 'EnabledFlag', 'StartDateActive', 'EndDateActive')}
        fields[field]['Meaning'] = selected['Meaning']
        routes[field] = {'path': path, 'query': query, 'eligibility_type': typ}
    people = {}
    if request.get('person_intents'):
        person_meta = attributes(resource(reads.get(PEOPLE + '/describe'), 'publicWorkers'))
        queryable = [k for k in ('PersonNumber', 'WorkEmail', 'DisplayName', 'FullName')
                     if person_meta.get(k, {}).get('queryable') is True]
        if not {'PersonNumber', 'WorkEmail', 'DisplayName'} <= set(queryable):
            raise ResolutionError('The public worker directory has not confirmed its exact reference filters.')
        cache = {}
        for role, value in request['person_intents'].items():
            literal = _literal(value)
            query = {'q': ' or '.join(k + '=' + literal for k in queryable)}
            if value not in cache:
                rows = reads.pages(PEOPLE, query)
                # A name shared by several people is unresolved, even if one
                # row appears first. Complete pagination belongs to Core.
                matches = [r for r in rows if any(r.get(k) == value for k in queryable)]
                if (len(matches) != 1 or len(rows) != 1
                        or not _text(matches[0].get('PersonNumber'))
                        or isinstance(matches[0].get('PersonId'), bool)
                        or not str(matches[0].get('PersonId', '')).isdigit()):
                    raise ResolutionError('The ' + role + ' is missing or ambiguous. Supply an exact person number or email.')
                cache[value] = {k: deepcopy(matches[0].get(k)) for k in
                                ('PersonId', 'PersonNumber', 'DisplayName', 'FullName', 'WorkEmail')}
            people[role] = {'intent': value, 'person': deepcopy(cache[value]), 'path': PEOPLE, 'query': query,
                            'query_fields': queryable}
    return {'fields': fields, 'routes': routes, 'people': people,
            'source': SOURCE, 'person_contract': DOC}


def validate(options, request, now):
    """Validate retained options rather than trusting a technical pass flag."""
    from self_paced_content_contract import lookup_route
    from self_paced_references import _active, select
    value = options.get('business', {})
    if value.get('source') != SOURCE or value.get('person_contract') != DOC:
        raise ResolutionError('Refresh the business references for this request.')
    expected = CODES & request.get('reference_intents', {}).keys()
    person_intents = request.get('person_intents', {})
    if set(person_intents) - ROLES.keys() or set(value.get('people', {})) != set(person_intents):
        raise ResolutionError('The supplied people changed after resolution.')
    expected |= {ROLES[role][1] for role in person_intents}
    if set(value.get('fields', {})) != expected or set(value.get('routes', {})) != expected:
        raise ResolutionError('The supplied lookup choices changed after resolution.')
    for field, row in value['fields'].items():
        intent = request.get('reference_intents', {}).get(field, 'ORA_PERSON')
        if not _active(row, now.date()) or select([row], intent, 'LookupCode', 'Meaning') != row:
            raise ResolutionError('The resolved business choice is no longer eligible.')
        route = value['routes'][field]
        # Reconstruct the expected advertised route with the same strict
        # parser used at collection. Options digest binds the actual response.
        typ = route.get('eligibility_type', '')
        node = {'attributes': [{'name': field, 'lov': {'childRef': field,
                  'attributeMap': [{'source': 'LookupCode', 'target': field}]}}],
                'item': {'links': [{'name': field, 'rel': 'lov',
                    'href': route.get('path', '') + '?finder=' + route.get('query', {}).get('finder', '')}]}}
        if lookup_route(node, request['host'], field) != (route['path'], route['query']) or route['query']['finder'] != 'LookupTypeFinder;LookupType=' + typ:
            raise ResolutionError('The resolved lookup route changed.')
    for role, row in value['people'].items():
        person = row.get('person', {})
        fields = row.get('query_fields', [])
        literal = _literal(person_intents[role])
        if (row.get('intent') != person_intents[role] or row.get('path') != PEOPLE
                or not isinstance(person.get('PersonNumber'), str) or not person['PersonNumber']
                or isinstance(person.get('PersonId'), bool) or not str(person.get('PersonId', '')).isdigit()
                or not {'PersonNumber', 'WorkEmail', 'DisplayName'} <= set(fields)
                or set(fields) - {'PersonNumber', 'WorkEmail', 'DisplayName', 'FullName'}
                or row.get('query') != {'q': ' or '.join(k + '=' + literal for k in fields)}
                or not any(person.get(k) == person_intents[role] for k in fields)):
            raise ResolutionError('The resolved person differs from the supplied reference.')
    return value


def enrich(request, options, now):
    value = validate(options, request, now)
    result, selected = deepcopy(request), {}
    for field, row in value['fields'].items():
        current = result['inputs'].get(field)
        intent = request.get('reference_intents', {}).get(field)
        if current not in (None, intent, row['LookupCode']):
            raise ResolutionError('A supplied value conflicts with its resolved business reference.')
        result['inputs'][field] = row['LookupCode']
        selected[field] = row['LookupCode']
    for role, row in value['people'].items():
        field = ROLES[role][0]
        number = row['person']['PersonNumber']
        if result['inputs'].get(field) not in (None, number):
            raise ResolutionError('A supplied person number conflicts with its resolved reference.')
        result['inputs'][field] = selected[field] = number
    return result, selected


def findings(request):
    resolution = request['reference_resolution']
    options = resolution['options']
    return {'source': SOURCE, 'provider': 'learning-catalog.manage-self-paced-learning',
            'binding': binding(request), 'checked_at': options['checked_at'], 'expires_at': options['expires_at'],
            'values': deepcopy(resolution['selections']['business']), 'options_digest': options['digest']}


def validated_values(request, fact, now=None):
    from self_paced_references import validate_resolution
    validate_resolution(request, now=now)
    if not validate_envelope(request, fact, now) or fact != findings(request):
        raise ResolutionError('Refresh the exact business-reference findings.')
    return fact['values']
