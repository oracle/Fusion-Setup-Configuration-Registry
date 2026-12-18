"""Teams/Zoom instructor-account qualification; Core owns every load."""
from copy import deepcopy

from catalog_access import validate_envelope
from community_create_resolver import attributes, resource
from event_resources import BASE

SOURCE = 'event_provider_contract.collect'
FIELDS = {'onlineMeetingType', 'providerType', 'providerInstructorAccountId'}
MEETING_TYPE = 'ORA_INSTRUCTOR_ACCOUNT'
LOOKUP = 'ORA_WLF_ONLINE_MEETING_TYPE'
EFFECTS = 'Provider processing may create provider meetings and send invitations when learning is scheduled/activated. No direct meeting API is called. Do not replay an uncertain load.'


def prepare(request, choices, reads):
    """Resolve readable provider selections before binding evidence or approval."""
    from event_live_values import enabled_code
    result = deepcopy(request)
    if result.get('operation') != 'create' or not isinstance(choices, list) or not choices:
        raise ValueError('EVT-PROVIDER: select provider accounts for new activities')
    code = enabled_code(reads, LOOKUP, MEETING_TYPE)
    activities = result['inputs']['event']['activities']
    seen = set()
    for choice in choices:
        index = choice.get('activity_index')
        if type(index) is not int or not 0 <= index < len(activities) or index in seen:
            raise ValueError('EVT-PROVIDER: unique activity index required')
        seen.add(index)
        account = resolve_account(reads, choice.get('instructor_number'), choice.get('account_number'), choice.get('provider_type'))
        values = {'onlineMeetingType': code, 'providerType': account['providerType'],
                  'providerInstructorAccountId': account['providerInstructorAccountId']}
        row = activities[index]
        if any(k in row and row[k] != v for k, v in values.items()):
            raise ValueError('EVT-PROVIDER: preserve conflicting provider values for correction')
        row.update(values)
    result['provider_intent'] = deepcopy(choices)
    return result


def applies(request):
    event = request.get('inputs', {}).get('event', {})
    return bool(request.get('provider_intent')) or any(
        isinstance(row, dict) and (row.get('onlineMeetingType') == MEETING_TYPE
                                 or bool({'providerType', 'providerInstructorAccountId'} & set(row)))
        for row in event.get('activities', []))


def inspect_mapping(schema, describe):
    """Check complete provider columns in the same parent/activity mapping."""
    root = resource(describe, 'learningEvents')
    child = root.get('children', {}).get('activities', {})
    attrs = attributes(child)
    section = schema.sections_by_discriminator.get('activities')
    component = schema.components.get('activities', {})
    columns = list(section.attribute_names) if section else []
    if (schema.discriminator != 'learningEvents' or schema.schema_source != 'UCM_TEMPLATE'
            or component.get('ParentBusObjFileDiscriminator') != 'learningEvents'
            or component.get('SupportedActionsCode') not in ('MERGE', 'MERGE_DELETE')
            or any(columns.count(k) != 1 for k in FIELDS)
            or not any(a.get('method') == 'POST' and a.get('name') == 'create'
                       for a in child.get('collection', {}).get('actions', []))):
        raise ValueError('EVT-PROVIDER-MAPPING: same-load provider activity mapping is incomplete')
    for name in FIELDS:
        field = attrs.get(name, {})
        if (field.get('creatable', field.get('updatable')) is not True
                or field.get('allowChanges') not in ('always', 'inCreate')):
            raise ValueError('EVT-PROVIDER-MAPPING: provider field is not create-writable: ' + name)
    return {'status': 'metadata_qualified', 'fields': sorted(FIELDS)}


def resolve_account(reads, instructor_number, account_number, provider_type):
    """Exact instructor and expanded account directory; no synthesized item hash."""
    from re import fullmatch
    if (any(not isinstance(v, str) or not fullmatch(r'[A-Za-z0-9_-]+', v)
            for v in (instructor_number, provider_type))
            or not isinstance(account_number, str) or not account_number.strip()
            or any(ord(c) < 32 or c == '|' for c in account_number)):
        raise ValueError('EVT-PROVIDER-ACCOUNT: exact instructor/account numbers and provider code required')
    rows = reads.pages(BASE + 'learningInstructors', {
        'finder': 'findByInstructorNumber;instructorNumber=' + instructor_number,
        'expand': 'learningVirtualClassrooms', 'onlyData': 'false'})
    if (len(rows) != 1 or rows[0].get('instructorNumber') != instructor_number
            or rows[0].get('instructorStatus') != 'ORA_ACTIVE'):
        raise ValueError('EVT-PROVIDER-ACCOUNT: exact active instructor required')
    directory = rows[0].get('learningVirtualClassrooms', {})
    if (not isinstance(directory, dict) or directory.get('hasMore') is not False
            or not isinstance(directory.get('items'), list)):
        raise ValueError('EVT-PROVIDER-ACCOUNT: complete instructor account directory required')
    matches = [a for a in directory['items'] if isinstance(a, dict)
               and account_number in (a.get('instructorProviderAccountNumber'), a.get('providerAccountNumber'), a.get('providerAccountName'))]
    if len(matches) != 1:
        raise ValueError('EVT-PROVIDER-ACCOUNT: account is absent or ambiguous')
    account = matches[0]
    if (account.get('providerType') != provider_type
            or account.get('providerAccountStatus') != 'ORA_ACTIVE'
            or account.get('instructorProviderAccountStatus') != 'ORA_ACTIVE'
            or not fullmatch(r'[1-9][0-9]*', str(account.get('instructorProviderAccountId', '')))):
        raise ValueError('EVT-PROVIDER-ACCOUNT: incompatible, inactive or incomplete account')
    return {'instructorNumber': instructor_number, 'instructorProviderAccountNumber': account['instructorProviderAccountNumber'],
            'providerType': provider_type,
            'providerInstructorAccountId': str(account['instructorProviderAccountId'])}


def account_choices(reads, instructor_number):
    """Complete existing-account choices, without provider usernames or secrets.

    Unsupported providers remain visible with an explicit qualification reason.
    A displayed choice is not account validation or an execution authorization.
    """
    from re import fullmatch
    if not isinstance(instructor_number, str) or not fullmatch(r'[A-Za-z0-9_-]+', instructor_number):
        raise ValueError('EVT-PROVIDER-ACCOUNT: exact instructor number required')
    rows = reads.pages(BASE + 'learningInstructors', {
        'finder': 'findByInstructorNumber;instructorNumber=' + instructor_number,
        'expand': 'learningVirtualClassrooms', 'onlyData': 'false'})
    if (len(rows) != 1 or rows[0].get('instructorNumber') != instructor_number
            or rows[0].get('instructorStatus') != 'ORA_ACTIVE'):
        raise ValueError('EVT-PROVIDER-ACCOUNT: one active accessible instructor required')
    directory = rows[0].get('learningVirtualClassrooms', {})
    if (not isinstance(directory, dict) or directory.get('hasMore') is not False
            or not isinstance(directory.get('items'), list)):
        raise ValueError('EVT-PROVIDER-ACCOUNT: account directory is incomplete')
    result, seen = [], set()
    for row in directory['items']:
        number = row.get('instructorProviderAccountNumber') if isinstance(row, dict) else None
        if not isinstance(number, str) or not number or number in seen or not row.get('providerType'):
            raise ValueError('EVT-PROVIDER-ACCOUNT: incomplete or ambiguous account identity')
        seen.add(number)
        active = (row.get('providerAccountStatus') == 'ORA_ACTIVE'
                  and row.get('instructorProviderAccountStatus') == 'ORA_ACTIVE')
        supported = row['providerType'] in ('ORA_MSTEAMS', 'ORA_ZOOM')
        result.append({'instructor_number': instructor_number, 'account_number': number,
                       'account_name': row.get('providerAccountName') or number,
                       'provider_type': row['providerType'], 'active': active,
                       'available_for_event_qualification': active and supported,
                       'reason': 'Select and revalidate' if active and supported else
                       'Account is inactive' if not active else 'Provider template/behavior contract required'})
    return result


def collect(request, envelope, reads, schema, describe):
    """Collect current metadata and account observations, preserving execution gaps."""
    if not validate_envelope(request, envelope):
        raise ValueError('EVT-PROVIDER: fresh request-bound evidence required')
    if request.get('operation') not in ('create', 'activate'):
        raise ValueError('EVT-PROVIDER: provider updates require their own contract')
    mapping = inspect_mapping(schema, describe)
    from event_live_values import enabled_code
    code = enabled_code(reads, LOOKUP, MEETING_TYPE)
    choices = request.get('provider_intent')
    activities = request.get('inputs', {}).get('event', {}).get('activities', [])
    if not isinstance(choices, list) or not choices:
        raise ValueError('EVT-PROVIDER: retain explicit per-activity provider selections')
    observations, indices = [], set()
    from event_delivery import plan
    plan(request['inputs']['event'], request.get('delivery_intent'))
    for choice in choices:
        if not isinstance(choice, dict):
            raise ValueError('EVT-PROVIDER: malformed provider selection')
        index = choice.get('activity_index')
        if type(index) is not int or not 0 <= index < len(activities) or index in indices:
            raise ValueError('EVT-PROVIDER: unique activity index required')
        indices.add(index)
        account = resolve_account(reads, choice.get('instructor_number'),
                                  choice.get('account_number'), choice.get('provider_type'))
        row = activities[index]
        if (request['inputs']['event'].get('learningItemType') not in ('ORA_IN_PERSON', 'ORA_WEBINAR')
                or row.get('activityType') != 'ORA_ILT_ACTIVITY'
                or row.get('providerType') not in ('ORA_MSTEAMS', 'ORA_ZOOM') or row.get('onlineMeetingType') != code):
            raise ValueError('EVT-PROVIDER: this adapter requires a classroom/virtual Teams or Zoom ILT activity and Instructor Account meeting type')
        if (row.get('providerType') != account['providerType']
                or row.get('providerInstructorAccountId') != account['providerInstructorAccountId']
                or account['instructorNumber'] not in row.get('instructors', '').split(',')):
            raise ValueError('EVT-PROVIDER: activity and selected instructor account differ')
        if request['operation'] == 'create' and row.get('virtualClassroomURL'):
            raise ValueError('EVT-PROVIDER: supplied URL conflicts with provider-managed meeting')
        if request['operation'] == 'activate':
            validate = getattr(reads, 'validate_event_provider', None)
            if not callable(validate):
                raise ValueError('EVT-PROVIDER-VALIDATION: provider owner must supply the approved validation request and explicit success evaluator')
            # Trusted owner adapter executes its documented validation action once.
            # No generic payload, endpoint, success flag or replay is accepted here.
            validation = validate(deepcopy(account), request=request, envelope=envelope)
            if (not isinstance(validation, dict) or validation.get('source') != 'event_provider_validation.collect'
                    or not validate_envelope(request, validation)
                    or validation.get('account') != account or validation.get('status') != 'satisfied'):
                raise ValueError('EVT-PROVIDER-VALIDATION: current explicit account validation success required')
            account['validation'] = deepcopy(validation)
        observations.append({'activity_index': index, **account})
    required = {i for i, a in enumerate(activities) if a.get('onlineMeetingType') == MEETING_TYPE or {'providerType', 'providerInstructorAccountId'} & set(a)}
    if required != indices:
        raise ValueError('EVT-PROVIDER: provider selections must cover every provider activity exactly')
    return {**{k: deepcopy(envelope[k]) for k in ('binding', 'checked_at', 'expires_at')},
            'source': SOURCE, 'mapping': mapping, 'accounts': observations,
            'operation': request['operation'], 'meeting_type': code,
            'execution_enabled': True, 'automaticRetry': False, 'issues': [],
            'side_effects': EFFECTS}


def require_execution(request, facts, now=None):
    """Hard execution boundary until a provider-specific behavior adapter exists."""
    if not applies(request):
        return
    fact = facts.get('event_provider', {})
    if not validate_envelope(request, fact, now) or fact.get('source') != SOURCE:
        raise ValueError('EVT-PROVIDER: current provider qualification required')
    activities = request['inputs']['event']['activities']
    from event_delivery import plan
    plan(request['inputs']['event'], request.get('delivery_intent'))
    expected = {i for i, row in enumerate(activities) if row.get('onlineMeetingType') == MEETING_TYPE or {'providerType', 'providerInstructorAccountId'} & set(row)}
    accounts = fact.get('accounts', [])
    if (fact.get('operation') != request.get('operation') or request.get('operation') not in ('create', 'activate')
            or fact.get('execution_enabled') is not True
            or fact.get('mapping', {}).get('status') != 'metadata_qualified'
            or fact.get('meeting_type') != MEETING_TYPE or fact.get('issues') != []
            or fact.get('side_effects') != EFFECTS or not expected
            or len(accounts) != len(expected) or {a.get('activity_index') for a in accounts} != expected):
        raise ValueError('EVT-PROVIDER: complete qualified provider evidence required')
    for account in accounts:
        row = activities[account['activity_index']]
        if (row.get('providerInstructorAccountId') != account.get('providerInstructorAccountId')
                or request['inputs']['event'].get('learningItemType') not in ('ORA_IN_PERSON', 'ORA_WEBINAR')
                or row.get('activityType') != 'ORA_ILT_ACTIVITY'
                or account.get('instructorNumber') not in row.get('instructors', '').split(',')
                or row.get('providerType') not in ('ORA_MSTEAMS', 'ORA_ZOOM') or account.get('providerType') not in ('ORA_MSTEAMS', 'ORA_ZOOM')
                or row.get('providerType') != account.get('providerType')
                or row.get('onlineMeetingType') != MEETING_TYPE):
            raise ValueError('EVT-PROVIDER: provider payload differs from current account evidence')
        if request['operation'] == 'activate':
            validation = account.get('validation', {})
            identity = {k: v for k, v in account.items() if k not in ('activity_index', 'validation')}
            if (not validate_envelope(request, validation, now) or validation.get('account') != identity
                    or validation.get('source') != 'event_provider_validation.collect'
                    or validation.get('status') != 'satisfied'):
                raise ValueError('EVT-PROVIDER: activation requires current explicit provider validation')
