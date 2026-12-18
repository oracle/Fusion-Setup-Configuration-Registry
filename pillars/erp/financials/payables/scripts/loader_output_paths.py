"""Selected-project output boundaries for Lookups receipts and Data Loader artifacts."""

from contextlib import contextmanager
import importlib.util
import os
from pathlib import Path
import secrets
import stat


REPOSITORY = Path(__file__).resolve().parents[5]


def export_paths():
    path = Path(__file__).resolve().with_name("guarded_task_export.py")
    if path.resolve(strict=True) != path or not path.is_relative_to(REPOSITORY):
        raise ValueError("The Payables path dependency must retain its trusted origin.")
    spec = importlib.util.spec_from_file_location("payables_loader_path_dependency", path)
    if spec is None or spec.loader is None:
        raise ValueError("The Payables path dependency is unavailable.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def write_project_receipt(project_id, destination, content):
    """Publish a complete new receipt beneath the selected project's artifacts."""
    paths = export_paths()
    paths._component(project_id, "Explicit project ID")
    if project_id == "_template":
        raise ValueError("Select an existing implementation project.")
    output = Path(destination).expanduser().absolute()
    artifacts = REPOSITORY / "project" / project_id / "artifacts"
    if ".." in output.parts or artifacts not in output.parents:
        raise ValueError("Receipt output must be under the selected project's artifacts directory.")
    for part in output.relative_to(artifacts).parts:
        paths._component(part, "Receipt path component")
    if (not {os.open, os.link, os.unlink}.issubset(os.supports_dir_fd)
            or os.link not in os.supports_follow_symlinks
            or not hasattr(os, "O_NOFOLLOW") or not hasattr(os, "O_DIRECTORY")):
        raise ValueError("This platform cannot safely create the Payables receipt.")
    parent = paths._open_directory(REPOSITORY, output.parent, create=False)
    staged = ".payables-receipt-" + secrets.token_hex(16)
    try:
        desc = os.open(staged, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                       mode=0o600, dir_fd=parent)
        try:
            with os.fdopen(desc, "w", encoding="utf-8") as stream:
                stream.write(content)
                stream.flush()
                os.fsync(stream.fileno())
            # Link only the completed file. An existing destination blocks
            # publication, even if another writer created it while we wrote.
            os.link(staged, output.name, src_dir_fd=parent, dst_dir_fd=parent, follow_symlinks=False)
        finally:
            os.unlink(staged, dir_fd=parent)
    finally:
        os.close(parent)


class ReadbackOutputs:
    """Pin the selected project's readback directory and write relative to it."""

    names = ("readback-run.json", "readback.zip", "readback-observation.json")

    def __init__(self, repository, project_id, destination):
        self.paths = export_paths()
        self.paths._require_dedicated_process()
        if (os.link not in os.supports_dir_fd or os.link not in os.supports_follow_symlinks
                or os.rename not in os.supports_dir_fd):
            raise ValueError("This platform cannot safely publish Payables readback results.")
        self.repository = Path(repository).resolve(strict=True)
        self.paths._component(project_id, "Explicit project ID")
        if project_id == "_template":
            raise ValueError("Select an existing implementation project.")
        exports = self.repository / "project" / project_id / "exports"
        raw = Path(destination).expanduser()
        path = raw if raw.is_absolute() else Path.cwd() / raw
        if path == exports or not path.is_relative_to(exports):
            raise ValueError("Readback must use a run directory under the selected project's exports.")
        for part in path.relative_to(exports).parts:
            self.paths._component(part, "Readback path component")
        self.path = path
        self.fd = None
        self.checkpoint = None
        os.close(self._open(exports.parent))

    def __enter__(self):
        return self

    def __exit__(self, *args):
        if self.fd is not None:
            os.close(self.fd)

    def _open(self, path, *, create=False):
        try:
            return self.paths._open_directory(self.repository, path, create=create)
        except OSError:
            raise ValueError("Readback output must use unlinked, accessible project directories.") from None

    def prepare(self, inputs, *, resume):
        if self.fd is None:
            ancestor = self.path
            while not ancestor.exists() and not ancestor.is_symlink():
                ancestor = ancestor.parent
            found = self._open(ancestor)
            if ancestor == self.path:
                self.fd = found
            else:
                os.close(found)
        if self.fd is None:
            if resume:
                raise ValueError("Resume requires an existing readback directory.")
            return
        self.verify_visible()
        for name in self.names:
            try:
                info = os.stat(name, dir_fd=self.fd, follow_symlinks=False)
            except FileNotFoundError:
                if resume and name == self.names[0]:
                    raise ValueError("Resume requires an existing regular read-back checkpoint.") from None
                continue
            if any(source.exists() and os.path.samestat(info, source.stat()) for source in inputs):
                raise ValueError("Read-back outputs must be distinct from all input files.")
            if resume and name == self.names[0]:
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                    raise ValueError("Resume requires a single-link regular read-back checkpoint.")
            else:
                raise ValueError("Read-back outputs already exist; inspect them without overwriting.")

    def pin(self, inputs, *, resume):
        if self.fd is None:
            self.fd = self._open(self.path, create=not resume)
        self.prepare(inputs, resume=resume)

    def verify_visible(self):
        current = self._open(self.path)
        try:
            if self.paths._identity(current) != self.paths._identity(self.fd):
                raise ValueError("The selected readback directory changed.")
        finally:
            os.close(current)

    def read_checkpoint(self):
        self.verify_visible()
        fd = os.open(self.names[0], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=self.fd)
        with os.fdopen(fd, "rb") as stream:
            info = os.fstat(stream.fileno())
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ValueError("Resume requires a single-link regular read-back checkpoint.")
            self.checkpoint = (info.st_dev, info.st_ino)
            return stream.read()

    def publish(self, name, content):
        if name not in self.names:
            raise ValueError("Invalid readback artifact name.")
        self.verify_visible()
        staged = ".payables-readback-" + secrets.token_hex(16)
        fd = os.open(staged, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                     mode=0o600, dir_fd=self.fd)
        try:
            with os.fdopen(fd, "wb") as stream:
                stream.write(content)
                stream.flush()
                os.fsync(stream.fileno())
                identity = self.paths._identity(stream.fileno())
            self.verify_visible()
            if name == self.names[0] and self.checkpoint is not None:
                info = os.stat(name, dir_fd=self.fd, follow_symlinks=False)
                if (info.st_dev, info.st_ino) != self.checkpoint or info.st_nlink != 1:
                    raise ValueError("The readback checkpoint changed; refusing to replace it.")
                os.rename(staged, name, src_dir_fd=self.fd, dst_dir_fd=self.fd)
            else:
                os.link(staged, name, src_dir_fd=self.fd, dst_dir_fd=self.fd, follow_symlinks=False)
            if name == self.names[0]:
                self.checkpoint = identity
            self.verify_visible()
        finally:
            try:
                os.unlink(staged, dir_fd=self.fd)
            except FileNotFoundError:
                pass


class LoaderOutputs:
    """Reserve fresh directories before authentication; Core still writes files."""

    def __init__(self, repository, project_id, command, args, *, retain_validation_archive=True):
        self.paths = export_paths()
        self.paths._require_dedicated_process()
        self.repository = Path(repository).resolve(strict=True)
        self.paths._component(project_id, "Explicit project ID")
        if project_id == "_template":
            raise ValueError("Select an existing implementation project.")
        self.project = self.repository / "project" / project_id
        fd = self.paths._open_directory(self.repository, self.project, create=False)
        os.close(fd)
        self.directories = {}
        self.names = {}
        self.command = command
        try:
            if getattr(args, "project_root", None) is not None or getattr(args, "review_output_dir", None) is not None:
                raise ValueError("Use the adapter project selection instead of native project/review directory overrides.")
            if getattr(args, "inline_output", None) is not None:
                raise ValueError("The selected loader route does not write deprecated inline output.")
            approved = getattr(args, "approved_preflight_envelope", None)
            if approved is not None:
                self.existing_file(approved)
                self.existing_file(getattr(args, "task_validation_envelope", None))
            elif command == "upload_and_initiate":
                self.reserve_file("preflight", getattr(args, "preflight_envelope_output", None))
            elif command == "validate_data_load_file" and retain_validation_archive:
                source = Path(args.source_path)
                requested = getattr(args, "output_zip", None) or self.default_parent / source.name
                self.reserve_file("archive", requested)
            elif command == "get_data_load_info":
                parent = getattr(args, "diagnostic_log_output_dir", None) or self.default_parent / "diagnostics"
                parent = self.contained(parent)
                for kind in ("fsm", "fbdi", "non_fsm", "cx_import"):
                    self.directories[kind] = self.paths._PayablesDestination(self.repository, parent)
        except BaseException:
            self.close()
            raise

    @property
    def default_parent(self):
        return self.project / "artifacts/pillars/erp/financials/payables/manage-payables-lookups/data-loader"

    def contained(self, value):
        if value is None:
            raise ValueError("A selected-project artifact destination is required.")
        raw = Path(value).expanduser()
        if ".." in raw.parts:
            raise ValueError("Artifact paths must not contain traversal.")
        path = raw if raw.is_absolute() else Path.cwd() / raw
        try:
            relative = path.relative_to(self.project)
        except ValueError:
            raise ValueError("Loader artifacts must remain under the selected project.") from None
        if not relative.parts or relative.parts[0] not in {"artifacts", "exports"}:
            raise ValueError("Loader artifacts must use the selected project's artifacts or exports directory.")
        for part in relative.parts:
            self.paths._component(part, "Artifact path component")
        return path

    def existing_file(self, value):
        path = self.contained(value)
        fd = self.paths._open_directory(self.repository, path.parent, create=False)
        try:
            info = os.stat(path.name, dir_fd=fd, follow_symlinks=False)
            if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                raise ValueError("An approved envelope must be a single-link regular project file.")
        finally:
            os.close(fd)
        return path

    def read_project_file(self, value):
        path = self.contained(value)
        parent = self.paths._open_directory(self.repository, path.parent, create=False)
        try:
            desc = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
            with os.fdopen(desc, "rb") as stream:
                info = os.fstat(stream.fileno())
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                    raise ValueError("Review evidence must be a single-link regular project file.")
                return stream.read()
        finally:
            os.close(parent)

    def reserve_file(self, kind, value):
        path = self.contained(value)
        fd = self.paths._open_directory(self.repository, path.parent, create=True)
        try:
            for name in (path.name, path.name + ".tmp"):
                try:
                    os.stat(name, dir_fd=fd, follow_symlinks=False)
                except FileNotFoundError:
                    continue
                raise ValueError("The selected artifact or temporary name already exists; use a fresh destination.")
        finally:
            os.close(fd)
        self.names[kind] = path.name
        self.directories[kind] = self.paths._PayablesDestination(self.repository, path.parent)

    @contextmanager
    def pinned(self, kind):
        directory = self.directories[kind]
        directory.verify_visible()
        if os.listdir(directory.run_fd):
            raise ValueError("The private loader output directory must be empty before its writer runs.")
        cwd = os.open(".", os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fchdir(directory.run_fd)
            yield directory
        finally:
            try:
                os.fchdir(cwd)
            finally:
                os.close(cwd)
            # Preserve partial artifacts for diagnosis; never follow/remove them.
            if os.listdir(directory.run_fd):
                directory.published = True
            directory.verify_visible()
            for name in os.listdir(directory.run_fd):
                self.paths._component(name, "Native artifact name")
                info = os.stat(name, dir_fd=directory.run_fd, follow_symlinks=False)
                if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
                    raise ValueError("A native output must be a single-link regular file.")

    def write_file(self, kind, writer):
        name = self.names[kind]
        with self.pinned(kind) as directory:
            result = Path(writer(Path(name)))
            if result.resolve() != directory.path / name or os.listdir(directory.run_fd) != [name]:
                raise ValueError("The native writer returned an unexpected artifact.")
        return directory.path / name

    def write_logs(self, kind, writer, result):
        with self.pinned(kind):
            writer(result, Path("."))

    def close(self):
        for directory in self.directories.values():
            directory.close()
        self.directories.clear()
