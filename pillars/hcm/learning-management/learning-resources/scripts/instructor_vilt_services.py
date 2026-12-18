"""Bounded read-only discovery and metadata retrieval for instructor VILT."""
import json
import re
from urllib.parse import urlencode, urlsplit
from instructor_vilt_contract import (API, RESOURCE, CHILD, PROVIDERS, ACCOUNT_FIELDS,
    ASSOCIATION_FIELDS, DERIVED_REFERENCES, require, identifier, choice_page, select_choice)
import instructor_workflow as reads
import instructor_maintenance as instructors
import classroom_workflow as shared
import learning_resource_template as templates
import related_materials as materials
from instructor_vilt_association import creation_handoff, association_identity

class Services(instructors.Services):
    def __init__(self, state, directory):
        super().__init__(state, directory)
        self.context = {'target': state['target'], 'environment': state['environment'], 'principal': state['principal']}

    def creation_handoff(self, value):
        require(isinstance(value, dict) and set(value) == {'personId', 'expectedSupplierId', 'intent'},
                'Provide the retained person, expected supplier and explicit VILT intent')
        person_id = identifier(value['personId'])
        supplier_id = value['expectedSupplierId']
        require(supplier_id is None or identifier(supplier_id), 'Invalid expected supplier identity')
        rows = self.collection(API + RESOURCE, {'q': 'personId=' + person_id}, strict_paging=True)
        return creation_handoff(value['intent'], person_id, rows, complete=True,
                                 expected_supplier_id=supplier_id, context=self.context)

    def reference_keys(self, schema):
        """Retrieve advertised user-key details; this POST action is read-only."""
        require(schema.discriminator == RESOURCE, 'Wrong reference-metadata business object')
        root_id = identifier(str(schema.business_object_id))
        child_id = identifier(str(schema.components.get(CHILD, {}).get('BusinessObjectId')))
        require(schema.components[CHILD].get('ParentBusObjFileDiscriminator') == RESOURCE,
                'Reference-metadata child belongs to another parent')
        config = self.config()
        result = {}
        for name in DERIVED_REFERENCES:
            rows = [a for a in schema.attributes.get(CHILD, ()) if a.get('AttributeName') == name]
            require(len(rows) == 1 and str(rows[0].get('BusinessObjectId')) == child_id,
                    'Missing or conflicting reference attribute: ' + name)
            attr_id = identifier(str(rows[0].get('AttrMapId')))
            suffix = ('/dataLoaderBusinessObjects/' + root_id + '/child/childBusinessObjects/'
                      + child_id + '/child/attributes/' + attr_id)
            item = shared.transport.get_json(config['host'] + '/hcmRestApi/resources/latest' + suffix,
                                             config['auth'], stage='business-object-validation')
            require(item.get('AttributeName') == name and str(item.get('AttrMapId')) == attr_id
                    and str(item.get('BusinessObjectId')) == child_id, 'Reference attribute changed')
            links = item.get('links', []) + (item.get('@context') or {}).get('links', [])
            actions = {link.get('href') for link in links if isinstance(link, dict)
                       and link.get('rel') == 'action' and link.get('name') == 'getUserKeyDetails'}
            require(len(actions) == 1 and isinstance(next(iter(actions)), str),
                    'Missing or ambiguous getUserKeyDetails read action')
            href = next(iter(actions))
            materials.validate_destination(href, self.state['target'])
            parsed = urlsplit(href)
            require(not parsed.query and not parsed.fragment and re.fullmatch(
                r'/hcmRestApi/resources/[A-Za-z0-9.]+/' + re.escape(suffix.lstrip('/'))
                + r'/action/getUserKeyDetails', parsed.path), 'Unexpected reference-metadata action path')
            raw = shared.transport.request_bytes(href, config['auth'], stage='business-object-validation',
                method='POST', data=b'{}', content_type='application/vnd.oracle.adf.action+json')
            value = shared.transport.decode_json(raw, 'business-object-validation')
            require(isinstance(value, dict) and isinstance(value.get('result'), str),
                    'Malformed user-key detail response')
            try:
                keys = json.loads(value['result'])
            except ValueError as error:
                raise ValueError('Malformed user-key detail JSON') from error
            require(isinstance(keys, list), 'User-key details must be a list')
            result[name] = {'attributeMappingId': attr_id, 'userKeyDetails': keys}
        return {'status': 'reference_keys_observed', 'references': result,
                'executionAuthorized': False, 'runtimeQueryExecutionVerified': False}

    def get(self, path, query=None, timeout=60):
        require(bool(re.fullmatch(re.escape(PROVIDERS) + r'(?:/[A-Z0-9_]+(?:/child/providerAccounts)?)?', path)
                     or re.fullmatch(re.escape(API + RESOURCE) + r'/[A-Za-z0-9_-]+(?:/child/' + CHILD + r')?', path)),
                'Invalid VILT read path')
        url = self.state['target'] + path
        materials.validate_destination(url, self.state['target'])
        auth = self.config()['auth']
        stage = 'instructor-vilt-read'
        raw = shared.transport.request_bytes(url + ('?' + urlencode(query) if query else ''),
                                             auth, stage=stage, timeout=timeout)
        return shared.transport.decode_json(raw, stage)

    def rows(self, path, fields, key):
        result = reads.collect_pages(lambda _resource, query, timeout: self.get(path, query, timeout), 'vilt',
            {'fields': ','.join(fields), 'onlyData': 'false'}, key=key)
        require(result['complete'], 'Incomplete VILT collection; refine/retry the read before selecting or loading')
        return result['items']

    def providers(self):
        self.check_principal(self.state['principal'])
        fields = ('providerType', 'providerTypeMeaning', 'categoryType', 'providerStatus', 'status')
        rows = self.rows(PROVIDERS, fields, 'providerType')
        rows = [{key: row.get(key) for key in fields} for row in rows if row.get('categoryType') == 'ORA_VILT']
        require(len({row['providerType'] for row in rows}) == len(rows), 'Duplicate provider identities')
        return choice_page('providers', rows, self.context)

    def provider(self, proof):
        chosen = select_choice(proof, 'providers', self.context)
        current = self.providers()['items']
        matches = [row for row in current if row['providerType'] == chosen['providerType']]
        require(matches == [chosen], 'Selected provider changed; refresh choices')
        require(chosen['providerStatus'] == 'ORA_ENABLED', 'Selected provider is not enabled')
        return chosen

    def accounts(self, provider_proof):
        provider = self.provider(provider_proof)
        code = provider['providerType']
        require(bool(re.fullmatch(r'[A-Z0-9_]+', code)), 'Unsafe provider identifier')
        # This item path and child name are advertised by the inspected describe.
        record = self.get(PROVIDERS + '/' + code, {'fields': 'providerType,categoryType,providerStatus'})
        require(record.get('providerType') == code and record.get('categoryType') == 'ORA_VILT'
                and record.get('providerStatus') == 'ORA_ENABLED', 'Provider identity or enabled state changed')
        client = materials.Client(self.config())
        path = materials.link_path(client, record, 'child', PROVIDERS + '/' + code + '/child/', 'providerAccounts')
        require(path == PROVIDERS + '/' + code + '/child/providerAccounts', 'Unexpected provider account link')
        rows = self.rows(path, ACCOUNT_FIELDS, 'providerAccountId')
        require(all(row.get('providerType') == code for row in rows), 'Returned account belongs to another provider')
        safe = [{key: row.get(key) for key in ACCOUNT_FIELDS} for row in rows]
        require(len({str(row['providerAccountId']) for row in safe}) == len(safe), 'Duplicate account identities')
        return choice_page('accounts', safe, self.context, provider=code)

    def resolve_account(self, request):
        provider = self.provider(request['providerSelection'])
        account = select_choice(request['accountSelection'], 'accounts', self.context, provider=provider['providerType'])
        matches = [row for row in self.accounts(request['providerSelection'])['items']
                   if str(row['providerAccountId']) == str(account['providerAccountId'])]
        require(matches == [account], 'Selected account changed; refresh dependent choices')
        return provider, account

    def associations(self, target):
        parent = self.search(target)
        client = materials.Client(self.config())
        item_path = materials.link_path(client, parent, 'self', API + RESOURCE + '/')
        require('/' not in item_path[len(API + RESOURCE) + 1:], 'Invalid instructor item link')
        item = self.get(item_path)
        require(str(item.get('instructorId')) == str(parent['instructorId'])
                and str(item.get('personId')) == str(parent['personId']), 'Instructor item identity changed')
        self.person_visibility(str(parent['personId']))
        path = materials.link_path(client, item, 'child', item_path + '/child/', CHILD)
        require(path == item_path + '/child/' + CHILD, 'Unexpected instructor VILT link')
        rows = self.rows(path, ASSOCIATION_FIELDS, 'instructorProviderAccountId')
        internal_id = association_identity(parent, rows)
        if internal_id is not None:
            parent = {**parent, 'viltInstructorId': internal_id}
        require(len({str(row['instructorProviderAccountId']) for row in rows}) == len(rows),
                'Conflicting or duplicate VILT association identities')
        return parent, [{key: row.get(key) for key in ASSOCIATION_FIELDS} for row in rows]
