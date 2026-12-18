"""Approval-bound post-create Learning Related Materials maintenance.

No parent creation, import, deletion, or automatic write retries. Preview uses
GET only. A durable exclusive attempt journal prevents replay of an envelope.
"""
from __future__ import annotations

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security


import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sys
import time
from urllib.parse import urlsplit
from urllib.request import Request
from urllib.error import HTTPError

ROOT = next(p for p in Path(__file__).resolve().parents if (p / 'core').is_dir())
sys.path.insert(0, str(ROOT / 'core/data-loader/scripts'))
sys.path.insert(0, str(ROOT / 'core/fusion-api/rest-api-client/scripts'))
import data_loader_metadata as core
from trusted_http import validate_destination
from learning_resources_transport import open_authenticated

RESOURCES = {'supplier': 'learningTrainingSuppliers', 'classroom': 'learningClassrooms',
             'instructor': 'learningInstructors'}
CHILDREN = {'administrators': 'relatedMaterialsAdministrator',
            'administrators-and-enrollees': 'relatedMaterialsEnrollees'}
API = '/hcmRestApi/resources/11.13.18.05/'


class MaterialError(ValueError):
    pass


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()


def material(resource, supplied):
    if resource not in RESOURCES:
        raise MaterialError('Unsupported resource type.')
    allowed = {'kind', 'value', 'visibility', 'title', 'description'}
    if set(supplied) - allowed:
        raise MaterialError('Unknown material fields.')
    m = dict(supplied)
    if m.get('visibility') not in CHILDREN:
        raise MaterialError('Choose an explicit supported visibility.')
    if resource != 'classroom' and m['visibility'] != 'administrators':
        raise MaterialError('Suppliers and instructors allow administrators only.')
    for key in ('title', 'description'):
        if key in m and not isinstance(m[key], str):
            raise MaterialError('Title and description must be text.')
    value = m.get('value')
    if not isinstance(value, str) or not value:
        raise MaterialError('A file path or URL is required.')
    if m.get('kind') == 'url':
        try:
            u = urlsplit(value)
            valid = (u.scheme in {'http', 'https'} and u.hostname and
                     not u.username and not u.password and (u.port is None or 0 < u.port < 65536))
        except ValueError:
            valid = False
        if not valid or any(c.isspace() or ord(c) < 32 for c in value) or '\\' in value:
            raise MaterialError('Use a valid HTTP(S) URL without embedded credentials.')
    elif m.get('kind') == 'file':
        p = Path(value).resolve(strict=True)
        if not p.is_file():
            raise MaterialError('Material must be a readable regular file.')
        size = p.stat().st_size
        if not size:
            raise MaterialError('Empty files are not accepted.')
        # Conservative decimal MB boundary; never silently accept >25 MB.
        if resource == 'classroom' and size > 25_000_000:
            raise MaterialError('Classroom attachment exceeds 25 MB.')
        m.update(value=str(p), size=size, sha256=file_digest(p))
    else:
        raise MaterialError('Material kind must be file or url.')
    return m


class Client:
    def __init__(self, config):
        self.config = config
        self.origin = config['host'].rstrip('/')
        self.environment = config['environment']

    def request(self, method, path, body=None, binary=False):
        # No caller-controlled absolute destinations or query redirects for writes.
        if not path.startswith(API):
            raise MaterialError('Request is outside the Learning resource API.')
        url = self.origin + path
        validate_destination(url, self.origin)
        data = body if binary else (json.dumps(body).encode() if body is not None else None)
        headers = {'Authorization': 'Bearer ' + self.config['auth'].token(),
                   'REST-Framework-Version': '9', 'Accept': 'application/octet-stream' if binary else 'application/json',
                   'Content-Type': 'application/octet-stream' if binary else 'application/json'}
        try:
            with open_authenticated(Request(url, data=data, headers=headers, method=method),
                                    approved_origin=self.origin, timeout=120) as response:
                content = response.read()
        except HTTPError as exc:
            # Do not disclose raw bodies, signed URLs or records. Do not retry writes.
            raise MaterialError(f'Fusion HTTP {exc.code} during {method}; no automatic retry.') from None
        except Exception:
            raise MaterialError(f'Fusion transport failure during {method}; outcome may be unknown; do not replay.') from None
        if binary:
            return content
        return json.loads(content) if content else {}


def link_path(client, record, rel, prefix, name=None):
    # REST-Framework-Version 9 nests hypermedia under @context.
    available = record.get('@context', {}).get('links', record.get('links', []))
    links = [x for x in available if x.get('rel') == rel
             and (name is None or x.get('name') == name)]
    if len(links) != 1:
        raise MaterialError('Missing or ambiguous server resource link.')
    url = links[0]['href']
    validate_destination(url, client.origin)
    u = urlsplit(url)
    if u.query or u.fragment or not u.path.startswith(prefix):
        raise MaterialError('Server link does not belong to the approved parent/child.')
    suffix = u.path[len(prefix):]
    # Fusion attachment keys can contain percent-encoded commas. Decode only
    # for validation; retain the exact server link for requests. Never accept
    # encoded path separators, traversal, controls or double encoding.
    decoded = re.sub(r'%2[cC]', ',', suffix)
    if not suffix or not re.fullmatch(r'[A-Za-z0-9_,/-]+', decoded) or '..' in decoded:
        raise MaterialError('Unsafe server resource key.')
    return u.path


def payload(m):
    result = {'DatatypeCode': 'WEB_PAGE' if m['kind'] == 'url' else 'FILE'}
    result['Url' if m['kind'] == 'url' else 'FileName'] = m['value'] if m['kind'] == 'url' else Path(m['value']).name
    for source, target in [('title', 'Title'), ('description', 'Description')]:
        if source in m:
            result[target] = m[source]
    return result


def verify_schema(client, resource, materials):
    name = RESOURCES[resource]
    parent = client.request('GET', API + name + '/describe')['Resources'][name]
    for m in materials:
        child = parent.get('children', {}).get(CHILDREN[m['visibility']], {})
        methods = {a.get('method') for a in child.get('collection', {}).get('actions', [])}
        attrs = {a['name']: a for a in child.get('attributes', [])}
        if not {'GET', 'POST'} <= methods:
            raise MaterialError('Live child metadata does not support create and readback.')
        for key, value in payload(m).items():
            a = attrs.get(key, {})
            if not a.get('updatable') or a.get('allowChanges') not in {'always', 'inCreate'}:
                raise MaterialError(f'Unsupported writable material attribute: {key}.')
            if a.get('maxLength') and len(value) > int(a['maxLength']):
                raise MaterialError(f'{key} exceeds live metadata length.')
        required = [a['name'] for a in attrs.values() if a.get('mandatory') and
                    a.get('allowChanges') in {'always', 'inCreate'} and
                    not a.get('hasDefaultValueExpression') and 'defaultValue' not in a]
        if set(required) - payload(m).keys():
            raise MaterialError('Child has additional required create attributes.')
        if m['kind'] == 'file':
            methods = {a.get('method') for a in attrs.get('FileContents', {}).get('actions', [])}
            if not {'GET', 'PUT'} <= methods:
                raise MaterialError('File upload and binary readback are not advertised.')


def collection(client, path):
    rows = []
    for offset in range(0, 50000, 500):
        page = client.request('GET', path + f'?limit=500&offset={offset}')
        if not isinstance(page.get('items'), list) or not isinstance(page.get('hasMore'), bool):
            raise MaterialError('Incomplete material collection response.')
        rows.extend(page['items'])
        if not page['hasMore']:
            return rows
    raise MaterialError('Material pagination bound exceeded.')


def check_duplicates(client, parent, materials):
    for visibility in {m['visibility'] for m in materials}:
        rows = collection(client, parent + '/child/' + CHILDREN[visibility])
        for m in (m for m in materials if m['visibility'] == visibility):
            key = 'Url' if m['kind'] == 'url' else 'FileName'
            if any(row.get(key) == payload(m)[key] for row in rows):
                raise MaterialError('An existing material has the same URL or filename; reconcile before creating.')


def preview(client, request):
    if set(request) != {'resource', 'parentKey', 'materials'}:
        raise MaterialError('Request requires resource, parentKey and materials only.')
    resource, key = request['resource'], request['parentKey']
    if resource not in RESOURCES or not isinstance(key, str) or not re.fullmatch(r'[A-Za-z0-9_-]+', key):
        raise MaterialError('Use a server-returned parent key from verified resource readback.')
    if not isinstance(request['materials'], list) or not request['materials']:
        raise MaterialError('At least one material is required.')
    materials = [material(resource, m) for m in request['materials']]
    keys = [(m['visibility'], m['kind'], payload(m).get('Url', payload(m).get('FileName'))) for m in materials]
    if len(keys) != len(set(keys)):
        raise MaterialError('Duplicate material rows in request.')
    parent = API + RESOURCES[resource] + '/' + key
    record = client.request('GET', parent)
    actual = link_path(client, record, 'self', API + RESOURCES[resource] + '/')
    if actual != parent:
        raise MaterialError('Parent readback does not match requested resource.')
    verify_schema(client, resource, materials)
    check_duplicates(client, parent, materials)
    plan = {'version': 1, 'environment': client.environment, 'origin': client.origin,
            'parent': parent, 'resource': resource, 'materials': materials, 'created': time.time()}
    return {'plan': plan, 'sha256': digest(plan)}


def execute(client, envelope, approved_digest, journal):
    p = envelope['plan']
    if digest(p) != envelope['sha256'] or approved_digest != envelope['sha256']:
        raise MaterialError('Approval digest does not match the exact preview.')
    if p['environment'] != client.environment or p['origin'] != client.origin:
        raise MaterialError('Environment changed; prepare a new preview.')
    if not 0 <= time.time() - p['created'] <= 3600:
        raise MaterialError('Preview expired; prepare a new preview and approval.')
    # Rebuild all read-only checks, and compare normalized immutable inputs.
    request = {'resource': p['resource'], 'parentKey': p['parent'].rsplit('/', 1)[1],
               'materials': [{k: v for k, v in m.items() if k not in {'sha256', 'size'}} for m in p['materials']]}
    fresh = preview(client, request)['plan']
    if any(fresh[k] != p[k] for k in ('parent', 'resource', 'materials')):
        raise MaterialError('Approved inputs changed; new approval required.')
    journal = Path(journal)
    # One deterministic journal path per approval; CLI chooses it, not user input.
    with journal.open('x', encoding='utf-8') as log:
        def record(value):
            log.write(json.dumps(value) + '\n'); log.flush(); os.fsync(log.fileno())
        record({'approval': approved_digest, 'state': 'started'})
        for index, m in enumerate(p['materials']):
            item_path = None
            try:
                data = None
                if m['kind'] == 'file':
                    data = Path(m['value']).read_bytes()
                    if len(data) != m['size'] or hashlib.sha256(data).hexdigest() != m['sha256']:
                        raise MaterialError('File changed since approval.')
                path = p['parent'] + '/child/' + CHILDREN[m['visibility']]
                record({'row': index + 1, 'state': 'write_started'})
                result = client.request('POST', path, payload(m))
                item_path = link_path(client, result, 'self', path + '/')
                if '/' in item_path[len(path) + 1:]:
                    raise MaterialError('Unexpected material item link.')
                record({'row': index + 1, 'state': 'metadata_created', 'item': item_path})
                if result.get('ErrorStatusCode') or result.get('ErrorStatusMessage'):
                    raise MaterialError('Fusion reported an attachment processing error.')
                if data is not None:
                    enclosure = link_path(client, result, 'enclosure', item_path + '/enclosure/', 'FileContents')
                    if enclosure != item_path + '/enclosure/FileContents':
                        raise MaterialError('Unexpected file enclosure.')
                    client.request('PUT', enclosure, data, binary=True)
                readback = client.request('GET', item_path)
                if readback.get('ErrorStatusCode') or readback.get('ErrorStatusMessage'):
                    raise MaterialError('Attachment processing is not complete or returned an error.')
                if any(readback.get(k) != v for k, v in payload(m).items()):
                    raise MaterialError('Material readback does not match approval.')
                if data is not None:
                    downloaded = client.request('GET', enclosure, binary=True)
                    if hashlib.sha256(downloaded).hexdigest() != m['sha256']:
                        raise MaterialError('Uploaded content hash does not match approval.')
                record({'row': index + 1, 'state': 'verified', 'item': item_path})
            except Exception:
                record({'row': index + 1, 'state': 'unverified_do_not_replay', 'item': item_path})
                raise MaterialError(f'Material {index + 1} not verified; earlier rows may have succeeded. Inspect the journal and Fusion before any new approval.') from None
        record({'state': 'complete', 'verified': len(p['materials'])})
    return {'status': 'verified', 'materials': len(p['materials'])}


def preview_maintenance(client, request):
    from material_maintenance import preview
    return preview(client, request)


def execute_maintenance(client, envelope, approved_digest, journal):
    from material_maintenance import execute
    return execute(client, envelope, approved_digest, journal)


def reconcile_maintenance(client, envelope, journal):
    from material_maintenance import reconcile
    return reconcile(client, envelope, journal)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=['preview', 'execute', 'preview-maintenance', 'execute-maintenance', 'reconcile-maintenance'])
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--approve-sha256')
    parser.add_argument('--properties', type=Path, default=core.DEFAULT_PROPERTIES)
    parser.add_argument('--token-cache', default='auto')
    args = parser.parse_args()
    config = learning_security.checked_config(core.read_config(args.properties, token_cache=args.token_cache, open_browser=False, callback_timeout=30))
    client = Client(config)
    value = json.loads(args.input.read_text(encoding='utf-8'))
    if args.operation in {'preview', 'preview-maintenance'}:
        if not args.output:
            raise MaterialError('Preview requires a private output path.')
        result = (preview_maintenance if args.operation == 'preview-maintenance' else preview)(client, value)
        with args.output.open('x', encoding='utf-8') as stream:
            json.dump(result, stream, indent=2)
        print(json.dumps(result, indent=2))
    else:
        if not args.approve_sha256 and args.operation != 'reconcile-maintenance':
            raise MaterialError('Exact preview approval is required.')
        journal = args.input.resolve().parent / ('materials-' + digest(value['plan']) + '.attempt.jsonl')
        if args.operation == 'reconcile-maintenance':
            result = reconcile_maintenance(client, value, journal)
        else:
            result = (execute_maintenance if args.operation == 'execute-maintenance' else execute)(client, value, args.approve_sha256, journal)
        print(json.dumps(result))


if __name__ == '__main__':
    try:
        main()
    except MaterialError as exc:
        print(str(exc), file=sys.stderr)
        raise SystemExit(2)
    except (OSError, ValueError, KeyError, TypeError):
        # No raw exception strings: paths, URLs and auth output may contain secrets.
        print('Related Materials blocked or unverified. Check input, approval, live contract and attempt journal; do not replay writes.', file=sys.stderr)
        raise SystemExit(2)
