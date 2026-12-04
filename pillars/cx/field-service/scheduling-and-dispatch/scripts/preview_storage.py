"""Private, no-clobber Field Service preview evidence; no transport or auth."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import secrets
import stat
import tempfile

ROOT = Path(__file__).resolve().parents[5]
MAX_BYTES = 8 * 1024 * 1024


def _location(output):
    path = Path(output).absolute()
    if '..' in path.parts:
        raise ValueError('Preview paths cannot contain traversal.')
    # Resolve only trusted root aliases (macOS /var and /tmp). Never resolve
    # caller-controlled descendants before checking them with directory FDs.
    temporary = Path(tempfile.gettempdir()).absolute()
    for alias in (temporary, temporary.resolve(), Path('/tmp'), Path('/tmp').resolve()):
        if path.is_relative_to(alias):
            return alias.resolve(), path.relative_to(alias)
    if path.is_relative_to(ROOT / 'project'):
        return ROOT, path.relative_to(ROOT)
    raise ValueError('Preview evidence must be inside OS temporary storage or the project workspace.')


@contextmanager
def _parent(output, *, create=False):
    if not hasattr(os, 'O_NOFOLLOW') or os.open not in os.supports_dir_fd:
        raise ValueError('Secure preview storage is unavailable on this platform.')
    root, relative = _location(output)
    if not relative.parts:
        raise ValueError('Preview output must identify a file.')
    descriptor = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for component in relative.parts[:-1]:
            if create:
                try:
                    os.mkdir(component, mode=0o700, dir_fd=descriptor)
                except FileExistsError:
                    pass
            child = os.open(component, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = child
        yield descriptor, relative.name
    finally:
        os.close(descriptor)


def _read(directory, name):
    descriptor = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
    with os.fdopen(descriptor, 'rb') as source:
        info = os.fstat(source.fileno())
        if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > MAX_BYTES:
            raise ValueError('Preview evidence must be a bounded regular single-link file.')
        data = source.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError('Preview evidence exceeds its size limit.')
        return data


def validate_preview_destination(output):
    """Check existing components without creating directories or reading links."""
    try:
        with _parent(output) as (directory, name):
            try:
                _read(directory, name)
            except FileNotFoundError:
                pass
    except FileNotFoundError:
        pass


def read_preview_json(output):
    with _parent(output) as (directory, name):
        return json.loads(_read(directory, name))


def validate_private_preview_destination(output):
    """Require a fresh temporary destination for a payload-bearing preview."""
    if Path(output).absolute().is_relative_to(ROOT):
        raise ValueError('Private payload previews cannot be stored in the repository.')
    root, _ = _location(output)
    if root == ROOT:
        raise ValueError('Private payload previews must remain in OS temporary storage.')
    try:
        with _parent(output) as (directory, name):
            try:
                os.stat(name, dir_fd=directory, follow_symlinks=False)
            except FileNotFoundError:
                pass
            else:
                raise FileExistsError('Preview output already exists; choose a fresh destination.')
    except FileNotFoundError:
        pass


def write_private_preview_json(output, evidence):
    """Publish private payload JSON once; refuse even identical existing bytes."""
    validate_private_preview_destination(output)
    write_preview_json(output, evidence, reuse_identical=False)


def write_preview_json(output, evidence, *, reuse_identical=True):
    """Publish once; an identical existing preview may be reused, never replaced."""
    data = (json.dumps(evidence, ensure_ascii=False, indent=2, sort_keys=True) + '\n').encode()
    _write_private_bytes(output, data, reuse_identical=reuse_identical)


def _write_private_bytes(output, data, *, reuse_identical):
    if len(data) > MAX_BYTES:
        raise ValueError('Preview evidence exceeds its size limit.')
    with _parent(output, create=True) as (directory, name):
        temporary = '.preview-' + secrets.token_hex(16)
        published = False
        staged = None
        try:
            descriptor = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                                 0o600, dir_fd=directory)
            with os.fdopen(descriptor, 'wb') as stream:
                stream.write(data)
                stream.flush()
                os.fsync(stream.fileno())
                staged = os.fstat(stream.fileno())
            try:
                os.link(temporary, name, src_dir_fd=directory, dst_dir_fd=directory, follow_symlinks=False)
                published = True
            except FileExistsError:
                if not reuse_identical or _read(directory, name) != data:
                    raise FileExistsError('Immutable preview already exists; create a fresh preview output and approval.') from None
            os.unlink(temporary, dir_fd=directory)
            with _parent(output) as (current, visible_name):
                before, after = os.fstat(directory), os.fstat(current)
                if ((before.st_dev, before.st_ino) != (after.st_dev, after.st_ino)
                        or _read(current, visible_name) != data):
                    raise ValueError('Preview location changed during publication.')
        except BaseException:
            if published:
                try:
                    visible = os.stat(name, dir_fd=directory, follow_symlinks=False)
                    if (visible.st_dev, visible.st_ino) == (staged.st_dev, staged.st_ino):
                        os.unlink(name, dir_fd=directory)
                except FileNotFoundError:
                    pass
            raise
        finally:
            try:
                os.unlink(temporary, dir_fd=directory)
            except FileNotFoundError:
                pass
