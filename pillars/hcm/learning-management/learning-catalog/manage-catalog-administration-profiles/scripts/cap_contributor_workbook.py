"""Private, offline XLSX nomination mapping; no people resolution or writes.

Consumes cap_input_reader.extract output with explicit worksheet/profile/header
selections. The result contains personal data: keep it in memory or owner-only
private storage outside the repository/project. Only summarize() is journalable.
"""
from __future__ import annotations

import re

import cap_contributors


def require(condition, message):
    if not condition:
        raise ValueError(message)


def map_workbook(extracted, selections, *, excluded_sheets=()):
    """Map all populated data rows on each selected sheet to one stable profile ref.

    Each selection: sheet, profile_ref (proposal row ID or verified CAP number),
    person_number_header, optional name_header, header_row (default 1), and an
    explicit ignored_headers list for unrelated columns. Nothing is inferred
    from a sheet name. Unselected populated sheets must be explicitly excluded.
    """
    require(isinstance(extracted, dict) and extracted.get('reader') == 'bounded_ooxml_text'
            and extracted.get('instructions_are_data') is True
            and extracted.get('write_eligible') is False
            and str(extracted.get('filename', '')).lower().endswith(('.xlsx', '.xlsm')),
            'Use bounded workbook extraction')
    digest = extracted.get('sha256')
    require(isinstance(digest, str) and re.fullmatch(r'[0-9a-f]{64}', digest),
            'Source hash required')
    units = extracted.get('units')
    require(isinstance(units, list) and 0 < len(units) <= 50000, 'Invalid workbook units')
    sheets = {}
    for unit in units:
        require(isinstance(unit, dict) and isinstance(unit.get('sheet'), str)
                and unit['sheet'] and isinstance(unit.get('text'), str), 'Invalid worksheet cell')
        cell = unit.get('cell')
        match = re.fullmatch(r'([A-Z]{1,3})([1-9][0-9]{0,6})', cell or '')
        require(match is not None, 'Invalid cell coordinate')
        cells = sheets.setdefault(unit['sheet'], {})
        require(cell not in cells, 'Duplicate cell coordinate')
        cells[cell] = unit
    require(isinstance(selections, list) and 1 <= len(selections) <= 50,
            'Select 1 to 50 worksheets with explicit profile references')
    require(isinstance(excluded_sheets, (list, tuple))
            and all(isinstance(s, str) for s in excluded_sheets)
            and len(set(excluded_sheets)) == len(excluded_sheets), 'Invalid excluded sheets')
    selected, profiles, groups = set(), set(), []
    for selection in selections:
        require(isinstance(selection, dict) and set(selection) <= {
            'sheet', 'profile_ref', 'person_number_header', 'name_header', 'header_row',
            'ignored_headers'}, 'Unsupported worksheet mapping')
        sheet, profile = selection.get('sheet'), selection.get('profile_ref')
        require(isinstance(sheet, str) and sheet in sheets and sheet not in selected,
                'Select each populated worksheet once')
        require(isinstance(profile, str) and re.fullmatch(r'[A-Za-z0-9_-]{1,100}', profile)
                and profile not in profiles, 'Use a distinct stable profile reference per sheet')
        selected.add(sheet)
        profiles.add(profile)
        header_row = selection.get('header_row', 1)
        require(type(header_row) is int and 1 <= header_row <= 1048576, 'Invalid header row')
        number_header, name_header = selection.get('person_number_header'), selection.get('name_header')
        ignored = selection.get('ignored_headers', [])
        require(isinstance(ignored, list) and all(isinstance(h, str) and h for h in ignored),
                'Select ignored column headers explicitly')
        labels = [number_header] + ([name_header] if name_header is not None else []) + ignored
        require(all(isinstance(h, str) and h for h in labels)
                and len(set(labels)) == len(labels), 'Select distinct literal headers')
        rows = {}
        for cell, unit in sheets[sheet].items():
            match = re.fullmatch(r'([A-Z]+)([1-9][0-9]*)', cell)
            require(all(unit.get(flag) is False for flag in ('formula', 'hidden', 'merged')),
                    'Review hidden, merged or formula cells before intake')
            rows.setdefault(int(match[2]), {})[match[1]] = unit
        require(header_row in rows and not any(n < header_row for n in rows),
                'Provide a header-first worksheet without unreviewed preamble rows')
        headers = {}
        for column, unit in rows[header_row].items():
            require(unit.get('storage_type') in {'s', 'inlineStr', 'str'}
                    and unit['text'] in labels and unit['text'] not in headers,
                    'Review unknown, duplicate or non-text headers')
            headers[unit['text']] = column
        require(set(headers) == set(labels), 'A selected header is missing')
        data = [(n, cells) for n, cells in sorted(rows.items()) if n > header_row]
        require(1 <= len(data) <= 10000, 'Supply 1 to 10000 populated data rows per sheet')
        records, identities = [], {}
        for row, cells in data:
            require(set(cells) <= set(headers.values()), 'Data appears beneath an unmapped column')
            number = cells.get(headers[number_header])
            require(number is not None and number.get('storage_type') in {'s', 'inlineStr', 'str'},
                    'Every populated row needs a literal text person number; preserve leading zeros')
            value = number['text']
            require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,127}', value) is not None,
                    'Invalid person number; review the whole sheet')
            name = cells.get(headers[name_header]) if name_header is not None else None
            require(name is None or name.get('storage_type') in {'s', 'inlineStr', 'str'},
                    'Names must be literal text')
            supplied_name = name['text'] if name is not None else None
            if value in identities:
                prior = identities[value]
                require(not prior or not supplied_name or prior == supplied_name,
                        'Repeated person number has conflicting names')
                identities[value] = prior or supplied_name
            else:
                identities[value] = supplied_name
            records.append({'row': row, 'person_number': value, 'supplied_name': supplied_name,
                            'number_cell': number['cell'], 'name_cell': name['cell'] if name else None})
        require(len(identities) <= 50, 'At most 50 unique nominees per profile; no truncation')
        # Reuse the strict intake parser for canonical selector syntax/counts.
        content = ('personNumber\n' + '\n'.join(r['person_number'] for r in records) + '\n').encode()
        parsed = cap_contributors.parse_csv(content, 'personNumber')
        require(parsed['status'] == 'syntax_valid', 'Invalid person-number intake')
        groups.append({'profile_ref': profile, 'sheet': sheet, 'rows': records,
                       'people': [{'kind': 'person_number', 'value': value} for value in parsed['identifiers']],
                       'raw_rows': len(records), 'unique_identifiers': len(identities),
                       'duplicate_rows': len(records) - len(identities)})
    require(not selected.intersection(excluded_sheets)
            and selected.union(excluded_sheets) == set(sheets),
            'Map or explicitly exclude every populated worksheet')
    return {'status': 'review_required', 'source_sha256': digest, 'profiles': groups,
            'excluded_sheet_count': len(excluded_sheets), 'write_eligible': False,
            'identity_resolution': 'pending', 'side_effects': []}


def summarize(mapped):
    """Count/hash projection only; names, profile references and rosters stay private."""
    return {'status': mapped['status'], 'source_sha256': mapped['source_sha256'],
            'profile_count': len(mapped['profiles']),
            'profile_counts': [{key: group[key] for key in
                               ('raw_rows', 'unique_identifiers', 'duplicate_rows')}
                              for group in mapped['profiles']],
            'excluded_sheet_count': mapped['excluded_sheet_count'],
            'identity_resolution': 'pending', 'write_eligible': False}


def bind_existing_profiles(mapped, bindings, *, target, reviewed_mapping_sha256):
    """Private offline handoff after every reviewed parent is independently read.

    Does not resolve people or prepare/approve a load. The existing contributor
    loader must still perform fresh parent/person checks. Bind the whole reviewed
    mapping, not row order or a mutable workbook filename.
    """
    import hashlib
    import json
    import copy
    digest = hashlib.sha256(json.dumps(mapped, sort_keys=True, separators=(',', ':'),
                                      allow_nan=False).encode()).hexdigest()
    require(digest == reviewed_mapping_sha256, 'Reviewed workbook mapping changed')
    require(mapped.get('status') == 'review_required' and mapped.get('write_eligible') is False,
            'Offline reviewed workbook mapping required')
    require(isinstance(target, dict) and set(target) == {'name', 'host'}
            and all(isinstance(v, str) and v for v in target.values()), 'Exact target required')
    groups = mapped.get('profiles')
    require(isinstance(groups, list) and 1 <= len(groups) <= 50, 'Mapped profiles required')
    refs = [g['profile_ref'] for g in groups]
    require(len(set(refs)) == len(refs) and isinstance(bindings, dict)
            and set(bindings) == set(refs), 'Bind every reviewed profile exactly once')
    requests, numbers = [], set()
    for group in groups:
        observed = bindings[group['profile_ref']]
        require(isinstance(observed, dict) and observed.get('environment') == target['name']
                and observed.get('host') == target['host'] and observed.get('status') == 'matched'
                and observed.get('pagination_completed') is True, 'Complete target-bound parent read required')
        rows = observed.get('matches')
        require(isinstance(rows, list) and len(rows) == 1 and isinstance(rows[0], dict),
                'Unique parent readback required')
        root = rows[0]
        number = root.get('learningCatalogProfileNumber')
        require(isinstance(number, str) and re.fullmatch(r'[A-Za-z0-9_-]{1,100}', number)
                and number not in numbers, 'Distinct verified CAP numbers required; review mapping collisions')
        require(root.get('status') == 'ORA_ACTIVE' and root.get('isSystemDefault') == 'N',
                'Existing-parent additions require active nondefault CAPs')
        people = group.get('people')
        require(isinstance(people, list) and 1 <= len(people) <= 50
                and all(isinstance(p, dict) and set(p) == {'kind', 'value'}
                        and p['kind'] == 'person_number' and isinstance(p['value'], str)
                        and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._-]{0,127}', p['value']) for p in people)
                and len({p['value'] for p in people}) == len(people), 'Complete deduplicated nominations required')
        numbers.add(number)
        requests.append({'profile_ref': group['profile_ref'], 'number': number,
                         'people': copy.deepcopy(people),
                         'requires_capacity_plan': len(people) > 20})
    return {'status': 'ready_for_person_resolution', 'environment': copy.deepcopy(target),
            'mapping_sha256': digest, 'requests': requests, 'write_eligible': False,
            'side_effects': [], 'identity_resolution': 'pending'}
