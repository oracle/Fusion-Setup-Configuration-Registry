"""Pure VILT identity, value and explicit-choice contracts; no external calls."""
import copy
import re
import sys
import time
from pathlib import Path
import foundation_assessment as foundation
import instructor_update_intake as intake

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'manage-instructors/scripts'))
import instructor_validation as identity

API = '/hcmRestApi/resources/11.13.18.05/'
RESOURCE = 'learningInstructors'
CHILD = 'learningVirtualClassrooms'
PROVIDERS = API + 'learningProviders'
ACCOUNT_FIELDS = ('providerAccountId', 'providerAccountNumber', 'providerAccountName', 'providerType', 'status', 'statusMeaning')
ASSOCIATION_FIELDS = ('instructorProviderAccountId', 'instructorProviderAccountNumber',
    'providerAccountId', 'providerAccountName', 'providerAccountNumber', 'providerType',
    'instructorProviderUserName', 'instructorProviderAccountStatus', 'instructorProviderAccountStatusMeaning', 'instructorId',
    'instructorResourceId', 'instructorPersonId', 'instructorNumber')
WRITABLE = ('providerAccountNumber', 'instructorProviderUserName', 'instructorProviderAccountStatus', 'instructorNumber')
DERIVED_REFERENCES = {'instructorId': ('instructorNumber',),
                      'providerAccountId': ('providerAccountNumber', 'providerType')}
NATIVE_PROVIDER_INPUTS = ('providerAccountId', 'instructorProviderUserName', 'instructorProviderAccountStatus')
require = intake.require
fingerprint = foundation.fingerprint


def identifier(value):
    require(isinstance(value, str) and re.fullmatch(r'[1-9][0-9]*', value), 'Use an exact digit-string identifier')
    return value


def business_number(value):
    require(isinstance(value, str) and bool(re.fullmatch(r'[A-Za-z0-9_-]+', value)),
            'Use the exact returned public business number')
    return value


def clean_text(value, maximum):
    require(isinstance(value, str) and value.strip() and len(value.strip()) <= maximum
            and not any(ord(c) < 32 or c == '|' for c in value), 'Invalid VILT account value')
    return value.strip()


def choice_page(kind, items, context, *, provider=None):
    """Complete target/principal-bound choices; labels never imply selection."""
    prefix = 'P' if kind == 'providers' else 'A'
    body = {'kind': kind, 'context': copy.deepcopy(context), 'provider': provider,
            'observedAt': time.time(), 'items': copy.deepcopy(items)}
    body['version'] = fingerprint(body)
    body['candidates'] = [{'label': prefix + str(i + 1), **item} for i, item in enumerate(items)]
    return body


def select_choice(proof, kind, context, *, provider=None, clock=time.time):
    require(isinstance(proof, dict) and set(proof) == {'page', 'version', 'label'}, 'Select a displayed VILT choice')
    page = proof['page']
    require(isinstance(page, dict) and set(page) == {'kind', 'context', 'provider', 'observedAt', 'items', 'version', 'candidates'},
            'Invalid VILT choice page')
    body = {key: page[key] for key in ('kind', 'context', 'provider', 'observedAt', 'items')}
    require(page['version'] == proof['version'] == fingerprint(body) and page['kind'] == kind
            and page['context'] == context and page['provider'] == provider,
            'VILT choices changed or belong to another target, principal or provider')
    require(type(page['observedAt']) in (int, float) and 0 <= clock() - page['observedAt'] <= 3600,
            'VILT choice page expired; refresh while retaining the requested account')
    prefix = 'P' if kind == 'providers' else 'A'
    candidates = [{'label': prefix + str(i + 1), **item} for i, item in enumerate(page['items'])]
    require(page['candidates'] == candidates, 'Displayed VILT choices changed')
    matches = [item for item in candidates if item['label'] == proof['label']]
    require(len(matches) == 1, 'Select one displayed VILT choice, even when only one is available')
    return {key: value for key, value in matches[0].items() if key != 'label'}


def normalize(request):
    required = {'operation', 'target', 'providerSelection', 'accountSelection',
                'instructorProviderUserName', 'instructorProviderAccountStatus'}
    require(isinstance(request, dict) and required <= set(request)
            and not set(request) - (required | {'associationId'}), 'Invalid instructor VILT request')
    require(request['operation'] in {'add', 'update'}, 'VILT supports explicit add or update; no delete/clear/upsert')
    target = intake.normalize({'operation': 'update', 'target': request['target'], 'changes': {}})['target']
    result = copy.deepcopy(request)
    result.update(target=target, instructorProviderUserName=clean_text(request['instructorProviderUserName'], 100),
                  instructorProviderAccountStatus=clean_text(request['instructorProviderAccountStatus'], 32))
    require(bool(re.fullmatch(r'[A-Z][A-Z0-9_]*', result['instructorProviderAccountStatus'])),
            'Retain the explicitly supplied source-verified association status code; never guess a default')
    if request['operation'] == 'update':
        result['associationId'] = identifier(request.get('associationId'))
    else:
        require('associationId' not in request, 'New associations use generated identifiers')
    return result
