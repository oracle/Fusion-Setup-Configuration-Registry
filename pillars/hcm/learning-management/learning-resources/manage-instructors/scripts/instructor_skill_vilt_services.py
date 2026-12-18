"""VILT discovery and one separately approved Core provider-validation action."""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import urlencode, urlsplit
from instructor_vilt_contract import (API, RESOURCE, CHILD, PROVIDERS, ACCOUNT_FIELDS,
    ASSOCIATION_FIELDS, DERIVED_REFERENCES, require, identifier, business_number, choice_page, select_choice)
import instructor_workflow as reads
import instructor_maintenance as instructors
import classroom_workflow as shared
import instructor_business_template as templates
import related_materials as materials
from instructor_vilt_association import creation_handoff, association_identity

class Services(instructors.Services):
    def __init__(self, state, directory):
        super().__init__(state, directory)
        self.context = {'target': state['target'], 'environment': state['environment'], 'principal': state['principal']}

    def save_instructor_batch_once(self, path, payload):
        """One approved, exact single-part batch; never replay a captured HAR."""
        import instructor_skill_vilt_batch as batch
        batch.validate(path, payload)
        config = self.config()
        require(config['host'].rstrip('/') == self.context['target'], 'Template POST origin differs from selected target')
        # The Learning transport uses Core service-bound auth, rejects write
        # redirects and has exactly one attempt for mutating methods.
        try:
            raw = shared.transport.request_bytes(config['host'] + path, config['auth'], stage='instructor-template-save',
                method='POST', data=json.dumps(payload).encode('utf-8'),
                content_type=batch.MEDIA_TYPE, accept=batch.MEDIA_TYPE, timeout=30,
                refresh_http_statuses=frozenset())
        except shared.loader.DataLoadError as error:
            from instructor_skill_template_diagnostics import capture
            error.response = capture(error, config['auth'].secrets())
            raise
        response = shared.transport.decode_json(raw, 'instructor-template-save')
        try:
            return batch.response_ok(response, payload, self.context['target'])
        except (ValueError, TypeError, KeyError) as error:
            from instructor_skill_template_diagnostics import parse_body
            details = []
            if isinstance(response, dict):
                for part in response.get('parts', []) if isinstance(response.get('parts'), list) else []:
                    if isinstance(part, dict):
                        for key in ('error', 'payload'):
                            details += parse_body(json.dumps(part.get(key)).encode('utf-8'), config['auth'].secrets())
            raise shared.loader.DataLoadError('instructor-template-save',
                'VILT batch result failed validation; reconcile without replay',
                response={'oracleErrors': details}) from error

    def validate_user_once(self, path, payload):
        """One approved action through Core, with no write/auth retry."""
        from instructor_provider_user_validation_contract import validation_payload
        require(isinstance(payload, dict) and set(payload) == {'payload'}
                and isinstance(payload['payload'], dict)
                and set(payload['payload']) == {'instructorNumber', 'providerAccountNumber', 'instructorProviderUserName'},
                'Invalid provider-validation payload')
        values = payload['payload']
        require(validation_payload(values['instructorNumber'], values['providerAccountNumber'],
                                   values['instructorProviderUserName']) == payload, 'Invalid provider-validation values')
        require(re.fullmatch(re.escape(API + RESOURCE) + r'/[A-Za-z0-9_-]+/child/'
                             + CHILD + r'/action/validateProviderUser', path), 'Invalid validation action path')
        require(path == API + RESOURCE + '/' + values['instructorNumber'] + '/child/'
                + CHILD + '/action/validateProviderUser', 'Validation path and instructor differ')
        self.config()
        with tempfile.TemporaryDirectory(prefix='provider-validation-', dir=self.directory) as directory:
            body, response = Path(directory) / 'request.json', Path(directory) / 'response.json'
            body.write_text(json.dumps(payload), encoding='utf-8')
            command = [sys.executable, str(reads.REST_CLIENT), path, '--method', 'POST',
                       '--body-file', str(body), '--header', 'Content-Type=application/vnd.oracle.adf.action+json',
                       '--header', 'REST-Framework-Version=9', '--properties', self.state['properties'],
                       '--token-cache', 'auto', '--no-open-browser', '--callback-timeout', '1',
                       '--timeout', '25', '--raw', '--output', str(response)]
            result = subprocess.run(command, cwd=reads.ROOT, capture_output=True, timeout=45, check=False)
            require(result.returncode == 0 and response.is_file(), 'Provider validation action failed; no retry')
            return json.loads(response.read_text(encoding='utf-8'))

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
                     or re.fullmatch(re.escape(API + CHILD) + r'/(?:describe|[A-Za-z0-9_-]+(?:/child/providerTemplates)?)', path)
                     or re.fullmatch(re.escape(API + RESOURCE) + r'/[A-Za-z0-9_-]+(?:/child/' + CHILD
                                     + r'(?:/[A-Za-z0-9_-]+(?:/child/providerTemplates)?)?)?', path)),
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

    def template_rows(self, target, association_id):
        """Follow the selected account's advertised child link, with complete paging."""
        from instructor_skill_vilt_templates import TEMPLATES, FIELDS
        parent, associations = self.associations(target)
        matches = [row for row in associations
                   if str(row.get('instructorProviderAccountId')) == identifier(association_id)]
        require(len(matches) == 1, 'Select one existing instructor VILT association')
        association = matches[0]
        prefix = API + RESOURCE + '/' + parent['instructorNumber'] + '/child/' + CHILD
        path = prefix + '/' + association['instructorProviderAccountNumber']
        # This API advertises the public-number finder for account item URLs.
        business_number(association['instructorProviderAccountNumber'])
        item = self.get(path)
        require(str(item.get('instructorProviderAccountId')) == association_id
                and item.get('instructorProviderAccountNumber') == association['instructorProviderAccountNumber'],
                'VILT account item identity changed')
        child = materials.link_path(materials.Client(self.config()), item, 'child', path + '/child/', TEMPLATES)
        require(child == path + '/child/' + TEMPLATES, 'Unexpected provider-template child link')
        return parent, associations, association, self.rows(child, FIELDS, 'providerTemplateId')

    def template_create_contract(self, parent, association):
        """Qualify the standalone child POST against the instructor's saved row.

        The backend direct-POST test uses this root; the instructor UI's nested
        path is a batch-part contract. Never substitute numeric keys or accept a
        standalone account merely because its friendly number matched.
        """
        from instructor_skill_vilt_templates import TEMPLATES, FIELDS
        base = API + CHILD
        root = self.get(base + '/describe')['Resources'][CHILD]
        path = base + '/' + business_number(association['instructorProviderAccountNumber'])
        item = self.get(path)
        require(str(item.get('instructorProviderAccountId')) == str(association['instructorProviderAccountId'])
                and item.get('instructorProviderAccountNumber') == association['instructorProviderAccountNumber']
                and str(item.get('instructorResourceId')) == str(parent['instructorId'])
                and str(item.get('instructorPersonId')) == str(parent['personId'])
                and str(item.get('instructorId')) == str(association['instructorId'])
                and str(item.get('providerAccountId')) == str(association['providerAccountId'])
                and item.get('instructorProviderUserName') == association['instructorProviderUserName']
                and item.get('instructorProviderAccountStatus') == association['instructorProviderAccountStatus'],
                'Standalone VILT row does not match the selected instructor association')
        child = materials.link_path(materials.Client(self.config()), item, 'child', path + '/child/', TEMPLATES)
        require(child == path + '/child/' + TEMPLATES, 'Unexpected standalone template collection link')
        return child, root.get('children', {}).get(TEMPLATES, {}), self.rows(child, FIELDS, 'providerTemplateId')
