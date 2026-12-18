"""Fixed Events Related Materials writes using unchanged Core transport."""
import json
import re
import urllib.request
import urllib.error
from event_media_client import EventMediaClient

COLLECTION = r'/hcmRestApi/resources/11\.13\.18\.05/learningEvents/[A-Za-z0-9_-]+/child/relatedMaterials'
KEY = r'(?:[A-Za-z0-9_,-]|%2[cC])+'


class EventMaterialClient(EventMediaClient):
    def create_material(self, path, payload):
        if (not re.fullmatch(COLLECTION, path) or set(payload) != {'visibility', 'relatedMaterialsBinaries'}
                or len(payload['relatedMaterialsBinaries']) != 1 or not payload['visibility']):
            raise ValueError('EVT-MATERIAL: exact Event material collection/payload required')
        binary = payload['relatedMaterialsBinaries'][0]
        if (set(binary) - {'DatatypeCode', 'FileName', 'Url', 'Title', 'Description'}
                or binary.get('DatatypeCode') not in ('FILE', 'WEB_PAGE')
                or (binary.get('DatatypeCode') == 'FILE') != ('FileName' in binary)
                or (binary.get('DatatypeCode') == 'WEB_PAGE') != ('Url' in binary)):
            raise ValueError('EVT-MATERIAL: file metadata or URL required; no inline bytes')
        if self._token is None:
            raise ValueError('EVT-MATERIAL: authenticate before preview approval')
        url = self.core.rest_url(self.core.request_context(self.props), path)
        body, _, status = self.core.request_bytes(self.props, url, method='POST', access_token=self._token,
            headers={'REST-Framework-Version': '9'}, json_body=payload, timeout=self.timeout)
        if status != 201 or not isinstance(result := json.loads(body), dict):
            raise ValueError('EVT-MATERIAL: uncertain create result; reconcile without replay')
        return result

    def put_material(self, path, data):
        pattern = COLLECTION + '/' + KEY + '/child/relatedMaterialsBinaries/' + KEY + '/enclosure/FileContents'
        if not re.fullmatch(pattern, path) or not isinstance(data, bytes) or self._token is None:
            raise ValueError('EVT-MATERIAL: authenticated exact returned enclosure and bytes required')
        url = self.core.rest_url(self.core.request_context(self.props), path)
        request = urllib.request.Request(url, data=data, method='PUT', headers={
            'Authorization': 'Bearer ' + self._token, 'Content-Type': 'application/octet-stream',
            'Accept': 'application/json', 'REST-Framework-Version': '9'})
        try:
            with self.core.authorized_urlopen(self.props, request, timeout=self.timeout, access_token=self._token) as response:
                response.read()
                if response.status not in (200, 204):
                    raise ValueError('EVT-MATERIAL: uncertain file result; reconcile without replay')
        except urllib.error.HTTPError as error:
            raise self.core.FusionHttpError(error.code, url, error.read().decode('utf-8', errors='replace')) from error
