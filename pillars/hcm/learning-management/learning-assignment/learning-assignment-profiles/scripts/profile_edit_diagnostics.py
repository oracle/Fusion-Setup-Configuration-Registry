"""Read-only resource lookup comparison after a failed profile edit.

Uses the active lifecycle client's Core transport and independently returned
item/criteria links. Every batch part is constructed here as GET. Observations
cannot approve a load, select a replacement key, or change a registration.
"""
import json
import time
from urllib.error import HTTPError

from lifecycle_rules import BASE, CRITERIA, ROOT, common, link, require


def _part_observation(part, profile):
    """Do not confuse an HTTP-200 batch envelope with a resolved resource."""
    payload = part.get('payload')
    errors = bool(part.get('errors') or part.get('error') or part.get('o:errorDetails'))
    if isinstance(payload, dict):
        errors = errors or bool(payload.get('errors') or payload.get('error')
                                or payload.get('o:errorDetails'))
    status = part.get('status')
    errors = errors or (str(status).isdigit() and int(status) >= 400)
    result = {'id': part.get('id'), 'status': status,
              'operation': part.get('operation'), 'has_payload': isinstance(payload, dict),
              'has_errors': errors}
    if str(part.get('id')) == '0':
        result['identity_matches'] = (isinstance(payload, dict) and not errors
            and str(payload.get('assignmentProfileId')) == str(profile['assignmentProfileId'])
            and payload.get('assignmentProfileNumber') == profile['assignmentProfileNumber'])
    elif str(part.get('id')) == '1':
        result['collection_envelope'] = (isinstance(payload, dict) and not errors
                                          and isinstance(payload.get('items'), list))
    return result


def compare_lookup_contexts(client, number, *, identity):
    client._ready()
    client.access(identity)
    snapshot = client.snapshot(number)
    profile = snapshot['profile']
    paths = [link(profile, client.context, collection=ROOT),
             link(profile, client.context, child=CRITERIA)]
    require(str(profile.get('learningItemId')) == client.context['learning_item']
            and profile.get('assignmentProfileNumber') == number,
            'PROFILE_IDENTITY_MISMATCH', 'catalog_mismatch')
    require(client.effective_date is not None, 'PROFILE_EFFECTIVE_DATE_REQUIRED')
    deadline = time.monotonic() + 120
    observations = []
    tests = [('item_default', 'GET', paths[0], {}, None, '9'),
             ('criteria_default', 'GET', paths[1], {}, None, '9')]
    parts = [{'id': str(i), 'path': path[len(BASE):], 'operation': 'get'}
             for i, path in enumerate(paths)]
    latest = BASE.rsplit('/', 1)[0] + '/latest'
    tests += [('batch_default', 'POST', BASE, {}, {'parts': parts}, '9'),
              ('batch_dated', 'POST', BASE,
               {'effectiveDate': client.effective_date}, {'parts': parts}, '9'),
              ('batch_latest', 'POST', latest, {}, {'parts': parts}, '9'),
              ('batch_framework_default', 'POST', BASE, {}, {'parts': parts}, None),
              ('batch_latest_framework_default', 'POST', latest, {}, {'parts': parts}, None)]
    for name, method, path, query, payload, framework in tests:
        remaining = deadline - time.monotonic()
        require(remaining > 0, 'LOOKUP_DIAGNOSTIC_TIMEOUT', 'process_timeout')
        url = client.core.build_url(client.core.request_context(client.props), path, query)
        headers = {'Accept': 'application/json'}
        if framework is not None:
            headers['REST-Framework-Version'] = framework
        if method == 'POST':
            headers.update({'Accept': 'application/vnd.oracle.adf.batch+json',
                            'Content-Type': 'application/vnd.oracle.adf.batch+json'})
        observation = {'check': name, 'method': method, 'path': path,
                       'effective_date': query.get('effectiveDate'),
                       'framework_version': framework}
        try:
            raw, _, status = client.core.request_bytes(client.props, url,
                method=method, access_token=client._token, headers=headers,
                json_body=payload, timeout=min(client.timeout, max(1, int(remaining))))
            data = json.loads(raw)
            observation.update(http_status=status, response_sha256=common.digest(data))
            if method == 'GET' and path == paths[0]:
                observation['identity_matches'] = (
                    str(data.get('assignmentProfileId')) == str(profile['assignmentProfileId'])
                    and data.get('assignmentProfileNumber') == number)
            elif method == 'GET':
                observation['collection_envelope'] = isinstance(data.get('items'), list)
            else:
                returned = data.get('parts', [])
                observation['part_count'] = len(returned) if isinstance(returned, list) else None
                observation['parts'] = [_part_observation(p, profile)
                    for p in returned if isinstance(p, dict)] if isinstance(returned, list) else []
                observation['part_ids_match'] = (
                    len(observation['parts']) == 2
                    and sorted(str(p['id']) for p in observation['parts']) == ['0', '1'])
        except Exception as error:
            status = error.code if isinstance(error, HTTPError) else getattr(error, 'status_code', None)
            observation.update(http_status=status if isinstance(status, int) else None,
                failure_class='auth/authz' if status in (401, 403) else
                    'fusion_api' if isinstance(status, int) else 'transport/environment',
                error_type=type(error).__name__)
            # No raw error body, auth text, token or response rows leave this reader.
        observations.append(observation)
        if observation.get('failure_class') == 'auth/authz':
            break
    return {'read_only': True, 'profile_number': number,
            'environment': client.context['environment'], 'origin': client.context['origin'],
            'effective_date': client.effective_date, 'observations': observations,
            'dated_baseline_verified': True, 'mutation_authorized': False}
