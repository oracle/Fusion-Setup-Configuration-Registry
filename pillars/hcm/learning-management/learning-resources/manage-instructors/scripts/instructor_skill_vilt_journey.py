"""Private, local instructor journey coordination. No authentication or Fusion writes.

Progress is diagnostic evidence, never authority to skip an adapter's live checks
or exact approval. Keep one state file per instructor journey outside the repo.
"""
import argparse
import copy
import json
import os
from pathlib import Path
import tempfile
import time
import sys
from urllib.parse import urlsplit
from uuid import uuid4

sys.path.append(str(Path(__file__).resolve().parents[2] / 'scripts'))
from instructor_vilt_contract import require, identifier, business_number, clean_text, fingerprint
import instructor_skill_vilt_templates as meeting

OPERATIONS = ('root', 'validation', 'association', 'template', 'association_template')
INTAKE = {'personId', 'trainingSupplierId', 'providerType', 'providerAccountId',
          'providerAccountNumber', 'instructorProviderUserName', 'instructorProviderAccountStatus'}


def initialize(context, intake):
    require(isinstance(context, dict) and set(context) == {'environment', 'target', 'principal'}, 'Select the exact target and operator')
    parsed = urlsplit(context['target'])
    require(parsed.scheme == 'https' and parsed.hostname and not parsed.username and not parsed.password
            and parsed.path in ('', '/') and not parsed.query and not parsed.fragment, 'Select an HTTPS origin')
    context = {key: clean_text(value, 500) for key, value in context.items()}
    context['target'] = context['target'].rstrip('/')
    require(isinstance(intake, dict) and set(intake) == INTAKE, 'Retain the exact person, supplier and VILT intake')
    intake = copy.deepcopy(intake)
    for key in ('personId', 'providerAccountId'):
        identifier(intake[key])
    if intake['trainingSupplierId'] is not None:
        identifier(intake['trainingSupplierId'])
    business_number(intake['providerAccountNumber'])
    for key in ('providerType', 'instructorProviderUserName', 'instructorProviderAccountStatus'):
        intake[key] = clean_text(intake[key], 100)
    return {'schemaVersion': 1, 'journeyId': str(uuid4()), 'revision': 0,
            'context': context, 'intake': intake, 'binding': fingerprint([context, intake]),
            'completed': {}, 'inflight': {}, 'catalog': None, 'selection': None,
            'validationPlan': None, 'templateOutcome': 'not_requested'}


def check(state, context):
    require(isinstance(state, dict) and state.get('schemaVersion') == 1 and state.get('context') == context,
            'Journey target or operator changed; retain answers but initialize and reconcile a new journey')
    normalized = initialize(context, state['intake'])
    require(state['binding'] == normalized['binding'], 'Journey identity changed; initialize and reconcile fresh evidence')
    require(isinstance(state['completed'], dict) and isinstance(state['inflight'], dict)
            and set(state['completed']) <= set(OPERATIONS) and set(state['inflight']) <= set(OPERATIONS), 'Invalid journey stages')


def next_step(state, context, *, clock=time.time, page=1):
    check(state, context)
    def result(stage, status, action, blocker=None, **extra):
        return {'journeyId': state['journeyId'], 'revision': state['revision'],
                'stage': stage, 'status': status, 'requiredAction': action, 'blocker': blocker,
                'executionAuthorized': False, 'automaticRetry': False,
                'schedulingReadinessVerified': False, **extra}
    if state['inflight']:
        operation = next(iter(state['inflight']))
        return result(operation, 'reconciliation_required', 'reconcile_existing_operation',
                      'An operation may have been dispatched; do not resubmit')
    done = state['completed']
    if {'root', 'validation', 'association', 'template'} <= set(done):
        return result('complete', 'complete', 'report_verified_results')
    if 'root' not in done:
        return result('root', 'pending', 'reconcile_root_or_prepare_exact_root_preview')
    if 'validation' not in done:
        return result('provider_validation', 'awaiting_approval', 'validate-user --retain-templates')
    if state['templateOutcome'] != 'available':
        return result('template_selection', 'pending', 'resolve_template_availability', state['templateOutcome'])
    try:
        meeting.choices(state['catalog'], clock=clock)
        if state['selection']:
            meeting.select(state['selection'], state['validationPlan'], clock=clock)
    except ValueError:
        return result('template_selection', 'pending', 'obtain_fresh_validation_preview', 'Template evidence expired or changed; new explicit approval required')
    dialogue = meeting.choices(state['catalog'], page, clock=clock)
    if not state['selection']:
        return result('template_selection', dialogue['state'],
                      'record_provider_default' if dialogue['state'] == 'auto_selected' else 'present_returned_templates',
                      meetingTemplateSelection=dialogue)
    if 'association' not in done:
        return result('association_template', 'awaiting_approval', 'start-vilt-template-save-session')
    if 'template' not in done:
        return result('template', 'awaiting_approval', 'start-template-save-session')
    return result('complete', 'complete', 'report_verified_results')


def begin(state, operation, reference, context):
    """Record dispatch intent before handing an approved operation to its adapter.

    A reference is an opaque local attempt ID, never a preview/approval token.
    """
    step = next_step(state, context)
    allowed = {'root': 'root', 'provider_validation': 'validation', 'association_template': 'association_template', 'template': 'template'}
    renewal = operation == 'validation' and step['requiredAction'] == 'obtain_fresh_validation_preview'
    require(operation in OPERATIONS and (allowed.get(step['stage']) == operation or renewal)
            and step['status'] in ('pending', 'awaiting_approval'), 'Reconcile or complete the preceding stage first')
    updated = copy.deepcopy(state)
    updated['inflight'][operation] = clean_text(reference, 100)
    updated['revision'] += 1
    return updated


def expected_plan(state):
    root, item = state['completed']['root'], state['intake']
    from instructor_vilt_contract import API, RESOURCE, CHILD
    return {'context': state['context'], 'method': 'POST',
            'path': API + RESOURCE + '/' + root['instructorNumber'] + '/child/' + CHILD + '/action/validateProviderUser',
            'body': {'payload': {'instructorNumber': root['instructorNumber'],
                                'providerAccountNumber': item['providerAccountNumber'],
                                'instructorProviderUserName': item['instructorProviderUserName']}},
            'providerType': item['providerType'],
            'binding': fingerprint([root['instructorId'], item['personId'], item['providerAccountId']])}


def reconcile(state, operation, evidence, context, *, clock=time.time):
    """Consume selected adapter readbacks, not upload receipts or success badges.

    Callers supply a fresh adapter result and its request-bound context. This
    local result cannot replace any adapter prerequisite or authorization gate.
    """
    check(state, context)
    require(operation in OPERATIONS and isinstance(evidence, dict)
            and evidence.get('context') == context and evidence.get('binding') == state['binding'], 'Evidence belongs to another journey identity')
    require(not state['inflight'] or operation in state['inflight'], 'Reconcile the pending operation first')
    result = evidence['result']
    require(isinstance(result, dict), 'Use a structured adapter result')
    if operation == 'association_template':
        require(result.get('associationSaved') is True and result.get('verified') is True
                and result.get('preservationVerified') is True and 'validation' in state['completed']
                and {'association', 'template'} <= set(result)
                and state['selection'] and 'association' not in state['completed']
                and 'template' not in state['completed'], 'Use complete combined account/template readback')
        # Apply both readbacks to a private copy. A failing template check never
        # publishes a half-complete journey or authorizes an account replay.
        working = copy.deepcopy(state)
        working['inflight'].pop('association_template', None)
        working = reconcile(working, 'association', evidence, context, clock=clock)
        template_evidence = {**evidence, 'associationId': working['completed']['association']['id']}
        return reconcile(working, 'template', template_evidence, context, clock=clock)
    updated = copy.deepcopy(state)
    completed, intake = updated['completed'], state['intake']
    if operation == 'root':
        require(result.get('verified') is True and result.get('supplierMatches') is True
                and evidence.get('personId') == intake['personId']
                and evidence.get('trainingSupplierId') == intake['trainingSupplierId'], 'Use matching person/supplier root readback')
        root = result['profile']
        identifier(str(root['instructorId'])); business_number(root['instructorNumber'])
        require(root['instructorStatus'] == 'ORA_ACTIVE', 'An Active instructor is required')
        root = {key: str(root[key]) for key in ('instructorId', 'instructorNumber')}
        require('root' not in completed or completed['root'] == root, 'Root identity changed; do not reuse downstream evidence')
        completed['root'] = root
    else:
        require('root' in completed, 'Verify the instructor root first')
        plan = expected_plan(state)
        require(evidence.get('plan') == plan, 'Evidence target, instructor, account or username differs')
        if operation == 'validation':
            require('template' not in completed, 'Template journey is already complete; do not replay validation')
            require(result.get('providerUserValidated') is True and result.get('state') == 'success'
                    and result.get('validationPlanFingerprint') == fingerprint(plan), 'Use successful exact provider-validation evidence')
            outcome = result.get('meetingTemplateOutcome')
            require(outcome in ('available', 'empty', 'mapping_failed', 'persistence_failed'), 'Template outcome must be explicit')
            catalog = evidence.get('catalog')
            if outcome == 'available':
                require(catalog and catalog['binding'] == meeting.binding(plan), 'Template catalog belongs to another validation')
                # A late receipt can preserve acceptance without refreshing its
                # catalog lease. next_step still blocks new work on expiry.
                dialogue = meeting.choices(catalog, clock=lambda: catalog['observedAt'])
                require(dialogue['totalCandidates'] > 0, 'Available templates require a nonempty catalog')
            else:
                require(catalog is None, 'Unexpected catalog for unavailable templates')
            observed = {'planFingerprint': fingerprint(plan), 'validatedAt': result['validatedAt'],
                        'templateOutcome': outcome, 'catalogFingerprint': fingerprint(catalog)}
            if completed.get('validation') != observed:
                # New validation invalidates the old choice, not successful account/root work.
                selection = None
                if catalog and 0 <= clock() - catalog['observedAt'] <= 3600:
                    selection = meeting.automatic_selection(catalog, clock=clock)
                updated.update(catalog=copy.deepcopy(catalog), selection=selection, validationPlan=plan, templateOutcome=outcome)
                completed['validation'] = observed
        elif operation == 'association':
            require(result.get('verified') is True and result.get('preservationVerified') is True, 'Use verified association and preservation readback')
            row = result['association']
            require(row.get('instructorNumber') == completed['root']['instructorNumber']
                    and str(row.get('providerAccountId')) == intake['providerAccountId']
                    and row.get('instructorProviderUserName') == intake['instructorProviderUserName']
                    and row.get('instructorProviderAccountStatus') == intake['instructorProviderAccountStatus'], 'Association does not match retained intake')
            identifier(str(row['instructorProviderAccountId']))
            association = {'id': str(row['instructorProviderAccountId']),
                           'number': business_number(row['instructorProviderAccountNumber'])}
            require('association' not in completed or completed['association'] == association,
                    'Association identity changed; reconcile downstream work in a new journey')
            completed['association'] = association
        else:
            require('association' in completed and state['selection'], 'Verify the account and select a template first')
            # Readback reconciles an existing write; expiry must not force a
            # second POST. Verify the original bound selection structurally.
            selected = meeting.select(state['selection'], plan,
                                      clock=lambda: state['selection']['page']['observedAt'])
            require(result.get('verified') is True and result.get('preservationVerified') is True
                    and evidence.get('associationId') == completed['association']['id'], 'Use matching template preservation readback')
            row = result['template']
            require(all(row.get(key) == selected[key] for key in ('templateId', 'providerTemplateType'))
                    and row.get('providerTemplateStatus') == meeting.ACTIVE, 'Saved template differs from selection')
            identifier(str(row['providerTemplateId']))
            completed['template'] = {'id': str(row['providerTemplateId']), 'templateId': row['templateId']}
    updated['inflight'].pop(operation, None)
    updated['revision'] += 1
    return updated


def choose(state, context, version, label, *, clock=time.time):
    require(next_step(state, context, clock=clock)['status'] in {'selection_required', 'auto_selected'}, 'No current template selection is pending')
    proof = {'page': state['catalog'], 'version': version, 'label': label}
    meeting.select(proof, state['validationPlan'], clock=clock)
    updated = copy.deepcopy(state)
    updated['selection'] = proof
    updated['revision'] += 1
    return updated


def save(path, state, *, expected_revision=None):
    """Atomic replace plus an exclusive per-journey lock; no shared singleton."""
    path = Path(path)
    lock = path.with_suffix(path.suffix + '.lock')
    acquired = False
    try:
        with lock.open('x'):
            acquired = True
            if expected_revision is None:
                require(not path.exists(), 'Journey exists; inspect and reconcile it')
            else:
                require(json.loads(path.read_text(encoding='utf-8'))['revision'] == expected_revision,
                        'Journey changed; read the current revision before updating')
            temporary = None
            try:
                with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, delete=False) as stream:
                    temporary = Path(stream.name)
                    json.dump(state, stream, ensure_ascii=False, indent=2)
                    stream.flush(); os.fsync(stream.fileno())
                os.replace(temporary, path)
            finally:
                if temporary is not None:
                    temporary.unlink(missing_ok=True)
    finally:
        if acquired:
            lock.unlink()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('initialize', 'next', 'begin', 'reconcile', 'select'))
    parser.add_argument('--state', type=Path, required=True)
    parser.add_argument('--input', type=Path)
    parser.add_argument('--private-runtime-root', type=Path, required=True)
    parser.add_argument('--project', type=Path, required=True)
    for name in ('environment', 'target', 'principal'):
        parser.add_argument('--' + name, required=True)
    parser.add_argument('--operation', choices=OPERATIONS)
    parser.add_argument('--reference')
    parser.add_argument('--version')
    parser.add_argument('--label')
    parser.add_argument('--page', type=int, default=1)
    args = parser.parse_args(argv)
    try:
        from bulk_update_workflow import private_path
        path = private_path(args.state, args.private_runtime_root, args.project)
        context = {key: getattr(args, key) for key in ('environment', 'target', 'principal')}
        value = None
        if args.input:
            source = private_path(args.input, args.private_runtime_root, args.project)
            value = json.loads(source.read_text(encoding='utf-8'))
        if args.command == 'initialize':
            state = initialize(context, value)
            save(path, state)
        else:
            state = json.loads(path.read_text(encoding='utf-8'))
            check(state, context)
            revision = state['revision']
            if args.command == 'begin': state = begin(state, args.operation, args.reference, context)
            elif args.command == 'reconcile': state = reconcile(state, args.operation, value, context)
            elif args.command == 'select': state = choose(state, context, args.version, args.label)
            if args.command != 'next': save(path, state, expected_revision=revision)
        print(json.dumps(next_step(state, context, page=args.page), ensure_ascii=False, indent=2))
        return 0
    except (ValueError, KeyError, TypeError, OSError):
        print(json.dumps({'status': 'blocked', 'failure_class': 'input_or_artifact',
                          'message': 'Journey input, identity or private evidence is invalid; reconcile without replay.',
                          'executionAuthorized': False, 'automaticRetry': False}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
