"""Explicit business-column mapping of one reviewed workbook sheet; no writes.

Consumes cap_input_reader output in memory. Does not resolve people, infer an
operation, create a load, execute formula text, or approve a proposal.
"""
import re
import csv
import io
import cap_proposal

FIELDS = {'Content group': 'content_group', 'CAP name': 'name',
          'Description': 'description', 'Who can view': 'visibility',
          'Who manages': 'ownership', 'Central administrators': 'central_override'}


def map_sheet(extracted, *, sheet, header_row=1):
    if (not isinstance(extracted, dict) or extracted.get('reader') not in {'bounded_ooxml_text', 'bounded_csv_business'}
            or extracted.get('instructions_are_data') is not True
            or extracted.get('write_eligible') is not False):
        raise ValueError('Expected bounded Office reader evidence')
    if not isinstance(sheet, str) or not sheet.strip() or type(header_row) is not int or header_row < 1:
        raise ValueError('Select a worksheet and positive header row')
    digest = extracted.get('sha256')
    if not isinstance(digest, str) or not re.fullmatch('[0-9a-f]{64}', digest):
        raise ValueError('Source hash required')
    units = extracted.get('units')
    if not isinstance(units, list) or len(units) > 50000:
        raise ValueError('Invalid extraction units')
    rows, seen = {}, set()
    for unit in units:
        if not isinstance(unit, dict):
            raise ValueError('Invalid extraction unit')
        if unit.get('sheet') != sheet:
            continue
        match = re.fullmatch(r'([A-Z]+)([1-9][0-9]*)', unit.get('cell', ''))
        if not match or unit['cell'] in seen:
            raise ValueError('Ambiguous cell provenance')
        seen.add(unit['cell'])
        rows.setdefault(int(match[2]), {})[match[1]] = unit
    if header_row not in rows:
        raise ValueError('Selected sheet/header has no readable cells')
    columns, fields = {}, set()
    ignored = []
    for column, unit in rows[header_row].items():
        label = unit.get('text', '').strip()
        if unit.get('formula') or unit.get('hidden') or unit.get('merged'):
            raise ValueError('Header needs visible literal confirmation')
        field = FIELDS.get(label)
        if field is None:
            ignored.append(unit['cell'])
            continue
        if field in fields:
            raise ValueError('Duplicate business field headers')
        fields.add(field)
        columns[column] = field
    if 'content_group' not in fields:
        raise ValueError('Content group header required; do not infer ownership')
    mapped, questions = [], []
    for number, cells in sorted(rows.items()):
        if number <= header_row:
            continue
        values, provenance, issues = {}, {}, []
        for column, unit in cells.items():
            if column not in columns:
                continue
            field = columns[column]
            provenance[field] = unit['cell']
            if unit.get('formula') or unit.get('hidden') or unit.get('merged'):
                issues.append({'cell': unit['cell'], 'reason': 'literal_visible_value_required'})
            elif unit.get('storage_type') not in {'s', 'inlineStr', 'str'}:
                issues.append({'cell': unit['cell'], 'reason': 'business_text_required'})
            elif unit.get('text', '').strip():
                values[field] = unit['text']
        if not values and not issues:
            continue
        if len(mapped) + len(questions) >= 100:
            raise ValueError('Review at most100 data rows at a time')
        if not values.get('content_group'):
            issues.append({'reason': 'content_group_required'})
        if issues:
            questions.append({'row': number, 'issues': issues, 'values': values,
                              'cells': provenance, 'review_cells': [
                                  {'cell': u['cell'], 'text': u.get('text', ''),
                                   'formula': bool(u.get('formula')), 'hidden': bool(u.get('hidden')),
                                   'merged': bool(u.get('merged'))}
                                  for col, u in cells.items() if col in columns]})
        else:
            mapped.append({'row': number, 'values': values, 'cells': provenance})
    return {'status': 'review_required', 'source_sha256': digest, 'sheet': sheet,
            'rows': mapped, 'questions': questions, 'ignored_header_cells': ignored,
            'approval': None, 'write_eligible': False,
            'limitations': ['Only explicitly selected sheet and business headers mapped',
                            'Unknown columns are not interpreted; review before accepting',
                            'No contributor resolution, permission grant or Fusion action']}


def map_csv(extracted):
    """Map a bounded UTF-8 CSV extraction, preserving strings and record lines.

    Same business columns as workbooks; no contributor-file upload semantics.
    CSV records, not physical lines, define row selections for draft_creates.
    """
    if (not isinstance(extracted, dict) or extracted.get('reader') != 'utf8_text'
            or extracted.get('instructions_are_data') is not True
            or extracted.get('write_eligible') is not False
            or not str(extracted.get('filename', '')).lower().endswith('.csv')):
        raise ValueError('Expected bounded CSV reader evidence')
    lines = extracted.get('units')
    if not isinstance(lines, list) or len(lines) > 50000:
        raise ValueError('Invalid CSV extraction units')
    for index, line in enumerate(lines, 1):
        if (not isinstance(line, dict) or line.get('line') != index
                or not isinstance(line.get('text'), str)):
            raise ValueError('Sequential CSV line provenance required')
    text = '\n'.join(line['text'] for line in lines)
    if len(text.encode('utf-8')) > 5 * 1024 * 1024:
        raise ValueError('CSV text exceeds intake bound')
    units, record_lines = [], {}
    parser = csv.reader(io.StringIO(text, newline=''), strict=True)
    previous, width = 0, None
    try:
        for number, record in enumerate(parser, 1):
            if number > 101 or len(record) > 64:
                raise ValueError('Review at most100 CSV data records and64 columns')
            if width is None:
                width = len(record)
            if len(record) != width:
                raise ValueError('CSV column count differs from header; provide a rectangular export')
            record_lines[number] = {'start_line':previous + 1, 'end_line':parser.line_num}
            previous = parser.line_num
            for index, value in enumerate(record, 1):
                column, n = '', index
                while n:
                    n, remainder = divmod(n-1,26)
                    column = chr(65+remainder)+column
                units.append({'sheet':'CSV','cell':column+str(number),'text':value,
                              'storage_type':'str'})
    except csv.Error:
        raise ValueError('Malformed CSV; provide a readable rectangular export') from None
    result = map_sheet({**extracted,'reader':'bounded_csv_business','units':units},sheet='CSV')
    result['record_lines'] = record_lines
    return result


def draft_creates(mapping, *, confirmed_rows):
    """Explicit create-only selection; never auto-convert a mixed update workbook."""
    if (not isinstance(mapping, dict) or mapping.get('write_eligible') is not False
            or mapping.get('status') != 'review_required' or mapping.get('questions')
            or mapping.get('ignored_header_cells')):
        raise ValueError('Resolve questions and unmapped headers before create drafting')
    rows = mapping.get('rows', [])
    if (not isinstance(confirmed_rows, list) or not confirmed_rows
            or any(type(n) is not int for n in confirmed_rows)
            or len(set(confirmed_rows)) != len(confirmed_rows)):
        raise ValueError('Explicit unique row selection for create required')
    selected = {r['row']: r for r in rows}
    if any(n not in selected for n in confirmed_rows):
        raise ValueError('Selected row not mapped')
    proposals = []
    for number in confirmed_rows:
        row = selected[number]
        proposals.append({**row['values'], 'intent': 'create',
            'source': 'sha256:' + mapping['source_sha256'] + ' sheet:' + mapping['sheet']
                      + ' row:' + str(number)})
    return cap_proposal.draft(proposals)
