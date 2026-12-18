"""Pure input helpers for the two native balancing FSM tasks; no live operations.

Target lookup, baseline selection, native business validation and Data Loader
approval remain owned by the task workflow. These helpers never infer identity.
"""
from __future__ import annotations

import csv
import io
import xml.etree.ElementTree as ET

TASKS = {
    'FUN_MANAGE_INTERCOMPANY_BALANCING_RULES': 'FUN_BALANCING_INTERCOMPANY_RULE',
    'FUN_MANAGE_LEDGER_BALANCING_OPTIONS': 'FUN_BALANCING_INTRACOMPANY_RULE',
}
CODES = {
    'BalanceByFlag': {'S': 'Summary net', 'D': 'Detail'},
    'ClearingOption': {
        '1A': 'Use clearing company only for intracompany journals',
        '3M': 'Use clearing company for all many-to-many journals',
        '4E': 'Error out if many-to-many journal',
    },
    'ManyToManyOption': {
        '1C': 'Default clearing balancing segment value',
        '2D': 'Default rule',
        '2E': 'Manually entered clearing balancing segment value',
    },
}
DELIMITERS = ('-', '.', '/', ':', ';', '|', '~', '_', ' ')


class InvalidCreateRow(ValueError):
    """A definite input or lookup mismatch local to one source record."""


def native_code(field: str, value: str) -> str:
    """Accept inspected seed codes or exact English meanings, case insensitive."""
    if not isinstance(value, str):
        raise InvalidCreateRow('Code or label must be text')
    choices = CODES.get(field)
    if choices is None:
        raise ValueError('Unsupported code field')
    matches = [code for code, label in choices.items()
               if value.strip().casefold() in (code.casefold(), label.casefold())]
    if len(matches) != 1:
        raise InvalidCreateRow(f'Unrecognized {field}; resolve against target metadata')
    return matches[0]


def segment_lines(value: str, delimiter: str, slots: list[int]) -> str:
    """Split directly, then place COA-ordered values in verified physical slots.

The native service uses 30 SEGMENTn slots and a trailing LF. Empty pieces and
leading zeros are significant. slots must come from target COA metadata, not
an assumed contiguous layout. A supplied native LF cell is preserved elsewhere.
"""
    if not isinstance(value, str) or delimiter not in DELIMITERS:
        raise InvalidCreateRow('Select a supported delimiter and a text account')
    if '\n' in value or '\r' in value:
        raise InvalidCreateRow('Use either native newline input or delimited input')
    if not slots or any(type(s) is not int or not 1 <= s <= 30 for s in slots):
        raise ValueError('Target segment slots must be integers 1 through 30')
    if len(set(slots)) != len(slots):
        raise ValueError('Duplicate target segment slots')
    pieces = value.split(delimiter)
    if len(pieces) != len(slots):
        raise InvalidCreateRow('Account segment count does not match the target COA')
    result = [''] * 30
    for slot, piece in zip(slots, pieces):
        result[slot - 1] = piece
    return '\n'.join(result) + '\n'


AUDIT_FIELDS = {'CreatedBy', 'CreationDate', 'LastUpdatedBy', 'LastUpdateDate', 'LastUpdateLogin'}


class CreateComparison:
    """Shared target schema and complete baseline index for native create comparisons."""

    def __init__(self, task_code, headers, baseline):
        key_sizes = {'FUN_MANAGE_INTERCOMPANY_BALANCING_RULES': 13,
                     'FUN_MANAGE_LEDGER_BALANCING_OPTIONS': 7}
        if task_code not in key_sizes or not headers or len(set(headers)) != len(headers):
            raise ValueError('Verified task and complete target headers required')
        self.key_size = key_sizes[task_code]
        self.fields = set(headers)
        self.business = self.fields - AUDIT_FIELDS
        if not self.business:
            raise ValueError('Missing business columns')
        self.existing = {}
        self.ambiguous = set()
        for key, row in baseline:
            self.check(key, row)
            if key in self.existing:
                self.ambiguous.add(key)
            self.existing[key] = row

    def check(self, key, row):
        if not isinstance(key, tuple) or len(key) != self.key_size:
            raise ValueError('Complete resolved native alternative key required')
        if row.keys() != self.fields or any(not isinstance(row[k], str) for k in self.business):
            raise ValueError('Complete normalized native business values required')

    def is_repeat(self, key, row):
        if key in self.ambiguous:
            raise ValueError('Ambiguous target identity in scoped baseline')
        if key not in self.existing:
            return False
        differences = sorted(k for k in self.business if row[k] != self.existing[key][k])
        if differences:
            raise ValueError(f'existing rule differs in {", ".join(differences)}')
        return True


def select_new_creates(task_code, candidates, baseline, headers):
    """Strict comparison for callers requiring an all-valid batch."""
    comparison = CreateComparison(task_code, headers, baseline)
    if comparison.ambiguous:
        raise ValueError('Ambiguous target identity in scoped baseline')
    new, skipped, seen = [], [], set()
    for number, (key, row) in enumerate(candidates, 1):
        comparison.check(key, row)
        if key in seen:
            raise ValueError(f'Record {number}: duplicate input identity')
        seen.add(key)
        try:
            repeat = comparison.is_repeat(key, row)
        except ValueError as exc:
            raise ValueError(f'Record {number}: {exc}') from exc
        if repeat:
            skipped.append(number)
        else:
            new.append(row)
    return new, skipped


def merge_update(baseline: dict[str, str], changes: dict[str, str], *,
                 identity_fields: set[str], clear_fields: set[str] = frozenset(),
                 nullable_fields: set[str] = frozenset(),
                 writable_fields: set[str]) -> dict[str, str]:
    """Overlay one uniquely matched target row; absent means preserve.

Callers supply verified native key/writable/nullability sets. Blank is not an
implicit clear. A key-changing update must not become an accidental create.
"""
    if not identity_fields or not identity_fields <= baseline.keys():
        raise ValueError('Complete native matching identity required')
    if changes.keys() & clear_fields:
        raise ValueError('Field cannot be both supplied and cleared')
    touched = changes.keys() | clear_fields
    if not touched <= baseline.keys() or not touched <= writable_fields:
        raise ValueError('Unknown or non-writable native field')
    if not clear_fields <= nullable_fields or clear_fields & identity_fields:
        raise ValueError('Unsupported clear or identity change')
    if any(not isinstance(v, str) or not v.strip() for v in changes.values()):
        raise ValueError('Use explicit supported clear for blank; otherwise omit')
    if any(k in identity_fields and v != baseline[k] for k, v in changes.items()):
        raise ValueError('Key-changing update requires a separate lifecycle decision')
    return baseline | changes | {field: '' for field in clear_fields}


class _TaskMetadataTree(ET.TreeBuilder):
    def doctype(self, name, pubid, system):
        raise ValueError('Document type declarations are unsupported in FSM task metadata')


def inspect_task_archive(archive, task_code, *, require_data=True, allow_row_errors=False):
    """Inspect an already safety-checked ZipFile without extracting its members."""
    if task_code not in TASKS:
        raise ValueError('Unsupported balancing task')
    expected = {TASKS[task_code] + '.csv', 'ASM_SETUP_CSV_METADATA.xml'}
    entries = archive.infolist()
    if len(entries) != len(expected) or {entry.orig_filename for entry in entries} != expected:
        raise ValueError('Expected exactly one task CSV and one metadata member')
    members = {entry.filename: archive.read(entry) for entry in entries}
    return inspect_package({'ObjectType': 'TASK', 'ObjectShortName': task_code}, members,
                           task_code, require_data=require_data, allow_row_errors=allow_row_errors)


def inspect_package(metadata: dict[str, str], members: dict[str, bytes],
                    task_code: str, *, require_data: bool = True,
                    allow_row_errors: bool = False) -> dict:
    """Check task-specific contents AFTER shared FSM archive validation.

The caller supplies shared-validated metadata and decoded members. This helper
neither opens ZIPs nor replaces shared safety/status/environment checks. No
private shared or core implementation is imported into the pillar.
"""
    if task_code not in TASKS:
        raise ValueError('Unsupported balancing task')
    if metadata.get('ObjectType') != 'TASK' or metadata.get('ObjectShortName') != task_code:
        raise ValueError('Wrong task metadata')
    member = TASKS[task_code] + '.csv'
    if set(members) != {member, 'ASM_SETUP_CSV_METADATA.xml'}:
        raise ValueError('Unsupported business object/member layout; refresh target contract')
    try:
        parser = ET.XMLParser(target=_TaskMetadataTree())
        root = ET.fromstring(members['ASM_SETUP_CSV_METADATA.xml'], parser=parser)
    except ET.ParseError as exc:
        raise ValueError('Malformed FSM task metadata') from exc
    fields = {}
    for name in ('ObjectType', 'ObjectShortName', 'ProcessType', 'ProcessStatus',
                 'CreatedByFlow', 'ProcessEnv', 'ProcessName', 'ProcessRelease'):
        values = [(element.text or '').strip() for element in root.iter()
                  if element.tag.rsplit('}', 1)[-1] == name]
        if len(values) != 1 or not values[0]:
            raise ValueError(f'Missing or ambiguous FSM task metadata: {name}')
        fields[name] = values[0]
        if name in metadata and fields[name] != metadata[name]:
            raise ValueError(f'Inconsistent FSM task metadata: {name}')
    if fields['ProcessType'] != 'EXPORT' or fields['ProcessStatus'] != 'COMPLETED':
        raise ValueError('Expected a completed FSM task export')
    if fields['CreatedByFlow'] not in ('TASK_CSV', 'TASK_CSV_SERVICE'):
        raise ValueError('Unsupported FSM task export producer')
    object_names = {(element.text or '').strip() for element in root.iter()
                    if element.tag.rsplit('}', 1)[-1] == 'BusinessObjectShortName'}
    if object_names != {TASKS[task_code]}:
        raise ValueError('Missing or inconsistent XML business object for balancing task')
    try:
        reader = csv.reader(io.StringIO(members[member].decode('utf-8-sig'), newline=''), strict=True)
        header = next(reader, None)
        if not header or any(not h or h != h.strip() for h in header) or len(set(header)) != len(header):
            raise ValueError('Empty, ambiguous or duplicate header')
        rows = list(reader)
    except (UnicodeError, csv.Error) as exc:
        raise ValueError('Malformed native CSV') from exc
    bad_widths = [n for n, row in enumerate(rows, 1) if len(row) != len(header)]
    if bad_widths and not allow_row_errors:
        raise ValueError('CSV row width differs from header')
    if require_data and not any(any(cell.strip() for cell in row) for row in rows):
        raise ValueError('Import requires populated rows')
    result = {'task_code': task_code, 'business_object': TASKS[task_code],
            'member': member, 'headers': header, 'row_count': len(rows),
            'release': fields['ProcessRelease']}
    if allow_row_errors:
        result['row_errors'] = {n: 'CSV row width differs from header' for n in bad_widths}
    return result
