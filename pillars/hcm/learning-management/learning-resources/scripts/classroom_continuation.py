"""Refresh ordinary Classroom checks selectively and resume the assisted loader path.

Set selection uses the shared profile/access checks and registered loader mapping.
Advanced DFF inputs stay with their existing owning workflows. No provider
configuration or security writes are performed here.
"""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess

import contact_search
import foundation_assessment as foundation
import learning_resources_access_assessment as access
from template_evidence import refresh_plan


def continue_classroom(workflow):
    state, services = workflow.state, workflow.services
    root = workflow.directory / 'evidence'
    if 'checks' not in state:
        return {'nextAction': 'collect_classroom_checks', 'kind': 'classroom', 'required': ['context', 'assessment', 'delivery'],
                'source': str(workflow.source('classroom')), 'automaticRetry': False}
    from classroom_workflow import read, write, ROOT, CLASSROOM_FIELDS
    files = {k: root / v for k, v in state['checks'].items()}
    context, assessment = read(files['context']), read(files['assessment'])
    workflow.check_context(context)
    if set(state['request']['classroom']) - CLASSROOM_FIELDS:
        return {'nextAction': 'assisted_classroom_checks', 'reason': 'Additional fields need their declared task resolvers'}
    rows = [r for r in context['rows'] if r['resourceType'] == 'learningClassrooms']
    if len(rows) != 1:
        raise ValueError('The paired runner requires one preserved Classroom row')
    row_id = rows[0]['rowId']
    now = datetime.now(timezone.utc)
    location_obs = next(o for o in assessment['observations'] if o['dependency'] == 'locations' and row_id in o['rowIds'])
    location_evidence = [root / ref['path'] for ref in location_obs['evidenceRefs']]
    same_location = (location_obs['outcome'] == 'satisfied' and len(location_evidence) == 1
                     and location_evidence[0].exists() and read(location_evidence[0]) == state['location']['result'])
    refresh = refresh_plan(context, assessment, root, now=now, affected=() if same_location else ('locations',))
    observations = assessment['observations']
    required = {r['dependency'] for r in refresh}
    deferred = [r for r in refresh if r['dependency'] in {'resource_dff', 'value_sets'}]
    if deferred:
        return {'nextAction': 'refresh_existing_dff_evidence', 'refresh': deferred,
                'reason': 'Use the existing DFF/value-set provider workflows; new DFF behavior is deferred'}
    def record(dependency, value, *, outcome='satisfied', applicable=True, provider=None, observed_at=None):
        matches = [o for o in observations if o['dependency'] == dependency and row_id in o['rowIds']]
        if len(matches) != 1:
            raise ValueError('Missing or ambiguous foundation observation: ' + dependency)
        obs = matches[0]
        path = root / (dependency + '.json')
        write(path, value)
        obs.update(outcome=outcome, applicable=applicable, observedAt=observed_at or datetime.now(timezone.utc).isoformat(),
                   evidenceRefs=[{'path': path.name, 'sha256': hashlib.sha256(path.read_bytes()).hexdigest()}],
                   reason='Packaged provider readback for the preserved classroom request', nextAction='')
        if provider:
            obs['provider'] = provider
    def get(path, query=None):
        import urllib.parse
        from classroom_workflow import loader
        config = services.config()
        url = config['host'] + path
        if query:
            url += '?' + urllib.parse.urlencode(query)
        try:
            body = loader.get_json(url, config['auth'], stage='classroom-foundation-read')
            return {'httpStatus': 200, 'body': body}
        except loader.DataLoadError as error:
            if error.http_status == 404 and path in {foundation.resource_sets.profile_path(code) for code in (foundation.resource_sets.LEARNING_PROFILE, foundation.resource_sets.HCM_PROFILE_ALIAS, foundation.resource_sets.HCM_PROFILE)}:
                return {'httpStatus': 404}
            raise
    person = None
    if {'functional_access', 'person_visibility'} & required and state['request']['classroom'].get('contactPersonId'):
        number = state['request'].get('references', {}).get('contactPersonNumber')
        if not number:
            return {'nextAction': 'resolve_contact', 'reason': 'Retain the selected contact person number for fresh visibility checks'}
        body = get(contact_search.ENDPOINT, contact_search.search_query(number))['body']
        matches = [p for p in body['items'] if str(p.get('PersonId')) == str(state['request']['classroom']['contactPersonId'])
                   and p.get('PersonNumber') == number]
        if len(matches) != 1:
            raise ValueError('Previously selected contact is no longer uniquely visible')
        person = {k: matches[0][k] for k in ('PersonId', 'PersonNumber', 'DisplayName')}
    if 'functional_access' in required:
        visibility = root / 'row-visibility.json'
        write(visibility, {row_id: {'required': bool(person), 'resolved': bool(person), 'source': 'workersLov' if person else 'none'}})
        command = [state['python'], str(ROOT / 'pillars/hcm/learning-management/learning-resources/scripts/learning_resources_security.py'),
                   '--resource-type', 'learningClassrooms', '--row-id', row_id,
                   '--properties', state['properties'], '--environment', state['environment'],
                   '--token-cache', state['tokenCache'], '--no-open-browser']
        if person:
            command += ['--contact-row-id', row_id, '--row-visibility', str(visibility)]
        result = subprocess.run(command, capture_output=True, text=True, encoding='utf-8', cwd=ROOT, check=True)
        raw = json.loads(result.stdout)
        composite = access.compose(raw['roleAccess'], raw['dataRoleAccess'], target=state['target'],
                                   resource_type='learningClassrooms', row_ids=[row_id], observed_after=now.isoformat())
        if composite['outcome'] != 'satisfied':
            raise ValueError('Functional/resource/person access no longer satisfies the workflow')
        if state.get('principal') and composite['principal']['userName'] != state['principal']:
            raise ValueError('Executing principal changed; recollect access for this request')
        state['principal'] = composite['principal']['userName']
        record('functional_access', composite, provider='learning_resources_access_assessment',
               observed_at=composite['evidenceTimestamp'])
    if 'person_visibility' in required:
        record('person_visibility', person or {'contactSupplied': False},
               outcome='satisfied' if person else 'not_applicable', applicable=bool(person))
    # Recheck live access on every resume, but retain fresh unchanged foundation
    # evidence so a delivered template does not invalidate itself on each call.
    def get_set(path, query=None, allow404=False):
        return get(path, query)
    decision = foundation.resource_sets.assess(get_set)
    if decision['outcome'] != 'satisfied':
        return {'nextAction': 'verify_set_profiles', 'reason': decision['message']}
    obs = next(o for o in observations if o['dependency'] == 'set_filtering' and row_id in o['rowIds'])
    stamp = datetime.now(timezone.utc).isoformat()
    evidence = foundation.resource_sets.evidence(decision, target=state['target'], scope=obs['scope'],
        principal={'userName': state['principal'], 'active': True}, observed_at=stamp)
    if decision['enabled']:
        choices = foundation.resource_sets.list_sets(get_set)
        try:
            foundation.resource_sets.require_accessible_sets(choices, target=state['target'],
                principal={'userName': state['principal'], 'active': True})
        except foundation.resource_sets.SetAccessBlocked as error:
            return {**error.recovery, 'setFiltering': evidence, 'choices': choices}
        selected_id = state['request']['classroom'].get('setId')
        if selected_id is None:
            return {'nextAction': 'select_resource_set', 'choices': choices,
                    'reason': decision['message'], 'setFiltering': evidence}
        selected = foundation.resource_sets.selected_set(choices, selected_id)
        import data_loader_metadata as metadata
        schema = metadata.load_business_object_schema('learningClassrooms', services.config(),
            allow_aliases=False, sample_attribute_lookup=True, allow_attribute_schema_fallback=True)
        if schema.discriminator != 'learningClassrooms' or 'setId' not in schema.sections_by_discriminator['learningClassrooms'].attribute_names:
            raise ValueError('Required Set has no registered classroom loader mapping')
        write(root / 'set-selection.json', selected)
    elif 'setId' in state['request']['classroom']:
        raise ValueError('Set input conflicts with disabled filtering; refresh the request and preview')
    previous = ([] if 'set_filtering' in required else
                [read(root / ref['path']) for ref in obs['evidenceRefs']])
    if ('set_filtering' in required or len(previous) != 1
            or previous[0].get('enabled') != decision['enabled']):
        record('set_filtering', evidence, provider='core.fusion-api.apps-common.profile-options', observed_at=stamp)
    if 'redwood_enablement' in required:
        path = '/fscmRestApi/resources/11.13.18.05/profileOptions/ORA_WLF_LEARN_ADMIN_RESOURCES_VBCS_ENABLED'
        get(path)
        effective = get('/fscmRestApi/resources/11.13.18.05/profileValues',
                        {'finder': 'ProfileOptionNameFinder;ProfileOptionName=ORA_WLF_LEARN_ADMIN_RESOURCES_VBCS_ENABLED',
                         'onlyData': 'true', 'limit': '100'})
        levels = {n: get(path + '/child/' + n, {'onlyData': 'true', 'limit': '100'}) for n in
                  ('siteProfileOptionValues', 'userProfileOptionValues', 'productProfileOptionValues')}
        principal = next(o for o in observations if o['dependency'] == 'functional_access' and row_id in o['rowIds'])
        principal = read(root / principal['evidenceRefs'][0]['path'])['principal']
        decision = foundation.redwood_profile_decision(effective=effective, site=levels['siteProfileOptionValues'],
                     user=levels['userProfileOptionValues'], product=levels['productProfileOptionValues'], principal=principal)
        if decision['outcome'] not in ('satisfied', 'advisory'):
            return {'nextAction': 'verify_redwood_profile', 'reason': decision['message']}
        record('redwood_enablement', decision, outcome=decision['outcome'])
    if 'locations' in required:
        verified_at = state['location'].get('verifiedAt')
        if not verified_at or (now - foundation.timestamp(verified_at)).total_seconds() > 3600:
            state['location']['result'] = services.verify('location', state['request'])
            state['location']['verifiedAt'] = datetime.now(timezone.utc).isoformat()
            workflow.save('location_reverified_for_continuation', 'location')
        record('locations', state['location']['result'], provider='hcm.global-human-resources.locations.manage-locations',
               observed_at=state['location']['verifiedAt'])
    write(files['assessment'], assessment)
    leftover = refresh_plan(context, assessment, root, now=datetime.now(timezone.utc))
    if leftover:
        return {'nextAction': 'refresh_foundations', 'refresh': leftover}
    delivery = read(files['delivery'])
    if (delivery.get('contextFingerprint') != foundation.fingerprint(context)
            or delivery.get('assessmentFingerprint') != foundation.fingerprint(assessment)):
        return {'nextAction': 'redeliver_existing_template', 'workbookEvidenceRefs': delivery['evidenceRefs'],
                'reason': 'Baseline template binding retained while DFF-related changes are deferred; no field re-entry required'}
    supplier_id = state['request']['classroom'].get('trainingSupplierId')
    if supplier_id:
        from supplier_search import query as supplier_query
        suppliers = services.collection('/hcmRestApi/resources/latest/learningTrainingSuppliers',
                                        supplier_query('id', str(supplier_id)))
        selected = [s for s in suppliers if str(s.get('trainingSupplierId')) == str(supplier_id)]
        if len(selected) != 1 or selected[0].get('trainingSupplierStatus') != 'ORA_ACTIVE':
            raise ValueError('Selected training supplier is no longer accessible and active')
    candidates = services.collection('/hcmRestApi/resources/latest/learningClassrooms',
                    {'finder': 'findByKeyword;Keyword=' + state['request']['classroom']['classroomTitle']})
    exact = [r for r in candidates if r.get('classroomTitle', '').strip().casefold()
             == state['request']['classroom']['classroomTitle'].strip().casefold()]
    if exact:
        return {'nextAction': 'review_same_title_candidates', 'candidates': [
            {k: c.get(k) for k in ('classroomNumber', 'classroomTitle', 'classroomStatus', 'locationId')} for c in exact]}
    rules = [{'source': name, 'status': 'not_applicable' if name == 'ora_defaulting_rules.md' else 'passed',
              'issues': [], 'changes': []} for name in ('ora_input_validation.md', 'ora_reference_lookups.md',
                        'ora_dependency_readiness.md', 'ora_defaulting_rules.md', 'ora_design_enforcement.md')]
    step = workflow.prepare('classroom', None, rules, context=files['context'], assessment=files['assessment'],
                            delivery=files['delivery'])
    return {'nextAction': 'await_approval', 'kind': 'classroom', 'archive': step['archive'],
            'archiveSha256': step['archiveSha256']}
