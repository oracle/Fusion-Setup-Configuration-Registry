"""Generate Event text through Fusion AI; retain originals until explicit review.

The caller persists the journal before submission and after every state change.
This module never submits a Learning Event or grants data-load approval.
"""
from copy import deepcopy
import hashlib
import json
import re
import time

from event_generation_client import AGENT
FIELDS = {'Summary': ('learningItemShortDescription', 'summary', 255),
          'Learning Objective': ('learningItemObjective', 'learningObjective', 500),
          'Description': ('learningItemLongDescription', 'description', None),
          'Ideal Learner': ('learningItemIdealLearner', 'idealLearner', 500)}
TYPES = {'ORA_IN_PERSON': 'In-Person', 'ORA_WEBINAR': 'Webinar',
         'ORA_BLENDED_LEARNING': 'Blended Learning', 'WLF_CUSTOM': 'Custom Learning Type'}


def selected_fields(value):
    if value in (None, ''):
        return []
    if value == 'All descriptive fields':
        return list(FIELDS)
    if not isinstance(value, (str, list, tuple)):
        raise ValueError('EVT-GENERATE: field selection must be a name or list of names')
    fields = [s.strip() for s in value.split(',')] if isinstance(value, str) else list(value)
    if not fields or any(f not in FIELDS for f in fields) or len(set(fields)) != len(fields):
        raise ValueError('EVT-GENERATE: select Summary, Learning Objective, Description or Ideal Learner')
    return fields


def context(state):
    event = state.get('inputs', {}).get('event', {})
    answers = state.get('event_details', {})
    values = {label: answers.get(label, state.get(label, event.get(attr, '')))
              for label, (attr, _, _) in FIELDS.items()}
    values = {label: '' if value is None else value for label, value in values.items()}
    return {'title': state.get('title', state.get('Title', event.get('learningItemTitle'))),
            'type': state.get('event_type', event.get('learningItemType')), 'values': values,
            'topic': state.get('generation_topic', '')}


def _fingerprint(state):
    return hashlib.sha256(json.dumps({'context': context(state),
        'binding': state.get('generation_binding'), 'ui_locale': state.get('ui_locale'),
        'fields': state.get('event_generation', {}).get('fields')}, sort_keys=True).encode()).hexdigest()


def request(state, fields):
    result = deepcopy(state)
    existing = result.get('event_generation', {})
    if existing.get('phase') in ('submitting', 'running', 'unknown', 'review'):
        raise ValueError('EVT-GENERATE: resume or review the existing generation first')
    fields = selected_fields(fields)
    if not fields:
        raise ValueError('EVT-GENERATE: select at least one field')
    if existing:
        result.setdefault('generation_history', []).append(deepcopy(existing))
    result['event_generation'] = {'phase': 'requested', 'fields': fields}
    return result


def next_step(state):
    job = state.get('event_generation', {})
    phase = job.get('phase')
    if phase in (None, 'accepted', 'rejected'):
        return []
    if phase == 'requested':
        current = context(state)
        if not current['title']:
            return [{'key': 'title', 'question': 'Provide an event title or descriptive topic for Generate.'}]
        if current['type'] not in TYPES:
            return [{'key': 'event_type', 'question': 'Which event format should Generate use?',
                     'options': list(TYPES.values()), 'values': list(TYPES)}]
        return [{'key': 'event_generation.run', 'state': 'action_required',
                 'question': 'Generate the selected descriptive fields using Fusion AI, then show the suggestions for review.'}]
    if phase == 'review':
        return [{'key': 'event_generation.review', 'question': 'Review the generated suggestions before using them.',
                 'originals': deepcopy(job['originals']), 'suggestions': deepcopy(job['suggestions']),
                 'options': ['Accept', 'Edit', 'Reject']}]
    if phase == 'running':
        return [{'key': 'event_generation.resume', 'state': 'action_required',
                 'question': 'Resume status checks for the existing AI job, or keep manual/original text. Do not submit Generate again.',
                 'options': ['Resume status check', 'Enter manually', 'Keep original text']}]
    return [{'key': 'event_generation.reconcile', 'state': 'blocked',
             'question': 'Generation did not complete reliably. Keep manual/original text or reconcile the saved AI job before requesting generation again.',
             'options': ['Enter manually', 'Keep original text']}]


def _qualify(fields, qualified):
    for label in fields:
        meta = qualified.get(label, {})
        if (meta.get('attribute') != FIELDS[label][0]
                or meta.get('hidden') is True or meta.get('readonly') is True):
            raise ValueError(f'EVT-GENERATE: {label} needs current writable Describe and registration')


def collect(state, client, qualified, save, *, sleep=time.sleep, max_polls=40):
    """One explicit request => at most one POST. Resume running jobs with GET only."""
    result = deepcopy(state)
    job = result.get('event_generation', {})
    if job.get('phase') not in ('requested', 'running'):
        raise ValueError('EVT-GENERATE: generation is not ready to submit or resume')
    if not callable(save) or type(max_polls) is not int or not 1 <= max_polls <= 40:
        raise ValueError('EVT-GENERATE: durable save callback and 1..40 status checks required')
    fields = selected_fields(job['fields'])
    _qualify(fields, qualified)
    binding = result.get('generation_binding', {})
    if (not binding.get('principal') or not binding.get('environment')
            or client.service != 'fusion-ai' or binding.get('host') != client.host
            or binding['environment'] != client.environment):
        raise ValueError('EVT-GENERATE: current Fusion AI client/environment/principal binding required')
    current = context(result)
    if (not isinstance(current['title'], str) or not current['title'].strip()
            or current['type'] not in TYPES or result.get('ui_locale') not in ('en', 'fr', 'es')):
        raise ValueError('EVT-GENERATE: title, explicit supported event format and supported UI locale required')
    if any(not isinstance(v, str) for v in current['values'].values()):
        raise ValueError('EVT-GENERATE: descriptive context must be text')
    if not isinstance(current['topic'], str):
        raise ValueError('EVT-GENERATE: topic context must be text')
    if job['phase'] == 'requested':
        description = current['values']['Description']
        if current['topic'].strip():
            description = '\n\n'.join(v for v in (description, current['topic'].strip()) if v)
        params = {'LearningType': TYPES[current['type']], 'Title': current['title'],
                  'triggerType': 'REST', 'Summary': current['values']['Summary'],
                  'Description': description,
                  'IdealLearner': current['values']['Ideal Learner'],
                  'LearningObjective': current['values']['Learning Objective']}
        job.update(phase='submitting', input_fingerprint=_fingerprint(result),
                   originals={f: current['values'][f] for f in fields}, parameters=params,
                   source_context=deepcopy(current['values']))
        save(deepcopy(result))  # If persistence fails here, never make the POST.
        try:
            response = client.invoke(AGENT, params)
            job_id = response.get('jobId')
            if (str(response.get('status', '')).upper() != 'RUNNING'
                    or not isinstance(job_id, str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,200}', job_id)):
                raise ValueError('Unexpected submission response')
            job.update(phase='running', job_id=job_id)
        except Exception as error:
            job.update(phase='unknown', failure_class='fusion_api', error_type=type(error).__name__)
            save(deepcopy(result))
            return result
        save(deepcopy(result))
    if job.get('input_fingerprint') != _fingerprint(result):
        raise ValueError('EVT-GENERATE: context changed; reconcile the previous job before reuse')
    for _ in range(max_polls):
        sleep(1)
        try:
            response = client.status(AGENT, job['job_id'])
            status = str(response.get('status', '')).upper()
            job['last_status'] = status
            if status == 'COMPLETE':
                output = json.loads(response['output'])['result']
                suggestions = {f: output[FIELDS[f][1]] for f in fields}
                _validate(suggestions, qualified)
                job.update(phase='review', suggestions=suggestions)
                job.pop('failure_class', None)
                job.pop('error_type', None)
                save(deepcopy(result))
                return result
            if status not in ('RUNNING', 'PENDING', 'QUEUED'):
                job.update(phase='failed', failure_class='process_failed')
                save(deepcopy(result))
                return result
        except Exception as error:
            # Preserve a known job for status-only recovery, including auth failure.
            job.update(failure_class='fusion_api', error_type=type(error).__name__)
            if job.get('last_status') == 'COMPLETE':
                job['phase'] = 'invalid_output'
            save(deepcopy(result))
            return result
    job['failure_class'] = 'process_timeout'
    save(deepcopy(result))
    return result


def dismiss(state):
    """Keep manual/original text. This does not cancel or retry the remote AI job."""
    result = deepcopy(state)
    job = result.get('event_generation', {})
    if not job or job.get('phase') in ('accepted', 'rejected'):
        raise ValueError('EVT-GENERATE: no pending generation to dismiss')
    job.update(dismissed_phase=job['phase'], phase='rejected')
    return result


def _validate(values, qualified):
    _qualify(list(values), qualified)
    for label, value in values.items():
        limits = [n for n in (FIELDS[label][2], qualified[label].get('maxLength')) if n is not None]
        limit = min(int(n) for n in limits) if limits else None
        if not isinstance(value, str) or not value.strip() or limit and len(value) > limit:
            raise ValueError(f'EVT-GENERATE: invalid or over-length {label}')


def review(state, choice, qualified, *, edits=None):
    result = deepcopy(state)
    job = result.get('event_generation', {})
    if job.get('phase') != 'review' or choice not in ('Accept', 'Edit', 'Reject'):
        raise ValueError('EVT-GENERATE: a completed proposal and explicit review choice required')
    if choice == 'Reject':
        job['phase'] = 'rejected'
        return result
    if job['input_fingerprint'] != _fingerprint(result):
        raise ValueError('EVT-GENERATE: context changed after generation; do not overwrite newer answers')
    values = deepcopy(job['suggestions'])
    if choice == 'Edit':
        if not edits or set(edits) - set(values):
            raise ValueError('EVT-GENERATE: edits must address selected generated fields')
        values.update(edits)
    elif edits is not None:
        raise ValueError('EVT-GENERATE: select Edit to change suggestions')
    _qualify(list(values), qualified)
    _validate(values, qualified)
    for label, value in values.items():
        result.setdefault('event_details', {})[label] = value
        if 'inputs' in result and 'event' in result['inputs']:
            result['inputs']['event'][FIELDS[label][0]] = value
    result['event_details_skipped'] = [f for f in result.get('event_details_skipped', []) if f not in values]
    job.update(phase='accepted', accepted=values)
    return result


def apply_to_row(row, state):
    """Return the reviewed business row; generation intent never becomes wire text."""
    job = state.get('event_generation', {})
    if job.get('phase') != 'accepted' or row.get('Title') != context(state)['title']:
        raise ValueError('EVT-GENERATE: accepted suggestions for this Event title required')
    if selected_fields(row.get('Generate Fields')) != job['fields']:
        raise ValueError('EVT-GENERATE: workbook generation selection changed')
    for label, key in [('Summary', 'Summary'), ('Description', 'Description'),
                       ('Ideal Learner', 'IdealLearner'), ('Learning Objective', 'LearningObjective')]:
        original = job.get('source_context', {}).get(label, job['parameters'][key])
        if (row.get(label) or '') != original:
            raise ValueError('EVT-GENERATE: workbook context changed after generation')
    result = deepcopy(row)
    result.update(job['accepted'])
    result['Generate Fields'] = ''
    return result


def core_client(properties, **options):
    from event_generation_client import FusionAIClient
    return FusionAIClient(properties, **options)


def generate(state, properties, qualified, save, *, client_options=None, **poll_options):
    """Workflow entry point, including a recoverable missing-configuration result."""
    if not callable(save) or state.get('event_generation', {}).get('phase') not in ('requested', 'running'):
        raise ValueError('EVT-GENERATE: a requested/running job and durable save callback required')
    try:
        client = core_client(properties, **(client_options or {}))
    except Exception as error:
        result = deepcopy(state)
        job = result['event_generation']
        # Preserve running jobs for status-only recovery when configuration is repaired.
        if job['phase'] == 'requested':
            job['phase'] = 'failed'
        job.update(failure_class='auth_authz', error_type=type(error).__name__)
        save(deepcopy(result))
        return result
    return collect(state, client, qualified, save, **poll_options)
