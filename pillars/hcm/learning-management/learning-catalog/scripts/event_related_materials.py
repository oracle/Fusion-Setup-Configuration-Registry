"""Events-only, approval-bound Related Materials additions on verified Drafts.

Reuse Resources' metadata-create/enclosure-PUT pattern, not its resource paths.
No parent writes, automatic retries, URL fetching, overwrite or deletion.
"""
from copy import deepcopy
from dataclasses import dataclass
from pathlib import Path
import hashlib
import re
from urllib.parse import urlsplit, parse_qs

from catalog_access import fingerprint, assess_access, assess_scope, validate_envelope
from community_create_resolver import resource, attributes, resolve_lookup
from event_media import ROOT, _parent, _owner_link, failure_diagnostic

CHILD = 'relatedMaterials'
BINARY = 'relatedMaterialsBinaries'
LIMIT = 25 * 1024 * 1024  # Local guard; not a certified Fusion limit.


def retain(workspace, supplied):
    """Normalize one explicit visibility and file/URL without following URLs."""
    if (set(supplied) - {'kind', 'value', 'visibility', 'title', 'description'}
            or not isinstance(supplied.get('visibility'), str) or not supplied['visibility'].strip()):
        raise ValueError('EVT-MATERIAL: explicit visibility selection required')
    result = deepcopy(supplied)
    value = result.get('value')
    if not isinstance(value, str) or not value:
        raise ValueError('EVT-MATERIAL: attachment reference or URL required')
    if any(k in result and not isinstance(result[k], str) for k in ('title', 'description')):
        raise ValueError('EVT-MATERIAL: title and description must be text')
    if result.get('kind') == 'url':
        target = urlsplit(value)
        if (target.scheme not in ('http', 'https') or not target.hostname or target.username
                or target.password or '\\' in value or any(c.isspace() or ord(c) < 32 for c in value)):
            raise ValueError('EVT-MATERIAL: valid HTTP(S) URL without credentials required')
        target.port  # Validate malformed ports without fetching the URL.
    elif result.get('kind') == 'file':
        root = Path(workspace).resolve(strict=True)
        relative = Path(value)
        path = (root / relative).resolve(strict=True)
        if (relative.is_absolute() or '..' in relative.parts or not path.is_relative_to(root)
                or not path.is_file() or not 0 < path.stat().st_size <= LIMIT
                or any(ord(c) < 32 or c in '"|\\/' for c in path.name)):
            raise ValueError('EVT-MATERIAL: retained regular file within workspace, at most 25 MiB required')
        data = path.read_bytes()
        result.update(filename=path.name, size_bytes=len(data), sha256=hashlib.sha256(data).hexdigest())
    else:
        raise ValueError('EVT-MATERIAL: choose file or url')
    return result


def request(context, event_number, material):
    if not re.fullmatch('[A-Za-z0-9_-]+', event_number):
        raise ValueError('EVT-MATERIAL: exact Event number required')
    return {**{k: context[k] for k in ('environment', 'host', 'principal', 'runbook_ref')},
            **({'cap_number': context['cap_number']} if context.get('cap_number') else {}),
            'task': 'manage-events', 'operation': 'update', 'object_key': event_number,
            'material_operation': 'create_material', 'material_intent': [deepcopy(material)]}


def payload(plan):
    binary = {'DatatypeCode': 'FILE' if plan['kind'] == 'file' else 'WEB_PAGE'}
    binary['FileName' if plan['kind'] == 'file' else 'Url'] = plan.get('filename', plan['value'])
    for source, target in (('title', 'Title'), ('description', 'Description')):
        if source in plan:
            binary[target] = plan[source]
    return {'visibility': plan['visibility'], BINARY: [binary]}


def _link(row, host, name, rel, prefix):
    links = row.get('links', []) + row.get('@context', {}).get('links', [])
    matches = {x.get('href') for x in links if x.get('name') == name and x.get('rel') == rel}
    if len(matches) != 1 or not isinstance(next(iter(matches)), str):
        raise ValueError('EVT-MATERIAL: missing or ambiguous owner link')
    path = urlsplit(next(iter(matches))).path
    suffix = path[len(prefix):] if path.startswith(prefix) else ''
    if not re.fullmatch(r'[A-Za-z0-9_,%-]+', suffix) or re.search(r'%(?!2[cC])', suffix):
        raise ValueError('EVT-MATERIAL: unsafe or unrelated owner item')
    return _owner_link(row, host, name, rel, path)


def _metadata(reads, plan, now=None):
    node = resource(reads.get(ROOT + '/describe'), 'learningEvents')['children'].get(CHILD, {})
    binary = node.get('children', {}).get(BINARY, {})
    for current, values in ((node, {'visibility': plan['visibility']}), (binary, payload(plan)[BINARY][0])):
        if not {'GET', 'POST'} <= {a.get('method') for a in current.get('collection', {}).get('actions', [])}:
            raise ValueError('EVT-MATERIAL: current nested create/read contract unavailable')
        meta = attributes(current)
        for key, value in values.items():
            attr = meta.get(key, {})
            if (attr.get('updatable') is not True or attr.get('allowChanges') not in ('always', 'inCreate')
                    or attr.get('maxLength') and len(value) > int(attr['maxLength'])):
                raise ValueError('EVT-MATERIAL: unqualified attribute ' + key)
        if any(a.get('mandatory') and a.get('updatable') and a.get('allowChanges') in ('always', 'inCreate')
               and k not in values and not a.get('hasDefaultValueExpression') and a.get('defaultValue') is None
               for k, a in meta.items()):
            raise ValueError('EVT-MATERIAL: additional required create fields')
    if plan['kind'] == 'file' and not {'GET', 'PUT'} <= {
            a.get('method') for a in attributes(binary).get('FileContents', {}).get('actions', [])}:
        raise ValueError('EVT-MATERIAL: file enclosure transfer/readback unavailable')
    accessor = attributes(node).get('visibility', {}).get('lov', {}).get('childRef')
    links = [x for x in node.get('item', {}).get('links', []) if x.get('rel') == 'lov' and x.get('name') == accessor]
    if len(links) != 1:
        raise ValueError('EVT-MATERIAL: consuming visibility LOV required')
    target, host = urlsplit(links[0]['href']), urlsplit(reads.host)
    if (target.scheme != 'https' or target.hostname != host.hostname or (target.port or 443) != (host.port or 443)
            or target.username or target.password or target.fragment
            or target.path != '/fscmRestApi/resources/11.13.18.05/commonLookupsLOV'
            or parse_qs(target.query) != {'finder': ['LookupTypeFinder;LookupType=ORA_WLF_LRN_ATTACH_VISIBILITY']}):
        raise ValueError('EVT-MATERIAL: unexpected visibility owner')
    # Consuming LOV omits EnabledFlag in previously observed target; use the existing Events owner
    # collector to join current enabled/effective definitions, never assume Y.
    from event_live_values import enabled_code
    enabled_code(reads, 'ORA_WLF_LRN_ATTACH_VISIBILITY', plan['visibility'])
    return fingerprint(node)


@dataclass
class Session:
    request: dict
    workspace: Path
    evidence: dict
    parent: dict
    metadata: str
    preview: dict
    binding: str
    approved: bool = False
    consumed: bool = False


def prepare(reads, req, workspace, evidence, *, cap=None, now=None):
    if (req.get('task') != 'manage-events' or req.get('operation') != 'update'
            or req.get('material_operation') != 'create_material' or len(req.get('material_intent', [])) != 1
            or reads.host.rstrip('/') != req['host'].rstrip('/') or reads.environment != req['environment']):
        raise ValueError('EVT-MATERIAL: one Event material addition on the exact target required')
    if (not validate_envelope(req, evidence, now)
            or assess_scope(req, assess_access(req, evidence, now), cap=cap, now=now)['status'] != 'satisfied'):
        raise ValueError('EVT-MATERIAL: fresh Event update access and CAP scope required')
    plan = req['material_intent'][0]
    raw = {k: v for k, v in plan.items() if k not in ('filename', 'size_bytes', 'sha256')}
    if retain(workspace, raw) != plan:
        raise ValueError('EVT-MATERIAL: retained file changed')
    parent = _parent(reads, req)
    meta = _metadata(reads, plan, now)
    path = ROOT + '/' + req['object_key'] + '/child/' + CHILD
    _owner_link(parent, req['host'], CHILD, 'child', path)
    expected = payload(plan)[BINARY][0]
    key = 'FileName' if plan['kind'] == 'file' else 'Url'
    for row in reads.pages(path):
        owner = _link(row, req['host'], 'self', 'self', path + '/')
        child = owner + '/child/' + BINARY
        _owner_link(row, req['host'], BINARY, 'child', child)
        if any(b.get(key) == expected[key] for b in reads.pages(child)):
            raise ValueError('EVT-MATERIAL: duplicate filename or URL; reconcile before creating')
    preview = {'environment': req['environment'], 'host': req['host'], 'operator': req['principal'],
               'operation': 'create_material', 'event_number': req['object_key'],
               'event_id': str(parent['learningItemId']), 'event_title': parent.get('learningItemTitle'),
               'method': 'POST', 'path': path, 'payload': payload(plan), 'material': deepcopy(plan),
               'following_operations': (['PUT exact returned FileContents enclosure with approved bytes',
                                         'GET material metadata and FileContents; verify length/SHA-256']
                                        if plan['kind'] == 'file' else ['GET material metadata; verify exact URL; do not fetch URL']),
               'impact': 'Add one material with the selected visibility to this Draft. No enrollment, activation, replacement or notifications.'}
    bound = fingerprint({'request': req, 'preview': preview, 'metadata': meta})
    return Session(deepcopy(req), Path(workspace), deepcopy(evidence), parent, meta, preview, bound)


def approve(session, preview_fingerprint):
    if session.consumed or preview_fingerprint != fingerprint(session.preview):
        raise ValueError('EVT-MATERIAL: approval differs from exact preview')
    session.approved = True


def verify(reads, req, journal):
    plan = req['material_intent'][0]
    if (journal.get('host') != req['host'] or journal.get('event_number') != req['object_key']
            or journal.get('intent_fingerprint') != fingerprint(plan)):
        raise ValueError('EVT-MATERIAL: receipt belongs to a different target or material')
    prefix = ROOT + '/' + req['object_key'] + '/child/' + CHILD + '/'
    item = journal.get('item', '')
    if not item.startswith(prefix) or not re.fullmatch(r'[A-Za-z0-9_,%-]+', item[len(prefix):]) or re.search(r'%(?!2[cC])', item):
        raise ValueError('EVT-MATERIAL: exact returned owner identity required; never replay')
    row = reads.get(item)
    _owner_link(row, req['host'], 'self', 'self', item)
    if row.get('visibility') != plan['visibility']:
        raise ValueError('EVT-MATERIAL: visibility differs')
    child = item + '/child/' + BINARY
    _owner_link(row, req['host'], BINARY, 'child', child)
    binaries = reads.pages(child)
    expected = payload(plan)[BINARY][0]
    if len(binaries) != 1 or any(binaries[0].get(k) != v for k, v in expected.items()):
        raise ValueError('EVT-MATERIAL: material metadata differs or is ambiguous')
    binary = binaries[0]
    if binary.get('ErrorStatusCode') or binary.get('ErrorStatusMessage'):
        raise ValueError('EVT-MATERIAL: attachment processing pending or failed')
    if plan['kind'] == 'file':
        binary_path = _link(binary, req['host'], 'self', 'self', child + '/')
        enclosure = binary_path + '/enclosure/FileContents'
        _owner_link(binary, req['host'], 'FileContents', 'enclosure', enclosure)
        data = reads.get(enclosure, binary=True)
        if len(data) != plan['size_bytes'] or hashlib.sha256(data).hexdigest() != plan['sha256']:
            raise ValueError('EVT-MATERIAL: uploaded bytes differ')
    return {**deepcopy(journal), 'phase': 'verified'}


def execute(session, reads, client, *, journal, save, cap=None, now=None):
    req = session.request
    if (not session.approved or session.consumed or journal
            or client.host.rstrip('/') != req['host'].rstrip('/') or client.environment != req['environment']
            or fingerprint({'request': req, 'preview': session.preview, 'metadata': session.metadata}) != session.binding):
        raise ValueError('EVT-MATERIAL: unused exact approval and empty durable journal required')
    fresh = prepare(reads, req, session.workspace, session.evidence, cap=cap, now=now)
    if fresh.binding != session.binding or fresh.parent != session.parent:
        raise ValueError('EVT-MATERIAL: parent or contract changed; refresh approval')
    plan = req['material_intent'][0]
    data = (session.workspace / plan['value']).read_bytes() if plan['kind'] == 'file' else None
    if data is not None and (len(data) != plan['size_bytes'] or hashlib.sha256(data).hexdigest() != plan['sha256']):
        raise ValueError('EVT-MATERIAL: file changed before write')
    session.consumed = True
    journal.update(phase='submitting', stage='material', host=req['host'], event_number=req['object_key'],
                   intent_fingerprint=fingerprint(plan), preview_fingerprint=fingerprint(session.preview))
    save(deepcopy(journal))  # Durable before POST; failure prevents dispatch.
    try:
        response = client.create_material(session.preview['path'], session.preview['payload'])
        item = _link(response, req['host'], 'self', 'self', session.preview['path'] + '/')
        journal.update(phase='created', item=item)
        save(deepcopy(journal))
        if response.get('ErrorStatusCode') or response.get('ErrorStatusMessage'):
            raise ValueError('EVT-MATERIAL: Fusion reported a material processing error')
        if data is not None:
            child = item + '/child/' + BINARY
            _owner_link(response, req['host'], BINARY, 'child', child)
            binaries = reads.pages(child)
            if len(binaries) != 1:
                raise ValueError('EVT-MATERIAL: exact created binary required')
            if binaries[0].get('ErrorStatusCode') or binaries[0].get('ErrorStatusMessage'):
                raise ValueError('EVT-MATERIAL: binary processing pending or failed')
            binary_path = _link(binaries[0], req['host'], 'self', 'self', child + '/')
            enclosure = binary_path + '/enclosure/FileContents'
            _owner_link(binaries[0], req['host'], 'FileContents', 'enclosure', enclosure)
            journal.update(phase='submitting', stage='file', enclosure=enclosure)
            save(deepcopy(journal))
            client.put_material(enclosure, data)
        journal['phase'] = 'uploaded'
        save(deepcopy(journal))
        journal.update(verify(reads, req, journal))
        save(deepcopy(journal))
        return deepcopy(journal)
    except Exception as error:
        journal.update(phase='unverified_do_not_replay', diagnostic=failure_diagnostic(error))
        save(deepcopy(journal))
        raise


def require_verified(reads, context, event_number, plans, receipts):
    for plan in plans:
        req = request(context, event_number, plan)
        matches = [r for r in receipts if r.get('intent_fingerprint') == fingerprint(plan) and r.get('phase') == 'verified']
        if len(matches) != 1:
            raise ValueError('EVT-MATERIAL: every retained material must be verified before activation')
        verify(reads, req, matches[0])
