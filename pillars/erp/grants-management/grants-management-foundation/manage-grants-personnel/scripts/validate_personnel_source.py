#!/usr/bin/env python3
"""Read-only Grants Personnel identity checks; never prepares or submits files."""
import argparse
import csv
import io
import json
from pathlib import Path
import sys
import zipfile


PARENT = 'ORA_GMS_GRANTS_PERSONNEL.csv'
CHILD = 'ORA_GMS_GRANTS_PERSONNEL_KEYWORD.csv'
PARENT_HEADERS = ['PersonNumber', 'EmailAddress', 'ConflOfInterestCompDate',
                  'ConflictOfInterestComplete', 'EligiblePi', 'DisplayName']
CHILD_HEADERS = ['ORA_GMS_GRANTS_PERSONNEL.PersonNumber',
                 'ORA_GMS_GRANTS_PERSONNEL.EmailAddress', 'KeywordName']
IDENTIFIERS = ('EmailAddress', 'PersonNumber', 'DisplayName')


def issue(code, rows, fields, message):
    return dict(code=code, rows=rows, fields=fields, message=message)


def person_key(person):
    return next(((field, person[field]) for field in IDENTIFIERS
                 if person.get(field, '') != ''), None)


def groups(values):
    result = {}
    for row, key in values:
        result.setdefault(key, []).append(row)
    return [(key, rows) for key, rows in result.items() if len(rows) > 1]


def conflicting_fields(objects, prefix=''):
    fields = []
    for key in sorted({k for obj in objects for k in obj}):
        path = prefix + key
        if all(key in obj and isinstance(obj[key], dict) for obj in objects):
            fields.extend(conflicting_fields([obj[key] for obj in objects], path + '.'))
        elif len({json.dumps(obj[key], sort_keys=True) if key in obj else '<omitted>'
                  for obj in objects}) > 1:
            fields.append(path)
    return fields


def validate_business(value):
    """Validate original business requests before any immutable preparation."""
    if (not isinstance(value, dict) or not isinstance(value.get('requests'), list)
            or not value['requests']
            or type(value.get('consolidateIdentical', False)) is not bool):
        raise ValueError('Expected nonempty requests and optional boolean consolidateIdentical.')
    requests = value['requests']
    issues, keys = [], []
    for number, request in enumerate(requests, 1):
        if not isinstance(request, dict) or not isinstance(request.get('person'), dict):
            raise ValueError('Each request requires a person object.')
        person = request['person']
        if any(not isinstance(person.get(field, ''), str) for field in IDENTIFIERS):
            raise ValueError('Person identifiers must remain text.')
        key = person_key(person)
        if key is None:
            issues.append(issue('MGP.INPUT_MISSING', [number], list(IDENTIFIERS),
                                'Supply a business person identity.'))
        else:
            keys.append((number, key))
    duplicate_groups = groups(keys)
    collapsed = set()
    row_mapping = [[n] for n in range(1, len(requests) + 1)]
    for key, rows in duplicate_groups:
        original = [requests[n - 1] for n in rows]
        # Full JSON equality preserves field presence, clearing, restrictions,
        # child order, language and linkage intent. Never choose first/last.
        identical = len({json.dumps(r, sort_keys=True) for r in original}) == 1
        if not identical:
            fields = conflicting_fields(original)
            issues.append(issue('MGP.INPUT_CONFLICT', rows, fields,
                                'Conflicting requests for the same identity require clarification.'))
        elif not value.get('consolidateIdentical', False):
            issues.append(issue('MGP.DUPLICATE_REQUEST', rows, [key[0]],
                                'Repeated business identity; explicit consolidation is required.'))
        else:
            row_mapping[rows[0] - 1] = rows
            collapsed.update(rows[1:])
    proposed = [(n, r) for n, r in enumerate(requests, 1) if n not in collapsed]
    # Catch aliases even when different higher-priority identifiers were used.
    for field in ('EmailAddress', 'PersonNumber'):
        for _, rows in groups((n, r['person'][field]) for n, r in proposed
                              if r['person'].get(field, '') != ''):
            identities = {person_key(requests[n - 1]['person']) for n in rows}
            if len(identities) > 1:
                issues.append(issue('MGP.INPUT_CONFLICT', rows, [field],
                                    'Shared identifier under different qualified identities; clarify aliases.'))
    for pair, rows in groups((n, (r['person'].get('PersonNumber', ''),
                                  r['person'].get('EmailAddress', ''))) for n, r in proposed):
        if not pair[0] and not pair[1] and len({person_key(requests[n-1]['person']) for n in rows}) > 1:
            issues.append(issue('MGP.BULK_IDENTITY_REQUIRED', rows,
                                ['PersonNumber', 'EmailAddress'],
                                'Different names share blank native references; supply business numbers or emails.'))
    return dict(status='blocked' if issues else 'passed', issues=issues,
                wholePackageHeld=bool(issues),
                originalRowMapping=[] if issues else [row_mapping[n-1] for n, _ in proposed],
                requests=[] if issues else [r for _, r in proposed])


def read_member(archive, name, headers):
    info = archive.getinfo(name)
    if info.file_size > 5_000_000:
        raise ValueError('Task source member exceeds the 5 MB inspection limit.')
    reader = csv.DictReader(io.StringIO(archive.read(name).decode('utf-8-sig'), newline=''))
    if reader.fieldnames != headers:
        raise ValueError('Unexpected native header order.')
    rows = list(reader)
    if any(set(row) != set(headers) or any(v is None for v in row.values()) for row in rows):
        raise ValueError('Malformed native row width.')
    return rows


def validate_native(path):
    """Inspect exact owner-prepared bytes; no rewriting or deduplication."""
    with zipfile.ZipFile(path) as archive:
        if (len(archive.namelist()) != 3 or set(archive.namelist()) !=
                {PARENT, CHILD, 'ASM_SETUP_CSV_METADATA.xml'}):
            raise ValueError('Expected the three exact native package members.')
        parents = read_member(archive, PARENT, PARENT_HEADERS)
        children = read_member(archive, CHILD, CHILD_HEADERS)
    issues = []
    pairs = [(n, (row['PersonNumber'], row['EmailAddress']))
             for n, row in enumerate(parents, 2)]
    for _, rows in groups(pairs):
        issues.append(issue('MGP.DUPLICATE_PARENT_KEY', rows, ['PersonNumber', 'EmailAddress'],
                            'Repeated native parent-reference pair, including blank pairs.'))
    for _, rows in groups((n, person_key(row)) for n, row in enumerate(parents, 2)
                          if person_key(row) is not None):
        issues.append(issue('MGP.DUPLICATE_PARENT_KEY', rows, list(IDENTIFIERS),
                            'Repeated qualified native person identity.'))
    for field in ('EmailAddress', 'PersonNumber'):
        for _, rows in groups((n, row[field]) for n, row in enumerate(parents, 2) if row[field] != ''):
            if len({person_key(parents[n-2]) for n in rows}) > 1:
                issues.append(issue('MGP.INPUT_CONFLICT', rows, [field],
                                    'Shared native stable identifier under conflicting qualified identities.'))
    for n, row in enumerate(parents, 2):
        if person_key(row) is None:
            issues.append(issue('MGP.INPUT_MISSING', [n], list(IDENTIFIERS), 'Missing native parent identity.'))
    child_keys = []
    for n, row in enumerate(children, 2):
        pair = (row[CHILD_HEADERS[0]], row[CHILD_HEADERS[1]])
        child_keys.append((n, (*pair, row['KeywordName'])))
        if sum(p == pair for _, p in pairs) != 1 or pair == ('', ''):
            issues.append(issue('MGP.CHILD_PARENT_INVALID', [n], CHILD_HEADERS[:2],
                                'Child requires nonblank references to exactly one native parent.'))
    for _, rows in groups(child_keys):
        issues.append(issue('MGP.DUPLICATE_PAIR', rows, CHILD_HEADERS,
                            'Repeated native parent/keyword pair.'))
    return dict(status='blocked' if issues else 'passed', issues=issues,
                wholePackageHeld=bool(issues), parentRows=len(parents), childRows=len(children))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--business-input', help='JSON file, or - for stdin; no output files are written.')
    mode.add_argument('--native-archive', help='Exact owner-prepared FSM ZIP; read only.')
    args = parser.parse_args()
    try:
        result = (validate_business(json.loads(sys.stdin.read() if args.business_input == '-'
                                              else Path(args.business_input).read_text()))
                  if args.business_input else validate_native(args.native_archive))
    except (ValueError, OSError, KeyError, zipfile.BadZipFile) as exc:
        result = dict(status='blocked', wholePackageHeld=True,
                      issues=[issue('MGP.SOURCE_INVALID', [], [], type(exc).__name__)])
    print(json.dumps(result, indent=2))
    return 0 if result['status'] == 'passed' else 2


if __name__ == '__main__':
    sys.exit(main())
