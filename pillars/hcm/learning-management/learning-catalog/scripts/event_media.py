"""Explicit Events asset stage after Draft creation; never a parent-load fallback.

Plans and journals contain file digests, not file bytes, tokens or approval.
"""
from copy import deepcopy
from dataclasses import dataclass, field
from pathlib import Path
import hashlib
import json
import re
from datetime import datetime, timezone
from urllib.parse import urlsplit

from catalog_access import fingerprint, assess_access, assess_scope, validate_envelope
from community_create_resolver import VERSION, attributes, resource

ROOT = f'/hcmRestApi/resources/{VERSION}/learningEvents'
KINDS = {'Cover Art': 'ORA_COVERART', 'Trailer': 'ORA_TRAILER'}
INLINE_LIMIT = 25 * 1024 * 1024  # Local unchunked adapter limit, not a Fusion limit.


def failure_diagnostic(error):
    """Retain correlation evidence, never headers/body containing credentials."""
    result = {'error_type': type(error).__name__, 'checked_at': datetime.now(timezone.utc).isoformat()}
    status = getattr(error, 'status_code', None)
    if type(status) is int:
        result['http_status'] = status
    allowed = {'x-oracle-dms-ecid', 'x-oracle-dms-rid', 'opc-request-id', 'date'}
    headers = getattr(error.__cause__, 'headers', {}) or {}
    result['response_headers'] = {k: str(v)[:2048] for k, v in headers.items()
                                  if k.lower() in allowed and not any(ord(c) < 32 for c in str(v))}
    try:
        body = json.loads(getattr(error, 'body', ''))
        code = body.get('errorDetails', {}).get('errorCode', '')
        if re.fullmatch(r'[A-Z0-9_:.-]{1,120}', code):
            result['message_code'] = code
    except (TypeError, ValueError, AttributeError):
        pass
    return result


def plan_file(workspace, reference, label):
    if label not in KINDS or not isinstance(reference, str):
        raise ValueError('EVT-MEDIA: select Cover Art or Trailer and a retained attachment')
    root = Path(workspace).resolve(strict=True)
    relative = Path(reference)
    if relative.is_absolute() or '..' in relative.parts:
        raise ValueError('EVT-MEDIA: attachment must remain inside its intake workspace')
    path = (root / relative).resolve(strict=True)
    if not path.is_relative_to(root) or not path.is_file():
        raise ValueError('EVT-MEDIA: attachment escaped the intake workspace')
    size = path.stat().st_size
    if not 0 < size <= INLINE_LIMIT:
        raise ValueError('EVT-MEDIA: attachment must be between 1 byte and 25 MiB')
    data = path.read_bytes()
    suffix = path.suffix.lower()
    valid = {'.png': ('image/png', data.startswith(b'\x89PNG\r\n\x1a\n')),
             '.jpg': ('image/jpeg', data.startswith(b'\xff\xd8\xff')),
             '.jpeg': ('image/jpeg', data.startswith(b'\xff\xd8\xff')),
             '.gif': ('image/gif', data[:6] in (b'GIF87a', b'GIF89a')),
             '.mp4': ('video/mp4', len(data) >= 12 and data[4:8] == b'ftyp')}
    mime, magic = valid.get(suffix, ('', False))
    if (not magic or (label == 'Trailer') != (suffix == '.mp4')
            or any(ord(c) < 32 or c in '|\\/"' for c in path.name)):
        raise ValueError('EVT-MEDIA: unsupported file type or filename')
    return {'label': label, 'type': KINDS[label], 'reference': reference,
            'filename': path.name, 'content_type': mime, 'size_bytes': size,
            'sha256': hashlib.sha256(data).hexdigest()}


def selected_plans(row, qualified):
    result = []
    for label in KINDS:
        value = row.get(label)
        if value in (None, ''):
            continue
        plans = qualified.get(label, {})
        plan = plans.get(value, {}) if isinstance(value, str) and 'reference' not in plans else plans
        if (not isinstance(value, str) or plan.get('reference') != value or plan.get('label') != label
                or plan.get('type') != KINDS[label] or not re.fullmatch('[a-f0-9]{64}', plan.get('sha256', ''))
                or not isinstance(plan.get('size_bytes'), int) or not 0 < plan['size_bytes'] <= INLINE_LIMIT):
            raise ValueError('EVT-MEDIA: current attachment plan required for ' + label)
        result.append(deepcopy(plan))
    return result


def qualify_attachments(rows, workspace, describe):
    """Retained file plans for guided or bulk rows; no bytes go into the loader."""
    root = resource(describe, 'learningEvents')
    result = {}
    for row in rows:
        for label in KINDS:
            value = row.get(label)
            if value in (None, ''):
                continue
            qualify(root)
            plan = plan_file(workspace, value, label)
            result.setdefault(label, {})[value] = plan
    return result


def qualify(root):
    assets = root.get('children', {}).get('assets', {})
    binary = assets.get('children', {}).get('assetBinaries', {})
    for node, names in ((assets, ('type', 'primary')),
                        (binary, ('DatatypeCode', 'FileName', 'Title', 'UploadedFileContentType', 'AsyncTrackerId'))):
        meta = attributes(node)
        if (not any(a.get('method') == 'POST' and not a.get('header') for a in node.get('collection', {}).get('actions', []))
                or any(meta.get(k, {}).get('updatable') is not True
                       or meta[k].get('allowChanges') not in ('always', 'inCreate') for k in names)):
            raise ValueError('EVT-MEDIA: current nested asset create contract unavailable')
        for name, item in meta.items():
            if (item.get('mandatory') and item.get('updatable') and name not in names
                    and not item.get('hasDefaultValueExpression') and item.get('defaultValue') is None):
                raise ValueError('EVT-MEDIA: additional required asset field: ' + name)
    return fingerprint({'assets': assets, 'binary': binary})


def metadata(reads):
    from event_media_client import attachment_contract
    return fingerprint({'asset': qualify(resource(reads.get(ROOT + '/describe'), 'learningEvents')),
                        'tracked_upload': attachment_contract(reads)})


def request(context, event_number, plan):
    if not re.fullmatch('[A-Za-z0-9_-]+', event_number):
        raise ValueError('EVT-MEDIA: exact Event number required')
    return {**{k: context[k] for k in ('environment', 'host', 'principal', 'runbook_ref')},
            **({'cap_number': context['cap_number']} if context.get('cap_number') else {}),
            'task': 'manage-events', 'operation': 'update', 'object_key': event_number,
            'media_operation': 'create_asset', 'media_intent': [deepcopy(plan)]}


def _parent(reads, req):
    rows = reads.pages(ROOT, {'finder': 'findByLearningItemNumber;learningItemNumber=' + req['object_key'], 'onlyData': 'false'})
    if (len(rows) != 1 or rows[0].get('learningItemNumber') != req['object_key']
            or rows[0].get('learningItemStatus') != 'ORA_DRAFT'
            or not str(rows[0].get('learningItemId', '')).isdigit()):
        raise ValueError('EVT-MEDIA: exact persisted Draft required before asset upload')
    return rows[0]


def _owner_link(row, host, name, rel, expected):
    links = row.get('links', []) + row.get('@context', {}).get('links', [])
    found = {x.get('href') for x in links if x.get('name') == name and x.get('rel') == rel}
    if len(found) != 1 or not isinstance(next(iter(found)), str):
        raise ValueError('EVT-MEDIA: exact owner resource link missing')
    link, target = urlsplit(next(iter(found))), urlsplit(host)
    if (link.scheme != 'https' or link.hostname != target.hostname or (link.port or 443) != (target.port or 443)
            or link.username or link.password or link.query or link.fragment or link.path != expected):
        raise ValueError('EVT-MEDIA: owner resource link differs from the selected Event')
    return link.path


def _assets_path(parent, req):
    return _owner_link(parent, req['host'], 'assets', 'child', ROOT + '/' + req['object_key'] + '/child/assets')


@dataclass
class Session:
    request: dict
    workspace: Path
    parent: dict
    metadata: str
    preview: dict
    binding: str
    approved: bool = False
    consumed: bool = False
    evidence: dict = field(default_factory=dict, repr=False)


def prepare(reads, req, workspace, evidence, *, cap=None, now=None):
    from event_media_client import tracker_payload
    if req.get('task') != 'manage-events' or req.get('operation') != 'update':
        raise ValueError('EVT-MEDIA: exact Event asset-update request required')
    if reads.host.rstrip('/') != req['host'].rstrip('/') or req['environment'] != reads.environment:
        raise ValueError('EVT-MEDIA: configured target differs from the request')
    access = assess_access(req, evidence, now)
    if (not validate_envelope(req, evidence, now)
            or assess_scope(req, access, cap=cap, now=now)['status'] != 'satisfied'):
        raise ValueError('EVT-MEDIA: fresh attributable Event update access and scope required')
    if len(req.get('media_intent', [])) != 1 or req.get('media_operation') != 'create_asset':
        raise ValueError('EVT-MEDIA: prepare one explicit asset addition at a time')
    plan = req['media_intent'][0]
    if plan_file(workspace, plan['reference'], plan['label']) != plan:
        raise ValueError('EVT-MEDIA: attachment changed; prepare a new preview')
    parent = _parent(reads, req)
    contract_hash = metadata(reads)
    path = _assets_path(parent, req)
    if any(a.get('type') == plan['type'] and a.get('primary') == 'Y' for a in reads.pages(path)):
        raise ValueError('EVT-MEDIA: a primary asset already exists; replacement is outside this addition workflow')
    preview = {'environment': req['environment'], 'host': req['host'], 'operator': req['principal'],
               'operation': 'create_asset', 'event_number': req['object_key'],
               'event_id': str(parent['learningItemId']), 'event_title': parent.get('learningItemTitle'),
               'method': 'POST', 'path': path, 'file': deepcopy(plan),
               'preceding_operations': [
                   {'method': 'POST', 'path': '/fscmRestApi/applcoreApi/v1/attachDocTracker',
                    'payload': tracker_payload(plan),
                    'payload_basis': 'VBCS raw array; OpenAPI items wrapper discrepancy retained'},
                   {'method': 'POST', 'path': '/fscmRestApi/applcoreApi/v1/attachUpload',
                    'content_type': 'multipart/form-data', 'fields': ['file', 'filename', 'size', 'mimetype', 'tracker', 'user'],
                    'file_sha256': plan['sha256']},
                   {'method': 'GET', 'path': '/fscmRestApi/applcoreApi/v1/attachUpload/{returnedTrackerId}',
                    'verification': 'Exact approved file size and SHA-256 before association'}],
               'payload': {'type': plan['type'], 'primary': 'Y', 'assetBinaries': [{
                   'DatatypeCode': 'FILE', 'FileName': plan['filename'], 'Title': plan['filename'],
                   'UploadedFileContentType': plan['content_type'],
                   'AsyncTrackerId': 'Exact tracker returned by the preceding approved upload'}]},
               'impact': 'Create one upload tracker, upload the exact file and associate it with this Draft. No activation, enrollment or existing asset replacement.'}
    bound = fingerprint({'request': req, 'preview': preview, 'metadata': contract_hash})
    return Session(deepcopy(req), Path(workspace), deepcopy(parent), contract_hash, preview, bound,
                   evidence=deepcopy(evidence))


def approve(session, preview_fingerprint):
    """Call only after the user approves the displayed exact immutable preview."""
    if session.consumed or fingerprint(session.preview) != preview_fingerprint:
        raise ValueError('EVT-MEDIA: approval differs from the displayed preview')
    session.approved = True


def inspect_saved(reads, req, receipt):
    """GET-only byte/metadata diagnostics; does not authorize activation."""
    plan = req['media_intent'][0]
    if any(receipt.get(k) != v for k, v in {'host': req['host'], 'event_number': req['object_key'],
            'sha256': plan['sha256']}.items()) or not str(receipt.get('asset_id', '')).isdigit():
        raise ValueError('EVT-MEDIA: receipt belongs to a different Event or file')
    parent = _parent(reads, req)
    collection = _assets_path(parent, req)
    matches = [a for a in reads.pages(collection, {'onlyData': 'false'})
               if str(a.get('assetId')) == receipt['asset_id']]
    if len(matches) != 1:
        raise ValueError('EVT-MEDIA: exact uploaded asset identity missing or ambiguous')
    asset = matches[0]
    binary_links = asset.get('links', []) + asset.get('@context', {}).get('links', [])
    hrefs = {x.get('href') for x in binary_links if x.get('name') == 'assetBinaries' and x.get('rel') == 'child'}
    if len(hrefs) != 1 or not isinstance(next(iter(hrefs)), str):
        raise ValueError('EVT-MEDIA: exact binary collection link missing')
    candidate = urlsplit(next(iter(hrefs))).path
    key = r'(?:[A-Za-z0-9_,-]|%2[cC])+'
    if not re.fullmatch(re.escape(collection) + '/' + key + r'/child/assetBinaries', candidate):
        raise ValueError('EVT-MEDIA: unexpected binary collection path')
    binary_path = _owner_link(asset, req['host'], 'assetBinaries', 'child', candidate)
    if asset.get('type') != plan['type']:
        raise ValueError('EVT-MEDIA: intended asset type differs')
    binaries = reads.pages(binary_path, {'onlyData': 'false'})
    matches = [b for b in binaries if b.get('FileName') == plan['filename']]
    if len(matches) != 1 or matches[0].get('ErrorStatusCode') not in (None, '', '0'):
        raise ValueError('EVT-MEDIA: one successful matching binary required')
    links = list({x.get('href') for x in matches[0].get('links', []) + matches[0].get('@context', {}).get('links', [])
             if x.get('rel') == 'enclosure' and x.get('name') == 'FileContents'})
    if len(links) != 1:
        raise ValueError('EVT-MEDIA: FileContents enclosure is unavailable')
    link, host = urlsplit(links[0]), urlsplit(req['host'])
    prefix = binary_path + '/'
    if (link.scheme != 'https' or link.hostname != host.hostname or (link.port or 443) != (host.port or 443)
            or link.username or link.password or link.query or link.fragment
            or not re.fullmatch(re.escape(prefix) + key + r'/enclosure/FileContents', link.path)):
        raise ValueError('EVT-MEDIA: unexpected enclosure location')
    data = reads.get(link.path, binary=True)
    if len(data) != plan['size_bytes'] or hashlib.sha256(data).hexdigest() != plan['sha256']:
        raise ValueError('EVT-MEDIA: uploaded bytes differ from the approved attachment')
    return {**receipt, 'phase': 'content_verified', 'binary_sha256': plan['sha256'],
            'actual_primary': asset.get('primary'), 'actual_type': asset.get('type'),
            'asset_number': asset.get('assetNumber')}


def verify(reads, req, receipt):
    result = inspect_saved(reads, req, receipt)
    if result['actual_primary'] != 'Y':
        raise ValueError('EVT-MEDIA: saved bytes verified but Fusion primary differs from approved Y; reconcile without replay')
    return {**result, 'phase': 'verified'}


def prepare_primary(reads, req, workspace, evidence, *, cap=None, now=None):
    """Select the exact already-uploaded non-primary asset; never replace another."""
    if (req.get('task') != 'manage-events' or req.get('operation') != 'update'
            or req.get('media_operation') != 'select_primary' or len(req.get('media_intent', [])) != 1
            or reads.host.rstrip('/') != req['host'].rstrip('/') or reads.environment != req['environment']):
        raise ValueError('EVT-MEDIA: exact primary-selection request required')
    if (not validate_envelope(req, evidence, now)
            or assess_scope(req, assess_access(req, evidence, now), cap=cap, now=now)['status'] != 'satisfied'):
        raise ValueError('EVT-MEDIA: fresh Event update access and CAP scope required')
    receipt = req.get('media_selection_receipt', {})
    saved = inspect_saved(reads, req, receipt)
    if saved['actual_primary'] != 'N':
        raise ValueError('EVT-MEDIA: expected non-primary asset changed; reconcile')
    parent = _parent(reads, req)
    collection = _assets_path(parent, req)
    rows = reads.pages(collection, {'onlyData': 'false'})
    if any(a.get('type') == saved['actual_type'] and a.get('primary') == 'Y' for a in rows):
        raise ValueError('EVT-MEDIA: another primary exists; replacement is outside this workflow')
    matches = [a for a in rows if str(a.get('assetId')) == receipt['asset_id']]
    if len(matches) != 1:
        raise ValueError('EVT-MEDIA: exact saved asset missing or ambiguous')
    row = matches[0]
    links = row.get('links', []) + row.get('@context', {}).get('links', [])
    hrefs = {x.get('href') for x in links if x.get('rel') == 'self'}
    if len(hrefs) != 1 or not isinstance(next(iter(hrefs)), str):
        raise ValueError('EVT-MEDIA: exact saved asset self link required')
    url, host = urlsplit(next(iter(hrefs))), urlsplit(req['host'])
    if (url.scheme != 'https' or url.hostname != host.hostname or (url.port or 443) != (host.port or 443)
            or url.username or url.password or url.query or url.fragment
            or not re.fullmatch(re.escape(collection) + r'/(?:[A-Za-z0-9_,-]|%2[cC])+', url.path)):
        raise ValueError('EVT-MEDIA: unsafe saved asset item')
    node = resource(reads.get(ROOT + '/describe'), 'learningEvents').get('children', {}).get('assets', {})
    attr = attributes(node).get('primary', {})
    if (attr.get('updatable') is not True or attr.get('allowChanges') != 'always'
            or not any(a.get('method') == 'PATCH' and not a.get('header') for a in node.get('item', {}).get('actions', []))):
        raise ValueError('EVT-MEDIA: current primary PATCH contract unavailable')
    from event_live_values import enabled_code
    if attr.get('lov', {}).get('childRef') != 'IsPrimaryLOVVA':
        raise ValueError('EVT-MEDIA: current primary LOV unavailable')
    enabled_code(reads, 'YES_NO', 'Y')
    preview = {'environment': req['environment'], 'host': req['host'], 'operator': req['principal'],
               'operation': 'select_primary', 'event_number': req['object_key'],
               'event_id': str(parent['learningItemId']), 'asset_id': receipt['asset_id'],
               'asset_number': saved.get('asset_number'), 'file_sha256': saved['binary_sha256'],
               'method': 'PATCH', 'path': url.path, 'before': {'primary': 'N'}, 'payload': {'primary': 'Y'},
               'headers': {'REST-Framework-Version': '9', 'Effective-Of': 'RangeMode=UPDATE'},
               'impact': 'Select the already-uploaded Cover Art/Trailer on this Draft. No file upload, replacement, activation or enrollment.'}
    meta = fingerprint(node)
    bound = fingerprint({'request': req, 'preview': preview, 'metadata': meta})
    return Session(deepcopy(req), Path(workspace), parent, meta, preview, bound, evidence=deepcopy(evidence))


def execute_primary(session, reads, client, *, journal, save, cap=None, now=None):
    req = session.request
    if (not session.approved or session.consumed or journal or client.host.rstrip('/') != req['host'].rstrip('/')
            or client.environment != req['environment']
            or fingerprint({'request': req, 'preview': session.preview, 'metadata': session.metadata}) != session.binding):
        raise ValueError('EVT-MEDIA: unused exact primary approval and empty journal required')
    fresh = prepare_primary(reads, req, session.workspace, session.evidence, cap=cap, now=now)
    if fresh.binding != session.binding or fresh.parent != session.parent:
        raise ValueError('EVT-MEDIA: primary target or contract changed; refresh approval')
    journal.update(deepcopy(req['media_selection_receipt']))
    journal.update(phase='submitting_primary', preview_fingerprint=fingerprint(session.preview),
                   primary_started_at=datetime.now(timezone.utc).isoformat())
    session.consumed = True
    save(deepcopy(journal))
    try:
        client.select_primary(session.preview['path'])
        journal['phase'] = 'primary_updated'
        save(deepcopy(journal))
        journal.update(verify(reads, req, journal))
        save(deepcopy(journal))
        return deepcopy(journal)
    except Exception as error:
        journal.update(phase='primary_unverified_do_not_replay', diagnostic=failure_diagnostic(error))
        save(deepcopy(journal))
        raise


def execute(session, reads, client, *, journal, save, now=None):
    """One attempt per tracked-upload stage; durable journal and no POST replay."""
    req = session.request
    if (not session.approved or session.consumed or journal
            or fingerprint({'request': req, 'preview': session.preview, 'metadata': session.metadata}) != session.binding):
        raise ValueError('EVT-MEDIA: current unused approval and empty submission journal required')
    if (not validate_envelope(req, session.evidence, now) or reads.host.rstrip('/') != req['host'].rstrip('/')
            or reads.environment != req['environment'] or client.host.rstrip('/') != req['host'].rstrip('/')
            or client.environment != req['environment']):
        raise ValueError('EVT-MEDIA: approval/access expired or target changed')
    plan = req['media_intent'][0]
    if plan_file(session.workspace, plan['reference'], plan['label']) != plan:
        raise ValueError('EVT-MEDIA: approved attachment changed')
    current = _parent(reads, req)
    if (current.get('learningItemId') != session.parent.get('learningItemId')
            or current.get('learningItemCatalogProfileNumber') != session.parent.get('learningItemCatalogProfileNumber')
            or metadata(reads) != session.metadata):
        raise ValueError('EVT-MEDIA: Draft identity, CAP or metadata changed')
    if any(a.get('type') == plan['type'] and a.get('primary') == 'Y' for a in reads.pages(session.preview['path'])):
        raise ValueError('EVT-MEDIA: primary asset appeared after preview; reconcile before upload')
    payload = deepcopy(session.preview['payload'])
    data = (session.workspace / plan['reference']).read_bytes()
    if len(data) != plan['size_bytes'] or hashlib.sha256(data).hexdigest() != plan['sha256']:
        raise ValueError('EVT-MEDIA: attachment changed while preparing submission')
    journal.update({'phase': 'submitting', 'stage': 'tracker', 'host': req['host'], 'event_number': req['object_key'],
                    'sha256': plan['sha256'], 'preview_fingerprint': fingerprint(session.preview),
                    'started_at': datetime.now(timezone.utc).isoformat()})
    session.consumed = True
    save(deepcopy(journal))  # Persistence failure prevents the POST.
    try:
        tracked = client.create_tracker(plan)
        trackers = tracked.get('trackers', [])
        user = tracked.get('username')
        if (not isinstance(user, str) or user.casefold() != req['principal'].casefold()
                or len(trackers) != 1 or trackers[0].get('filename') != plan['filename']
                or not re.fullmatch(r'[A-Za-z0-9_-]{1,200}', str(trackers[0].get('trackerId', '')))
                or (trackers[0].get('chunkcount') or 0) > 1):
            raise ValueError('EVT-MEDIA: tracker response differs from approved file/operator or requires chunking')
        tracker = str(trackers[0]['trackerId'])
        journal.update({'phase': 'tracker_created', 'tracker_id': tracker, 'stage': 'upload'})
        save(deepcopy(journal))
        client.upload_tracked_file(plan, data, tracker, user)
        journal['phase'] = 'file_uploaded'
        save(deepcopy(journal))
        downloaded = client.download_tracker(tracker)
        if len(downloaded) != plan['size_bytes'] or hashlib.sha256(downloaded).hexdigest() != plan['sha256']:
            raise ValueError('EVT-MEDIA: tracked upload bytes differ; do not associate')
        payload['assetBinaries'][0]['AsyncTrackerId'] = tracker
        journal.update({'phase': 'submitting', 'stage': 'asset'})
        save(deepcopy(journal))
        response = client.create_asset(session.preview['path'], payload)
        if not str(response.get('assetId', '')).isdigit():
            raise ValueError('EVT-MEDIA: response has no asset identity; reconcile, never replay')
        journal.update({'phase': 'uploaded', 'asset_id': str(response['assetId'])})
        save(deepcopy(journal))
    except Exception as error:
        journal['phase'] = 'unknown'
        journal['diagnostic'] = failure_diagnostic(error)
        save(deepcopy(journal))
        raise
    # Read failures preserve the uploaded phase and identity for GET-only resume.
    try:
        journal.update(verify(reads, req, journal))
    except Exception as error:
        journal['verification_error'] = failure_diagnostic(error)
        save(deepcopy(journal))
        raise
    save(deepcopy(journal))
    return deepcopy(journal)


def require_verified(reads, context, event_number, plans, receipts):
    """Fresh byte readback is required before activation of a media-bearing Event."""
    for plan in plans:
        candidates = [x for x in receipts if x.get('sha256') == plan['sha256'] and x.get('phase') == 'verified']
        if len(candidates) != 1:
            raise ValueError('EVT-MEDIA: every retained attachment must be verified before activation')
        verify(reads, request(context, event_number, plan), candidates[0])


def reconcile(reads, req, journal):
    """GET-only recovery after an uncertain POST; absence never permits replay."""
    if journal.get('phase') not in ('submitting', 'unknown', 'uploaded', 'verified'):
        raise ValueError('EVT-MEDIA: an existing submission journal is required')
    if journal.get('asset_id'):
        return verify(reads, req, journal)
    plan = req['media_intent'][0]
    rows = reads.pages(_assets_path(_parent(reads, req), req), {'onlyData': 'false'})
    candidates = [x for x in rows if x.get('type') == plan['type'] and x.get('primary') == 'Y']
    if len(candidates) != 1 or not str(candidates[0].get('assetId', '')).isdigit():
        raise ValueError('EVT-MEDIA: uncertain asset is missing or ambiguous; do not replay the POST')
    return verify(reads, req, {**journal, 'asset_id': str(candidates[0]['assetId'])})
