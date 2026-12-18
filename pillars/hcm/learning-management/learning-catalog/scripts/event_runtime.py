"""Events-local phase cache, timing and early runtime prerequisites."""
from copy import deepcopy
from datetime import datetime, timezone
import time
import json
import re
import threading
from pathlib import Path
from uuid import uuid4
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def require_timezones(request):
    """Fail before remote work; zoneinfo also uses the installed tzdata package."""
    for row in request.get('inputs', {}).get('event', {}).get('activities', []):
        if not isinstance(row, dict):
            continue  # The graph validator owns malformed activities.
        name = row.get('timezone')
        try:
            if not isinstance(name, str) or not name.strip():
                raise ValueError()
            ZoneInfo(name)
        except (ValueError, ZoneInfoNotFoundError):
            raise ValueError('EVT-TIMEZONE: IANA time zone unavailable: ' + str(name)
                             + '. Install tzdata in the workflow Python environment or configure its system time-zone database.') from None


def save_diagnostic(project, diagnostic):
    directory = Path(project) / 'artifacts/pillars/hcm/learning-management/learning-catalog/manage-events/diagnostics'
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / ('reads-' + uuid4().hex + '.json')
    with path.open('x', encoding='utf-8') as handle:
        json.dump(diagnostic, handle, indent=2)


class Phase:
    def __init__(self, name, context, *, clock=time.monotonic):
        if not isinstance(name, str) or not re.fullmatch('[a-z0-9-]{1,64}', name):
            raise ValueError('EVT-READ: fixed diagnostic phase name required')
        self.name, self.context, self.clock = name, context, clock
        self.started = self.clock()
        self.values = {}
        self.epoch = 0
        self.network_reads = self.cache_hits = self.auth_refreshes = 0
        self._lock = threading.RLock()
        self._pending = {}
        self._retired = False

    def invalidate(self, *, retire=False):
        with self._lock:
            self.values.clear()
            self.epoch += 1
            self._retired = self._retired or retire
            pending, self._pending = self._pending, {}
            for flight in pending.values():
                flight['error'] = ValueError('EVT-READ: phase invalidated during collection; restart validation')
                flight['ready'].set()

    def record(self, **counts):
        with self._lock:
            for name, value in counts.items():
                if name not in ('network_reads', 'cache_hits', 'auth_refreshes'):
                    raise ValueError('EVT-READ: unknown diagnostic counter')
                setattr(self, name, getattr(self, name) + value)

    def cached(self, key, collect):
        with self._lock:
            now = self.clock()
            if self._retired:
                raise ValueError('EVT-READ: phase replaced; restart validation')
            expired = not 0 <= now - self.started < 900
            if expired:
                self.invalidate()
            else:
                entry = self.values.get(key)
                if entry is not None and 0 <= now - entry[0] < 900:
                    self.cache_hits += 1
                    if not entry[1]:
                        raise entry[2]
                    return deepcopy(entry[2])
                flight = self._pending.get(key)
                owner = flight is None
                if owner:
                    flight = {'ready': threading.Event(), 'epoch': self.epoch,
                              'thread': threading.get_ident()}
                    self._pending[key] = flight
                elif flight['thread'] == threading.get_ident():
                    raise ValueError('EVT-READ: recursive metadata collection')
        if expired:
            return collect()  # Expired phases cannot resume caching.
        if not owner:
            # No cache or reader lock is held while waiting for another collector.
            remaining = max(0, 900 - (self.clock() - self.started))
            if not flight['ready'].wait(remaining):
                self.invalidate()
                raise ValueError('EVT-READ: phase expired while waiting for metadata')
            if 'error' in flight:
                raise flight['error']
            with self._lock:
                if flight['epoch'] != self.epoch or self._retired:
                    raise ValueError('EVT-READ: phase invalidated during collection')
                self.cache_hits += 1
                return deepcopy(flight['value'])
        try:
            value = collect()
        except BaseException as error:
            with self._lock:
                if flight['epoch'] == self.epoch:
                    if isinstance(error, Exception):
                        self.values[key] = (now, False, error)
                    flight['error'] = error
                    self._pending.pop(key, None)
                    flight['ready'].set()
            raise
        with self._lock:
            if flight['epoch'] != self.epoch or self._retired:
                raise ValueError('EVT-READ: phase invalidated during collection; restart validation')
            if not 0 <= self.clock() - self.started < 900:
                self.invalidate()
                raise ValueError('EVT-READ: phase expired during collection')
            self.values[key] = (now, True, deepcopy(value))
            flight['value'] = deepcopy(value)
            self._pending.pop(key, None)
            flight['ready'].set()
        return deepcopy(value)

    def diagnostic(self):
        with self._lock:
            return {'phase': self.name, 'checked_at': datetime.now(timezone.utc).isoformat(),
                    'elapsed_seconds': round(self.clock() - self.started, 6),
                    'network_reads': self.network_reads, 'cache_hits': self.cache_hits,
                    'auth_refreshes': self.auth_refreshes, 'subprocess_count': 0}
