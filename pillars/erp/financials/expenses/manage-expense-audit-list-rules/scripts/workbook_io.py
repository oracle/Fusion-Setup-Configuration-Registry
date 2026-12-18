"""Local workbook file handling; regular inputs and exclusive new outputs."""
import os
from pathlib import Path
import stat


def _path(path):
    path = Path(path).absolute()
    if '..' in path.parts or any(p.is_symlink() for p in (path,*path.parents)):
        raise ValueError('Symlink and traversal paths are unsupported.')
    return path


def read_input_bytes(path):
    path = _path(path)
    fd = os.open(path, os.O_RDONLY | os.O_NONBLOCK | getattr(os,'O_NOFOLLOW',0))
    with os.fdopen(fd,'rb') as stream:
        meta = os.fstat(stream.fileno())
        if not stat.S_ISREG(meta.st_mode) or meta.st_size > 25_000_000:
            raise ValueError('Input must be a regular file no larger than 25 MB.')
        value = stream.read(25_000_001)
        if len(value) > 25_000_000:
            raise ValueError('Input exceeds 25 MB.')
        return value


def validate_new_outputs(outputs, inputs):
    outputs = [_path(p) for p in outputs]; inputs = [_path(p) for p in inputs]
    if len(set(outputs)) != len(outputs):
        raise ValueError('Outputs must be distinct.')
    for path in outputs:
        if path.exists() or path in inputs:
            raise ValueError('Refusing to overwrite an output or input file.')
