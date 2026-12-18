"""Learning resource bridge to core's live, memory-only Data Loader sessions.

Files below are diagnostic receipts, never executable approvals. Pending sessions
cannot be recovered from a checkpoint, preview, archive digest or approval file.
"""
import copy
import json
from pathlib import Path
import queue
import sys
import threading
import uuid

import learning_resources_transport as transport

sys.path.insert(0, str(transport.ROOT / 'pillars/hcm/learning-management/learning-management-common/scripts'))
import learning_data_loader as learning_loader
core = learning_loader.core

hook = learning_loader.task_hook_module()
_pending = {}


def __getattr__(name):
    return getattr(hook, name)


def _read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def _entry(path):
    entry = _pending.get(str(path))
    if entry is None or entry['session'].state not in {'awaiting_task_rules', 'awaiting_approval'}:
        raise ValueError('Pending Data Loader session is unavailable; prepare a fresh live session and obtain approval again')
    if entry['session'].check_expiry():
        raise ValueError('Data Loader session expired; prepare a fresh preview')
    return entry


def archive_lines(path):
    """Expose logical captured DAT lines for domain validation; generate no ZIP."""
    if not str(path).startswith('memory-load-'):
        import zipfile
        with zipfile.ZipFile(path) as archive:
            return {n: archive.read(n).decode('utf-8-sig').splitlines() for n in archive.namelist()}
    result = {}
    for load in _entry(path)['session'].loads:
        for member in load.members:
            if member.content is not None:
                result[member.name] = member.content.decode('utf-8-sig').splitlines()
            else:
                lines = []
                for discriminator, headers, rows, *extra in member.rows:
                    lines.append('|'.join(('METADATA', discriminator, *headers)))
                    lines.extend('|'.join(('MERGE', discriminator, *(str(v) for v in row))) for row in rows)
                result[member.name] = lines
    return result


def create_session(args):
    """Reuse Common's Core session assembly with only Resource routing callbacks."""
    return learning_loader.create_session(args, getter=transport.get_json,
        byte_getter=transport.get_bytes, poster=transport.post_once,
        uploader=transport.upload_once, hook=hook)


def preflight(state, directory, kind, source, output, business_object, tasks):
    context = Path(state['project']) / 'artifacts/shared/runbook/current/task-context.json'
    rows = [t for t in _read(context)['tasks'] if t['task_code'] == tasks[kind][1]]
    if len(rows) != 1:
        raise ValueError('Selected Data Loader task is missing or ambiguous')
    args = core.loader.parse_args([str(source), '--interactive-session', '--task-context', str(context),
        '--task-name', tasks[kind][0], '--sequence', str(rows[0]['sequence']),
        '--properties', state['properties'], '--run-config', str(directory / 'run.properties'),
        '--token-cache', state['tokenCache'], '--no-open-browser',
        *(['--business-object', business_object] if Path(source).suffix.lower() in {'.csv', '.xlsx'} else [])])
    session = create_session(args)
    if (session.config['host'].rstrip('/') != state['target'].rstrip('/')
            or str(session.run_id) != str(state['binding']['workerJourneyId'])
            or session.config['environment'] != state['environment']
            or len(session.loads) != 1
            or {schema.discriminator for schema in session.schemas} != {business_object}):
        session.finish('cancelled')
        raise ValueError('Live Data Loader session does not match the pinned task, object, environment and Run Book')
    # Legacy receipt field names identify the execution-plan digest, not a ZIP.
    # Core alone serializes payloads after live approval.
    key = 'memory-load-' + uuid.uuid4().hex
    _pending[key] = {'session': session}
    receipt = {'archivePath': key, 'archiveSha256': session._execution_digest,
               'sessionOnly': True, 'digestKind': 'execution-plan', 'businessObject': business_object}
    (output / 'preflight.json').write_text(json.dumps(receipt), encoding='utf-8')
    return receipt


def build_data_load_preview(value):
    entry = _entry(value['finalData']['archivePath'])
    session = entry['session']
    if entry['session']._execution_digest != value['finalData']['archiveSha256']:
        raise ValueError('Converted payload differs from the resource proposal')
    session.handle({'command': 'rules', 'ruleResults': value['ruleResults']})
    preview = session.handle({'command': 'preview'})
    entry['preview'] = copy.deepcopy({**preview, 'finalData': value['finalData']})
    return copy.deepcopy(entry['preview'])


def approve_data_load_preview(preview):
    entry = _entry(preview['finalData']['archivePath'])
    if preview != entry.get('preview'):
        raise ValueError('Resource preview changed after live validation')
    return {'preview': preview, 'approved': True}


def verify_approved_data_load_archive(approval, archive):
    preview = approval.get('preview', {})
    entry = _entry(archive)
    if (approval.get('approved') is not True or preview != entry.get('preview')
            or preview['finalData']['archivePath'] != str(archive)):
        raise ValueError('Approval does not identify the current live resource preview')
    return {'taskValidationEnvelope': {'sessionOnly': True, 'archivePath': str(archive),
                                      'previewId': preview['previewId']}}


def require_live_receipt(preflight_path):
    receipt = _read(preflight_path)
    if str(receipt.get("archivePath", "")).startswith("memory-load-"):
        _entry(receipt["archivePath"])


def submit(preflight_path, envelope_path):
    receipt, envelope = _read(preflight_path), _read(envelope_path)
    key = receipt['archivePath']
    entry = _entry(key)
    session = entry['session']
    if (envelope != {'sessionOnly': True, 'archivePath': key, 'previewId': session.preview_id}
            or entry['session']._execution_digest != receipt['archiveSha256']):
        raise ValueError('Diagnostic receipts do not match the pending live session')
    try:
        result = session.handle({'command': 'approve', 'previewId': envelope['previewId']})
        if result['state'] != 'success' or len(session.confirmed) != 1:
            raise ValueError('Data Loader did not return one confirmed initiation')
        return session.confirmed[0]
    finally:
        _pending.pop(key, None)


def serve(flow, proposal, *, input_stream=None, output_stream=None):
    """Keep preparation and explicit host approval on the same open connection."""
    input_stream, output_stream = input_stream or sys.stdin, output_stream or sys.stdout
    messages, closed = queue.Queue(), threading.Event()
    def read_commands():
        try:
            for line in input_stream:
                if len(line) > 1024 * 1024:
                    closed.set()
                    break
                try:
                    if json.loads(line) == {'command': 'cancel'}:
                        for entry in list(_pending.values()):
                            entry['session'].request_cancel()
                except ValueError:
                    pass
                messages.put(line)
        finally:
            closed.set()
            messages.put(None)
    threading.Thread(target=read_commands, daemon=True).start()
    for entry in _pending.values():
        entry['session'].connection_alive = lambda: not closed.is_set()
    def emit(value):
        print(json.dumps(value), file=output_stream, flush=True)
    emit({'state': 'awaiting_approval', 'previewId': proposal.get('sha256'), 'proposal': proposal})
    try:
        while True:
            try:
                line = messages.get(timeout=1800)
            except queue.Empty:
                emit({'state': 'expired'})
                return
            if line is None or closed.is_set():
                emit({'state': 'cancelled', 'nextAction': 'Prepare a fresh live session before any submission'})
                return
            command = json.loads(line)
            if command == {'command': 'cancel'}:
                emit({'state': 'cancelled'})
                return
            if command == {'command': 'status'}:
                emit({'state': 'awaiting_approval'})
                continue
            if command != {'command': 'approve', 'previewId': proposal.get('sha256')}:
                raise ValueError('Approve the exact current preview on this connection, or cancel')
            result = flow.submit(proposal['sha256'])
            emit({'state': 'submitted', 'result': result})
            if not closed.is_set():
                emit({'state': 'result', 'result': flow.resume()})
            return
    finally:
        for key, entry in list(_pending.items()):
            entry['session'].request_cancel()
            if entry['session'].state not in core.TERMINAL:
                entry['session'].finish('cancelled')
            _pending.pop(key, None)
