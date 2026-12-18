"""Resumable supplier preparation over existing Learning/Core providers.

Only start-load-session can write to Fusion, after the live Core approval.
Private checkpoints contain business data, never tokens or approval authority.
"""
import argparse
import copy
from dataclasses import replace
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys
import time
from uuid import uuid4

import classroom_workflow as shared
import contact_search
import foundation_assessment as foundation
import learning_resource_template as templates
import learning_resources_access_assessment as access
import learning_resources_security as security
import learning_resource_sets as sets
import prerequisite_gate as gate
import resource_foundation_discovery as discovery
import supplier_search
import template_evidence

RESOURCE = 'learningTrainingSuppliers'
TASK = 'Manage Training Suppliers'
TASK_CODE = 'CUSTOM_MANAGE_TRAINING_SUPPLIERS'
API = supplier_search.API
require = discovery.require
now = discovery.now
read = shared.read
write = shared.write


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def normalize(request):
    require(isinstance(request, dict), 'Supply a resource draft or normalized supplier request')
    require(request.get('resource', RESOURCE) == RESOURCE
            and request.get('resourceType', 'supplier') in ('supplier', RESOURCE), 'Wrong resource type')
    require(request.get('operation', 'create') == 'create', 'This coordinator creates suppliers only')
    allowed = {'schemaVersion', 'operation', 'resource', 'resourceType', 'context', 'source', 'rows',
               'optionalOffer', 'sharedDffOffer', 'relatedMaterials', 'artifactType', 'worksheet',
               'referenceValidation', 'executionReady', 'nextStep'}
    require(not set(request) - allowed, 'Unsupported request fields; retain them through their declared workflow')
    require(request.get('artifactType', 'resource-intake-handoff') == 'resource-intake-handoff', 'Unsupported intake artifact')
    rows = request.get('rows')
    require(isinstance(rows, list) and rows, 'Supply supplier rows; provisional rows may have empty values')
    result = copy.deepcopy(request)
    seen = set()
    for index, row in enumerate(result['rows'], 1):
        associated = [m for m in result.get('relatedMaterials', [])
                      if m.get('rowNumber') is not None and m.get('rowNumber') == row.get('rowNumber')]
        require(len(associated) <= 1, 'Ambiguous material-to-row binding')
        original_id = associated[0].get('rowId') if associated else None
        row['id'] = row.get('id', row.get('rowId', original_id or 'supplier-' + str(index)))
        require(isinstance(row['id'], str) and re.fullmatch(r'[A-Za-z0-9_-]{1,80}', row['id'])
                and row['id'] not in seen, 'Row IDs must be unique safe identifiers')
        seen.add(row['id'])
        require(isinstance(row.get('values'), dict), 'Each supplier row needs values')
        if 'supplierName' in row['values']:
            require(isinstance(row['values']['supplierName'], str), 'Supplier name must be user-provided text')
            row['values']['supplierName'] = row['values']['supplierName'].strip()
        require(isinstance(row.get('materials', []), list), 'Retain materials separately as a list')
    result.setdefault('optionalOffer', 'pending')
    result.setdefault('sharedDffOffer', 'pending')
    for material in result.get('relatedMaterials', []):
        matches = [r for r in result['rows'] if r['id'] == material.get('rowId')]
        require(len(matches) == 1, 'Related materials must be bound to a draft row')
        matches[0].setdefault('materials', []).extend(material.get('materials', []))
    result.pop('relatedMaterials', None)
    # Imported readiness/reference labels are input provenance, never authority.
    if 'executionReady' in result:
        result['executionReady'] = False
    return result


def initialize(directory, project, properties, environment, target, request, private_root):
    directory, project = Path(directory).resolve(), Path(project).resolve()
    shared.require_maintenance_directory(directory, project, Path(private_root))
    binding = shared.require_project_runbook(project)
    require(binding['serverUrl'] == target.rstrip('/'), 'Target differs from the active project Run Book')
    # Parse the selected profile without performing login or copying credentials.
    import learning_resources_data_role_access as selector
    props = selector.selected_properties(Path(properties), environment, shared.transport.core_auth)
    require(props['restBaseUrl'].rstrip('/') == target.rstrip('/'), 'Environment properties differ from target')
    context_path = project / 'artifacts/shared/runbook/current/task-context.json'
    task_context = read(context_path)
    tasks = [t for t in task_context.get('tasks', []) if t.get('task_code') == TASK_CODE
             and t.get('task_name') == TASK]
    require(len(tasks) == 1 and type(tasks[0].get('sequence')) is int and tasks[0]['sequence'] > 0,
            'Project must have one exact supplier task with a positive sequence')
    state = {'schemaVersion': 1, 'runId': uuid4().hex, 'project': str(project), 'binding': binding,
             'taskContext': str(context_path), 'sequence': tasks[0]['sequence'],
             'properties': str(Path(properties).resolve()), 'environment': environment,
             'target': target.rstrip('/'), 'tokenCache': 'auto', 'request': normalize(request),
             'privateRoot': str(Path(private_root).resolve()), 'stage': 'draft', 'selections': {},
             'createdAt': now()}
    directory.mkdir(parents=True, exist_ok=False)
    write(directory / 'checkpoint.json', state)
    return state


class Services(shared.CoreServices):
    def get(self, path, query=None):
        import urllib.parse
        config = self.config()
        url = config['host'] + path + ('?' + urllib.parse.urlencode(query) if query else '')
        return shared.transport.get_json(url, config['auth'], stage='supplier-creation-read')

    def schema(self):
        return templates.supplier_metadata.load_schema(self.config(), getter=shared.transport.get_json,
                                                       byte_getter=shared.transport.get_bytes)

    def contact(self, identifier):
        require(re.fullmatch(r'[1-9][0-9]*', str(identifier)), 'Invalid selected person ID')
        body = self.get(contact_search.ENDPOINT, {'q': 'PersonId=' + str(identifier),
                        'fields': contact_search.FIELDS, 'onlyData': 'true', 'limit': 2, 'offset': 0})
        require(body.get('hasMore') is False and len(body.get('items', [])) == 1,
                'Selected contact is no longer uniquely accessible')
        person = body['items'][0]
        require(str(person.get('PersonId')) == str(identifier) and person.get('PersonNumber')
                and person.get('DisplayName'), 'Contact readback identity is incomplete')
        return person


class DiscoveryCache:
    """Reuse only hash-bound, unexpired provider observations, never retime them."""
    def __init__(self, provider, cutoff, previous=None, invalid=()):
        self.provider, self.observed_after = provider, cutoff
        self.previous = previous or {}
        self.invalid, self.responses, self.security_record = set(invalid), {}, None

    @staticmethod
    def category(path):
        if path.endswith('/describe') and RESOURCE in path:
            return 'resource_dff'
        if 'ORA_WLF_LEARN_ADMIN_RESOURCES_VBCS_ENABLED' in path or path.endswith('profileValues'):
            return 'redwood_enablement'
        return 'set_filtering'

    def valid(self, stamp):
        try:
            instant = foundation.timestamp(stamp)
            return (foundation.timestamp(self.observed_after) <= instant <= datetime.now(timezone.utc)
                    and (datetime.now(timezone.utc) - instant).total_seconds() <= 3600)
        except (TypeError, ValueError):
            return False

    def security(self, resource, row, visibility=None):
        old = self.previous.get('security')
        if (old and 'functional_access' not in self.invalid and self.previous.get('visibility') == visibility
                and all(self.valid(old[k]['evidenceTimestamp']) for k in ('roleAccess', 'dataRoleAccess'))):
            self.security_record = old
        else:
            self.security_record = self.provider.security(resource, row, visibility)
        self.visibility = visibility
        return copy.deepcopy(self.security_record)

    def get(self, path, query=None, allow404=False):
        category = self.category(path)
        # Both effective-profile lookups share a URL; bind cache keys to query.
        if query and sets.LEARNING_PROFILE in str(query) or query and ('ORA_PER_' in str(query)):
            category = 'set_filtering'
        key = foundation.fingerprint({'path': path, 'query': query, 'allow404': allow404})
        old = self.previous.get('responses', {}).get(key)
        if old and category not in self.invalid and self.valid(old['response'].get('observedAt')):
            response = copy.deepcopy(old['response'])
        else:
            response = self.provider.get(path, query, allow404)
            response.setdefault('observedAt', now())
        self.responses[key] = {'category': category, 'response': response}
        return copy.deepcopy(response)

    def observed_at(self, category):
        stamps = [v['response']['observedAt'] for v in self.responses.values() if v['category'] == category]
        return min(stamps, key=foundation.timestamp) if stamps else now()

    def record(self):
        return {'responses': self.responses, 'security': self.security_record, 'visibility': self.visibility}


class Creation:
    def __init__(self, directory, services=None):
        self.directory = Path(directory).resolve()
        self.state = read(self.directory / 'checkpoint.json')
        root = Path(self.state['privateRoot']).resolve()
        require(self.directory != root and self.directory.is_relative_to(root)
                and not self.directory.is_relative_to(shared.ROOT), 'Unsafe private runtime directory')
        self.services = services or Services(self.state, self.directory)

    def save(self, event):
        self.state['lastEvent'] = event
        write(self.directory / 'checkpoint.json', self.state)
        # Project records contain operational metadata only; all business
        # values and provider evidence remain under the private runtime root.
        project = Path(self.state['project'])
        audit = project / 'state/runs' / (self.state['runId'] + '-supplier-creation.json')
        write(audit, {'status': self.state['stage'], 'stage': event, 'environment': self.state['environment'],
                      'updatedAt': now(), 'route': shared.transport.routing_decision(self.state['target'])})
        log = project / 'artifacts/shared/token-usage/current/token-usage-log.md'
        log.parent.mkdir(parents=True, exist_ok=True)
        with log.open('a', encoding='utf-8') as out:
            out.write('\n- activity_start_time: ' + now() + '; skill_id: hcm.learning-management.learning-resources.manage-training-suppliers'
                      '; task: ' + event + '; trigger: coordinator command; artifacts_written: sanitized operational record'
                      '; files_read: supplier_creation.py; estimated_input_tokens: ' + str(Path(__file__).stat().st_size // 4) +
                      '; estimated_output_tokens: 100; estimated_total_tokens: ' + str(Path(__file__).stat().st_size // 4 + 100) +
                      '; estimation_method: chars/4 estimate; notes: approximate orchestration accounting\n')

    def binding(self):
        current = shared.require_project_runbook(Path(self.state['project']))
        require(current == self.state['binding'] and current['serverUrl'] == self.state['target'],
                'Project Run Book binding changed')
        self.services.config()

    def row(self, row_id):
        matches = [r for r in self.state['request']['rows'] if r['id'] == row_id]
        require(len(matches) == 1, 'Unknown supplier row')
        return matches[0]

    def mutable(self):
        require(self.state['stage'] not in ('session_open', 'submitting', 'submitted', 'uncertain', 'verified', 'failed'),
                'Submission cannot be replayed or changed; reconcile the existing request')

    def update_request(self, request):
        self.mutable()
        request = copy.deepcopy(request)
        previous = self.state['request']
        for key in ('optionalOffer', 'sharedDffOffer'):
            request.setdefault(key, previous[key])
        revised = normalize(request)
        old_rows = {r['id']: r for r in previous['rows']}
        selected = {}
        for row in revised['rows']:
            old = old_rows.get(row['id'], {})
            if 'materials' not in row and old.get('materials'):
                row['materials'] = copy.deepcopy(old['materials'])
            if (old.get('values', {}).get('contact') == row['values'].get('contact')
                    and row['id'] in self.state['selections']):
                selected[row['id']] = copy.deepcopy(self.state['selections'][row['id']])
        self.state.update(request=revised, selections=selected, stage='draft')
        for key in ('checks', 'template', 'delivery', 'prepared', 'contactPages'):
            self.state.pop(key, None)
        self.save('request_replaced')

    def import_workbook(self, path):
        self.mutable()
        template = self.state['template']
        conditional = self.directory / 'import-conditional-fields.json'
        write(conditional, {'resource': RESOURCE, 'fields': template['fields']})
        parsed = templates.parse_template('supplier', Path(path), conditional_fields=conditional)
        request = copy.deepcopy(self.state['request'])
        require(len(parsed['rows']) == len(request['rows']), 'Workbook row count changed; supply a complete revised JSON draft')
        for old, new in zip(request['rows'], parsed['rows']):
            old['values'] = new['values']
        self.update_request(request)
        return {'status': 'draft', 'nextAction': 'collect-prerequisites; regenerate and present the updated template'}

    def checks(self):
        folder = self.directory / self.state['checks']
        return folder, read(folder / 'context.json'), read(folder / 'assessment.json')

    def collect(self, provider_factory=None):
        self.mutable()
        self.binding()
        previous_folder, previous_context, invalid = None, None, []
        if self.state.get('checks'):
            previous_folder, previous_context, previous_assessment = self.checks()
            require(previous_context['requestFingerprint'] == foundation.fingerprint(self.state['request']), 'Request changed')
            self.services.check_principal(self.state['principal'])
            invalid = template_evidence.refresh_plan(previous_context, previous_assessment, previous_folder)
        folder = self.directory / ('foundations-' + uuid4().hex)
        folder.mkdir()
        requirements, observations, epoch_rows = [], [], []
        cutoff = previous_context['observedAfter'] if previous_context else now()
        for row in self.state['request']['rows']:
            rid = row['id']
            selected = self.state['selections'].get(rid)
            supplied = bool(row['values'].get('contact'))
            visibility = None
            if supplied:
                visibility = {rid: {'required': True, 'resolved': False, 'source': 'none'}}
                if selected:
                    person = self.services.contact(selected['PersonId'])
                    require(str(person['PersonNumber']) == str(selected['PersonNumber']), 'Contact selection changed')
                    visibility[rid].update(resolved=True, source='workersLov')
            row_dir = folder / rid
            provider = provider_factory(self.state, row_dir) if provider_factory else discovery.Providers(self.state, row_dir)
            old = None
            cached = self.state.get('discoveryCache', {}).get(rid)
            if previous_folder and cached:
                cache_path = self.directory / cached['path']
                if cache_path.is_file() and sha(cache_path) == cached['sha256']:
                    old = read(cache_path)
            provider = DiscoveryCache(provider, cutoff, old,
                [item['dependency'] for item in invalid if item['rowId'] == rid])
            _, _, records = discovery.discover_prerequisites(self.state, RESOURCE, rid, row_dir,
                providers=provider, visibility=visibility, discovery=True, allow_configured_dff=True)
            cache_path = row_dir / 'provider-cache.json'
            write(cache_path, provider.record())
            self.state.setdefault('discoveryCache', {})[rid] = {
                'path': str(cache_path.relative_to(self.directory)), 'sha256': sha(cache_path)}
            principal = records['security']['roleAccess']['principal']['userName']
            require(not self.state.get('principal') or principal == self.state['principal'],
                    'Authenticated principal changed; initialize a new run')
            self.state['principal'] = principal
            def ref(name):
                path = row_dir / (name + '.json')
                return {'path': str(path.relative_to(folder)), 'sha256': sha(path)}
            def observe(dep, outcome, provider_name, names, reason, at=None):
                requirements.append({'dependency': dep, 'scope': self.state['environment'], 'mandatory': True})
                observations.append({'dependency': dep, 'scope': self.state['environment'], 'mandatory': True,
                    'applicable': False if outcome == 'not_applicable' else None if outcome in ('unverified', 'blocked') else True,
                    'provider': provider_name, 'target': self.state['target'], 'observedAt': at or now(),
                    'rowIds': [rid], 'evidenceRefs': [ref(n) for n in names], 'outcome': outcome,
                    'reason': reason, 'nextAction': '' if outcome in ('satisfied', 'advisory', 'not_applicable') else 'Resolve row contact'})
            composite = records['access']
            observe('functional_access', composite['outcome'], 'learning_resources_access_assessment', ['access'],
                    'Current supplier access assessment', composite['evidenceTimestamp'])
            decision = records['set-decision']
            observe('set_filtering', 'satisfied', 'core.fusion-api.apps-common.profile-options', ['set-decision'],
                    decision['message'], decision['observedAt'])
            redwood = records['redwood-decision']
            observe('redwood_enablement', redwood['outcome'], 'core.fusion-api.apps-common.profile-options',
                    ['redwood-decision'], redwood['message'], provider.observed_at('redwood_enablement'))
            observe('resource_dff', 'satisfied', 'core.fusion-api.apps-common.descriptive-flexfields', ['describe'],
                    'Resource-specific DFF configuration discovered; values are validated during preparation',
                    records['describe']['observedAt'])
            observe('value_sets', 'not_applicable', 'learning_resources_intake', ['describe'],
                    'No value-set validation authorized by discovery; preparation validates retained values')
            observe('person_visibility', 'satisfied' if selected else 'unverified' if supplied else 'not_applicable',
                    'workersLov' if supplied else 'learning_resources_intake', ['row-visibility'] if visibility else ['access'],
                    'Selected contact verified' if selected else 'Contact pending' if supplied else 'No contact supplied')
            observe('locations', 'not_applicable', 'learning_resources_intake', ['access'], 'Suppliers have no location dependency')
            epoch_rows.append({'rowId': rid, 'resourceType': RESOURCE, 'requirements': requirements})
            requirements = []
        context = {'schemaVersion': 1, 'runId': self.state['runId'], 'target': self.state['target'],
                   'requestFingerprint': foundation.fingerprint(self.state['request']),
                   'observedAfter': cutoff, 'rows': epoch_rows}
        assessment = {k: context[k] for k in ('schemaVersion', 'runId', 'target', 'requestFingerprint')}
        assessment['observations'] = observations
        write(folder / 'context.json', context)
        write(folder / 'assessment.json', assessment)
        result = gate.check(context, assessment, folder, RESOURCE)
        self.state['checks'] = str(folder.relative_to(self.directory))
        self.state['stage'] = 'prerequisites'
        if previous_folder:
            for row in self.state['request']['rows']:
                old = read(previous_folder / row['id'] / 'describe.json')['body']
                new = read(folder / row['id'] / 'describe.json')['body']
                old_set = read(previous_folder / row['id'] / 'set-decision.json')['enabled']
                new_set = read(folder / row['id'] / 'set-decision.json')['enabled']
                if old != new or old_set != new_set:
                    self.state.pop('template', None)
                    self.state.pop('delivery', None)
        # A new configuration epoch must be compared before carrying delivery forward.
        self.state.pop('prepared', None)
        self.save('prerequisites_collected')
        return result

    def fresh(self):
        self.binding()
        folder, context, assessment = self.checks()
        require(context['target'] == self.state['target'] and context['runId'] == self.state['runId'],
                'Foundation target/run changed; initialize a new run')
        require(context['requestFingerprint'] == foundation.fingerprint(self.state['request']), 'Request changed')
        require(not template_evidence.refresh_plan(context, assessment, folder),
                'Evidence expired or changed; run collect-prerequisites before continuing')
        gate.check(context, assessment, folder, RESOURCE)
        self.services.check_principal(self.state['principal'])
        return folder, context, assessment

    def fields(self, schema):
        folder, context, assessment = self.checks()
        first = self.state['request']['rows'][0]['id']
        metadata = read(folder / first / 'describe.json')['body']['Resources'][RESOURCE]
        attrs = metadata.get('children', {}).get('resourcesDFF', {}).get('attributes', [])
        known = templates._schema_attributes(schema)
        root_attributes = set(schema.sections_by_discriminator[schema.discriminator].attribute_names)
        fields = []
        for attr in attrs:
            name = attr['name']
            if name in ('ResourceId', 'ResourceType', '__FLEX_Context_DisplayValue'):
                continue
            target = name + '(WLF_RESOURCE_DFF=Global Data Elements)'
            require(not attr.get('mandatory') or target in known,
                    'Required DFF segment has no verified loader mapping: ' + name)
            if target not in known:
                continue
            fields.append({'key': name, 'label': attr.get('title') or name, 'targetAttribute': target,
                'classification': 'conditional', 'valueType': 'string', 'conditionKind': 'dff',
                'requiredWhenApplicable': bool(attr.get('mandatory') and not attr.get('hasDefaultValueExpression')),
                'context': 'Global Data Elements', 'segment': name, 'evidenceRef': 'describe.json'})
            if target not in root_attributes:
                require(not fields[-1]['requiredWhenApplicable'],
                        'Required DFF segment needs a verified child/parent loader mapping: ' + name)
                fields[-1].update(executionStage='blocked_mapping', label=fields[-1]['label'] + ' (mapping pending)')
        decisions = foundation.evaluate(context, assessment, folder)['setFilteringDecisions']
        enabled = {d['enabled'] for d in decisions}
        require(len(enabled) == 1, 'Rows have inconsistent Set configuration')
        if True in enabled:
            require('setId' in schema.sections_by_discriminator[schema.discriminator].attribute_names,
                    'Required Set has no root loader mapping')
            fields.append({'key': 'set', 'label': 'Set *', 'targetAttribute': 'setId', 'resolver': 'resolve_learning_resource_set',
                'classification': 'conditional', 'valueType': 'reference', 'conditionKind': 'set',
                'requiredWhenApplicable': True, 'evidenceRef': 'assessment:set_filtering'})
        return fields, True in enabled

    def generate_template(self):
        self.mutable()
        self.fresh()
        require(self.state['request']['sharedDffOffer'] == 'declined',
                'Resolve the shared-DFF choice; accepted setup uses the separately approved DFF provider')
        schema = self.services.schema()
        fields, enabled = self.fields(schema)
        destination = self.directory / ('template-' + uuid4().hex)
        destination.mkdir()
        evidence = destination / 'loader-attributes.json'
        write(evidence, {'businessObject': RESOURCE, 'attributes': sorted(templates._schema_attributes(schema))})
        conditional = destination / 'conditional-fields.json'
        write(conditional, {'resource': RESOURCE, 'fields': fields})
        templates._select_bundled_writer_runtime()
        result = templates.generate_template('supplier', destination, schema_evidence=evidence,
                                             conditional_fields=conditional, set_filtering=enabled)
        self.state['template'] = {'path': str(Path(result['outputPath']).relative_to(self.directory)),
            'sha256': sha(result['outputPath']), 'fields': fields, 'enabled': enabled,
            'fieldsFingerprint': foundation.fingerprint(fields),
            'requestFingerprint': foundation.fingerprint(self.state['request']), 'principal': self.state['principal']}
        self.state.pop('delivery', None)
        self.save('template_generated')
        return result

    def record_delivery(self, message_ref):
        self.mutable()
        self.fresh()
        require(isinstance(message_ref, str) and message_ref.strip(), 'Supply the actual presentation message/link reference')
        template = self.state['template']
        require(sha(self.directory / template['path']) == template['sha256'], 'Template changed; regenerate and present it')
        self.state['delivery'] = {'presentedAt': now(), 'messageRef': message_ref, 'template': copy.deepcopy(template)}
        self.save('template_presented')
        return self.delivery_gate()

    def delivery_gate(self):
        folder, context, assessment = self.fresh()
        template = self.state['template']
        delivery = self.state.get('delivery')
        require(delivery and delivery['template'] == template, 'Present the exact current template before proceeding')
        require(template['requestFingerprint'] == foundation.fingerprint(self.state['request'])
                and template['principal'] == self.state['principal'], 'Template request/principal changed')
        require(sha(self.directory / template['path']) == template['sha256'], 'Template contents changed')
        # Evidence roots prohibit parent traversal: copy only this already presented workbook.
        target = folder / 'presented-template.xlsx'
        content = (self.directory / template['path']).read_bytes()
        if not target.exists():
            target.write_bytes(content)
        require(sha(target) == template['sha256'], 'Presented workbook differs from the current evidence epoch')
        receipt = {k: context[k] for k in ('schemaVersion', 'runId', 'target', 'requestFingerprint')}
        receipt.update(resourceType=RESOURCE, contextFingerprint=foundation.fingerprint(context),
            assessmentFingerprint=foundation.fingerprint(assessment), presented=True,
            presentedAt=delivery['presentedAt'], messageRef=delivery['messageRef'],
            evidenceRefs=[{'path': target.name, 'sha256': template['sha256']}])
        result = gate.check(context, assessment, folder, RESOURCE, delivery=receipt)
        write(folder / 'delivery.json', receipt)
        return result

    def search_contact(self, row_id, query, offset=0):
        self.mutable()
        self.delivery_gate()
        self.row(row_id)
        previous = self.state.get('contactPages', {}).get(row_id)
        require(offset == 0 or previous and previous['query'] == query and previous['hasMore']
                and previous['nextOffset'] == offset, 'Continue the displayed query with its returned next offset')
        body = self.services.get(contact_search.ENDPOINT, contact_search.search_query(query, offset))
        page = contact_search.page(body, query, offset)
        page.update(rowId=row_id, target=self.state['target'], principal=self.state['principal'],
                    requestFingerprint=foundation.fingerprint(self.state['request']))
        self.state.setdefault('contactPages', {})[row_id] = page
        self.state['selections'].pop(row_id, None)
        self.state.pop('prepared', None)
        self.save('contact_choices_returned')
        return page

    def select_contact(self, row_id, person_id):
        self.mutable()
        self.delivery_gate()
        page = self.state.get('contactPages', {}).get(row_id)
        supplied_exact_id = str(self.row(row_id)['values'].get('contact', '')) == str(person_id)
        if not supplied_exact_id:
            require(page and page['principal'] == self.state['principal'] and page['target'] == self.state['target']
                    and page['requestFingerprint'] == foundation.fingerprint(self.state['request']), 'Contact choices are unbound')
            require(0 <= (datetime.now(timezone.utc) - foundation.timestamp(page['observedAt'])).total_seconds() <= 3600,
                    'Contact choices expired; search again')
            require(any(o['value'] == str(person_id) for o in page['options']), 'Select a person from the displayed page')
        person = self.services.contact(person_id)
        self.state['selections'][row_id] = {k: person[k] for k in ('PersonId', 'PersonNumber', 'DisplayName')}
        self.state.pop('prepared', None)
        self.save('contact_explicitly_selected')
        return self.state['selections'][row_id]

    def validate_values(self, row, root, fields, provider):
        values = row['values']
        require(isinstance(values.get('supplierName'), str) and values['supplierName'].strip(), 'Supplier name is required')
        mapping = {f['key']: f for f in templates.effective_fields(templates.load_profiles()['supplier'], fields)}
        require(not set(values) - set(mapping), 'Unsupported supplied values; do not silently omit them')
        output = {'RestAction': 'POST', 'trainingSupplierTitle': values['supplierName']}
        for key, field in mapping.items():
            value = values.get(key)
            require(not templates._required(field) or value not in (None, ''), 'Missing required field: ' + field['label'])
            if key == 'supplierName' or value in (None, ''):
                continue
            if key == 'contact':
                selection = self.state['selections'].get(row['id'])
                require(selection, 'Explicit contact selection is required')
                person = self.services.contact(selection['PersonId'])
                require(str(person['PersonNumber']) == str(selection['PersonNumber']), 'Contact identity changed')
                output['contactPersonId'] = str(person['PersonId'])
            elif key == 'set':
                choices = sets.list_sets(provider.get)
                sets.require_accessible_sets(choices, target=self.state['target'],
                    principal={'userName': self.state['principal'], 'active': True})
                chosen = sets.selected_set(choices, str(value))
                output['setId'] = str(chosen['SetId'])
            else:
                target = field['targetAttribute']
                require(target in root.attribute_names, 'Supplied field needs a verified child mapping: ' + field['label'])
                output[target] = str(value)
        require(set(output) <= set(root.attribute_names), 'Source fields differ from registered root schema')
        return output

    def prepare(self):
        self.mutable()
        self.binding()
        self.delivery_gate()
        require(self.state['request']['optionalOffer'] in ('accepted', 'declined'), 'Complete the grouped optional-field offer')
        schema = self.services.schema()
        fields, enabled = self.fields(schema)
        require(foundation.fingerprint(fields) == self.state['template']['fieldsFingerprint']
                and enabled == self.state['template']['enabled'], 'Configuration changed; regenerate and deliver the template')
        root = schema.sections_by_discriminator[schema.discriminator]
        output, reused, existing_ids = [], [], set()
        for row in self.state['request']['rows']:
            name = row['values'].get('supplierName', '')
            # A filtered Set can legitimately contain no suppliers. A complete
            # nonblank name search establishes absence without treating an
            # empty unfiltered directory as verified discovery.
            existing = self.services.collection(API, supplier_search.query('name', name))
            existing_ids.update(str(r['trainingSupplierId']) for r in existing)
            matches = [r for r in existing if str(r['trainingSupplierTitle']).strip().casefold() == name.strip().casefold()]
            if matches:
                decision = row.get('duplicateDecision', {})
                if decision.get('action') == 'use-existing':
                    chosen = [r for r in matches if str(r['trainingSupplierId']) == str(decision.get('id'))]
                    require(len(chosen) == 1, 'Select one of the current same-name suppliers')
                    require(not row['values'].get('contact') or str(chosen[0].get('contactPersonId')) ==
                            str(self.state['selections'].get(row['id'], {}).get('PersonId')),
                            'Existing supplier has a different contact; use the separate update workflow')
                    require(not row['values'].get('description') or chosen[0].get('trainingSupplierDescription') ==
                            row['values']['description'], 'Existing description differs; use the separate update workflow')
                    reused.append(chosen[0])
                    continue
                require(decision.get('action') == 'create-another'
                        and sorted(str(r['trainingSupplierId']) for r in matches) == sorted(decision.get('existingIds', [])),
                        'Same-name suppliers exist; explicitly choose use-existing or create-another with current IDs')
            provider = discovery.Providers(self.state, self.directory)
            output.append(self.validate_values(row, root, fields, provider))
        # Refresh row access after selection, without altering configuration observation times.
        folder, context, assessment = self.checks()
        for row in self.state['request']['rows']:
            rid = row['id']
            visibility = {rid: {'required': True, 'resolved': True, 'source': 'workersLov'}} if row['values'].get('contact') else None
            record = discovery.Providers(self.state, folder / rid).security(RESOURCE, rid, visibility)
            composite = access.compose(record['roleAccess'], record['dataRoleAccess'], target=self.state['target'],
                resource_type=RESOURCE, row_ids=[rid], observed_after=context['observedAfter'])
            require(composite['outcome'] == 'satisfied', 'Full row access did not pass')
            path = folder / rid / 'access-final.json'
            write(path, composite)
            for obs in assessment['observations']:
                if obs['rowIds'] == [rid] and obs['dependency'] in ('functional_access', 'person_visibility'):
                    obs.update(outcome='satisfied' if visibility or obs['dependency'] == 'functional_access' else 'not_applicable',
                        applicable=bool(visibility or obs['dependency'] == 'functional_access'), nextAction='',
                        observedAt=composite['evidenceTimestamp'], evidenceRefs=[{'path': str(path.relative_to(folder)), 'sha256': sha(path)}])
        write(folder / 'assessment.json', assessment)
        self.delivery_gate()
        result = foundation.evaluate(context, assessment, folder)
        require(not result['blockedRowIds'], 'Full foundation assessment is blocked')
        if not output:
            self.state.update(stage='verified', result={'status': 'existing', 'suppliers': reused})
            self.save('existing_suppliers_selected')
            return self.state['result']
        headers = tuple(k for k in root.attribute_names if any(k in r for r in output))
        directory = self.directory / ('prepared-' + uuid4().hex)
        directory.mkdir()
        source = directory / 'Supplier_Create.xlsx'
        templates._select_bundled_writer_runtime()
        shared.workbook.write_sample_workbook(replace(schema, sections=(root,)),
            {root.discriminator: (headers, [tuple(r.get(k, '') for k in headers) for r in output])}, source)
        (directory / 'run.properties').write_text('runID=' + self.state['binding']['workerJourneyId'] + '\n', encoding='utf-8')
        self.state['prepared'] = {'source': str(source.relative_to(self.directory)), 'sha256': sha(source),
            'runConfig': str((directory / 'run.properties').relative_to(self.directory)), 'expected': output,
            'existingIds': sorted(existing_ids), 'reused': reused}
        self.state['stage'] = 'prepared'
        self.save('source_prepared')
        return {'status': 'prepared', 'rows': len(output), 'source': str(source), 'executionAuthorized': False}

    def start_session(self, input_stream=None, output_stream=None):
        # Each write callback durably marks intent before contacting Fusion. A
        # leftover session_open checkpoint therefore proves no write was begun.
        if self.state['stage'] == 'session_open':
            self.state['stage'] = 'prepared'
        self.mutable()
        self.binding()
        self.delivery_gate()
        require(self.state['stage'] == 'prepared', 'Prepare the exact supplier source first')
        prepared = self.state['prepared']
        require(sha(self.directory / prepared['source']) == prepared['sha256'], 'Prepared source changed')
        import learning_import
        import learning_data_loader
        args = learning_import.parser().parse_args(['--source', str(self.directory / prepared['source']),
            '--task-context', self.state['taskContext'], '--task-name', TASK, '--sequence', str(self.state['sequence']),
            '--properties', self.state['properties'], '--run-config', str(self.directory / prepared['runConfig']),
            '--business-object', RESOURCE, '--no-open-browser'])
        command = learning_import.build_command(args)
        core_args = learning_data_loader.core.loader.parse_args(command[3:])
        retained = []
        def before_write(function, *args, **kwargs):
            self.state['stage'] = 'submitting'
            self.save('write_attempt_started')
            response = function(*args, **kwargs)
            if isinstance(response, dict):
                if response.get('dDocName'):
                    self.state['uploads'] = [{'contentId': response['dDocName']}]
                accepted = response.get('result', {})
                if isinstance(accepted, str):
                    try: accepted = json.loads(accepted)
                    except ValueError: accepted = {}
                if isinstance(accepted, dict) and accepted.get('Status') == 'SUCCESS' and accepted.get('RequestId'):
                    self.state['receipt'] = {'RequestId': str(accepted['RequestId']),
                        'ContentId': self.state.get('uploads', [{}])[0].get('contentId')}
                self.save('write_response_received')
            return response
        def factory(args):
            session = learning_data_loader.create_session(args, getter=shared.transport.get_json,
                byte_getter=shared.transport.get_bytes,
                poster=lambda *a, **k: before_write(shared.transport.post_once, *a, **k),
                uploader=lambda *a, **k: before_write(shared.transport.upload_once, *a, **k))
            retained.append(session)
            return session
        self.state['stage'] = 'session_open'
        self.save('live_session_started')
        result = learning_data_loader.core.run_session(core_args, factory=factory,
                                                       input_stream=input_stream, output_stream=output_stream)
        session = retained[0] if retained else None
        if session and session.confirmed:
            require(len(session.confirmed) == 1, 'Unexpected number of accepted supplier loads')
            accepted = session.confirmed[0]
            self.state['receipt'] = {k: accepted[k] for k in ('RequestId', 'ContentId')}
            self.state['stage'] = 'submitted'
        elif session and session.submission_started:
            self.state['stage'] = 'uncertain'
            self.state['uploads'] = session.uploaded
        else:
            self.state['stage'] = 'prepared'
        self.save('live_session_closed')
        if self.state['stage'] == 'submitted' and self.state.get('monitor', True):
            reconciled = self.reconcile()
            stream = output_stream or sys.stdout
            stream.write(json.dumps({'state': 'reconciled', 'result': reconciled}, ensure_ascii=False) + '\n')
            stream.flush()
            return 0 if reconciled['status'] == 'verified' else 1
        return result

    def reconcile(self, *, timeout=1800, interval=15):
        self.binding()
        if self.state['stage'] == 'failed' and self.state.get('result', {}).get('status') == 'partial':
            # Retry only status/readback for the same accepted request.
            self.state['stage'] = 'submitted'
        if self.state['stage'] in ('submitting', 'uncertain'):
            if not self.state.get('receipt') and self.state.get('uploads'):
                self.state['receipt'] = {'RequestId': self.state['uploads'][0]['contentId']}
            require(self.state.get('receipt'), 'Submission outcome is unknown; no known request or upload to reconcile')
            self.state['stage'] = 'submitted'
        require(self.state['stage'] in ('submitted', 'verified', 'failed'),
                'No confirmed request to monitor; reconcile uncertain submission without recreating')
        if self.state['stage'] in ('verified', 'failed'):
            return self.state.get('result', {'status': self.state['stage']})
        require(0 <= timeout <= 3600 and 1 <= interval <= 60, 'Invalid monitoring bounds')
        started = time.monotonic()
        while True:
            status = self.services.status(self.state['receipt']['RequestId'], self.directory / 'status-logs')
            logs = status.get('nonFsmErrorLogs', [])
            require(not any(log.get('sectionErrors') for log in logs),
                    'Error-detail collection is incomplete; resume monitoring the same request')
            overall = shared.report._overall_status(status.get('dataSets', []))
            self.state['lastStatus'] = overall
            self.save('status_observed')
            cancelled = any('CANCEL' in str(d.get('DataSetStatus', '')).upper() for d in status.get('dataSets', []))
            if (any(word in overall for word in ('Failed', 'Warning', 'Cancel')) or status.get('errorCount') or cancelled
                    or any(log.get('failedLines') or log.get('dataSetAllObjects') for log in logs)):
                loaded = sum(int(d.get('ObjectLoadedCount') or 0) for d in status.get('dataSets', []))
                failed = sum(int(d.get('ObjectErrorCount') or 0) for d in status.get('dataSets', []))
                self.state['stage'] = 'failed'
                self.state['result'] = {'status': 'partial' if loaded else 'cancelled' if cancelled else 'failed',
                    'requestId': self.state['receipt']['RequestId'], 'message': overall,
                    'loaded': loaded, 'failed': failed, 'automaticRetry': False}
                self.save('terminal_failure')
                if loaded:
                    try:
                        actual_rows = self.services.collection(API, {})
                        reconciled = []
                        for expected in self.state['prepared']['expected']:
                            candidates = [r for r in actual_rows if str(r['trainingSupplierId']) not in
                                self.state['prepared']['existingIds'] and r['trainingSupplierTitle'] == expected['trainingSupplierTitle']]
                            verified = len(candidates) == 1 and all(str(candidates[0].get(k, '')) == str(v)
                                for k, v in expected.items() if k != 'RestAction')
                            reconciled.append({'supplierName': expected['trainingSupplierTitle'],
                                'status': 'verified' if verified else 'unknown',
                                'supplierNumber': candidates[0]['trainingSupplierNumber'] if verified else None})
                        self.state['result']['suppliers'] = reconciled
                    except (ValueError, OSError, shared.loader.DataLoadError):
                        self.state['result']['readback'] = 'unverified; resume read-only reconciliation'
                    self.save('partial_load_reconciled')
                return self.state['result']
            if status.get('dataSets') and 'Succeeded' in overall:
                require(not any(int(d.get('ObjectErrorCount') or 0) for d in status['dataSets']),
                        'Terminal status contains failed objects')
                require(sum(int(d.get('ObjectLoadedCount') or 0) for d in status['dataSets']) ==
                        len(self.state['prepared']['expected']), 'Loaded count differs from approved rows')
                break
            if time.monotonic() - started >= timeout:
                return {'status': 'pending', 'requestId': self.state['receipt']['RequestId'], 'lastStatus': overall,
                        'automaticRetry': False}
            time.sleep(min(interval, max(0, timeout - (time.monotonic() - started))))
        rows = self.services.collection(API, {})
        results = list(self.state['prepared'].get('reused', []))
        for expected in self.state['prepared']['expected']:
            matches = [r for r in rows if str(r['trainingSupplierId']) not in self.state['prepared']['existingIds']
                       and r['trainingSupplierTitle'] == expected['trainingSupplierTitle']]
            require(len(matches) == 1, 'Created supplier readback is missing or ambiguous; never recreate automatically')
            actual = matches[0]
            require(all(str(actual.get(k, '')) == str(v) for k, v in expected.items() if k != 'RestAction'),
                    'Created supplier values differ from the approved source')
            results.append({k: actual.get(k) for k in (*supplier_search.DISPLAY_FIELDS, 'contactPersonId')})
        self.state.update(stage='verified', result={'status': 'verified', 'suppliers': results,
                           'loaded': len(self.state['prepared']['expected']), 'failed': 0,
                           'requestId': self.state['receipt']['RequestId'],
                           'relatedMaterialsPending': [{'rowId': r['id'], 'materials': r.get('materials', [])}
                               for r in self.state['request']['rows'] if r.get('materials')]})
        self.save('supplier_readback_verified')
        return self.state['result']


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--directory', type=Path, required=True)
    sub = parser.add_subparsers(dest='command', required=True)
    init = sub.add_parser('initialize')
    for arg in ('project', 'properties', 'private-runtime-root', 'request'):
        init.add_argument('--' + arg, type=Path, required=True)
    init.add_argument('--environment', required=True)
    init.add_argument('--target', required=True)
    update = sub.add_parser('update-request')
    inputs = update.add_mutually_exclusive_group(required=True)
    inputs.add_argument('--request', type=Path)
    inputs.add_argument('--input', type=Path, help='Completed friendly supplier workbook')
    for name in ('collect-prerequisites', 'generate-template', 'prepare', 'start-load-session'):
        stage = sub.add_parser(name)
        if name == 'start-load-session':
            stage.add_argument('--submit-only', action='store_true', help='Explicitly omit automatic read-only monitoring')
    delivery = sub.add_parser('record-template-delivery')
    delivery.add_argument('--message-ref', required=True)
    search = sub.add_parser('search-contact')
    search.add_argument('--row-id', required=True)
    search.add_argument('--query', required=True)
    search.add_argument('--offset', type=int, default=0)
    select = sub.add_parser('select-contact')
    select.add_argument('--row-id', required=True)
    select.add_argument('--person-id', required=True)
    reconcile = sub.add_parser('reconcile')
    reconcile.add_argument('--timeout', type=int, default=1800)
    args = parser.parse_args(argv)
    flow = None
    try:
        if args.command == 'initialize':
            initialize(args.directory, args.project, args.properties, args.environment, args.target,
                       read(args.request), args.private_runtime_root)
            result = {'status': 'initialized', 'directory': str(args.directory)}
        else:
            with shared.exclusive(args.directory):
                flow = Creation(args.directory)
                if args.command == 'start-load-session':
                    flow.state['monitor'] = not args.submit_only
                    return flow.start_session()
                if args.command == 'update-request':
                    if args.input:
                        result = flow.import_workbook(args.input)
                    else:
                        flow.update_request(read(args.request))
                        result = {'status': 'draft'}
                elif args.command == 'collect-prerequisites': result = flow.collect()
                elif args.command == 'generate-template': result = flow.generate_template()
                elif args.command == 'record-template-delivery': result = flow.record_delivery(args.message_ref)
                elif args.command == 'search-contact': result = flow.search_contact(args.row_id, args.query, args.offset)
                elif args.command == 'select-contact': result = flow.select_contact(args.row_id, args.person_id)
                elif args.command == 'prepare': result = flow.prepare()
                else: result = flow.reconcile(timeout=args.timeout)
        print(json.dumps(result, ensure_ascii=False))
        return 0
    except (ValueError, OSError, KeyError, TypeError, shared.loader.DataLoadError) as error:
        if flow is not None:
            # Retain stage and write uncertainty. Never turn this into retry
            # authority or persist raw provider bodies in project records.
            flow.state['failure'] = {'stage': args.command, 'failureClass':
                'auth_authz' if isinstance(error, sets.SetAccessBlocked) else
                'artifact_persistence' if isinstance(error, OSError) else
                'fusion_api' if isinstance(error, shared.loader.DataLoadError) else 'input_validation',
                'recommendedAction': 'Correct the failed prerequisite and resume without replaying a write'}
            if isinstance(error, sets.SetAccessBlocked):
                flow.state['failure']['recommendedAction'] = error.recovery['nextAction']
            try:
                flow.save('operation_blocked')
            except OSError:
                pass
        result = {'status': 'blocked', 'stage': args.command,
                  'message': str(error), 'automaticRetry': False}
        if isinstance(error, sets.SetAccessBlocked):
            result.update(error.recovery)
        print(json.dumps(result), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
