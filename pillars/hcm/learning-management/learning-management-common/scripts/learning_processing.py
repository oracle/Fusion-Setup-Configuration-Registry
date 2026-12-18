"""Learning-local parser transport; Core retains parsing rules and limits.

Each parser has explicit, private stdin/stdout pipes. In particular it never
inherits the approval pipe on which another thread may have a pending Windows
read. Public Core modules and their globals are never modified.
"""
import contextlib
import contextvars
import io
import json
from pathlib import Path
import queue
import struct
from subprocess import Popen, PIPE, DEVNULL, TimeoutExpired
import sys
import threading
import time
import zipfile

ROOT = Path(__file__).resolve().parents[5]
if str(ROOT / 'core/data-loader/scripts') not in sys.path:
    sys.path.insert(0, str(ROOT / 'core/data-loader/scripts'))
import processing_limits as core
import learning_security
_literal_xlsx = contextvars.ContextVar('learning_literal_xlsx', default=False)


def __getattr__(name):
    return getattr(core, name)


def read_source(path, limits=None):
    learning_security.safe_filename(path.name if hasattr(path, 'name') else Path(path).name)
    return core.read_source(path, limits)


def _read_frame(stream, ceiling):
    def exact(size):
        result = bytearray()
        while len(result) < size:
            chunk = stream.read(size - len(result))
            if not chunk:
                raise EOFError('Learning parser connection closed.')
            result.extend(chunk)
        return bytes(result)
    size = struct.unpack('!Q', exact(8))[0]
    if size > ceiling:
        raise core.Error('file-validation', 'Learning parser communication frame exceeds its limit.')
    return exact(size)


def _write_frame(stream, data):
    stream.write(struct.pack('!Q', len(data)))
    stream.write(data)
    stream.flush()


def _json(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False).encode('utf-8')


def worker_events(operation, content, source, *, limits=None, **options):
    """Core-compatible streaming events, including interactive archive reads.

    Captured source bytes, or selected local media references, source labels,
    parser options and numeric limits cross this connection. No credentials,
    target configuration or approval state do.
    """
    if not isinstance(content, (bytes, bytearray)):
        raise core.Error('file-validation', 'Learning parser requires captured binary input.')
    limits = limits or core.current_limits()
    if operation == 'xlsx' and _literal_xlsx.get():
        options['literal_only'] = True
    limits.check('file.maxBytes', len(content), source)
    started = time.monotonic()
    try:
        process = Popen([sys.executable, '-I', '-B', str(Path(__file__).with_name('learning_parser_worker.py'))],
            stdin=PIPE, stdout=PIPE, stderr=DEVNULL)
    except OSError as exc:
        raise core.Error('file-validation', f'{source}: local Learning parser could not start.') from exc
    output, commands = queue.Queue(maxsize=2), queue.Queue(maxsize=1)
    stopping = threading.Event()

    def publish(value):
        while not stopping.is_set():
            try:
                output.put(value, timeout=.1)
                return
            except queue.Full:
                pass

    def write_input():
        try:
            _write_frame(process.stdin, _json({'operation': operation, 'source': str(source),
                'limits': limits.values, 'size': len(content), **options}))
            for offset in range(0, len(content), core.CHUNK):
                process.stdin.write(content[offset:offset + core.CHUNK])
            process.stdin.flush()
            while not stopping.is_set():
                try:
                    command = commands.get(timeout=.1)
                except queue.Empty:
                    continue
                _write_frame(process.stdin, _json(command))
        except (OSError, ValueError) as exc:
            publish(exc)

    def read_output():
        try:
            key = ('csv.maxRecordBytes' if operation == 'csv' else
                   'file.maxBytes' if operation == 'learning-dat' else 'xlsx.maxXmlPartBytes')
            ceiling = 6 * limits[key] + core.CHUNK
            while not stopping.is_set():
                event = json.loads(_read_frame(process.stdout, ceiling))
                if not isinstance(event, dict):
                    raise core.Error('file-validation', 'Learning parser returned an invalid event.')
                if event.get('data'):
                    event['chunk'] = _read_frame(process.stdout, core.CHUNK)
                publish(event)
                if event.get('done') or 'error' in event:
                    return
        except (OSError, ValueError, EOFError, AttributeError, TypeError, core.Error) as exc:
            publish(exc)

    writer = threading.Thread(target=write_input, daemon=True, name='learning-parser-input')
    reader = threading.Thread(target=read_output, daemon=True, name='learning-parser-output')
    try:
        writer.start()
        reader.start()
        while True:
            remaining = max(0, limits['zip.processingTimeoutSeconds'] - (time.monotonic() - started))
            try:
                event = output.get(timeout=remaining)
            except queue.Empty:
                core.Budget(limits, str(source), started=started).check_time()
                continue
            if isinstance(event, BaseException):
                if isinstance(event, core.Error):
                    raise event
                raise core.Error('file-validation', f'{source}: local Learning parser failed before completion.') from event
            if 'error' in event:
                error = event['error']
                raise core.Error(error['stage'], error['error'], response=error.get('response'))
            if event.get('done'):
                return
            command = yield event
            if operation == 'archive' and (event.get('ready') or event.get('member_end')):
                # Approval/metadata idle time is not parser execution time.
                started = time.monotonic()
                commands.put_nowait(command or {'close': True})
    finally:
        stopping.set()
        if process.poll() is None:
            process.terminate()
        try:
            process.wait(timeout=1)
        except TimeoutExpired:
            process.kill()
            process.wait()
        for thread in (writer, reader):
            if thread.ident is not None:
                thread.join(timeout=1)
        for stream in (process.stdin, process.stdout):
            with contextlib.suppress(OSError, ValueError):
                stream.close()


def csv_rows(content, source):
    with contextlib.closing(worker_events('csv', content, source)) as events:
        for event in events:
            yield event['row']


@contextlib.contextmanager
def literal_workbook():
    token = _literal_xlsx.set(True)
    try:
        yield
    finally:
        _literal_xlsx.reset(token)


def dat_rows(content, source='Learning DAT/ZIP', *, single_member=False):
    """Yield member boundaries and bounded pipe-delimited rows in one worker."""
    with contextlib.closing(worker_events('learning-dat', content, source, single_member=single_member)) as events:
        yield from events


def inspect_package(source, *, kind=None, inspect_source=False):
    """Inspect selected media in the worker without buffering large files."""
    options = {'kind': kind, 'inspect_source': inspect_source}
    if isinstance(source, Path):
        options['package_path'] = str(source)
        data = b''
    else:
        data = source
    try:
        with contextlib.closing(worker_events('learning-package', data, 'Learning content package', **options)) as events:
            for event in events:
                if 'package' in event:
                    return event['package']
    except core.Error as error:
        if isinstance(error.response, dict) and error.response.get('learningValueError'):
            raise ValueError(error.message) from error
        raise
    raise core.Error('file-validation', 'Learning package inspection returned no result.')


class TextOutput(core.TextOutput):
    def line(self, value):
        if any(char in value for char in '\r\n\x00'):
            raise core.Error('file-validation', 'Learning DAT instructions must occupy one physical line.')
        return super().line(value)


class GuardedZip(zipfile.ZipFile):
    """Archive metadata locally; bounded Core member reads in our worker.

    Each instance admits its captured bytes independently. No Core validation
    cache or private GuardedZip state is shared with this transport client.
    """
    def __init__(self, content, source='ZIP', *, limits=None):
        self.fp = self._events = None
        self.limits = limits or core.current_limits()
        self.source = str(source)
        self.limits.check('file.maxBytes', len(content), self.source)
        self.limits.check('zip.maxCompressedBytes', len(content), self.source)
        self._events = worker_events('archive', content, source, limits=self.limits)
        try:
            if next(self._events) != {'ready': True}:
                raise core.Error('file-validation', 'Learning archive admission returned an invalid event.')
            zipfile.ZipFile.__init__(self, io.BytesIO(content))
        except BaseException as exc:
            self.close()
            if isinstance(exc, core.Error) and 'BadZipFile:' in str(exc) and not exc.response:
                raise zipfile.BadZipFile(str(exc)) from exc
            raise

    def read(self, name, pwd=None):
        if pwd:
            raise core.Error('file-validation', 'Encrypted archives are unsupported.')
        member = name if isinstance(name, zipfile.ZipInfo) else self.getinfo(name)
        result = io.BytesIO()
        event = self._events.send({'read': self.infolist().index(member)})
        while not event.get('member_end'):
            chunk = event['chunk']
            self.limits.check('file.maxBytes', result.tell() + len(chunk), f'{self.source}:{member.filename}')
            result.write(chunk)
            event = next(self._events)
        return result.getvalue()

    def open(self, *args, **kwargs):
        raise core.Error('file-validation', 'Use bounded archive.read(); raw member streams are not exposed.')

    def close(self):
        events, self._events = self._events, None
        try:
            if events is not None:
                events.close()
        finally:
            super().close()
