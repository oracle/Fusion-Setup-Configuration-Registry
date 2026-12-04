#!/usr/bin/env python3
"""Read exact task references using the shared OAuth REST client. No Fusion writes."""
import argparse
from contextlib import contextmanager
import datetime as dt
import hashlib
from importlib.util import module_from_spec, spec_from_file_location
import json
import os
import sys
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit
from intake_workbook import TASK

LOOKUP = 'EXM_MIS_INDUSTRY_CODE'
API = '/fscmRestApi/resources/11.13.18.05/'
LANGUAGES='/api/boss/data/objects/ora/commonAppsInfra/objects/v1/languages/$views/installedLanguage'
SAFE_OUTPUT_SUPPORTED = (all(hasattr(os, name) for name in ('O_DIRECTORY', 'O_NOFOLLOW'))
                         and os.open in os.supports_dir_fd and os.mkdir in os.supports_dir_fd)


def load_reference_provider(name, path):
    if not path.is_file() or path.resolve(strict=True) != path:
        raise ValueError('Core provider must be a regular file in the selected repository.')
    existing = sys.modules.get(name)
    if existing is not None:
        if getattr(existing, '__file__', None) is None or Path(existing.__file__).resolve() != path:
            raise ValueError('Core provider differs from the selected repository.')
        return existing
    spec = spec_from_file_location(name, path)
    if spec is None or spec.loader is None or spec.origin != str(path):
        raise ValueError('Cannot resolve the selected Core provider.')
    module = module_from_spec(spec)
    previous_path = sys.path[:]
    sys.modules[name] = module
    try:
        spec.loader.exec_module(module)
    except BaseException:
        sys.modules.pop(name, None)
        raise
    finally:
        sys.path[:] = previous_path
    return module


def integer(value):
    if isinstance(value, bool) or not str(value).isdigit():
        raise ValueError('A nonnegative destination identity is required.')
    return str(int(value))


def child(row, name):
    links = row.get('links', row.get('@context', {}).get('links', []))
    matches = [x['href'] for x in links if x.get('rel') == 'child' and x.get('name') == name]
    if len(matches) != 1:
        raise ValueError('Missing or ambiguous returned ' + name + ' child link.')
    return matches[0]


class Reader:
    def __init__(self, repo, properties, environment, output, project_root=None):
        self.repo, self.properties, self.sequence = repo, properties, 0
        self.output = Path(output).absolute()
        self.project_root = Path(project_root).absolute() if project_root is not None else None
        self.reference_path(self.output / 'read-0001.json')
        profile_bytes = properties.read_bytes()
        self.profile_hash = hashlib.sha256(profile_bytes).hexdigest()
        self.core, self.profiles, self.tokens = None, {}, {}
        props = dict(line.split('=', 1) for line in profile_bytes.decode('utf-8').splitlines()
                     if '=' in line and not line.lstrip().startswith(('#', '!')))
        props = {k.strip(): v.strip() for k, v in props.items()}
        if props.get('environment') != environment:
            raise ValueError('Selected and configured environment differ.')
        base = urlsplit(props.get('restBaseUrl', ''))
        if base.scheme != 'https' or not base.hostname or base.username or base.password or base.port not in (None, 443):
            raise ValueError('Expected a credential-free HTTPS Fusion origin.')
        self.origin = base.hostname.lower()
        self.profile = props

    def reference_path(self, path):
        path = Path(path).absolute()
        if '..' in path.parts or self.output not in path.parents:
            raise ValueError('Reference output must remain in the selected capture directory.')
        if any(part.is_symlink() for part in (path, *path.parents)):
            raise ValueError('Reference paths must not contain symlinks.')
        if self.project_root is not None:
            if '..' in self.project_root.parts:
                raise ValueError('Invalid project root.')
            exports = self.project_root.resolve() / 'exports'
            if not self.output.resolve().is_relative_to(exports) or self.output.resolve() == exports:
                raise ValueError('References must remain beneath the selected project exports folder.')
        return path

    @contextmanager
    def capture_directory(self, *, create=False):
        """Pin the capture directory without following any path component."""
        self.reference_path(self.output / 'snapshot.json')
        if not SAFE_OUTPUT_SUPPORTED:
            raise ValueError('Reference persistence requires symlink-safe directory-relative file operations.')
        path = self.output.absolute()
        flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
        fd = os.open(path.anchor, flags)
        try:
            for index, part in enumerate(path.parts[1:], 1):
                if create:
                    try:
                        os.mkdir(part, mode=0o700, dir_fd=fd)
                    except FileExistsError:
                        if index == len(path.parts) - 1:
                            raise
                child_fd = os.open(part, flags, dir_fd=fd)
                os.close(fd)
                fd = child_fd
            yield fd
        finally:
            os.close(fd)

    def write_reference(self, path, content):
        """Create a private, new capture file relative to a pinned directory."""
        path = self.reference_path(path)
        if path.parent != self.output.absolute():
            raise ValueError('Reference files must be direct children of the capture directory.')
        with self.capture_directory() as directory:
            fd = os.open(path.name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW,
                         0o600, dir_fd=directory)
            with os.fdopen(fd, 'wb') as stream:
                stream.write(content)
                stream.flush()
                os.fsync(stream.fileno())

    def assert_profile(self):
        if hashlib.sha256(self.properties.read_bytes()).hexdigest() != self.profile_hash:
            raise ValueError('Selected reference profile changed; restart collection.')

    def request(self, endpoint, query, *, boss=False):
        """Read through public core providers using the original in-memory profile."""
        if boss:
            if endpoint != LANGUAGES:
                raise ValueError('Unsupported installed-language endpoint.')
        else:
            endpoint = self.endpoint(endpoint)
        self.assert_profile()
        if self.core is None:
            modules = []
            for name, relative in (
                ('fusion_auth', 'core/auth/fusion-oauth-authentication/scripts/fusion_auth.py'),
                ('rest_client_common', 'core/fusion-api/rest-api-client/scripts/rest_client_common.py'),
            ):
                modules.append(load_reference_provider(name, self.repo.resolve() / relative))
            self.core = (*modules, self.profile)
        auth, common, original = self.core
        scope = 'boss_scope' if boss else 'scope'
        if scope not in self.profiles:
            self.profiles[scope] = common.props_with_scope_property(original, scope)
        props = self.profiles[scope]
        url = common.build_url(props, endpoint, dict(item.split('=', 1) for item in query))
        for attempt in range(2):
            self.assert_profile()
            if scope not in self.tokens or attempt:
                self.tokens[scope] = auth.get_access_token(
                    props, token_cache='auto', open_browser=False,
                    callback_timeout=300, force_login=bool(attempt))
            self.assert_profile()
            try:
                content, headers, status = common.request_bytes(
                    props, url, method='GET', access_token=self.tokens[scope],
                    headers={} if boss else {'REST-Framework-Version': '9'},
                    json_body=None, timeout=60)
            except auth.FusionHttpError as error:
                self.assert_profile()
                if attempt == 0 and error.status_code in (401, 403):
                    continue
                raise ValueError('Core reference GET failed; no complete evidence.') from None
            self.assert_profile()
            if status != 200:
                raise ValueError('Core reference GET did not return HTTP 200.')
            return content

    def endpoint(self, value):
        u = urlsplit(value)
        if u.netloc and (u.scheme != 'https' or u.username or u.password or u.hostname.lower() != self.origin or u.port not in (None, 443)):
            raise ValueError('Reference link is outside the selected Fusion origin.')
        if u.scheme and u.scheme != 'https':
            raise ValueError('HTTPS required.')
        if (not u.path.startswith(API) or u.path[len(API):].split('/')[0] not in {'genericLookups', 'setIdSets'}
                or '..' in u.path or u.query or u.fragment):
            raise ValueError('Unsupported reference endpoint.')
        return urlunsplit((u.scheme, u.netloc, u.path, '', ''))

    def pages(self, endpoint, query=()):
        endpoint = self.endpoint(endpoint)
        offset, result, digests = 0, [], set()
        while True:
            self.sequence += 1
            if self.sequence > 2000:
                raise ValueError('Reference page limit exceeded.')
            output = self.output / ('read-%04d.json' % self.sequence)
            self.reference_path(output)
            content = self.request(endpoint, ['limit=500', 'offset=' + str(offset), *query])
            self.write_reference(output, content)
            data = json.loads(content)
            rows = data.get('items')
            if (not isinstance(rows, list) or type(data.get('hasMore')) is not bool
                    or data.get('offset') != offset or data.get('count') != len(rows)):
                raise ValueError('Incomplete reference pagination contract.')
            digest = hashlib.sha256(json.dumps(rows, sort_keys=True).encode()).hexdigest()
            if rows and digest in digests:
                raise ValueError('Repeated reference page.')
            digests.add(digest)
            result.extend(rows)
            if not data['hasMore']:
                return result
            if not rows:
                raise ValueError('Empty continuing reference page.')
            offset += len(rows)

    def installed_languages(self):
        """Declared BOSS GET; includes installed I/B, not merely active UI locales."""
        result,refs,offset,seen=[],[],0,set()
        for page in range(1,101):
            output=self.output/('languages-%04d.json'%page)
            self.reference_path(output)
            content = self.request(LANGUAGES, ['$limit=100', '$offset=' + str(offset)], boss=True)
            self.write_reference(output, content)
            value=json.loads(content);rows=value.get('items')
            if not isinstance(rows,list) or type(value.get('hasMore')) is not bool:
                raise ValueError('Incomplete installed-language pagination.')
            for row in rows:
                code=row.get('languageCode')
                if not isinstance(code,str) or not code.strip() or code!=code.strip() or len(code)>4 or code in seen or row.get('installed') not in {'I','B'}:
                    raise ValueError('Ambiguous or non-installed language identity.')
                seen.add(code);result.append(code)
            refs.append({'path':str(output.absolute()),'sha256':hashlib.sha256(content).hexdigest(),
                         'endpoint':LANGUAGES,'method':'GET'})
            if value['hasMore'] is False:
                if not result:raise ValueError('Installed-language population is empty.')
                return sorted(result),refs
            if not rows:raise ValueError('Empty continuing installed-language page.')
            offset+=len(rows)
        raise ValueError('Installed-language page limit exceeded.')


def collect(reader, environment):
    types = reader.pages(API + 'genericLookups', ["q=LookupType='" + LOOKUP + "'"])
    if len(types) != 1 or types[0].get('LookupType') != LOOKUP:
        raise ValueError('The task lookup must resolve exactly once; resolve view ambiguity.')
    t = types[0]
    view = integer(t.get('ViewApplicationId'))
    if t.get('CustomizationLevel') not in {'S', 'E', 'U'}:
        raise ValueError('Unknown destination configuration level.')
    sets = reader.pages(API + 'setIdSets')
    if not sets or any(not s.get('SetCode') or not s.get('SetName') for s in sets):
        raise ValueError('Destination sets are incomplete.')
    if len({s['SetCode'] for s in sets}) != len(sets) or len({integer(s.get('SetId')) for s in sets}) != len(sets):
        raise ValueError('Ambiguous destination set identities.')
    codes = reader.pages(child(t, 'lookupCodes'), ['expand=lookupsDFF'])
    for row in codes:
        dff = row.get('lookupsDFF', {})
        if (dff.get('hasMore') is not False or dff.get('offset') != 0 or dff.get('count') != 1
                or len(dff.get('items', [])) != 1):
            raise ValueError('Each code requires complete, unambiguous expanded DFF identity evidence.')
        identity = dff['items'][0]
        if (identity.get('LookupType') != LOOKUP or identity.get('LookupCode') != row.get('LookupCode')
                or integer(identity.get('ViewApplicationId')) != view or integer(row.get('ViewApplicationId')) != view):
            raise ValueError('Expanded code identity differs from its parent.')
        row.update(LookupType=LOOKUP, SetId=integer(identity.get('SetId')))
        if not any(integer(s['SetId']) == row['SetId'] for s in sets):
            raise ValueError('A code references an unavailable set.')
        for key in ('StartDateActive', 'EndDateActive'):
            if row.get(key):
                dt.date.fromisoformat(row[key])
    return {'schema_version': '1.0', 'task_code': TASK, 'environment': environment,
            'captured_at': dt.datetime.now(dt.timezone.utc).isoformat(), 'complete': True,
            'codes_complete': True, 'sets_complete': True, 'types': types, 'sets': sets, 'codes': codes,
            'code_scopes': [{'LookupType': LOOKUP, 'ViewApplicationId': view, 'SetId': integer(s['SetId']),
                             'complete': True, 'source_ref': 'Complete returned lookupCodes collection with expanded DFF identities'} for s in sets]}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo', type=Path, required=True)
    p.add_argument('--project-root', type=Path, required=True)
    p.add_argument('--properties', type=Path, required=True)
    p.add_argument('--environment', required=True)
    p.add_argument('--output-dir', type=Path, required=True)
    p.add_argument('--template', type=Path, required=True)
    p.add_argument('--baseline', type=Path, required=True)
    p.add_argument('--include-languages', action='store_true',
                   help='Also capture installed-language evidence for translated text updates and post-import verification.')
    a = p.parse_args()
    from build_import_candidate import package
    from xml.etree import ElementTree as ET
    for source in (a.template, a.baseline):
        metadata, _ = package(source)
        if ET.fromstring(metadata).findtext('.//ProcessEnv') != a.environment:
            p.error('Exact-task export environment mismatch.')
    reader = Reader(a.repo.resolve(), a.properties.resolve(), a.environment, a.output_dir,
                    project_root=a.project_root)
    with reader.capture_directory(create=True):
        pass
    try:
        snapshot = collect(reader, a.environment)
        if a.include_languages:
            languages,language_refs=reader.installed_languages()
            policy=Path(__file__).resolve().parents[1]/'references/generated-translations.json'
            snapshot['translation_verification']={'schema_version':'mis-generated-translations-v1','complete':True,
                'environment':a.environment,'captured_at':dt.datetime.now(dt.timezone.utc).isoformat(),
                'installed_languages':languages,'source_refs':language_refs,
                'policy_sha256':hashlib.sha256(policy.read_bytes()).hexdigest()}
        for key, source in [('template', a.template), ('baseline', a.baseline)]:
            snapshot[key + '_sha256'] = hashlib.sha256(source.read_bytes()).hexdigest()
        reader.assert_profile()
        reader.write_reference(a.output_dir / 'snapshot.json', (json.dumps(snapshot, indent=2) + '\n').encode('utf-8'))
        print(json.dumps({'status': 'complete', 'types': len(snapshot['types']), 'sets': len(snapshot['sets']),
                          'codes': len(snapshot['codes']), 'snapshot': str(a.output_dir / 'snapshot.json')}))
    except Exception:
        try:
            reader.write_reference(a.output_dir / 'diagnostic.json', json.dumps({'status':'failed','stage':'reference_read',
                    'failure_class':'transport_environment_or_response_contract','environment':a.environment,
                    'recommended_action':'Inspect core read diagnostics and correct the evidence gap before workbook generation.'}).encode('utf-8'))
        except (OSError, ValueError):
            print('Reference diagnostic could not be safely persisted.', file=sys.stderr)
        raise


if __name__ == '__main__':
    main()
