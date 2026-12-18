#!/usr/bin/env python3
"""Assess named CSV/TSV tables with the same linked-profile rules as XLSX."""
import argparse
import csv
import io
import json

import recommendation_bulk as B
import recommendation_intake as I


def assess(texts, context, *, delimiter=',', defaults=None):
    I.require(isinstance(texts, dict) and texts and set(texts) <= set(B.LAYOUT['sheets']), 'Unknown or missing named input tables')
    I.require(delimiter in (',', '\t'), 'Choose CSV or TSV')
    I.require(all(isinstance(t, str) for t in texts.values()), 'Table content must be text')
    I.require(sum(len(t.encode('utf-8')) for t in texts.values()) <= B.MAX_BYTES, 'Input tables exceed size limit')
    tables = {}
    for name, fields in B.LAYOUT['sheets'].items():
        if name not in texts:
            tables[name] = [[{'value': h, 'type': 's'} for h in fields]]
            continue
        reader = csv.reader(io.StringIO(texts[name].lstrip('\ufeff')), delimiter=delimiter, strict=True)
        rows = []
        try:
            for row in reader:
                I.require(len(rows) < B.MAX_ROWS - 4 and len(row) <= B.MAX_COLUMNS, 'Table exceeds row/column bounds')
                rows.append([{'value': v, 'type': 'f' if v.lstrip().startswith('=') else 's'} for v in row])
        except csv.Error as exc:
            raise I.IntakeError('Malformed delimited table') from exc
        I.require(rows, 'Missing table headers')
        tables[name] = rows
    result = B.parse_tables(tables, context, defaults=defaults, workbook_fingerprint=I.digest(texts))
    # XLSX parser numbers its header as row 5. Delimited records start at row 1.
    # CSV record positions, not physical lines, remain stable for quoted newlines.
    def positions(value):
        if isinstance(value, dict):
            if 'sheet' in value and 'row' in value and type(value['row']) is int:
                value['row'] -= 4
                value['format'] = 'csv_record' if delimiter == ',' else 'tsv_record'
            for item in value.values(): positions(item)
        elif isinstance(value, list):
            for item in value: positions(item)
    positions(result)
    # Bind the final source-position representation, delimiter and defaults as well.
    result['proposalFingerprint'] = I.digest({'texts': texts, 'delimiter': delimiter, 'context': context, 'defaults': defaults})
    result['inputFormat'] = 'CSV' if delimiter == ',' else 'TSV'
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, help='Private JSON with named table text, context and optional defaults')
    parser.add_argument('--dry-run', required=True, action='store_true')
    args = parser.parse_args()
    try:
        with open(args.input) as stream: data = json.load(stream)
        I.require(set(data) <= {'texts', 'context', 'defaults', 'delimiter'}, 'Unknown input fields')
        result = assess(**data)
        print(json.dumps(result, indent=2))
        return 0 if result['status'] == 'local_ready' else 1
    except (I.IntakeError, ValueError, TypeError, KeyError, OSError):
        print(json.dumps({'status': 'blocked', 'liveReady': False, 'failureClass': 'input validation'}))
        return 1


if __name__ == '__main__': raise SystemExit(main())
