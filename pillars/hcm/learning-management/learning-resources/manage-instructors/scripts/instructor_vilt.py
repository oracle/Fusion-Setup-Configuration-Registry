#!/usr/bin/env python3
"""VILT choices, Data Loader associations and separately approved user validation."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
from dataclasses import replace

AREA = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(AREA / 'scripts'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import instructor_workflow as reads
import instructor_maintenance as instructors
import instructor_validation as identity
import classroom_workflow as shared
import foundation_assessment as foundation
import instructor_business_template as templates
import related_materials as materials
import instructor_load_session as sessions

ROOT = reads.ROOT
from instructor_vilt_contract import (API, RESOURCE, CHILD, PROVIDERS, ACCOUNT_FIELDS,
    ASSOCIATION_FIELDS, WRITABLE, DERIVED_REFERENCES, NATIVE_PROVIDER_INPUTS,
    require, fingerprint, identifier, business_number, clean_text, choice_page, select_choice, normalize)
from instructor_vilt_schema import loader_derivations, source_contract, check_loader
from instructor_vilt_registration import inspect_override
from instructor_vilt_association import expected_values, association_identity, creation_handoff
from instructor_skill_vilt_services import Services


def match_readback(expected, associations):
    """Match the complete captured reference contract, including selected IDs."""
    common = {'instructorNumber', 'instructorProviderUserName', 'instructorProviderAccountStatus'}
    require(isinstance(expected, dict), 'Incomplete VILT readback values')
    fields = set(expected) - {'instructorProviderAccountNumber'}
    require(fields in (common | {'providerAccountId'}, common | {'providerAccountNumber'},
                       common | {'providerAccountNumber', 'providerType'})
            and all(isinstance(value, str) and value.strip() for value in expected.values()),
            'Incomplete or unexpected VILT readback values')
    if 'providerAccountId' in expected:
        identifier(expected['providerAccountId'])
    matches = [row for row in associations
               if all(str(row.get(key)) == value for key, value in expected.items())]
    require(len(matches) == 1, 'VILT readback mismatch or ambiguous association')
    return matches[0]


def verify_preservation(snapshot, associations, contract, matched):
    expected = contract['preserve']
    require(all(snapshot['values'].get(key) == value for key, value in expected['root'].items())
            and snapshot['dff'] == expected['dff'], 'Instructor root or DFF changed; reconcile without replay')
    key = str(matched['instructorProviderAccountId'])
    before = [row for row in expected['associations'] if str(row['instructorProviderAccountId']) != key]
    after = [row for row in associations if str(row['instructorProviderAccountId']) != key]
    ordered = lambda rows: sorted(rows, key=lambda row: str(row['instructorProviderAccountId']))
    require(ordered(before) == ordered(after), 'Other VILT associations changed; reconcile without replay')


def write_source(schema, values, output):
    """Root worksheet identifies the BO; it contains no parent write row."""
    root_section = schema.sections_by_discriminator[RESOURCE]
    child = schema.sections_by_discriminator[CHILD]
    templates._select_bundled_writer_runtime()
    templates.workbook_io.write_sample_workbook(replace(schema, sections=(root_section, child)),
        {RESOURCE: (('instructorNumber', 'RestAction'), None),
         CHILD: (tuple(values), tuple(values.values()))}, Path(output))


def validate_captured(session, expected):
    """Cross-check Core's captured logical rows, without making DAT or ZIP files."""
    actual = []
    for load in session.loads:
        for member in load.members:
            require(member.content is None and member.rows is not None, 'Use the generated XLSX source for VILT')
            for section, headers, rows, *extra in member.rows:
                require(section in {RESOURCE, CHILD}, 'Unexpected VILT source section')
                for row in rows:
                    require(section == CHILD and len(headers) == len(row) and len(set(headers)) == len(headers),
                            'VILT source must never write an instructor root or other child')
                    actual.append(dict(zip(headers, [str(value) for value in row])))
    require(actual == [expected], 'Captured loader values differ from the selected VILT association')


def check_foundations(args, state, request, services):
    """Shared project, task, principal and request-bound readiness gate."""
    services.check_principal(state['principal'])
    binding = shared.require_project_runbook(Path(state['project']))
    require(binding['serverUrl'] == state['target'], 'Project Run Book target changed')
    tasks = shared.read(Path(state['project']) / 'artifacts/shared/runbook/current/task-context.json')['tasks']
    require(len([task for task in tasks if task['task_code'] == 'CUSTOM_MANAGE_INSTRUCTORS']) == 1,
            'Instructor task is missing or ambiguous')
    context, assessment = shared.read(args.context), shared.read(args.assessment)
    require(context['target'] == state['target'] and context['runId'] == state['runId']
            and context['requestFingerprint'] == fingerprint(request), 'VILT foundations must bind this exact request/run/target')
    shared.prerequisite_gate.check(context, assessment, args.evidence_root, RESOURCE)
    require(foundation.evaluate(context, assessment, args.evidence_root)['status'] == 'assessed', 'VILT foundation checks remain incomplete')
    access = [obs for obs in assessment['observations'] if obs['dependency'] == 'functional_access']
    require(access and all(shared.read(Path(args.evidence_root) / obs['evidenceRefs'][0]['path']).get('principal', {}).get('userName')
            == state['principal'] for obs in access), 'Foundation principal differs from the VILT operator')
    return binding


def prepare_session(args, state, request, *, services=None, template_request=None):
    """All domain checks precede Core's existing live approval on the same stdin."""
    if template_request is not None:
        import instructor_skill_vilt_templates as meeting
        template_request = meeting.normalize_request(template_request)
        require(template_request['vilt'] == normalize(request), 'Template and VILT verification contexts differ')
    services = services or Services(state, args.run_dir)
    binding = check_foundations(args, state, template_request or request, services)
    parent, before = services.associations(request['target'])
    baseline = services.snapshot(parent['instructorNumber'], str(parent['instructorId']))
    provider, account = services.resolve_account(request)
    metadata = services.metadata()
    config = services.config()
    schema = templates.metadata.load_business_object_schema(RESOURCE, config, allow_aliases=False,
        allow_attribute_schema_fallback=True, getter=shared.transport.get_json, byte_getter=shared.transport.get_bytes)
    template_baseline = None
    if template_request is None:
        check_loader(schema, metadata)
        values = expected_values(request, parent, before, provider, account,
                                 contract=source_contract(schema, metadata))
        source_writer, capture_validator = write_source, validate_captured
    else:
        import instructor_skill_vilt_templates as meeting
        from instructor_skill_vilt_user_validation import prepare
        meeting.check_loader(schema, metadata)
        plan = prepare(services, request)
        template_baseline = services.template_rows(request['target'], request['associationId'])
        require(template_baseline[:2] == (parent, before), 'Instructor account changed during template preparation')
        association = template_baseline[2]
        require(str(association.get('providerAccountId')) == str(account['providerAccountId'])
                and association.get('instructorProviderUserName') == request['instructorProviderUserName']
                and association.get('instructorProviderAccountStatus') == request['instructorProviderAccountStatus'],
                'Template must use the saved account, username and status; save account changes separately')
        values = meeting.expected_values(template_request, plan, association, template_baseline[3])
        source_writer, capture_validator = meeting.write_source, meeting.validate_captured
    folder = Path(args.run_dir); folder.mkdir(parents=True, exist_ok=True)
    source = folder / ('instructor-meeting-template.xlsx' if template_request else 'instructor-vilt.xlsx')
    source_writer(schema, values, source)
    tasks_path = Path(state['project']) / 'artifacts/shared/runbook/current/task-context.json'
    tasks = [row for row in shared.read(tasks_path)['tasks'] if row['task_code'] == 'CUSTOM_MANAGE_INSTRUCTORS']
    require(len(tasks) == 1, 'Instructor task is missing or ambiguous')
    run_config = folder / 'run.properties'
    run_config.write_text('runID=' + str(binding['workerJourneyId']) + '\n', encoding='utf-8')
    core_args = sessions.core.loader.parse_args([str(source), '--interactive-session', '--business-object', RESOURCE,
        '--properties', state['properties'], '--run-config', str(run_config), '--task-context', str(tasks_path),
        '--task-name', 'Manage Instructors', '--sequence', str(tasks[0]['sequence']), '--token-cache', 'auto', '--no-open-browser'])
    session = sessions.create_session(core_args)
    try:
        require(session.config['host'].rstrip('/') == state['target'] and session.config['environment'] == state['environment']
                and str(session.run_id) == str(binding['workerJourneyId']), 'Captured Data Loader target or Run Book differs')
        require(session.plan.get('taskCode') == 'CUSTOM_MANAGE_INSTRUCTORS'
                and session.plan.get('taskValidationStatus') == 'ready'
                and [item.get('file') for item in session.plan.get('ruleResources', [])] == list(instructors.RULES),
                'Core returned a different or unready Instructor rule plan; do not report its rules as passed')
        capture_validator(session, values)
        require(services.associations(request['target']) == (parent, before), 'Instructor/VILT changed during preparation; review again')
        require(services.snapshot(parent['instructorNumber'], str(parent['instructorId'])) == baseline,
                'Instructor root or DFF changed during preparation; review again')
        require(services.resolve_account(request) == (provider, account), 'Provider/account changed during preparation; review again')
        if template_request is not None:
            require(services.template_rows(request['target'], request['associationId']) == template_baseline,
                    'Meeting templates or account changed during preparation; review again')
        # Verification data is private diagnostic evidence, never approval authority.
        readback = {
            'target': request['target'], 'expected': {key: value for key, value in values.items() if key != 'RestAction'},
            'preserve': {'root': {key: value for key, value in baseline['values'].items() if key in instructors.PRESERVE},
                         'dff': baseline['dff'], 'associations': before}}
        if template_request is not None:
            readback.update(associationId=request['associationId'], templatesBefore=template_baseline[3])
        shared.write(folder / ('template-readback-contract.json' if template_request else 'vilt-readback-contract.json'), readback)
        session.handle({'command': 'rules', 'ruleResults': [
            {'source': name, 'status': 'passed', 'issues': [], 'changes': []} for name in instructors.RULES]})
        return session
    except Exception:
        session.finish('cancelled'); session.release()
        raise


def check_native_template_foundations(args, state, request, services):
    check_foundations(args, state, request, services)
    path = Path(state['project']) / 'artifacts/shared/runbook/current/task-context.json'
    task = next(row for row in shared.read(path)['tasks'] if row['task_code'] == 'CUSTOM_MANAGE_INSTRUCTORS')
    plan = sessions.hook.resolve_task_rules_from_context(repository_root=ROOT,
        task_context_path=path, task_name='Manage Instructors', sequence=task['sequence'],
        allow_readiness_override=False)
    require(plan.get('taskCode') == 'CUSTOM_MANAGE_INSTRUCTORS'
            and plan.get('taskValidationStatus') == 'ready'
            and [item.get('file') for item in plan.get('ruleResources', [])] == list(instructors.RULES),
            'Native template save requires the current ready Instructor rule graph')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['providers', 'accounts', 'associations', 'creation-handoff', 'check-loader', 'reference-keys', 'inspect-override', 'start-load-session', 'readback', 'validate-user', 'templates', 'template-choices', 'check-template-loader', 'start-template-load-session', 'template-readback', 'start-template-save-session', 'start-vilt-template-save-session', 'native-template-readback'])
    parser.add_argument('--properties', type=Path, default=ROOT / 'core/auth/fusionEnv.properties')
    parser.add_argument('--environment')
    parser.add_argument('--target')
    parser.add_argument('--principal')
    parser.add_argument('--input', type=Path)
    parser.add_argument('--project', type=Path)
    parser.add_argument('--run-dir', type=Path)
    parser.add_argument('--private-runtime-root', type=Path)
    parser.add_argument('--retain-templates', action='store_true', help='Retain supported meeting-template choices in private validation runtime')
    parser.add_argument('--page', type=int, default=1, help='Display page of retained meeting-template choices (10 per page)')
    for name in ('context', 'assessment', 'evidence-root'):
        parser.add_argument('--' + name, type=Path)
    args = parser.parse_args(argv)
    try:
        if args.command == 'template-choices':
            require(all((args.input, args.project, args.private_runtime_root, args.environment, args.target, args.principal)),
                    'Retained template choices require private storage, project and selected target/operator')
            from bulk_update_workflow import private_path
            path = private_path(args.input, args.private_runtime_root, args.project)
            page = shared.read(path)
            require(isinstance(page, dict) and page.get('context') == {'target': args.target.rstrip('/'), 'environment': args.environment, 'principal': args.principal},
                    'Template choices belong to another target or operator')
            from instructor_skill_vilt_templates import choices
            print(json.dumps(choices(page, args.page), ensure_ascii=False, indent=2))
            return 0
        if args.command == 'inspect-override':
            require(args.input is not None, 'Provide the generated APEX JSON with --input')
            print(json.dumps(inspect_override(shared.read(args.input)), ensure_ascii=False, indent=2))
            return 0
        require(all((args.environment, args.target, args.principal)),
                'Live commands require --environment, --target and --principal')
        state = {'properties': str(args.properties.resolve()), 'target': args.target.rstrip('/'), 'environment': args.environment,
                 'principal': args.principal, 'tokenCache': 'auto'}
        services = Services(state, args.run_dir or args.properties.parent)
        services.config(); services.check_principal(args.principal)
        value = shared.read(args.input) if args.input else None
        if args.command == 'native-template-readback':
            require(all((args.input, args.project, args.private_runtime_root)), 'Use the private native-template readback contract')
            from bulk_update_workflow import private_path
            private_path(args.input, args.private_runtime_root, args.project)
            require(isinstance(value, dict) and set(value) == {'request', 'plan'}
                    and value['plan']['context'] == services.context, 'Native-template readback target or operator changed')
            if value['plan'].get('createAssociation'):
                from instructor_skill_vilt_template_create import readback
            else:
                from instructor_skill_template_save import readback
            result = readback(services, value['request'], value['plan'])
        elif args.command in {'start-template-save-session', 'start-vilt-template-save-session'}:
            require(all((args.input, args.project, args.run_dir, args.private_runtime_root,
                         args.context, args.assessment, args.evidence_root)),
                    'Native template save requires private input/run, active project and fresh foundations')
            from bulk_update_workflow import private_path
            private_path(args.input, args.private_runtime_root, args.project)
            shared.require_maintenance_directory(args.run_dir.resolve(), args.project.resolve(), args.private_runtime_root.resolve())
            if args.command == 'start-vilt-template-save-session':
                from instructor_skill_vilt_template_create import run_session, normalize_request
            else:
                from instructor_skill_template_save import run_session
                from instructor_skill_vilt_templates import normalize_request
            value = normalize_request(value)
            state.update(project=str(args.project.resolve()), runId=args.run_dir.name)
            return run_session(services, value, args.run_dir,
                               recheck=lambda: check_native_template_foundations(args, state, value, services))
        elif args.command == 'validate-user':
            require(all((args.input, args.project, args.run_dir, args.private_runtime_root,
                         args.context, args.assessment, args.evidence_root)),
                    'Provider validation requires the retained request, project, fresh foundations and new private run directory')
            shared.require_maintenance_directory(args.run_dir.resolve(), args.project.resolve(), args.private_runtime_root.resolve())
            binding = shared.require_project_runbook(args.project.resolve())
            require(binding['serverUrl'] == state['target'], 'Project Run Book target changed')
            context, assessment = shared.read(args.context), shared.read(args.assessment)
            require(context['target'] == state['target'] and context['runId'] == args.run_dir.name
                    and context['requestFingerprint'] == fingerprint(normalize(value)),
                    'Provider-validation foundations must bind this exact request, run and target')
            shared.prerequisite_gate.check(context, assessment, args.evidence_root, RESOURCE)
            require(foundation.evaluate(context, assessment, args.evidence_root)['status'] == 'assessed',
                    'Provider-validation foundations remain incomplete')
            access = [obs for obs in assessment['observations'] if obs['dependency'] == 'functional_access']
            require(access and all(shared.read(Path(args.evidence_root) / obs['evidenceRefs'][0]['path'])
                    .get('principal', {}).get('userName') == state['principal'] for obs in access),
                    'Foundation principal differs from the provider-validation operator')
            from instructor_skill_vilt_user_validation import run_session
            return run_session(services, value, args.run_dir, retain_templates=args.retain_templates)
        elif args.command == 'creation-handoff':
            result = services.creation_handoff(value)
        elif args.command == 'providers':
            result = services.providers()
        elif args.command == 'accounts':
            result = services.accounts(value)
        elif args.command == 'associations':
            parent, rows = services.associations(value)
            result = {'instructor': {key: parent[key] for key in instructors.IDENTITY}, 'associations': rows}
        elif args.command == 'templates':
            require(isinstance(value, dict) and set(value) == {'target', 'associationId'}, 'Select an existing VILT association')
            _, _, association, rows = services.template_rows(value['target'], value['associationId'])
            result = {'associationNumber': association['instructorProviderAccountNumber'], 'templates': rows}
        elif args.command in {'check-loader', 'reference-keys', 'check-template-loader'}:
            schema = templates.metadata.load_business_object_schema(RESOURCE, services.config(), allow_aliases=False,
                allow_attribute_schema_fallback=True, getter=shared.transport.get_json, byte_getter=shared.transport.get_bytes)
            if args.command == 'reference-keys':
                result = services.reference_keys(schema)
            elif args.command == 'check-template-loader':
                import instructor_skill_vilt_templates as meeting
                meeting.check_loader(schema, services.metadata())
                result = {'status': 'template_loader_schema_verified', 'executionAuthorized': False}
            else:
                metadata = services.metadata()
                check_loader(schema, metadata)
                result = {'status': 'loader_schema_verified', 'sourceContract': source_contract(schema, metadata),
                          'executionAuthorized': False}
        elif args.command == 'template-readback':
            import instructor_skill_vilt_templates as meeting
            require(isinstance(value, dict) and set(value) == {'target', 'expected', 'preserve', 'associationId', 'templatesBefore'},
                    'Use the private template readback contract')
            parent, rows, association, after = services.template_rows(value['target'], value['associationId'])
            require(association['instructorProviderAccountNumber'] == value['expected']['instructorProviderAccountNumber'],
                    'Template readback parent differs')
            matched = meeting.verify_readback(value['expected'], value['templatesBefore'], after)
            snapshot = services.snapshot(parent['instructorNumber'], str(parent['instructorId']))
            require(all(snapshot['values'].get(k) == val for k, val in value['preserve']['root'].items())
                    and snapshot['dff'] == value['preserve']['dff'] and rows == value['preserve']['associations'],
                    'Instructor, DFF or VILT associations changed; reconcile without replay')
            result = {'verified': True, 'template': matched, 'preservationVerified': True,
                      'schedulingReadinessVerified': False}
        elif args.command == 'readback':
            require(isinstance(value, dict) and set(value) == {'target', 'expected', 'preserve'},
                    'Use the generated private VILT readback contract with target, expected and preserved baseline')
            parent, rows = services.associations(value['target'])
            matched = match_readback(value['expected'], rows)
            snapshot = services.snapshot(parent['instructorNumber'], str(parent['instructorId']))
            verify_preservation(snapshot, rows, value, matched)
            result = {'verified': True, 'association': matched, 'preservationVerified': True, 'providerUserValidated': False}
        else:
            require(all((args.project, args.run_dir, args.private_runtime_root, args.context, args.assessment, args.evidence_root)),
                    'A private run, active project and current foundation evidence are required')
            shared.require_maintenance_directory(args.run_dir.resolve(), args.project.resolve(), args.private_runtime_root.resolve())
            template_request = None
            if args.command == 'start-template-load-session':
                import instructor_skill_vilt_templates as meeting
                template_request = meeting.normalize_request(value)
                request = template_request['vilt']
            else:
                request = normalize(value)
            state.update(project=str(args.project.resolve()), runId=args.run_dir.name, request=request)
            return sessions.core.run_session(args, factory=lambda _: prepare_session(args, state, request,
                template_request=template_request))
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (ValueError, identity.InstructorError) as error:
        print(json.dumps({'status': 'blocked', 'message': str(error), 'automaticRetry': False}))
        return 2
    except (KeyError, TypeError, OSError, shared.loader.DataLoadError):
        print(json.dumps({'status': 'blocked', 'message': 'VILT input, lookup, metadata or prerequisite validation failed; no write was retried.',
                          'automaticRetry': False}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
