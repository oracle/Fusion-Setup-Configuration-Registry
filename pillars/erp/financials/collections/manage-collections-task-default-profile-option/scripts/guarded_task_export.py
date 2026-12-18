#!/usr/bin/env python3
"""Guard destinations for the Collections Task Default Profile Option task exports in a dedicated process.

The public Shared exporter still owns authentication, discovery, requests,
polling, download, artifact naming and byte writes. This adapter selects a fresh
private destination and pins that writer to its verified directory descriptor.
The existing Core token logger is bound to the same selected project, with its
parent and regular log file verified before authentication and around its append.
It assumes a trusted workspace owner, not a hostile privileged same-user process.
"""

from __future__ import annotations

import importlib.util
import argparse
from contextlib import redirect_stderr, redirect_stdout
import io
import os
from pathlib import Path
import secrets
import stat
import sys
import threading


REPOSITORY_ROOT = Path(__file__).resolve().parents[6]
TASK_FOLDERS = {
    "IEX_MANAGE_COLLECTIONS_TASK_DEFAULT_PROFILE_OPTION": "manage-collections-task-default-profile-option",
}


class ExportGuardError(ValueError):
    """A local Profile export destination or invocation is unsafe."""

    def __init__(self, message: str, failure_class: str = "input_validation"):
        super().__init__(message)
        self.failure_class = failure_class


def _component(value: str, label: str) -> str:
    if (not isinstance(value, str) or not value.strip() or value in {".", ".."}
            or any(char in value for char in "/\\:")
            or any(ord(char) < 32 or ord(char) == 127 for char in value)):
        raise ExportGuardError(f"{label} must be a single safe name, not a path.")
    return value


def _require_dedicated_process() -> None:
    required = (os.open, os.mkdir, os.stat, os.unlink, os.rmdir)
    if (not hasattr(os, "O_NOFOLLOW") or not hasattr(os, "O_DIRECTORY")
            or not hasattr(os, "fchdir")
            or any(function not in os.supports_dir_fd for function in required)):
        raise ExportGuardError("This platform cannot safely run the guarded Profile export.")
    if threading.active_count() != 1:
        raise ExportGuardError("Run the Profile export adapter in a dedicated single-threaded process.")


def _identity(fd: int) -> tuple[int, int]:
    info = os.fstat(fd)
    return info.st_dev, info.st_ino


def _open_directory(repository: Path, destination: Path, *, create: bool) -> int:
    """Open each component beneath the trusted repository without following links."""
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    relative = destination.relative_to(repository)
    fd = os.open(repository, flags)
    try:
        for index, part in enumerate(relative.parts):
            try:
                child = os.open(part, flags, dir_fd=fd)
            except FileNotFoundError:
                if not create or index < 2:
                    raise ExportGuardError("Select an existing project workspace before exporting.") from None
                try:
                    os.mkdir(part, mode=0o700, dir_fd=fd)
                except FileExistsError:
                    pass
                child = os.open(part, flags, dir_fd=fd)
            os.close(fd)
            fd = child
        return fd
    except BaseException:
        os.close(fd)
        raise


class _ProfileDestination:
    def __init__(self, repository: Path, parent: Path):
        self.repository = repository
        self.parent = parent
        self.parent_fd = _open_directory(repository, parent, create=True)
        self.run_fd = None
        self.run_name = None
        self.published = False
        self.artifact_path = None
        try:
            for _ in range(5):
                name = "collections_profile-export-" + secrets.token_hex(12)
                try:
                    os.mkdir(name, mode=0o700, dir_fd=self.parent_fd)
                except FileExistsError:
                    continue
                self.run_name = name
                self.run_fd = os.open(name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                                      dir_fd=self.parent_fd)
                if os.fstat(self.run_fd).st_mode & 0o077:
                    raise ExportGuardError("The new export directory must be private.")
                self.path = parent / name
                self.verify_visible()
                break
            else:
                raise ExportGuardError("Could not allocate a fresh export directory.")
        except BaseException:
            self.close()
            raise

    def verify_visible(self) -> None:
        current = _open_directory(self.repository, self.path, create=False)
        try:
            if _identity(current) != _identity(self.run_fd):
                raise ExportGuardError("The selected export directory changed; no artifact can be reported.")
        finally:
            os.close(current)

    def write(self, writer, props, scope, process_id, content, **kwargs) -> Path:
        _require_dedicated_process()
        if scope.kind != "task" or scope.primary_code not in TASK_FOLDERS:
            raise ExportGuardError("The export writer changed the selected Profile task.")
        _component(props.get("environment"), "Environment")
        _component(str(process_id), "Process ID")
        if self.published or os.listdir(self.run_fd):
            raise ExportGuardError("The private export directory must be empty before its single write.")
        self.verify_visible()
        original_cwd = os.open(".", os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fchdir(self.run_fd)
            # Keep Shared's naming and write behavior; its relative path cannot
            # follow a replaced project/export directory component.
            result = writer(props, scope, process_id, content,
                            **{**kwargs, "output_dir": Path(".")})
        finally:
            try:
                os.fchdir(original_cwd)
            finally:
                os.close(original_cwd)
        self.verify_visible()
        result = Path(result)
        if result.is_absolute() or len(result.parts) != 1:
            raise ExportGuardError("The shared writer returned an unexpected artifact path.")
        name = _component(result.name, "Artifact name")
        if os.listdir(self.run_fd) != [name]:
            raise ExportGuardError("The export did not produce exactly one artifact.")
        info = os.stat(name, dir_fd=self.run_fd, follow_symlinks=False)
        if not stat.S_ISREG(info.st_mode) or info.st_size != len(content):
            raise ExportGuardError("The export artifact is not the complete regular file expected.")
        self.artifact_path = self.path / name
        self.published = True
        return self.artifact_path

    def close(self) -> None:
        if self.run_fd is not None:
            try:
                if not self.published:
                    # This fresh private directory belongs to this invocation.
                    # Never recurse into or follow an unexpected entry.
                    for name in os.listdir(self.run_fd):
                        info = os.stat(name, dir_fd=self.run_fd, follow_symlinks=False)
                        if not stat.S_ISDIR(info.st_mode):
                            os.unlink(name, dir_fd=self.run_fd)
                    visible = os.stat(self.run_name, dir_fd=self.parent_fd, follow_symlinks=False)
                    if (visible.st_dev, visible.st_ino) == _identity(self.run_fd):
                        os.rmdir(self.run_name, dir_fd=self.parent_fd)
            except OSError:
                # Do not replace the original workflow failure with cleanup
                # errors or delete a replacement directory we do not own.
                pass
            finally:
                os.close(self.run_fd)
                self.run_fd = None
        if self.parent_fd is not None:
            os.close(self.parent_fd)
            self.parent_fd = None


class _ProfileTokenLog:
    """Bind Core's public logger to its verified selected-project destination."""

    def __init__(self, repository: Path, project_id: str, logger):
        self.repository = repository
        self.project_id = project_id
        self.logger = logger
        self.logger_globals = logger.__globals__
        self.path_resolver = self.logger_globals["token_log_path"]
        self.path = Path(self.path_resolver(project_id, root=repository))
        artifacts = repository / "project" / project_id / "artifacts"
        if ".." in self.path.parts or not self.path.is_relative_to(artifacts):
            raise ExportGuardError("The token log must belong to the selected project's artifacts.")
        _component(self.path.name, "Token log filename")
        self.parent_fd = _open_directory(repository, self.path.parent, create=True)
        self.log_fd = None
        try:
            flags = os.O_RDWR | os.O_NOFOLLOW | os.O_NONBLOCK
            try:
                self.log_fd = os.open(self.path.name, flags | os.O_CREAT | os.O_EXCL,
                                      mode=0o600, dir_fd=self.parent_fd)
            except FileExistsError:
                self.log_fd = os.open(self.path.name, flags, dir_fd=self.parent_fd)
            self.verify_visible()
        except BaseException:
            self.close()
            raise

    def verify_visible(self) -> None:
        current = _open_directory(self.repository, self.path.parent, create=False)
        try:
            if _identity(current) != _identity(self.parent_fd):
                raise ExportGuardError("The selected token log directory changed.")
        finally:
            os.close(current)
        held = os.fstat(self.log_fd)
        visible = os.stat(self.path.name, dir_fd=self.parent_fd, follow_symlinks=False)
        if (not stat.S_ISREG(held.st_mode) or held.st_nlink != 1
                or not stat.S_ISREG(visible.st_mode) or visible.st_nlink != 1
                or (visible.st_dev, visible.st_ino) != _identity(self.log_fd)):
            raise ExportGuardError("The token log must remain the same regular file with one link.")

    def append(self, **kwargs) -> Path:
        _require_dedicated_process()
        if kwargs.get("project_id") != self.project_id:
            raise ExportGuardError("The token logger changed the selected Profile project.")
        self.verify_visible()
        original_cwd = os.open(".", os.O_RDONLY | os.O_DIRECTORY)
        original_resolver = self.logger_globals["token_log_path"]

        def local_path(project_id, root=None):
            if project_id != self.project_id or root != self.repository:
                raise ExportGuardError("The token log does not match the selected project root.")
            return Path(self.path.name)

        try:
            os.fchdir(self.parent_fd)
            self.logger_globals["token_log_path"] = local_path
            result = self.logger(**{**kwargs, "root": self.repository})
        finally:
            self.logger_globals["token_log_path"] = original_resolver
            try:
                os.fchdir(original_cwd)
            finally:
                os.close(original_cwd)
        self.verify_visible()
        if Path(result) != Path(self.path.name):
            raise ExportGuardError("The Core token logger returned an unexpected path.")
        return self.path

    def close(self) -> None:
        # Existing log content is never rolled back or removed. A new empty
        # regular log may remain when a later workflow step fails.
        for attribute in ("log_fd", "parent_fd"):
            fd = getattr(self, attribute)
            if fd is not None:
                os.close(fd)
                setattr(self, attribute, None)


def _actor_gate(task_code, expected_username=None):
    script = Path(__file__).resolve().with_name("authenticated_actor.py")
    if script.resolve(strict=True) != script or not script.is_relative_to(REPOSITORY_ROOT):
        raise ExportGuardError("The account preflight must come from the trusted repository.")
    spec = importlib.util.spec_from_file_location("collections_profile_export_actor", script)
    if spec is None or spec.loader is None:
        raise ExportGuardError("The Profile account preflight is unavailable.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.ActorGate(task_code, expected_username)


def run_export(exporter, *, repository_root: Path = REPOSITORY_ROOT,
               expected_username=None, actor_gate=None, access_token=None):
    """Invoke the selected public Shared workflow; root injection is test-only."""
    repository = Path(repository_root).resolve(strict=True)
    originals = {name: getattr(exporter, name) for name in
                 ("parse_args", "resolve_task", "create_export_process", "wait_for_result",
                  "download_result", "write_export_artifact", "append_token_usage_log",
                  "get_access_token")}
    destination = None
    token_log = None
    selected_task = None
    gate = actor_gate
    properties_path = None
    requested_cache = None

    def parse():
        nonlocal destination, token_log, selected_task, gate, properties_path, requested_cache
        parser_output = io.StringIO()
        parser_errors = io.StringIO()
        try:
            # Native parser diagnostics may echo unknown arguments, including a
            # misplaced credential. Only successful help output is publishable.
            with redirect_stdout(parser_output), redirect_stderr(parser_errors):
                args = originals["parse_args"]()
        except SystemExit as error:
            if error.code == 0 and any(arg in {"--help", "-h"} for arg in sys.argv[1:]):
                print(parser_output.getvalue(), end="")
                print("\nProfile adapter requirements (override the Shared defaults above):")
                print("  --project-id is required; project selection fallback is not used.")
                print("  --task-code must be " + " or ".join(TASK_FOLDERS) + ".")
                print("  --task-name is not accepted by this adapter.")
                print("  --access-token is accepted only by the in-process interface, not this CLI.")
                print("  --output-dir selects a parent within that project's exports;")
                print("  each export is saved in a fresh private run subdirectory.")
                print("  Run this adapter as a dedicated, single-threaded CLI process.")
                print("  --expected-username is required; authentication uses a task-selected isolated Core cache.")
                raise
            raise ExportGuardError("The Shared export arguments are invalid.") from None
        _require_dedicated_process()
        if args.access_token is not None:
            raise ExportGuardError("Pass tokens only through the in-process run_export interface.")
        args.access_token = access_token
        if args.task_name or args.task_code not in TASK_FOLDERS:
            raise ExportGuardError("Use the exact task code for Manage Collections Task Default Profile Option.")
        project_id = _component(args.project_id, "Explicit project ID")
        if project_id == "_template":
            raise ExportGuardError("Select a project workspace, not the project template.")
        selected_task = args.task_code
        exports = repository / "project" / project_id / "exports"
        parent = (Path(args.output_dir) if args.output_dir else
                  exports / "financials" / "collections" / TASK_FOLDERS[selected_task])
        if ".." in parent.parts:
            raise ExportGuardError("The export destination must not contain parent traversal.")
        parent = Path(os.path.abspath(parent))
        if not parent.is_relative_to(exports):
            raise ExportGuardError("The export destination must be within the selected project's exports.")
        try:
            destination = _ProfileDestination(repository, parent)
            token_log = _ProfileTokenLog(repository, project_id, originals["append_token_usage_log"])
        except OSError:
            raise ExportGuardError("Destination preflight failed; check project paths and permissions.") from None
        args.output_dir = str(destination.path)
        if gate is None:
            gate = _actor_gate(selected_task, expected_username)
        if gate.task_code != selected_task:
            raise ExportGuardError("The account preflight does not match the selected task.")
        if expected_username is not None and gate.expected_username != expected_username:
            raise ExportGuardError("The account preflight does not match the selected account.")
        if not isinstance(gate.expected_username, str) or not gate.expected_username.strip():
            raise ExportGuardError("Select the acting account before authentication or export.")
        properties_path = gate.bind_profile(args.properties)
        requested_cache = args.token_cache
        return args

    def acquire(props, **kwargs):
        if gate is None or properties_path is None or kwargs.get("token_cache") != requested_cache:
            raise ExportGuardError("The selected authentication configuration changed.")
        selected = dict(kwargs)
        selected["token_cache"] = gate.cache_path(props, properties_path, requested_cache)
        token = originals["get_access_token"](props, **selected)
        return gate.verify(props, token)

    def verified_call(name):
        def invoke(props, access_token, *args, **kwargs):
            if gate is None:
                raise ExportGuardError("Account preflight must precede export execution.")
            try:
                gate.verify(props, access_token)
            except ValueError:
                raise ExportGuardError("Authenticated account verification failed; no export retry was added.",
                                       "authorization_or_privilege") from None
            return originals[name](props, access_token, *args, **kwargs)
        return invoke

    def write(props, scope, process_id, content, **kwargs):
        try:
            if destination is None or scope.primary_code != selected_task:
                raise ExportGuardError("The export writer does not match the selected Profile task.")
            return destination.write(originals["write_export_artifact"], props, scope,
                                     process_id, content, **kwargs)
        except ExportGuardError as error:
            error.failure_class = "artifact_persistence"
            raise
        except (OSError, ValueError, RuntimeError):
            raise ExportGuardError("Export persistence failed; retain the reported ProcessId for investigation.",
                                   "artifact_persistence") from None

    def append_log(**kwargs):
        try:
            if token_log is None or destination is None or not destination.published:
                raise ExportGuardError("The token log requires the selected project's published export.")
            return token_log.append(**kwargs)
        except (OSError, ValueError, RuntimeError) as error:
            message = str(error) if isinstance(error, ExportGuardError) else "Token log persistence failed."
            if destination is not None and destination.published:
                message += f" Published export retained: {destination.artifact_path}"
            raise ExportGuardError(message, "artifact_persistence") from None

    exporter.parse_args = parse
    exporter.get_access_token = acquire
    for name in ("resolve_task", "create_export_process", "wait_for_result", "download_result"):
        setattr(exporter, name, verified_call(name))
    exporter.write_export_artifact = write
    exporter.append_token_usage_log = append_log
    try:
        return exporter.main()
    finally:
        for name, original in originals.items():
            setattr(exporter, name, original)
        if destination is not None:
            destination.close()
        if token_log is not None:
            token_log.close()


def main() -> int:
    script = REPOSITORY_ROOT / "shared/setup-export/task-level-export/scripts/export_setup_task_csv.py"
    if script.resolve(strict=True) != script or not script.is_relative_to(REPOSITORY_ROOT):
        raise ExportGuardError("The Shared task exporter must come from the trusted repository.")
    dependencies = {
        "fusion_skill_paths": "shared/setup-export/task-level-export/scripts/fusion_skill_paths.py",
        "setup_task_csv_support": "shared/setup-export/task-level-export/scripts/setup_task_csv_support.py",
        "find_setup_task_code": "shared/setup-export/task-level-export/scripts/find_setup_task_code.py",
        "fusion_auth": "core/auth/fusion-oauth-authentication/scripts/fusion_auth.py",
        "fsm_csv_export_engine": "shared/setup-export/fsm-csv-export/scripts/fsm_csv_export_engine.py",
        "export_artifact_paths": "shared/setup-export/fsm-csv-export/scripts/export_artifact_paths.py",
        "pillar_skill_metadata": "shared/setup-export/fsm-csv-export/scripts/pillar_skill_metadata.py",
        "token_usage_logger": "core/project-mgmt/scripts/token_usage_logger.py",
    }
    for name, relative in dependencies.items():
        expected = REPOSITORY_ROOT / relative
        if expected.resolve(strict=True) != expected:
            raise ExportGuardError("A Shared dependency must have its fixed repository origin.")
        cached = sys.modules.get(name)
        if cached is not None:
            try:
                valid = (Path(cached.__file__).resolve(strict=True) == expected
                         and Path(cached.__spec__.origin).resolve(strict=True) == expected)
            except (AttributeError, OSError, TypeError):
                valid = False
            if not valid:
                raise ExportGuardError("Run the export adapter in its own trusted process.")
    sys.path.insert(0, str(script.parent))
    spec = importlib.util.spec_from_file_location("collections_profile_shared_task_export", script)
    if spec is None or spec.loader is None:
        raise ExportGuardError("The public Shared task exporter is unavailable.")
    exporter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(exporter)
    parser = argparse.ArgumentParser(add_help=False, allow_abbrev=False)
    parser.add_argument("--expected-username")
    args, remaining = parser.parse_known_args(sys.argv[1:])
    original_argv = sys.argv
    try:
        sys.argv = [original_argv[0], *remaining]
        return run_export(exporter, expected_username=args.expected_username)
    finally:
        sys.argv = original_argv


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except ExportGuardError as error:
        print(f"Profile export stopped [{error.failure_class}]: {error}", file=sys.stderr)
        raise SystemExit(2)
    except (OSError, ValueError, RuntimeError):
        print("Profile export failed; no automatic retry was added. Review the workflow diagnostics.", file=sys.stderr)
        raise SystemExit(1)
