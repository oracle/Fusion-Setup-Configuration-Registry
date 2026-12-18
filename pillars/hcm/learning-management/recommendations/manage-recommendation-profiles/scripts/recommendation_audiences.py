"""Resolve supplied person-list snapshots locally; never fetch or upload lists.

Like Learning Audience, lists expand to ordinary resolved ORA_PERSON criteria.
The caller retains Core ownership of scoped reads and immutable load approval.
"""
import copy
import importlib.util
from pathlib import Path
import re
import sys
import unicodedata
import zipfile
import zlib
from xml.etree import ElementTree as ET

import recommendation_contract as C
import recommendation_references as R

LIST_FIELDS = {'Person number list': 'number', 'Person email list': 'email'}
MAX_PEOPLE = 10000

# Reuse Learning Audience's pure identity rules; its transport is not invoked.
_path = Path(__file__).resolve().parents[3] / 'learning-audience/scripts/person_resolution.py'
_spec = importlib.util.spec_from_file_location('recommendation_person_rules', _path)
_people = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_people)


def entries(audience, attachment=None):
    C.require(isinstance(audience, dict) and set(audience) in ({'method', 'reference'}, {'method', 'reference', 'representation'})
              and audience['method'] in LIST_FIELDS, 'Expected a typed person list')
    C.require(audience.get('representation', 'expanded_people') in ('native_file', 'expanded_people'),
              'Unknown person-list representation')
    value = audience['reference']
    C.require(isinstance(value, str) and value.strip() and len(value) <= 1000000,
              'Expected a bounded nonempty person list')
    if value.lstrip().casefold().startswith('file:'):
        name = value[5:]
        C.require(value.startswith('file:') and name and name == name.strip()
                  and not any(c in name for c in '/\\,;:\r\n\x00') and name not in ('.', '..'),
                  'Use one exact registered filename, never a path')
        C.require(isinstance(attachment, dict) and set(attachment) == {'filename', 'sha256', 'entries'}
                  and attachment['filename'] == name and isinstance(attachment['sha256'], str)
                  and re.fullmatch('[0-9a-f]{64}', attachment['sha256']) is not None
                  and isinstance(attachment['entries'], list) and 0 < len(attachment['entries']) <= MAX_PEOPLE,
                  'Attachment requires captured bytes fingerprint and complete parsed entries')
        values = []
        for entry in attachment['entries']:
            C.require(isinstance(entry, dict) and set(entry) == {'value', 'location'}
                      and isinstance(entry['location'], dict), 'Malformed attachment source entry')
            location = entry['location']
            C.require(set(location) in ({'line'}, {'row'}, {'sheet', 'row'}), 'Invalid attachment location')
            C.require(all(type(v) is int and v > 0 for k, v in location.items() if k != 'sheet'),
                      'Invalid attachment row or line')
            if 'sheet' in location: C.text(location['sheet'], 'attachment sheet')
            values.append(entry['value'])
    else:
        C.require(attachment is None, 'Inline lists cannot supply an attachment')
        values = re.split(r'\r\n|[,;\r\n]', value, maxsplit=MAX_PEOPLE)
    result = []
    for raw in values:
        C.require(isinstance(raw, str), 'List identifiers must remain text')
        item = raw.strip()
        C.text(item, 'list entry')
        C.require(not item.startswith(('=', '+', '@')) and not any(
            unicodedata.category(c) in {'Cc', 'Zl', 'Zp'} for c in item), 'Invalid list entry')
        try:
            ref = _people.normalize_reference({'kind': 'email' if audience['method'] == 'Person email list' else 'person_number',
                                               'value': item})
        except ValueError as exc:
            raise C.ContractError('Invalid person-list identifier for the Learning Audience provider') from exc
        result.append(ref['value'])
    C.require(0 < len(result) <= MAX_PEOPLE, 'Person list exceeds the supported bound')
    return result


def _xlsx_attachment_records(data, kind):
    """Keep list preflight and adapt immutable bytes to Core's bounded reader."""
    from user_group_attachments import HEADERS
    from user_group_spreadsheet import _read, workbook
    try:
        sheet = _read(data, list_attachment=True).sheets[0]
    except (zipfile.BadZipFile, zlib.error, ET.ParseError, KeyError, IndexError,
            RuntimeError, NotImplementedError, OverflowError, workbook.metadata.DataLoadError) as exc:
        raise ValueError('Unable to parse the XLSX person-list attachment') from exc
    if not sheet.rows or tuple(sheet.rows[0]) != (HEADERS[kind],):
        raise ValueError(f'XLSX attachment requires exactly one column headed {HEADERS[kind]}')
    # Core now omits empty rows. Do not silently omit an invalid list entry or
    # renumber a later person when converting its sparse result.
    if tuple(sheet.row_numbers) != tuple(range(1, len(sheet.rows) + 1)):
        raise ValueError('Empty attachment rows are not allowed')
    for number, cells in zip(sheet.row_numbers[1:], sheet.rows[1:]):
        yield cells[0], {'sheet': sheet.title, 'row': number}


def capture_attachment(audience, registered_paths):
    """Read only explicitly registered private files using the existing reader.

    The returned bytes fingerprint/locations are retained in the proposal; mapping
    does not reopen the source file. No attachment data is uploaded to Fusion.
    """
    C.require(isinstance(audience, dict) and set(audience) in ({'method', 'reference'}, {'method', 'reference', 'representation'})
              and audience['method'] in LIST_FIELDS and isinstance(audience['reference'], str),
              'Expected typed list attachment')
    C.require(isinstance(registered_paths, list) and registered_paths, 'Explicit private attachment registration required')
    previous_path = list(sys.path)
    try:
        sys.path.insert(0, str(_path.parent))
        from user_group_attachments import AttachmentRegistry
        class RecommendationAttachments(AttachmentRegistry):
            @staticmethod
            def _records(data, suffix, kind):
                if suffix == '.xlsx':
                    return _xlsx_attachment_records(data, kind)
                return AttachmentRegistry._records(data, suffix, kind)

        kind = 'email' if audience['method'] == 'Person email list' else 'person_number'
        people = RecommendationAttachments(registered_paths).people(audience['reference'], kind, sheet_row=1, remaining=MAX_PEOPLE)
    except (OSError, ValueError, TypeError) as exc:
        raise C.ContractError('Private list attachment is missing, ambiguous, unsafe or invalid') from exc
    finally:
        sys.path[:] = previous_path
    first = people[0]['attachment']
    captured = {'filename': first['filename'], 'sha256': first['sha256'],
                'entries': [{'value': row['person']['value'],
                             'location': {k: v for k, v in row['attachment'].items() if k not in ('filename', 'sha256')}}
                            for row in people]}
    entries(audience, captured)
    return captured


def resolve_list(audience, snapshot, scope, *, now, attachment=None):
    """Produce bounded mapping evidence from a complete supplied person snapshot."""
    values = entries(audience, attachment)
    field = LIST_FIELDS[audience['method']]
    members, matches = [], {}
    # Qualify once, then index exact identifiers so large lists stay linear.
    for record in R.records(snapshot, scope, now=now):
        if isinstance(record.get(field), str):
            matches.setdefault(record[field], []).append(record['id'])
    for value in values:
        candidates = matches.get(value, [])
        C.require(len(candidates) == 1, 'Person absent, inaccessible or ambiguous in the complete supplied scope')
        members.append({'reference': value, 'id': candidates[0], field: value})
    result = {'input': copy.deepcopy(audience), 'members': members}
    if attachment is not None: result['attachment'] = copy.deepcopy(attachment)
    return result


def lookup_requests(audience, attachment=None):
    """Describe exact requests for the existing reader; perform no calls."""
    values = entries(audience, attachment)
    kind = 'email' if audience['method'] == 'Person email list' else 'person_number'
    return [{'person': {'kind': kind, 'value': value}} for value in dict.fromkeys(values)]


def resolve_workers(audience, snapshot, scope, *, now, attachment=None):
    """Adapt complete, scoped workersLov pages already read by the selected route.

    Work-email discovery still needs the reader's separate ID recheck before
    execution. This offline adapter never authenticates snapshots or approves them.
    """
    C.require(isinstance(snapshot, dict) and isinstance(snapshot.get('pages'), list), 'Expected supplied worker pages')
    normalized = copy.deepcopy(snapshot)
    for page in normalized['pages']:
        C.require(isinstance(page, dict) and isinstance(page.get('items'), list), 'Malformed worker page')
        converted = []
        for record in page['items']:
            try:
                worker = _people.person_view(record)
            except ValueError as exc:
                raise C.ContractError('Malformed supplied worker identity') from exc
            converted.append({'id': worker['PersonId'], 'number': worker['PersonNumber'],
                              'name': worker['DisplayName'], 'email': worker['WorkEmailAddress']})
        page['items'] = converted
    return resolve_list(audience, normalized, scope, now=now, attachment=attachment)


def person_rows(audience, proof):
    """Cross-check every supplied list entry; no partial expansion on failure."""
    C.require(not audience.get('reference', '').lstrip().casefold().startswith('file:') or audience.get('representation') == 'expanded_people',
              'File representation must explicitly select expanded_people; native_file upload is unqualified')
    C.require(audience.get('representation', 'expanded_people') == 'expanded_people',
              'native_file representation requires a qualified attachment-create provider; no silent expansion')
    C.require(isinstance(proof, dict), 'Expected person-list evidence')
    attachment = proof.get('attachment')
    values = entries(audience, attachment)
    C.require(set(proof) == ({'input', 'members', 'attachment'} if attachment is not None else {'input', 'members'})
              and proof['input'] == audience and isinstance(proof['members'], list)
              and len(proof['members']) == len(values), 'Incomplete or foreign person-list evidence')
    field = LIST_FIELDS[audience['method']]
    output, references = [], {}
    for value, member in zip(values, proof['members']):
        C.require(isinstance(member, dict) and set(member) == {'reference', 'id', field}
                  and member['reference'] == value and member[field] == value,
                  'Person-list evidence must preserve each exact identifier and its order')
        identity = C.identifier(member['id'], 'resolved person ID')
        C.require(value not in references or references[value] == identity,
                  'Repeated person reference resolves inconsistently')
        references[value] = identity
        output.append({'sourceType': 'ORA_PERSON', 'sourceId': identity})
    return output


def analysis_row(audience, proof):
    C.require(isinstance(proof, dict) and set(proof) == {'input', 'sourceType', 'reportName'}
              and proof['input'] == audience and audience['method'] == 'Analysis report criteria'
              and proof['sourceType'] == 'ORA_ANALYSIS' and proof['reportName'] == audience['reference'],
              'Analysis evidence must preserve the exact report name without an invented source ID')
    name = C.text(proof['reportName'], 'reportName')
    C.require(len(name) <= 255 and not any(unicodedata.category(c) in {'Cc', 'Zl', 'Zp'} for c in name),
              'Invalid report name or reportName exceeds 255 characters')
    return {'sourceType': 'ORA_ANALYSIS', 'reportName': name}
