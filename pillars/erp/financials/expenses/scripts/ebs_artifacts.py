"""Local artifact preflight/publication for Expenses EBS intake workflows."""
from contextlib import ExitStack, contextmanager
import json
import os
from pathlib import Path
import secrets

REPOSITORY_ROOT = Path(__file__).resolve().parents[5]
STATUSES = {'initialized', 'in_progress', 'blocked', 'ready_for_review'}
SAFE_IO = (all(hasattr(os, key) for key in ('O_DIRECTORY', 'O_NOFOLLOW'))
           and all(fn in os.supports_dir_fd for fn in (os.open, os.mkdir, os.link, os.stat, os.unlink)))


def validate_artifact_path(destination, project_root, *, repository_root=REPOSITORY_ROOT, new=True):
    """Require initialized project artifacts; this preflight performs no writes."""
    project, output, repo = (Path(value).absolute() for value in (project_root, destination, repository_root))
    if any('..' in path.parts for path in (project, output, repo)):
        raise ValueError('Expenses artifact paths must not traverse directories')
    if project.parent != repo / 'project' or project.name.startswith('_'):
        raise ValueError('Select an initialized project in this repository')
    state = project / 'state/project-state.json'
    for path in (output, state):
        if any(p.is_symlink() for p in (path, *path.parents)):
            raise ValueError('Expenses artifact paths must not contain symlinks')
    if state.stat().st_size > 1024 * 1024:
        raise ValueError('Project state exceeds the supported size')
    value = json.loads(state.read_text(encoding='utf-8'))
    if not isinstance(value, dict) or value.get('status') not in STATUSES:
        raise ValueError('Initialized project state is required')
    artifacts = project / 'artifacts'
    if artifacts not in output.parents and not (not new and output == artifacts):
        raise ValueError('Output must remain within the selected project artifacts')
    if new and output.exists():
        raise FileExistsError('Artifact destination already exists')
    return output


@contextmanager
def artifact_directory(destination, project_root, *, repository_root=REPOSITORY_ROOT, exclusive=False):
    """Create/open an approved EBS intake directory using no-follow handles."""
    path = validate_artifact_path(destination, project_root, repository_root=repository_root, new=exclusive)
    if not SAFE_IO:
        raise OSError('Safe directory-relative artifact publication is unavailable on this host')
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    with ExitStack() as stack:
        fd = os.open(path.anchor, flags)
        stack.callback(os.close, fd)
        for index, part in enumerate(path.parts[1:], 1):
            try:
                os.mkdir(part, mode=0o700, dir_fd=fd)
            except FileExistsError:
                if exclusive and index == len(path.parts) - 1:
                    raise
            fd = os.open(part, flags, dir_fd=fd)
            stack.callback(os.close, fd)
        yield fd


def publish_json(directory, name, value):
    """Publish one complete private intake JSON file without overwrite."""
    content = (json.dumps(value, indent=2, ensure_ascii=False) + '\n').encode('utf-8')
    publish_bytes(directory, name, content)


def publish_bytes(directory, name, content):
    """Publish through a pinned directory and return the created inode identity."""
    if Path(name).name != name or name in ('', '.', '..'):
        raise ValueError('A single artifact filename is required')
    temporary = '.ebs-' + secrets.token_hex(16) + '.tmp'
    fd = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=directory)
    try:
        owned = os.fstat(fd)
        stream = os.fdopen(fd, 'wb')
        fd = None
        with stream:
            if stream.write(content) != len(content):
                raise OSError('Incomplete artifact write')
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temporary, name, src_dir_fd=directory, dst_dir_fd=directory, follow_symlinks=False)
        return owned.st_dev, owned.st_ino
    finally:
        if fd is not None:
            os.close(fd)
        os.unlink(temporary, dir_fd=directory)
