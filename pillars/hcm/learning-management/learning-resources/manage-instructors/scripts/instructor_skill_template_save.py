"""Explicit native template-create route, with live approval and full readback.

Never selected as an automatic Data Loader fallback. The caller must select this
route and present its own exact REST preview; loader approval is not transferable.
"""
import copy
from datetime import datetime, timezone
import json
from pathlib import Path
import secrets
import sys
import time

from instructor_vilt_contract import API, RESOURCE, CHILD, require, business_number, fingerprint
import instructor_skill_vilt_templates as meeting
import instructor_skill_vilt_user_validation as validation
import instructor_maintenance as instructors
import instructor_skill_vilt_batch as batch


def check_rest(node):
    attrs = {a['name']: a for a in node.get('attributes', [])}
    require(('create', 'POST') in {(a.get('name'), a.get('method'))
                                 for a in node.get('collection', {}).get('actions', [])},
            'Native template creation is not advertised')
    require(all(attrs.get(name, {}).get('updatable') is True
                and attrs[name].get('allowChanges') != 'never' for name in batch.TEMPLATE_FIELDS),
            'Native template fields are not writable')
    require(attrs.get('providerTemplateId', {}).get('hasDefaultValueExpression') is True,
            'Generated template identity is unverified')
    require(not any(a.get('inputRequired') is True and a['name'] not in meeting.WRITE_FIELDS
                    for a in attrs.values()), 'Additional mandatory template inputs are unsupported')


def prepare(services, value):
    value = meeting.normalize_request(value)
    request = value['vilt']
    validation_plan = validation.prepare(services, request)  # reads only
    parent, rows, association, before = services.template_rows(request['target'], request['associationId'])
    node = services.metadata().get('children', {}).get(CHILD, {}).get('children', {}).get(meeting.TEMPLATES, {})
    check_rest(node)
    require(parent['instructorNumber'] == validation_plan['body']['payload']['instructorNumber'],
            'Instructor changed during template preparation')
    _, account = services.resolve_account(request)
    require(account.get('status') == meeting.ACTIVE
            and str(association.get('providerAccountId')) == str(account['providerAccountId'])
            and association.get('instructorNumber') == parent['instructorNumber']
            and association.get('instructorProviderUserName') == request['instructorProviderUserName'],
            'Template must use the saved instructor, integration account and username')
    values = meeting.expected_values(value, validation_plan, association, before)
    snapshot = services.snapshot(parent['instructorNumber'], str(parent['instructorId']))
    return {'context': dict(services.context), 'method': 'POST',
            'path': batch.PATH,
            'body': batch.existing(parent['instructorNumber'], association['instructorProviderAccountNumber'], values),
            'expected': {key: values[key] for key in meeting.WRITE_FIELDS},
            'instructorNumber': parent['instructorNumber'],
            'associationNumber': association['instructorProviderAccountNumber'],
            'associationId': request['associationId'],
            'validationBinding': meeting.binding(validation_plan),
            'preserve': {'root': {k: v for k, v in snapshot['values'].items() if k in instructors.PRESERVE},
                         'dff': snapshot['dff'], 'associations': rows, 'templates': before}}


def preview_markdown(plan):
    association = ('New VILT account and meeting template in one batch part.' if plan.get('createAssociation')
                   else 'Existing VILT association: `' + plan['associationNumber'] + '`.')
    effect = ('Creates one VILT account with its nested meeting template. '
              if plan.get('createAssociation') else 'Creates one meeting template on the existing association. ')
    return ('## Save Instructor Meeting Template\n\n'
            + 'Environment: ' + plan['context']['environment'] + '\n\n'
            + 'Target: ' + plan['context']['target'] + '\n\n'
            + 'Route: Fusion REST batch (one approved create part).\n\n'
            + 'Instructor: `' + plan['instructorNumber'] + '`. ' + association + '\n\n'
            + 'Operation: POST `' + plan['path'] + '`\n\n```json\n'
            + json.dumps(plan['body'], indent=2) + '\n```\n\n'
            + effect + 'The instructor, DFF and existing VILT accounts/templates must remain unchanged. '
              'No automatic retry; completion requires independent readback.\n\n'
              'Do you approve this instructor VILT/template batch save?')


def readback(services, request, plan):
    parent, rows, association, after = services.template_rows(request['vilt']['target'], plan['associationId'])
    require(parent['instructorNumber'] == plan['instructorNumber']
            and association['instructorProviderAccountNumber'] == plan['associationNumber'],
            'Template readback parent changed; reconcile without replay')
    expected = {**plan.get('expected', plan['body']), 'instructorProviderAccountNumber': plan['associationNumber']}
    matched = meeting.verify_readback(expected, plan['preserve']['templates'], after)
    snapshot = services.snapshot(parent['instructorNumber'], str(parent['instructorId']))
    require(all(snapshot['values'].get(k) == v for k, v in plan['preserve']['root'].items())
            and snapshot['dff'] == plan['preserve']['dff'] and rows == plan['preserve']['associations'],
            'Instructor, DFF or VILT associations changed; reconcile without replay')
    return {'verified': True, 'template': matched, 'preservationVerified': True,
            'schedulingReadinessVerified': False}


def run_session(services, value, directory, *, recheck, stdin=None, stdout=None, clock=time.monotonic,
                normalizer=None, preparer=None, verifier=None):
    """Approval stays in this process. Journal dispatch before the one POST."""
    stdin, stdout = stdin or sys.stdin, stdout or sys.stdout
    normalizer, preparer, verifier = normalizer or meeting.normalize_request, preparer or prepare, verifier or readback
    value = copy.deepcopy(normalizer(value))
    directory = Path(directory)
    require(not directory.exists(), 'Use a new private template-save run; reconcile an existing attempt before retrying')
    recheck()
    plan = preparer(services, value)
    directory.mkdir(parents=True)
    journal = directory / 'template-save-attempt.json'
    # A readback contract is diagnostic data, never saved approval authority.
    (directory / 'template-save-readback.json').write_text(json.dumps({'request': value, 'plan': plan}, indent=2), encoding='utf-8')
    preview_id, started = secrets.token_hex(16), clock()

    def emit(event):
        print(json.dumps(event), file=stdout, flush=True)

    emit({'state': 'awaiting_approval', 'previewId': preview_id, 'markdown': preview_markdown(plan)})
    for line in stdin:
        if clock() - started >= 1800:
            emit({'state': 'expired', 'templateSaved': False}); return 2
        try:
            command = json.loads(line)
        except ValueError:
            command = None
        if command == {'command': 'cancel'}:
            emit({'state': 'cancelled'}); return 0
        if command != {'command': 'approve', 'previewId': preview_id}:
            emit({'state': 'awaiting_approval', 'error': 'Approve the current exact REST preview or cancel'}); continue
        recheck()
        require(preparer(services, value) == plan, 'Template target or preservation baseline changed; obtain a new preview')
        attempt = {'operation': 'create_vilt_with_template' if plan.get('createAssociation') else 'batch_template_create', 'target': plan['context']['target'],
                   'requestFingerprint': fingerprint(plan), 'status': 'dispatching',
                   'startedAt': datetime.now(timezone.utc).isoformat(), 'automaticRetry': False}
        with journal.open('x', encoding='utf-8') as handle:
            json.dump(attempt, handle, indent=2)
        phase = 'save'
        try:
            services.save_instructor_batch_once(plan['path'], plan['body'])
            phase = 'readback'
            result = verifier(services, value, plan)
        except Exception as error:
            attempt['status'] = 'failed_or_inconclusive'
            attempt['stage'] = phase
            attempt['failureClass'] = ('Fusion API' if getattr(error, 'http_status', None)
                                       or getattr(error, 'stage', None) == 'instructor-template-save'
                                       else 'transport/environment' if phase == 'save' else 'input validation')
            status = getattr(error, 'http_status', None)
            if type(status) is int and 100 <= status <= 599:
                attempt['httpStatus'] = status
            detail = getattr(error, 'response', None)
            if (isinstance(detail, dict) and set(detail) == {'oracleErrors'}
                    and isinstance(detail['oracleErrors'], list)):
                attempt['oracleErrors'] = detail['oracleErrors']
            attempt['completedAt'] = datetime.now(timezone.utc).isoformat()
            journal.write_text(json.dumps(attempt, indent=2), encoding='utf-8')
            emit({'state': 'blocked', 'templateSaved': None, 'outcomeUncertain': True,
                  'stage': phase, 'failureClass': attempt['failureClass'], 'automaticRetry': False,
                  **({'httpStatus': attempt['httpStatus']} if 'httpStatus' in attempt else {}),
                  **({'oracleErrors': attempt['oracleErrors']} if 'oracleErrors' in attempt else {}),
                  'message': 'Template save or readback failed; reconcile this attempt before any new POST'})
            return 2
        attempt.update(status='verified', completedAt=datetime.now(timezone.utc).isoformat(),
                       templateId=str(result['template']['providerTemplateId']))
        journal.write_text(json.dumps(attempt, indent=2), encoding='utf-8')
        emit({'state': 'success', 'templateSaved': True, 'automaticRetry': False, **result})
        return 0
    emit({'state': 'cancelled', 'message': 'Input closed; no template submitted'})
    return 0
