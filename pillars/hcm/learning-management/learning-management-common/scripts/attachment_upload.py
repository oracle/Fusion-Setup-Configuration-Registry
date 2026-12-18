"""VBCS deferred attachment upload; no automatic write retries.

Plan first. Execution requires approval of that exact plan digest. Core OAuth
owns authentication and origin checks. No SPL record is created by this helper.
"""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

import argparse
from copy import deepcopy
import codecs
from datetime import datetime, timezone
import hashlib
from http.client import responses as http_responses
import json
import math
import os
import re
from pathlib import Path
import sys
import urllib.parse
import urllib.error
import urllib.request
import uuid

REPO = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(REPO / 'core/auth/fusion-oauth-authentication/scripts'))
import fusion_auth as auth

BASE = '/fscmRestApi/applcoreApi/v1'
CHUNK_SIZE = 2097152
# Stable receipt protocol: retain existing POC receipts and approved plans.
SOURCE = 'core.attachment_upload_poc.v1'
MAX_FILE_SIZE = 2_000_000_000
MAX_SERVER_CHUNK_SIZE = 256 * 1024 * 1024
SINGLE_FILE_CONTRACT = 'applcore.attachUpload.multipart.v1'
MIME_TYPES = {'.txt': 'text/plain', '.csv': 'text/csv', '.mp4': 'video/mp4', '.pdf': 'application/pdf', '.zip': 'application/zip',
    '.pptx': 'application/vnd.openxmlformats-officedocument.presentationml.presentation',
    '.ppsx': 'application/vnd.openxmlformats-officedocument.presentationml.slideshow'}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def file_identity(path):
    path = Path(path)
    if path.is_symlink() or not path.is_absolute() or not path.is_file():
        raise ValueError('A regular absolute source file is required')
    if path.suffix.lower() not in MIME_TYPES or any(c in path.name for c in '\r\n"\\|'):
        raise ValueError('Supported attachment extension and safe filename required')
    size = path.stat().st_size
    if not 0 < size <= MAX_FILE_SIZE:
        raise ValueError('Source must be nonempty and at most 2 GB (local guard, not a verified server limit)')
    sha = hashlib.sha256()
    with path.open('rb') as stream:
        header = stream.read(12)
        extension = path.suffix.lower()
        if (extension == '.mp4' and header[4:8] != b'ftyp'
                or extension == '.pdf' and not header.startswith(b'%PDF-')
                or extension in ('.zip', '.pptx', '.ppsx') and not header.startswith(b'PK\x03\x04')):
            raise ValueError('Attachment signature differs from extension')
        stream.seek(0)
        if extension == '.csv':
            # Transfer guard only. The calling pillar owns headers, identifiers
            # and native-list semantics; this does not validate membership.
            data = stream.read(1_048_577)
            if len(data) > 1_048_576 or any(b not in (10, 13) and not 32 <= b <= 126 for b in data):
                raise ValueError('CSV transfer requires ASCII text at most 1 MiB; qualify other encodings separately')
            stream.seek(0)
        decoder = codecs.getincrementaldecoder('utf-8-sig')() if extension in ('.txt', '.csv') else None
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            if decoder is not None:
                try:
                    text = decoder.decode(block)
                except UnicodeError as error:
                    raise ValueError('Text attachments must be UTF-8.') from error
                if any(ord(c) < 32 and c not in '\r\n\t' for c in text):
                    raise ValueError('Text attachments must not contain binary control characters.')
            sha.update(block)
        if decoder is not None:
            try:
                decoder.decode(b'', final=True)
            except UnicodeError as error:
                raise ValueError('Text attachments must be complete UTF-8.') from error
    return {'path': str(path), 'filename': path.name, 'length': size,
            'sha256': sha.hexdigest(), 'mime': MIME_TYPES[path.suffix.lower()]}


def single_file_contract(metadata):
    """Qualify the distinct whole-file endpoint from current Describe metadata."""
    operation = metadata.get('paths', {}).get('/attachUpload', {}).get('post', {})
    schema = operation.get('requestBody', {}).get('content', {}).get('multipart/form-data', {}).get('schema', {})
    properties = schema.get('properties', {})
    fields = ('filename', 'size', 'mimetype', 'tracker', 'user')
    if (operation.get('operationId') != 'uploadFile'
            or properties.get('file', {}).get('type') != 'string'
            or properties.get('file', {}).get('format') != 'binary'
            or any(properties.get(name, {}).get('type') != 'string' for name in fields)
            or set(schema.get('required', [])) - {'file', *fields}):
        raise ValueError('Current whole-file multipart upload metadata required')
    return {'source': SINGLE_FILE_CONTRACT, 'endpoint': BASE + '/attachUpload',
            'file_field': 'file', 'fields': list(fields), 'metadata_sha256': digest(metadata)}


def plan(path, environment, host, tracker_metadata, upload_metadata, *, completion_policy='download_sha256'):
    if completion_policy not in ('download_sha256', 'server_acknowledgement'):
        raise ValueError('Unknown attachment completion policy')
    # Verify the selected live service, operations, and binary request shape.
    auth.require_authorized_rest_url(auth.request_context(
        learning_security.checked_properties(auth.read_properties(REPO / 'core/auth/fusionEnv.properties'))), host + BASE + '/attachDocTracker/describe')
    for doc in (tracker_metadata, upload_metadata):
        for server in doc.get('servers', []):
            if urllib.parse.urlsplit(server['url']).hostname != urllib.parse.urlsplit(host).hostname:
                raise ValueError('Describe target differs from selected environment')
    if tracker_metadata['paths']['/attachDocTracker']['post']['operationId'] != 'createTracker':
        raise ValueError('Current tracker create metadata required')
    operations = [('/attachUpload/{trackerId}/c/{chunkNum}', 'post', 'uploadChunk'),
                  ('/attachUpload/{trackerId}/cr', 'post', 'reassembleChunks')]
    if completion_policy == 'download_sha256':
        operations.append(('/attachUpload/{trackerId}', 'get', 'downloadFile'))
    for path_key, verb, operation in operations:
        if upload_metadata['paths'][path_key][verb]['operationId'] != operation:
            raise ValueError('Current attachment operation metadata required')
    file = file_identity(path)
    # Draft attachments use this route even when the entire file fits in one
    # chunk. Keep the requested geometry within the source's byte length.
    chunk_size = min(CHUNK_SIZE, file['length'])
    count = math.ceil(file['length'] / chunk_size)
    prepared = {'source': SOURCE, 'environment': environment, 'host': host.rstrip('/'), 'file': file,
            'chunk_size': chunk_size, 'chunk_count': count,
            'chunk_geometry': 'server_selected', 'max_chunk_size': MAX_SERVER_CHUNK_SIZE,
            'tracker_metadata_sha256': digest(tracker_metadata), 'upload_metadata_sha256': digest(upload_metadata),
            'tracker_payload': [{'filename': file['filename'], 'mimetype': file['mime'], 'size': file['length'],
                                 'chunkcount': count, 'chunksize': chunk_size}],
            'tracker_payload_basis': 'Inspected VBCS component array; OpenAPI items wrapper discrepancy retained',
            'chunk_offset_basis': 'VBCS AttachmentWorker byte offset',
            'operations': ['POST ' + BASE + '/attachDocTracker',
                           'POST ' + BASE + '/attachUpload/{returned_trackerId}/c/{zero_based_chunk}',
                           'POST ' + BASE + '/attachUpload/{returned_trackerId}/cr',
                           'GET ' + BASE + '/attachUpload/{returned_trackerId}'],
            'reassemble_fields': {'a': 'b'}, 'automatic_write_retries': 0}
    if completion_policy == 'server_acknowledgement':
        prepared['completion_policy'] = completion_policy
        prepared['operations'].pop()  # Redwood completes on reassembly, without a download.
    if count == 1:
        prepared['single_file_upload'] = single_file_contract(upload_metadata)
        prepared['operations'].insert(1, 'POST ' + BASE + '/attachUpload (only when both tracker chunk fields are null)')
    return prepared


def multipart(fields, chunk=None, *, file_field='chunk', filename='blob', mime='application/octet-stream'):
    boundary = 'FSCR' + uuid.uuid4().hex
    parts = []
    for name, value in fields.items():
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{name}"\r\n\r\n{value}\r\n'.encode())
    if chunk is not None:
        parts.append(f'--{boundary}\r\nContent-Disposition: form-data; name="{file_field}"; filename="{filename}"\r\nContent-Type: {mime}\r\n\r\n'.encode())
        parts.extend((chunk, b'\r\n'))
    parts.append(f'--{boundary}--\r\n'.encode())
    return b''.join(parts), 'multipart/form-data; boundary=' + boundary


def continuation_plan(original, checkpoint, upload_metadata=None):
    """Continue only a confirmed tracker-only response, never an attempted chunk."""
    receipt = json.loads(Path(checkpoint).read_text())
    tracker = receipt.get('tracker_response', {})
    size, count = tracker.get('chunksize'), tracker.get('chunkcount')
    single_file = size is None and count is None
    if single_file:
        if (original['file']['length'] > CHUNK_SIZE or original.get('chunk_count') != 1
                or upload_metadata is None):
            raise ValueError('Whole-file recovery requires a small file and current upload metadata')
        for server in upload_metadata.get('servers', []):
            if urllib.parse.urlsplit(server['url']).hostname != urllib.parse.urlsplit(original['host']).hostname:
                raise ValueError('Describe target differs from selected environment')
        single_contract = single_file_contract(upload_metadata)
    geometry_valid = (single_file or type(size) is int and type(count) is int
                      and 0 < size <= original['file']['length']
                      and count == math.ceil(original['file']['length'] / size))
    if (receipt.get('plan_sha256') != digest(original)
            or receipt.get('source') != SOURCE
            or receipt.get('status') != 'reconciliation_required'
            or receipt.get('stage') != 'tracker_create'
            or receipt.get('continuation_checkpoint')
            or receipt.get('contract_mismatches') != ['chunksize', 'chunkcount']
            or len(receipt.get('steps', [])) != 1
            or receipt['steps'][0].get('stage') != 'tracker_create'
            or receipt['steps'][0].get('status') != 'accepted'
            or not receipt['steps'][0].get('dispatch_at')
            or any(receipt.get(k) != original[k] for k in ('host', 'environment'))
            or receipt.get('file') != {k: v for k, v in original['file'].items() if k != 'path'}
            or tracker.get('filename') != original['file']['filename']
            or tracker.get('trackerId') != receipt.get('tracker_id')
            or not receipt.get('principal')
            or not geometry_valid):
        raise ValueError('Confirmed tracker-only journal with valid returned geometry required')
    tracker_id = receipt.get('tracker_id')
    if (not isinstance(tracker_id, str) or not tracker_id or len(tracker_id) > 256
            or any(c.isspace() or c in '/\\?#|' for c in tracker_id)):
        raise ValueError('Invalid continuation tracker')
    prepared = {**original, 'chunk_size': size, 'chunk_count': count,
            'prior_checkpoint': str(Path(checkpoint).resolve()),
            'prior_checkpoint_sha256': digest(receipt), 'original_plan': original,
            'resume_tracker': tracker_id,
            'operations': original['operations'][1:]}
    if single_file:
        prepared.update(single_file_upload=single_contract, single_file_metadata=upload_metadata,
                        operations=['POST ' + BASE + '/attachUpload',
                                    'GET ' + BASE + '/attachUpload/{returned_trackerId}'])
    return prepared


def allows_single_file(prepared):
    contract = prepared.get('single_file_upload', {})
    return (0 < prepared['file']['length'] <= CHUNK_SIZE
            and contract.get('source') == SINGLE_FILE_CONTRACT
            and contract.get('endpoint') == BASE + '/attachUpload'
            and contract.get('file_field') == 'file'
            and contract.get('fields') == ['filename', 'size', 'mimetype', 'tracker', 'user']
            and bool(re.fullmatch(r'[a-f0-9]{64}', contract.get('metadata_sha256', ''))))


def persist(path, value):
    path = Path(path)
    if path.is_symlink():
        raise ValueError('Checkpoint cannot be a symlink')
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(path.name + '.tmp-' + uuid.uuid4().hex)
    with temp.open('x') as stream:
        os.chmod(temp, 0o600)
        json.dump(value, stream, indent=2)
        stream.write('\n'); stream.flush(); os.fsync(stream.fileno())
    os.replace(temp, path)


class Transport:
    def __init__(self, props):
        self.props = props
        self.context = auth.request_context(props)
        self.token = auth.get_access_token(props, token_cache='auto', open_browser=False)

    def open(self, method, url, data=None, content_type=None, accept='application/json', *, framework_version=None):
        if framework_version is not None and (framework_version != '9' or method != 'GET'):
            raise ValueError('Framework version is supported only for version-9 readback')
        auth.require_authorized_rest_url(self.context, url)
        headers = {'Authorization': 'Bearer ' + self.token, 'Accept': accept}
        if framework_version is not None:
            headers['REST-Framework-Version'] = framework_version
        if content_type:
            headers['Content-Type'] = content_type
        request = urllib.request.Request(url, data=data, headers=headers, method=method)
        # Same-origin and no-write-redirect checks remain Core-owned; no retries.
        return auth.authorized_urlopen(self.props, request, access_token=self.token, timeout=120)

    def json(self, method, url, data, content_type):
        with self.open(method, url, data, content_type) as response:
            raw = response.read(1_000_001)
            if len(raw) > 1_000_000:
                raise ValueError('Oversized upload response')
            return json.loads(raw) if raw else {}

    def download_identity(self, url, expected_length, *, framework_version=None):
        sha, length = hashlib.sha256(), 0
        with self.open('GET', url, accept='application/octet-stream', framework_version=framework_version) as response:
            while block := response.read(1024 * 1024):
                length += len(block)
                if length > expected_length:
                    raise ValueError('Downloaded file exceeds approved size')
                sha.update(block)
        return {'length': length, 'sha256': sha.hexdigest()}


def valid_geometry(prepared, size, count):
    if (type(size) is not int or type(count) is not int or not 0 < size <= prepared['file']['length']
            or count != math.ceil(prepared['file']['length'] / size)):
        return False
    if prepared.get('chunk_geometry') == 'server_selected':
        return size <= min(prepared['max_chunk_size'], MAX_SERVER_CHUNK_SIZE)
    return (size, count) == (prepared['chunk_size'], prepared['chunk_count'])


def failure_details(error):
    """Retain bounded diagnostics without URLs, headers or remote free text."""
    detail = {'error_type': type(error).__name__, 'failure_class': 'transport/environment'}
    if isinstance(error, urllib.error.HTTPError):
        detail.update(http_status=error.code, http_reason=http_responses.get(error.code, 'HTTP error'),
                      failure_class='auth/authz' if error.code in (401, 403) else 'Fusion API')
        try:
            raw = error.read(65537)
            detail['response_truncated'] = len(raw) > 65536
            detail['response_sha256'] = hashlib.sha256(raw).hexdigest()
            if len(raw) <= 65536:
                body = json.loads(raw)
                code = body.get('errorDetails', {}).get('errorCode') if isinstance(body, dict) else None
                if isinstance(code, str) and re.fullmatch(r'(?:[A-Z]{2,12}-)?[0-9]{3,10}|[A-Z][A-Z0-9_]{1,63}', code):
                    detail['server_error_code'] = code
        except (ValueError, TypeError, AttributeError, OSError):
            pass
    elif isinstance(error, ValueError):
        detail['failure_class'] = 'input validation'
    return detail


def verify_download(prepared, checkpoint, state, transport):
    """Journal every verification read; accepted upload steps are never replayed."""
    attempt = {'started_at': datetime.now(timezone.utc).isoformat(), 'status': 'pending'}
    state.setdefault('verification_attempts', []).append(attempt)
    persist(checkpoint, state)
    try:
        downloaded = transport.download_identity(prepared['host'] + BASE + '/attachUpload/' + state['tracker_id'],
                                                 prepared['file']['length'])
        if downloaded != {k: prepared['file'][k] for k in ('length', 'sha256')}:
            raise ValueError('Reassembled bytes differ from approved source')
    except BaseException as error:
        details = failure_details(error)
        attempt.update(status='failed', completed_at=datetime.now(timezone.utc).isoformat(), diagnostic=details)
        state.update(status='reconciliation_required', **details,
                     recommended_action='Inspect the retained tracker and attempted stage; do not replay writes')
        persist(checkpoint, state)
        raise
    attempt.update(status='verified', completed_at=datetime.now(timezone.utc).isoformat())
    state.update(status='verified_upload', verified_download=downloaded,
                 verified_at=datetime.now(timezone.utc).isoformat())
    for key in ('failure_class', 'error_type', 'http_status', 'http_reason', 'response_truncated',
                'response_sha256', 'server_error_code', 'recommended_action'):
        state.pop(key, None)
    persist(checkpoint, state)
    return state


def verify_upload(prepared, checkpoint, transport):
    """Read-only recovery after accepted chunks and reassembly; no upload replay."""
    state = json.loads(Path(checkpoint).read_text())
    single = state.get('transfer_method') == 'single_file'
    geometry_ok = (allows_single_file(prepared) and state.get('single_file_contract') == SINGLE_FILE_CONTRACT
                   and state.get('chunk_size') is None and state.get('chunk_count') is None) if single else valid_geometry(
                       prepared, state.get('chunk_size'), state.get('chunk_count'))
    expected = (['tracker_create', 'upload_file'] if single else
                ['tracker_create'] + ['chunk_' + str(i) for i in range(state.get('chunk_count') or 0)] + ['reassemble'])
    if (state.get('plan_sha256') != digest(prepared)
            or state.get('source') != SOURCE
            or state.get('status') not in ('reconciliation_required', 'verified_upload')
            or state.get('stage') != 'download_verification'
            or any(state.get(k) != prepared[k] for k in ('host', 'environment'))
            or not geometry_ok
            or state.get('file') != {k: v for k, v in prepared['file'].items() if k != 'path'}
            or [s.get('stage') for s in state.get('steps', [])] != expected
            or any(s.get('status') != 'accepted' or not s.get('dispatch_at') for s in state['steps'])):
        raise ValueError('Exact accepted transfer journal required for read-only verification')
    tracker = state.get('tracker_id')
    if (not isinstance(tracker, str) or not tracker or len(tracker) > 256
            or any(c.isspace() or c in '/\\?#|' for c in tracker)):
        raise ValueError('Invalid verification tracker')
    return verify_download(prepared, checkpoint, state, transport)


def completed_transfer(prepared, state):
    """Check accepted upload writes, without claiming downloaded-byte verification."""
    size, count = state.get('chunk_size'), state.get('chunk_count')
    tracker = state.get('tracker_id')
    steps = state.get('steps')
    single = state.get('transfer_method') == 'single_file'
    if single:
        if (state.get('single_file_contract') != SINGLE_FILE_CONTRACT
                or not allows_single_file(prepared)
                or not 0 < prepared['file']['length'] <= CHUNK_SIZE or size is not None or count is not None):
            raise ValueError('Exact accepted whole-file upload contract required')
        expected = ['tracker_create', 'upload_file']
    else:
        if (not valid_geometry(prepared, size, count) or not isinstance(steps, list)
                or len(steps) != count + 2):
            raise ValueError('Exact accepted chunk and reassembly journal required')
        expected = ['tracker_create'] + ['chunk_' + str(i) for i in range(count)] + ['reassemble']
    response = state.get('upload_response' if single else 'reassembly')
    if (prepared.get('source') != SOURCE or state.get('source') != SOURCE
            or state.get('plan_sha256') != digest(prepared)
            or state.get('stage') not in ('upload_file' if single else 'reassemble', 'download_verification', 'upload_complete')
            or any(state.get(k) != prepared[k] for k in ('host', 'environment'))
            or state.get('file') != {k: v for k, v in prepared['file'].items() if k != 'path'}
            or not isinstance(tracker, str) or not tracker or len(tracker) > 256
            or any(c.isspace() or c in '/\\?#|' for c in tracker)
            or not isinstance(state.get('principal'), str) or not state['principal'].strip()
            or not isinstance(response, dict) or 'status' not in response
            or response['status'] not in (None, 200, 201, 204, 'success')
            or not isinstance(steps, list) or any(not isinstance(s, dict) for s in steps)
            or [s.get('stage') for s in state.get('steps', [])] != expected
            or not expected
            or any(s.get('status') != 'accepted' or not s.get('dispatch_at') for s in state['steps'])):
        raise ValueError('Exact accepted upload journal required')
    result = deepcopy(state)
    result.update(status='upload_complete', stage='upload_complete', completion_policy='server_acknowledgement',
                  completion_basis='accepted_upload_journal', completed_at=datetime.now(timezone.utc).isoformat(),
                  download_verification={'required': False, 'verified': False})
    for key in ('failure_class', 'error_type', 'http_status', 'http_reason', 'response_truncated',
                'response_sha256', 'server_error_code', 'recommended_action'):
        result.pop(key, None)
    return result


def reconcile_upload(prepared, checkpoint, output):
    """Derive a new receipt for an accepted upload; no transport and no write replay."""
    original, destination = Path(checkpoint), Path(output)
    if original.is_symlink() or destination.is_symlink() or destination.exists():
        raise ValueError('Use an existing regular receipt and a new output checkpoint')
    if file_identity(prepared['file']['path']) != prepared['file']:
        raise ValueError('Approved source changed')
    raw = original.read_bytes()
    prior = json.loads(raw)
    if prior.get('status') != 'reconciliation_required' or prior.get('stage') != 'download_verification':
        raise ValueError('Only a completed transfer blocked on its download can be reconciled')
    result = completed_transfer(prepared, prior)
    result['prior_checkpoint_sha256'] = hashlib.sha256(raw).hexdigest()
    result['reconciliation'] = {'source': 'attachment_upload.reconcile_upload',
                                'original_status': prior['status'], 'upload_writes_repeated': False}
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open('x') as stream:
        os.chmod(destination, 0o600)
        json.dump(result, stream, indent=2)
        stream.write('\n')
    return result


def execute(prepared, approved_sha256, checkpoint, transport, progress=print):
    if digest(prepared) != approved_sha256 or prepared.get('source') != SOURCE:
        raise ValueError('Exact current upload plan approval required')
    if prepared.get('completion_policy', 'download_sha256') not in ('download_sha256', 'server_acknowledgement'):
        raise ValueError('Unknown attachment completion policy')
    if file_identity(prepared['file']['path']) != prepared['file']:
        raise ValueError('Approved source changed')
    previous = None
    if prepared.get('resume_tracker'):
        if continuation_plan(prepared['original_plan'], prepared['prior_checkpoint'], prepared.get('single_file_metadata')) != prepared:
            raise ValueError('Continuation journal changed')
        previous = json.loads(Path(prepared['prior_checkpoint']).read_text())
    path = Path(checkpoint)
    # Reserve before the first possible mutation; existing journals never replay.
    path.parent.mkdir(parents=True, exist_ok=True)
    state = {'source': SOURCE, 'plan_sha256': approved_sha256, 'status': 'reserved', 'steps': [],
             'environment': prepared['environment'], 'host': prepared['host'],
             'file': {k: v for k, v in prepared['file'].items() if k != 'path'}}
    if previous:
        state.update({k: previous[k] for k in ('steps', 'tracker_id', 'principal', 'tracker_response')})
        state['prior_checkpoint_sha256'] = prepared['prior_checkpoint_sha256']
    state['chunk_size'], state['chunk_count'] = prepared['chunk_size'], prepared['chunk_count']
    with path.open('x') as stream:
        os.chmod(path, 0o600); json.dump(state, stream)
    if previous:
        # Reserve this tracker for one continuation before any new write.
        previous['continuation_checkpoint'] = str(path.resolve())
        previous['continuation_plan_sha256'] = approved_sha256
        persist(prepared['prior_checkpoint'], previous)
    stage = 'tracker_create'
    def send(stage_name, endpoint, data, content_type):
        state.update(status='submission_uncertain', stage=stage_name)
        state['steps'].append({'stage': stage_name, 'dispatch_at': datetime.now(timezone.utc).isoformat(), 'status': 'attempted'})
        persist(path, state)
        result = transport.json('POST', prepared['host'] + BASE + endpoint, data, content_type)
        if result.get('errorDetails') or result.get('errors'):
            raise ValueError('Attachment service returned an error')
        state['steps'][-1]['status'] = 'accepted'
        persist(path, state)
        return result
    try:
        result = ({'username': previous['principal'], 'trackers': [previous['tracker_response']]}
                  if previous else send(stage, '/attachDocTracker', json.dumps(prepared['tracker_payload']).encode(), 'application/json'))
        trackers = result.get('trackers')
        if not isinstance(trackers, list) or len(trackers) != 1:
            raise ValueError('Exactly one tracker required')
        tracker = trackers[0]
        tracker_id = tracker.get('trackerId')
        if (not isinstance(tracker_id, str) or not tracker_id or len(tracker_id) > 256
                or any(c.isspace() or c in '/\\?#' for c in tracker_id)):
            raise ValueError('Invalid tracker identity')
        # Retain only the non-secret contract fields before validating them.
        # Without these, a server shape mismatch cannot be diagnosed after exit.
        state.update(tracker_id=tracker_id, principal=result.get('username'),
                     tracker_response={k: tracker.get(k) for k in
                                       ('filename', 'trackerId', 'chunksize', 'chunkcount')})
        persist(path, state)
        single_file = (tracker.get('chunksize') is None and tracker.get('chunkcount') is None
                       and allows_single_file(prepared))
        if (tracker.get('filename') != prepared['file']['filename']
                or not single_file and not valid_geometry(prepared, tracker.get('chunksize'), tracker.get('chunkcount'))
                or not state['principal']):
            mismatches = [k for k, expected in
                          (('filename', prepared['file']['filename']),
                           ('chunksize', prepared['chunk_size']),
                           ('chunkcount', prepared['chunk_count']))
                          if tracker.get(k) != expected]
            if not state['principal']:
                mismatches.append('username')
            state['contract_mismatches'] = mismatches
            raise ValueError('Returned tracker contract differs: ' + ', '.join(mismatches))
        if single_file:
            state.update(transfer_method='single_file', single_file_contract=SINGLE_FILE_CONTRACT,
                         chunk_size=None, chunk_count=None)
            persist(path, state)
            file = prepared['file']
            data = Path(file['path']).read_bytes()
            if len(data) != file['length'] or hashlib.sha256(data).hexdigest() != file['sha256']:
                raise ValueError('Source changed during upload')
            stage = 'upload_file'
            body, content_type = multipart({'filename': file['filename'], 'size': file['length'],
                'mimetype': file['mime'], 'tracker': tracker_id, 'user': state['principal']}, data,
                file_field='file', filename=file['filename'], mime=file['mime'])
            uploaded = send(stage, '/attachUpload', body, content_type)
            state['upload_response'] = {k: uploaded.get(k) for k in ('status', 'virusScanDeferred')}
            if prepared.get('completion_policy') == 'server_acknowledgement':
                state = completed_transfer(prepared, state)
                persist(path, state)
                return state
            stage = 'download_verification'
            state['stage'] = stage
            return verify_download(prepared, path, state, transport)
        chunk_size, chunk_count = tracker['chunksize'], tracker['chunkcount']
        state.update(chunk_size=chunk_size, chunk_count=chunk_count)
        persist(path, state)
        encoded_id = urllib.parse.quote(tracker_id, safe='')
        upload_path = '/attachUpload/' + encoded_id
        sha = hashlib.sha256()
        with open(prepared['file']['path'], 'rb') as stream:
            for index in range(chunk_count):
                stage = 'chunk_' + str(index)
                chunk = stream.read(chunk_size)
                expected = min(chunk_size, prepared['file']['length'] - index * chunk_size)
                if len(chunk) != expected:
                    raise ValueError('Source changed during upload')
                sha.update(chunk)
                body, content_type = multipart({'filename': prepared['file']['filename'],
                    'totalsize': prepared['file']['length'], 'chunksize': len(chunk),
                    'chunkoffset': index * chunk_size}, chunk)
                send(stage, upload_path + '/c/' + str(index), body, content_type)
                progress(f'Uploaded chunk {index + 1}/{chunk_count}', flush=True)
            if stream.read(1) or sha.hexdigest() != prepared['file']['sha256']:
                raise ValueError('Source changed during upload')
        stage = 'reassemble'
        body, content_type = multipart(prepared['reassemble_fields'])
        result = send(stage, upload_path + '/cr', body, content_type)
        state['reassembly'] = {k: result.get(k) for k in ('status', 'virusScanDeferred')}
        persist(path, state)
        if prepared.get('completion_policy') == 'server_acknowledgement':
            state = completed_transfer(prepared, state)
            persist(path, state)
            return state
        stage = 'download_verification'
        state['stage'] = stage
        return verify_download(prepared, path, state, transport)
    except BaseException as exc:
        if stage != 'download_verification':
            state.update(status='reconciliation_required', stage=stage, **failure_details(exc),
                         recommended_action='Inspect the retained tracker and attempted stage; do not replay writes')
            persist(path, state)
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--dry-run', action='store_true', help='Prepare a plan only; never upload')
    parser.add_argument('--file', type=Path)
    parser.add_argument('--metadata-dir', type=Path)
    parser.add_argument('--plan', type=Path, required=True)
    parser.add_argument('--checkpoint', type=Path)
    parser.add_argument('--execute-approved-sha256')
    parser.add_argument('--prepare-continuation-from', type=Path)
    parser.add_argument('--original-plan', type=Path)
    parser.add_argument('--verify-only', action='store_true')
    parser.add_argument('--completion-policy', choices=('download_sha256', 'server_acknowledgement'), default='download_sha256')
    parser.add_argument('--reconcile-upload', action='store_true')
    parser.add_argument('--output-checkpoint', type=Path)
    args = parser.parse_args()
    if args.completion_policy != 'download_sha256' and (
            args.execute_approved_sha256 or args.verify_only or args.reconcile_upload
            or args.prepare_continuation_from):
        parser.error('Completion policy is selected only when preparing a new upload plan')
    if args.reconcile_upload and (args.execute_approved_sha256 or args.verify_only or args.dry_run):
        parser.error('Upload reconciliation is local only and cannot execute or verify')
    if args.reconcile_upload and (not args.checkpoint or not args.output_checkpoint):
        parser.error('Upload reconciliation requires the original and a new output checkpoint')
    if args.dry_run and (args.execute_approved_sha256 or args.verify_only):
        parser.error('--dry-run cannot execute or verify a live upload')
    props = learning_security.checked_properties(auth.read_properties(REPO / 'core/auth/fusionEnv.properties'))
    if args.execute_approved_sha256 or args.verify_only or args.reconcile_upload:
        prepared = json.loads(args.plan.read_text())
        if (prepared['host'] != props['restBaseUrl'].rstrip('/') or prepared['environment'] != props['environment']
                or not args.checkpoint):
            raise ValueError('Approved environment and checkpoint required')
        result = (reconcile_upload(prepared, args.checkpoint, args.output_checkpoint) if args.reconcile_upload else
                  verify_upload(prepared, args.checkpoint, Transport(props)) if args.verify_only else
                  execute(prepared, args.execute_approved_sha256, args.checkpoint, Transport(props)))
        print(json.dumps({'status': result['status'], 'tracker_id': result['tracker_id'], 'file': result['file']}))
    else:
        if args.prepare_continuation_from and args.original_plan:
            metadata = (json.loads((args.metadata_dir / 'upload-describe.json').read_text())
                        if args.metadata_dir else None)
            prepared = continuation_plan(json.loads(args.original_plan.read_text()), args.prepare_continuation_from, metadata)
        elif not args.file or not args.metadata_dir:
            parser.error('Preparation requires --file and --metadata-dir')
        else:
            prepared = plan(args.file, props['environment'], props['restBaseUrl'].rstrip('/'),
                        json.loads((args.metadata_dir / 'tracker-describe.json').read_text()),
                        json.loads((args.metadata_dir / 'upload-describe.json').read_text()),
                        completion_policy=args.completion_policy)
        if args.plan.exists():
            raise ValueError('Use a new plan path')
        persist(args.plan, prepared)
        print(json.dumps({'status': 'prepared_only', 'plan_sha256': digest(prepared), 'plan': str(args.plan),
                          'bytes': prepared['file']['length'], 'chunks': prepared['chunk_count']}))


if __name__ == '__main__':
    main()
