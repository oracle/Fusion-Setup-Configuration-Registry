"""One disposable, offline Learning parser; request pipe is never approval stdin."""
import io
import csv
import json
import re
from pathlib import Path
import sys
import zipfile
from xml.parsers import expat

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / 'core/data-loader/scripts'))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import processing_limits as core
from learning_processing import _read_frame, _write_frame, _json


def _literal_xlsx(data):
    # Admission/DTD/XML/cell limits have already run in scan_zip. Parse in the
    # deadline-bound worker without constructing a second XML tree.
    def start(name, attributes):
        if name.rsplit('}', 1)[-1] == 'f':
            raise core.Error('file-validation', 'Use literal values; formulas are not accepted in bulk intake')
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        for name in archive.namelist():
            if name.startswith('xl/worksheets/') and name.endswith('.xml'):
                parser = expat.ParserCreate(namespace_separator='}')
                parser.StartElementHandler = start
                with archive.open(name) as stream:
                    for chunk in iter(lambda: stream.read(core.CHUNK), b''):
                        parser.Parse(chunk, False)
                    parser.Parse(b'', True)


def _dat_events(data, limits, *, single_member=False):
    # Reuse Core's strict syntax/record/field-count admission before the C CSV
    # decoder allocates rows. Collapse ordinary character runs only for that
    # syntax pass, so large native Base64 fields do not require Python work per
    # character. Original bytes are retained separately and parsed unchanged.
    values = dict(limits.values)
    # Native DAT may contain inline Base64 larger than a CSV cell. Its trusted
    # ceiling is the configured file budget, never the supplied stream length.
    values['csv.maxFieldBytes'] = values['csv.maxRecordBytes'] = limits['file.maxBytes']
    dat_limits = core.Limits(tuple(values.items()))
    def rows(chunks, source):
        yield {'dat_member': source}
        captured = io.BytesIO()
        def syntax():
            first = True
            for chunk in chunks:
                limits.check('file.maxBytes', captured.tell() + len(chunk), source)
                captured.write(chunk)
                if first:
                    chunk = chunk.removeprefix(b'\xef\xbb\xbf')
                    first = False
                yield re.sub(rb'[^"|\r\n]+', b'x', chunk).replace(b'|', b',')
        for _ in core.csv_rows_local(syntax(), dat_limits, source):
            pass
        captured.seek(0)
        # This is a disposable single-parser process. The trusted configured
        # ceiling is never installed in the host's process-global CSV state.
        csv.field_size_limit(limits['file.maxBytes'])
        with io.TextIOWrapper(captured, encoding='utf-8-sig', newline='') as stream:
            for row in csv.reader(stream, delimiter='|', strict=True):
                yield {'dat_row': row}
    if zipfile.is_zipfile(io.BytesIO(data)):
        core.scan_zip(data, limits, 'Learning DAT ZIP')
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            members = [item for item in archive.infolist() if item.filename.lower().endswith('.dat')]
            if not members or len({m.filename.casefold() for m in members}) != len(members):
                raise ValueError('Ambiguous or missing DAT members')
            if single_member and (len(archive.infolist()) != 1 or len(members) != 1
                    or '\\' in members[0].filename or members[0].filename.startswith('/')
                    or re.match(r'^[A-Za-z]:', members[0].filename)
                    or any(part in ('', '.', '..') for part in members[0].filename.split('/'))):
                raise ValueError('Single safe DAT member required for this content artifact')
            budget = core.Budget(limits, 'Learning DAT ZIP')
            for member in members:
                yield from rows(core.member_chunks(archive, member, budget, member.filename), member.filename)
    else:
        yield from rows((data[i:i + core.CHUNK] for i in range(0, len(data), core.CHUNK)), 'Learning DAT')


def main():
    def emit(event):
        event = dict(event)
        chunk = event.pop('chunk', None)
        _write_frame(sys.stdout.buffer, _json(event))
        if chunk is not None:
            _write_frame(sys.stdout.buffer, chunk)
    request = {}
    try:
        request = json.loads(_read_frame(sys.stdin.buffer, core.CHUNK))
        limits = core.Limits(tuple(tuple(item) for item in request['limits']))
        source, operation, size = request['source'], request['operation'], request['size']
        limits.check('file.maxBytes', size, source)
        content = io.BytesIO()
        while content.tell() < size:
            chunk = sys.stdin.buffer.read(min(core.CHUNK, size - content.tell()))
            if not chunk:
                raise EOFError('Incomplete captured source.')
            content.write(chunk)
        data = content.getvalue()
        del content
        with core.scope(limits):
            if operation == 'csv':
                for row in core.csv_rows_local((data[i:i + core.CHUNK] for i in range(0, len(data), core.CHUNK)), limits, source):
                    emit({'row': row})
            elif operation == 'xlsx':
                core.scan_zip(data, limits, source)
                if request.get('literal_only'):
                    _literal_xlsx(data)
                import xlsx_sample_workbook as workbook
                set_commands = False
                for event in workbook._workbook_events(data, source, request.get('adf_rest_dates', False)):
                    if 'sheet' in event:
                        set_commands = event['state'] == 'visible' and ' '.join(event['sheet'].split()).casefold() in ('set commands', 'setcommands')
                    elif set_commands and 'values' in event and any(
                            any(char in value for char in '\r\n\x00') for value in event['values'].values()):
                        raise core.Error('file-validation', 'Learning Set Commands cells must occupy one physical line.')
                    emit(event)
            elif operation == 'learning-dat':
                for event in _dat_events(data, limits, single_member=request.get('single_member', False)):
                    emit(event)
            elif operation == 'learning-package':
                sys.path.insert(0, str(ROOT / 'pillars/hcm/learning-management/learning-catalog/scripts'))
                import self_paced_binary_contract as binary
                selected = Path(request['package_path']) if 'package_path' in request else data
                if request.get('inspect_source'):
                    result = binary._inspect_source_local(selected)
                else:
                    result = binary._check_package_local(selected, {'format': request['kind']})
                emit({'package': result})
            elif operation in ('zip', 'archive'):
                core.scan_zip(data, limits, source)
                if operation == 'archive':
                    with zipfile.ZipFile(io.BytesIO(data)) as archive:
                        emit({'ready': True})
                        while True:
                            command = json.loads(_read_frame(sys.stdin.buffer, core.CHUNK))
                            if command.get('close'):
                                break
                            member = archive.infolist()[command['read']]
                            for chunk in core.member_chunks(archive, member, core.Budget(limits, source), f'{source}:{member.filename}'):
                                emit({'data': True, 'chunk': chunk})
                            emit({'member_end': True})
            else:
                raise core.Error('input-validation', 'Unsupported Learning parser operation.')
        emit({'done': True})
        return 0
    except BaseException as exc:
        domain_error = isinstance(exc, ValueError) and isinstance(request, dict) and request.get('operation') == 'learning-package'
        error = exc if isinstance(exc, core.Error) else core.Error('file-validation',
            str(exc) if domain_error else f'Unable to parse input: {type(exc).__name__}: local parser rejected the input.',
            response={'learningValueError': True} if domain_error else None)
        try:
            emit({'error': error.as_dict()})
        except (OSError, ValueError):
            pass
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
