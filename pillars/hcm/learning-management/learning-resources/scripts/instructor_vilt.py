#!/usr/bin/env python3
"""Configured VILT choices and Data Loader child associations; no REST writes."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import re
import sys
from dataclasses import replace

AREA = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(AREA / 'manage-instructors/scripts'))
import instructor_workflow as reads
import instructor_maintenance as instructors
import instructor_validation as identity
import classroom_workflow as shared
import foundation_assessment as foundation
import learning_resource_template as templates
import related_materials as materials
import resource_load_session as sessions

ROOT = reads.ROOT
from instructor_vilt_contract import (API, RESOURCE, CHILD, PROVIDERS, ACCOUNT_FIELDS,
    ASSOCIATION_FIELDS, WRITABLE, DERIVED_REFERENCES, NATIVE_PROVIDER_INPUTS,
    require, fingerprint, identifier, business_number, clean_text, choice_page, select_choice, normalize)
from instructor_vilt_schema import loader_derivations, source_contract, check_loader
from instructor_vilt_registration import inspect_override
from instructor_vilt_association import expected_values, association_identity, creation_handoff
from instructor_vilt_services import Services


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
    shared.workbook.write_sample_workbook(replace(schema, sections=(root_section, child)),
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


def prepare_session(args, state, request, *, services=None):
    """All domain checks precede Core's existing live approval on the same stdin."""
    services = services or Services(state, args.run_dir)
    services.check_principal(state['principal'])
    binding = shared.require_project_runbook(Path(state['project']))
    require(binding['serverUrl'] == state['target'], 'Project Run Book target changed')
    context, assessment = shared.read(args.context), shared.read(args.assessment)
    require(context['target'] == state['target'] and context['runId'] == state['runId']
            and context['requestFingerprint'] == fingerprint(request), 'VILT foundations must bind this exact request/run/target')
    shared.prerequisite_gate.check(context, assessment, args.evidence_root, RESOURCE)
    require(foundation.evaluate(context, assessment, args.evidence_root)['status'] == 'assessed', 'VILT foundation checks remain incomplete')
    access = [obs for obs in assessment['observations'] if obs['dependency'] == 'functional_access']
    require(access and all(shared.read(Path(args.evidence_root) / obs['evidenceRefs'][0]['path']).get('principal', {}).get('userName')
            == state['principal'] for obs in access), 'Foundation principal differs from the VILT operator')
    parent, before = services.associations(request['target'])
    baseline = services.snapshot(parent['instructorNumber'], str(parent['instructorId']))
    provider, account = services.resolve_account(request)
    metadata = services.metadata()
    config = services.config()
    schema = templates.metadata.load_business_object_schema(RESOURCE, config, allow_aliases=False,
        allow_attribute_schema_fallback=True, getter=shared.transport.get_json, byte_getter=shared.transport.get_bytes)
    check_loader(schema, metadata)
    values = expected_values(request, parent, before, provider, account,
                             contract=source_contract(schema, metadata))
    folder = Path(args.run_dir); folder.mkdir(parents=True, exist_ok=True)
    source = folder / 'instructor-vilt.xlsx'
    write_source(schema, values, source)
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
        validate_captured(session, values)
        require(services.associations(request['target']) == (parent, before), 'Instructor/VILT changed during preparation; review again')
        require(services.snapshot(parent['instructorNumber'], str(parent['instructorId'])) == baseline,
                'Instructor root or DFF changed during preparation; review again')
        require(services.resolve_account(request) == (provider, account), 'Provider/account changed during preparation; review again')
        # Verification data is private diagnostic evidence, never approval authority.
        shared.write(folder / 'vilt-readback-contract.json', {
            'target': request['target'], 'expected': {key: value for key, value in values.items() if key != 'RestAction'},
            'preserve': {'root': {key: value for key, value in baseline['values'].items() if key in instructors.PRESERVE},
                         'dff': baseline['dff'], 'associations': before}})
        session.handle({'command': 'rules', 'ruleResults': [
            {'source': name, 'status': 'passed', 'issues': [], 'changes': []} for name in instructors.RULES]})
        return session
    except Exception:
        session.finish('cancelled'); session.release()
        raise


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['providers', 'accounts', 'associations', 'creation-handoff', 'check-loader', 'reference-keys', 'inspect-override', 'start-load-session', 'readback'])
    parser.add_argument('--properties', type=Path, default=ROOT / 'core/auth/fusionEnv.properties')
    parser.add_argument('--environment')
    parser.add_argument('--target')
    parser.add_argument('--principal')
    parser.add_argument('--input', type=Path)
    parser.add_argument('--project', type=Path)
    parser.add_argument('--run-dir', type=Path)
    parser.add_argument('--private-runtime-root', type=Path)
    for name in ('context', 'assessment', 'evidence-root'):
        parser.add_argument('--' + name, type=Path)
    args = parser.parse_args(argv)
    try:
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
        if args.command == 'creation-handoff':
            result = services.creation_handoff(value)
        elif args.command == 'providers':
            result = services.providers()
        elif args.command == 'accounts':
            result = services.accounts(value)
        elif args.command == 'associations':
            parent, rows = services.associations(value)
            result = {'instructor': {key: parent[key] for key in instructors.IDENTITY}, 'associations': rows}
        elif args.command in {'check-loader', 'reference-keys'}:
            schema = templates.metadata.load_business_object_schema(RESOURCE, services.config(), allow_aliases=False,
                allow_attribute_schema_fallback=True, getter=shared.transport.get_json, byte_getter=shared.transport.get_bytes)
            if args.command == 'reference-keys':
                result = services.reference_keys(schema)
            else:
                metadata = services.metadata()
                check_loader(schema, metadata)
                result = {'status': 'loader_schema_verified', 'sourceContract': source_contract(schema, metadata),
                          'executionAuthorized': False}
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
            request = normalize(value)
            state.update(project=str(args.project.resolve()), runId=args.run_dir.name, request=request)
            return sessions.core.run_session(args, factory=lambda _: prepare_session(args, state, request))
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
