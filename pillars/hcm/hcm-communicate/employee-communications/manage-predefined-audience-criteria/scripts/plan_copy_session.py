"""Communicate Plan Copy adapter for the shared, memory-only Data Loader session.

No saved approvals, source rewrites, temporary packages, or write retries.
The parent owns XML contracts and Plan Copy execution. Communicate owns the native
approval dispatch, reusing unchanged Core session and Task Hook APIs.
"""
from __future__ import annotations

import argparse
import copy
from dataclasses import asdict, replace
from datetime import date
import importlib.util
import json
from pathlib import Path
import sys
import urllib.parse
import xml.etree.ElementTree as ET

SKILL = Path(__file__).resolve().parents[1]
ROOT = SKILL.parents[4]
PARENT = ROOT / 'pillars/hcm/benefits-configuration/benefits-eligibility/eligibility-profiles'
TASK_CODE = 'ORA_IRC_EMP_CAMP_ELIGIBILITY_PROFILE'
TASK_NAME = 'Manage Predefined Audience Criteria'
LOV = '/hcmRestApi/resources/11.13.18.05/eligibilityProfilesLOV'
SUPPORTING = ('Postal Code Ranges', 'Service Areas', 'Derived Factors - Age',
              'Derived Factors - Comp', 'Derived Factors - LOS',
              'Derived Factors - Age and LOS', 'Derived Factors - Hours Worked',
              'Derived Factors - FTE')
EMPTY_ROOTS = {'postal_code_range': 'PostalZipRangeVO', 'service_area': 'ServiceAreaVO',
              'age': 'AgeFactorVO', 'compensation_level': 'CompensationLevelFactorVO',
              'length_of_service': 'LengthOfServiceFactorVO',
              'combined_age_los': 'CombinedAgeLosFactorVO',
              'hours_worked': 'HoursWorkedFactorVO', 'full_time_equivalent': 'FullTimeEquivalentFactorVO'}


def module_at(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


workbook_intake = module_at('communicate_workbook_intake', SKILL / 'scripts/workbook_intake.py')


def read_profiles(source, engine, preparation, *, exclude_supporting=False, include_supporting=None):
    if include_supporting is not None:
        if exclude_supporting or not include_supporting or set(include_supporting) - set(SUPPORTING):
            raise ValueError('Select valid supporting tabs or exclude all supporting tabs, not both.')
    xml = engine.excel_to_plan_copy_xml
    service = engine.excel_to_plan_copy_service_area_xml
    factors = engine.excel_to_plan_copy_derived_factor_xml
    additional = engine.excel_to_plan_copy_additional_derived_factor_xml
    parsers = dict(zip(SUPPORTING, (
        service.parse_postal_code_ranges, service.parse_service_areas,
        factors.parse_age_factors, factors.parse_compensation_factors,
        additional.parse_length_of_service_factors, additional.parse_combined_age_los_factors,
        additional.parse_hours_worked_factors, additional.parse_fte_factors)))
    # Eligibility parsers discover their own headers after optional guidance rows.
    workbook = workbook_intake.read_workbook(source)
    sheets = [s for s in workbook.sheets if s.title == 'Participant Eligibility']
    if len(sheets) != 1 or sheets[0].state != 'visible':
        raise ValueError('Require exactly one visible Participant Eligibility worksheet.')
    excluded = []
    supporting = {key: [] for key in EMPTY_ROOTS}
    seen = set()
    for sheet in workbook.sheets:
        if sheet is sheets[0]:
            continue
        if sheet.title not in SUPPORTING:
            if any(any(str(v).strip() for v in row) for row in sheet.rows):
                raise ValueError(f'Unsupported worksheet: {sheet.title}')
        elif sheet.title in seen:
            raise ValueError(f'Duplicate supporting worksheet: {sheet.title}')
        elif exclude_supporting or (include_supporting is not None and sheet.title not in include_supporting):
            excluded.append(sheet.title)
        else:
            key = dict(zip(SUPPORTING, EMPTY_ROOTS))[sheet.title]
            supporting[key] = xml._parse_optional_sheet(sheet, parsers[sheet.title])
        seen.add(sheet.title)
    if include_supporting is not None and set(include_supporting) - seen:
        raise ValueError('Selected supporting worksheet is missing: ' + ', '.join(sorted(set(include_supporting) - seen)))
    profiles = preparation.validate_rows(xml, [list(r) for r in sheets[0].rows])
    for profile in profiles:
        for criterion in profile.criteria:
            if getattr(xml, '_criterion_key', xml._normalized)(criterion.kind) not in xml.CRITERION_SPECS:
                raise ValueError(f'Unsupported Communicate criterion: {criterion.kind}')
    service.validate_service_area_postal_ranges(supporting["service_area"], supporting["postal_code_range"])
    return profiles, excluded, supporting


class SupportingLookupFailure(ValueError):
    def __init__(self, key, message):
        super().__init__(message)
        self.key = key


def prepare_supporting(engine, records, resolver):
    """Reuse the Benefits batch converters on captured workbook records only."""
    xml = engine.excel_to_plan_copy_xml
    service = engine.excel_to_plan_copy_service_area_xml
    factors = engine.excel_to_plan_copy_derived_factor_xml
    additional = engine.excel_to_plan_copy_additional_derived_factor_xml
    names = {key: {xml._exact_text_key(item.name) for item in items}
             for key, items in records.items()}
    labels = {
        'age': ('Age',), 'compensation_level': ('Compensation',),
        'length_of_service': ('Length of Service',),
        'combined_age_los': ('Age and Service', 'Combined Age and Length of Service'),
        'hours_worked': ('Hours Worked',), 'full_time_equivalent': ('Full-Time Equivalent',),
        'postal_code_range': ('Postal Code Range', 'Postal Code Ranges'),
        'service_area': ('Service Area', 'Service Areas'),
    }
    references = {label: [item.name for item in records[key]]
                  for key, aliases in labels.items() for label in aliases}
    converters = {
        'postal_code_range': (service, 'postal_code_range', 'postal_code_ranges', {}),
        'service_area': (service, 'service_area', 'service_areas', {}),
        'age': (factors, 'age', 'age_factors', {}),
        'compensation_level': (factors, 'compensation', 'compensation_factors', {'package_benefit_balance_names': set()}),
        'length_of_service': (additional, 'length_of_service', 'length_of_service_factors', {}),
        'combined_age_los': (additional, 'combined_age_los', 'combined_age_los_factors',
                             {'age_factor_names': names['age'], 'los_factor_names': names['length_of_service']}),
        'hours_worked': (additional, 'hours_worked', 'hours_worked_factors', {'package_benefit_balance_names': set()}),
        'full_time_equivalent': (additional, 'fte', 'fte_factors', {}),
    }
    roots = {}
    for key, (module, template_name, converter_name, kwargs) in converters.items():
        if not records[key]:
            roots[key] = ET.Element(EMPTY_ROOTS[key])
            continue
        path = PARENT / 'assets/plan-copy' / engine.excel_to_plan_copy_package.SAMPLE_BASENAMES[key]
        template = getattr(module, 'load_' + template_name + '_template')(path)
        args = [template, records[key]]
        if key not in {'postal_code_range', 'combined_age_los'}:
            args.append(resolver)
        try:
            roots[key] = getattr(module, 'convert_' + converter_name)(*args, **kwargs)
        except ValueError as exc:
            # Offer scope reduction only for the confirmed nested-lookup defect.
            # Auth, transport, unknown schema/data errors and writes remain blockers.
            if ('HCM_LOOKUPS REST lookup: response has no lookupCodes array.' in str(exc)
                    and str(exc).startswith('Lookup resolution failed (catalog mismatch)')):
                raise SupportingLookupFailure(key, str(exc)) from exc
            raise
    return roots, references


def check_names(transport, names):
    """All visible pages, across usages; failures never mean an empty inventory."""
    wanted = {name.strip().casefold() for name in names}
    offset, seen = 0, set()
    while True:
        query = urllib.parse.urlencode({'fields': 'EligyPrflId,Name', 'onlyData': 'true',
                                       'orderBy': 'EligyPrflId', 'limit': 200, 'offset': offset})
        body = transport.request('GET', LOV + '?' + query, expected={200}, stage='name-check').body
        if not isinstance(body, dict) or not isinstance(body.get('items'), list) or type(body.get('hasMore')) is not bool:
            raise ValueError('Malformed eligibility profile inventory; creation is blocked.')
        rows = body['items']
        if body['hasMore'] and not rows:
            raise ValueError('Empty nonterminal eligibility profile page.')
        for row in rows:
            if not isinstance(row, dict) or not isinstance(row.get('Name'), str) or not row['Name'].strip():
                raise ValueError('Eligibility profile inventory lacks a valid name.')
            identifier = str(row.get('EligyPrflId') or '').strip()
            if not identifier or identifier in seen:
                raise ValueError('Missing or duplicate eligibility profile identifier.')
            seen.add(identifier)
            if row['Name'].strip().casefold() in wanted:
                raise ValueError('The eligibility profile name you entered is already in use. The name must be unique within the enterprise')
        if not body['hasMore']:
            return len(seen)
        offset += len(rows)


def create_session(args, sources, config, run_id, binding, hook, sessions):
    engine = module_at('communicate_session_parent', PARENT / 'scripts/eligibility.py')
    try:
        return _create_session(args, sources, config, run_id, binding, hook, sessions, engine)
    except engine.plan_copy_import.PlanCopyImportError as exc:
        raise classified_error(exc, sessions) from exc


def classified_error(exc, sessions):
    error = sessions.Error(exc.stage, exc.message)
    error.failure_class = exc.failure_class
    return error


def _create_session(args, sources, config, run_id, binding, hook, sessions, engine):
    prompt_mode = getattr(args, 'prompt_intake', False)
    if len(sources) != 1 or sources[0].suffix.lower() != ('.json' if prompt_mode else '.xlsx'):
        raise sessions.Error('source-selection', 'Require one XLSX workbook or the in-memory prompt intake source.')
    if args.task_name != TASK_NAME or args.allow_readiness_override:
        raise sessions.Error('task-validation', 'Communicate requires its exact task and no readiness override.')
    if args.business_object or args.cx_import or args.cx_import_object_code or args.cx_import_high_volume_load or args.mapping_edit or args.accept_mapping_review:
        raise sessions.Error('source-selection', 'Generic loader routing/mapping options cannot be used for Communicate Plan Copy.')
    plan = hook.data_load(args.task_context, args.task_name, args.sequence, False)['taskValidation']
    expected_skill = str(SKILL.relative_to(ROOT) / 'SKILL.md')
    if plan.get('taskCode') != TASK_CODE or plan.get('skillPath') != expected_skill:
        raise sessions.Error('task-validation', 'Communicate task code and skill must match the selected task context.')
    preparation = module_at('communicate_profile_preparation', SKILL / 'scripts/profile_preparation.py')
    xml, mapping, importer = engine.excel_to_plan_copy_xml, engine.excel_to_plan_copy_map_xml, engine.plan_copy_import
    if prompt_mode:
        intake = module_at('communicate_prompt_intake', SKILL / 'scripts/prompt_intake.py')
        try:
            rows, effective = intake.normalize(json.loads(sources[0].content), xml, effective_date=args.effective_date)
            profiles = preparation.validate_rows(xml, rows)
        except ValueError as exc:
            error = sessions.Error('prompt-intake', str(exc))
            error.failure_class = 'input_validation'
            raise error from exc
        excluded, supporting = [], {key: [] for key in EMPTY_ROOTS}
    else:
        profiles, excluded, supporting = read_profiles(sources[0], engine, preparation,
            exclude_supporting=args.exclude_supporting_tabs,
            include_supporting=getattr(args, 'include_supporting_tab', None))
        effective = date.fromisoformat(args.effective_date).isoformat() if args.effective_date else date.today().isoformat()
    scope_exclusions = None
    affected_tabs = getattr(args, 'exclude_affected_tab', None)
    if affected_tabs:
        profiles, supporting, scope_exclusions = preparation.plan_exclusions(
            xml, profiles, supporting, affected_tabs, args.exclusion_reason)
        if scope_exclusions['emptyProfiles']:
            raise sessions.Error('input-validation', 'Exclusion would leave a profile without criteria; refine the scope instead.')
        excluded = list(dict.fromkeys([*excluded, *scope_exclusions['excludedTabs']]))
    # Capture the same already validated OAuth configuration used by Core.
    props = copy.deepcopy(config['auth'].properties)
    contract = replace(importer.load_openapi_contract(PARENT / 'references/plan-copy.openapi.json'), base_url=config['host'])
    transport = importer.FusionSession(props, args)
    check_names(transport, [p.name for p in profiles])

    class CapturedResolver(xml.FusionLookupResolver):
        def __init__(self):
            super().__init__(active_date=date.fromisoformat(effective))
            self._props = props
            self._session = transport._client

    resolver = CapturedResolver()
    try:
        roots, references = prepare_supporting(engine, supporting, resolver)
    except SupportingLookupFailure as exc:
        tab = preparation.SUPPORTING_TABS[exc.key]
        _, _, proposal = preparation.plan_exclusions(xml, profiles, supporting, [tab], str(exc))
        error = sessions.Error('reference-validation', str(exc))
        error.failure_class = 'catalog_mismatch'
        error.exclusion_proposal = proposal
        raise error from exc
    tree = preparation.render_profiles(xml, xml.load_template(PARENT / 'assets/plan-copy/BEN_ELIGY_PRFL.xml'),
                                       profiles, resolver, references)
    map_tree = mapping.convert_plan_copy_map(
        mapping.load_map_template(PARENT / 'assets/plan-copy/BEN_PL_COPY_MAP.xml'), profiles,
        mapping.load_plan_copy_map_contract(PARENT / 'references/eligibility-profile-mapping-reference'), CapturedResolver())
    roots.update(eligibility=tree, map=map_tree)
    # XML is captured in memory; archive serialization occurs only after approval.
    xml_contents = {key: xml.render_xml_bytes(root) for key, root in roots.items()}
    metadata = importer.build_metadata(package_name='communicate_eligibility.zip',
        effective_date=effective, import_name=None, import_prefix='COMM_ELIG_')

    class PlanCopySession(sessions.LoadSession):
        def __init__(self):
            self.xml_contents = xml_contents
            self.profile_records = [asdict(p) for p in profiles]
            self.supporting_records = {k: [asdict(item) for item in rows] for k, rows in supporting.items()}
            self.excluded = excluded
            self.scope_exclusions = scope_exclusions
            self.contract = contract
            self.import_metadata = metadata
            self.transport = transport
            self.recovery = {}
            self.failure = {}
            super().__init__(sources, (), config, run_id, plan, binding, hook=hook)

        def execution_record(self):
            return {**super().execution_record(), 'planCopy': {
                'xml': {k: v.decode('utf-8') for k, v in self.xml_contents.items()},
                'profiles': self.profile_records, 'supporting': self.supporting_records, 'excludedTabs': self.excluded,
                'scopeExclusions': self.scope_exclusions,
                'contract': asdict(self.contract) | {'path': str(self.contract.path)},
                'metadata': self.import_metadata,
                'transportTarget': {k: self.transport.props.get(k) for k in
                    ('restBaseUrl', 'environment', 'scope', 'clientId')}}}

        def preview_report(self):
            def cell(value):
                return (str(value).replace('&', '&amp;').replace('<', '&lt;')
                        .replace('>', '&gt;').replace('|', '&#124;')
                        .replace('\r', ' ').replace('\n', ' '))

            question = 'Do you want to proceed with the data load?'
            validation = super().preview_report().removesuffix(question).rstrip()
            lines = [validation, '', '## Profile data', '',
                     f'Effective date: {cell(effective)}']
            for index, profile in enumerate(self.profile_records, 1):
                lines.extend(['', f'### Profile {index}', '',
                              '| Field | Value |', '|---|---|'])
                for label, key in [('Profile name', 'name'), ('Description', 'description'),
                                   ('Status', 'status'), ('Profile type', 'profile_type'),
                                   ('Usage', 'profile_usage'),
                                   ('Assignment to use', 'assignment_to_use')]:
                    lines.append(f'| {label} | {cell(profile[key])} |')
                lines.extend(['', '| Criterion | Value | Sequence | Exclude |',
                              '|---|---|---|---|'])
                for criterion in profile['criteria']:
                    lines.append('| ' + ' | '.join(cell(criterion[key]) for key in
                                 ('kind', 'name', 'sequence', 'exclude')) + ' |')
            populated = {key: rows for key, rows in self.supporting_records.items() if rows}
            if populated:
                lines.extend(['', '## Supporting setup data', ''])
                for key, rows in populated.items():
                    lines.extend([f'### {cell(key)}', '', '| Field | Value |', '|---|---|'])
                    for index, record in enumerate(rows, 1):
                        for field, value in record.items():
                            lines.append(f'| {index}. {cell(field)} | {cell(value)} |')
                    lines.append('')
            if self.excluded:
                lines.extend(['', 'Excluded supporting tabs: ' +
                              ', '.join(cell(name) for name in self.excluded)])
            if self.scope_exclusions:
                report = self.scope_exclusions
                lines.extend(['', '## Excluded affected data', '',
                              'Reason: ' + cell(report['reason']), '',
                              cell(report['populationImpact']), '',
                              '| Supporting tab | Removed object |', '|---|---|'])
                for item in report['removedObjects']:
                    lines.append('| ' + cell(item['tab']) + ' | ' + cell(item['name']) + ' |')
                lines.extend(['', '| Profile | Removed criterion | Value | Sequence | Exclude |',
                              '|---|---|---|---|---|'])
                for item in report['removedCriteria']:
                    lines.append('| ' + ' | '.join(cell(item[k]) for k in
                                 ('profile', 'kind', 'name', 'sequence', 'exclude')) + ' |')
            lines.extend(['', question])
            return '\n'.join(lines)

        def event(self):
            return {**super().event(), 'records': copy.deepcopy(self.profile_records),
                    'nativeSources': [{'source': k, 'text': v.decode('utf-8')} for k, v in self.xml_contents.items()],
                    'supportingRecords': copy.deepcopy(self.supporting_records),
                    'excludedTabs': self.excluded, 'scopeExclusions': copy.deepcopy(self.scope_exclusions),
                    'referenceValidation': 'passed',
                    'nameValidation': 'passed', 'effectiveDate': effective}

        def release(self):
            super().release()
            self.xml_contents = self.profile_records = self.supporting_records = self.excluded = self.import_metadata = None
            self.contract = self.transport = None
            self.scope_exclusions = None

        def result_context(self):
            return {'recovery': copy.deepcopy(self.recovery), **self.failure}

        def _handle(self, command):
            # Core retains preview/rules/cancel/status, locking and expiry. Only
            # native approval dispatch differs from its standard UCM executor.
            if not isinstance(command, dict) or command.get('command') != 'approve':
                return super()._handle(command)
            if self.check_expiry() or self.state in sessions.TERMINAL:
                raise sessions.Error('approval', 'Session is closed. Validate and approve again.')
            if set(command) != {'command', 'previewId'}:
                raise sessions.Error('approval', 'Approval requires only command and previewId.')
            if self.state != 'awaiting_approval' or command['previewId'] != self.preview_id:
                raise sessions.Error('approval', 'Approval must identify the current pending preview.')
            if (sessions.digest(self.execution_record()) != self._execution_digest or
                    self.hook.session_preview_digest(self.preview) != self._preview_digest):
                self.finish('failure')
                raise sessions.Error('approval', 'Session data or preview changed. Validate and approve again.')
            self.require_connection()
            self.approval = self.hook.approve_session_preview(self.preview)
            self.hook.verify_session_approval(self.preview, self.approval)
            self.state = 'submitting'
            self.submission_started = True
            try:
                report = self.submit()
                self.finish('success')
                return {'state': 'success', 'markdown': report, **self.result_context()}
            except BaseException:
                self.finish('cancelled' if self._cancellation.is_set() else 'failure')
                raise

        def submit(self):
            if self.state != 'submitting' or not self.submission_started:
                raise sessions.Error('approval', 'Native submission requires live session approval.')
            self.hook.verify_session_approval(self.preview, self.approval)
            self.require_connection()
            check_names(self.transport, [p['name'] for p in self.profile_records])
            package = engine.excel_to_plan_copy_package.build_eligibility_import_package(
                **{k + '_contents': v for k, v in self.xml_contents.items()})
            engine.excel_to_plan_copy_package.validate_import_package(package)
            objects = importer.summarize_import_objects(package)
            owner = self

            class GuardedTransport:
                props = transport.props

                def request(self, method, *a, **kw):
                    try:
                        owner.require_connection()
                    except sessions.Error as exc:
                        raise importer.PlanCopyImportError('approval blocker', 'session-connection',
                            'Session cancelled or disconnected; no further writes were attempted.') from exc
                    if method != 'GET':
                        kw['retry_auth'] = False
                    return transport.request(method, *a, **kw)

            try:
                result = importer.execute_import(session=GuardedTransport(), contract=self.contract,
                    archive_contents=package, metadata=self.import_metadata, import_objects=objects,
                    wait_seconds=1800, poll_interval=10,
                    approve_upload=lambda preview: self.hook.verify_session_approval(self.preview, self.approval))
            except importer.PlanCopyImportError as exc:
                self.recovery = {'planCopyName': self.import_metadata['Name'],
                                 'environment': config['host'], **copy.deepcopy(exc.identifiers)}
                self.failure = {'failureClass': exc.failure_class, 'stage': exc.stage}
                raise classified_error(exc, sessions) from exc
            if result.get('finalStatus') != 'SUCCESS':
                raise sessions.Error('plan-copy-result', 'Plan Copy import did not confirm success.')
            self.recovery = result
            names = ', '.join(p['name'] for p in self.profile_records)
            return f'Employee Communications eligibility profile import succeeded: **{names}**. Effective date: {effective}.'

    return PlanCopySession()


def parse_args(argv, sessions):
    parser = argparse.ArgumentParser(description='Employee Communications profile-only Plan Copy live session.')
    parser.add_argument('source_path', type=Path, nargs='?')
    parser.add_argument('--prompt-intake', action='store_true',
                        help='Read one interpreted JSON intake line from stdin; keep source data in memory.')
    parser.add_argument('--interactive-session', action='store_true', required=True)
    parser.add_argument('--exclude-supporting-tabs', action='store_true',
                        help='Use only when the user explicitly excludes populated supporting tabs.')
    parser.add_argument('--include-supporting-tab', action='append', choices=SUPPORTING,
                        help='Include only the explicitly selected supporting tabs; repeat for multiple tabs.')
    parser.add_argument('--exclude-affected-tab', action='append', choices=SUPPORTING,
                        help='User-selected tab to exclude with dependent objects and profile criteria; repeat as needed.')
    parser.add_argument('--exclusion-reason', help='Reviewed lookup failure or scope-reduction reason, bound to import approval.')
    parser.add_argument('--effective-date', help='YYYY-MM-DD; defaults to today.')
    parser.add_argument('--task-context', type=Path, required=True)
    parser.add_argument('--task-name', default=TASK_NAME)
    parser.add_argument('--sequence', type=int, required=True)
    parser.add_argument('--run-config', type=Path, default=sessions.loader.DEFAULT_RUN_CONFIG)
    sessions.metadata.add_oauth_arguments(parser)
    parser.set_defaults(allow_readiness_override=False, business_object=None, cx_import=False,
        cx_import_object_code=None, cx_import_high_volume_load=False, mapping_edit=[], accept_mapping_review=False)
    args = parser.parse_args(argv)
    if args.prompt_intake == bool(args.source_path):
        parser.error('Select either one workbook path or --prompt-intake.')
    if args.prompt_intake and (args.exclude_supporting_tabs or args.include_supporting_tab):
        parser.error('Prompt intake cannot create supporting objects or select workbook tabs.')
    if args.exclude_supporting_tabs and args.include_supporting_tab:
        parser.error('--include-supporting-tab cannot be combined with --exclude-supporting-tabs.')
    if args.exclude_affected_tab:
        if args.prompt_intake or args.exclude_supporting_tabs or args.include_supporting_tab:
            parser.error('--exclude-affected-tab requires workbook mode without other supporting-tab scope flags.')
        if not args.exclusion_reason or not args.exclusion_reason.strip():
            parser.error('--exclude-affected-tab requires --exclusion-reason.')
    elif args.exclusion_reason is not None:
        parser.error('--exclusion-reason requires --exclude-affected-tab.')
    if args.sequence < 1:
        parser.error('--sequence must be positive.')
    return args


def from_arguments(args, sessions):
    if getattr(args, 'prompt_intake', False):
        spec = args.__dict__.pop('prompt_spec')
        source = sessions.SourceSnapshot(Path('prompt-intake.json').absolute(),
                                        json.dumps(spec, ensure_ascii=False, allow_nan=False).encode('utf-8'))
    else:
        source = sessions.SourceSnapshot.capture(args.source_path.expanduser())
    config = sessions.loader.read_config(args.properties, **sessions.metadata.oauth_kwargs(args))
    run_id = sessions.metadata.read_run_id(args.run_config)
    hook = sessions.task_hook_module()
    binding = hook.runbook_from_task_context(args.task_context)
    if str(run_id) != binding['workerJourneyId'] or hook.require_runbook_binding(binding)['serverUrl'].rstrip('/') != config['host'].rstrip('/'):
        raise sessions.Error('task-validation', 'Selected project does not match the configured environment and Run Book.')
    return create_session(args, (source,), config, run_id, binding, hook, sessions)


def run_session(args, sessions, *, factory=None, input_stream=None, output_stream=None):
    """Use the unchanged Core runner; emit Communicate recovery context after a failure."""
    output_stream = output_stream or sys.stdout
    retained = []
    setup_failure = {}

    def capture(args):
        try:
            session = factory(args) if factory else from_arguments(args, sessions)
        except sessions.Error as exc:
            if hasattr(exc, 'failure_class'):
                setup_failure.update(failureClass=exc.failure_class, stage=exc.stage)
            if hasattr(exc, 'exclusion_proposal'):
                setup_failure['exclusionProposal'] = exc.exclusion_proposal
            raise
        retained.append(session)
        return session

    try:
        return sessions.run_session(args, factory=capture, input_stream=input_stream,
                                    output_stream=output_stream)
    finally:
        if retained and retained[0].state != 'success' and (retained[0].recovery or retained[0].failure):
            output_stream.write(json.dumps({'state': retained[0].state,
                                           **retained[0].result_context()}) + '\n')
            output_stream.flush()
        elif setup_failure:
            output_stream.write(json.dumps({'state': 'failure', **setup_failure}) + '\n')
            output_stream.flush()


def load_core_sessions():
    """Select the fixed Core session provider before importing any helper code."""
    core_scripts = ROOT / 'core/data-loader/scripts'
    if str(core_scripts) in sys.path:
        sys.path.remove(str(core_scripts))
    sys.path.insert(0, str(core_scripts))
    try:
        expected = core_scripts / 'load_session.py'
        spec = importlib.util.find_spec('load_session')
        if (spec is None or spec.origin is None or Path(spec.origin).resolve() != expected
                or ('load_session' in sys.modules
                    and Path(getattr(sys.modules['load_session'], '__file__', '')).resolve() != expected)):
            raise ImportError('Core session provider must originate from the repository Data Loader scripts.')
    except (ValueError, TypeError, OSError, RuntimeError):
        raise ImportError('Core session provider must originate from the repository Data Loader scripts.') from None
    import load_session
    return load_session


def main(argv=None):
    sessions = load_core_sessions()
    args = parse_args(argv, sessions)
    if args.prompt_intake:
        try:
            line = sys.stdin.readline(1024 * 1024 + 1)
            if len(line.encode('utf-8')) > 1024 * 1024 or not line.endswith('\n'):
                raise ValueError('Prompt intake requires one JSON line of at most 1 MiB.')
            args.prompt_spec = json.loads(line)
            del line
        except (ValueError, UnicodeError):
            print(json.dumps({'state': 'failure', 'failureClass': 'input_validation',
                              'stage': 'prompt-intake', 'message': 'Invalid or missing prompt intake JSON line.'}))
            return 1
    return run_session(args, sessions)


if __name__ == '__main__':
    raise SystemExit(main())
