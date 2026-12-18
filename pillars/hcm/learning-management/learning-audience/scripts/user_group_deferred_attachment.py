"""Bind a verified Learning Common text upload to a native User Group source.

No network, authentication or file reads. The shared uploader owns transfer and
download verification; Core Data Loader owns subsequent source capture/approval.
"""
import copy
import hashlib
import base64
import re


def verify_binding(binding, *, target):
    receipt, file, principal = binding['receipt'], binding['file'], binding['principal']
    if (receipt.get('source') != 'core.attachment_upload_poc.v1'
            or receipt.get('status') != 'verified_upload'
            or receipt.get('environment') != target.get('environment')
            or receipt.get('host') != target.get('origin')
            or not principal or receipt.get('principal') != principal
            or receipt.get('file') != file
            or file.get('mime') != 'text/plain'
            or not 0 < file.get('length', 0) <= 10 * 1024 * 1024
            or receipt.get('verified_download') != {k: file[k] for k in ('length', 'sha256')}
            or not re.fullmatch('[a-f0-9]{64}', receipt.get('plan_sha256', ''))
            or not receipt.get('verified_at')):
        raise ValueError('Require an exact target/principal/text-file-bound verified upload receipt.')
    tracker = receipt.get('tracker_id')
    if (not isinstance(tracker, str) or not tracker or len(tracker) > 256
            or any(c.isspace() or c in '/\\?#|' for c in tracker)):
        raise ValueError('Invalid verified tracker identity.')
    if receipt.get('transfer_method') == 'single_file':
        if (receipt.get('single_file_contract') != 'applcore.attachUpload.multipart.v1'
                or file['length'] > 2097152 or receipt.get('chunk_size') is not None
                or receipt.get('chunk_count') is not None):
            raise ValueError('Require a qualified whole-file receipt.')
        stages = ['tracker_create', 'upload_file']
    else:
        size, count = receipt.get('chunk_size'), receipt.get('chunk_count')
        if (type(size) is not int or not 0 < size <= file['length']
                or type(count) is not int or count != (file['length'] + size - 1) // size):
            raise ValueError('Require exact accepted chunk geometry.')
        stages = ['tracker_create'] + ['chunk_' + str(i) for i in range(count)] + ['reassemble']
    steps = receipt.get('steps', [])
    if ([s.get('stage') for s in steps] != stages
            or any(s.get('status') != 'accepted' or not s.get('dispatch_at') for s in steps)):
        raise ValueError('Incomplete or uncertain upload journal cannot authorize tracker use.')
    return tracker


def prepare_deferred(prepared, receipts, *, target, principal, schema):
    """Replace inline bytes only after exact verified transfer; retain source keys."""
    from user_group_person_attachment import attachment_section, validate_children
    section = attachment_section(schema)
    rows = [c for c in prepared['children'] if c['section'] == section]
    if not rows or set(receipts) != {c['row_ref'] for c in rows}:
        raise ValueError('Supply exactly one receipt per retained native list attachment.')
    if 'AsyncTrackerId' not in schema.sections_by_discriminator[section].attribute_names:
        raise ValueError('Current loader template lacks AsyncTrackerId.')
    result = copy.deepcopy(prepared)
    bindings = {}
    for child in result['children']:
        if child['section'] != section:
            continue
        row = child['values']
        data = base64.b64decode(row['FileContents'], validate=True)
        file = {'filename': row['FileName'], 'mime': 'text/plain', 'length': len(data),
                'sha256': hashlib.sha256(data).hexdigest()}
        binding = {'receipt': copy.deepcopy(receipts[child['row_ref']]), 'file': file, 'principal': principal}
        row['AsyncTrackerId'] = verify_binding(binding, target=target)
        del row['FileContents']
        bindings[child['row_ref']] = binding
    result['deferred_bindings'] = bindings
    validate_children(result['children'], schema, deferred_bindings=bindings, target=target)
    return result
