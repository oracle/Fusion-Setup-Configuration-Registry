"""Private intake storage and atomic, non-overwriting template publication."""
import json
import os
from pathlib import Path
import tempfile

REPO = Path(__file__).resolve().parents[5]
ASSET = Path(__file__).resolve().parents[1] / 'assets/community-intake-template.xlsx'


def private_path(value):
    from community_workbook import require
    raw = Path(value).expanduser().absolute()
    # /tmp may itself be a platform alias; reject user-selected symlinks that
    # could redirect artifacts while still allowing the canonical temp root.
    require(not raw.is_symlink(), 'Select a regular private path, not a symbolic link.')
    resolved = raw.resolve()
    require(not resolved.is_relative_to(REPO.resolve()) and not raw.is_relative_to(REPO),
            'Keep filled workbooks and parsed intake outside the repository and project.')
    return resolved


def publish(destination, data):
    from community_workbook import require
    destination = private_path(destination)
    require(not destination.exists(), 'Output exists; choose a new private path.')
    destination.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    staging = None
    try:
        with tempfile.NamedTemporaryFile(dir=destination.parent, delete=False) as stream:
            staging = Path(stream.name)
            os.chmod(staging, 0o600)
            stream.write(data); stream.flush(); os.fsync(stream.fileno())
        os.link(staging, destination)  # Exclusive atomic publication, never replace.
    finally:
        if staging is not None:
            staging.unlink(missing_ok=True)
    return destination


def write_json(destination, value):
    return publish(destination, (json.dumps(value, indent=2)+'\n').encode())


def read_json(source):
    from community_workbook import require
    path = private_path(source)
    with path.open('rb') as stream:
        data = stream.read(50*1024*1024+1)
    require(len(data) <= 50*1024*1024, 'Private intake JSON exceeds the 50 MiB limit.')
    return json.loads(data)


def template_destination(output_dir):
    from community_workbook import require
    directory = private_path(output_dir)
    require(not directory.exists() or directory.is_dir(), 'Select a private output directory.')
    destination = directory / ASSET.name
    require(not destination.exists() and not destination.is_symlink(), 'Template already exists; choose a new directory.')
    return destination


def write_spreadsheet(output_dir, dry_run=False):
    from community_workbook import _parse, plan, require
    destination = template_destination(output_dir)
    asset = ASSET
    require(asset.is_file() and not asset.is_symlink(), 'Restore the bundled blank Community template.')
    data = asset.read_bytes()
    require(plan(_parse(data))['status'] == 'empty', 'Bundled template must have empty input sheets.')
    if not dry_run:
        publish(destination, data)
    return {'status': 'dry_run' if dry_run else 'created', 'file': str(destination),
            'direct_load_supported': False, 'submission_approved': False,
            'choices': 'generic; live values are revalidated before preview'}


def summarize(result):
    """Allowlisted project record: never copy request values, refs or messages."""
    return {'status': result['status'], 'write_eligible': False,
            'workbook_sha256': result.get('workbook_sha256'),
            'manifest_fingerprint': result.get('fingerprint', result.get('manifest_fingerprint')),
            'unit_count': len(result.get('units', [])),
            'errors': [{'failure_class': error.get('failure_class', 'input_validation'),
                        'locations': [{'sheet': source.get('sheet'), 'row': source.get('row')}
                                      for source in error.get('sources', [error.get('source', {})])
                                      if source.get('sheet') in ('Communities', 'Content Links', 'Members', 'Member Groups',
                                                                 'Categories', 'Topics', 'Topic members', 'Topic learning',
                                                                 'Official communities', 'Community members', 'Community learning')]}
                       for error in result.get('errors', [])]}
