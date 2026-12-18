"""Explicitly approved provider-user check; never uploads association data.

Uses the existing public-number contract shared with Learning Events. The
provider action may perform OAuth or write validation logs; it is not a GET.
"""
import json
from datetime import datetime, timezone
from pathlib import Path
import secrets
import sys
import time

from instructor_provider_user_validation_contract import validation_payload, evaluate_validation_response
from instructor_vilt_contract import API, RESOURCE, CHILD, normalize, require, fingerprint


def prepare(services, request):
    request = normalize(request)
    services.config()
    services.check_principal(services.state['principal'])
    parent, _ = services.associations(request['target'])
    require(parent.get('instructorStatus') == 'ORA_ACTIVE', 'An Active instructor is required')
    provider, account = services.resolve_account(request)
    require(provider['providerType'] in {'ORA_MSTEAMS', 'ORA_ZOOM'},
            'Provider user-validation contract is verified only for Teams and Zoom source')
    metadata = services.metadata()
    actions = metadata.get('children', {}).get(CHILD, {}).get('collection', {}).get('actions', [])
    actions = [a for a in actions if a.get('name') == 'validateProviderUser' and a.get('method') == 'POST']
    parameters = actions[0].get('parameters', []) if len(actions) == 1 else []
    require(len(parameters) == 1 and parameters[0].get('name') == 'payload'
            and parameters[0].get('type') == 'object', 'Target provider-validation action contract differs')
    body = validation_payload(parent['instructorNumber'], account['providerAccountNumber'],
                              request['instructorProviderUserName'])
    path = API + RESOURCE + '/' + parent['instructorNumber'] + '/child/' + CHILD + '/action/validateProviderUser'
    return {'context': dict(services.context), 'method': 'POST', 'path': path, 'body': body,
            'providerType': provider['providerType'],
            'binding': fingerprint([str(parent['instructorId']), str(parent['personId']), str(account['providerAccountId'])])}


def preview_markdown(plan):
    return ('## Provider User Validation\n\n'
            + 'Environment: ' + plan['context']['environment'] + '\n\n'
            + 'Target: ' + plan['context']['target'] + '\n\n'
            + 'Operation: POST `' + plan['path'] + '`\n\n'
            + '```json\n' + json.dumps(plan['body'], indent=2) + '\n```\n\n'
            + 'This action may perform provider OAuth and write validation logs. '
              'It does not create an instructor or save a VILT association. '
              'Provider acceptance does not prove that the username belongs to the HCM person.\n\n'
              'Do you want to validate this provider username?')


def run_session(services, request, directory, *, stdin=None, stdout=None, clock=time.monotonic, retain_templates=False):
    stdin, stdout = stdin or sys.stdin, stdout or sys.stdout
    directory = Path(directory)
    require(not directory.exists(), 'Use a new private validation run directory; do not replay an attempt')
    directory.mkdir(parents=True)
    journal = directory / 'provider-validation-attempt.json'
    plan = prepare(services, request)
    preview_id, started = secrets.token_hex(16), clock()

    def emit(value):
        print(json.dumps(value), file=stdout, flush=True)

    emit({'state': 'awaiting_approval', 'previewId': preview_id, 'markdown': preview_markdown(plan)})
    for line in stdin:
        if clock() - started >= 1800:
            emit({'state': 'expired', 'providerUserValidated': False}); return 2
        try:
            command = json.loads(line)
        except ValueError:
            emit({'state': 'awaiting_approval', 'error': 'Expected an approval or cancel JSON command'}); continue
        if command == {'command': 'cancel'}:
            emit({'state': 'cancelled'}); return 0
        if not isinstance(command, dict) or set(command) != {'command', 'previewId'} or command != {
                'command': 'approve', 'previewId': preview_id}:
            emit({'state': 'awaiting_approval', 'error': 'Approve the current exact preview or cancel'}); continue
        # Re-read references and metadata before consuming approval. No endpoint,
        # username, principal, provider or account change can reuse the preview.
        require(prepare(services, request) == plan, 'Validation target or inputs changed; obtain a new preview')
        attempt = {'operation': 'validateProviderUser', 'target': plan['context']['target'],
                   'requestFingerprint': fingerprint(plan), 'status': 'dispatching',
                   'startedAt': datetime.now(timezone.utc).isoformat(), 'automaticRetry': False}
        with journal.open('x', encoding='utf-8') as handle:
            json.dump(attempt, handle, indent=2)
        try:
            response = services.validate_user_once(plan['path'], plan['body'])
            counts = evaluate_validation_response(response)
        except Exception:
            # A timeout, denied action, error result or malformed response must
            # never become success or trigger an automatic second POST.
            attempt['status'] = 'failed_or_inconclusive'
            attempt['completedAt'] = datetime.now(timezone.utc).isoformat()
            journal.write_text(json.dumps(attempt, indent=2), encoding='utf-8')
            emit({'state': 'blocked', 'providerUserValidated': False, 'automaticRetry': False,
                  'message': 'Provider validation failed or is inconclusive; reconcile the attempt before retrying'})
            return 2
        attempt['status'] = 'provider_accepted'
        attempt['completedAt'] = datetime.now(timezone.utc).isoformat()
        journal.write_text(json.dumps(attempt, indent=2), encoding='utf-8')
        template_choices = None
        template_outcome = 'not_requested'
        if retain_templates:
            # Preserve only selectable API fields in private runtime. A response
            # mapping mismatch must not turn provider acceptance into rejection.
            from instructor_skill_vilt_templates import catalog, response_items, choices
            try:
                template_choices = catalog(response_items(response), plan)
                if not template_choices['items']:
                    template_outcome = 'empty'
                    template_choices = None
                else:
                    template_outcome = 'available'
            except (ValueError, KeyError, TypeError):
                template_outcome = 'mapping_failed'
                template_choices = None
            if template_choices is not None:
                try:
                    (directory / 'meeting-template-choices.json').write_text(
                        json.dumps(template_choices, indent=2), encoding='utf-8')
                except OSError:
                    template_outcome = 'persistence_failed'
                    template_choices = None
        emit({'state': 'success', 'providerUserValidated': True, 'identityOwnershipVerified': False,
              'associationSaved': False, 'schedulingReadinessVerified': False,
              'target': plan['context']['target'], 'environment': plan['context']['environment'],
              'requestFingerprint': fingerprint(normalize(request)),
              'validationPlanFingerprint': fingerprint(plan),
              'validatedAt': datetime.now(timezone.utc).isoformat(),
              'automaticRetry': False, **counts,
              **({'meetingTemplateChoicesAvailable': template_choices is not None,
                  'meetingTemplateOutcome': template_outcome} if retain_templates else {}),
              **({'meetingTemplateSelection': choices(template_choices)}
                 if template_choices is not None else {})})
        return 0
    emit({'state': 'cancelled', 'message': 'Input closed; no validation action submitted'})
    return 0
