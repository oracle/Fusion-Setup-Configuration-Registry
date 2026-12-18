"""Shared bounded Core event transport; no Course/Event business workflow imports."""
import json
import queue
import threading
MAX_EVENT = 40 * 1024 * 1024

def read_event(stream):
    for index in range(2):
        line = stream.readline(MAX_EVENT + 1)
        if not line or len(line) > MAX_EVENT or not line.endswith('\n'):
            raise ValueError('CRS-SESSION: lost or oversized Core event; never replay')
        value = json.loads(line)
        if index == 0 and value == {'state': 'validating'}:
            continue
        if not isinstance(value, dict):
            raise ValueError('CRS-SESSION: invalid Core event')
        return value
    raise ValueError('CRS-SESSION: missing capture')


class Events:
    """Bound silence and partial lines without buffering/select races."""
    def __init__(self, stream):
        self.queue = queue.Queue()
        def read():
            try:
                while True:
                    self.queue.put(read_event(stream))
            except (ValueError, OSError) as exc:
                self.queue.put(exc)
        threading.Thread(target=read, daemon=True).start()

    def next(self, timeout=1800):
        try:
            event = self.queue.get(timeout=timeout)
        except queue.Empty as exc:
            raise TimeoutError('CRS-SESSION: Core event timeout; reconcile without replay') from exc
        if isinstance(event, Exception):
            raise event
        return event


def terminal_diagnostic(event):
    import re
    uploads = event.get('confirmedUploads', [])
    uploads = uploads if isinstance(uploads, list) else []
    return {'core_state': event.get('state') if event.get('state') in ('failure', 'cancelled', 'expired') else 'unknown',
            'submission_started': event.get('submissionStarted') is True,
            'confirmed_upload_content_ids': sorted({v['contentId'] for v in uploads if isinstance(v, dict)
                and re.fullmatch(r'UCMFA[0-9]+', str(v.get('contentId', '')))}),
            'receipt_acceptance': 'unresolved', 'automaticRetry': False}
