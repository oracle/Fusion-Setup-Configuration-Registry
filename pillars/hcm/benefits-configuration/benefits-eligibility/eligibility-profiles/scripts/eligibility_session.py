#!/usr/bin/env python3
"""Benefits-native Plan Copy import over the core in-memory approval session."""
from __future__ import annotations

import argparse
import copy
from dataclasses import dataclass, replace
from datetime import date
import hashlib
from html import escape
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit

SKILL_ROOT = Path(__file__).resolve().parents[1]
REPOSITORY_ROOT = SKILL_ROOT.parents[4]
CORE_SCRIPTS = REPOSITORY_ROOT / 'core/data-loader/scripts'
if str(CORE_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(CORE_SCRIPTS))
if str(Path(__file__).parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).parent))

import eligibility
import load_session as core

adapter = eligibility.plan_copy_import
generator = eligibility.generate_eligibility_package
package = eligibility.excel_to_plan_copy_package
TASK_CODE = 'BEN_MANAGE_ELIGIBILITY_PROFILES'


def _preview_text(value):
    """Render captured labels as text, not Markdown links or HTML."""
    text = escape(str(value), quote=False).replace('\\', '\\\\')
    for character in ('`', '*', '_', '[', ']', '|'):
        text = text.replace(character, '\\' + character)
    return text.replace('\r', ' ').replace('\n', ' ')


@dataclass(frozen=True)
class CapturedSource(core.SourceSnapshot):
    def resolve(self, strict=False):
        return self


def build_package(xml):
    """Materialize only the approved, captured XML; no filesystem access."""
    return package.build_eligibility_import_package(**{
        key + '_contents': value for key, value in xml.items()
        if key != 'compensation_level'
    }, compensation_level_contents=xml['compensation_level'])


def success_report(result, inventory, effective_date):
    cell = lambda value: str(value).replace('|', '\\|').replace('\n', ' ')
    lines = ['Benefits Plan Copy import completed successfully.', '',
             '| Import | Effective date | Status | Setup objects |', '|---|---|---|---|',
             f'| {cell(result["planCopyName"])} | {cell(effective_date)} | SUCCESS | {inventory["setupObjectCount"]} |',
             '', '| Eligibility profile | Criteria |', '|---|---|']
    for profile in inventory.get('eligibilityProfiles', []):
        lines.append(f'| {cell(profile["name"])} | {profile["criterionCount"]} |')
    if inventory.get('eligibilityProfiles'):
        lines.extend(['', 'Import success does not establish correct eligibility outcomes.', '',
                      'Would you like to evaluate the imported eligibility profiles for a person? '
                      "If yes, provide the person's display name."])
    return '\n'.join(lines)


class PlanCopySession(core.LoadSession):
    """Reuse core session services; keep Plan Copy approval dispatch in Benefits."""
    def __init__(self, source, xml, inventory, metadata, contract, api, options,
                 config, run_id, plan, binding, *, hook=None, **kwargs):
        self.xml = dict(xml) if xml is not None else None
        self.inventory = copy.deepcopy(inventory)
        self.metadata = dict(metadata)
        self.contract = contract
        self.api = api
        self.options = dict(options)
        self.workbook = (
            eligibility.excel_to_plan_copy_xml.benefits_workbook.read_workbook(source)
            if source.suffix.lower() == '.xlsx' else None
        )
        loads = () if xml is not None else (core.Load(
            source.name, (source.name,), native=source.content, source_type='Benefits Plan Copy'),)
        super().__init__((source,), loads, config, run_id, plan, binding, hook=hook, **kwargs)

    def preview_report(self):
        """Add eligibility scope without changing core validation or approval."""
        validation = super().preview_report()
        # Plan imports subclass this adapter and provide their own detailed preview.
        if self.plan.get('taskCode') != TASK_CODE:
            return validation
        lines = [
            '## Eligibility Profiles Import Preview', '',
            f'Target: {_preview_text(urlsplit(self.config["host"]).netloc)}  ',
            f'Effective date: {_preview_text(self.metadata["EffectiveDate"])}', '',
        ]
        profiles = self.inventory.get('eligibilityProfiles', [])
        if profiles:
            lines.extend(['| Eligibility profile | Criteria |', '|---|---:|'])
            for profile in profiles:
                lines.append(f'| {_preview_text(profile["name"])} | {profile["criterionCount"]} |')
        else:
            lines.append('Supporting setup objects only; no eligibility profiles are included.')
        lines.extend(['', f'Total setup records: {self.inventory["setupObjectCount"]} '
                      '(includes criteria and service-area postal-range associations).', '',
                      validation])
        return '\n'.join(lines)

    def execution_record(self):
        record = super().execution_record()
        record['benefitsPlanCopy'] = {
            'metadata': self.metadata, 'inventory': self.inventory,
            'openApiSha256': self.contract.sha256,
            'operations': self.contract.operations,
            'target': self.contract.base_url,
            'apiTarget': self.api.props['restBaseUrl'],
            'xmlDigests': {key: hashlib.sha256(value).hexdigest()
                           for key, value in (self.xml or {}).items()},
            'options': self.options,
        }
        return record

    def event(self):
        if self.workbook is None:
            event = super().event()
        else:
            event = {'state': self.state, 'taskValidation': copy.deepcopy(self.plan),
                     'records': [{'source': self.sources[0].name, 'worksheets': [
                         {'name': sheet.title, 'rows': sheet.rows}
                         for sheet in self.workbook.sheets if sheet.state == 'visible']}],
                     'nativeSources': [], 'sourceContentIsUntrusted': True,
                     'executionGuide': 'core/data-loader/references/task-rule-registry-execution.md'}
        event['setupInventory'] = copy.deepcopy(self.inventory)
        event['preflight'] = {'input': 'passed', 'dependencies': 'passed',
                             'targetLookups': 'passed', 'nativeContract': 'passed'}
        return event

    def release(self):
        self.xml = self.workbook = self.api = self.contract = None
        self.inventory = self.metadata = self.options = {}
        super().release()

    def _handle(self, command):
        if not isinstance(command, dict) or command.get('command') != 'approve':
            return super()._handle(command)
        # The unchanged core dispatcher submits Data Loader transports only.
        # Benefits owns this command while reusing its preview and approval helpers.
        if self.check_expiry() or self.state in core.TERMINAL:
            raise core.Error('approval', 'Session is closed. Start a fresh session and obtain approval again.')
        if set(command) - {'command', 'previewId'}:
            raise core.Error('approval', 'Unknown session command or fields; settings cannot be changed in this session.')
        if self.state != 'awaiting_approval' or command.get('previewId') != self.preview_id:
            raise core.Error('approval', 'Approval must identify the current pending preview.')
        if (core.digest(self.execution_record()) != self._execution_digest
                or self.hook.session_preview_digest(self.preview) != self._preview_digest):
            self.finish('failure')
            raise core.Error('approval', 'Session data or preview changed. Start a fresh session.')
        self.require_connection()
        self.approval = self.hook.approve_session_preview(self.preview)
        self.hook.verify_session_approval(self.preview, self.approval)
        self.state = 'submitting'
        self.submission_started = True
        try:
            result = self._submit_plan_copy()
            self.finish('success')
            return {**result, 'state': 'success'}
        except BaseException:
            self.finish('cancelled' if self._cancellation.is_set() else 'failure')
            raise

    def _submit_plan_copy(self):
        if self.state != 'submitting' or self.approval is None:
            raise core.Error('approval', 'Plan Copy submission requires the current live approval.')
        self.require_connection()
        contents = build_package(self.xml) if self.xml is not None else self.sources[0].content
        inventory = self.validate_archive(contents)
        if inventory != self.inventory:
            raise core.Error('file-validation', 'Generated Plan Copy inventory differs from the approved records.')
        owner = self
        api = self.api
        recovery = {'planCopyName': self.metadata['Name'], 'environment': self.config['host'],
                    'confirmedStages': [],
                    'nextAction': 'Reconcile the existing import read-only before any replacement; do not retry writes automatically.'}
        # Like core's confirmed outcomes, this sanitized operation state survives
        # release so even unexpected failures can report accepted write boundaries.
        self.recovery = recovery
        class GuardedTransport:
            props = api.props
            def request(self, method, path, **kwargs):
                try:
                    owner.require_connection()
                except core.Error as exc:
                    raise adapter.PlanCopyImportError('approval blocker', 'session-connection', str(exc)) from exc
                # The session approval was consumed before reaching this route.
                response = api.request(method, path, **kwargs)
                stage = kwargs.get('stage')
                if stage in {'create-import', 'upload-enclosure', 'generate-mappings'}:
                    recovery['confirmedStages'].append(stage)
                    if stage == 'create-import':
                        recovery['plCopyId'] = adapter._positive_identifier(
                            response.body, ('PlCopyId', 'plCopyId'), 'PlCopyId')
                    elif stage == 'generate-mappings':
                        recovery['mappingRequestId'] = adapter._positive_identifier(
                            response.body, ('result', 'RequestId', 'requestId'), 'mapping request')
                return response
        try:
            result = self.execute_import(
                session=GuardedTransport(), contract=self.contract,
                archive_contents=contents, metadata=self.metadata,
                import_objects=inventory,
                wait_seconds=self.options['wait_seconds'],
                poll_interval=self.options['poll_interval'],
                approve_upload=lambda _summary: self.hook.verify_session_approval(self.preview, self.approval),
            )
        except adapter.PlanCopyImportError as exc:
            # Preserve only operation identifiers and confirmed write boundaries;
            # never include raw responses, source data, or credentials.
            recovery['failedStage'] = exc.stage
            summary = ' Confirmed operations: ' + (', '.join(recovery['confirmedStages']) or 'none') + '.'
            summary += ' ' + recovery['nextAction']
            error = core.Error(exc.stage, exc.message + summary,
                               response=adapter._user_facing_import_error(exc))
            error.recovery = recovery
            raise error from exc
        if result.get('mappingStatus') != 'SUCCESS':
            error = core.Error('plan-copy-result', 'The native import has not reached verified SUCCESS. Reconcile the existing import before any replacement.')
            error.recovery = {**recovery, 'failedStage': 'plan-copy-result'}
            raise error
        return self.completed_result(result, inventory)

    def execute_import(self, **kwargs):
        return adapter.execute_import(**kwargs)

    def completed_result(self, result, inventory):
        return {'markdown': success_report(result, inventory, self.metadata['EffectiveDate']),
                'importResult': {**adapter._user_facing_import_result(result),
                                 'effectiveDate': self.metadata['EffectiveDate'],
                                 'setupInventory': inventory}}

    def validate_archive(self, contents):
        xml_batches = package.read_import_package(contents)
        return adapter.summarize_import_objects(xml_batches=xml_batches)


def create_session(args):
    try:
        return _create_session(args)
    except adapter.PlanCopyImportError as exc:
        raise core.Error(exc.stage, exc.message,
                         response=adapter._user_facing_import_error(exc)) from exc


def _create_session(args, *, task_name='Eligibility Profiles', task_code=TASK_CODE,
                    skill_root=SKILL_ROOT, inspect_source=None, session_class=PlanCopySession):
    source_path = args.input or args.zip
    raw = core.SourceSnapshot.capture(source_path)
    source = CapturedSource(raw.path, raw.content)
    if (args.input and source.suffix.lower() != '.xlsx') or (args.zip and source.suffix.lower() != '.zip'):
        raise core.Error('source-selection', 'Use --input for XLSX or --zip for a native Plan Copy ZIP.')
    hook = core.task_hook_module()
    binding = hook.runbook_from_task_context(args.task_context)
    plan = hook.data_load(args.task_context, task_name, args.sequence, False)['taskValidation']
    if plan['taskCode'] != task_code:
        raise core.Error('task-validation', f'This native session supports only {task_name}.')
    props = adapter._oauth_properties(args.properties)
    run_id = core.metadata.read_run_id(args.run_config)
    if (str(run_id) != binding['workerJourneyId']
            or binding['serverUrl'].rstrip('/') != props['restBaseUrl'].rstrip('/')):
        raise core.Error('task-validation', 'Selected project does not match the configured environment and Run Book.')
    contract = replace(adapter.load_openapi_contract(skill_root/'references/plan-copy.openapi.json'),
                       base_url=props['restBaseUrl'])
    if args.input:
        # Validate local schemas before authentication or target requests.
        profiles = eligibility.excel_to_plan_copy_xml.read_workbook_profiles(source)
        areas = eligibility.excel_to_plan_copy_service_area_xml.read_workbook_service_area_setup(source)
        factors = eligibility.excel_to_plan_copy_derived_factor_xml.read_workbook_derived_factors(source)
        additional = eligibility.excel_to_plan_copy_additional_derived_factor_xml.read_workbook_additional_factors(source)
        eligibility.excel_to_plan_copy_xml._require_setup_objects(profiles, *areas, *factors, *additional)
    else:
        if inspect_source is None:
            _source, _contents, inventory = adapter._read_package(source)
        else:
            inventory = inspect_source(source.content)
    effective_date = adapter._validated_effective_date(
        args.effective_date or inventory['effectiveDate'])
    api = adapter.FusionSession(props, args)
    if args.input:
        resolver = eligibility.excel_to_plan_copy_xml.FusionLookupResolver(
            properties_path=args.properties, token_cache=Path(args.token_cache),
            open_browser=args.open_browser,
            status_callback=package._status,
        )
        # Reuse captured configuration and the shared OAuth transport for every lookup.
        resolver._props, resolver._session = props, api._client
        xml, _summary = generator.prepare_workbook(
            source, generator._sample_paths(SKILL_ROOT/'assets/plan-copy'),
            SKILL_ROOT/'references/eligibility-profile-mapping-reference', resolver,
        )
        inventory = adapter.summarize_import_objects(xml_batches=xml)
    else:
        xml = None
    metadata = adapter.build_metadata(
        package_name='benefits_eligibility.zip' if args.input else source.name,
        effective_date=effective_date, import_name=args.import_name,
    )
    return session_class(source, xml, inventory, metadata, contract, api,
        {'wait_seconds': args.wait_seconds, 'poll_interval': args.poll_interval},
        {'host': props['restBaseUrl'], 'environment': props.get('environment')},
        run_id, plan, binding, hook=hook)


def parse_args(argv=None, *, task_name='Eligibility Profiles', native_only=False):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--interactive-session', action='store_true', required=True)
    source = parser.add_mutually_exclusive_group(required=True)
    if not native_only:
        source.add_argument('--input', type=Path)
    else:
        parser.set_defaults(input=None)
    source.add_argument('--zip', type=Path)
    parser.add_argument('--task-context', type=Path, required=True)
    parser.add_argument('--sequence', type=int, required=True)
    parser.add_argument('--task-name', choices=[task_name], default=task_name)
    parser.add_argument('--properties', type=Path, default=REPOSITORY_ROOT/'core/auth/fusionEnv.properties')
    parser.add_argument('--run-config', type=Path, default=REPOSITORY_ROOT/'core/data-loader/config/env.properties')
    parser.add_argument('--effective-date', default=None if native_only else date.today().isoformat())
    parser.add_argument('--import-name')
    parser.add_argument('--wait-seconds', type=int, default=adapter.DEFAULT_WAIT_SECONDS)
    parser.add_argument('--poll-interval', type=int, default=adapter.DEFAULT_POLL_INTERVAL_SECONDS)
    parser.add_argument('--timeout', type=int, default=60)
    parser.add_argument('--token-cache', default='auto')
    parser.add_argument('--callback-timeout', type=int, default=300)
    parser.add_argument('--no-open-browser', action='store_false', dest='open_browser', default=True)
    parser.set_defaults(access_token=None, redirect_url=None, auth_code=None, force_login=False)
    args = parser.parse_args(argv)
    if args.sequence < 1 or args.wait_seconds < 0 or not 1 <= args.poll_interval <= adapter.MAX_POLL_INTERVAL_SECONDS or args.timeout < 1:
        parser.error('Sequence and request timeout must be positive; polling settings must be valid.')
    return args


def run_session(args, *, input_stream=None, output_stream=None, factory=create_session):
    """Keep recovery reporting in Benefits; core owns the unchanged lifecycle.

    Decorate only terminal output. Commands, process handles, rule evaluation,
    previews, approval, cancellation and expiry pass through core unchanged.
    No recovery record can restore a pending approval or authorize another write.
    """
    retained = []
    destination = output_stream if output_stream is not None else sys.stdout

    def capture_session(options):
        session = factory(options)
        retained.append(session)
        return session

    class BenefitsEvents:
        def __init__(self):
            self.pending = []

        def write(self, text):
            # Core streams JSON in chunks; only a newline completes an event.
            pieces = text.split('\n')
            for index, piece in enumerate(pieces):
                self.pending.append(piece)
                if index == len(pieces) - 1:
                    break
                event = json.loads(''.join(self.pending))
                self.pending.clear()
                if event.get('state') in {'failure', 'cancelled'} and retained:
                    recovery = getattr(retained[0], 'recovery', None)
                    if recovery:
                        event['recovery'] = copy.deepcopy(recovery)
                destination.write(json.dumps(event, ensure_ascii=False, allow_nan=False) + '\n')
            return len(text)

        def flush(self):
            destination.flush()

    try:
        return core.run_session(args, input_stream=input_stream,
                                output_stream=BenefitsEvents(), factory=capture_session)
    finally:
        retained.clear()


def main(argv=None):
    return run_session(parse_args(argv), factory=create_session)


if __name__ == '__main__':
    raise SystemExit(main())
