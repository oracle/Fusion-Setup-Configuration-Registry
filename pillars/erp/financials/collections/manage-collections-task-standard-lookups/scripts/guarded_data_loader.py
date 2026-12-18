#!/usr/bin/env python3
"""Bind the Lookups Data Loader workflow to its authenticated Fusion actor."""

from __future__ import annotations

import argparse
from contextlib import contextmanager, redirect_stderr
import importlib
import importlib.util
import json
import io
import os
from pathlib import Path
import sys
import threading


ROOT = Path(__file__).resolve().parents[6]
TASK_CODE = "IEX_MANAGE_COLLECTIONS_TASK_STANDARD_LOOKUPS"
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
        raise GuardError("The StandardLookups actor helper must have its fixed trusted origin.")
    name = "task_standard_lookups_authenticated_actor"
    cached = sys.modules.get(name)
    if cached is not None:
        origin = getattr(cached, "__file__", None)
        spec_origin = getattr(getattr(cached, "__spec__", None), "origin", None)
        if not origin or not spec_origin or Path(origin).resolve() != path or Path(spec_origin).resolve() != path:
            raise GuardError("The cached StandardLookups actor helper has an unexpected origin.")
        return cached.ActorGate
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise GuardError("The StandardLookups actor helper is unavailable.")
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
    spec = importlib.util.spec_from_file_location("task_standard_lookups_loader_output_paths", path)
    if spec is None or spec.loader is None:
        raise GuardError("The loader path helper is unavailable.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.LoaderOutputs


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
        client = importlib.import_module(name)
        loader = importlib.import_module("upload_and_initiate")
        if loader.metadata.FDOS_ROOT != ROOT:
            raise GuardError("Core resolved a different repository.")
        yield client, loader
    finally:
        sys.path[:] = old_path


def selected_actor(command, args, loader, task_code, expected_username=None):
    """Check native arguments and read the native fingerprinted actor binding."""
    if task_code != TASK_CODE:
        raise GuardError("This Data Loader guard accepts only Manage Collections Task Standard Lookups.")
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
            raise GuardError("The native Task Hook envelope must bind Manage Collections Task Standard Lookups.") from exc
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


def source_metadata(args):
    """Delegate exact-task ZIP validation to the fixed offline task runtime."""
    path = Path(__file__).resolve().with_name("guarded_fsm_adapter.py")
    if path.resolve(strict=True) != path:
        raise GuardError("The task ZIP policy has an unexpected origin.")
    spec = importlib.util.spec_from_file_location("_standard_lookup_loader_offline_guard", path)
    if spec is None or spec.loader is None:
        raise GuardError("The task ZIP policy is unavailable.")
    guard = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(guard)
    source = guard.regular_input(args.source_path)
    runtime = guard.fixed_module("_standard_lookup_loader_runtime", path.with_name("fsm_task_adapter.py"))
    descriptor = path.parents[1] / "e2e-adapter.json"
    contract = runtime._load_contract(descriptor)
    metadata = runtime._read_package(source, contract).metadata
    if metadata['ProcessRelease'] != contract['package']['evidenceRelease']:
        raise GuardError("This current-target route requires release-matched evidence; migration is not selected.")
    return metadata


def run_client(client, loader, gate, argv, *, command, project_id,
               task_code=TASK_CODE, repository_root=ROOT):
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
    # Keep the genuine project eligibility gate even when optional backend
    # association is omitted through the public initiation run-ID override.
    guard_path = ROOT / "core/runbook/scripts/runbook_guard.py"
    if guard_path.resolve(strict=True) != guard_path:
        raise GuardError("The native Run Book guard has an unexpected origin.")
    spec = importlib.util.spec_from_file_location("_standard_lookup_runbook_guard", guard_path)
    if spec is None or spec.loader is None:
        raise GuardError("The native Run Book guard is unavailable.")
    runbook = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runbook)
    runbook.require_project_runbook(Path(repository_root) / "project" / project_id)
    if command == "upload_and_initiate":
        run_config = getattr(args, "run_config", None)
        if run_config is None:
            raise GuardError("Select a project-owned explicit initiation run-ID override.")
        project = Path(repository_root) / "project" / project_id
        selected = Path(run_config).absolute()
        if not selected.is_relative_to(project / "artifacts"):
            raise GuardError("The run-ID override must belong to the selected project.")
        for part in [selected, *selected.parents]:
            if part == project.parent:
                break
            if part.is_symlink():
                raise GuardError("The run-ID override must not contain links.")
        import stat as _stat
        info = selected.stat()
        if not _stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
            raise GuardError("The run-ID override must be a single regular file.")
        if loader.metadata.read_run_id(selected) is not None:
            raise GuardError("Omit optional backend association to prohibit native initiation replay.")

    outputs = artifact_operation("The selected loader artifact destination is unavailable or unsafe",
                                 lambda: load_output_plan()(repository_root, project_id, command, args))
    try:
        actor = selected_actor(command, args, loader, task_code, gate.expected_username)
    except BaseException:
        outputs.close()
        raise
    approved_submission = getattr(args, "approved_preflight_envelope", None) is not None
    package_metadata = None
    if not approved_submission and command in {"upload_and_initiate", "validate_data_load_file"}:
        try:
            package_metadata = source_metadata(args)
        except BaseException:
            outputs.close()
            raise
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
            if package_metadata is not None:
                expected = str(config.get("environment") or "").casefold()
                if not expected or package_metadata["ProcessEnv"].casefold() != expected:
                    raise GuardError("The task package belongs to another environment.")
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


def _require_fresh_login(argv):
    """Enforce the task's delivered supervised route before loading providers."""
    if any(arg in {'--help', '-h'} for arg in argv):
        return  # Native help performs no authentication or business call.
    flags = {arg.split('=', 1)[0] for arg in argv}
    forbidden = {'--access-token', '--auth-code', '--code-verifier', '--redirect-url', '--token-cache'}
    if flags & forbidden:
        raise ValueError('Credential/cache overrides are outside the supervised lookup route.')
    if not {'--force-login', '--no-open-browser', '--properties'} <= flags:
        raise ValueError('Explicit properties and supervised fresh login are required for every live command.')


def main(argv=None):
    _require_fresh_login(sys.argv[1:] if argv is None else argv)
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--task-code", required=True, choices=[TASK_CODE])
    parser.add_argument("--project-id", required=True, help="Existing selected project; all generated files stay below it.")
    parser.add_argument("--expected-username", required=True, help="Account selected in the existing preview; discovery may omit it.")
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
            ActorGate = load_actor_gate()
            gate = ActorGate(options.task_code, expected_username=options.expected_username)
            return run_client(client, loader, gate, core_args, command=options.command,
                              project_id=options.project_id, task_code=options.task_code)
    except GuardError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    except Exception:
        print("StandardLookups Data Loader identity verification failed; no retry was attempted.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
