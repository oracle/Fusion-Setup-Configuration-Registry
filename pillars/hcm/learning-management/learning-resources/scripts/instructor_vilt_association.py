"""Pure association values and verified-root handoff; never creates or approves."""
import copy
from instructor_vilt_contract import (identity, require, identifier, business_number, clean_text, normalize, select_choice)

def expected_values(request, parent, associations, provider, account, *, contract='public_numbers'):
    require(contract in {'public_numbers', 'loader_derived', 'selected_provider_parent_context'},
            'Unverified VILT source contract')
    request = normalize(request)
    require(provider['categoryType'] == 'ORA_VILT' and provider['providerStatus'] == 'ORA_ENABLED', 'Select an enabled VILT provider')
    require(account['providerType'] == provider['providerType'] and account.get('status') == 'ORA_ACTIVE',
            'Select an Active account configured under the selected provider')
    identifier(str(account['providerAccountId']))
    identifier(str(parent['instructorId']))
    number = business_number(parent.get('instructorNumber'))
    account_number = business_number(account.get('providerAccountNumber'))
    matches = [row for row in associations if str(row.get('providerAccountId')) == str(account['providerAccountId'])
               or row.get('providerAccountNumber') == account_number]
    if request['operation'] == 'add':
        require(not matches, 'Instructor already has this provider account; select its existing association for update')
        selected = None
    else:
        exact = [row for row in associations if str(row.get('instructorProviderAccountId')) == request['associationId']]
        require(len(exact) == 1, 'Selected instructor association is missing or ambiguous')
        selected = exact[0]
        require(selected.get('instructorNumber') == number, 'Association belongs to another instructor')
        require(all(str(row.get('instructorProviderAccountId')) == request['associationId'] for row in matches),
                'Another instructor association already uses the selected account')
    values = {'RestAction': 'POST' if selected is None else 'PATCH',
              'instructorNumber': number, 'providerAccountNumber': account_number,
              'instructorProviderUserName': request['instructorProviderUserName'],
              'instructorProviderAccountStatus': request['instructorProviderAccountStatus']}
    if contract == 'loader_derived':
        values['providerType'] = clean_text(provider['providerType'], 32)
    elif contract == 'selected_provider_parent_context':
        del values['providerAccountNumber']
        values['providerAccountId'] = identifier(str(account['providerAccountId']))
    if selected is not None:
        values['instructorProviderAccountNumber'] = business_number(selected.get('instructorProviderAccountNumber'))
    return values


def association_identity(parent, rows):
    """REST root IDs are resource IDs; child instructorId is a distinct entity key."""
    internal_ids = set()
    for row in rows:
        require(str(row.get('instructorResourceId')) == str(parent['instructorId'])
                and str(row.get('instructorPersonId')) == str(parent['personId'])
                and row.get('instructorNumber') == parent['instructorNumber'],
                'VILT association resource/person linkage differs from the selected instructor')
        internal_ids.add(identifier(str(row.get('instructorId'))))
    require(len(internal_ids) <= 1, 'VILT associations disagree on the internal instructor identity')
    return next(iter(internal_ids)) if internal_ids else None


def creation_handoff(intent, person_id, items, *, complete, expected_supplier_id, context):
    """Bind retained VILT intent to a verified root; never create or approve it.

    A failed/uncertain child load must resume from this same real instructor,
    rather than retrying the already successful root creation.
    """
    fields = {'providerSelection', 'accountSelection', 'instructorProviderUserName',
              'instructorProviderAccountStatus'}
    require(isinstance(intent, dict) and set(intent) == fields, 'Retain the explicit VILT choices and values only')
    result = identity.verify_readback(identifier(person_id), items, complete=complete,
                                      expected_supplier_id=expected_supplier_id)
    require(result.get('verified') is True, 'Instructor root readback remains incomplete; do not recreate or load VILT')
    parent = items[0]
    require(parent.get('instructorStatus') == 'ORA_ACTIVE', 'Verify an Active instructor before the VILT creation handoff')
    provider = select_choice(intent['providerSelection'], 'providers', context)
    account = select_choice(intent['accountSelection'], 'accounts', context, provider=provider['providerType'])
    request = normalize({'operation': 'add', 'target': {
        'number': business_number(parent['instructorNumber']),
        'id': identifier(str(parent['instructorId'])), 'personId': person_id}, **copy.deepcopy(intent)})
    # Reuse selection/value checks; current associations and foundations are
    # refreshed by prepare_session before its own Core preview.
    expected_values(request, parent, [], provider, account, contract='selected_provider_parent_context')
    return {'status': 'root_verified_for_vilt_handoff', 'request': request,
            'executionAuthorized': False, 'separateChildApprovalRequired': True,
            'rootCreationRetryAllowed': False}
