"""Source/HAR-grounded single-part instructor VILT batches, never HAR replay."""
import re
from urllib.parse import urlsplit
from instructor_vilt_contract import API, require, identifier, business_number, clean_text

PATH = API
MEDIA_TYPE = 'application/vnd.oracle.adf.batch+json'
TEMPLATE_FIELDS = ('templateId', 'providerTemplateType')


def template_payload(chosen):
    require(isinstance(chosen, dict) and chosen.get('providerTemplateType') == 'ORA_MEETING', 'Only meeting templates are supported')
    return {'templateId': clean_text(chosen.get('templateId'), 240), 'providerTemplateType': 'ORA_MEETING'}


def existing(instructor_number, association_number, chosen):
    path = ('/learningInstructors/' + business_number(instructor_number)
            + '/child/learningVirtualClassrooms/' + business_number(association_number) + '/child/providerTemplates')
    return {'parts': [{'id': 'updateVirtualAccountTemplates', 'operation': 'create',
                       'path': path, 'payload': template_payload(chosen)}]}


def create(instructor_number, account_id, username, status, chosen):
    require(status == 'ORA_ACTIVE', 'Combined template creation requires an Active VILT account')
    return {'parts': [{'id': 'createVirtualAccounts', 'operation': 'create',
        'path': '/learningInstructors/' + business_number(instructor_number) + '/child/learningVirtualClassrooms',
        'payload': {'providerTemplates': {'items': [template_payload(chosen)]},
                    'instructorProviderAccountStatus': status,
                    'instructorProviderUserName': clean_text(username, 100),
                    'providerAccountId': identifier(account_id)}}]}


def validate(path, body):
    require(path == PATH and isinstance(body, dict) and set(body) == {'parts'}
            and isinstance(body['parts'], list) and len(body['parts']) == 1,
            'Use one exact instructor VILT batch part at the stable HCM service root')
    part = body['parts'][0]
    require(isinstance(part, dict) and set(part) == {'id', 'operation', 'path', 'payload'}
            and part['operation'] == 'create' and isinstance(part['path'], str)
            and isinstance(part['payload'], dict), 'Invalid VILT batch operation')
    payload = part['payload']
    if part['id'] == 'createVirtualAccounts':
        match = re.fullmatch(r'/learningInstructors/([A-Za-z0-9_-]+)/child/learningVirtualClassrooms', part['path'])
        require(match and set(payload) == {'providerTemplates', 'providerAccountId', 'instructorProviderUserName',
                                         'instructorProviderAccountStatus'}, 'Invalid combined account/template payload')
        nested = payload['providerTemplates']
        require(isinstance(nested, dict) and set(nested) == {'items'} and isinstance(nested['items'], list)
                and len(nested['items']) == 1, 'Use exactly one nested meeting template')
        chosen = nested['items'][0]
        require(isinstance(chosen, dict) and set(chosen) == {'templateId', 'providerTemplateType'}, 'Invalid nested template fields')
        expected = create(match[1], payload['providerAccountId'], payload['instructorProviderUserName'],
                          payload['instructorProviderAccountStatus'], chosen)
    else:
        match = re.fullmatch(r'/learningInstructors/([A-Za-z0-9_-]+)/child/learningVirtualClassrooms/'
                             r'([A-Za-z0-9_-]+)/child/providerTemplates', part['path'])
        require(part['id'] == 'updateVirtualAccountTemplates' and match
                and set(payload) == {'templateId', 'providerTemplateType'}, 'Invalid existing-account template part')
        expected = existing(match[1], match[2], payload)
    require(body == expected, 'VILT batch differs from its exact supported payload')
    return part


def response_ok(response, body, origin):
    """A top-level HTTP 200 is not success if a part is missing or rejected."""
    part = validate(PATH, body)
    require(isinstance(response, dict) and not response.get('error')
            and isinstance(response.get('parts'), list) and len(response['parts']) == 1,
            'VILT batch response is missing or ambiguous; reconcile without replay')
    actual = response['parts'][0]
    require(isinstance(actual, dict) and actual.get('id') == part['id']
            and actual.get('operation') == 'create' and not actual.get('error')
            and not actual.get('errors') and isinstance(actual.get('payload'), dict),
            'VILT batch part failed; reconcile without replay')
    payload = actual['payload']
    require(not any(payload.get(k) for k in ('error', 'errors', 'o:errorDetails', 'errorDetails')),
            'VILT batch returned validation errors')
    status = actual.get('status')
    require(status is None or (str(status).isdigit() and 200 <= int(status) < 300), 'VILT batch part was rejected')
    returned = actual.get('path')
    require(isinstance(returned, str), 'VILT batch part omitted its target')
    if returned.startswith('/'):
        require(returned == part['path'] or returned == PATH.rstrip('/') + part['path'], 'VILT batch response target differs')
    else:
        parsed, selected = urlsplit(returned), urlsplit(origin)
        require(parsed.scheme == selected.scheme == 'https' and parsed.hostname == selected.hostname
                and (parsed.port or 443) == (selected.port or 443) and not parsed.username and not parsed.password
                and not parsed.query and not parsed.fragment and parsed.path == PATH.rstrip('/') + part['path'],
                'VILT batch response target differs from selected service')
    if part['id'] == 'createVirtualAccounts':
        identifier(str(payload.get('instructorProviderAccountId')))
        business_number(payload.get('instructorProviderAccountNumber'))
        require(isinstance(payload.get('providerTemplates'), dict), 'Combined batch omitted its created template')
        items = payload['providerTemplates'].get('items', [])
        require(isinstance(items, list) and len(items) == 1, 'Combined batch omitted its created template')
        template, expected = items[0], part['payload']['providerTemplates']['items'][0]
    else:
        template, expected = payload, part['payload']
    require(isinstance(template, dict) and all(template.get(k) == v for k, v in expected.items())
            and template.get('providerTemplateStatus') == 'ORA_ACTIVE', 'Batch template result differs from selection')
    identifier(str(template.get('providerTemplateId')))
    business_number(template.get('providerTemplateNumber'))
    return payload
