"""Prepare a root-only Location XLSX for the Classroom handoff, without live calls.

The output is a source, not a validated or approved upload artifact. Core Data
Loader still owns live validation, conversion, Task Hook approval and submission.
"""
import argparse
from datetime import datetime, timezone as utc_timezone
import json
import os
from pathlib import Path
import subprocess
import sys
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

ROOT = next(p for p in Path(__file__).resolve().parents if (p / 'core').is_dir())
sys.path.insert(0, str(ROOT / 'core/data-loader/scripts'))
import learning_resource_workbook as workbook
from learning_resource_template import _select_bundled_writer_runtime


def effective_date(value, timezone, now=None):
    """Return an explicit date unchanged or a session-local, labelled default."""
    if value is not None and str(value).strip():
        datetime.strptime(str(value), '%Y/%m/%d')
        return str(value), False
    instant = now or datetime.now(utc_timezone.utc)
    if instant.tzinfo is None:
        raise ValueError('A timezone-aware clock is required')
    try:
        return instant.astimezone(ZoneInfo(timezone)).strftime('%Y/%m/%d'), True
    except ZoneInfoNotFoundError:
        # Windows Python need not ship an IANA database. Reuse the writer runtime's
        # ICU database instead of guessing a local UTC offset or downloading data.
        _select_bundled_writer_runtime()
        node = os.environ.get('DATA_LOADER_ARTIFACT_NODE', 'node')
        code = "const fs=require('fs');const x=JSON.parse(fs.readFileSync(0,'utf8'));const p=new Intl.DateTimeFormat('en-US',{timeZone:x.zone,year:'numeric',month:'2-digit',day:'2-digit'}).formatToParts(new Date(x.instant));const v=k=>p.find(t=>t.type===k).value;process.stdout.write(v('year')+'/'+v('month')+'/'+v('day'));"
        result = subprocess.run([node, '-e', code], input=json.dumps({'zone': timezone, 'instant': instant.isoformat()}),
                                capture_output=True, text=True, timeout=30)
        if result.returncode:
            raise KeyError('Unavailable session timezone: ' + timezone)
        datetime.strptime(result.stdout, '%Y/%m/%d')
        return result.stdout, True


def populated(value):
    return value is not None and str(value).strip() != ''


def root_sheet(sheets, timezone, now=None):
    clock = now or datetime.now(utc_timezone.utc)
    roots = [sheet for sheet in sheets if sheet.title == 'Location']
    if len(roots) != 1 or sheets[0].title != 'Location':
        raise ValueError('Require one Location root worksheet first')
    for sheet in sheets[1:]:
        if any(populated(value) for row in sheet.rows[1:] for value in row):
            raise ValueError('Supplied child/EFF data is outside the Classroom location flow; retain it for correction or a separate request')
    rows = roots[0].rows
    header = list(rows[0]) if rows else []
    if not header or any(not populated(value) for value in header) or len(set(header)) != len(header):
        raise ValueError('Require nonblank unique Location headers')
    data = []
    defaults = []
    for index, row in enumerate(rows[1:], 2):
        if not any(populated(value) for value in row):
            continue
        if len(row) > len(header) and any(populated(value) for value in row[len(header):]):
            raise ValueError('Location row has data beyond its headers')
        data.append((index, list(row[:len(header)]) + [''] * max(0, len(header) - len(row))))
    if not data:
        raise ValueError('Require at least one populated Location row')
    if 'EffectiveStartDate' not in header:
        header.append('EffectiveStartDate')
        for _, row in data:
            row.append('')
    date_index = header.index('EffectiveStartDate')
    for row_number, row in data:
        row[date_index], defaulted = effective_date(row[date_index], timezone, clock)
        if defaulted:
            defaults.append({'rowNumber': row_number, 'field': 'EffectiveStartDate',
                             'value': row[date_index], 'source': 'session-today', 'timezone': timezone})
    keep = [i for i in range(len(header)) if any(populated(row[i]) for _, row in data)]
    compact = [tuple(header[i] for i in keep)]
    compact.extend(tuple(str(row[i]) if row[i] is not None else '' for i in keep) for _, row in data)
    return workbook._Sheet('Location', 'visible', tuple(compact)), defaults


def prepare(source, output, timezone):
    source, output = Path(source), Path(output)
    if source.suffix.lower() != '.xlsx' or output.suffix.lower() != '.xlsx':
        raise ValueError('Use XLSX source and destination paths')
    if output.exists() or source.resolve() == output.resolve():
        raise ValueError('Never overwrite a source or prepared artifact; resume with the existing frozen source')
    sheet, defaults = root_sheet(workbook._read_workbook(source).sheets, timezone)
    output.parent.mkdir(parents=True, exist_ok=True)
    _select_bundled_writer_runtime()
    workbook._write_workbook([sheet], output)
    # Use the shared converter, not a second DAT implementation.
    try:
        content, _ = workbook.xlsx_to_dat(output, root_discriminator='Location', section_discriminators=['Location'])
        if any(len(line) > 4000 for line in content.splitlines()):
            raise ValueError('Location DAT line exceeds 4000 characters; correct supplied values before validation')
    except Exception:
        output.unlink()  # Only the new output from this invocation; source is untouched.
        raise
    return {'source': str(output), 'defaults': defaults, 'validated': False,
            'nextAction': 'core.data-loader validation and Task Hook before upload approval'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--timezone', required=True, help='Configured session IANA timezone')
    args = parser.parse_args()
    try:
        result = prepare(args.input, args.output, args.timezone)
    except (ValueError, OSError, KeyError, workbook.metadata.DataLoadError) as exc:
        print('Classroom location preparation blocked: ' + str(exc), file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
