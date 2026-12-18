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
from xml.etree import ElementTree
import zipfile

ROOT = 'FND_APP_DESCRIPTIVE_FLEXFIELD'
FIELDS = ('ApplicationId', 'DescriptiveFlexfieldCode', 'Name', 'Delimiter')
METADATA = 'ASM_SETUP_CSV_METADATA.xml'
DELIMITER_UNSET = object()
BI_FLAG = 'BIEnabledFlag'
SEGMENT_KEYS = {
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT.csv': ('SegmentCode',),
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT.csv': (
        'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT.ContextCode', 'SegmentCode'),
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_SEGMENT.csv': ('ContextCode',),
}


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
        if METADATA not in names:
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


def csv_bytes(headers, rows=()):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=headers, lineterminator='\r\n',
                            extrasaction='ignore')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode('utf-8')


def seeded_dff_name(code, skill_path=None):
    """Read the exact seeded header Name for a documented Payables DFF."""
    path = Path(skill_path) if skill_path else Path(__file__).resolve().parents[1] / 'SKILL.md'
    text = path.read_text(encoding='utf-8')
    section = re.search(r'^## Native parent metadata defaults\n(.*?)(?=^## |\Z)',
                        text, flags=re.M | re.S)
    block = re.search(r'```json\s*(.*?)\s*```', section.group(1), flags=re.S) if section else None
    if block is None:
        raise ValueError('Missing SKILL.md native parent metadata defaults')
    defaults = json.loads(block.group(1))
    if (defaults.get('application_id') != '200'
            or not isinstance(defaults.get('names'), dict)):
        raise ValueError('Invalid SKILL.md native parent metadata defaults')
    if code not in defaults['names']:
        raise ValueError('DFF is absent from the documented Payables catalog: ' + code)
    name = defaults['names'][code]
    if not isinstance(name, str) or not name.strip():
        raise ValueError('Invalid seeded DFF Name for ' + code)
    return name


def validate_saved_header(evidence, code, environment):
    if not isinstance(evidence, dict):
        raise ValueError('Current DFF parent metadata must be a JSON object')
    if (evidence.get('environment') != environment
            or evidence.get('ApplicationId') != '200'
            or evidence.get('DescriptiveFlexfieldCode') != code):
        raise ValueError('Current DFF parent metadata does not match the environment, application, or DFF')


def resolve_parent(members, code, environment, application_id='200', skill_path=None,
                   *, current_parent=None):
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
    seeded_name = seeded_dff_name(code, skill_path)
    if current_parent is None:
        raise ValueError('An omitted export parent requires saved DFF header evidence')
    validate_saved_header(current_parent, code, environment)
    if 'Delimiter' not in current_parent:
        raise ValueError('An omitted export parent requires the current saved DFF Delimiter '
                         'from Fusion setup or the user')
    saved_delimiter = current_parent['Delimiter']
    if not isinstance(saved_delimiter, str) or len(saved_delimiter) > 1:
        raise ValueError('Current DFF Delimiter must be a string of at most one character')
    parent = dict.fromkeys(headers, '')
    parent.update(ApplicationId='200', DescriptiveFlexfieldCode=code,
                  Name=seeded_name, Delimiter=saved_delimiter)
    return parent, 'current_parent_evidence'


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


def project_parent_metadata(metadata, headers, output_headers):
    """Validate the parent CSV definition and remove the omitted Description pair."""
    try:
        document = ElementTree.fromstring(metadata)
    except ElementTree.ParseError as exc:
        raise ValueError('Malformed native FSM metadata XML') from exc
    rows = [row for row in document.iter('MigrationProcessBusinessObjectCSVMetadataVORow')
            if row.findtext('BusinessObjectShortName') == ROOT]
    if len(rows) != 1:
        raise ValueError('Expected exactly one native FSM metadata entry for ' + ROOT)
    attributes = rows[0].find('XmlAttributeList')
    types = rows[0].find('XmlAttributeTypeList')
    if attributes is None or types is None:
        raise ValueError('Native FSM parent metadata is missing attributes or types')
    names = (attributes.text or '').split(',')
    data_types = (types.text or '').split(',')
    if (len(names) != len(data_types) or len(names) != len(set(names))
            or set(names) != set(headers)):
        raise ValueError('Native FSM parent attributes and types differ from CSV headers')
    if 'Description' not in names or 'Description' in output_headers:
        return metadata
    index = names.index('Description')
    del names[index]
    del data_types[index]
    attributes.text = ','.join(names)
    types.text = ','.join(data_types)
    return ElementTree.tostring(document, encoding='utf-8')


def apply_segment_bi_flags(candidate, baseline, code):
    """Fill omitted BI flags for selected native segment rows before capture."""
    scope = {ROOT + '.ApplicationId': '200', ROOT + '.DescriptiveFlexfieldCode': code}
    for member, keys in SEGMENT_KEYS.items():
        if member not in candidate:
            continue
        headers, rows = table(candidate[member])
        selected = [row for row in rows if all(row.get(k) == v for k, v in scope.items())]
        if not selected:
            continue
        baseline_headers, baseline_rows = table(baseline[member])
        required = {*scope, *keys, BI_FLAG}
        if not required <= set(headers) or not required <= set(baseline_headers):
            raise ValueError(f'{member} lacks native segment identity or {BI_FLAG} headers')

        existing_flags = {}
        for row in baseline_rows:
            if all(row[k] == v for k, v in scope.items()):
                identity = tuple(row[k] for k in keys)
                if identity in existing_flags:
                    raise ValueError(f'{member} has ambiguous baseline segment identity {identity}')
                existing_flags[identity] = row[BI_FLAG]

        changed = False
        for row in selected:
            identity = tuple(row[k] for k in keys)
            value = row[BI_FLAG] or existing_flags.get(identity, 'N')
            if value not in ('Y', 'N') and not (value == '' and identity in existing_flags):
                raise ValueError(f'{member} segment {identity} has an invalid {BI_FLAG}')
            if value != row[BI_FLAG]:
                row[BI_FLAG] = value
                changed = True
        if changed:
            candidate[member] = csv_bytes(headers, rows)


def prepare(candidate, baseline, code, environment, application_id='200', skill_path=None,
            *, current_parent=None, description=None, delimiter=DELIMITER_UNSET, header_only=False):
    selection = {'saved_header': current_parent}
    if description is not None:
        selection['description'] = description
    if delimiter is not DELIMITER_UNSET:
        selection['delimiter'] = delimiter
    result, sources = prepare_updates(candidate, baseline, {code: selection}, environment,
                                      application_id, skill_path, header_only=header_only)
    return result, sources[code]


def header_updates(selection, code, environment, include_description):
    updates = {}
    if include_description:
        if 'description' in selection:
            description = selection['description']
        else:
            evidence = selection.get('saved_header')
            if not isinstance(evidence, dict) or 'Description' not in evidence:
                raise ValueError(f'{code} requires the saved DFF Description from Fusion setup')
            validate_saved_header(evidence, code, environment)
            description = evidence['Description']
        if not isinstance(description, str) or len(description) > 240:
            raise ValueError('DFF header Description must be text of at most 240 characters')
        updates['Description'] = description
    if 'delimiter' in selection:
        delimiter = selection['delimiter']
        if not isinstance(delimiter, str) or len(delimiter) != 1 or delimiter.isspace():
            raise ValueError('A requested DFF header Delimiter must be one nonblank character')
        updates['Delimiter'] = delimiter
    return updates


def prepare_updates(candidate, baseline, selections, environment, application_id='200',
                    skill_path=None, *, header_only=False):
    if not isinstance(selections, dict) or not selections:
        raise ValueError('DFF selections must be a nonempty JSON object keyed by DFF code')
    allowed_fields = {'saved_header', 'description', 'use_saved_description', 'delimiter'}
    for code, selection in selections.items():
        if (not isinstance(selection, dict) or selection.keys() - allowed_fields
                or not isinstance(selection.get('use_saved_description', False), bool)):
            raise ValueError(f'{code} has invalid header update options')
    include_description = any('description' in selection or selection.get('use_saved_description')
                              for selection in selections.values())
    parents = {
        code: resolve_parent(baseline, code, environment, application_id, skill_path,
                             current_parent=selection.get('saved_header'))
        for code, selection in selections.items()
    }
    name = ROOT + '.csv'
    if header_only:
        if not include_description and not any('delimiter' in item for item in selections.values()):
            raise ValueError('Header-only updates require an explicit Description or Delimiter change')
        if candidate is None:
            candidate = {member: csv_bytes(table(payload)[0]) if member.endswith('.csv') else payload
                         for member, payload in baseline.items()}
        if candidate.keys() != baseline.keys():
            raise ValueError('Header-only candidate members differ from baseline')
        for member, payload in candidate.items():
            if member.endswith('.csv') and member != name:
                headers, rows = table(payload)
                if headers != table(baseline[member])[0] or rows:
                    raise ValueError('Header-only updates require native headers only in ' + member)

    headers, rows = table(candidate[name])
    baseline_headers, _ = table(baseline[name])
    output_headers = list(baseline_headers)
    if not include_description and 'Description' in output_headers:
        output_headers.remove('Description')
    if include_description and 'Description' not in output_headers:
        raise ValueError('Baseline does not declare the native parent Description field')
    if headers not in (baseline_headers, output_headers):
        raise ValueError('Candidate parent headers differ from baseline')
    selected_rows = {}
    for row in rows:
        code = row['DescriptiveFlexfieldCode']
        if row['ApplicationId'] == '200' and code in selections:
            if code in selected_rows:
                raise ValueError('Duplicate selected parent in candidate')
            selected_rows[code] = row
        elif header_only or include_description:
            raise ValueError('Candidate contains an unrelated parent row')
    sources = {}
    for code, selection in selections.items():
        parent, sources[code] = parents[code]
        updates = header_updates(selection, code, environment, include_description)
        selected = selected_rows.get(code)
        if selected is None:
            selected = parent
            rows.append(selected)
        else:
            if selected['Name'] != parent['Name']:
                raise ValueError('Candidate changes read-only DFF header Name')
            if any(selected[key] != parent[key] for key in output_headers if key not in updates):
                raise ValueError('Candidate changes a preserved parent field')
        selected.update(updates)
    result = dict(candidate)
    result[name] = csv_bytes(output_headers, rows)
    result[METADATA] = project_parent_metadata(candidate[METADATA], headers, output_headers)
    validate_parent_keys(result)
    if not header_only:
        for code in selections:
            apply_segment_bi_flags(result, baseline, code)
    return result, sources


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for arg in ('project-root', 'baseline', 'environment', 'output'):
        parser.add_argument('--' + arg, required=True)
    selection = parser.add_mutually_exclusive_group(required=True)
    selection.add_argument('--dff-code', help='Single selected DFF code.')
    selection.add_argument('--dff-selections', type=Path,
                           help='JSON object of DFF codes and their saved evidence or requested changes.')
    parser.add_argument('--candidate',
                        help='Candidate ZIP. Optional for header-only updates built from the baseline.')
    parser.add_argument('--header-only', action='store_true',
                        help='Prepare only the requested DFF parent rows, without child data rows.')
    parser.add_argument('--application-id', default='200')
    parser.add_argument('--current-parent-metadata', type=Path,
                        help='Saved Delimiter evidence for an omitted parent.')
    parser.add_argument('--description',
                        help='Explicitly requested Description for single-DFF mode.')
    parser.add_argument('--delimiter', default=DELIMITER_UNSET,
                        help='Explicit one-character, nonblank DFF header delimiter.')
    args = parser.parse_args()
    if args.candidate is None and not args.header_only:
        parser.error('--candidate is required unless --header-only is supplied')
    if args.dff_selections and (args.current_parent_metadata is not None or args.description is not None
                               or args.delimiter is not DELIMITER_UNSET):
        parser.error('Put all evidence and updates in --dff-selections when using that option')
    root, baseline_path, candidate_path, output_path = project_paths(
        args.project_root, args.baseline, args.candidate or args.baseline, args.output)
    with project_file(root, baseline_path, 'rb') as source:
        infos, baseline = read_package(source)
    candidate = None
    if args.candidate is not None:
        with project_file(root, candidate_path, 'rb') as source:
            infos, candidate = read_package(source)
    current_parent = None
    if args.current_parent_metadata is not None:
        evidence_path = Path(os.path.abspath(args.current_parent_metadata))
        with project_file(root, evidence_path, 'rb') as source:
            current_parent = json.load(source)
    if args.dff_selections:
        selection_path = Path(os.path.abspath(args.dff_selections))
        with project_file(root, selection_path, 'rb') as source:
            selections = json.load(source)
        result, source = prepare_updates(candidate, baseline, selections, args.environment,
                                         args.application_id, header_only=args.header_only)
    else:
        result, source = prepare(candidate, baseline, args.dff_code, args.environment,
                                 args.application_id, current_parent=current_parent,
                                 description=args.description, delimiter=args.delimiter,
                                 header_only=args.header_only)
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
