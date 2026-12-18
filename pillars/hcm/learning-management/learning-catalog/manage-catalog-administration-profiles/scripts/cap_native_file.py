"""Native CAP CSV contract and verified-upload linkage; no network or submission.

A native file remains one criterion. This is not the individual-person CSV parser.
Private callers retain rows/receipts; public summaries expose counts only.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import re
from pathlib import Path

# Preserve the public CAP API while sharing the unchanged byte contract.
import sys
_COMMON = Path(__file__).resolve().parents[3] / 'learning-management-common/scripts'
if str(_COMMON) not in sys.path:
    sys.path.insert(0, str(_COMMON))
from native_person_file import TYPES, MAX_BYTES, MAX_ROWS, check, validate_bytes


def writable(description, fields, omitted):
    check(isinstance(description, dict), 'Current resource description required')
    check(any(a.get('method') == 'POST' for a in description.get('collection', {}).get('actions', [])),
          'Create method not advertised')
    attrs = description.get('attributes')
    check(isinstance(attrs, list) and all(isinstance(a, dict) and isinstance(a.get('name'), str) for a in attrs),
          'Malformed attribute metadata')
    check(len({a['name'] for a in attrs}) == len(attrs), 'Duplicate metadata attributes')
    mapping = {a['name']: a for a in attrs}
    for field in fields:
        a = mapping.get(field, {})
        check(a.get('type') == 'string' and a.get('updatable') is True
              and a.get('allowChanges') in {'always', 'inCreate'}, 'Native create field is unavailable: ' + field)
    for a in attrs:
        check(not a.get('required') or a['name'] in fields or a['name'] in omitted or a.get('defaultValue') is not None,
              'Unresolved native required field: ' + a['name'])


def qualify(criteria, attachment):
    # sourceId is derived from attachment processing, not the transfer tracker.
    # criteriaId is generated. Every other unknown required field still blocks.
    writable(criteria, {'sourceType'}, {'criteriaId', 'sourceId'})
    children = criteria.get('children', {})
    names = set(children) if isinstance(children, dict) else {c.get('name') for c in children if isinstance(c, dict)}
    check('personListAttachment' in names, 'Native attachment child not advertised')
    writable(attachment, {'AsyncTrackerId', 'FileName', 'DatatypeCode'}, {'AttachedDocumentId'})
    return {'status': 'shape_qualified', 'writeEligible': False,
            'limitation': 'Shape only; current parent, grants, upload, exact approval and independent readback remain required'}


def bind_upload(parsed, file, plan, receipt, *, environment, host, principal):
    check(parsed.get('kind') in TYPES and parsed.get('sourceType') == TYPES[parsed['kind']], 'Validated native type differs')
    check(file.get('mime') == 'text/csv' and file.get('filename', '').endswith('.csv'), 'Native attachment must be CSV')
    check(all(file.get(k) == parsed.get(k) for k in ('length', 'sha256')), 'File differs from validated CSV')
    check(isinstance(principal, str) and bool(principal), 'Current authenticated principal required')
    digest = hashlib.sha256(json.dumps(plan, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
    check(receipt.get('source') == 'core.attachment_upload_poc.v1' and receipt.get('status') == 'verified_upload'
          and receipt.get('plan_sha256') == digest and plan.get('file') == file,
          'Verified receipt for the exact transfer plan required')
    check(all(plan.get(k) == expected and receipt.get(k) == expected for k, expected in
              [('environment', environment), ('host', host)]) and receipt.get('principal') == principal,
          'Transfer target or principal differs')
    check(receipt.get('file') == {k: file[k] for k in ('filename', 'length', 'sha256', 'mime')}
          and receipt.get('verified_download') == {k: file[k] for k in ('length', 'sha256')}
          and receipt.get('verified_at') and receipt.get('stage') == 'download_verification',
          'Exact downloaded bytes must be verified')
    tracker = receipt.get('tracker_id')
    check(isinstance(tracker, str) and re.fullmatch(r'[A-Za-z0-9_-]{1,256}', tracker) is not None,
          'Invalid returned tracker identity')
    if receipt.get('transfer_method') == 'single_file':
        check(receipt.get('single_file_contract') == 'applcore.attachUpload.multipart.v1'
              and receipt.get('chunk_size') is None and receipt.get('chunk_count') is None,
              'Qualified whole-file receipt required')
        expected = ['tracker_create', 'upload_file']
    else:
        size, count = receipt.get('chunk_size'), receipt.get('chunk_count')
        check(type(size) is int and type(count) is int and 0 < size <= file['length']
              and count == (file['length'] + size - 1) // size,
              'Verified server chunk geometry required')
        expected = ['tracker_create'] + ['chunk_' + str(i) for i in range(count)] + ['reassemble']
    steps = receipt.get('steps', [])
    check([s.get('stage') for s in steps] == expected and
          all(s.get('status') == 'accepted' and s.get('dispatch_at') for s in steps),
          'Incomplete or uncertain transfer journal')
    # Do not populate sourceId: backend creates its assignment-destination identity.
    return {'sourceType': TYPES[parsed['kind']], 'personListAttachment': [
        {'AsyncTrackerId': tracker, 'FileName': file['filename'], 'DatatypeCode': 'FILE'}]}


def summary(parsed):
    return {k: parsed[k] for k in ('kind', 'sourceType', 'rowCount', 'length', 'sha256', 'writeEligible')}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--file', type=Path, required=True)
    parser.add_argument('--kind', choices=tuple(TYPES), required=True)
    parser.add_argument('--dry-run', action='store_true', required=True)
    args = parser.parse_args()
    import cap_direct_person as person
    source = person.private_file(args.file)
    check(source.suffix == '.csv', 'Use a lowercase .csv extension')
    with source.open('rb') as stream:
        result = validate_bytes(stream.read(MAX_BYTES + 1), args.kind)
    print(json.dumps({'status': 'validated_locally', **summary(result)}))


if __name__ == '__main__':
    main()
