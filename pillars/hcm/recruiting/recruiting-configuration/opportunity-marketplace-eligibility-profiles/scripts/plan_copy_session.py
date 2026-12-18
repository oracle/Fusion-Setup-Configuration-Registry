"""OM Plan Copy adapter for the shared, memory-only Data Loader session.

No saved approvals, source rewrites, temporary packages, or write retries.
The parent owns XML contracts and Plan Copy execution. OM owns the native
approval dispatch, reusing unchanged Core session and Task Hook APIs.
"""
from __future__ import annotations

import argparse
import copy
from contextlib import closing
from dataclasses import asdict, replace
from datetime import date
import importlib.util
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import urllib.parse
import xml.etree.ElementTree as ET

SKILL = Path(__file__).resolve().parents[1]
ROOT = SKILL.parents[4]
PARENT = ROOT / 'pillars/hcm/benefits-configuration/benefits-eligibility/eligibility-profiles'
DATA_LOADER_SCRIPTS = ROOT / 'core/data-loader/scripts'
if str(DATA_LOADER_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(DATA_LOADER_SCRIPTS))
import processing_limits as processing

TASK_CODE = 'ORA_IRC_MP_ELIGIBILITY_PROFILE'
TASK_NAME = 'Opportunity Marketplace Eligibility Profiles'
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


@processing.scoped
def read_eligibility_workbook(source):
    """Collect native Benefits tables without assuming the first row is a header.

    Core's unchanged worker owns archive/XML validation, dates and parsing
    limits. OM only assembles its title-first rows for the parent table parsers.
    SourceSnapshot inputs are read from captured bytes, never reopened.
    """
    content = processing.read_source(source)
    sheets = []
    with closing(processing.worker_events('xlsx', content, str(source))) as events:
        for event in events:
            if 'sheet' in event:
                title, state = event['sheet'], event['state']
                captured, output_cells = [], 0
            elif 'number' in event:
                values = {int(key): value for key, value in event['values'].items() if value != ''}
                if not values:
                    continue
                width = max(values) + 1
                # Bound dense rows independently of the guarded sparse XML scan.
                output_cells += width
                if output_cells > 1_000_000:
                    raise ValueError(f'Worksheet {title} exceeds the output cell limit (1000000).')
                captured.append((event['number'], tuple(values.get(i, '') for i in range(width))))
            elif 'end_sheet' in event:
                captured.sort(key=lambda item: item[0])
                if captured and captured[0][0] != 1:
                    captured.insert(0, (1, ()))
                sheets.append(SimpleNamespace(title=title, state=state,
                    rows=tuple(row for _, row in captured),
                    source_row_numbers=tuple(number for number, _ in captured)))
    return SimpleNamespace(sheets=tuple(sheets))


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
    # The title and grouped headings precede the native eligibility header.
    workbook = read_eligibility_workbook(source)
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
            if xml._criterion_key(criterion.kind) not in xml.CRITERION_SPECS:
                raise ValueError(f'Unsupported OM criterion: {criterion.kind}')
    service.validate_service_area_postal_ranges(supporting["service_area"], supporting["postal_code_range"])
    return profiles, excluded, supporting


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
        roots[key] = getattr(module, 'convert_' + converter_name)(*args, **kwargs)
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
    engine = module_at('om_session_parent', PARENT / 'scripts/eligibility.py')
    try:
        return _create_session(args, sources, config, run_id, binding, hook, sessions, engine)
    except engine.plan_copy_import.PlanCopyImportError as exc:
        raise sessions.Error(exc.stage, exc.message) from exc


def _create_session(args, sources, config, run_id, binding, hook, sessions, engine):
    if len(sources) != 1 or sources[0].suffix.lower() != '.xlsx':
        raise sessions.Error('source-selection', 'OM profile creation requires one XLSX workbook.')
    if args.task_name != TASK_NAME or args.allow_readiness_override:
        raise sessions.Error('task-validation', 'OM requires its exact task and no readiness override.')
    if args.business_object or args.cx_import or args.cx_import_object_code or args.cx_import_high_volume_load or args.mapping_edit or args.accept_mapping_review:
        raise sessions.Error('source-selection', 'Generic loader routing/mapping options cannot be used for OM Plan Copy.')
    plan = hook.data_load(args.task_context, args.task_name, args.sequence, False)['taskValidation']
    expected_skill = str(SKILL.relative_to(ROOT) / 'SKILL.md')
    if plan.get('taskCode') != TASK_CODE or plan.get('skillPath') != expected_skill:
        raise sessions.Error('task-validation', 'OM task code and skill must match the selected task context.')
    preparation = module_at('om_profile_preparation', SKILL / 'scripts/profile_preparation.py')
    xml, mapping, importer = engine.excel_to_plan_copy_xml, engine.excel_to_plan_copy_map_xml, engine.plan_copy_import
    profiles, excluded, supporting = read_profiles(sources[0], engine, preparation,
        exclude_supporting=args.exclude_supporting_tabs,
        include_supporting=getattr(args, 'include_supporting_tab', None))
    effective = date.fromisoformat(args.effective_date).isoformat() if args.effective_date else date.today().isoformat()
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
    roots, references = prepare_supporting(engine, supporting, resolver)
    tree = preparation.render_profiles(xml, xml.load_template(PARENT / 'assets/plan-copy/BEN_ELIGY_PRFL.xml'),
                                       profiles, resolver, references)
    map_tree = mapping.convert_plan_copy_map(
        mapping.load_map_template(PARENT / 'assets/plan-copy/BEN_PL_COPY_MAP.xml'), profiles,
        mapping.load_plan_copy_map_contract(PARENT / 'references/eligibility-profile-mapping-reference'), CapturedResolver())
    roots.update(eligibility=tree, map=map_tree)
    # XML is captured in memory; archive serialization occurs only after approval.
    xml_contents = {key: xml.render_xml_bytes(root) for key, root in roots.items()}
    metadata = importer.build_metadata(package_name='opportunity_marketplace_eligibility.zip',
        effective_date=effective, import_name=None, import_prefix='OM_ELIG_')

    class PlanCopySession(sessions.LoadSession):
        def __init__(self):
            self.xml_contents = xml_contents
            self.profile_records = [asdict(p) for p in profiles]
            self.supporting_records = {k: [asdict(item) for item in rows] for k, rows in supporting.items()}
            self.excluded = excluded
            self.contract = contract
            self.import_metadata = metadata
            self.transport = transport
            self.recovery = {}
            super().__init__(sources, (), config, run_id, plan, binding, hook=hook)

        def execution_record(self):
            return {**super().execution_record(), 'planCopy': {
                'xml': {k: v.decode('utf-8') for k, v in self.xml_contents.items()},
                'profiles': self.profile_records, 'supporting': self.supporting_records, 'excludedTabs': self.excluded,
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
            lines.extend(['', question])
            return '\n'.join(lines)

        def event(self):
            return {**super().event(), 'records': copy.deepcopy(self.profile_records),
                    'nativeSources': [{'source': k, 'text': v.decode('utf-8')} for k, v in self.xml_contents.items()],
                    'supportingRecords': copy.deepcopy(self.supporting_records),
                    'excludedTabs': self.excluded, 'referenceValidation': 'passed',
                    'nameValidation': 'passed', 'effectiveDate': effective}

        def release(self):
            super().release()
            self.xml_contents = self.profile_records = self.supporting_records = self.excluded = self.import_metadata = None
            self.contract = self.transport = None

        def result_context(self):
            return {'recovery': copy.deepcopy(self.recovery)}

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
            try:
                self.hook.require_runbook_binding(self.binding)
            except (OSError, ValueError):
                self.finish('failure')
                raise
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
                self.recovery = copy.deepcopy(exc.identifiers)
                raise sessions.Error(exc.stage, exc.message) from exc
            if result.get('finalStatus') != 'SUCCESS':
                raise sessions.Error('plan-copy-result', 'Plan Copy import did not confirm success.')
            self.recovery = result
            names = ', '.join(p['name'] for p in self.profile_records)
            return f'Opportunity Marketplace eligibility profile import succeeded: **{names}**. Effective date: {effective}.'

    return PlanCopySession()


def parse_args(argv, sessions):
    parser = argparse.ArgumentParser(description='Opportunity Marketplace profile-only Plan Copy live session.')
    parser.add_argument('source_path', type=Path)
    parser.add_argument('--interactive-session', action='store_true', required=True)
    parser.add_argument('--exclude-supporting-tabs', action='store_true',
                        help='Use only when the user explicitly excludes populated supporting tabs.')
    parser.add_argument('--include-supporting-tab', action='append', choices=SUPPORTING,
                        help='Include only the explicitly selected supporting tabs; repeat for multiple tabs.')
    parser.add_argument('--effective-date', help='YYYY-MM-DD; defaults to today.')
    parser.add_argument('--task-context', type=Path, required=True)
    parser.add_argument('--task-name', default=TASK_NAME)
    parser.add_argument('--sequence', type=int, required=True)
    parser.add_argument('--run-config', type=Path, default=None,
                        help='Deprecated and ignored; the selected project supplies the Run Book ID.')
    sessions.metadata.add_oauth_arguments(parser)
    parser.set_defaults(allow_readiness_override=False, business_object=None, cx_import=False,
        cx_import_object_code=None, cx_import_high_volume_load=False, mapping_edit=[], accept_mapping_review=False)
    args = parser.parse_args(argv)
    if args.run_config is not None:
        print('--run-config is deprecated and ignored; the Run Book ID comes from the selected project state.',
              file=sys.stderr)
    if args.exclude_supporting_tabs and args.include_supporting_tab:
        parser.error('--include-supporting-tab cannot be combined with --exclude-supporting-tabs.')
    if args.sequence < 1:
        parser.error('--sequence must be positive.')
    return args


def from_arguments(args, sessions):
    source = sessions.SourceSnapshot.capture(args.source_path.expanduser())
    config = sessions.loader.read_config(args.properties, **sessions.metadata.oauth_kwargs(args))
    hook = sessions.task_hook_module()
    binding = hook.runbook_from_task_context(args.task_context)
    if hook.require_runbook_binding(binding)['serverUrl'].rstrip('/') != config['host'].rstrip('/'):
        raise sessions.Error('task-validation', 'Selected project does not match the configured environment and Run Book.')
    run_id = binding['workerJourneyId']
    return create_session(args, (source,), config, run_id, binding, hook, sessions)


def run_session(args, sessions, *, factory=None, input_stream=None, output_stream=None):
    """Use the unchanged Core runner; emit OM recovery context after a failure."""
    output_stream = output_stream or sys.stdout
    retained = []

    def capture(args):
        session = factory(args) if factory else from_arguments(args, sessions)
        retained.append(session)
        return session

    try:
        return sessions.run_session(args, factory=capture, input_stream=input_stream,
                                    output_stream=output_stream)
    finally:
        if retained and retained[0].state != 'success' and retained[0].recovery:
            output_stream.write(json.dumps({'state': retained[0].state,
                                           **retained[0].result_context()}) + '\n')
            output_stream.flush()


def main(argv=None):
    sys.path.insert(0, str(ROOT / 'core/data-loader/scripts'))
    import load_session as sessions
    args = parse_args(argv, sessions)
    return run_session(args, sessions)


if __name__ == '__main__':
    raise SystemExit(main())
