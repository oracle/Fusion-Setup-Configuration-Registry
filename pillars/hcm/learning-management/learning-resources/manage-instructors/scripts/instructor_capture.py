"""Exact creation proposal cross-checks for captured source and archive diagnostics."""
import csv
import io
from pathlib import Path
import zipfile
from instructor_validation import BUSINESS_OBJECT, verify_proposal, fail, identifier

def inspect_archive(archive, proposal):
    """Business cross-check AFTER shared conversion/validation, not a DAT template.

    Accept the root/personId route with an explicitly retained supplier reference. Selected Set ownership is compared exactly with the proposal. DFF
    mapping still needs verified authoring before accepting those fields.
    """
    body = verify_proposal(proposal)
    try:
        with zipfile.ZipFile(archive) as zipped:
            infos = zipped.infolist()
            if len(infos) != 1 or infos[0].filename != BUSINESS_OBJECT + ".dat" or infos[0].file_size > 1024 * 1024:
                fail("input_validation", "Expected one bounded instructor DAT member, no child or path entries.")
            lines = list(csv.reader(io.StringIO(zipped.read(infos[0]).decode("utf-8-sig")), delimiter="|", quoting=csv.QUOTE_NONE))
    except (OSError, zipfile.BadZipFile, UnicodeError):
        fail("artifact_persistence", "Could not read instructor archive.")
    if (not lines or lines[0][:2] != ["METADATA", BUSINESS_OBJECT]
            or len(set(lines[0][2:])) != len(lines[0][2:])
            or not {'personId', 'RestAction'} <= set(lines[0][2:])
            or set(lines[0][2:]) - {'personId', 'RestAction', 'trainingSupplierId', 'setId'}):
        fail("unverified_contract", "Archive must contain personId, RestAction and optional trainingSupplierId/setId only.")
    fields, actual = lines[0][2:], []
    for row in lines[1:]:
        if len(row) != len(lines[0]) or row[:2] != ["MERGE", BUSINESS_OBJECT]:
            fail("input_validation", "Archive contains a non-create or malformed row.")
        values = dict(zip(fields, row[2:]))
        if values.pop("RestAction") != "POST":
            fail("unsupported", "Only explicit create RestAction POST is allowed.")
        identifier(values["personId"])
        if 'setId' in values:
            identifier(values['setId'])
        if values.get("trainingSupplierId"):
            identifier(values["trainingSupplierId"])
        elif "trainingSupplierId" in values:
            del values["trainingSupplierId"]
        actual.append(values)
    expected = [r["inputs"] for r in body["rows"]]
    if actual != expected or not actual or len({r["personId"] for r in actual}) != len(actual):
        fail("stale_proposal", "Archive rows do not exactly match the current proposed people and order.")
    import hashlib
    return {"archiveSha256": hashlib.sha256(Path(archive).read_bytes()).hexdigest(),
            "proposalFingerprint": proposal["fingerprint"], "operation": "create",
            "environment": body["environment"], "rowCount": len(actual),
            "businessObject": BUSINESS_OBJECT}


def inspect_captured(event, proposal):
    """Cross-check Core's current captured XLSX rows without generating an archive.

    The result is a domain rule check, not a permission or persisted approval.
    VILT/attachments are separate operations and may not enter this root load.
    """
    body = verify_proposal(proposal)
    if (not isinstance(event, dict) or event.get('state') != 'awaiting_task_rules'
            or event.get('nativeSources') or not isinstance(event.get('records'), list)
            or not event['records']):
        fail('input_validation', 'Use structured XLSX records from the current live Core rules event.')
    actual = []
    for record in event['records']:
        if (not isinstance(record, dict) or record.get('setCommands')
                or not isinstance(record.get('sections'), list) or not record['sections']):
            fail('input_validation', 'Captured instructor source sections are missing.')
        for section in record['sections']:
            if not isinstance(section, dict) or section.get('discriminator') != BUSINESS_OBJECT or section.get('directives'):
                fail('unsupported', 'The creation source may contain only instructor root rows, without directives.')
            headers, rows = section.get('headers'), section.get('rows')
            if (not isinstance(headers, (list, tuple)) or not all(isinstance(h, str) for h in headers)
                    or len(set(headers)) != len(headers)
                    or not {'personId', 'RestAction'} <= set(headers)
                    or set(headers) - {'personId', 'RestAction', 'trainingSupplierId', 'setId'}
                    or not isinstance(rows, (list, tuple))):
                fail('input_validation', 'Captured instructor headers or rows are invalid.')
            for row in rows:
                if (not isinstance(row, (list, tuple)) or len(row) != len(headers)
                        or not all(isinstance(value, str) for value in row)):
                    fail('input_validation', 'Captured instructor values must preserve exact string identities.')
                values = dict(zip(headers, row))
                if values.pop('RestAction') != 'POST':
                    fail('unsupported', 'Instructor creation requires explicit POST rows.')
                identifier(values['personId'])
                if 'setId' in values:
                    identifier(values['setId'])
                if values.get('trainingSupplierId'):
                    identifier(values['trainingSupplierId'])
                else:
                    values.pop('trainingSupplierId', None)
                actual.append(values)
    if actual != [row['inputs'] for row in body['rows']] or not actual:
        fail('stale_proposal', 'Captured rows differ from the selected people, suppliers or row order.')
    return {'status': 'captured_creation_verified', 'operation': 'create',
            'businessObject': BUSINESS_OBJECT, 'rowCount': len(actual), 'executionAuthorized': False}
