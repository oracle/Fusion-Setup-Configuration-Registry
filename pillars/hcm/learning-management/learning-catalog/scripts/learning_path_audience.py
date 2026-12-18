"""Add User Group and Person audiences to an independently resolved Private Learning Path.

All writes must use Data Loader. Retained helpers resolve and inspect audience
mappings; direct REST execution is disabled.
"""
from copy import deepcopy
from datetime import datetime, timezone

from catalog_access import binding, fingerprint, validate_envelope
from community_create_resolver import VERSION
from self_paced_visibility import audience, visibility
import self_paced_audience as shared

SOURCE = 'learning_path_audience.collect'
PATH = f'/hcmRestApi/resources/{VERSION}/learningPaths'


def parent_inputs(request):
    inputs = request.get('inputs', {})
    return inputs.get('learning_path', inputs)


def normalize(request, groups, *, catalog_visibility=None, reference_kind='name', audience_type='User Group'):
    """Retain audience intent outside loader fields; never silently drop it."""
    result = deepcopy(request)
    result.setdefault('inputs', {})
    inputs = parent_inputs(result)
    if catalog_visibility is not None:
        code = visibility(catalog_visibility)
        if inputs.get('learningItemVisibility', code) != code:
            raise ValueError('LPT-AUDIENCE: conflicting visibility choices')
        inputs['learningItemVisibility'] = code
    if isinstance(groups, str):
        values = [groups] if audience_type=='Person' else groups.split(',')
        groups = [{'type':audience_type,'reference':{'kind':reference_kind,'value':value.strip()}}
                  for value in values]
    result['audience_intent'] = [] if groups is None or groups == [] else audience(groups)
    validate(result)
    return result


def validate(request):
    if request.get('task') != 'manage-learning-paths' or request.get('operation') not in ('create', 'update'):
        raise ValueError('LPT-AUDIENCE: use Learning Path creation or update through Core Data Loader')
    selected = request.get('audience_intent')
    if selected is None or selected == []:
        return []
    if parent_inputs(request).get('learningItemVisibility') != 'PRIVATE':
        raise ValueError('LPT-AUDIENCE: retain selections and set catalog visibility to Private')
    rows = audience(selected)
    return rows


def _collect_validated(request, envelope, reads, now=None):
    fact = shared.collect(request, envelope, reads, now)
    person_refs = request.get('person_reference_pairs', {})
    if person_refs:
        expected = {str(r['sourceTypeId']) for r in fact['rows'] if r['sourceType']=='ORA_PERSON'}
        for kind, value in person_refs.items():
            path, name, key, filters = shared.DIRECTORIES['Person']
            field = filters[kind]
            attrs = shared.attributes(shared.resource(reads.get(path+'/describe'), name))
            if attrs.get(field, {}).get('queryable') is not True:
                raise ValueError('LPT-AUDIENCE: person reference field cannot be queried exactly')
            candidates = reads.pages(path, {'q':field+'='+shared.literal(value)})
            if (len(candidates)!=1 or candidates[0].get(field)!=value
                    or str(candidates[0].get(key)) not in expected):
                raise ValueError('LPT-AUDIENCE: paired person references must identify the same accessible person')
        fact['verified_person_reference_pairs'] = deepcopy(person_refs)
        fact['fingerprint'] = fingerprint({k:v for k,v in fact.items() if k!='fingerprint'})
    pairs = request.get('user_group_pairs', [])
    for pair in pairs:
        candidates = reads.pages(shared.GROUPS, {'q': 'learningOrganizationNumber=' + shared.literal(pair['number'])})
        if (len(candidates) != 1 or candidates[0].get('learningOrganizationNumber') != pair['number']
                or candidates[0].get('title') != pair['name']
                or candidates[0].get('status') != 'ORA_ACTIVE'
                or candidates[0].get('processingStatus') != 'ORA_PROCESSING_SUCCEEDED'):
            raise ValueError('LPT-AUDIENCE: paired User Group name/number must identify the same active processed group')
        if str(candidates[0].get('learningOrganizationId')) not in {str(r['sourceTypeId']) for r in fact['rows'] if r['sourceType']=='ORA_LEARNING_ORGANIZATION'}:
            raise ValueError('LPT-AUDIENCE: paired group identity differs from resolved audience')
    if pairs:
        fact['verified_group_pairs'] = deepcopy(pairs)
        fact['fingerprint'] = fingerprint({k:v for k,v in fact.items() if k != 'fingerprint'})
    return fact


def collect(request, envelope, reads, now=None):
    try:
        if request.get('audience_resolution_errors'):
            shared.access_assessment(request,envelope,now)
            raise ValueError('SPL-AUDIENCE-LOOKUP-AMBIGUOUS: correct the customer group title/number before linking')
        return _collect_validated(request, envelope, reads, now)
    except ValueError as error:
        # Only confirmed business-reference failures may defer an audience.
        # Auth, metadata, transport and stale evidence remain ordinary blockers.
        message = str(error)
        correctable = any(text in message for text in (
            'SPL-AUDIENCE-LOOKUP-EMPTY', 'SPL-AUDIENCE-LOOKUP-AMBIGUOUS',
            'SPL-AUDIENCE-LOOKUP-MISMATCH', 'select an active User Group',
            'paired User Group name/number', 'paired group identity differs', 'paired person references'))
        if request.get('operation') != 'create' or not correctable or not validate_envelope(request, envelope, now):
            raise
        fact = {**{k:deepcopy(envelope[k]) for k in ('binding','checked_at','expires_at')},
                'provider':'learning-catalog.manage-learning-paths','source':SOURCE,
                'status':'pending_correction','rows':[], 'audience_linking_ready':False,
                'correction_required':True, 'requested_groups':deepcopy(validate(request)),
                'reason':'A supplied audience reference is invalid, ambiguous, unavailable or mismatched. Ask for a corrected group name/number or person number/name/email. Path creation may continue; audience linking remains pending.'}
        detail = getattr(error, 'detail', {})
        if type(detail.get('selection_index')) is int:
            fact['correction_selection_index'] = detail['selection_index']
            fact['reason'] += ' Correct audience entry ' + str(detail['selection_index'] + 1) + '.'
        fact['fingerprint'] = fingerprint(fact)
        return fact


def assess(request, fact, now=None):
    if (request.get('operation') == 'create' and validate_envelope(request, fact, now)
            and fact.get('provider') == 'learning-catalog.manage-learning-paths' and fact.get('source') == SOURCE
            and fact.get('status') == 'pending_correction' and fact.get('rows') == []
            and fact.get('requested_groups') == validate(request)
            and fact.get('fingerprint') == fingerprint({k:v for k,v in fact.items() if k != 'fingerprint'})):
        return {'status':'satisfied', 'audience_linking_ready':False, 'correction_required':True,
                'reason':fact['reason'], 'warnings':[fact['reason']]}
    result = shared.assess(request, fact, now)
    if request.get('person_reference_pairs') and (fact or {}).get('verified_person_reference_pairs') != request['person_reference_pairs']:
        return {'status':'unverified','reason':'Validate all supplied person name/number/email references before linking'}
    if request.get('user_group_pairs') and (fact or {}).get('verified_group_pairs') != request['user_group_pairs']:
        return {'status':'unverified','reason':'Validate paired User Group name/number identities before linking'}
    return result


def current_parent(reads, prepared):
    from self_paced_state import number
    key = number(prepared['parent_number'])
    rows = reads.pages(PATH, {'finder': 'findByLearningItemNumber;learningItemNumber=' + key})
    if (len(rows) != 1 or rows[0].get('learningItemNumber') != key
            or rows[0].get('learningItemType') != 'ORA_SPECIALIZATION'
            or rows[0].get('learningItemVisibility') != 'PRIVATE'):
        raise ValueError('LPT-AUDIENCE: resolve one exact current Private Learning Path')
    shared.numeric_id(rows[0].get('learningItemId'))
    return rows[0]


def loader_schema_fingerprint(schema):
    return fingerprint({'id': schema.business_object_id, 'type': schema.object_type,
                        'sections': {s.discriminator: list(s.attribute_names) for s in schema.sections},
                        'components': schema.components, 'attributes': schema.attributes})


def validate_loader_schema(schema):
    """Require current Core-resolved standalone registration, not a REST child."""
    from catalog_component_contract import component_path
    root = 'learningItemAudiences'
    if schema.discriminator != root or schema.object_type != 'ADF_REST':
        raise ValueError('LPT-AUDIENCE: resolve the standalone ADF_REST learningItemAudiences BO')
    if component_path(schema, root) != root:
        raise ValueError('LPT-AUDIENCE: expected standalone audience registration')
    required = {'RestAction', 'learningItemId', 'learningItemType', 'sourceTypeId', 'sourceType'}
    section = schema.sections_by_discriminator.get(root)
    if section is None or not required.issubset(section.attribute_names):
        raise ValueError('LPT-AUDIENCE: published template lacks audience create fields')
    if schema.components[root].get('SupportedActionsCode') not in ('MERGE', 'MERGE_DELETE'):
        raise ValueError('LPT-AUDIENCE: published registration does not support create')
    return {'business_object': root, 'schema_fingerprint': loader_schema_fingerprint(schema)}


def plan(request, original, envelope, reads, now=None, *, schema):
    """Prepare missing-association rows for Core Data Loader after parent verification.

Bind the returned/generated parent number into object_key and recollect evidence
before this follow-up. This is also the existing-path audience-only entry point.
"""
    now = now or datetime.now(timezone.utc)
    validate(request)
    if original.get('status') == 'pending_correction':
        raise ValueError('LPT-AUDIENCE: correct and revalidate audience selections before linking; parent creation is separate')
    validate_loader_schema(schema)
    if not request.get('object_key'):
        raise ValueError('LPT-AUDIENCE: bind the verified path number as object_key before audience approval')
    if assess(request, original, now)['status'] != 'satisfied':
        raise ValueError('LPT-AUDIENCE: refresh request-bound audience evidence')
    fresh = collect(request, envelope, reads, now)
    if fresh['rows'] != original['rows'] or fresh['metadata_fingerprint'] != original['metadata_fingerprint']:
        raise ValueError('LPT-AUDIENCE: audience identities or metadata changed; prepare a fresh preview')
    parent = current_parent(reads, {'parent_number': request['object_key']})
    supplied_number = parent_inputs(request).get('learningItemNumber')
    if supplied_number is not None and supplied_number != parent['learningItemNumber']:
        raise ValueError('LPT-AUDIENCE: conflicting parent number')
    if request.get('object_id') is not None and shared.numeric_id(request['object_id']) != shared.numeric_id(parent['learningItemId']):
        raise ValueError('LPT-AUDIENCE: parent identity changed')
    observed = shared.readback(request, fresh, reads, parent)
    existing = {tuple(row) for row in observed['actual']}
    rows = [{'RestAction': 'POST',
             'learningItemId': str(shared.numeric_id(parent['learningItemId'])),
             'learningItemType': 'ORA_SPECIALIZATION',
             'sourceType': row['sourceType'],
             'sourceTypeId': str(shared.numeric_id(row['sourceTypeId']))}
            for row in fresh['rows'] if (row['sourceType'], row['sourceTypeId']) not in existing]
    result = {'environment': request['environment'], 'host': request['host'], 'binding': binding(request),
              'parent_receipt_fingerprint': None, 'parent_number': parent['learningItemNumber'],
              'parent_identity_fingerprint': fingerprint({k: parent[k] for k in
                  ('learningItemNumber', 'learningItemId', 'learningItemType', 'learningItemVisibility')}),
              'business_object': 'learningItemAudiences', 'rows': rows,
              'access_assessment': deepcopy(fresh.get('access_assessment', {})),
              'warnings': deepcopy(fresh.get('access_assessment', {}).get('warnings', [])),
              'route': 'core.data-loader', 'schema_fingerprint': loader_schema_fingerprint(schema), 'metadata_fingerprint': fresh['metadata_fingerprint'],
              'references_fingerprint': fingerprint(fresh['rows']),
              'checked_at': fresh['checked_at'], 'expires_at': fresh['expires_at'],
              'approval': 'Core Data Loader captured-artifact approval required', 'execution_enabled': False, 'automatic_retry': False}
    result['fingerprint'] = fingerprint(result)
    return result


def execute(request, prepared, envelope, reads, project, *, approved_fingerprint, run=None, now=None):
    """Reject retired out-of-band writes, including previously approved plans."""
    raise ValueError('LPT-AUDIENCE: Data Loader required; direct REST audience execution is disabled')


def readback(request, fact, reads, parent):
    if (parent.get('learningItemType') != 'ORA_SPECIALIZATION'
            or request.get('object_key') != parent.get('learningItemNumber')):
        raise ValueError('LPT-AUDIENCE: expected a Learning Path')
    return shared.readback(request, fact, reads, parent)


def normalize_path_row(request, row):
    """Business Path columns; lists in both columns pair by comma position."""
    code = visibility(row.get('Visibility', parent_inputs(request).get('learningItemVisibility', '')))
    result = deepcopy(request)
    result.setdefault('inputs', {}).setdefault('learning_path', {})['learningItemVisibility'] = code
    result.pop('user_group_pairs', None)
    result.pop('person_reference_pairs', None)
    if code != 'PRIVATE':
        if result.get('audience_intent'):
            raise ValueError('LPT-AUDIENCE: retained audience selections conflict with Open visibility')
        result['user_group_columns_ignored'] = bool(row.get('User Group Name') or row.get('User Group Number'))
        result['person_columns_ignored'] = any(row.get(k) for k in ('Person Name','Person Number','Person Email'))
        return result
    category = row.get('Audience Type') or ''
    if not isinstance(category,str): raise ValueError('Audience Type must be User Group or Person')
    person_values = {kind:row.get(column) for kind,column in [('name','Person Name'),('number','Person Number'),('email','Person Email')] if row.get(column) not in (None,'')}
    if not category.strip():
        if person_values: raise ValueError('Select Audience Type Person for person columns')
        category='User Group'  # Backward-compatible group-only workbook.
    category={'user group':'User Group','person':'Person'}.get(category.strip().casefold())
    if category is None: raise ValueError('Audience Type must be User Group or Person')
    if category=='Person':
        if not person_values: raise ValueError('Person audience requires a name, number or email')
        if any(not isinstance(v,str) or not v.strip() for v in person_values.values()):
            raise ValueError('Person name/number/email must be nonempty text')
        person_values={k:v.strip() for k,v in person_values.items()}
        kind=next(k for k in ('number','email','name') if k in person_values)
        normalized=normalize(result,person_values[kind],audience_type='Person',reference_kind=kind)
        if result.get('audience_intent') and result['audience_intent']!=normalized['audience_intent']:
            raise ValueError('Path columns conflict with retained Person selections')
        if len(person_values)>1: normalized['person_reference_pairs']=person_values
        normalized['user_group_columns_ignored']=bool(row.get('User Group Name') or row.get('User Group Number'))
        return normalized
    result['person_columns_ignored']=bool(person_values)
    def values(column):
        value = row.get(column)
        if value is None or value == '': return []
        if not isinstance(value, str): raise ValueError('User Group names/numbers must be text')
        parts = [s.strip() for s in value.split(',')]
        if any(not s for s in parts): raise ValueError('Empty User Group entries are not allowed')
        return parts
    names, numbers = values('User Group Name'), values('User Group Number')
    if names and numbers and len(names) != len(numbers):
        raise ValueError('Paired User Group Name/Number lists must have the same length')
    if not names and not numbers: return result
    selected = numbers or names
    normalized = normalize(result, [{'type':'User Group','reference':{'kind':'number' if numbers else 'name','value':value}} for value in selected])
    if result.get('audience_intent') and result['audience_intent'] != normalized['audience_intent']:
        raise ValueError('Path columns conflict with retained User Group selections')
    if names and numbers:
        normalized['user_group_pairs'] = [{'name':n,'number':v} for n,v in zip(names,numbers)]
    return normalized
