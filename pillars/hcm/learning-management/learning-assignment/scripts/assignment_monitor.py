"""Bounded active-turn monitoring of one accepted load or ESS receipt.

Transport, authentication and status interpretation are injected Core adapters.
The host owns user-stop delivery, interruptible wait and visible progress output.
Never start this as an unattended process or use it to submit/cancel a Fusion job.
"""
import asyncio
from contextlib import contextmanager
from copy import deepcopy
import json
import os
from pathlib import Path
import tempfile
import time

from assignment_followup import COMMON, ROOT, _id

INTERVAL = 30
WINDOW = 1800
HEARTBEAT = 60
TERMINAL = {'succeeded', 'warning', 'failed', 'unverified'}


@contextmanager
def checkpoint_owner(project, path, context):
    """Exclusive local owner and atomic sanitized checkpoint writer (macOS/Linux)."""
    import fcntl
    project = Path(project).resolve(strict=True)
    path = Path(path).resolve()
    if (project.parent != (ROOT / 'project').resolve() or project.name != context['project_id']
            or not path.is_relative_to(project / 'artifacts') or path.suffix != '.json'):
        raise ValueError('LAP-PERSISTENCE: selected project artifact checkpoint required')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.with_suffix('.lock').open('a') as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        try:
            initial = json.loads(path.read_text()) if path.exists() else None
            if initial is not None:
                validate(context, initial)

            def save(state):
                validate(context, state)
                permitted = set(start(context, state['stage'], state['request_id'], 0, now=0))
                if set(state) != permitted:
                    raise ValueError('LAP-PERSISTENCE: unexpected checkpoint fields')
                if state['last_status'] is not None:
                    state = {**state, 'last_status': _observation(state['last_status'], state['request_id'])}
                if path.exists():
                    prior = json.loads(path.read_text())
                    if any(prior[k] != state[k] for k in ('context_sha256', 'stage', 'request_id', 'accepted_at')):
                        raise ValueError('LAP-PERSISTENCE: checkpoint belongs to another receipt')
                descriptor, temporary = tempfile.mkstemp(prefix='.lap-monitor-', dir=path.parent)
                try:
                    with os.fdopen(descriptor, 'w') as stream:
                        json.dump(state, stream, indent=2)
                        stream.write('\n'); stream.flush(); os.fsync(stream.fileno())
                    os.replace(temporary, path)
                finally:
                    if os.path.exists(temporary): os.unlink(temporary)

            yield initial, save
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)


def start(context, stage, request_id, accepted_at, *, now=None, submit_only=False):
    if stage not in {'load', 'processing', 'ingestion'}:
        raise ValueError('LAP-MONITOR: declared stage required')
    now = time.time() if now is None else now
    if accepted_at > now:
        raise ValueError('LAP-MONITOR: future receipt time')
    return {'context_sha256': COMMON.digest(context), 'stage': stage, 'request_id': _id(request_id),
            'accepted_at': accepted_at, 'window_started_at': accepted_at,
            'deadline': accepted_at + WINDOW, 'next_check': now + INTERVAL,
            'status': 'deferred' if submit_only else 'monitoring',
            'last_check': None, 'last_dispatch': None, 'last_status': None,
            'last_update': None, 'stop_reason': None, 'elapsed_seconds': 0}


def resume(context, checkpoint, *, now=None):
    validate(context, checkpoint)
    if checkpoint['status'] not in {'deferred', 'stopped', 'timed_out', 'interrupted'}:
        raise ValueError('LAP-MONITOR: resume only a stopped existing request')
    now = time.time() if now is None else now
    state = deepcopy(checkpoint)
    state.update(status='monitoring', window_started_at=now, deadline=now + WINDOW,
                 next_check=now + INTERVAL, last_update=None, stop_reason=None, elapsed_seconds=0)
    return state


def validate(context, state):
    if state['context_sha256'] != COMMON.digest(context):
        raise ValueError('LAP-MONITOR: target/principal/operation changed')
    _id(state['request_id'])
    if (state['stage'] not in {'load', 'processing', 'ingestion'}
            or not 0 < state['deadline'] - state['window_started_at'] <= WINDOW):
        raise ValueError('LAP-MONITOR: invalid stage/deadline')


def _observation(value, request_id):
    # Only sanitized provider status; raw payloads/log text never enter checkpoints.
    if (str(value.get('request_id')) != request_id
            or value.get('outcome') not in TERMINAL | {'pending'}):
        raise ValueError('LAP-MONITOR: wrong receipt or unknown observation contract')
    return {k: value[k] for k in ('request_id', 'outcome', 'raw_state', 'core_terminal',
                                 'core_success', 'completed_at', 'loaded_count', 'failed_count',
                                 'processing_sha256', 'creation_sha256',
                                 'profile_search_visibility') if k in value}


async def run(context, checkpoint, read_status, save, emit, *, stopped=lambda: False,
              wait=asyncio.sleep, clock=time.time, monotonic=time.monotonic):
    """Run in the active turn, one cancellable asynchronous Core read at a time.

    read_status(stage, request_id, remaining_seconds) returns a normalized status.
    Its adapter caps HTTP timeouts to the remaining budget, checks exact target
    and request identity, and uses Core with wait_seconds=0. emit(event) must
    deliver progress to the user immediately, not buffer it until the run ends.
    A tool host may drive these callbacks with yielded tool calls. Synchronous
    blocking readers/sleeps are not supported. save must atomically persist one
    sanitized checkpoint and use an exclusive owner lock for the receipt.
    """
    validate(context, checkpoint)
    state = deepcopy(checkpoint)
    if state['status'] != 'monitoring':
        return state
    end = monotonic() + max(0, state['deadline'] - clock())
    task = None

    async def publish(kind):
        state['last_update'] = clock()
        await emit({'kind': kind, 'stage': state['stage'], 'request_id': state['request_id'],
                    'status': state['status'], 'last_status': state['last_status'],
                    'elapsed_seconds': state['elapsed_seconds'], 'deadline': state['deadline'],
                    'poll_interval_seconds': INTERVAL, 'stop_cancels_fusion': False})

    try:
        # Stop wins even before the first announcement or read.
        if not stopped():
            await publish('monitoring_started')
        while state['status'] == 'monitoring':
            now = clock()
            state['elapsed_seconds'] = max(0, now - state['window_started_at'])
            if stopped():
                state.update(status='stopped', stop_reason='user_stop')
                break
            if now >= state['deadline'] or monotonic() >= end:
                state.update(status='timed_out', stop_reason='process_timeout')
                break
            if task is not None and task.done():
                observation = _observation(task.result(), state['request_id'])
                task = None
                changed = observation != state['last_status']
                state.update(last_check=now, last_status=observation, next_check=now + INTERVAL)
                if observation['outcome'] in TERMINAL:
                    state['status'] = observation['outcome']
                save(deepcopy(state))
                if changed:
                    await publish('status_changed')
                if state['status'] != 'monitoring':
                    break
            if state['last_update'] is None or now - state['last_update'] >= HEARTBEAT:
                await publish('heartbeat')
            if task is None and now >= state['next_check']:
                state['last_dispatch'] = now
                save(deepcopy(state))  # Cannot dispatch after failed persistence.
                if stopped():
                    continue
                task = asyncio.create_task(read_status(state['stage'], state['request_id'],
                                                       min(end - monotonic(), state['deadline'] - clock())))
            await wait(min(1, max(0, end - monotonic()), max(0, state['deadline'] - clock())))
    except (asyncio.CancelledError, KeyboardInterrupt):
        state.update(status='interrupted', stop_reason='local_interruption')
    except Exception:
        # Do not persist exception strings containing raw responses or identities.
        state.update(status='interrupted', stop_reason='status_or_host_error')
    finally:
        if task is not None:
            task.cancel()  # Cancels only the local read, never the server job.
            await asyncio.gather(task, return_exceptions=True)
        state['elapsed_seconds'] = max(0, clock() - state['window_started_at'])
        save(deepcopy(state))
    await publish('monitoring_finished')
    return state
