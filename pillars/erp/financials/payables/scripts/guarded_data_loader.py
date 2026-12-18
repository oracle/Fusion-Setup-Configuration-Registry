#!/usr/bin/env python3
"""Bind the Lookups Data Loader workflow to its authenticated Fusion actor."""

from __future__ import annotations

import argparse
from contextlib import contextmanager, redirect_stderr
import importlib
import importlib.util
import hashlib
import json
import io
import os
from pathlib import Path
import sys
import threading


ROOT = Path(__file__).resolve().parents[5]
TASK_CODE = "AP_MANAGE_PAYABLES_LOOKUPS"
CLIENTS = ("upload_and_initiate", "get_data_load_info", "validate_data_load_file")
_ACTIVE = False


class GuardError(ValueError):
    """A sanitized local precondition failed before native execution."""


def require_dedicated_process():
    if (_ACTIVE or threading.active_count() != 1
            or threading.current_thread() is not threading.main_thread()):
        raise GuardError("Use the Lookups loader guard in a dedicated single-threaded process.")


def load_actor_gate():
    path = Path(__file__).resolve().with_name("authenticated_actor.py")
    if path.resolve(strict=True) != path or not path.is_relative_to(ROOT):
        raise GuardError("The Payables actor helper must have its fixed trusted origin.")
    name = "payables_authenticated_actor"
    cached = sys.modules.get(name)
    if cached is not None:
        origin = getattr(cached, "__file__", None)
        spec_origin = getattr(getattr(cached, "__spec__", None), "origin", None)
        if not origin or not spec_origin or Path(origin).resolve() != path or Path(spec_origin).resolve() != path:
            raise GuardError("The cached Payables actor helper has an unexpected origin.")
        return cached.ActorGate
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise GuardError("The Payables actor helper is unavailable.")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    return module.ActorGate


def load_output_plan():
    path = Path(__file__).resolve().with_name("loader_output_paths.py")
    if path.resolve(strict=True) != path or not path.is_relative_to(ROOT):
        raise GuardError("The loader path helper must have its fixed trusted origin.")
    spec = importlib.util.spec_from_file_location("payables_loader_output_paths", path)
    if spec is None or spec.loader is None:
        raise GuardError("The loader path helper is unavailable.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.LoaderOutputs


def load_package_checker():
    folder = Path(__file__).resolve().parents[1] / "manage-payables-lookups/scripts"
    names = ("check_fsm_package", "check_configuration_context", "fsm_csv")
    old_path = list(sys.path)
    try:
        for name in names:
            expected = folder / (name + ".py")
            cached = sys.modules.get(name)
            if (expected.resolve(strict=True) != expected
                    or (cached is not None and getattr(cached, "__file__", None) != str(expected))):
                raise GuardError("The lookup package checker must retain its local source path.")
        sys.path.insert(0, str(folder))
        return importlib.import_module("check_fsm_package")
    finally:
        sys.path[:] = old_path


def parse_safely(parse, argv):
    """Keep successful help, but never echo malformed credential arguments."""
    try:
        with redirect_stderr(io.StringIO()):
            return parse(argv)
    except SystemExit as exc:
        if exc.code == 0:
            raise
        raise GuardError("Invalid loader arguments; use --help and keep credentials out of CLI arguments.") from None


def artifact_operation(action, operation):
    """Classify local artifact failures without exposing paths or payloads."""
    try:
        return operation()
    except (OSError, ValueError):
        raise GuardError("artifact_persistence: " + action + "; no retry was attempted.") from None


def load_core_module(path):
    """Load the installed Core file under its native module name."""
    if not path.is_file():
        raise GuardError(f"The installed Core component {path.name} is missing.")
    if path.resolve() != path or not path.is_relative_to(ROOT):
        raise GuardError("The Core component must have its fixed trusted origin.")
    name = path.stem
    cached = sys.modules.get(name)
    if cached is not None:
        spec_origin = getattr(getattr(cached, "__spec__", None), "origin", None)
        if getattr(cached, "__file__", None) != str(path) or spec_origin != str(path):
            raise GuardError("The cached Core component has an unexpected origin.")
        return cached
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise GuardError(f"The installed Core component {path.name} cannot be loaded.")
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    return module


@contextmanager
def core_client(name):
    """Load only the fixed public Core CLIs, rejecting cached foreign origins."""
    if name not in CLIENTS:
        raise GuardError("Unsupported Lookups Data Loader command.")
    require_dedicated_process()
    if os.environ.get("FDOS_ROOT") and Path(os.environ["FDOS_ROOT"]).resolve() != ROOT:
        raise GuardError("FDOS_ROOT must identify this repository.")
    script_dir = ROOT / "core/data-loader/scripts"
    auth_dir = ROOT / "core/auth/fusion-oauth-authentication/scripts"
    expected = {p.stem: p for p in script_dir.glob("*.py")}
    expected["fusion_auth"] = auth_dir / "fusion_auth.py"
    for module_name, path in expected.items():
        if path.resolve() != path or not path.resolve().is_relative_to(ROOT):
            raise GuardError("Core helper must remain inside the trusted repository.")
        module = sys.modules.get(module_name)
        if module is not None and Path(getattr(module, "__file__", "")).resolve() != path.resolve():
            raise GuardError("A cached Core helper has an unexpected origin.")
    old_path = list(sys.path)
    try:
        sys.path[:0] = [str(script_dir), str(auth_dir)]
        client = load_core_module(script_dir / (name + ".py"))
        loader = load_core_module(script_dir / "upload_and_initiate.py")
        if loader.metadata.FDOS_ROOT != ROOT:
            raise GuardError("Core resolved a different repository.")
        yield client, loader
    finally:
        sys.path[:] = old_path


def selected_actor(command, args, loader, task_code, expected_username=None):
    """Check native arguments and read the native fingerprinted actor binding."""
    if task_code != TASK_CODE:
        raise GuardError("This Data Loader guard accepts only Manage Payables Lookups.")
    if command not in CLIENTS:
        raise GuardError("Unsupported Lookups Data Loader command.")
    if command == "get_data_load_info":
        return expected_username
    approved = getattr(args, "approved_preflight_envelope", None)
    if approved is not None:
        preflight = loader.load_preflight_envelope(approved)
        if preflight.get("sourceType") != "FSM" or preflight.get("taskRouted") is not True:
            raise GuardError("Lookups requires a task-routed FSM preflight.")
        if preflight.get("selectedTaskCode") != TASK_CODE:
            raise GuardError("The retained preflight belongs to another task or lacks its task binding.")
        actor = preflight.get("authenticatedUsername")
        if not isinstance(actor, str) or not actor.strip() or actor != actor.strip():
            raise GuardError("The retained preflight lacks its authenticated actor; prepare a new preview.")
        if expected_username is not None and expected_username != actor:
            raise GuardError("The selected account differs from the approved preflight actor.")
        envelope_path = getattr(args, "task_validation_envelope", None)
        if envelope_path is None:
            raise GuardError("The native approved Task Hook envelope is required.")
        try:
            envelope = json.loads(envelope_path.read_text(encoding="utf-8"))
            preview, approval = envelope["preview"], envelope["approval"]
            if preview["taskCode"] != TASK_CODE or approval["taskCode"] != TASK_CODE:
                raise GuardError("The Task Hook envelope belongs to another task.")
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise GuardError("The native Task Hook envelope must bind Manage Payables Lookups.") from exc
        final_data = preview.get("finalData")
        review = final_data.get("payablesPackageReview") if isinstance(final_data, dict) else None
        digest = preflight.get("archiveSha256")
        environment = preflight.get("environment")
        if (not isinstance(review, dict)
                or review.get("format") != "ap-payables-lookup-fsm-package-v14"
                or review.get("taskCode") != TASK_CODE or review.get("status") != "PASSED"
                or review.get("issues") != [] or type(review.get("rowsReviewed")) is not int
                or review["rowsReviewed"] < 1 or not isinstance(digest, str) or len(digest) != 64
                or final_data.get("archiveSha256") != digest or review.get("archiveSha256") != digest
                or not isinstance(environment, str) or not environment.strip() or environment.strip() != environment
                or review.get("environment") != environment):
            raise GuardError("The approved ZIP needs a passing Payables row review for the same archive. Review all records and obtain a new approval.")
        target = final_data.get("payablesTargetContext")
        release = target.get("release") if isinstance(target, dict) else None
        if (not isinstance(release, str) or not release.strip() or release != release.strip()
                or release.casefold() == "unknown" or target.get("environment") != environment
                or review.get("release") != release):
            raise GuardError("The Payables ZIP review must match the approved Fusion environment and release. Verify the target release and obtain a new approval.")
        # Core still validates approval, artifact integrity, Run Book and target.
        return actor
    if getattr(args, "approve_upload", False) or getattr(args, "confirm_upload", False):
        raise GuardError("Initiation requires the retained approved preflight; direct source submission is not supported.")
    if (getattr(args, "ide_file", None) or getattr(args, "cx_import", False)
            or getattr(args, "business_object", None)):
        raise GuardError("The Lookups route accepts one FSM ZIP, without alternate object routing.")
    source = getattr(args, "source_path", None)
    if not source or Path(source).suffix.lower() != ".zip":
        raise GuardError("The Lookups route requires one explicit FSM ZIP.")
    if loader.archive_source_type(Path(source)) != loader.FSM_SOURCE_TYPE:
        raise GuardError("The Lookups route requires an FSM archive.")
    if command == "upload_and_initiate" and getattr(args, "preflight_envelope_output", None) is None:
        raise GuardError("Preflight must retain its native envelope for the existing approval workflow.")
    return expected_username


def verify_interactive_package(session, checker, template, review, target, project, actor, *, data_export=None):
    execution = session.execution_record()
    if (execution.get("taskCode") != TASK_CODE
            or session.plan.get("taskValidationStatus") == "skipped"
            or execution.get("binding", {}).get("projectRoot") != str(project)
            or execution.get("environment") != target.get("environment")):
        raise GuardError("The native session must select the reviewed project, environment, and Manage Payables Lookups task.")
    if len(session.loads) != 1 or len(execution["sources"]) != 1:
        raise GuardError("Review exactly one FSM ZIP for Manage Payables Lookups.")
    load = session.loads[0]
    if (load.source_type != "FSM" or type(load.native) is not bytes or load.members or load.companions
            or load.replaced_sources or load.omitted_sources
            or hashlib.sha256(load.native).hexdigest() != execution["sources"][0]["sha256"]):
        raise GuardError("Core must retain the exact reviewed FSM ZIP without replacing any members.")
    receipt = checker(load.native, template, review, target_context=target, data_export=data_export)
    if receipt["status"] != "PASSED":
        messages = []
        for issue in receipt["issues"]:
            location = " ".join(str(part) for part in (issue["file"], issue["record"]) if part is not None)
            messages.append(f"{location}: {issue['message']}" if location else issue["message"])
        raise GuardError("Payables ZIP review blocked. " + " ".join(messages))
    native_event = session.event

    def event():
        return {**native_event(), "authenticatedUsername": actor, "payablesPackageReview": receipt}

    session.event = event


def run_interactive(client, loader, gate, argv, args, *, project_id, repository_root, evidence):
    if (not args.source_path or Path(args.source_path).suffix.lower() != ".zip"
            or not args.task_context or args.task_name != "Manage Payables Lookups"
            or not args.sequence or args.sequence < 1):
        raise GuardError("Select one FSM ZIP and the Manage Payables Lookups task in the current project Run Book.")
    alternate = ("ide_file", "companion_file", "orchestrator_manifest", "business_object", "scope", "cx_import",
                 "cx_import_object_code", "cx_import_high_volume_load", "allow_readiness_override", "mapping_edit",
                 "accept_mapping_review", "preflight_envelope_output", "approved_preflight_envelope",
                 "task_validation_envelope", "approved_sha256", "approve_upload", "skip_business_object")
    if any(getattr(args, name, None) for name in alternate):
        raise GuardError("Use one native Lookups session without alternate routing, validation waivers, or saved approvals.")
    if evidence is None or any(path is None for path in evidence[:3]):
        raise GuardError("Supply the task template, row review, and verified target context before starting the session.")
    outputs = artifact_operation("The selected project is unavailable",
                                 lambda: load_output_plan()(repository_root, project_id, "interactive", args))
    try:
        args.task_context = outputs.existing_file(args.task_context)
        if args.task_context != outputs.project / "artifacts/shared/runbook/current/task-context.json":
            raise GuardError("Use the selected project's current Run Book task context.")
        checker = load_package_checker()
        template_path, review_path, target_path, data_export_path = evidence
        template, row_bytes, target_bytes = (
            outputs.read_project_file(path) for path in (template_path, review_path, target_path)
        )
        data_export = outputs.read_project_file(data_export_path) if data_export_path else None
        def parse_review(data):
            return json.loads(data.decode("utf-8-sig"), object_pairs_hook=checker.policy.CONTEXT._unique_json_object,
                              parse_constant=checker.policy.CONTEXT._invalid_json_constant)
        review, target = parse_review(row_bytes), parse_review(target_bytes)
        if (not isinstance(target, dict)
                or any(not isinstance(target.get(key), str) or not target[key].strip()
                       or target[key] != target[key].strip() for key in ("environment", "release"))
                or target["release"].casefold() == "unknown"):
            raise GuardError("Verify the current Fusion environment and release before starting the session.")
    except (OSError, ValueError) as exc:
        if isinstance(exc, GuardError):
            raise
        raise GuardError("Use readable review evidence and the current task context inside the selected project.") from None
    finally:
        outputs.close()

    native = load_core_module(ROOT / "core/data-loader/scripts/load_session.py")
    original_config, original_token = loader.read_config, loader.metadata.OAuthSession.token
    original_run = native.run_session

    def checked_config(*config_args, **config_kwargs):
        config = original_config(*config_args, **config_kwargs)
        if config.get("environment") != target["environment"]:
            raise GuardError("The authenticated Fusion environment differs from the verified target.")
        return config

    def checked_token(session, *, refresh=False):
        token = original_token(session, refresh=refresh)
        if gate.verify(session.properties, token) is not token:
            raise GuardError("Actor validation must return the original Core token.")
        return token

    def run_bound_session(native_args):
        def validated_factory(factory_args):
            factory_args.task_context = args.task_context
            session = native.create_session(factory_args)
            try:
                session.config["auth"].token()
                verify_interactive_package(session, checker.check_package, template, review, target,
                                           outputs.project, gate.username, data_export=data_export)
                return session
            except BaseException:
                session.release()
                raise
        return original_run(native_args, factory=validated_factory)

    try:
        loader.read_config = checked_config
        loader.metadata.OAuthSession.token = checked_token
        native.run_session = run_bound_session
        return client.main(argv)
    finally:
        loader.read_config = original_config
        loader.metadata.OAuthSession.token = original_token
        native.run_session = original_run


def run_client(client, loader, gate, argv, *, command, project_id,
               task_code=TASK_CODE, repository_root=ROOT, evidence=None):
    """Keep Core approval/transport behavior while verifying every returned token."""
    global _ACTIVE
    require_dedicated_process()
    for module, name in ((client, command), (loader, "upload_and_initiate")):
        if name not in CLIENTS:
            raise GuardError("Unsupported Lookups Data Loader command.")
        expected_path = ROOT / "core/data-loader/scripts" / (name + ".py")
        origin = getattr(module, "__file__", None)
        spec_origin = getattr(getattr(module, "__spec__", None), "origin", None)
        if (not origin or not spec_origin or Path(origin).resolve() != expected_path
                or Path(spec_origin).resolve() != expected_path):
            raise GuardError("The selected public Core command and client must match.")
    if task_code != TASK_CODE or gate.task_code != task_code:
        raise GuardError("The actor gate must belong to the selected Lookups task.")
    args = parse_safely(client.parse_args, argv)
    if getattr(args, "interactive_session", False):
        try:
            _ACTIVE = True
            return run_interactive(client, loader, gate, argv, args, project_id=project_id,
                                   repository_root=repository_root, evidence=evidence)
        finally:
            _ACTIVE = False
    if evidence and any(path is not None for path in evidence):
        raise GuardError("Session review evidence is used only for interactive loads.")
    native_validation = (command == "validate_data_load_file"
                         and hasattr(loader.parse_args([]), "interactive_session"))
    if native_validation and getattr(args, "output_zip", None) is not None:
        raise GuardError("This Core validator does not write ZIPs. Validate without --output-zip or use an interactive session.")
    outputs = artifact_operation("The selected loader artifact destination is unavailable or unsafe",
                                 lambda: load_output_plan()(repository_root, project_id, command, args,
                                                            retain_validation_archive=not native_validation))
    try:
        actor = selected_actor(command, args, loader, task_code, gate.expected_username)
    except BaseException:
        outputs.close()
        raise
    approved_submission = getattr(args, "approved_preflight_envelope", None) is not None
    metadata = loader.metadata
    original_token = metadata.OAuthSession.token
    original_persist = loader.persist_preflight_envelope
    original_archive = loader.persist_prepared_archive
    log_writers = {kind: getattr(client, "write_" + kind + ("_error_logs" if kind in {"non_fsm", "cx_import"} else "_process_logs"))
                   for kind in ("fsm", "fbdi", "non_fsm", "cx_import")
                   if hasattr(client, "write_" + kind + ("_error_logs" if kind in {"non_fsm", "cx_import"} else "_process_logs"))}
    read_owners = []
    for module in (metadata, loader, client):
        if hasattr(module, "read_config") and all(module is not owner for owner, _ in read_owners):
            read_owners.append((module, module.read_config))

    def checked_token(session, *, refresh=False):
        token = original_token(session, refresh=refresh)
        verified = gate.verify(session.properties, token)
        if verified is not token:
            raise GuardError("Actor validation must return the original Core token.")
        if actor is not None and gate.username != actor:
            raise GuardError("The verified account differs from the approved preflight actor.")
        return token

    def checked_config(original):
        def read_config(*args, **kwargs):
            config = original(*args, **kwargs)
            # FSM validation can be local: bind its actor before preview too.
            # Approved submission must preserve Core's target/Run Book checks
            # before any identity request; its first native token call is gated.
            if command == "upload_and_initiate" and not approved_submission:
                config["auth"].token()
            return config
        return read_config

    def bound_preflight(preflight, output_path):
        if preflight.get("sourceType") != "FSM" or preflight.get("taskRouted") is not True:
            raise GuardError("Only the selected task-routed FSM preflight can be retained.")
        if not gate.username:
            raise GuardError("The authenticated actor must be established before preview.")
        bound = dict(preflight)
        bound.update(authenticatedUsername=gate.username, selectedTaskCode=TASK_CODE)
        # Core fingerprints all preflight fields and owns atomic persistence.
        result = artifact_operation("The native preflight envelope could not be retained safely",
                                    lambda: outputs.write_file("preflight", lambda filename: original_persist(bound, filename)))
        print("Authenticated Fusion user: " + gate.username, file=sys.stderr)
        print("Native preflight envelope: " + str(result), file=sys.stderr)
        return result

    def bound_archive(prepared, directory, *, project_review_directory=None):
        if prepared.file_name != outputs.names.get("archive"):
            raise GuardError("The native prepared archive must retain the selected safe filename.")
        return artifact_operation("The native validation archive could not be retained safely",
                                  lambda: outputs.write_file("archive", lambda filename: original_archive(prepared, Path("."))))

    def bound_logs(kind, writer):
        def write(result, directory):
            return artifact_operation("The native process logs could not be retained safely",
                                      lambda: outputs.write_logs(kind, writer, result))
        return write

    try:
        _ACTIVE = True
        metadata.OAuthSession.token = checked_token
        loader.persist_preflight_envelope = bound_preflight
        loader.persist_prepared_archive = bound_archive
        for kind, writer in log_writers.items():
            setattr(client, writer.__name__, bound_logs(kind, writer))
        for owner, original in read_owners:
            owner.read_config = checked_config(original)
        return client.main(argv)
    finally:
        metadata.OAuthSession.token = original_token
        loader.persist_preflight_envelope = original_persist
        loader.persist_prepared_archive = original_archive
        for kind, writer in log_writers.items():
            setattr(client, writer.__name__, writer)
        for owner, original in read_owners:
            owner.read_config = original
        _ACTIVE = False
        outputs.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--task-code", required=True, choices=[TASK_CODE])
    parser.add_argument("--project-id", required=True, help="Existing selected project; all generated files stay below it.")
    parser.add_argument("--expected-username", help="Account selected in the existing preview; discovery may omit it.")
    parser.add_argument("--lookup-template", type=Path, help="Verified FSM task template for an interactive load.")
    parser.add_argument("--lookup-review", type=Path, help="Complete lookup code row review for an interactive load.")
    parser.add_argument("--lookup-data-export", type=Path, help="Original FSM data export for interactive code updates.")
    parser.add_argument("--target-context", type=Path, help="Independently verified Fusion environment and release.")
    parser.add_argument("command", choices=CLIENTS)
    parser.add_argument("core_arguments", nargs=argparse.REMAINDER, help="Unmodified native Core CLI arguments.")
    try:
        options = parse_safely(parser.parse_args, argv)
        core_args = options.core_arguments
        if core_args[:1] == ["--"]:
            core_args = core_args[1:]
        with core_client(options.command) as (client, loader):
            native = parse_safely(client.parse_args, core_args)  # Help precedes actor/config access.
            if native.access_token is not None:
                raise GuardError("Pass an explicit token only to the in-memory adapter, never CLI arguments.")
            if (options.command == "upload_and_initiate" and hasattr(native, "interactive_session")
                    and not native.interactive_session):
                raise GuardError("This Core version requires --interactive-session for Lookups loads.")
            ActorGate = load_actor_gate()
            gate = ActorGate(options.task_code, expected_username=options.expected_username)
            return run_client(client, loader, gate, core_args, command=options.command,
                              project_id=options.project_id, task_code=options.task_code,
                              evidence=(options.lookup_template, options.lookup_review, options.target_context,
                                        options.lookup_data_export))
    except GuardError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    except Exception:
        print("Payables Data Loader identity verification failed; no retry was attempted.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
