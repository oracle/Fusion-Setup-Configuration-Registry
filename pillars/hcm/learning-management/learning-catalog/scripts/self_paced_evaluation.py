"""Evaluation feedback on a new Self-Paced Learning item; Core owns transport and all writes.

A code-only feedback API cannot pin a questionnaire version. Qualification
therefore requires one active WFL questionnaire for the selected exact code.
"""
from copy import deepcopy

from catalog_access import validate_envelope
from community_create_resolver import attributes, resource, resolve_lookup, VERSION
import self_paced_assessment as questionnaires
import self_paced_create_linkage as linkage

ROOT = 'learningSelfPacedItems'
SOURCE = 'self_paced_evaluation.collect'
PROVIDER = 'learning-catalog.manage-self-paced-learning'
FIELDS = ('feedbackType', 'questionnaireCode', 'requireFeedback', 'feedbackCondition')


def intent(request):
    if (request.get('operation') != 'create' or request.get('execution_route', 'data_loader') != 'data_loader'
            or request.get('task') != 'manage-self-paced-learning'):
        raise ValueError('Evaluation supports new Self-Paced Learning through Data Loader only.')
    return validate_intent(request.get('inputs', {}).get('evaluation'))


def validate_intent(value):
    if (not isinstance(value, dict) or set(value) != {'questionnaire_selection', 'requireFeedback', 'condition'}
            or value['requireFeedback'] not in ('Y', 'N')):
        raise ValueError('Choose the evaluation questionnaire, required Yes/No and availability condition.')
    selection = value['questionnaire_selection']
    if (not isinstance(selection, dict) or not selection
            or set(selection) - {'questionnaire_name', 'questionnaire_number', 'questionnaire_version'}
            or not (selection.get('questionnaire_name') or selection.get('questionnaire_number'))):
        raise ValueError('Choose an exact evaluation questionnaire name or code.')
    if any(not isinstance(v, str) or not v.strip() or any(c in v for c in '|\r\n\x00')
           for v in [*selection.values(), value['condition']]):
        raise ValueError('Evaluation references and availability must be nonblank safe text.')
    return deepcopy(value)


def resolve(rows, selection):
    # Caller must fetch all active versions of the code, not filter by version.
    resolved = questionnaires.resolve(rows, selection, purpose='Evaluation')
    versions = [r for r in rows if r.get('SubscriberCode') == 'WFL' and r.get('Status') == 'A'
                and str(r.get('QuestionnaireCode')) == resolved['questionnaireCode']]
    if len(versions) != 1:
        raise ValueError('Evaluation code has multiple active versions; the feedback API cannot pin a version.')
    return resolved


def _lookup(node, reads, field, value):
    from self_paced_content_contract import lookup_route
    path, query = lookup_route(node, reads.host, field)
    rows = reads.pages(path, query)
    selected = [r for r in rows if r.get('LookupCode') == value or
                isinstance(r.get('Meaning'), str) and r['Meaning'].strip().casefold() == value.strip().casefold()]
    if len(selected) != 1:
        raise ValueError('Resolve one exact enabled evaluation ' + field + ' choice.')
    code = selected[0].get('LookupCode')
    typ = query['finder'].split('=', 1)[1]
    definitions = reads.pages(f'/fscmRestApi/resources/{VERSION}/commonLookups/{typ}/child/lookupCodes')
    return resolve_lookup(definitions, expected=code)


def settings(reads, *, root_name=ROOT):
    """Read current availability choices before a complete creation proposal."""
    from self_paced_content_contract import lookup_route
    node = resource(reads.get(f'/hcmRestApi/resources/{VERSION}/{root_name}/describe'), root_name).get('children', {}).get('learnerFeedback', {})
    path, query = lookup_route(node, reads.host, 'feedbackCondition')
    advertised = reads.pages(path, query)
    typ = query['finder'].split('=', 1)[1]
    definitions = reads.pages(f'/fscmRestApi/resources/{VERSION}/commonLookups/{typ}/child/lookupCodes')
    choices = []
    seen = set()
    for item in advertised:
        code, name = item.get('LookupCode'), item.get('Meaning')
        if not isinstance(code, str) or not code or not isinstance(name, str) or not name or code in seen:
            raise ValueError('Evaluation availability choices are incomplete or duplicated.')
        seen.add(code)
        rows = [r for r in definitions if r.get('LookupCode') == code]
        if len(rows) != 1:
            raise ValueError('Evaluation availability could not be uniquely verified.')
        # Disabled/expired options are unavailable; malformed metadata still blocks.
        flag = rows[0].get('EnabledFlag')
        if flag not in ('Y', 'N', True, False):
            raise ValueError('Evaluation availability enabled state is unverified.')
        if flag in ('N', False):
            continue
        from datetime import date
        today = date.today()
        active = True
        for key, lower in (('StartDateActive', True), ('EndDateActive', False)):
            if rows[0].get(key):
                boundary = date.fromisoformat(rows[0][key][:10])
                active = active and not (today < boundary if lower else today > boundary)
        if not active:
            continue
        resolve_lookup(rows, expected=code)
        choices.append({'code': code, 'name': name})
    if not choices:
        raise ValueError('No currently enabled evaluation availability choices were verified.')
    return {'conditions': choices, 'required': ['Yes', 'No']}


def collect(request, envelope, schema, describe, reads, *, owner=None):
    root_name, source, provider, parse_intent, parent_key = owner or (ROOT, SOURCE, PROVIDER, intent, None)
    fact = {**{k: deepcopy(envelope[k]) for k in ('binding', 'checked_at', 'expires_at')},
            'source': source, 'provider': provider, 'status': 'unverified'}
    try:
        selected = parse_intent(request)
        if not validate_envelope(request, envelope):
            raise ValueError('Fresh request-bound evaluation evidence required.')
        root = resource(describe, root_name)
        node = root.get('children', {}).get('learnerFeedback', {})
        for entry in (root, node):
            if not any(a.get('name') == 'create' and a.get('method') == 'POST'
                       for a in entry.get('collection', {}).get('actions', [])):
                raise ValueError('Parent and learnerFeedback must advertise Create.')
        component = schema.components.get('learnerFeedback', {})
        if (schema.discriminator != root_name or schema.schema_source != 'UCM_TEMPLATE'
                or component.get('BusObjFileDiscriminator') != 'learnerFeedback'
                or component.get('ParentBusObjFileDiscriminator') != root_name
                or component.get('SupportedActionsCode') not in ('MERGE', 'MERGE_DELETE')):
            raise ValueError('Evaluation needs exact current learnerFeedback registration beneath the parent.')
        columns = schema.sections_by_discriminator['learnerFeedback'].attribute_names
        registered = schema.attributes['learnerFeedback']
        names = [a.get('AttributeName') for a in registered]
        key = parent_key or (linkage.KEY if linkage.selected(request) else 'learningItemNumber')
        if any(columns.count(k) != 1 or names.count(k) != 1 for k in (*FIELDS, key, 'RestAction')):
            raise ValueError('Evaluation template and registration columns disagree.')
        attrs = attributes(node)
        for field in FIELDS:
            attr = attrs.get(field, {})
            if (attr.get('type') != 'string' or attr.get('creatable', attr.get('updatable')) is not True
                    or attr.get('allowChanges') not in ('always', 'inCreate')):
                raise ValueError('Evaluation field is not confirmed create-writable: ' + field)
        selection = {k: v for k, v in selected['questionnaire_selection'].items() if k != 'questionnaire_version'}
        resolved = resolve(reads.pages(questionnaires.PATH, questionnaires.query(selection, purpose='Evaluation')),
                           selected['questionnaire_selection'])
        values = {'feedbackType': _lookup(node, reads, 'feedbackType', 'Evaluation'),
                  'feedbackCondition': _lookup(node, reads, 'feedbackCondition', selected['condition']),
                  'questionnaireCode': resolved['questionnaireCode'], 'requireFeedback': selected['requireFeedback']}
        from self_paced_fields import metadata
        for field, value in values.items():
            attr = deepcopy(attrs[field])
            registered_attr = next(a for a in registered if a.get('AttributeName') == field)
            if registered_attr.get('DataLength') is not None:
                attr['loaderLength'] = registered_attr['DataLength']
            metadata(field, value, attr, 'POST')
        fact.update(status='satisfied', intent=selected, questionnaire=resolved, values=values,
                    checks=['create_actions', 'registered_parent', 'exact_columns', 'writable_fields',
                            'enabled_type_condition', 'unique_active_evaluation_code'])
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        fact.update(status='unverified', reason=str(exc))
    return fact


def assess(request, fact, now=None, *, owner=None):
    _, source, provider, parse_intent, _ = owner or (ROOT, SOURCE, PROVIDER, intent, None)
    try:
        selected = parse_intent(request)
        if (not validate_envelope(request, fact, now) or fact.get('source') != source
                or fact.get('provider') != provider or fact.get('status') != 'satisfied'
                or fact.get('intent') != selected or set(fact.get('checks', [])) != {
                    'create_actions', 'registered_parent', 'exact_columns', 'writable_fields',
                    'enabled_type_condition', 'unique_active_evaluation_code'}):
            raise ValueError('Fresh exact evaluation qualification is required.')
        q = fact['questionnaire']
        resolved = resolve([{'Name': q['name'], 'QuestionnaireId': q['questionnaireId'],
            'QuestionnaireCode': q['questionnaireCode'], 'QstnrVersionNumber': q['questionnaireVersion'],
            'SubscriberCode': q['subscriber'], 'Status': q['status']}], selected['questionnaire_selection'])
        values = fact['values']
        if (set(values) != set(FIELDS) or values['questionnaireCode'] != resolved['questionnaireCode']
                or values['requireFeedback'] != selected['requireFeedback']
                or any(not isinstance(v, str) or not v.strip() for v in values.values())):
            raise ValueError('Evaluation values differ from qualified intent.')
        return {'status': 'satisfied', 'values': deepcopy(values)}
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        return {'status': 'unverified', 'reason': str(exc)}


def row(request, fact, now=None):
    decision = assess(request, fact, now)
    if decision['status'] != 'satisfied':
        raise ValueError(decision['reason'])
    key = ({linkage.KEY: request['inputs'][linkage.KEY]} if linkage.selected(request)
           else {'learningItemNumber': request['inputs']['learningItemNumber']})
    return {**key, **decision['values'], 'RestAction': 'POST'}


def collect_readback(reads, observed):
    from self_paced_state import resolve as item, returned, pages
    parent = observed['parent']
    current = item(reads, parent['learningItemNumber'], parent['learningItemId'])
    return {'complete': True, 'pages': pages(reads, returned(reads, current, 'child', 'learnerFeedback'))}


def verify(request, fact, observation, now=None, *, owner=None):
    from self_paced_state import page_items
    decision = assess(request, fact, now, owner=owner)
    try:
        if decision['status'] != 'satisfied' or not observation or observation.get('complete') is not True:
            raise ValueError('Complete evaluation readback required.')
        rows = page_items(observation['pages'])
        if len(rows) != 1 or not rows[0].get('feedbackId'):
            raise ValueError('Expected one persisted evaluation configuration.')
        if any(str(rows[0].get(k)) != v for k, v in decision['values'].items()):
            raise ValueError('Persisted evaluation differs from approved configuration.')
        return {'status': 'verified'}
    except (ValueError, KeyError, TypeError):
        return {'status': 'mismatch'}
