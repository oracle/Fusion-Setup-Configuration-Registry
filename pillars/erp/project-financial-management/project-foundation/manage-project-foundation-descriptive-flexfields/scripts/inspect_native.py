#!/usr/bin/env python3
"""Inspect one immutable Project Foundation DFF export; no network or Fusion writes.

This reader proves exported configuration, never unexported/protected state,
registration completeness, free storage, import semantics or deployment impact.
"""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import csv
import hashlib
import io
import json
import os
from pathlib import Path, PurePosixPath
import re
import stat
import sys
import xml.etree.ElementTree as ET
import zipfile

TASK = 'PJF_MANAGE_PROJECT_FOUNDATION_DESCRIPTIVE_FLEXFIELDS'
ROOT = 'FND_APP_DESCRIPTIVE_FLEXFIELD'
CONTEXT = 'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT'
REGISTRATIONS = {'PJF_PROJECTS_DESC_FLEX': None, 'PJF_PROJECT_CLASS_CODE_DESC_FLEX': None, 'PJF_TASK_STRUCTURE_DFF': None, 'PJF_RBS_HEADERS_DESC_FLEX': None, 'PJF_CLASS_CATEGORIES_DESC_FLEX': None, 'PJF_CLASS_CODES_DESC_FLEX': None, 'PJF_COMP_DETAILS_DESC_FLEX': None, 'PJF_COMP_RULE_SET_DESC_FLEX': None, 'PJF_EVENT_TYPES_DESC_FLEX': None, 'PJF_EXP_CATEGORIES_DESC_FLEX': None, 'PJF_EXP_TYPES_DESC_FLEX': None, 'PJF_EXP_TYP_CLASS_LNKG_DESC_FLEX': None, 'PJF_IND_COST_CODE_DESC_FLEX': None, 'PJF_NONLAB_RES_DESC_FLEX': None}
MEMBERS = {
    ROOT: 'parent', CONTEXT: 'contexts',
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_SEGMENT': 'discriminator',
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT': 'global_segments',
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT': 'context_segments',
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_GLOBAL_SEGMENT_VALIDATOR': 'global_validators',
    'ORA_APPLICATION_DESCRIPTIVE_FLEXFIELD_CONTEXT_VALIDATOR': 'context_validators',
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_SEGMENT_LABEL': 'labels',
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_USAGE': 'usages',
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_CATEGORY': 'context_categories',
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_CONTEXT_USAGE': 'context_usages',
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE': 'pages',
    'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE_TASK_FLOW': 'page_task_flows',
}
AUDIT = {'CreationDate', 'CreatedBy', 'LastUpdateDate', 'LastUpdatedBy', 'LastUpdateLogin'}
MAX_EXPANDED_BYTES = 128 * 1024 * 1024


class InspectionError(ValueError):
    pass


def require(condition, message):
    if not condition:
        raise InspectionError(message)


def app_key(value):
    require(isinstance(value, str) and re.fullmatch(r'[0-9]+', value),
            'Invalid native application identity')
    return str(int(value))


def parent_key(row, root=False):
    prefix = '' if root else ROOT + '.'
    code = row.get(prefix + 'DescriptiveFlexfieldCode', '')
    require(bool(code), 'Missing native flexfield identity')
    return app_key(row.get(prefix + 'ApplicationId', '')), code


def xml_values(root, tag):
    return [n.text or '' for n in root.iter() if n.tag.rsplit('}', 1)[-1] == tag]


KEY_FIELDS = {
    'contexts': ('ContextCode',),
    'global_segments': ('ContextCode', 'SegmentCode'),
    'discriminator': ('ContextCode', 'SegmentCode'),
    'context_segments': (CONTEXT + '.ContextCode', 'SegmentCode'),
    'global_validators': ('ContextCode', 'ValidatorCode'),
    'context_validators': (CONTEXT + '.ContextCode', 'ValidatorCode'),
    'labels': ('SegmentLabelCode',), 'usages': ('FlexfieldUsageCode',),
    'context_categories': (CONTEXT + '.ContextCode', 'CategoryCode'),
    'context_usages': (CONTEXT + '.ContextCode', 'FlexfieldUsageCode'),
    'pages': ('ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_USAGE.FlexfieldUsageCode', 'CategoryCode', 'PageCode'),
    'page_task_flows': ('ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_USAGE.FlexfieldUsageCode',
                        'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE.CategoryCode',
                        'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_PAGE.PageCode', 'ContextCode', 'ContextCategoryCode'),
}


def validate_links(tables):
    parents = [parent_key(row, True) for row in tables['parent']]
    require(len(parents) == len(set(parents)), 'Duplicate exact parent identity')
    indexes = {}
    for role, fields in KEY_FIELDS.items():
        seen = set()
        for row in tables[role]:
            parent = parent_key(row)
            require(parent in parents, 'Unresolved exported child parent')
            values = tuple(row.get(name, '') for name in fields)
            require(all(values), 'Missing native key in ' + role)
            key = (parent,) + values
            label = 'segment' if role in {'global_segments', 'context_segments', 'discriminator'} else role
            require(key not in seen, 'Duplicate exact ' + label + ' identity')
            seen.add(key)
        indexes[role] = seen
    for role in ['context_segments', 'context_validators', 'context_categories', 'context_usages']:
        for row in tables[role]:
            require((parent_key(row), row[CONTEXT + '.ContextCode']) in indexes['contexts'],
                    'Unresolved exported segment context' if role == 'context_segments' else 'Unresolved exported context in ' + role)
    for row in tables['global_validators']:
        require(row['ContextCode'] == 'Global Data Elements', 'Invalid global validator context')
    for role, field in [('context_usages', 'FlexfieldUsageCode'),
                        ('pages', 'ORA_FND_APP_DESCRIPTIVE_FLEXFIELD_USAGE.FlexfieldUsageCode')]:
        for row in tables[role]:
            require((parent_key(row), row[field]) in indexes['usages'], 'Unresolved exported usage in ' + role)
    for row in tables['page_task_flows']:
        parent = parent_key(row)
        page = (parent, row[KEY_FIELDS['page_task_flows'][0]], row[KEY_FIELDS['page_task_flows'][1]],
                row[KEY_FIELDS['page_task_flows'][2]])
        require(page in indexes['pages'], 'Unresolved exported page task-flow page')
        require((parent, row['ContextCode'], row['ContextCategoryCode']) in indexes['context_categories'],
                'Unresolved exported page task-flow context category')


def read_export(data, environment):
    inventory, tables = {}, {}
    try:
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            files, expanded = {}, 0
            require(len(archive.infolist()) <= 128, 'Too many archive members')
            for item in archive.infolist():
                path = PurePosixPath(item.filename)
                require(not path.is_absolute() and '..' not in path.parts and '\\' not in item.filename
                        and not any(':' in p for p in path.parts), 'Unsafe archive path')
                require(not item.flag_bits & 1, 'Encrypted members are unsupported')
                require(not stat.S_ISLNK(item.external_attr >> 16), 'Symlink members are unsupported')
                if item.is_dir():
                    continue
                expanded += item.file_size
                require(expanded <= MAX_EXPANDED_BYTES, 'Expanded archive exceeds inspection limit')
                require(path.name not in files, 'Duplicate native member basename')
                files[path.name] = item
            expected = {m + '.csv' for m in MEMBERS} | {'ASM_SETUP_CSV_METADATA.xml'}
            require(set(files) == expected, 'Missing or unexpected native task member')
            raw = archive.read(files['ASM_SETUP_CSV_METADATA.xml'])
            require(b'<!DOCTYPE' not in raw.upper() and b'<!ENTITY' not in raw.upper(),
                    'XML declarations are unsupported')
            metadata = ET.fromstring(raw)
            require(xml_values(metadata, 'ObjectShortName') == [TASK], 'Wrong or ambiguous task ownership')
            require(xml_values(metadata, 'ObjectType') == ['TASK'], 'Export is not task-scoped')
            require(xml_values(metadata, 'ProcessEnv') == [environment], 'Export environment mismatch')
            require(xml_values(metadata, 'ProcessStatus') == ['COMPLETED'], 'Export metadata is not completed')
            release = xml_values(metadata, 'ProcessRelease')
            require(len(release) == 1 and bool(release[0]), 'Missing or ambiguous export release')
            for member, role in MEMBERS.items():
                filename = member + '.csv'
                reader = csv.reader(io.StringIO(archive.read(files[filename]).decode('utf-8-sig')), strict=True)
                headers = next(reader, [])
                require(bool(headers) and all(headers) and len(headers) == len(set(headers)),
                        'Invalid native headers: ' + filename)
                prefix = '' if role == 'parent' else ROOT + '.'
                require({prefix + 'ApplicationId', prefix + 'DescriptiveFlexfieldCode'} <= set(headers),
                        'Missing native parent headers: ' + filename)
                values = []
                for cells in reader:
                    if not cells:
                        continue
                    require(len(cells) == len(headers), 'Native row width mismatch: ' + filename)
                    row = dict(zip(headers, cells))
                    parent_key(row, role == 'parent')
                    values.append(row)
                tables[role] = values
                inventory[role] = {'member': filename, 'headers': headers, 'row_count': len(values)}
    except (zipfile.BadZipFile, ET.ParseError, UnicodeError, csv.Error, RuntimeError, NotImplementedError) as error:
        raise InspectionError('Unreadable or malformed native export') from error

    return inventory, tables, release[0]


def inspect_bytes(data, *, environment, flexfield_code, expected_sha256,
                  template_data, expected_template_sha256):
    require(flexfield_code in REGISTRATIONS, 'Unsupported Project Foundation flexfield')
    require(isinstance(environment, str) and environment.strip() == environment and bool(environment),
            'An exact nonblank environment is required')
    require(isinstance(expected_sha256, str) and re.fullmatch(r'[0-9a-f]{64}', expected_sha256),
            'Expected SHA256 must contain 64 lowercase hexadecimal digits')
    actual_hash = hashlib.sha256(data).hexdigest()
    require(actual_hash == expected_sha256, 'Immutable export hash mismatch')
    require(isinstance(expected_template_sha256, str) and
            re.fullmatch(r'[0-9a-f]{64}', expected_template_sha256), 'Invalid template SHA256')
    require(hashlib.sha256(template_data).hexdigest() == expected_template_sha256,
            'Immutable template hash mismatch')
    inventory, tables, release = read_export(data, environment)
    template_inventory, template_tables, template_release = read_export(template_data, environment)
    require(release == template_release, 'Template/export release mismatch')
    require(not any(template_tables.values()), 'Expected a blank native template')
    for role in MEMBERS.values():
        require(inventory[role]['headers'] == template_inventory[role]['headers'],
                'Native export headers differ from template: ' + role)
    validate_links(tables)

    selected = ('10037', flexfield_code)
    rows = {role: [r for r in rs if parent_key(r, role == 'parent') == selected]
            for role, rs in tables.items()}
    assignments = []
    for role in ('global_segments', 'context_segments', 'discriminator'):
        for row in rows[role]:
            context = row.get(CONTEXT + '.ContextCode') if role == 'context_segments' else row.get('ContextCode')
            code = row.get('SegmentCode')
            assignments.append({'branch': role, 'context_code': context, 'segment_code': code,
                                'column_name': row.get('ColumnName', ''), 'enabled_flag': row.get('EnabledFlag'),
                                'value_set_code': row.get('ValueSetCode', '')})
    return {'schema_version': '1.0', 'task_code': TASK, 'environment': environment,
            'application_id': '10037', 'flexfield_code': flexfield_code,
            'process_release': release, 'package_sha256': actual_hash,
            'template_sha256': expected_template_sha256,
            'status': 'exported' if rows['parent'] else 'not_exported',
            'inventory': inventory,
            'selected_rows': {k: [{n: v for n, v in row.items() if n not in AUDIT} for row in rs]
                              for k, rs in rows.items()},
            'segment_assignments': assignments,
            'registration_complete': False, 'available_columns_verified': False,
            'deployment_scope_verified': False, 'configuration_submitted': False,
            'limitations': ['Exported state only; missing records are not proof of absence',
                            'Registration, protection and eligible unused columns require independent evidence',
                            'No native mutation or deployment semantics are certified']}



@contextmanager
def _parent_handle(path, *, create=False):
    """Hold every ancestor without following links through final persistence."""
    require(path.is_absolute() and '..' not in path.parts,
            'Artifact path must be absolute and contain no traversal')
    require(hasattr(os, 'O_NOFOLLOW') and hasattr(os, 'O_DIRECTORY')
            and os.open in os.supports_dir_fd and os.mkdir in os.supports_dir_fd,
            'Secure artifact I/O is unavailable on this platform')
    descriptor = os.open(path.anchor, os.O_RDONLY | os.O_DIRECTORY)
    try:
        for part in path.parent.parts[1:]:
            if create:
                try:
                    os.mkdir(part, mode=0o700, dir_fd=descriptor)
                except FileExistsError:
                    pass
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW,
                            dir_fd=descriptor)
            os.close(descriptor)
            descriptor = child
        yield descriptor
    finally:
        os.close(descriptor)


def read_private_file(path, limit):
    """Bounded regular single-link read anchored to non-following ancestors."""
    with _parent_handle(path) as parent:
        descriptor = os.open(path.name, os.O_RDONLY | os.O_NOFOLLOW
                             | getattr(os, 'O_NONBLOCK', 0),
                             dir_fd=parent)
        with os.fdopen(descriptor, 'rb') as stream:
            info = os.fstat(stream.fileno())
            require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1
                    and info.st_size <= limit, 'Invalid or oversized artifact')
            data = stream.read(limit + 1)
            require(len(data) <= limit, 'Artifact exceeds inspection limit')
            return data


def write_private_json(path, result):
    """Create an exclusive private result without an ancestor-swap window."""
    data = (json.dumps(result, indent=2) + '\n').encode('utf-8')
    with _parent_handle(path, create=True) as parent:
        descriptor = os.open(path.name, os.O_CREAT | os.O_EXCL | os.O_WRONLY
                             | os.O_NOFOLLOW, 0o600, dir_fd=parent)
        with os.fdopen(descriptor, 'wb') as stream:
            info = os.fstat(stream.fileno())
            require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
                    'Output must be a regular single-link file')
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())

def validate_workspace_paths(source, output, project_id, root):
    require(bool(re.fullmatch(r'[a-z0-9]+(?:[-_][a-z0-9]+)*', project_id)), 'Invalid project identity')
    project = root.resolve() / 'project' / project_id
    state_path = project / 'state/project-state.json'
    source = source.absolute()
    paths = [(project, 'Project'), (state_path, 'Project state'), (source, 'Source')]
    if output is not None:
        output = output.absolute()
        paths.append((output, 'Output'))
    try:
        for path, label in paths:
            require(path.resolve() == path,
                    f'{label} paths must not contain symlinks or traversal')
    except (OSError, RuntimeError) as error:
        raise InspectionError('Cannot resolve project artifact paths') from error
    require(source.is_relative_to(project / 'exports'),
            'Source export must belong to the selected project exports directory')
    if output is not None:
        require(output.is_relative_to(project / 'artifacts') and output.suffix == '.json',
                'Output must be a JSON artifact in the selected project')
    require(state_path.is_file(), 'An initialized project is required')
    try:
        state = json.loads(read_private_file(state_path, 1024 * 1024).decode('utf-8'))
    except (ValueError, OSError) as error:
        raise InspectionError('Unreadable project identity') from error
    require(isinstance(state, dict) and state.get('project_id') == project_id,
            'Project state identity mismatch')


def repository_root():
    for candidate in Path(__file__).resolve().parents:
        if (candidate / 'project/_template').is_dir() and (candidate / 'pillars').is_dir():
            return candidate
    raise InspectionError('Cannot resolve the owning repository')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--zip', type=Path, required=True)
    parser.add_argument('--template-zip', type=Path, required=True)
    parser.add_argument('--expected-template-sha256', required=True)
    parser.add_argument('--project-id', required=True)
    parser.add_argument('--environment', required=True)
    parser.add_argument('--flexfield-code', choices=sorted(REGISTRATIONS), required=True)
    parser.add_argument('--expected-sha256', required=True)
    parser.add_argument('--output', type=Path,
                        help='Optional new private project artifact. By default return inspection data on stdout.')
    args = parser.parse_args()
    try:
        validate_workspace_paths(args.zip, args.output, args.project_id, repository_root())
        validate_workspace_paths(args.template_zip, args.output, args.project_id, repository_root())
        require(not args.template_zip.is_symlink() and args.template_zip.is_file(),
                'Template must be a regular immutable export file')
        require(not args.zip.is_symlink() and args.zip.is_file(), 'Source must be a regular immutable export file')
        if args.output is not None:
            require(args.output.resolve() != args.zip.resolve() and not args.output.exists()
                    and not args.output.is_symlink(), 'Output must be a new file distinct from the export')
        result = inspect_bytes(read_private_file(args.zip.absolute(), MAX_EXPANDED_BYTES), environment=args.environment,
                               flexfield_code=args.flexfield_code, expected_sha256=args.expected_sha256,
                               template_data=read_private_file(args.template_zip.absolute(), MAX_EXPANDED_BYTES),
                               expected_template_sha256=args.expected_template_sha256)
        if args.output is not None:
            write_private_json(args.output.absolute(), result)
            result = {'status': result['status'], 'output': str(args.output),
                      'configuration_submitted': False}
        print(json.dumps(result))
        return 0
    except (InspectionError, OSError) as error:
        print(json.dumps({'status': 'error', 'failure_class': 'catalog_or_metadata_mismatch'
                          if isinstance(error, InspectionError) else 'artifact_persistence',
                          'message': str(error)}), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
