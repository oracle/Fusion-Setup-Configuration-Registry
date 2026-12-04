#!/usr/bin/env python3
"""Download an already-governed MTC export and persist only sanitized bytes.

No create/import calls. Authentication and transport are reused from core/shared.
The --input mode handles a user-supplied local export without modifying it.
"""
from __future__ import annotations

import argparse
import copy
import importlib.util
import io
import json
import os
import stat
from pathlib import Path
import sys
import zipfile


def adapter():
    spec = importlib.util.spec_from_file_location("mtc_export_adapter", Path(__file__).with_name("fsm_task_adapter.py"))
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def sanitize(content, runtime=None):
    m = runtime or adapter()
    c = m._load_contract(m._default_contract_path())
    package = m._read_package(content, c)
    policy = m._mtc_policy()
    configs = m._sensitive.configs_for(package)
    rows = copy.deepcopy(package.rows)
    omitted = []
    for row in rows[m.VALUES]:
        protocol = configs.get(row.get(m.PARENT))
        code = row.get("TransmitParameterCode")
        # The public, task-generated username sentinel is not a customer secret.
        # Keeping this exact literal allows post-import verification of the
        # placeholder while every other username value remains withheld.
        if (any(x["protocol"] == protocol and x["parameter"] == code
                and row.get("TransmitVarchar2Value") == x["value"]
                for x in policy["createPlaceholders"])
                and not any(row.get(c) for c in ("TransmitNumberValue", "TransmitDateValue"))):
            continue
        if m._sensitive.redact_value(policy, protocol, code) or any(
                m._sensitive.suspicious(row.get(col, "")) for col in m.COLS.values()):
            for col in m.COLS.values():
                if row.get(col):
                    omitted.append(row[col])
                    row[col] = m._sensitive.WITHHELD
    # Also suppress recognizable embedded credentials and duplicate secret text
    # in free-form CSV cells; raw source files and model-visible dumps are avoided.
    for values in rows.values():
        for row in values:
            for key, value in row.items():
                if value != m._sensitive.WITHHELD:
                    row[key] = m._sensitive._redact_metadata(value, sorted(set(omitted), key=len, reverse=True))
    output = io.BytesIO()
    with zipfile.ZipFile(output, "w") as z:
        for entity in c["package"]["entities"]:
            z.writestr(entity["member"], m._csv_bytes(entity["headers"], rows[entity["name"]]))
        metadata = c["package"]["metadataMember"]
        raw_metadata = package.member_bytes[metadata]
        # Metadata should contain no business values. Fail instead of silently
        # changing the FSM schema if a supplied package puts a secret there.
        if any(value.encode("utf-8") in raw_metadata for value in omitted if len(value) >= 8):
            raise ValueError("MTC-EXPORT: Sensitive content in metadata; package not saved.")
        z.writestr(metadata, raw_metadata)
    safe = output.getvalue()
    # Reparse before writing; sanitized snapshots remain exact-shape baselines.
    m._read_package(safe, c)
    return safe, {
        "status": "SANITIZED",
        "sensitivePolicySha256": m._sensitive.digest(),
        "sourceArchiveSha256": m._sha256_bytes(content),
        "sanitizedArchiveSha256": m._sha256_bytes(safe),
        "withheldValueCount": len(omitted),
        "credentialPreservation": "NOT_VERIFIED",
        "importable": False,
    }


def download(args):
    repo = Path(__file__).resolve().parents[6]
    sys.path.insert(0, str(repo / "shared/setup-export/task-level-export/scripts"))
    import get_setup_task_csv_export_result as shared
    from fsm_csv_export_engine import download_result, fusion_rest_json, result_resource
    props = shared.read_properties(Path(args.properties))
    shared.require_props(props, ["environment", "restBaseUrl"])
    token = shared.get_access_token(
        props, open_browser=False, token_cache=args.token_cache, force_login=False,
        callback_timeout=shared.DEFAULT_CALLBACK_TIMEOUT_SECONDS,
    )
    scope = shared.task_scope("IBY_MANAGE_TRANSMISSION_CONFIGURATIONS", template_only=args.template_only)
    process, items = shared.engine_wait_for_result(
        props, token, scope, args.process_id, args.wait_seconds, 10,
    )
    # Some pods expose the completed result by ID while the child collection
    # remains empty. Use the engine's documented singleton resource, never
    # infer success from ProcessCompletedFlag alone or start another export.
    if not items and shared.process_completed(process.get("ProcessCompletedFlag")):
        result = fusion_rest_json(props, result_resource(scope, args.process_id),
                                  access_token=token, query_params={"onlyData": "true"})
        items = [result]
    if shared.status_code(items) not in shared.SUCCESS_STATUS_CODES:
        # Process logs can contain submitted values; do not persist their payload.
        raise ValueError("MTC-EXPORT: Process not successful; inspect details through the governed UI.")
    content, _ = download_result(props, token, scope, args.process_id)
    return content


# Task-specific export persistence: only sanitized MTC bytes reach these handles.
REPOSITORY_ROOT = Path(__file__).resolve().parents[6]


class _CleanupError(ValueError):
    """An owned sanitized placeholder needs explicit local recovery."""


def _absolute_path(value):
    path = Path(value)
    if ".." in path.parts:
        raise ValueError("MTC-EXPORT: Path traversal is not allowed.")
    return Path(os.path.abspath(path))


def _windows_api():
    import ctypes
    from ctypes import wintypes
    api = ctypes.WinDLL("kernel32", use_last_error=True)
    api.CreateFileW.argtypes = [wintypes.LPCWSTR, wintypes.DWORD, wintypes.DWORD,
                               ctypes.c_void_p, wintypes.DWORD, wintypes.DWORD,
                               wintypes.HANDLE]
    api.CreateFileW.restype = wintypes.HANDLE
    api.GetFileInformationByHandleEx.argtypes = [wintypes.HANDLE, ctypes.c_int,
                                                ctypes.c_void_p, wintypes.DWORD]
    api.GetFileInformationByHandleEx.restype = wintypes.BOOL
    api.SetFileInformationByHandle.argtypes = [wintypes.HANDLE, ctypes.c_int,
                                              ctypes.c_void_p, wintypes.DWORD]
    api.SetFileInformationByHandle.restype = wintypes.BOOL
    api.CloseHandle.argtypes = [wintypes.HANDLE]
    api.CloseHandle.restype = wintypes.BOOL
    return api


def _windows_discard(handle):
    import ctypes
    delete = ctypes.c_ubyte(1)  # FILE_DISPOSITION_INFO.DeleteFile
    if not _windows_api().SetFileInformationByHandle(handle, 4, ctypes.byref(delete), 1):
        raise ctypes.WinError(ctypes.get_last_error())


def _windows_open(path, *, directory=False, create=False):
    import ctypes
    import msvcrt
    api = _windows_api()
    # Directory handles deny write/delete sharing. This pins every ancestor
    # against rename, junction/reparse substitution and metadata modification.
    access = 0x80 if directory else (0x40000000 | 0x10000 | 0x80 if create else 0x80000000)
    share = 0 if create else 1
    flags = 0x00200000 | (0x02000000 if directory else 0x80)
    handle = api.CreateFileW(str(path), access, share, None, 1 if create else 3, flags, None)
    if handle == ctypes.c_void_p(-1).value:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        # FILE_ATTRIBUTE_TAG_INFO (FileAttributeTagInfo = 9).
        info = (ctypes.c_ulong * 2)()
        if not api.GetFileInformationByHandleEx(handle, 9, ctypes.byref(info), ctypes.sizeof(info)):
            raise ctypes.WinError(ctypes.get_last_error())
        if info[0] & 0x400 or bool(info[0] & 0x10) != directory:
            raise ValueError("MTC-EXPORT: Linked or unexpected path type.")
        if directory:
            result, handle = handle, None
            return result
        fd = msvcrt.open_osfhandle(handle, (os.O_WRONLY if create else os.O_RDONLY) | os.O_BINARY)
        handle = None  # descriptor owns the native handle from here.
        return fd
    except BaseException:
        if create and handle is not None:
            try:
                _windows_discard(handle)
            except OSError as error:
                raise _CleanupError("MTC-EXPORT: Reserved output cleanup incomplete.") from error
        raise
    finally:
        if handle is not None:
            api.CloseHandle(handle)


class _ExportOutputs:
    """Reserve a new sanitized ZIP/report pair in one initialized project.

    Output parents must already exist. POSIX uses directory-relative no-follow
    opens; Windows pins each ancestor with non-reparse directory handles.
    No fallback to check-then-overwrite is permitted on unsupported platforms.
    """
    def __init__(self, project, output):
        self.project = _absolute_path(project)
        self.output = _absolute_path(output)
        self.report = self.output.with_suffix(".sanitization.json")
        self.directories = []
        self.files = []
        self.complete = False

    def _pin(self, directory):
        if os.name == "nt":
            if directory.drive.startswith("\\") or directory.anchor != directory.drive + "\\":
                raise ValueError("MTC-EXPORT: A local drive project is required.")
            current = Path(directory.anchor)
            for part in (None, *directory.parts[1:]):
                if part is not None:
                    current /= part
                handle = _windows_open(current, directory=True)
                self.directories.append(handle)
            return None
        if not (os.open in os.supports_dir_fd and os.stat in os.supports_dir_fd
                and os.unlink in os.supports_dir_fd and hasattr(os, "O_NOFOLLOW")
                and hasattr(os, "O_DIRECTORY")):
            raise ValueError("MTC-EXPORT: Secure directory-relative persistence is unavailable.")
        fd = os.open(directory.anchor, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        self.directories.append(fd)
        for part in directory.parts[1:]:
            fd = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            self.directories.append(fd)
        return fd

    def _open(self, path, parent, *, create=False):
        if os.name == "nt":
            return _windows_open(path, create=create)
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL if create else os.O_RDONLY
        fd = os.open(path.name, flags | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600, dir_fd=parent)
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            os.close(fd)
            raise ValueError("MTC-EXPORT: A regular file is required.")
        return fd

    def __enter__(self):
        try:
            repository = _absolute_path(REPOSITORY_ROOT)
            if self.project.parent != repository / "project" or self.project.name.startswith("_"):
                raise ValueError("MTC-EXPORT: Select an initialized project/<id> workspace.")
            if self.project / "exports" not in self.output.parents or self.output.suffix.lower() != ".zip":
                raise ValueError("MTC-EXPORT: Select a new ZIP under this project's exports directory.")
            for path in (self.project, self.output):
                for part in path.parts[1:]:
                    if (":" in part or part.endswith((" ", ".")) or
                            part.split(".")[0].upper() in {"CON", "PRN", "AUX", "NUL", "CONIN$", "CONOUT$", "CLOCK$",
                                                           *("COM" + str(n) for n in range(1, 10)),
                                                           *("LPT" + str(n) for n in range(1, 10))}):
                        raise ValueError("MTC-EXPORT: Ambiguous or reserved path component.")
            state = self.project / "state/project-state.json"
            state_parent = self._pin(state.parent)
            with os.fdopen(self._open(state, state_parent), "rb") as stream:
                raw = stream.read(1024 * 1024 + 1)
            if len(raw) > 1024 * 1024:
                raise ValueError("MTC-EXPORT: Invalid project state.")
            document = json.loads(raw)
            if not isinstance(document, dict) or document.get("status") not in {
                    "initialized", "in_progress", "blocked", "ready_for_review"}:
                raise ValueError("MTC-EXPORT: Initialized project state is required.")
            self.parent = self._pin(self.output.parent)
            # Both exclusive reservations precede local input reads and downloads.
            for path in (self.output, self.report):
                fd = self._open(path, self.parent, create=True)
                self.files.append((path, fd, os.fstat(fd)))
            return self
        except BaseException:
            self.__exit__(*sys.exc_info())
            raise

    def _write(self, fd, content):
        view = memoryview(content)
        while view:
            count = os.write(fd, view)
            if count <= 0:
                raise OSError("MTC-EXPORT: Incomplete sanitized artifact write.")
            view = view[count:]
        os.fsync(fd)

    def _verify_parent(self):
        if os.name != "nt":
            # Keep fd-relative operations on the original directory; never
            # follow a replacement alias during writes or failure cleanup.
            if (self.output.parent.resolve(strict=True) != self.output.parent or
                    not os.path.samestat(os.fstat(self.parent), self.output.parent.stat())):
                raise ValueError("MTC-EXPORT: Export directory identity changed.")

    def publish(self, safe, evidence):
        self._verify_parent()
        self._write(self.files[0][1], safe)
        self._write(self.files[1][1], (json.dumps(evidence, indent=2) + "\n").encode("utf-8"))
        self._verify_parent()
        self.complete = True

    def __exit__(self, exc_type, exc, traceback):
        cleanup_failed = False
        for path, fd, identity in reversed(self.files):
            try:
                if not self.complete or exc_type:
                    if os.name == "nt":
                        import msvcrt
                        _windows_discard(msvcrt.get_osfhandle(fd))
                    else:
                        current = os.stat(path.name, dir_fd=self.parent, follow_symlinks=False)
                        if os.path.samestat(identity, current):
                            os.unlink(path.name, dir_fd=self.parent)
                        else:
                            raise ValueError("MTC-EXPORT: Reserved output identity changed.")
            except (OSError, ValueError):
                cleanup_failed = True
            finally:
                try:
                    os.close(fd)
                except OSError:
                    cleanup_failed = True
        self.files.clear()
        for handle in reversed(self.directories):
            try:
                if os.name == "nt":
                    if not _windows_api().CloseHandle(handle):
                        cleanup_failed = True
                else:
                    os.close(handle)
            except OSError:
                cleanup_failed = True
        self.directories.clear()
        if cleanup_failed:
            raise _CleanupError("MTC-EXPORT: Artifact cleanup incomplete; inspect reserved paths before retrying.")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--input", type=Path)
    source.add_argument("--process-id")
    parser.add_argument("--properties")
    parser.add_argument("--token-cache")
    parser.add_argument("--template-only", action="store_true")
    parser.add_argument("--wait-seconds", type=int, default=0)
    parser.add_argument("--project-root", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args(argv)
    try:
        if args.process_id and not args.properties:
            raise ValueError("Properties path is required.")
        with _ExportOutputs(args.project_root, args.output) as outputs:
            raw = args.input.read_bytes() if args.input else download(args)
            safe, evidence = sanitize(raw)
            outputs.publish(safe, evidence)
        print(json.dumps(evidence))
        return 0
    except _CleanupError:
        print(json.dumps({"status": "FAIL", "code": "MTC_EXPORT_CLEANUP_INCOMPLETE",
                          "message": "No raw export was saved. Partial sanitized artifacts may remain at the requested output paths. Inspect and recover them explicitly; do not retry automatically."}))
        return 2
    except Exception:
        # Never echo source parse/HTTP exceptions, which may contain raw values.
        print(json.dumps({"status": "FAIL", "code": "MTC_EXPORT_SANITIZATION",
                          "message": "No raw export or process log was saved. Check the initialized project, existing export directory, input, authentication, export status and new output paths."}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
