"""Fixed Events tracked upload and association using Core OAuth and transport."""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

import json
from pathlib import Path
import re
import uuid
import urllib.request
import urllib.error
from urllib.parse import urlsplit

TRACKER = '/fscmRestApi/applcoreApi/v1/attachDocTracker'
UPLOAD = '/fscmRestApi/applcoreApi/v1/attachUpload'


def tracker_payload(plan):
    """VBCS uses a raw array; the OpenAPI items wrapper is not the wire shape.

    Same convention as Learning Common attachment_upload.py. Do not try both
    shapes after a failure: each registration is a separately approved attempt.
    """
    return [{'filename': plan['filename'], 'size': plan['size_bytes'],
             'mimetype': plan['content_type']}]


def attachment_contract(reads):
    """Qualify the exact services advertised by the deployed Event UI."""
    from catalog_access import fingerprint
    documents = [reads.get(path + '/describe') for path in (TRACKER, UPLOAD)]
    host = urlsplit(reads.host)
    for document in documents:
        servers = document.get('servers', [])
        if len(servers) != 1:
            raise ValueError('EVT-MEDIA: ambiguous attachment service server')
        server = urlsplit(servers[0]['url'])
        if (server.scheme != 'https' or server.hostname != host.hostname
                or (server.port or 443) != (host.port or 443)
                or server.path != '/fscmRestApi/applcoreApi/v1' or server.query or server.fragment):
            raise ValueError('EVT-MEDIA: attachment service target differs')
    tracker, upload = documents
    if (tracker.get('paths', {}).get('/attachDocTracker', {}).get('post', {}).get('operationId') != 'createTracker'
            or upload.get('paths', {}).get('/attachUpload', {}).get('post', {}).get('operationId') != 'uploadFile'
            or upload.get('paths', {}).get('/attachUpload/{trackerId}', {}).get('get', {}).get('operationId') != 'downloadFile'):
        raise ValueError('EVT-MEDIA: tracked attachment operations unavailable')
    schemas = tracker.get('components', {}).get('schemas', {})
    if not {'filename', 'size', 'mimetype'} <= set(schemas.get('DocTrackerRequest', {}).get('required', [])):
        raise ValueError('EVT-MEDIA: tracker request contract changed')
    form = upload['paths']['/attachUpload']['post'].get('requestBody', {}).get('content', {}).get('multipart/form-data', {}).get('schema', {})
    if not {'file', 'filename', 'size', 'mimetype', 'tracker', 'user'} <= set(form.get('properties', {})):
        raise ValueError('EVT-MEDIA: tracked multipart fields unavailable')
    return fingerprint(documents)


def multipart(plan, data, tracker, user):
    if (not re.fullmatch(r'[A-Za-z0-9_-]{1,200}', tracker)
            or any(c in plan['filename'] for c in '\r\n"')
            or not user or any(c in user for c in '\r\n')):
        raise ValueError('EVT-MEDIA: unsafe tracked upload fields')
    boundary = '----EventsAttachment' + uuid.uuid4().hex
    parts = []
    fields = {'filename': plan['filename'], 'size': str(len(data)), 'mimetype': plan['content_type'],
              'tracker': tracker, 'user': user}
    for name, value in fields.items():
        parts.extend([('--' + boundary).encode(),
                      ('Content-Disposition: form-data; name="' + name + '"').encode(), b'', value.encode('utf-8')])
    parts.extend([('--' + boundary).encode(),
                  ('Content-Disposition: form-data; name="file"; filename="' + plan['filename'] + '"').encode('utf-8'),
                  ('Content-Type: ' + plan['content_type']).encode('ascii'), b'', data,
                  ('--' + boundary + '--').encode(), b''])
    return b'\r\n'.join(parts), 'multipart/form-data; boundary=' + boundary


class EventMediaClient:
    def __init__(self, properties, *, token_cache='auto', open_browser=True, timeout=90):
        from community_create_handoff import shared
        self.core = shared('event_media_core_rest', 'core/fusion-api/rest-api-client/scripts/rest_client_common.py')
        self.props = learning_security.checked_properties(self.core.read_properties(Path(properties)))
        self.environment = self.props['environment']
        base = urlsplit(self.props['restBaseUrl'])
        self.host = base.scheme + '://' + base.netloc
        self.token_cache, self.open_browser, self.timeout = token_cache, open_browser, timeout
        self._token = None

    def authenticate(self):
        self._token = self.core.get_access_token(self.props, token_cache=self.token_cache,
                                                 open_browser=self.open_browser)

    def create_asset(self, path, payload):
        if not re.fullmatch(r'/hcmRestApi/resources/11\.13\.18\.05/learningEvents/[A-Za-z0-9_-]+/child/assets', path):
            raise ValueError('EVT-MEDIA: only the exact persisted Event asset collection is supported')
        if set(payload) != {'type', 'primary', 'assetBinaries'} or payload['type'] not in ('ORA_COVERART', 'ORA_TRAILER'):
            raise ValueError('EVT-MEDIA: unsupported asset payload')
        if (len(payload['assetBinaries']) != 1 or 'FileContents' in payload['assetBinaries'][0]
                or not payload['assetBinaries'][0].get('AsyncTrackerId')):
            raise ValueError('EVT-MEDIA: Event assets require a tracked upload, not inline FileContents')
        if self._token is None:
            raise ValueError('EVT-MEDIA: authenticate before approving/submitting an upload')
        url = self.core.rest_url(self.core.request_context(self.props), path)
        body, _, status = self.core.request_bytes(self.props, url, method='POST',
            access_token=self._token, headers={'REST-Framework-Version': '9'},
            json_body=payload, timeout=self.timeout)
        if status != 201:
            raise ValueError('EVT-MEDIA: unexpected create status; reconcile before another write')
        result = json.loads(body)
        if not isinstance(result, dict):
            raise ValueError('EVT-MEDIA: invalid create response; reconcile before another write')
        return result

    def create_tracker(self, plan):
        if self._token is None:
            raise ValueError('EVT-MEDIA: authenticate before submitting')
        url = self.core.rest_url(self.core.request_context(self.props), TRACKER)
        body, _, status = self.core.request_bytes(self.props, url, method='POST', access_token=self._token,
            headers={}, json_body=tracker_payload(plan), timeout=self.timeout)
        if status != 200:
            raise ValueError('EVT-MEDIA: unexpected tracker response; reconcile without replay')
        return json.loads(body)

    def select_primary(self, path):
        key = r'(?:[A-Za-z0-9_,-]|%2[cC])+'
        if not re.fullmatch(r'/hcmRestApi/resources/11\.13\.18\.05/learningEvents/[A-Za-z0-9_-]+/child/assets/' + key, path):
            raise ValueError('EVT-MEDIA: exact returned asset item required')
        if self._token is None:
            raise ValueError('EVT-MEDIA: authenticate before selecting primary')
        url = self.core.rest_url(self.core.request_context(self.props), path)
        body, _, status = self.core.request_bytes(self.props, url, method='PATCH', access_token=self._token,
            headers={'REST-Framework-Version': '9', 'Effective-Of': 'RangeMode=UPDATE'},
            json_body={'primary': 'Y'}, timeout=self.timeout)
        if status != 200 or not isinstance(result := json.loads(body), dict):
            raise ValueError('EVT-MEDIA: uncertain primary update; reconcile without replay')
        return result

    def upload_tracked_file(self, plan, data, tracker, user):
        if self._token is None:
            raise ValueError('EVT-MEDIA: authenticate before submitting')
        body, mime = multipart(plan, data, tracker, user)
        url = self.core.rest_url(self.core.request_context(self.props), UPLOAD)
        request = urllib.request.Request(url, data=body, method='POST', headers={
            'Authorization': 'Bearer ' + self._token, 'Content-Type': mime, 'Accept': 'application/json'})
        # Existing Core origin/TLS/redirect/proxy transport; no retries.
        try:
            with self.core.authorized_urlopen(self.props, request, timeout=self.timeout, access_token=self._token) as response:
                content, status = response.read(), response.status
        except urllib.error.HTTPError as error:
            raise self.core.FusionHttpError(error.code, url, error.read().decode('utf-8', errors='replace')) from error
        if status != 200 or not isinstance(json.loads(content), dict):
            raise ValueError('EVT-MEDIA: uncertain multipart response; reconcile without replay')

    def download_tracker(self, tracker):
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,200}', tracker) or self._token is None:
            raise ValueError('EVT-MEDIA: exact tracker and authenticated session required')
        url = self.core.rest_url(self.core.request_context(self.props), UPLOAD + '/' + tracker)
        content, _, status = self.core.request_bytes(self.props, url, method='GET', access_token=self._token,
            headers={'Accept': 'application/octet-stream'}, json_body=None, timeout=self.timeout)
        if status != 200:
            raise ValueError('EVT-MEDIA: tracked file download failed')
        return content
