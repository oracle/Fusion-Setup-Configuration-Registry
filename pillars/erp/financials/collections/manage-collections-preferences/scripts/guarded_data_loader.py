#!/usr/bin/env python3
"""Bind the Preferences Data Loader workflow to its authenticated Fusion actor."""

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
TASK_CODE = "IEX_MANAGE_COLLECTIONS_PREFERENCES"
CLIENTS = ("upload_and_initiate", "get_data_load_info", "validate_data_load_file")
_ACTIVE = False


class GuardError(ValueError):
    """A sanitized local precondition failed before native execution."""


def require_dedicated_process():
    if (_ACTIVE or threading.active_count() != 1
            or threading.current_thread() is not threading.main_thread()):
        raise GuardError("Use the Preferences loader guard in a dedicated single-threaded process.")


def load_actor_gate():
    path = Path(__file__).resolve().with_name("authenticated_actor.py")
    if path.resolve(strict=True) != path or not path.is_relative_to(ROOT):
        raise GuardError("The Preferences actor helper must have its fixed trusted origin.")
    name = "preferences_authenticated_actor"
    cached = sys.modules.get(name)
    if cached is not None:
        origin = getattr(cached, "__file__", None)
        spec_origin = getattr(getattr(cached, "__spec__", None), "origin", None)
        if not origin or not spec_origin or Path(origin).resolve() != path or Path(spec_origin).resolve() != path:
            raise GuardError("The cached Preferences actor helper has an unexpected origin.")
        return cached.ActorGate
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise GuardError("The Preferences actor helper is unavailable.")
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
    spec = importlib.util.spec_from_file_location("preferences_loader_output_paths", path)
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
        raise GuardError("Unsupported Preferences Data Loader command.")
    require_dedicated_process()
    if os.environ.get("FDOS_ROOT") and Path(os.environ["FDOS_ROOT"]).resolve() != ROOT:
        raise GuardError("FDOS_ROOT must identify this repository.")
    script_dir = ROOT / "core/data-loader/scripts"
    auth_dir = ROOT / "core/auth/fusion-oauth-authentication/scripts"
    expected = {p.stem: p for p in script_dir.glob("*.py")}
    expected["fusion_auth"] = auth_dir / "fusion_auth.py"
    for module_name, path in expected.items():
        if path.resolve() != path or not path.is_file() or not path.resolve().is_relative_to(ROOT):
            raise GuardError("Core helper must remain inside the trusted repository.")
        module = sys.modules.get(module_name)
        origin = getattr(module, "__file__", None)
        spec_origin = getattr(getattr(module, "__spec__", None), "origin", None)
        if module is not None and (
                not isinstance(origin, str) or not isinstance(spec_origin, str)
                or Path(origin).resolve() != path or Path(spec_origin).resolve() != path):
            raise GuardError("A cached Core helper has an unexpected origin.")
    old_path = list(sys.path)
    try:
        sys.path[:0] = [str(script_dir), str(auth_dir)]
        def fixed_client(module_name):
            # Resolve this declared native CLI from its exact repository file,
            # rather than trusting a meta-path finder for a bare module name.
            path = expected.get(module_name)
            if path is None:
                raise GuardError("The selected native Core CLI is unavailable.")
            cached = sys.modules.get(module_name)
            if cached is not None:
                return cached  # All cached origins were verified above.
            spec = importlib.util.spec_from_file_location(module_name, path)
            if spec is None or spec.loader is None or Path(spec.origin).resolve() != path:
                raise GuardError("The selected native Core CLI is unavailable.")
            module = importlib.util.module_from_spec(spec)
            sys.modules[module_name] = module
            try:
                spec.loader.exec_module(module)
            except BaseException:
                if sys.modules.get(module_name) is module:
                    sys.modules.pop(module_name, None)
                raise
            return module

        # Status/validation may import this same native loader internally.
        loader = fixed_client("upload_and_initiate")
        client = loader if name == "upload_and_initiate" else fixed_client(name)
        if loader.metadata.FDOS_ROOT != ROOT:
            raise GuardError("Core resolved a different repository.")
        yield client, loader
    finally:
        sys.path[:] = old_path


def selected_actor(command, args, loader, task_code, expected_username=None):
    """Check native arguments and read the native fingerprinted actor binding."""
    if task_code != TASK_CODE:
        raise GuardError("This Data Loader guard accepts only Manage Collections Preferences.")
    if command not in CLIENTS:
        raise GuardError("Unsupported Preferences Data Loader command.")
    if command == "get_data_load_info":
        return expected_username
    approved = getattr(args, "approved_preflight_envelope", None)
    if approved is not None:
        preflight = loader.load_preflight_envelope(approved)
        if preflight.get("sourceType") != "FSM" or preflight.get("taskRouted") is not True:
            raise GuardError("Preferences requires a task-routed FSM preflight.")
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
            raise GuardError("The native Task Hook envelope must bind Manage Collections Preferences.") from exc
        # Core still validates approval, artifact integrity, Run Book and target.
        return actor
    if getattr(args, "approve_upload", False) or getattr(args, "confirm_upload", False):
        raise GuardError("Initiation requires the retained approved preflight; direct source submission is not supported.")
    if (getattr(args, "ide_file", None) or getattr(args, "cx_import", False)
            or getattr(args, "business_object", None)):
        raise GuardError("The Preferences route accepts one FSM ZIP, without alternate object routing.")
    source = getattr(args, "source_path", None)
    if not source or Path(source).suffix.lower() != ".zip":
        raise GuardError("The Preferences route requires one explicit FSM ZIP.")
    if loader.archive_source_type(Path(source)) != loader.FSM_SOURCE_TYPE:
        raise GuardError("The Preferences route requires an FSM archive.")
    if command == "upload_and_initiate" and getattr(args, "preflight_envelope_output", None) is None:
        raise GuardError("Preflight must retain its native envelope for the existing approval workflow.")
    return expected_username


def run_client(client, loader, gate, argv, *, command, project_id,
               task_code=TASK_CODE, repository_root=ROOT):
    """Keep Core approval/transport behavior while verifying every returned token."""
    global _ACTIVE
    require_dedicated_process()
    for module, name in ((client, command), (loader, "upload_and_initiate")):
        if name not in CLIENTS:
            raise GuardError("Unsupported Preferences Data Loader command.")
        expected_path = ROOT / "core/data-loader/scripts" / (name + ".py")
        origin = getattr(module, "__file__", None)
        spec_origin = getattr(getattr(module, "__spec__", None), "origin", None)
        if (not origin or not spec_origin or Path(origin).resolve() != expected_path
                or Path(spec_origin).resolve() != expected_path):
            raise GuardError("The selected public Core command and client must match.")
    if task_code != TASK_CODE or gate.task_code != task_code:
        raise GuardError("The actor gate must belong to the selected Preferences task.")
    args = parse_safely(client.parse_args, argv)
    outputs = artifact_operation("The selected loader artifact destination is unavailable or unsafe",
                                 lambda: load_output_plan()(repository_root, project_id, command, args))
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
        print("Preferences Data Loader identity verification failed; no retry was attempted.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
