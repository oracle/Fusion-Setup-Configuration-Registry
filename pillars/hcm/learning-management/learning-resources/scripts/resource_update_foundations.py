"""Fresh GET-only prerequisites for Learning update discovery and changed rows.

Uses the packaged providers; no test-project paths, source rewriting or writes to
Fusion. Configurations this collector cannot verify remain blockers.
"""
import contextlib
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import urllib.parse

import bulk_resource_update as bulk
import foundation_assessment as foundation
import learning_resources_access_assessment as access
import learning_resources_security as security
import prerequisite_gate as gate
import learning_location_lookup
import learning_resource_sets as resource_sets

require = bulk.intake.require


def now():
    return datetime.now(timezone.utc).isoformat()


from resource_foundation_discovery import Providers, discover_prerequisites


def collect(flow, resource, row_id, directory, *, providers=None):
    """Collect evidence for an initialized child, using its exact request/run."""
    state, directory = flow.state, Path(directory)
    short = next(k for k, v in bulk.RESOURCE_NAMES.items() if v == resource)
    changes = state['request'].get('changes', {})
    visibility = None
    # Resolve the retained instructor, or the actual requested contact, through existing providers.
    if short == 'instructor':
        if changes.get('status', {}).get('value') == 'ORA_INACTIVE':
            flow.services.person_visibility(state['baseline']['values']['personId'], require_active=False)
        else:
            flow.services.person_visibility(state['baseline']['values']['personId'])
        visibility = {row_id: {'resolved': True, 'source': 'workersLov'}}
    elif ('contact' in changes or 'contactPersonId' in changes):
        if short == 'supplier':
            person = flow.services.resolve_contact(changes['contact']['value'])
        else:
            number = state['request'].get('references', {}).get('contactPersonNumber')
            require(number, 'Retain the selected contact person number before collecting foundations')
            person = bulk.supplier.Services(state, flow.directory).resolve_contact(number)
            require(str(person['PersonId']) == str(changes['contactPersonId']), 'Selected contact identity changed')
        require(person.get('PersonNumber'), 'Requested contact is not uniquely visible')
        visibility = {row_id: {'resolved': True, 'source': 'workersLov'}}
    provider, cutoff, records = discover_prerequisites(state, resource, row_id, directory,
        providers=providers, visibility=visibility)
    def save(name, value):
        records[name] = value
        bulk.shared.write(directory / (name + '.json'), value)
        return value
    def ref(name):
        return {'path': name + '.json', 'sha256': hashlib.sha256((directory / (name + '.json')).read_bytes()).hexdigest()}
    requirements, observations = [], []
    def observe(dependency, outcome, owner, names, reason, scope=None, at=None):
        requirements.append({'dependency': dependency, 'scope': scope or state['environment'], 'mandatory': True})
        observations.append({'dependency': dependency, 'scope': scope or state['environment'], 'mandatory': True,
            'applicable': False if outcome == 'not_applicable' else None if outcome == 'unverified' else True,
            'provider': owner, 'target': state['target'], 'observedAt': at or now(), 'rowIds': [row_id],
            'evidenceRefs': [ref(name) for name in names], 'outcome': outcome, 'reason': reason,
            'nextAction': 'Complete the declared provider assessment' if outcome == 'unverified' else ''})
    observe('functional_access', 'satisfied', 'learning_resources_access_assessment', ['access'],
            'Fresh access for the exact update row', 'learning-resource-management', records['access']['evidenceTimestamp'])
    decision = records['redwood-decision']
    observe('redwood_enablement', decision['outcome'], 'core.fusion-api.apps-common.profile-options',
            ['redwood-decision'], decision['message'])
    set_refs = ['set-decision']
    if records['set-decision']['enabled']:
        values = state['baseline']['values']
        identifiers = {str(values[key]) for key in ('setId', 'SetId') if values.get(key) is not None}
        require(len(identifiers) == 1, 'Read the existing resource Set ID before preparing an update; never default or reassign it')
        choices = save('set-choices', resource_sets.list_sets(provider.get))
        save('set-selection', resource_sets.selected_set(choices, next(iter(identifiers))))
        set_refs += ['set-choices', 'set-selection']
    observe('set_filtering', 'satisfied', 'core.fusion-api.apps-common.profile-options',
            set_refs, records['set-decision']['message'], at=records['set-decision']['observedAt'])
    observe('resource_dff', 'satisfied', 'core.fusion-api.apps-common.descriptive-flexfields', ['describe'],
            'Optional DFF metadata verified; no DFF changes requested')
    require(not state['request'].get('dff'), 'DFF updates require their declared provider, not this collector')
    save('applicability', {'operation': 'update', 'changedFields': sorted(changes),
                          'contactReplacement': visibility is not None and short != 'instructor'})
    observe('value_sets', 'not_applicable', 'learning_resources_intake', ['applicability'], 'No DFF value changes')
    observe('person_visibility', 'satisfied' if visibility else 'not_applicable',
            'workersLov' if visibility else 'learning_resources_intake',
            ['row-visibility'] if visibility else ['applicability'],
            'Requested person visibility verified' if visibility else 'No contact replacement requested')
    if short == 'classroom':
        identifier = state['baseline']['values'].get('locationId')
        require(identifier, 'Existing classroom location is missing; resolve its declared readiness blocker')
        today = datetime.now(timezone.utc).date().isoformat()
        location = provider.get(learning_location_lookup.API,
            {'q': 'LocationId=' + str(identifier), 'onlyData': 'true', 'limit': 100})
        initial = location['body'].get('items', [])
        require(isinstance(initial, list) and len(initial) <= 1, 'Existing location lookup is ambiguous')
        if initial:
            # Preserve the existing update route when the LOV already supplies the set.
            parents = initial
            save('location-reference', location)
        else:
            parent = provider.get('/hcmRestApi/resources/11.13.18.05/locationsV2',
                {'q': 'LocationId=' + str(identifier), 'onlyData': 'true', 'limit': 100})
            save('location-reference', parent)
            parents = parent['body'].get('items', [])
            require(len(parents) == 1 and str(parents[0].get('LocationId')) == str(identifier),
                    'Read one selected HCM location and its reference set before LOV verification')
            location = provider.get(learning_location_lookup.API,
                {**learning_location_lookup.query(parents[0], today), 'onlyData': 'true', 'limit': 100})
        save('location', location)
        items = location['body'].get('items', [])
        learning_location_lookup.selected(items, parents[0], today)
        observe('locations', 'satisfied', 'hcm.global-human-resources.locations.manage-locations',
                ['location-reference', 'location'], 'Existing location verified in its own reference set without relocation')
    else:
        observe('locations', 'not_applicable', 'learning_resources_intake', ['applicability'], 'No location dependency')
    context = {'schemaVersion': 1, 'runId': state['runId'], 'target': state['target'],
        'requestFingerprint': foundation.fingerprint(state['request']), 'observedAfter': cutoff,
        'rows': [{'rowId': row_id, 'resourceType': resource, 'requirements': requirements}]}
    assessment = {k: context[k] for k in ('schemaVersion', 'runId', 'target', 'requestFingerprint')}
    assessment['observations'] = observations
    save('context', context)
    save('assessment', assessment)
    result = gate.check(context, assessment, directory, resource)
    require(foundation.evaluate(context, assessment, directory)['status'] == 'assessed',
            'Row prerequisites remain unresolved; inspect private evidence')
    require(result['status'] == 'passed', 'Foundation validation blocked; inspect private evidence')
    save('validation', result)
    return {'context': str(directory / 'context.json'), 'assessment': str(directory / 'assessment.json'),
            'evidenceRoot': str(directory)}
