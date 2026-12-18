"""Fingerprint the local implementation behind the public compatibility facades."""
import hashlib
import json
from pathlib import Path

_SCRIPTS = Path(__file__).resolve().parents[1]


def implementation_evidence():
    paths = [*_SCRIPTS.glob('*.py'), *(_SCRIPTS / 'src_engine').rglob('*.py')]
    files = {}
    for path in sorted(paths):
        if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(_SCRIPTS.resolve()):
            raise ValueError('SRC implementation source must be a contained regular file')
        files[path.relative_to(_SCRIPTS).as_posix()] = hashlib.sha256(path.read_bytes()).hexdigest()
    if not files:
        raise ValueError('SRC implementation source is unavailable')
    record = {'schemaVersion': 1, 'scope': 'SRC scripts and engine sources', 'files': files}
    encoded = json.dumps(record, sort_keys=True, separators=(',', ':')).encode()
    return {**record, 'sha256': hashlib.sha256(encoded).hexdigest()}
