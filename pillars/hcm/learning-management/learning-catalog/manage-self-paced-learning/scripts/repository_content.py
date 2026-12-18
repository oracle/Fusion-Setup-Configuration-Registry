"""Task-local SPL repository preparation; no login, Fusion writes or load approval.

MountedRepository reads an already accessible share. GraphRepository uses an
existing authorized integration's JSON and binary readers. Additional providers
implement resolve/children/stat/open with the same complete-listing contract.
Locators and connector credentials stay in memory; inventories contain opaque refs.
"""
import argparse
import base64
from contextlib import contextmanager
from copy import deepcopy
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import shutil
import stat
import sys
import tempfile
import time
from urllib.parse import quote, urlsplit

CATALOG_SCRIPTS = Path(__file__).resolve().parents[2] / 'scripts'
if str(CATALOG_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(CATALOG_SCRIPTS))
from catalog_access import fingerprint
import self_paced_intake as intake
from self_paced_binary_contract import inspect_source, is_staged_path
from self_paced_content_contract import validate_url_format

VERSION = 'spl.repository.v1'
SUFFIXES = {'.pdf': 'Document', '.mp4': 'Video', '.pptx': 'Presentation',
            '.ppsx': 'Presentation', '.zip': 'Online Course'}
CONTEXT_KEYS = {'environment', 'host', 'principal', 'runbook_ref'}


class RepositoryError(ValueError):
    """Safe diagnostic: never include a locator, token or remote exception text."""
    def __init__(self, code, message, failure_class='input validation', refs=()):
        super().__init__(f'{code}: {message}')
        self.diagnostic = {'status': 'blocked', 'stage': 'repository_preparation',
                           'code': code, 'failure_class': failure_class,
                           'message': message, 'item_refs': list(refs),
                           'recommended_action': 'Retain choices; correct the source or connection and prepare again.'}


def source_review(*, mode=None, source_kind=None, repository_files_requested=False):
    """Use explicit structured user intent, never a URL host, suffix or HTTP probe.

    The host sets repository_files_requested only for an explicit request to
    create items from repository files. It must not infer it from the address.
    """
    known = {'URL': 'open_link', 'AICC URL': 'open_link', 'File': 'upload_copy'}
    if (mode not in (None, 'open_link', 'upload_copy') or source_kind not in (None, *known)
            or type(repository_files_requested) is not bool):
        raise RepositoryError('SPL-REPOSITORY-INTENT', 'Choose how learners should access this content.')
    supplied = {value for value in (mode, known.get(source_kind),
                                   'upload_copy' if repository_files_requested else None) if value}
    if len(supplied) > 1:
        raise RepositoryError('SPL-REPOSITORY-INTENT', 'The supplied link and upload choices conflict.')
    if supplied:
        return {'mode': supplied.pop(), 'authorization': 'preparation only; no Fusion load approval'}
    return {'mode': None, 'question': 'How should learners access this content?',
            'choices': [
                {'value': 'open_link', 'label': 'Open the original link',
                 'description': 'Learners use the original location and its access permissions.'},
                {'value': 'upload_copy', 'label': 'Upload a copy into Oracle Learning',
                 'description': 'Attach a file snapshot; repository changes will not update it automatically.'}],
            'batch_action': 'Apply to all items', 'preserve_individual_choices': True}


def _name(value):
    if (not isinstance(value, str) or not value.strip() or value in ('.', '..')
            or any(c in value for c in '/\\|') or any(ord(c) < 32 or ord(c) == 127 for c in value)):
        raise RepositoryError('SPL-REPOSITORY-METADATA', 'A source name is unsafe or missing.')
    return value


def _node(value):
    if (not isinstance(value, dict) or not isinstance(value.get('key'), str) or not value['key']
            or value.get('kind') not in ('file', 'folder')
            or not isinstance(value.get('version'), str) or not value['version']
            or type(value.get('size')) is not int or value['size'] < 0):
        raise RepositoryError('SPL-REPOSITORY-METADATA', 'Stable source identity, version and size are required.')
    _name(value.get('name'))
    return {k: value[k] for k in ('key', 'name', 'kind', 'version', 'size')}


class MountedRepository:
    """An explicitly selected, already mounted directory; never follows symlinks."""
    def __init__(self, root):
        root = Path(root).absolute()
        if root.is_symlink() or not root.is_dir():
            raise RepositoryError('SPL-REPOSITORY-PATH', 'Select an accessible shared directory.')
        self.root = root.resolve(strict=True)
        self.identity = 'mounted:' + fingerprint(str(self.root))

    def _path(self, key):
        path = PurePosixPath(key)
        if path.is_absolute() or '..' in path.parts or '\\' in key:
            raise RepositoryError('SPL-REPOSITORY-PATH', 'Use a path within the selected repository.')
        result = self.root
        for part in path.parts:
            result = result / part
            if result.is_symlink():
                raise RepositoryError('SPL-REPOSITORY-PATH', 'Symbolic links are outside the selected file scope.')
        if not result.resolve(strict=True).is_relative_to(self.root):
            raise RepositoryError('SPL-REPOSITORY-PATH', 'The source is outside the selected repository.')
        return result

    def resolve(self, locator='.'):
        path = self._path(locator)
        info = path.stat()
        if not (stat.S_ISREG(info.st_mode) or stat.S_ISDIR(info.st_mode)):
            raise RepositoryError('SPL-REPOSITORY-PATH', 'Only regular files and folders can be selected.')
        return {'key': path.relative_to(self.root).as_posix(), 'name': path.name,
                'kind': 'folder' if path.is_dir() else 'file', 'size': info.st_size,
                'version': fingerprint([info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns])}

    def children(self, node):
        return [self.resolve(p.relative_to(self.root).as_posix())
                for p in sorted(self._path(node['key']).iterdir())]

    def stat(self, node):
        return self.resolve(node['key'])

    @contextmanager
    def open(self, node):
        self._path(node['key'])
        parts = PurePosixPath(node['key']).parts
        directory = os.open(self.root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            for part in parts[:-1]:
                child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=directory)
                os.close(directory)
                directory = child
            fd = os.open(parts[-1], os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        finally:
            os.close(directory)
        with os.fdopen(fd, 'rb') as stream:
            if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode):
                raise RepositoryError('SPL-REPOSITORY-PATH', 'Only regular files can be downloaded.')
            yield stream


class GraphRepository:
    """SharePoint/OneDrive adapter over existing authenticated read callbacks.

    get_json(path) returns parsed JSON; open_content(path) returns a context
    manager yielding a bounded binary stream. Paths use Graph v1.0. The
    integration owns credentials, HTTP timeouts and safe content redirects.
    No Prefer: redeemSharingLink header or permission-changing call is made.
    """
    def __init__(self, *, connection_id, get_json, open_content, max_pages=100):
        if not connection_id or not callable(get_json) or not callable(open_content):
            raise RepositoryError('SPL-REPOSITORY-CONNECTION', 'A connected repository reader with download access is required.', 'auth/authz')
        if type(max_pages) is not int or not 0 < max_pages <= 100:
            raise RepositoryError('SPL-REPOSITORY-LIMIT', 'Use a bounded repository pagination limit.')
        self.identity = 'graph:' + fingerprint(str(connection_id))
        self.get_json, self.open_content = get_json, open_content
        self.max_pages = max_pages
        self.routes = {}

    def _read(self, path):
        return self.get_json(path)

    @staticmethod
    def _id(value):
        if (not isinstance(value, str) or not value or value in ('.', '..')
                or any(c not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!._=-' for c in value)):
            raise RepositoryError('SPL-REPOSITORY-METADATA', 'The repository returned an invalid drive or item identity.')
        return quote(value, safe='')

    def _convert(self, row):
        if not isinstance(row, dict) or 'remoteItem' in row:
            raise RepositoryError('SPL-REPOSITORY-METADATA', 'A shortcut or remote item needs an explicit supported source.')
        drive = row.get('parentReference', {}).get('driveId')
        item = row.get('id')
        if not all(isinstance(v, str) and v for v in (drive, item)):
            raise RepositoryError('SPL-REPOSITORY-METADATA', 'The repository did not return a unique drive and item.')
        route = '/v1.0/drives/' + self._id(drive) + '/items/' + self._id(item)
        key = fingerprint([drive, item])
        self.routes[key] = route
        kind = 'folder' if 'folder' in row else 'file' if 'file' in row else None
        return _node({'key': key, 'name': row.get('name'), 'kind': kind,
                      'version': row.get('eTag'), 'size': row.get('size')})

    def resolve(self, locator):
        if isinstance(locator, str):
            validate_url_format(locator)
            if urlsplit(locator).scheme != 'https':
                raise RepositoryError('SPL-REPOSITORY-PATH', 'Repository sharing links must use HTTPS.')
            token = 'u!' + base64.urlsafe_b64encode(locator.encode()).decode().rstrip('=')
            path = '/v1.0/shares/' + token + '/driveItem'
        elif isinstance(locator, dict) and set(locator) == {'drive_id', 'item_id'}:
            if not all(isinstance(v, str) and v for v in locator.values()):
                raise RepositoryError('SPL-REPOSITORY-PATH', 'A drive and item identity are required.')
            path = '/v1.0/drives/' + self._id(locator['drive_id']) + '/items/' + self._id(locator['item_id'])
        else:
            raise RepositoryError('SPL-REPOSITORY-PATH', 'Use a supported sharing link or resolved drive/item identity.')
        return self._convert(self._read(path))

    def children(self, node):
        base = self.routes[node['key']] + '/children'
        path, seen, result = base, set(), []
        while path:
            if path in seen or len(seen) >= self.max_pages:
                raise RepositoryError('SPL-REPOSITORY-LIMIT', 'The folder listing is incomplete; narrow the selected folder.', 'transport/environment')
            seen.add(path)
            page = self._read(path)
            if not isinstance(page, dict) or not isinstance(page.get('value'), list):
                raise RepositoryError('SPL-REPOSITORY-METADATA', 'The repository returned an incomplete folder listing.')
            for row in page['value']:
                parent = row.get('parentReference', {}) if isinstance(row, dict) else {}
                expected = '/v1.0/drives/' + self._id(parent.get('driveId')) + '/items/' + self._id(parent.get('id'))
                if expected != self.routes[node['key']]:
                    raise RepositoryError('SPL-REPOSITORY-SCOPE', 'A listed item belongs to a different folder.')
                result.append(self._convert(row))
            if len(result) > 1000:
                raise RepositoryError('SPL-REPOSITORY-LIMIT', 'Select no more than 1,000 files and folders per listing.')
            next_url = page.get('@odata.nextLink')
            path = None
            if next_url:
                split = urlsplit(next_url)
                if (split.scheme != 'https' or split.netloc != 'graph.microsoft.com'
                        or split.path != base or split.fragment):
                    raise RepositoryError('SPL-REPOSITORY-PATH', 'The repository pagination route changed.')
                path = split.path + ('?' + split.query if split.query else '')
        return result

    def stat(self, node):
        return self._convert(self._read(self.routes[node['key']]))

    def open(self, node):
        return self.open_content(self.routes[node['key']] + '/content')


class RepositoryPreparation:
    """One source snapshot and selection, bound to the active task identity.

    The routed host must verify project/Run Book and repository identity/access
    before constructing this object. It never treats user-supplied flags as proof
    of those checks. Copies are private preparation artifacts, never load consent.
    """
    def __init__(self, provider, *, context, mode, max_bytes=2_000_000_000, timeout_seconds=300):
        if source_review(mode=mode).get('mode') != 'upload_copy':
            raise RepositoryError('SPL-REPOSITORY-INTENT', 'An explicit upload-copy choice is required before repository reads.')
        if set(context) != CONTEXT_KEYS or any(not isinstance(v, str) or not v.strip() for v in context.values()):
            raise RepositoryError('SPL-REPOSITORY-CONTEXT', 'The selected target, principal and Run Book are required.')
        if (not provider or not isinstance(getattr(provider, 'identity', None), str) or not provider.identity.strip()
                or not all(callable(getattr(provider, k, None)) for k in ('resolve', 'children', 'stat', 'open'))):
            raise RepositoryError('SPL-REPOSITORY-CONNECTION', 'Connect a repository reader that can list and download files.', 'auth/authz')
        if (type(max_bytes) is not int or not 0 < max_bytes <= 2_000_000_000
                or type(timeout_seconds) not in (int, float) or not 0 < timeout_seconds <= 300):
            raise RepositoryError('SPL-REPOSITORY-LIMIT', 'Use the declared bounded download limits.')
        self.provider, self.context = provider, deepcopy(context)
        self.max_bytes, self.timeout_seconds = max_bytes, timeout_seconds
        self.nodes, self.inventory, self.selection, self.prepared = {}, None, None, None
        self.directory = None

    def _call(self, method, *args):
        try:
            return getattr(self.provider, method)(*args)
        except RepositoryError:
            raise
        except FileNotFoundError:
            raise RepositoryError('SPL-REPOSITORY-CHANGED', 'The selected source is missing; review the repository scope again.') from None
        except PermissionError:
            raise RepositoryError('SPL-REPOSITORY-ACCESS', 'Repository read or download access was denied.', 'auth/authz') from None
        except (TimeoutError, ConnectionError):
            raise RepositoryError('SPL-REPOSITORY-TIMEOUT', 'The repository read did not complete; no Fusion load was started.', 'transport/environment') from None
        except Exception as error:
            if getattr(error, 'status_code', getattr(error, 'code', None)) in (401, 403):
                raise RepositoryError('SPL-REPOSITORY-ACCESS', 'Repository read or download access was denied.', 'auth/authz') from None
            raise RepositoryError('SPL-REPOSITORY-READ', 'The repository read failed. Check the connection and selected source.', 'transport/environment') from None

    def discover(self, locator, *, recursive=False):
        if type(recursive) is not bool:
            raise RepositoryError('SPL-REPOSITORY-SCOPE', 'Choose whether to include subfolders.')
        if self.inventory is not None:
            raise RepositoryError('SPL-REPOSITORY-REVISION', 'Use a new preparation for a new repository snapshot.')
        root = _node(self._call('resolve', locator))
        pending, seen, files, folders = [(root, root['name'] if root['kind'] == 'file' else '', 0)], set(), [], []
        nodes = {}
        while pending:
            node, path, depth = pending.pop(0)
            node = _node(node)
            if node['key'] in seen or len(seen) >= 1000 or depth > 20:
                raise RepositoryError('SPL-REPOSITORY-LIMIT', 'The listing is cyclic, duplicated or too large; narrow its scope.')
            seen.add(node['key'])
            if node['kind'] == 'folder':
                if depth == 0 or recursive:
                    children = self._call('children', node)
                    if not isinstance(children, list) or len(children) + len(seen) + len(pending) > 1000:
                        raise RepositoryError('SPL-REPOSITORY-LIMIT', 'A complete bounded folder listing is required.')
                    siblings = set()
                    for child in children:
                        child = _node(child)
                        if child['name'] in siblings:
                            raise RepositoryError('SPL-REPOSITORY-AMBIGUOUS', 'Duplicate paths in the repository listing need correction.')
                        siblings.add(child['name'])
                        pending.append((child, (path + '/' if path else '') + child['name'], depth + 1))
                    if _node(self._call('stat', node)) != node:
                        raise RepositoryError('SPL-REPOSITORY-CHANGED', 'The folder changed during listing; review a fresh inventory.')
                if depth:
                    folders.append({'path': path, 'included': recursive})
                continue
            suffix = Path(node['name']).suffix.lower()
            ref = 'repo:' + fingerprint([self.provider.identity, root['key'], node['key'], node['version'], path]) + '/' + node['name']
            issue = ('unsupported_extension' if suffix not in SUFFIXES else
                     'empty_file' if node['size'] == 0 else 'size_limit' if node['size'] > self.max_bytes else None)
            files.append({'ref': ref, 'name': node['name'], 'path': path, 'size': node['size'],
                          'version_ref': fingerprint(node['version']), 'candidate': issue is None, 'issue': issue,
                          'suggested_title': Path(node['name']).stem,
                          'suggested_format': SUFFIXES.get(suffix), 'content_validation': 'not_downloaded'})
            nodes[ref] = node
        if _node(self._call('stat', root)) != root:
            raise RepositoryError('SPL-REPOSITORY-CHANGED', 'The selected source changed during listing; review a fresh inventory.')
        self.nodes = nodes
        self.inventory = {'version': VERSION, 'context': deepcopy(self.context),
                          'provider_ref': fingerprint(self.provider.identity), 'root_ref': fingerprint(root),
                          'recursive': recursive, 'files': sorted(files, key=lambda f: f['path']),
                          'folders': folders, 'complete': True, 'authorization': 'no Fusion load approval'}
        self.inventory['fingerprint'] = fingerprint(self.inventory)
        return deepcopy(self.inventory)

    def match_names(self, names):
        """Exact relative paths or unique basenames; never pick the first match."""
        if self.inventory is None or not isinstance(names, list) or not names:
            raise RepositoryError('SPL-REPOSITORY-SELECTION', 'Discover the folder and supply exact filenames or paths.')
        refs = []
        for name in names:
            if not isinstance(name, str) or not name:
                raise RepositoryError('SPL-REPOSITORY-SELECTION', 'Supply exact filenames or relative paths.')
            matches = [f['ref'] for f in self.inventory['files'] if f['path'] == name or '/' not in name and f['name'] == name]
            if len(matches) != 1:
                raise RepositoryError('SPL-REPOSITORY-AMBIGUOUS', 'A requested filename is missing or has multiple matches; select its exact relative path.', refs=matches)
            refs.extend(matches)
        return refs

    def select(self, refs=None, *, all_supported=False):
        if self.inventory is None or self.prepared is not None:
            raise RepositoryError('SPL-REPOSITORY-SELECTION', 'Discover first; use a new preparation to change staged selections.')
        if type(all_supported) is not bool or refs is not None and all_supported:
            raise RepositoryError('SPL-REPOSITORY-SELECTION', 'Choose all supported files or an explicit selection.')
        refs = [f['ref'] for f in self.inventory['files'] if f['candidate']] if all_supported else refs
        if not isinstance(refs, list) or not refs or any(not isinstance(r, str) for r in refs) or len(set(refs)) != len(refs):
            raise RepositoryError('SPL-REPOSITORY-SELECTION', 'Select one or more files; no files are selected automatically.')
        chosen = [f for f in self.inventory['files'] if f['ref'] in refs]
        if len(chosen) != len(refs) or any(not f['candidate'] for f in chosen):
            raise RepositoryError('SPL-REPOSITORY-SELECTION', 'A selected file is absent, unsupported, empty or exceeds the local size limit.')
        self.selection = {'version': VERSION, 'inventory_fingerprint': self.inventory['fingerprint'],
                          'selected': [f['ref'] for f in chosen],
                          'excluded': [{'ref': f['ref'], 'path': f['path'], 'reason': f['issue'] or 'not_selected'}
                                       for f in self.inventory['files'] if f['ref'] not in refs],
                          'one_item_per_file': True, 'copy_policy': 'snapshot_no_automatic_sync'}
        self.selection['fingerprint'] = fingerprint(self.selection)
        return deepcopy(self.selection)

    def stage(self, selection):
        if self.selection is None or selection != self.selection or self.prepared is not None:
            raise RepositoryError('SPL-REPOSITORY-SELECTION', 'Use the unchanged selected snapshot once; retain partial results on failure.')
        try:
            self.directory = Path(tempfile.mkdtemp(prefix='spl-repository-'))
            os.chmod(self.directory, 0o700)
            if self.directory.is_symlink() or not is_staged_path(self.directory):
                shutil.rmtree(self.directory)
                self.directory = None
                raise RepositoryError('SPL-REPOSITORY-PERSISTENCE', 'Private staging must be outside the repository in the approved temporary location.', 'artifact persistence')
        except OSError:
            if self.directory:
                shutil.rmtree(self.directory, ignore_errors=True)
                self.directory = None
            raise RepositoryError('SPL-REPOSITORY-PERSISTENCE', 'A private staging directory could not be created.', 'artifact persistence') from None
        files, errors = [], []
        started = time.monotonic()
        for ref in self.selection['selected']:
            node = self.nodes[ref]
            path = self.directory / (fingerprint(ref) + Path(node['name']).suffix.lower())
            phase = 'download'
            try:
                if time.monotonic() - started > self.timeout_seconds:
                    raise RepositoryError('SPL-REPOSITORY-TIMEOUT', 'The bounded download window expired.', 'transport/environment', [ref])
                if _node(self._call('stat', node)) != node:
                    raise RepositoryError('SPL-REPOSITORY-CHANGED', 'The source changed after selection; review a fresh snapshot.', refs=[ref])
                with self._call('open', node) as source:
                    phase = 'persistence'
                    with path.open('xb') as target:
                        os.chmod(path, 0o600)
                        phase = 'download'
                        length = 0
                        while True:
                            if time.monotonic() - started > self.timeout_seconds:
                                raise RepositoryError('SPL-REPOSITORY-TIMEOUT', 'The bounded download window expired.', 'transport/environment', [ref])
                            chunk = source.read(1024 * 1024)
                            if not chunk:
                                break
                            if not isinstance(chunk, bytes):
                                raise RepositoryError('SPL-REPOSITORY-CONTENT', 'The repository did not supply binary file content.', refs=[ref])
                            length += len(chunk)
                            if length > min(node['size'], self.max_bytes):
                                raise RepositoryError('SPL-REPOSITORY-SIZE', 'Downloaded bytes exceed the selected file size.', refs=[ref])
                            phase = 'persistence'
                            target.write(chunk)
                            phase = 'download'
                        phase = 'persistence'
                    phase = 'download'
                if length != node['size'] or _node(self._call('stat', node)) != node:
                    raise RepositoryError('SPL-REPOSITORY-CHANGED', 'The source length or version changed during download.', refs=[ref])
                try:
                    actual = inspect_source(path)
                except Exception:
                    raise RepositoryError('SPL-REPOSITORY-CONTENT', 'Downloaded content is invalid or unsupported; a sign-in or preview page is not a content file.', refs=[ref]) from None
                files.append({'ref': ref, 'row_ref': 'repository-' + fingerprint(ref)[:24],
                              'staged': {'source_ref': ref, 'private_path': str(path), 'format': actual['format']},
                              'sha256': actual['sha256'], 'length': actual['length']})
            except Exception as error:
                try:
                    path.unlink(missing_ok=True)
                except OSError:
                    errors.append(RepositoryError('SPL-REPOSITORY-CLEANUP', 'A failed private copy needs local cleanup.', 'artifact persistence', [ref]).diagnostic)
                if not isinstance(error, RepositoryError):
                    status = getattr(error, 'status_code', getattr(error, 'code', None))
                    failure = 'auth/authz' if isinstance(error, PermissionError) or status in (401, 403) else 'artifact persistence' if phase == 'persistence' else 'transport/environment'
                    error = RepositoryError('SPL-REPOSITORY-DOWNLOAD', 'The selected file could not be staged. No Fusion load was started.', failure, [ref])
                errors.append({**error.diagnostic, 'item_refs': [ref]})
        self.prepared = {'version': VERSION, 'status': 'blocked' if errors else 'ready',
                         'selection_fingerprint': self.selection['fingerprint'], 'files': files, 'errors': errors}
        return deepcopy(self.prepared)

    def _require_prepared(self, prepared):
        if not self.prepared or prepared != self.prepared or prepared['status'] != 'ready':
            raise RepositoryError('SPL-REPOSITORY-HANDOFF', 'Every selected file must be staged; revise exclusions explicitly before any load.')
        for entry in prepared['files']:
            try:
                current = inspect_source(entry['staged']['private_path'])
            except Exception:
                raise RepositoryError('SPL-REPOSITORY-CHANGED', 'A staged file is missing or changed; prepare and review again.') from None
            if current['sha256'] != entry['sha256'] or current['length'] != entry['length'] or current['format'] != entry['staged']['format']:
                raise RepositoryError('SPL-REPOSITORY-CHANGED', 'A staged file changed; prepare and review again.')

    def to_proposal(self, prepared, *, common=None, by_ref=None):
        """Convert to existing File rows. Per-file business answers override batch answers."""
        self._require_prepared(prepared)
        common = {} if common is None else common
        by_ref = {} if by_ref is None else by_ref
        if not isinstance(common, dict) or not isinstance(by_ref, dict) or set(by_ref) - set(self.selection['selected']):
            raise RepositoryError('SPL-REPOSITORY-HANDOFF', 'Business choices must match the selected files.')
        fixed = {'source_kind', 'file_ref', 'url', 'row_ref', 'questionnaire_name', 'questionnaire_number', 'questionnaire_version'}
        rows, generated = [], {}
        for entry in prepared['files']:
            individual = by_ref.get(entry['ref'], {})
            if not isinstance(individual, dict) or any(not isinstance(k, str) for k in (*common, *individual)):
                raise RepositoryError('SPL-REPOSITORY-HANDOFF', 'Supply named business fields for each selected file.')
            answers = {**common, **individual}
            if any(intake.LABELS.get(intake.ALIASES.get(k.casefold(), k), k) in fixed for k in answers):
                raise RepositoryError('SPL-REPOSITORY-HANDOFF', 'Keep the selected source separate from business metadata.')
            rows.append({**answers, 'row_ref': entry['row_ref'], 'Source kind': 'File',
                         'Content file reference (intake only)': entry['ref']})
            generated[entry['row_ref']] = {'learningItemTitle': Path(self.nodes[entry['ref']]['name']).stem}
        source = {'reference': 'repository-selection:' + self.selection['fingerprint'],
                  'reader': 'manage-self-paced-learning.repository_content', 'digest': fingerprint(prepared)}
        proposal = intake.normalize(rows, source, context=self.context, generated=generated)
        titles = [r['fields']['learningItemTitle']['value'] for r in proposal['rows']]
        if len(set(titles)) != len(titles):
            raise RepositoryError('SPL-REPOSITORY-TITLES', 'Selected files produce duplicate titles; supply distinct titles for review.')
        return proposal

    def bind_file(self, proposal, request, prepared, *, options=None):
        """Use after existing language/format/PDF choice owners; no load submission."""
        self._require_prepared(prepared)
        options = {} if options is None else options
        if any(request.get(k) != v for k, v in self.context.items()):
            raise RepositoryError('SPL-REPOSITORY-CONTEXT', 'The request belongs to another target, principal or Run Book.')
        matches = [e for e in prepared['files'] if e['row_ref'] == request.get('proposal_binding', {}).get('row_ref')]
        if len(matches) != 1 or not isinstance(options, dict) or set(options) - {'content_options', 'pdf_setup_resolution'}:
            raise RepositoryError('SPL-REPOSITORY-HANDOFF', 'Use the selected row and settings from the existing file-choice owners.')
        if 'file_resolution' in request:
            # The PDF owner already calls resolve_file. Validate its result
            # against this exact selected copy instead of resolving it twice.
            resolution = request['file_resolution']
            base = matches[0]['staged']
            if (not isinstance(resolution, dict) or any(resolution.get(k) != v for k, v in base.items())
                    or set(resolution) - set(base) - {'content_options', 'pdf_setup_resolution'}
                    or any(resolution.get(k) != v for k, v in options.items())):
                raise RepositoryError('SPL-REPOSITORY-HANDOFF', 'The file-choice owner resolved another source or changed its settings.')
            intake.validate_request(proposal, request)
            return deepcopy(request)
        staged = {**matches[0]['staged'], **deepcopy(options)}
        resolved = intake.resolve_file(proposal, request, staged)
        intake.validate_request(proposal, resolved)
        return resolved

    def close(self):
        """Call only when private copies are no longer needed for approval/readback."""
        if self.directory and is_staged_path(self.directory):
            shutil.rmtree(self.directory)
            self.directory = None


def main():
    parser = argparse.ArgumentParser(description='Preview SPL files in an already mounted repository; never logs in or loads Fusion.')
    parser.add_argument('--repository', required=True, help='Already mounted shared directory')
    parser.add_argument('--source', default='.', help='Relative file or folder path')
    parser.add_argument('--recursive', action='store_true', help='Explicitly include subfolders')
    parser.add_argument('--dry-run', action='store_true', required=True, help='List candidates only; no downloads or Fusion calls')
    args = parser.parse_args()
    try:
        preparation = RepositoryPreparation(MountedRepository(args.repository), mode='upload_copy', context={
            'environment': 'offline-preview', 'host': 'https://offline.invalid', 'principal': 'offline-preview', 'runbook_ref': 'offline-preview'})
        print(json.dumps(preparation.discover(args.source, recursive=args.recursive), ensure_ascii=False, indent=2))
        return 0
    except Exception as error:
        diagnostic = error.diagnostic if isinstance(error, RepositoryError) else RepositoryError(
            'SPL-REPOSITORY-READ', 'The selected repository could not be inspected.', 'transport/environment').diagnostic
        print(json.dumps(diagnostic))
        return 2


if __name__ == '__main__':
    sys.exit(main())
