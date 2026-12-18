"""Compose Core sessions with Learning business-workbook preparation.

Learning normalizes supported business sheets and supplies task validation. Core
owns capture, parsing, authentication, preview, approval and submission. Transport
callbacks add connection-close diagnostics without replacing Core functions.
"""
from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[5]
CORE_SCRIPTS = REPO / 'core/data-loader/scripts'
sys.path.insert(0, str(CORE_SCRIPTS))
sys.path.insert(0, str(REPO / 'pillars/hcm/learning-management/learning-resources/scripts'))
from learning_core import task_hook_module, session_module
import learning_security
core = session_module()


def call_core(function, *args, error_stage, **kwargs):
    """Add one sanitized diagnostic around one Core call; never retry it."""
    try:
        return function(*args, **kwargs)
    except ConnectionError as error:
        raise core.Error(error_stage,
            'HTTP connection closed without response; request outcome is uncertain.') from error


def metadata_read_once(url):
    """Retain Core's no-replay policy for its action-like FSCR finder GET.

    Core detects its default getter by identity; a callback must carry this
    policy explicitly. Ordinary describe/list GETs retain Core's read refresh.
    """
    import learning_resources_transport as transport
    return transport.metadata_read_once(url)


def get_json(url, auth, *, stage):
    import learning_resources_transport as transport
    if transport.routing_decision(url)['route'] == 'direct':
        return transport.get_json(url, auth, stage=stage)
    if metadata_read_once(url):
        return call_core(core.metadata.request_json, url, auth, error_stage=stage,
                         stage=stage, refresh_http_statuses=frozenset())
    return call_core(core.metadata.get_json, url, auth, error_stage=stage, stage=stage)


def get_bytes(url, auth, *, stage):
    import learning_resources_transport as transport
    if transport.routing_decision(url)['route'] == 'direct':
        return transport.get_bytes(url, auth, stage=stage)
    return call_core(core.metadata.get_bytes, url, auth, error_stage=stage, stage=stage)


def post_once(url, payload, auth, *, stage):
    import learning_resources_transport as transport
    if transport.routing_decision(url)['route'] == 'direct':
        return transport.post_once(url, payload, auth, stage=stage)
    return call_core(core.post_once, url, payload, auth, error_stage=stage, stage=stage)


def upload_once(url, prepared, auth, **kwargs):
    learning_security.safe_filename(prepared.file_name)
    import learning_resources_transport as transport
    if transport.routing_decision(url)['route'] == 'direct':
        return transport.upload_once(url, prepared, auth, **kwargs)
    return call_core(core.upload_once, url, prepared, auth, error_stage='ucm-upload', **kwargs)


def learning_task_code_supported(config, *, getter):
    """Check the Learning Run Book parameter through Core's read callback.

    Core's parent version has no public capability helper. Inspect only the
    advertised initiateDataLoad action; unrelated action fields cannot enable
    Learning task attribution. This query never submits or changes a task.
    """
    try:
        described = getter(config['host'] + core.loader.DATA_LOADER_DATA_SETS_DESCRIBE_PATH,
                           config['auth'], stage='data-load-initiation-metadata')
    except core.Error:
        return False
    if not isinstance(described, dict):
        return False
    resources = described.get('Resources', described.get('resources', {}))
    resource = resources.get('dataLoaderDataSets', {}) if isinstance(resources, dict) else {}
    candidates = [described, resource]
    if isinstance(resource, dict):
        candidates.append(resource.get('collection', {}))
    actions = []
    for candidate in candidates:
        if not isinstance(candidate, dict):
            continue
        definitions = candidate.get('actions', candidate.get('Actions', {}))
        if isinstance(definitions, dict) and isinstance(definitions.get('initiateDataLoad'), dict):
            actions.append(definitions['initiateDataLoad'])
        elif isinstance(definitions, list):
            actions.extend(item for item in definitions if isinstance(item, dict)
                           and item.get('name') == 'initiateDataLoad')
    if len(actions) != 1:
        return False
    action = actions[0]
    parameters = action.get('parameters', [])
    named = isinstance(parameters, list) and any(isinstance(item, dict)
        and item.get('name') == 'runBookTaskCode' for item in parameters)
    body = action.get('requestBody', {})
    properties = body.get('properties', {}) if isinstance(body, dict) else {}
    return named or (isinstance(properties, dict) and 'runBookTaskCode' in properties)


def create_session(args, *, getter=get_json, byte_getter=get_bytes,
                   poster=post_once, uploader=upload_once, hook=None):
    """Wire Core's existing callbacks without changing its factory or transport.

    Core's CLI factory does not expose these callbacks. Keep this assembly local;
    do not reimplement source/ZIP parsing, task checks or approval state here.
    """
    paths = [Path(args.source_path).expanduser()] if args.source_path else [Path(p).expanduser() for p in args.ide_file]
    sources = tuple(core.SourceSnapshot.capture(p) for p in paths)
    if not sources:
        raise core.Error('source-selection', 'Supply at least one source file.')
    companion_paths = getattr(args, 'companion_file', ())
    if companion_paths:
        capture_companions = getattr(core, 'capture_companion_sources', None)
        if not callable(capture_companions):
            raise core.Error('source-selection', 'The selected Core version does not support companion sources.')
        sources += capture_companions(companion_paths)
    config = learning_security.checked_config(core.loader.read_config(args.properties, **core.metadata.oauth_kwargs(args)))
    hook = hook or task_hook_module()
    binding = hook.runbook_from_task_context(args.task_context)
    run_id = binding['workerJourneyId']
    if hook.require_runbook_binding(binding)['serverUrl'].rstrip('/') != config['host'].rstrip('/'):
        raise core.Error('task-validation', 'Selected project does not match the configured environment and Run Book.')
    plan = hook.data_load(args.task_context, args.task_name, args.sequence,
                          args.allow_readiness_override)['taskValidation']
    business_owner = None
    selected_session = core.LoadSession
    prepared_business = None
    if (plan.get('taskCode') == 'CUSTOM_LEARNING_PATHS' and len(sources) == 1
            and sources[0].suffix.lower() == '.xlsx'):
        catalog_scripts = REPO / 'pillars/hcm/learning-management/learning-catalog/scripts'
        if str(catalog_scripts) not in sys.path:
            sys.path.insert(0, str(catalog_scripts))
        import learning_path_workbook_session as path_workbook
        prepared_business = path_workbook.prepare(core, sources[0], args, config, run_id, plan)
        if prepared_business is not None:
            loads, audit, schemas, business_owner = prepared_business
            selected_session = path_workbook.session_class(core)
    if prepared_business is None:
        loads, audit, schemas = core.prepare_loads(sources, config, run_id, args,
            getter=getter, byte_getter=byte_getter)
    supports = learning_task_code_supported(config, getter=getter)
    session = selected_session(sources, loads, config, run_id, plan, binding,
        audit=[a.__dict__ for a in audit], supports_task_code=supports, hook=hook,
        allow_override=args.allow_readiness_override, schemas=schemas,
        poster=poster, uploader=uploader)
    if business_owner is not None:
        session.learning_path_owner = business_owner
    return session


def main(argv=None):
    import argparse
    selected = argparse.ArgumentParser(add_help=False)
    selected.add_argument('--path-number-override', action='append', default=[])
    selected.add_argument('--ignore-path-numbers', action='store_true')
    extra, remaining = selected.parse_known_args(argv)
    args = core.loader.parse_args(remaining)
    args.ignore_path_numbers = extra.ignore_path_numbers
    if args.ignore_path_numbers and (args.task_name != "Manage Learning Paths" or extra.path_number_override):
        raise ValueError("Ignoring path numbers requires Manage Learning Paths without number overrides.")
    args.path_number_overrides = {}
    for value in extra.path_number_override:
        key, sep, number = value.partition('=')
        if not sep or not key.strip() or key in args.path_number_overrides:
            raise ValueError('Use one explicit Path key=number correction per path.')
        args.path_number_overrides[key] = number
    if args.path_number_overrides and args.task_name != 'Manage Learning Paths':
        raise ValueError('Path number corrections apply only to Manage Learning Paths.')
    # Orchestration has its own Core factory; retain that route unchanged.
    if getattr(args, 'orchestrator_manifest', None):
        return core.loader.main(argv)
    if (not args.interactive_session or any((args.preflight_envelope_output,
            args.approved_preflight_envelope, args.task_validation_envelope,
            args.approved_sha256, args.approve_upload, args.project_root,
            args.review_output_dir, args.skip_business_object))
            or not args.task_context or not args.task_name or not args.sequence or args.sequence < 1):
        print('Start a fresh Learning --interactive-session with task context, task name and positive sequence; saved approvals are unsupported.', file=sys.stderr)
        return 1
    overrides = {}
    for edit in args.mapping_edit:
        try:
            left, target = edit.split('=', 1)
            section, source = left.split('/', 1)
            if not section.strip() or not source.strip() or not target.strip():
                raise ValueError()
            overrides[(section.strip().casefold(), source.strip().casefold())] = None if target.strip().casefold() == 'exclude' else target.strip()
        except ValueError:
            print('Mapping edits require SECTION/SOURCE=ATTRIBUTE or exclude.', file=sys.stderr)
            return 1
    core.metadata.set_mapping_overrides(overrides, accept_fuzzy=args.accept_mapping_review,
                                       preserve_unmapped=False)
    if args.task_name == 'Manage Learning Paths':
        catalog_scripts = REPO / 'pillars/hcm/learning-management/learning-catalog/scripts'
        if str(catalog_scripts) not in sys.path:
            sys.path.insert(0, str(catalog_scripts))
        import learning_path_workflow_session
        return learning_path_workflow_session.run(args, factory=create_session, core=core)
    return core.run_session(args, factory=create_session)


if __name__ == '__main__':
    raise SystemExit(main())
