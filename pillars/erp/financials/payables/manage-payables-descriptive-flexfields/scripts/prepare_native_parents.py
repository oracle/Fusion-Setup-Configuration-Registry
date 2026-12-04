"""Local Payables native FSM parent preservation and foreign-key validation."""
import argparse
import csv
from contextlib import contextmanager
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import secrets
import sys
import zipfile

ROOT = 'FND_APP_DESCRIPTIVE_FLEXFIELD'
FIELDS = ('ApplicationId', 'DescriptiveFlexfieldCode', 'Name', 'Description', 'Delimiter')


def project_paths(project_root, baseline, candidate, output):
    root = Path(project_root).resolve(strict=True)
    if not root.is_dir() or root == Path(root.anchor):
        raise ValueError('Select the active project workspace, not a filesystem root')
    exports = (root / 'exports').resolve(strict=True)
    exports.relative_to(root)
    paths = [Path(p).resolve(strict=i < 2) for i, p in enumerate((baseline, candidate, output))]
    for path in paths:
        path.relative_to(exports)
        if path.suffix.lower() != '.zip':
            raise ValueError('Native source and destination must be project export ZIPs')
    return root, *paths


@contextmanager
def _staged_output(directory, name):
    """Publish only a complete file; rollback never unlinks the public name."""
    staging_name = '.fscr-native-' + secrets.token_hex(16)
    os.mkdir(staging_name, 0o700, dir_fd=directory)
    staging = None
    try:
        staging = os.open(staging_name, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                          dir_fd=directory)
        descriptor = os.open('package.zip', os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                             0o600, dir_fd=staging)
        try:
            handle = os.fdopen(descriptor, 'xb')
        except BaseException:
            os.close(descriptor)
            raise
        with handle:
            yield handle
        # link is atomic and refuses an occupied destination, including links.
        os.link('package.zip', name, src_dir_fd=staging, dst_dir_fd=directory,
                follow_symlinks=False)
    finally:
        if staging is not None:
            try:
                os.unlink('package.zip', dir_fd=staging)
            except FileNotFoundError:
                pass
            finally:
                os.close(staging)
        os.rmdir(staging_name, dir_fd=directory)


@contextmanager
def project_file(root, path, mode):
    """Anchor I/O to the approved project, rejecting symlink swaps at each step."""
    if not all(hasattr(os, flag) for flag in ('O_DIRECTORY', 'O_NOFOLLOW')):
        raise ValueError('Native package preparation requires POSIX no-follow file operations')
    if mode not in ('rb', 'xb'):
        raise ValueError('Project files require read-only or exclusive-write mode')
    parts = Path(path).relative_to(root).parts
    if not parts or any(p in ('..', '') for p in parts):
        raise ValueError('Unsafe project file path')
    directory = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for part in parts[:-1]:
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory)
            os.close(directory)
            directory = child
        if mode == 'xb':
            with _staged_output(directory, parts[-1]) as handle:
                yield handle
        else:
            descriptor = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW, dir_fd=directory)
            with os.fdopen(descriptor, mode) as handle:
                yield handle
    finally:
        os.close(directory)


def read_package(path):
    size = os.fstat(path.fileno()).st_size if hasattr(path, 'fileno') else Path(path).stat().st_size
    if size > 500_000_000:
        raise ValueError('Package exceeds 500 MB')
    with zipfile.ZipFile(path) as archive:
        infos = archive.infolist()
        if len(infos) > 2000 or sum(i.file_size for i in infos) > 500_000_000:
            raise ValueError('Package exceeds native preparation limits')
        names = set()
        for info in infos:
            name = info.filename
            if (name in names or name.startswith('/') or '\\' in name or ':' in name
                    or '..' in PurePosixPath(name).parts
                    or (info.external_attr >> 16) & 0o170000 == 0o120000):
                raise ValueError('Unsafe or duplicate package member: ' + name)
            names.add(name)
        if 'ASM_SETUP_CSV_METADATA.xml' not in names:
            raise ValueError('Missing native ASM_SETUP_CSV_METADATA.xml')
        return infos, {i.filename: archive.read(i.filename) for i in infos}


def table(data):
    reader = csv.DictReader(io.StringIO(data.decode('utf-8-sig')))
    headers = reader.fieldnames
    if not headers or len(set(headers)) != len(headers):
        raise ValueError('Missing or duplicate CSV headers')
    rows = list(reader)
    if any(None in row or any(v is None for v in row.values()) for row in rows):
        raise ValueError('Malformed native CSV row')
    return headers, rows


def skill_defaults(code, skill_path=None):
    """Derive fallback values exclusively from this task's declared SKILL.md."""
    path = Path(skill_path) if skill_path else Path(__file__).resolve().parents[1] / 'SKILL.md'
    text = path.read_text(encoding='utf-8')
    section = re.search(r'^## Native parent metadata defaults\n(.*?)(?=^## |\Z)',
                        text, flags=re.M | re.S)
    block = re.search(r'```json\s*(.*?)\s*```', section.group(1), flags=re.S) if section else None
    if block is None:
        raise ValueError('Missing SKILL.md native parent metadata defaults')
    defaults = json.loads(block.group(1))
    if (defaults.get('application_id') != '200'
            or defaults.get('name_source') != 'inventory_label_before_em_dash'
            or not isinstance(defaults.get('description_template'), str)
            or not isinstance(defaults.get('delimiter'), str)):
        raise ValueError('Invalid SKILL.md native parent metadata defaults')
    inventory = re.search(r'^### Documented Payables DFF tables\n(.*?)(?=^### |^## |\Z)',
                          text, flags=re.M | re.S)
    names = []
    for line in inventory.group(1).splitlines() if inventory else []:
        if not line.startswith('|'):
            continue
        cells = [cell.strip() for cell in line.strip('|').split('|')]
        if len(cells) == 3 and cells[2].strip('`') == code:
            names.append(cells[0].split(' — ', 1)[0].strip())
    if len(names) != 1 or not names[0]:
        raise ValueError('Missing or ambiguous SKILL.md DFF mapping: ' + code)
    return {'ApplicationId': defaults['application_id'], 'DescriptiveFlexfieldCode': code,
            'Name': names[0], 'Description': defaults['description_template'].format(Name=names[0]),
            'Delimiter': defaults['delimiter']}


def resolve_parent(members, code, environment, application_id='200', skill_path=None):
    if str(application_id) != '200':
        raise ValueError('Application ID conflicts with Payables scope (200)')
    name = ROOT + '.csv'
    headers, rows = table(members[name])
    if not set(FIELDS) <= set(headers):
        raise ValueError('Missing required native parent metadata headers')
    matches = [r for r in rows if r['ApplicationId'] == '200'
               and r['DescriptiveFlexfieldCode'] == code]
    if len(matches) > 1:
        raise ValueError('Ambiguous exact parent identity')
    if matches:
        return dict(matches[0]), 'current_export'
    if any(r['DescriptiveFlexfieldCode'] == code for r in rows):
        raise ValueError('Exported application identity conflicts with Payables scope')
    parent = dict.fromkeys(headers, '')
    parent.update(skill_defaults(code, skill_path))
    return parent, 'skill_defaults'


def validate_parent_keys(members):
    """Resolve every dotted FK group using the native parent CSV's own keys."""
    tables = {Path(n).stem: (n, *table(data)) for n, data in members.items()
              if n.endswith('.csv')}
    if len(tables) != sum(n.endswith('.csv') for n in members):
        raise ValueError('Duplicate native CSV business-object names')
    references = {}
    for _, headers, _ in tables.values():
        for header in headers:
            if '.' in header:
                parent, field = header.split('.', 1)
                references.setdefault(parent, set()).add(field)
    keys = {}
    for parent, direct in references.items():
        if parent not in tables:
            raise ValueError('Missing native parent member: ' + parent)
        _, headers, rows = tables[parent]
        identity = sorted(set(h for h in headers if '.' in h) | direct)
        if not set(identity) <= set(headers):
            raise ValueError('Missing parent identity header: ' + parent)
        index = set()
        for row in rows:
            key = tuple(row[h] for h in identity)
            if not all(key) or key in index:
                raise ValueError('Blank or ambiguous native parent key: ' + parent)
            index.add(key)
        keys[parent] = (identity, index)
    for name, headers, rows in tables.values():
        for parent in {h.split('.', 1)[0] for h in headers if '.' in h}:
            identity, index = keys[parent]
            child_headers = [h if '.' in h else parent + '.' + h for h in identity]
            if not set(child_headers) <= set(headers):
                raise ValueError('Incomplete child foreign key: ' + name + ' -> ' + parent)
            for number, row in enumerate(rows, 2):
                if tuple(row[h] for h in child_headers) not in index:
                    raise ValueError(f'Missing parent row: {name}:{number} -> {parent}')


def prepare(candidate, baseline, code, environment, application_id='200', skill_path=None):
    parent, source = resolve_parent(baseline, code, environment, application_id, skill_path)
    name = ROOT + '.csv'
    headers, rows = table(candidate[name])
    baseline_headers, _ = table(baseline[name])
    if headers != baseline_headers:
        raise ValueError('Candidate parent headers differ from baseline')
    matches = [r for r in rows if r.get('ApplicationId') == '200'
               and r.get('DescriptiveFlexfieldCode') == code]
    if len(matches) > 1:
        raise ValueError('Duplicate selected parent in candidate')
    result = dict(candidate)
    if matches:
        if any(matches[0][k] != parent[k] for k in FIELDS):
            raise ValueError('Candidate changes preserved parent metadata')
    else:
        stream = io.StringIO(newline='')
        csv.DictWriter(stream, fieldnames=headers, lineterminator='\r\n').writerow(parent)
        separator = b'' if not candidate[name] or candidate[name].endswith(b'\n') else b'\r\n'
        result[name] += separator + stream.getvalue().encode('utf-8')
    validate_parent_keys(result)
    return result, source


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('project-root', 'baseline', 'candidate', 'environment', 'dff-code', 'output'):
        parser.add_argument('--' + arg, required=True)
    parser.add_argument('--application-id', default='200')
    args = parser.parse_args()
    root, baseline_path, candidate_path, output_path = project_paths(
        args.project_root, args.baseline, args.candidate, args.output)
    with project_file(root, candidate_path, 'rb') as source:
        infos, candidate = read_package(source)
    with project_file(root, baseline_path, 'rb') as source:
        _, baseline = read_package(source)
    result, source = prepare(candidate, baseline, args.dff_code, args.environment,
                             args.application_id)
    # Validate everything before publishing a new, non-overwriting artifact.
    with project_file(root, output_path, 'xb') as handle:
        with zipfile.ZipFile(handle, 'w') as archive:
            for info in infos:
                archive.writestr(info, result[info.filename])
    print(json.dumps({'status': 'passed', 'application_id': '200',
                      'parent_metadata_source': source, 'output': args.output}))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, KeyError, OSError, zipfile.BadZipFile) as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
