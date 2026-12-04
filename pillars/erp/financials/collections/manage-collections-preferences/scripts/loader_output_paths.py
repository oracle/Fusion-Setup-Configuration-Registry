"""Selected-project output boundaries for the Preferences Data Loader adapter."""

from contextlib import contextmanager
import importlib.util
import os
from pathlib import Path
import stat


REPOSITORY = Path(__file__).resolve().parents[6]


def export_paths():
    path = Path(__file__).resolve().with_name("guarded_task_export.py")
    if path.resolve(strict=True) != path or not path.is_relative_to(REPOSITORY):
        raise ValueError("The Preferences path dependency must retain its trusted origin.")
    spec = importlib.util.spec_from_file_location("preferences_loader_path_dependency", path)
    if spec is None or spec.loader is None:
        raise ValueError("The Preferences path dependency is unavailable.")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class LoaderOutputs:
    """Reserve fresh directories before authentication; Core still writes files."""

    def __init__(self, repository, project_id, command, args):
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
            elif command == "validate_data_load_file":
                source = Path(args.source_path)
                requested = getattr(args, "output_zip", None) or self.default_parent / source.name
                self.reserve_file("archive", requested)
            elif command == "get_data_load_info":
                parent = getattr(args, "diagnostic_log_output_dir", None) or self.default_parent / "diagnostics"
                parent = self.contained(parent)
                for kind in ("fsm", "fbdi", "non_fsm", "cx_import"):
                    self.directories[kind] = self.paths._PreferencesDestination(self.repository, parent)
        except BaseException:
            self.close()
            raise

    @property
    def default_parent(self):
        return self.project / "artifacts/pillars/erp/financials/collections/manage-collections-preferences/data-loader"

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
        self.directories[kind] = self.paths._PreferencesDestination(self.repository, path.parent)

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


class OfflineOutputs(LoaderOutputs):
    """Pin every declared offline output to fresh selected-project directories."""

    def __init__(self, repository, project_id, outputs, inputs):
        self.paths = export_paths()
        self.paths._require_dedicated_process()
        self.repository = Path(repository).resolve(strict=True)
        self.paths._component(project_id, "Explicit project ID")
        if project_id == "_template":
            raise ValueError("Select an existing implementation project.")
        self.project = self.repository / "project" / project_id
        fd = self.paths._open_directory(self.repository, self.project, create=False)
        os.close(fd)
        self.directories, self.names = {}, {}
        self.command = "offline"
        try:
            destinations = {name: self.contained(path) for name, path in outputs.items()}
            resolved = [path.resolve() for path in destinations.values()]
            sources = {Path(path).resolve() for path in inputs}
            if len(resolved) != len(set(resolved)) or any(path in sources for path in resolved):
                raise ValueError("Offline outputs must be distinct and must not alias inputs.")
            if any(path != other and path.is_relative_to(other) for path in resolved for other in resolved):
                raise ValueError("Offline output paths cannot contain each other.")
            for name, path in destinations.items():
                self.reserve_file(name, path)
        except BaseException:
            self.close()
            raise

    def actual(self, name):
        return self.directories[name].path / self.names[name]
