#!/usr/bin/env python3
"""Task-local native Revenue Categories preparation and evidence evaluation.

Local artifacts only. No network, framework imports, approval, or submission.
Evidence descriptors identify captured facts, never caller-supplied verdicts.
"""
from __future__ import annotations

import argparse
import csv
from datetime import date, datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import re
import stat
import sys
import unicodedata
from urllib.parse import urljoin, urlsplit
import xml.etree.ElementTree as ET
import zipfile

TASK = Path(__file__).resolve().parents[1]
ROOT = next(p for p in TASK.parents if (p / 'schemas/skill-manifest.schema.json').is_file())
CODE = 'PJF_MANAGE_REVENUE_CATEGORIES'
NAME = 'Manage Revenue Categories'
LOOKUP = 'PJF_REVENUE_CATEGORY'
PARENT_PATH = '/fscmRestApi/resources/11.13.18.05/standardLookups/' + LOOKUP
PARENT = 'FND_APP_STANDARD_LOOKUP.csv'
CHILD = 'ORA_FND_APP_STANDARD_LOOKUP_CODE.csv'
ASM = 'ASM_SETUP_CSV_METADATA.xml'
FIELDS = ('Meaning', 'Description', 'EnabledFlag', 'StartDateActive', 'EndDateActive', 'DisplaySequence', 'Tag')
# Only nullable customer-code columns in the native LookupWS CSV/XML contract.
CLEAR_FIELDS = frozenset({'Description', 'Tag', 'StartDateActive', 'EndDateActive', 'DisplaySequence'})
AUDIT = ('CreatedBy', 'CreationDate', 'LastUpdatedBy', 'LastUpdateDate', 'LastUpdateLogin')
CONTROLS = ('LookupType', 'Meaning', 'Description', 'CustomizationLevel', 'ModuleId', 'RestAccessSecured')
RESOURCES = ('ora_input_validation.md', 'ora_defaulting_rules.md', 'ora_reference_lookups.md',
             'ora_dependency_readiness.md', 'ora_design_enforcement.md', 'ora_error_handling.md')
STEPS = ('INPUT', 'DEFAULTS', 'PARENT', 'STATE', 'PACKAGE', 'DEPENDENCIES', 'DESIGN', 'PREVIEW')
SOURCES = dict(zip(STEPS, (RESOURCES[0], RESOURCES[1], *([RESOURCES[2]] * 3),
                           RESOURCES[3], RESOURCES[4], RESOURCES[5])))
MAX_FILE = 32 * 1024 * 1024


class Invalid(Exception):
    def __init__(self, message, category='input_validation'):
        super().__init__(message)
        self.category = category


def require(condition, message, category='input_validation'):
    if not condition:
        raise Invalid(message, category)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def loads(data):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, 'Duplicate JSON property; ambiguous evidence.')
            result[key] = value
        return result
    return json.loads(data, object_pairs_hook=unique,
                      parse_constant=lambda _: (_ for _ in ()).throw(Invalid('Non-finite JSON number.')))


def relative_file(root, value, *, exists=True):
    require(isinstance(value, str) and value and '\\' not in value, 'Artifact path must be project-relative POSIX text.')
    rel = Path(value)
    require(not rel.is_absolute() and not set(rel.parts) & {'..', '.', '_template'}, 'Unsafe artifact path.')
    current = root
    for part in rel.parts:
        current = current / part
        require(not current.is_symlink(), 'Symlink artifact path is not permitted.')
        if current.exists():
            require(not getattr(current.lstat(), 'st_file_attributes', 0) &
                    getattr(stat, 'FILE_ATTRIBUTE_REPARSE_POINT', 0), 'Reparse-point artifact path is not permitted.')
    require(current.resolve().is_relative_to(root), 'Artifact escapes selected project.')
    if exists:
        require(current.is_file() and current.stat().st_size <= MAX_FILE, 'Missing, nonregular or oversized evidence artifact.')
    return current


def read_bytes(path):
    fd = os.open(path, os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0) | getattr(os, 'O_BINARY', 0))
    with os.fdopen(fd, 'rb') as stream:
        require(stat.S_ISREG(os.fstat(stream.fileno()).st_mode), 'Nonregular evidence artifact.')
        data = stream.read(MAX_FILE + 1)
    require(len(data) <= MAX_FILE, 'Oversized evidence artifact.')
    return data


def require_secure_file_io():
    require(os.open in os.supports_dir_fd and os.mkdir in os.supports_dir_fd
            and hasattr(os, 'O_NOFOLLOW') and hasattr(os, 'O_DIRECTORY'),
            'Runtime lacks secure directory-relative file operations; no project evidence read or output write is permitted.',
            'transport_or_environment')


def open_project_directory(root):
    """Open the project root through non-following handles for every ancestor."""
    require_secure_file_io()
    root = Path(root).absolute()
    require('..' not in root.parts, 'Project traversal is not permitted.')
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    descriptor = os.open(root.anchor, flags)
    try:
        for part in root.parts[1:]:
            child = os.open(part, flags, dir_fd=descriptor)
            os.close(descriptor)
            descriptor = child
        return descriptor
    except BaseException:
        os.close(descriptor)
        raise


def write_new(root, relative, data):
    """Create beneath an opened project dir using no-follow directory descriptors."""
    require_secure_file_io()
    path = relative_file(root, relative, exists=False)
    parts = path.relative_to(root).parts
    flags = os.O_RDONLY | getattr(os, 'O_DIRECTORY', 0) | getattr(os, 'O_NOFOLLOW', 0)
    fd = open_project_directory(root)
    try:
        for part in parts[:-1]:
            try:
                os.mkdir(part, mode=0o700, dir_fd=fd)
            except FileExistsError:
                pass
            nxt = os.open(part, flags, dir_fd=fd)
            os.close(fd)
            fd = nxt
        output = os.open(parts[-1], os.O_WRONLY | os.O_CREAT | os.O_EXCL |
                         getattr(os, 'O_NOFOLLOW', 0), 0o600, dir_fd=fd)
        with os.fdopen(output, 'wb') as stream:
            info = os.fstat(stream.fileno())
            require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
                    'Output must be a regular single-link evidence artifact.')
            # Recheck the logical destination as well as its anchored directory.
            relative_file(root, relative, exists=False)
            stream.write(data)
            relative_file(root, relative)
    finally:
        os.close(fd)


def timestamp(value):
    require(isinstance(value, str), 'Missing evidence observation timestamp.')
    try:
        parsed = datetime.fromisoformat(value.replace('Z', '+00:00'))
    except ValueError as exc:
        raise Invalid('Invalid evidence timestamp.') from exc
    require(parsed.tzinfo is not None, 'Evidence timestamps require timezone.')
    return parsed


def https_url(value):
    # Parse before comparing authorities; HTTPS's omitted port is exactly 443.
    require(isinstance(value, str) and value and not any(
        c.isspace() or ord(c) < 32 or ord(c) == 127 or c == "\\" for c in value),
        'Invalid HTTPS URL.')
    try:
        u = urlsplit(value)
        port = u.port
        require(u.scheme == 'https' and u.hostname and u.username is None
                and u.password is None and not u.netloc.endswith(':')
                and (port is None or 1 <= port <= 65535), 'Invalid HTTPS URL.')
    except ValueError as exc:
        raise Invalid('Invalid HTTPS URL.') from exc
    host = u.hostname.lower()
    host = '[' + host + ']' if ':' in host else host
    authority = 'https://' + host
    if port not in (None, 443):
        authority += ':' + str(port)
    return u, authority


def origin(value):
    u, authority = https_url(value)
    require(u.path in ('', '/') and not u.query and not u.fragment,
            'Invalid selected HTTPS origin.')
    return authority


def process_identity(value):
    # Owner JSON/CLI captures can represent a numeric identifier as text.
    # Compare its exact decimal identity without rewriting captured artifacts.
    text = str(value) if type(value) is int else value
    require(isinstance(text, str) and re.fullmatch(r'[1-9][0-9]*', text),
            'Missing or invalid original export process identity.')
    return text


def customer_provenance(value):
    """Use the same interpretable-username boundary for live and fallback markers."""
    return (isinstance(value, str)
            and value != 'SEED_DATA_FROM_APPLICATION'
            and re.fullmatch(r'[A-Za-z][A-Za-z0-9._@-]*', value) is not None
            and re.fullmatch(r'[0-9a-fA-F]{16,}', value) is None
            and re.search(r'MIGRATION|MARKER|UNKNOWN', value, re.I) is None)


def iso_date(value):
    require(isinstance(value, str) and re.fullmatch(r'\d{4}-\d{2}-\d{2}', value), 'Dates require exact ISO YYYY-MM-DD.')
    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise Invalid('Invalid calendar date.') from exc


def business(row, native=False):
    result = {}
    for field in FIELDS:
        require(field in row, 'Incomplete business-field snapshot.', 'catalog_or_metadata_mismatch')
        v = row[field]
        if v == '' or v is None:
            result[field] = None
        elif field.endswith('DateActive'):
            if native:
                require(isinstance(v, str) and re.fullmatch(r'\d{4}/\d{2}/\d{2}', v), 'Unsupported native date encoding.')
                v = v.replace('/', '-')
            result[field] = iso_date(v).isoformat()
        elif field == 'DisplaySequence':
            # Saved REST long values may be JSON integers or decimal strings.
            # This decoder is separate from strict customer input validation.
            if native or isinstance(v, str):
                require(isinstance(v, str) and re.fullmatch(r'-?(0|[1-9][0-9]{0,17})', v),
                        'Invalid native integral sequence.' if native else 'Invalid saved integral sequence.')
                v = int(v)
            require(type(v) is int and abs(v) < 10**18, 'Invalid saved integral sequence.')
            result[field] = v
        else:
            require(isinstance(v, str), 'Unexpected business-field type.')
            if field == 'EnabledFlag':
                require(v in ('Y', 'N'), 'Unexpected saved enabled flag.')
            result[field] = v
    require(result['Meaning'] is not None, 'Missing saved Meaning.')
    return result


def value_hash(value):
    return digest(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode())


def native_value(field, value):
    if value is None:
        return ''
    if field.endswith('DateActive'):
        return iso_date(value).strftime('%Y/%m/%d')
    return str(value)


def csv_rows(data, expected):
    reader = csv.reader(io.StringIO(data.decode('utf-8-sig'), newline=''), strict=True)
    rows = list(reader)
    require(rows and rows[0] == expected, 'Native CSV header/order mismatch.', 'catalog_or_metadata_mismatch')
    require(all(len(row) == len(expected) for row in rows[1:]), 'Malformed native CSV row.')
    return [dict(zip(expected, row)) for row in rows[1:]]


class Evaluator:
    def __init__(self, args):
        require_secure_file_io()
        self.args = args
        self.project = Path(args.project_root).absolute()
        require(not self.project.is_symlink() and self.project.is_dir(), 'Invalid project root.')
        require(self.project == self.project.resolve(), 'Project root contains a symlink or traversal.')
        self.project = self.project.resolve()
        require(self.project.is_relative_to((ROOT / 'project').resolve()) and
                self.project.name != '_template' and self.project != ROOT / 'project', 'Select a real project workspace.')
        self.input_hashes = {}
        self.nodes = []
        self.changes = []
        self.expected = []
        self.audit_differences = 0
        self.dispositions = []
        self.archive_data = None
        self.report = {'schema_version': '1.0', 'task_code': CODE, 'task_name': NAME,
                       'checks': self.nodes, 'limitations': [
                           'Checks supplied local owner captures; does not authenticate their origin, certify privileges or replace owner preflight verification.',
                           'No network, approval, upload, import or saved-state verification is performed.']}
        self.source_hashes = {str(p.relative_to(TASK)): digest(read_bytes(p))
                              for p in [TASK / 'SKILL.md', Path(__file__), TASK / 'references/native-fsm-contract.md',
                                        TASK / 'references/task-hook-evaluation.md',
                                        *sorted((TASK / 'ora-resource').glob('*'))] if p.is_file()}
        self.registry = loads(read_bytes(TASK / 'ora-resource/ora_rule_registry.json'))
        tasks = self.registry['tasks']
        require(len(tasks) == 1 and tasks[0]['task_code'] == CODE and tasks[0]['readiness']['status'] == 'ready', 'Task registry is not ready.', 'catalog_or_metadata_mismatch')
        self.graph = {n['id']: n for n in tasks[0]['nodes']}
        require(len(self.graph) == 11 and all('REVCAT.' + n in self.graph for n in (*STEPS, 'VALIDATED', 'NO_CHANGE', 'ISSUES')), 'Evaluator/registry node mismatch.', 'catalog_or_metadata_mismatch')
        contract = (TASK / 'references/native-fsm-contract.md').read_text()
        headers = re.findall(r'```csv\n(.*?)\n```', contract, re.S)
        require(len(headers) == 2, 'Native contract headers are ambiguous.', 'catalog_or_metadata_mismatch')
        self.headers = [next(csv.reader([h.strip()])) for h in headers]

    def project_bytes(self, path):
        selected = relative_file(self.project, path)
        require_secure_file_io()
        flags = os.O_RDONLY | getattr(os, 'O_DIRECTORY', 0) | getattr(os, 'O_NOFOLLOW', 0)
        fd = open_project_directory(self.project)
        try:
            parts = selected.relative_to(self.project).parts
            for part in parts[:-1]:
                nxt = os.open(part, flags, dir_fd=fd)
                os.close(fd)
                fd = nxt
            file_fd = os.open(parts[-1], os.O_RDONLY | getattr(os, 'O_NOFOLLOW', 0), dir_fd=fd)
            with os.fdopen(file_fd, 'rb') as stream:
                info = os.fstat(stream.fileno())
                require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1,
                        'Evidence must be a regular single-link artifact.')
                data = stream.read(MAX_FILE + 1)
            require(len(data) <= MAX_FILE, 'Oversized evidence artifact.')
            return data
        finally:
            os.close(fd)

    def local(self, path):
        data = self.project_bytes(path)
        self.input_hashes[path] = digest(data)
        return data

    def ref(self, descriptor):
        require(isinstance(descriptor, dict) and set(descriptor) == {'path', 'sha256'}, 'Evidence reference requires path and SHA-256 only.')
        data = self.local(descriptor['path'])
        require(digest(data) == descriptor['sha256'], 'Evidence digest mismatch.', 'catalog_or_metadata_mismatch')
        return data

    def execute(self, step, function):
        node_id = 'REVCAT.' + step
        node = self.graph[node_id]
        require(node['source']['file'] == SOURCES[step], 'Registry source/evaluator mismatch.', 'catalog_or_metadata_mismatch')
        done = {n['node_id'] for n in self.nodes if n['result'] == 'passed'}
        require(set(node['prerequisites']) <= done, 'Unsatisfied evaluator prerequisites.', 'catalog_or_metadata_mismatch')
        try:
            observations, outcome = function()
            require(outcome in node['transitions'], 'Undeclared evaluator outcome.', 'catalog_or_metadata_mismatch')
            self.nodes.append({'node_id': node_id, 'source': SOURCES[step], 'result': 'passed',
                               'outcome': outcome, 'observations': observations,
                               'evidence': dict(self.input_hashes)})
        except Invalid as exc:
            self.nodes.append({'node_id': node_id, 'source': SOURCES[step], 'result': 'blocked',
                               'outcome': 'issues', 'failure_class': exc.category, 'message': str(exc),
                               'evidence': dict(self.input_hashes)})
            raise

    def input(self):
        self.request = loads(self.local(self.args.request))
        self.evidence = loads(self.local(self.args.evidence))
        r = self.request
        allowed = {'run_id', 'operation', 'intended_operation', 'intended_use_date', 'records', 'approved_spaced_codes'}
        require(isinstance(r, dict) and set(r) <= allowed, 'Unknown business request field.')
        require(isinstance(r.get('run_id'), str) and re.fullmatch(r'[A-Za-z0-9_-]{1,80}', r['run_id']), 'Missing or unsafe run identifier.')
        op = r.get('operation')
        require(op in ('create', 'update', 'validate'), 'Unsupported operation.')
        self.operation = r.get('intended_operation') if op == 'validate' else op
        require(self.operation in ('create', 'update'), 'Validate requires intended_operation.')
        require(op == 'validate' or 'intended_operation' not in r, 'Unexpected intended_operation.')
        iso_date(r.get('intended_use_date'))
        self.records = r.get('records')
        require(isinstance(self.records, list) and bool(self.records), 'Empty business batch.')
        errors, codes = [], []
        for i, row in enumerate(self.records):
            prefix = f'records[{i}]'
            if not isinstance(row, dict):
                errors.append(prefix + ': expected object'); continue
            code = row.get('LookupCode')
            if not isinstance(code, str) or not code.strip() or len(code) > 30 or any(unicodedata.category(c) == 'Cc' for c in code):
                errors.append(prefix + ': invalid LookupCode')
            else:
                codes.append(code)
            if not set(row) <= {'LookupCode', 'clear_fields', *FIELDS}:
                errors.append(prefix + ': unsupported field')
            clears = row.get('clear_fields', [])
            if (not isinstance(clears, list) or any(not isinstance(k, str) for k in clears)
                    or len(clears) != len(set(clears)) or any(k not in CLEAR_FIELDS for k in clears)):
                errors.append(prefix + ': clear_fields requires unique supported optional field names')
                clears = []
            if clears and self.operation != 'update':
                errors.append(prefix + ': clear_fields is supported only for explicit updates')
            if any(k in row and row[k] is not None for k in clears):
                errors.append(prefix + ': clear_fields conflicts with a supplied value; omit it or use null')
            if self.operation == 'create' and 'Meaning' not in row:
                errors.append(prefix + ': new Meaning required')
            if self.operation == 'update' and not (set(row) & set(FIELDS) or clears):
                errors.append(prefix + ': update needs a non-key field')
            for field, value in row.items():
                if field == 'LookupCode' or field not in FIELDS: continue
                if value is None and field in clears:
                    continue
                if value is None or isinstance(value, str) and not value.strip():
                    errors.append(prefix + ': ambiguous null/blank ' + field + '; use clear_fields for an intended optional-field clear')
                    continue
                if field == 'DisplaySequence':
                    if type(value) is not int or abs(value) >= 10**18:
                        errors.append(prefix + ': DisplaySequence requires an 18-digit whole number')
                elif field.endswith('DateActive'):
                    try: iso_date(value)
                    except Invalid: errors.append(prefix + ': invalid ' + field)
                elif field == 'EnabledFlag':
                    if not isinstance(value, str) or value not in ('Y', 'N'):
                        errors.append(prefix + ': EnabledFlag requires Y/N')
                elif not isinstance(value, str) or len(value) > {'Meaning': 80, 'Description': 240, 'Tag': 150}[field]:
                    errors.append(prefix + ': invalid ' + field)
        if len(codes) != len(set(codes)): errors.append('Duplicate requested code identity')
        acknowledgments = r.get('approved_spaced_codes', [])
        if not isinstance(acknowledgments, list) or any(not isinstance(v, str) for v in acknowledgments):
            errors.append('Invalid spaced-code acknowledgments')
        elif len(acknowledgments) != len(set(acknowledgments)) or any(v not in codes or ' ' not in v for v in acknowledgments):
            errors.append('Unrelated or duplicate spaced-code acknowledgments')
        require(not errors, '; '.join(errors))
        require(isinstance(self.evidence, dict) and self.evidence.get('schema_version') == '1.0', 'Unsupported evidence contract.')
        require(not set(self.evidence) - {'schema_version', 'run_id', 'target', 'parent', 'code_pages', 'baseline', 'template', 'schema_source', 'hook_plan', 'preflight'}, 'Unknown evidence field; verdict flags are not inputs.')
        require(self.evidence.get('run_id') == r['run_id'], 'Request/evidence run mismatch.')
        self.target = self.evidence.get('target', {})
        self.report['target'] = self.target
        self.report['run_id'] = r['run_id']
        require(set(self.target) == {'origin', 'environment', 'profile', 'release'}, 'Selected target facts are incomplete.')
        self.origin = origin(self.target['origin'])
        require(all(isinstance(v, str) and v.strip() for v in self.target.values()), 'Missing selected target/profile facts.')
        return {'rows_checked': len(self.records), 'operation': op, 'field_presence_retained': True}, 'valid'

    def defaults(self):
        self.proposed = []
        for row in self.records:
            proposed = {k: v for k, v in row.items() if k != 'clear_fields'}
            # Only the explicit directive may create a null delta. Absence stays absence.
            proposed.update({k: None for k in row.get('clear_fields', [])})
            if self.operation == 'create' and 'EnabledFlag' not in row:
                proposed['EnabledFlag'] = 'Y'
                self.changes.append({'path': 'records/' + str(len(self.proposed)) + '/EnabledFlag',
                                     'before': None, 'after': 'Y', 'reason': 'Omitted create-only default'})
            self.proposed.append(proposed)
        return {'create_defaults': len(self.changes), 'supplied_values_overwritten': 0}, 'applied'

    def capture(self, descriptor, path, query):
        require(isinstance(descriptor, dict) and set(descriptor) == {'response', 'origin', 'profile', 'observed_at', 'path', 'query', 'method', 'exit_code'}, 'Incomplete owner read capture.')
        require(origin(descriptor['origin']) == self.origin and descriptor['profile'] == self.target['profile']
                and descriptor['path'] == path and descriptor['query'] == query
                and descriptor['method'] == 'GET' and type(descriptor['exit_code']) is int
                and descriptor['exit_code'] == 0, 'Read capture target/profile/path/query or owner outcome mismatch.')
        age = (datetime.now(timezone.utc) - timestamp(descriptor['observed_at'])).total_seconds()
        require(-60 <= age <= self.args.max_read_age_seconds, 'Lookup evidence is stale or from the future.', 'catalog_or_metadata_mismatch')
        result = loads(self.ref(descriptor['response']))
        require(isinstance(result, dict), 'Malformed lookup response.')
        def links(value):
            if isinstance(value, dict):
                for key, item in value.items():
                    if key == 'links' and isinstance(item, list):
                        for link in item:
                            require(isinstance(link, dict) and isinstance(link.get('href'), str), 'Malformed returned link.')
                            href = link['href']
                            require(href and not any(c.isspace() or ord(c) < 32 or ord(c) == 127
                                    or c == "\\" for c in href), 'Malformed returned link.')
                            _, authority = https_url(urljoin(self.origin + path, href))
                            require(authority == self.origin, 'Cross-origin lookup link.')
                    else: links(item)
            elif isinstance(value, list):
                for item in value: links(item)
        links(result)
        return result

    def parent(self):
        self.live_parent = self.capture(self.evidence.get('parent'), PARENT_PATH, {})
        require(set(CONTROLS) <= self.live_parent.keys(), 'Incomplete parent controls.')
        require(self.live_parent['LookupType'] == LOOKUP and self.live_parent['CustomizationLevel'] == 'E'
                and self.live_parent['RestAccessSecured'] == 'AUTH', 'Wrong or non-extensible parent.', 'catalog_or_metadata_mismatch')
        return {'exact_parent': True, 'controls_checked': len(CONTROLS)}, 'resolved'

    def collection(self):
        pages = self.evidence.get('code_pages')
        require(isinstance(pages, list) and pages, 'Complete paginated lookup evidence required.')
        live = {}; offset = 0
        for i, capture in enumerate(pages):
            page = self.capture(capture, PARENT_PATH + '/child/lookupCodes', {'limit': 100, 'offset': offset})
            require(isinstance(page.get('items'), list) and type(page.get('hasMore')) is bool, 'Malformed or incomplete lookup page.')
            items = page['items']
            require(len(items) <= 100 and (items or not page['hasMore']), 'Empty/inconsistent continuing lookup page.')
            require('offset' not in page or type(page['offset']) is int and page['offset'] == offset, 'Repeated or mismatched lookup offset.')
            require('count' not in page or type(page['count']) is int and page['count'] == len(items), 'Lookup page count mismatch.')
            require(page['hasMore'] == (i < len(pages) - 1), 'Missing/extra lookup page; terminal hasMore=false required.')
            for row in items:
                require(isinstance(row, dict) and isinstance(row.get('LookupCode'), str)
                        and row['LookupCode'] not in live, 'Duplicate/malformed live identity.')
                business(row)
                live[row['LookupCode']] = row
            offset += len(items)
        return live, len(pages)

    def state(self):
        self.live, page_count = self.collection()
        self.actions = []
        for proposed in self.proposed:
            old = self.live.get(proposed['LookupCode'])
            self.actions.append('no_op' if old and all(business(old)[k] == v for k, v in proposed.items() if k in FIELDS) else self.operation)
        self.needs_native = self.request['operation'] != 'validate' and any(a != 'no_op' for a in self.actions)
        return {'pages_checked': page_count, 'current_rows_checked': len(self.live), 'no_op_rows': self.actions.count('no_op')}, 'resolved'

    def archive(self, descriptor, header_only=False):
        require(descriptor['path'].startswith('exports/'), 'Native sources must remain under active project exports.')
        data = self.ref(descriptor)
        return self.unpack(data, header_only)

    def unpack(self, data, header_only=False):
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            infos = z.infolist()
            require(len(infos) == 3 and {i.filename for i in infos} == {PARENT, CHILD, ASM}, 'Native members missing, duplicate or unsupported.')
            require(sum(i.file_size for i in infos) <= MAX_FILE and all(not i.flag_bits & 1 and not stat.S_ISLNK(i.external_attr >> 16) for i in infos), 'Unsafe or oversized native archive.')
            contents = {i.filename: z.read(i) for i in infos}
        rows = csv_rows(contents[PARENT], self.headers[0]); children = csv_rows(contents[CHILD], self.headers[1])
        require((not rows and not children) if header_only else
                (len(rows) == 1 and rows[0]['LookupType'] == LOOKUP), 'Native parent identity/cardinality mismatch.')
        require(b'<!DOCTYPE' not in contents[ASM].upper() and b'<!ENTITY' not in contents[ASM].upper(), 'Unsafe XML declaration.')
        xml = ET.fromstring(contents[ASM])
        require(all('}' not in e.tag for e in xml.iter()), 'Unreviewed native XML namespace.', 'catalog_or_metadata_mismatch')
        metadata = list(xml.iter('MigrationProcessCSVMetadataVORow'))
        require(len(metadata) == 1, 'Ambiguous native process metadata.')
        m = metadata[0]
        def field(name):
            values = m.findall(name)
            require(len(values) == 1 and (values[0].text or '').strip(), 'Missing/ambiguous native process field: ' + name)
            return values[0].text
        for key, expected in [('ObjectShortName', CODE), ('ObjectType', 'TASK'), ('CreatedByFlow', 'TASK_CSV_SERVICE'), ('ProcessType', 'EXPORT'), ('ProcessStatus', 'COMPLETED')]:
            require(field(key) == expected, 'Native process identity/status mismatch.', 'catalog_or_metadata_mismatch')
        require(field('ProcessEnv').casefold() == self.target['environment'].casefold()
                and field('ProcessRelease') == self.target['release'], 'Native target/release mismatch.', 'catalog_or_metadata_mismatch')
        scope_rows = list(xml.iter('MigrationProcessScopeValueCSVMetadataVORow'))
        scopes = {}
        for row in scope_rows:
            key = row.findtext('ScopeValueBoAttributeId')
            require(key and key not in scopes and row.findtext('BusinessObjectShortName') == PARENT[:-4], 'Ambiguous native scope.')
            scopes[key] = row.findtext('ScopeValueBoAttributeValueCode')
        require(scopes == {'mode': 'edit', 'lookupType': LOOKUP}, 'Native scope differs from fixed lookup edit.')
        objects = list(xml.iter('MigrationProcessBusinessObjectCSVMetadataVORow'))
        require(len(objects) == 2, 'Native hierarchy cardinality mismatch.')
        for obj, header, sequence, path in zip(objects, self.headers, ('1', '2'),
                ('/StandardLookupType1VO/StandardLookupType1VORow', '/StandardLookupType1VO/StandardLookupType1VORow/Lookup1VO/Lookup1VORow')):
            expected_name = (PARENT, CHILD)[int(sequence) - 1][:-4]
            attrs = header if sequence == '1' else header[1:]
            require(obj.findtext('BusinessObjectShortName') == expected_name
                    and obj.findtext('XmlAttributeList') == ','.join(attrs)
                    and obj.findtext('NodeSequence') == sequence
                    and obj.findtext('XmlNodePath') == path, 'Native metadata hierarchy/header mismatch.')
            expected_types = (['string','string','string','string','dateTime','string','dateTime','string','string','string','string','string','string','string','string'] if sequence == '1' else
                              ['string','string','string','string','date','date','long','string','dateTime','string','dateTime','string','string'])
            require(obj.findtext('XmlAttributeTypeList') == ','.join(expected_types), 'Native field types changed.', 'catalog_or_metadata_mismatch')
        index = {}
        for row in children:
            require(row[self.headers[1][0]] == LOOKUP and row['LookupCode'] not in index, 'Native child association/identity mismatch.')
            business(row, native=True)
            index[row['LookupCode']] = row
        return {'bytes': contents, 'parent': rows[0] if rows else None, 'rows': index, 'process_name': field('ProcessName')}

    def acquired(self, source, header_only=False):
        require(isinstance(source, dict) and set(source) == {'zip', 'download', 'process_log', 'process_id', 'origin', 'profile', 'log_retrieval'}, 'Incomplete native acquisition evidence.')
        require(origin(source['origin']) == self.origin and source['profile'] == self.target['profile'], 'Source target/profile mismatch.')
        process_id = process_identity(source['process_id'])
        package = self.archive(source['zip'], header_only)
        download = self.ref(source['download']).decode('utf-8')
        task_codes = re.findall(r'TaskCode:\s*(\w+)', download)
        require((not task_codes or set(task_codes) == {CODE})
                and re.search(r'^(?:Started setup task CSV (?:template )?export process:|ProcessId:)[ \t]*' + process_id + r'[ \t]*\r?$', download, re.M)
                and 'Retrieved: ProcessLog' not in download, 'Download receipt lacks exact task/process/FileContent binding.')
        paths = re.findall(r'^Wrote (.*?) \(\d+ bytes\)\s*$', download, re.M)
        expected = relative_file(self.project, source['zip']['path'])
        require(any(Path(x).absolute().resolve() == expected for x in paths), 'Download receipt archive path mismatch.')
        require(not re.search(r'Traceback|Unauthorized|Forbidden|(?:^|\n)\s*(?:ERROR|Error):', download), 'Owner acquisition has an unresolved execution error.')
        statuses = re.findall(r'^StatusCode:\s*(.*?)\s*$', download, re.M)
        require(statuses and statuses[-1].upper() in ('(UNKNOWN)', 'COMPLETED', 'SUCCESS', 'SUCCEEDED', 'COMPLETED_SUCCESSFULLY'), 'Failed or unrecognized owner export status.')
        retrieval = source['log_retrieval']
        require(isinstance(retrieval, dict) and
                {'process_id', 'task_code', 'origin', 'profile', 'output', 'exit_code'} <= set(retrieval)
                and not set(retrieval) - {'process_id', 'task_code', 'origin', 'profile', 'output', 'exit_code', 'receipt'},
                'Process-log retrieval binding missing.')
        require(process_identity(retrieval['process_id']) == process_id and retrieval['task_code'] == CODE
                and origin(retrieval['origin']) == self.origin and retrieval['profile'] == self.target['profile']
                and retrieval['output'] == source['process_log'] and type(retrieval['exit_code']) is int
                and retrieval['exit_code'] in (0, 1), 'Process log belongs to a different/failed owner retrieval.')
        if retrieval['exit_code'] != 0:
            receipt = self.ref(retrieval.get('receipt')).decode('utf-8')
            require(re.search(r'^ProcessId:[ \t]*' + process_id + r'[ \t]*\r?$', receipt, re.M)
                    and re.search(r'^StatusCode:\s*\(unknown\)\s*$', receipt, re.M)
                    and not re.search(r'Traceback|Unauthorized|Forbidden|(?:^|\n)\s*(?:ERROR|Error):', receipt),
                    'Nonzero log retrieval has an unexplained owner failure.')
            log_paths = re.findall(r'^Wrote (.*?) \(\d+ bytes\)\s*$', receipt, re.M)
            require(any(Path(x).absolute().resolve() == relative_file(self.project, source['process_log']['path'])
                        for x in log_paths), 'Process-log receipt output mismatch.')
        log = self.ref(source['process_log']).decode('utf-8').replace('\\r\\n', '\n').replace('\\n', '\n').replace('\\/', '/')
        counts = {}
        for label in ('Processed', 'Succeeded', 'Failed', 'with Warnings'):
            found = re.findall(r'Total Objects ' + label + r':\s*(\d+)', log)
            require(len(found) == 1, 'Missing/ambiguous terminal process counts.')
            counts[label] = int(found[0])
        require(counts['Processed'] > 0 and counts['Succeeded'] == counts['Processed']
                and counts['Failed'] == counts['with Warnings'] == 0, 'Export process failed or has unresolved warnings.', 'process_failed')
        require(not re.search(r'\bStatus:\s*(?:Error|Failed|Cancelled|Completed with)', log, re.I), 'Contradictory failed process-log status.', 'process_failed')
        require('exported successfully' in log and 'Status: Completed successfully' in log
                and package['process_name'] in log, 'Log lacks matching terminal package success.')
        terminal = re.findall(r'Request ID:.*?Status:\s*([^\.\n]+)', log)
        require(terminal and terminal[-1].strip() == 'Completed successfully', 'Process log terminal request is not successful.')
        require(not any(int(n) for n in re.findall(r'(\d+) rows (?:of them failed|completed with warnings)', log)), 'Export has failed/warning rows.', 'process_failed')
        require(re.search(r'environment\s+' + re.escape(self.target['environment']) + r'\s+with\s+' + re.escape(self.target['release']) + r'\s+revision', log, re.I), 'Process-log environment/release mismatch.')
        self.dispositions.append({'source_sha256': source['zip']['sha256'], 'outer_status': statuses[-1],
                                  'disposition': 'accepted_process_evidence', 'failed_objects': 0, 'warning_objects': 0})
        return package

    def package(self):
        if not self.needs_native:
            return {'reason': 'Validate-only or all no-op; no native source or submission required.'}, 'not_applicable'
        self.baseline = self.acquired(self.evidence.get('baseline'))
        for field in CONTROLS:
            require(self.baseline['parent'][field] == (self.live_parent[field] or ''), 'Protected parent control drift.', 'catalog_or_metadata_mismatch')
        require(set(self.baseline['rows']) == set(self.live), 'Baseline/live identity sets differ.', 'catalog_or_metadata_mismatch')
        for code, row in self.baseline['rows'].items():
            require(business(row, True) == business(self.live[code]), 'Baseline/live business-field drift.', 'catalog_or_metadata_mismatch')
            self.audit_differences += sum(row[k] != (self.live[code].get(k) or '') for k in ('CreatedBy', 'LastUpdatedBy'))
        mode = self.evidence.get('schema_source')
        require(mode in ('baseline', 'template'), 'Select schema source explicitly.')
        self.schema = self.baseline
        if mode == 'template':
            self.schema = self.acquired(self.evidence.get('template'), header_only=True)
            require(not self.schema['rows'], 'Explicit template must be header-only.')
        else:
            require('template' not in self.evidence, 'Unused template must not be a required source.')
        return {'native_rows_reconciled': len(self.live), 'audit_field_differences': self.audit_differences,
                'business_field_differences': 0, 'source_dispositions': self.dispositions}, 'resolved'

    def dependencies(self):
        state = loads(self.local('state/project-state.json'))
        control = state.get('runbook_control', {})
        require(control.get('status') == 'active' and control.get('active_runbook_ref')
                and origin(control.get('server_url', '')) == self.origin, 'Active selected Run Book/environment is missing.', 'approval_blocker')
        self.context_path = 'artifacts/shared/runbook/current/task-context.json'
        context = loads(self.local(self.context_path))
        require(context.get('schema_version') == '1.0', 'Unsupported task-context schema.')
        matches = [r for r in context.get('tasks', []) if r.get('task_code') == CODE and r.get('task_name') == NAME]
        require(len(matches) == 1 and type(matches[0].get('sequence')) is int and matches[0]['sequence'] > 0, 'Selected Run Book task is absent or ambiguous.')
        require(matches[0].get('offering') == 'Project Financial Management'
                and matches[0].get('functional_area') == 'Project Foundation', 'Task context hierarchy mismatch.')
        self.sequence = matches[0]['sequence']
        require(matches[0].get('skill_path') == str((TASK / 'SKILL.md').relative_to(ROOT)), 'Task context points to another skill.')
        if self.args.command == 'evaluate' and self.needs_native:
            # Read only the task-declared public binding facts. Owner verifies its own envelope.
            owner = loads(self.ref(self.evidence.get('preflight')))
            pf = owner.get('preflight') if isinstance(owner, dict) else None
            require(isinstance(pf, dict) and owner.get('schemaVersion') == '1.0',
                    'Owner preflight has an unsupported envelope shape/version.', 'approval_blocker')
            eligible, sources = pf.get('eligible'), pf.get('sourcePaths')
            # Data Loader emits an object list, not a boolean readiness flag.
            # This task submits one native FSM ZIP, which may contain many rows.
            require(isinstance(eligible, list) and len(eligible) == 1
                    and isinstance(eligible[0], dict)
                    and eligible[0].get('businessObject') == 'FSM Setup'
                    and isinstance(sources, list) and len(sources) == 1
                    and isinstance(sources[0], str) and sources[0].strip()
                    and isinstance(eligible[0].get('sourceName'), str)
                    and eligible[0]['sourceName'] == Path(sources[0]).name,
                    'Owner preflight lacks this single eligible FSM source.', 'approval_blocker')
            archive = self.local(self.args.archive)
            require(pf.get('taskRouted') is True and pf.get('mappingComplete') is True
                    and pf.get('sourceType') == 'FSM' and pf.get('archiveSha256') == digest(archive)
                    and isinstance(pf.get('environment'), str)
                    and pf['environment'].casefold() == self.target['environment'].casefold()
                    and origin(pf.get('host', '')) == self.origin, 'Owner preflight is incomplete or does not bind this task artifact.', 'approval_blocker')
            self.archive_data = archive
            hook = loads(self.ref(self.evidence.get('hook_plan')))
            validation = hook.get('taskValidation', {})
            require(validation.get('taskValidationStatus') == 'ready' and validation.get('taskCode') == CODE
                    and validation.get('taskName') == NAME and validation.get('sequence') == self.sequence,
                    'Public Task Hook plan is not ready for this exact task/context.')
            resources = validation.get('ruleResources', [])
            require([r.get('file') for r in resources] == list(RESOURCES), 'Hook resource order differs from evaluator contract.')
        return {'selected_project_task_verified': True, 'sequence': self.sequence,
                'owner_binding_checked': self.args.command == 'evaluate' and self.needs_native,
                'privilege_owner': 'Active Loader/authentication workflow; no inference from lookup GET.'}, 'satisfied'

    def design(self):
        errors = []
        labels = {k: v['Meaning'] for k, v in self.live.items()}
        projected = {code: business(row) for code, row in self.live.items()}
        for i, (row, proposed, action) in enumerate(zip(self.records, self.proposed, self.actions)):
            code = row['LookupCode']; old = self.live.get(code)
            prefix = f'records[{i}]'
            if ' ' in code and code not in self.request.get('approved_spaced_codes', []):
                errors.append(prefix + ': spaced code needs the documented business decision')
            if self.operation == 'create' and old is None and code.startswith('ORA_'):
                errors.append(prefix + ': reserved ORA_ prefix')
            if isinstance(row.get('DisplaySequence'), int) and row['DisplaySequence'] < 0:
                errors.append(prefix + ': supplied sequence needs a nonnegative whole number')
            if self.operation == 'create' and old and action != 'no_op':
                errors.append(prefix + ': conflicting existing create; no upsert')
            if self.operation == 'update':
                if old is None:
                    errors.append(prefix + ': missing update identity')
                else:
                    for key in ('CreatedBy', 'LastUpdatedBy'):
                        value = old.get(key)
                        if (value is None or value == '') and self.needs_native:
                            value = self.baseline['rows'][code].get(key, '')
                        # An explicit opaque live value must not be washed out by fallback.
                        if not customer_provenance(value):
                            errors.append(prefix + ': seeded or unknown authoritative provenance')
                        if self.needs_native and self.baseline['rows'][code].get(key) == 'SEED_DATA_FROM_APPLICATION':
                            errors.append(prefix + ': conflicting seeded source provenance')
            merged = business(old) if old else dict.fromkeys(FIELDS)
            merged.update({k: v for k, v in proposed.items() if k in FIELDS})
            start, end = merged['StartDateActive'], merged['EndDateActive']
            if start and end and start > end:
                errors.append(prefix + ': merged start date is after end date')
            labels[code] = merged['Meaning']
            projected[code] = merged
            if self.needs_native and action != 'no_op':
                native = dict(self.baseline['rows'][code]) if old else dict.fromkeys(self.headers[1], '')
                native[self.headers[1][0]] = LOOKUP; native['LookupCode'] = code
                for key, value in proposed.items():
                    if key in FIELDS: native[key] = native_value(key, value)
                self.expected.append(native)
        for row in self.records:
            code = row['LookupCode']
            if any(other != code and label == labels[code] for other, label in labels.items()):
                errors.append('Requested final Meaning belongs to another code')
        require(not errors, '; '.join(errors))
        self.report['expected_saved_state'] = {
            'rows': {digest(code.encode()): {k: value_hash(v) for k, v in values.items()}
                     for code, values in projected.items()},
            'parent': {k: value_hash(self.live_parent[k]) for k in CONTROLS}}
        if self.args.command == 'evaluate' and self.needs_native:
            prepared = self.unpack(self.archive_data)
            require(prepared['bytes'][PARENT] == self.baseline['bytes'][PARENT]
                    and prepared['bytes'][ASM] == self.schema['bytes'][ASM], 'Prepared parent or schema metadata changed.')
            require(list(prepared['rows'].values()) == self.expected, 'Prepared children differ from independently derived mapping or request order.')
            self.report['mapping_checks'] = [
                {'changed_row': i, 'field': field,
                 'expected_sha256': digest(expected[field].encode()),
                 'actual_sha256': digest(actual[field].encode()),
                 'matches': expected[field] == actual[field]}
                for i, (expected, actual) in enumerate(zip(self.expected, prepared['rows'].values()))
                for field in self.headers[1]]
        return {'design_rows_checked': len(self.records), 'actions': self.actions,
                'changed_rows': len(self.expected),
                'explicit_clears': [{'record_index': i, 'fields': row['clear_fields']}
                                    for i, row in enumerate(self.records) if row.get('clear_fields')],
                'exact_native_mapping_checked': self.args.command == 'evaluate' and self.needs_native}, ('allowed' if self.needs_native or self.request['operation'] == 'validate' else 'already_configured')

    def preview(self):
        # The evaluator never creates an owner preview/approval; it prepares caller input only.
        for path, sha in self.input_hashes.items():
            require(digest(self.project_bytes(path)) == sha, 'Evidence changed during evaluation.')
        for path, sha in self.source_hashes.items():
            require(digest(read_bytes(TASK / path)) == sha, 'Skill rules changed during evaluation.')
        return {'inputs_rehashed': len(self.input_hashes), 'owner_approval_created': False}, 'ready'

    def verify(self):
        # Compare post-import captures with the immutable evaluation snapshot.
        # Do not reopen pre-import lookups/sources or reevaluate approval-time rules.
        require(self.args.evaluation_report and re.fullmatch(r'[0-9a-f]{64}', self.args.evaluation_sha256 or ''),
                'Readback requires the evaluation path/digest retained in the approved owner preview.')
        raw = self.local(self.args.evaluation_report)
        require(digest(raw) == self.args.evaluation_sha256, 'Approved evaluation report digest mismatch.')
        evaluation = loads(raw)
        require(evaluation.get('status') == 'READY_FOR_OWNER_PREVIEW' and evaluation.get('task_code') == CODE,
                'Readback requires a completed task evaluation, not preparation or caller flags.')
        self.evidence = loads(self.local(self.args.evidence))
        require(set(self.evidence) == {'schema_version', 'run_id', 'target', 'parent', 'code_pages'}
                and self.evidence['schema_version'] == '1.0'
                and self.evidence['run_id'] == evaluation['run_id']
                and isinstance(self.evidence['target'], dict)
                and set(self.evidence['target']) == set(evaluation['target'])
                and all(self.evidence['target'][k] == evaluation['target'][k]
                        for k in ('environment', 'profile', 'release'))
                and origin(self.evidence['target']['origin']) == origin(evaluation['target']['origin']),
                'Readback context/evidence mismatch.')
        self.target = self.evidence['target']; self.origin = origin(self.target['origin'])
        parent = self.capture(self.evidence['parent'], PARENT_PATH, {})
        require(set(CONTROLS) <= set(parent), 'Incomplete readback parent controls.')
        rows, pages = self.collection()
        actual = {'parent': {k: value_hash(parent[k]) for k in CONTROLS},
                  'rows': {digest(code.encode()): {k: value_hash(v) for k, v in business(row).items()}
                           for code, row in rows.items()}}
        expected = evaluation['expected_saved_state']
        differences = []
        if actual['parent'] != expected['parent']: differences.append('Parent controls changed')
        if set(actual['rows']) != set(expected['rows']): differences.append('Saved row identities differ')
        for code in set(actual['rows']) & set(expected['rows']):
            for field in FIELDS:
                if actual['rows'][code][field] != expected['rows'][code][field]:
                    differences.append('Saved business field differs: ' + field)
        matched = not differences
        self.report = {'schema_version': '1.0', 'task_code': CODE,
                       'status': 'READBACK_MATCHED' if matched else 'BLOCKED',
                       'input_sha256': self.input_hashes, 'evaluation_sha256': self.args.evaluation_sha256,
                       'rows_checked': len(rows), 'pages_checked': pages,
                       'parent_controls_checked': len(CONTROLS), 'differences': differences,
                       'limitations': ['Saved business-state comparison only; owner terminal import status remains separately required.']}
        return (0 if matched else 2), None

    def run(self):
        failure = None
        try:
            for step in STEPS:
                if step == 'PREVIEW' and not self.needs_native and self.request['operation'] != 'validate': break
                self.execute(step, getattr(self, step.lower()))
        except Invalid as exc:
            failure = exc
        self.report.update(status='BLOCKED' if failure else 'VALIDATED', input_sha256=self.input_hashes,
                           skill_sha256=self.source_hashes, defaults=self.changes,
                           audit_field_difference_count=self.audit_differences)
        done = {n['node_id'] for n in self.nodes}
        for step in STEPS:
            if 'REVCAT.' + step not in done:
                self.nodes.append({'node_id': 'REVCAT.' + step, 'source': SOURCES[step], 'result': 'not_executed',
                                   'reason': 'Earlier gate blocked' if failure else 'All-no-op terminal'})
        results = []
        for resource in RESOURCES:
            nodes = [n for n in self.nodes if n['source'] == resource]
            passed = all(n['result'] == 'passed' for n in nodes)
            results.append({'source': resource, 'status': 'passed' if passed else 'blocked',
                            'issues': [{'severity': 'info' if passed else 'error',
                                        'message': '; '.join(n['node_id'] + ': ' +
                                            (n.get('message') or n.get('reason') or n.get('outcome', 'checked')) for n in nodes)}],
                            'changes': self.changes if resource == RESOURCES[1] else []})
        self.report['ruleResults'] = results
        if failure:
            self.report.update(failure_class=failure.category, message=str(failure), terminal_node='REVCAT.ISSUES')
            return 2, None
        if not self.needs_native:
            self.report.update(status='VALIDATED_NO_IMPORT' if self.request['operation'] == 'validate' else 'ALREADY_CONFIGURED',
                               terminal_node='REVCAT.VALIDATED' if self.request['operation'] == 'validate' else 'REVCAT.NO_CHANGE')
            # No owner preview can be built for a validate-only or no-op run.
            self.report.pop('ruleResults')
            return 0, None
        if self.args.command == 'prepare':
            require(self.args.archive, 'Changed preparation requires a project artifact ZIP path.')
            self.report['status'] = 'PREPARATION_VALIDATED' if self.args.dry_run else 'PREPARED'
            if not self.args.dry_run:
                buffer = io.StringIO(newline='')
                writer = csv.DictWriter(buffer, self.headers[1], lineterminator='\n')
                writer.writeheader(); writer.writerows(self.expected)
                output = io.BytesIO()
                with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as z:
                    z.writestr(PARENT, self.baseline['bytes'][PARENT])
                    z.writestr(CHILD, buffer.getvalue().encode('utf-8'))
                    z.writestr(ASM, self.schema['bytes'][ASM])
                write_new(self.project, self.args.archive, output.getvalue())
                self.report['archive_sha256'] = digest(output.getvalue())
            self.report.pop('ruleResults')  # Preparation is not complete owner preflight/Hook evaluation.
            return 0, None
        self.report.update(status='READY_FOR_OWNER_PREVIEW', terminal_node='REVCAT.VALIDATED',
                           archive_sha256=digest(self.archive_data))
        payload = {'taskContextPath': str(self.project / self.context_path), 'taskName': NAME,
                   'sequence': self.sequence, 'finalData': {'archiveSha256': digest(self.archive_data),
                       'businessRequestSha256': self.input_hashes[self.args.request],
                       'businessProposal': self.request, 'evaluationReport': self.args.report}, 'ruleResults': results}
        return 0, payload


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=('prepare', 'evaluate', 'verify'))
    parser.add_argument('--project-root', required=True)
    parser.add_argument('--request', help='Project-relative original business JSON.')
    parser.add_argument('--evidence', required=True, help='Project-relative raw artifact bindings JSON.')
    parser.add_argument('--archive', help='Project-relative prepared ZIP output (prepare) or input (evaluate).')
    parser.add_argument('--report', required=True, help='New project-relative sanitized evaluation report.')
    parser.add_argument('--preview-input', help='New project-relative caller input; evaluate only, never approval.')
    parser.add_argument('--evaluation-report', help='Readback only: retained pre-import evaluation report.')
    parser.add_argument('--evaluation-sha256', help='Readback only: evaluation digest bound in the approved owner preview.')
    parser.add_argument('--max-read-age-seconds', type=int, default=900)
    parser.add_argument('--dry-run', action='store_true', help='Prepare checks only; write no files.')
    args = parser.parse_args(argv)
    evaluator = None
    try:
        require(args.max_read_age_seconds > 0, 'Invalid freshness bound.')
        require(not args.dry_run or args.command == 'prepare', 'Dry run applies only to preparation.')
        require(not args.preview_input or args.command == 'evaluate', 'Preview input applies only after evaluation.')
        require(args.command == 'verify' or args.request, 'Preparation/evaluation requires original business request.')
        require(args.command != 'evaluate' or args.archive, 'Evaluation requires final immutable ZIP.')
        evaluator = Evaluator(args)
        outputs = [p for p in (args.report, args.preview_input,
                   args.archive if args.command == 'prepare' else None) if p]
        require(len(outputs) == len(set(outputs)), 'Output paths overlap.')
        for value in outputs:
            p = relative_file(evaluator.project, value, exists=False)
            require(value.startswith('artifacts/') and not p.exists(), 'Output must be a new project artifact; no overwrite.')
        code, payload = evaluator.verify() if args.command == 'verify' else evaluator.run()
        report_bytes = (json.dumps(evaluator.report, indent=2) + '\n').encode()
        if payload is not None:
            payload['finalData']['evaluationSha256'] = digest(report_bytes)
        if not args.dry_run:
            write_new(evaluator.project, args.report, report_bytes)
            if payload is not None and args.preview_input:
                write_new(evaluator.project, args.preview_input, (json.dumps(payload, indent=2) + '\n').encode())
        print(json.dumps({'status': evaluator.report['status'], 'task_code': CODE,
                          'checks_run': sum(n['result'] != 'not_executed' for n in evaluator.nodes),
                          'report_written': not args.dry_run, 'preview_input_written': bool(payload is not None and args.preview_input and not args.dry_run)}))
        return code
    except (Invalid, OSError, ValueError, KeyError, TypeError, csv.Error, zipfile.BadZipFile, ET.ParseError, AttributeError, IndexError, RuntimeError) as exc:
        # No payload or raw evidence is printed on malformed input or persistence failures.
        category = exc.category if isinstance(exc, Invalid) else ('artifact_persistence' if isinstance(exc, OSError) else 'input_validation')
        blocked = {'status': 'BLOCKED', 'failure_class': category,
                   'message': str(exc) if isinstance(exc, Invalid) else 'Malformed evidence or local artifact failure; no preview input produced.'}
        if evaluator is not None and not args.dry_run:
            try:
                require(args.report.startswith('artifacts/'), 'Report must remain in project artifacts.')
                write_new(evaluator.project, args.report, (json.dumps(blocked, indent=2) + '\n').encode())
            except (Invalid, OSError):
                pass  # Preserve the original failure and any already-written diagnostic.
        print(json.dumps(blocked))
        return 2


if __name__ == '__main__':
    sys.exit(main())
