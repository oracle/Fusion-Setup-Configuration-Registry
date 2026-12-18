"""Source-backed instructor-user validation via Core; never creates meetings.

Request builder: instructor-details-page.js, revision 46bce36d0d922a9b02266763afcadd27c0489e61,
lines 260-267. Success handling: validateVirtualAccountChain.js, revision
e62fd0ba8f307a22ad3f1bdda95af9a3d0727851, lines 40-57 (Main-HCM-Learning).
Indexed source is not proof of target deployment; target failures remain blockers.
"""
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from catalog_access import binding, fingerprint, validate_envelope
from community_create_resolver import REPO, resource
from event_resources import BASE

SOURCE = 'event_provider_validation.collect'


def evaluate(response):
    result = response.get('result') if isinstance(response, dict) else None
    if not isinstance(result, dict) or result.get('errors') is not None:
        raise ValueError('EVT-PROVIDER-VALIDATION: provider rejected validation or returned an inconclusive result')
    for name in ('meetingTemplates', 'trainingTemplates'):
        if result.get(name) is not None and not isinstance(result[name], list):
            raise ValueError('EVT-PROVIDER-VALIDATION: malformed template response')


def validate(account, *, request, envelope, reads):
    from event_provider_contract import resolve_account
    if (not validate_envelope(request, envelope)
            or any(request[k] != getattr(reads, k) for k in ('environment', 'host', 'runbook_ref'))
            or request.get('task') != 'manage-events' or request.get('operation') != 'activate'):
        raise ValueError('EVT-PROVIDER-VALIDATION: current activation request and target binding required')
    key = fingerprint((binding(request), account))
    cache = getattr(reads, '_event_provider_validations', None)
    if cache is None:
        cache = reads._event_provider_validations = {}
    if key in cache:
        if cache[key] is not None and validate_envelope(request, cache[key]):
            return deepcopy(cache[key])
        raise ValueError('EVT-PROVIDER-VALIDATION: prior attempt requires reconciliation; no automatic replay')
    current = resolve_account(reads, account['instructorNumber'],
                              account['instructorProviderAccountNumber'], account['providerType'])
    if current != account:
        raise ValueError('EVT-PROVIDER-VALIDATION: selected account changed')
    root = resource(reads.get(BASE + 'learningInstructors/describe'), 'learningInstructors')
    actions = root.get('children', {}).get('learningVirtualClassrooms', {}).get('collection', {}).get('actions', [])
    actions = [a for a in actions if a.get('name') == 'validateProviderUser' and a.get('method') == 'POST']
    if len(actions) != 1 or not any(p.get('name') == 'payload' and p.get('type') == 'object'
                                    for p in actions[0].get('parameters', [])):
        raise ValueError('EVT-PROVIDER-VALIDATION: target action metadata differs from the reviewed contract')
    rows = reads.pages(BASE + 'learningInstructors', {
        'finder': 'findByInstructorNumber;instructorNumber=' + account['instructorNumber'],
        'expand': 'learningVirtualClassrooms', 'onlyData': 'false'})
    if len(rows) != 1 or rows[0].get('instructorNumber') != account['instructorNumber']:
        raise ValueError('EVT-PROVIDER-VALIDATION: instructor changed')
    directory = rows[0].get('learningVirtualClassrooms', {})
    if directory.get('hasMore') is not False:
        raise ValueError('EVT-PROVIDER-VALIDATION: incomplete current account directory')
    matches = [a for a in directory.get('items', []) if
               str(a.get('instructorProviderAccountId')) == account['providerInstructorAccountId']]
    if len(matches) != 1:
        raise ValueError('EVT-PROVIDER-VALIDATION: exact stored association required')
    row = matches[0]
    username, number = row.get('instructorProviderUserName'), row.get('providerAccountNumber')
    if (not isinstance(username, str) or not username.strip() or not isinstance(number, str) or not number
            or row.get('providerType') != account['providerType']
            or row.get('providerAccountStatus') != 'ORA_ACTIVE'
            or row.get('instructorProviderAccountStatus') != 'ORA_ACTIVE'):
        raise ValueError('EVT-PROVIDER-VALIDATION: missing stored provider username/number or inactive account; do not infer a username')
    payload = {'payload': {'instructorNumber': account['instructorNumber'],
                           'providerAccountNumber': number, 'instructorProviderUserName': username}}
    path = BASE + 'learningInstructors/' + account['instructorNumber'] + '/child/learningVirtualClassrooms/action/validateProviderUser'
    with tempfile.TemporaryDirectory(prefix='event-provider-validation-') as directory:
        body, response = Path(directory)/'request.json', Path(directory)/'response.json'
        body.write_text(json.dumps(payload), encoding='utf-8')
        command = [sys.executable, str(REPO / reads.rest_client), path, '--method', 'POST',
                   '--body-file', str(body), '--header', 'Content-Type=application/vnd.oracle.adf.action+json',
                   '--header', 'REST-Framework-Version=9', '--properties', str(reads.properties),
                   '--token-cache', str(reads.token_cache), '--no-open-browser', '--callback-timeout', '1',
                   '--timeout', '25', '--raw', '--output', str(response)]
        cache[key] = None  # Reserve before calling; never replay a failed/uncertain action.
        try:
            result = subprocess.run(command, cwd=REPO, capture_output=True, timeout=45, check=False)
            if result.returncode or not response.is_file():
                raise ValueError('EVT-PROVIDER-VALIDATION: Core validation action failed; reconcile before another attempt')
            evaluate(json.loads(response.read_text(encoding='utf-8')))
        except (subprocess.TimeoutExpired, OSError, UnicodeError, json.JSONDecodeError) as error:
            raise ValueError('EVT-PROVIDER-VALIDATION: action timed out or returned unreadable content; no replay') from error
    fact = {**{k: deepcopy(envelope[k]) for k in ('binding', 'checked_at', 'expires_at')},
            'source': SOURCE, 'account': deepcopy(account), 'status': 'satisfied',
            'contract': 'learning-instructor-public-number-validation-v1', 'automaticRetry': False}
    cache[key] = fact
    return deepcopy(fact)
