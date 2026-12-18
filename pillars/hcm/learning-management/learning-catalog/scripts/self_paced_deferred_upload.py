"""Size-based file routing and completed background upload handoff to SPL DAT."""
import re
from catalog_access import fingerprint

SOURCE = 'core.attachment_upload_poc.v1'
INLINE_LIMIT = 20_000_000  # Decimal MB; exactly 20 MB stays inline.
MAX_FILE_SIZE = 2_000_000_000  # Local upload guard, not a certified server limit.
MODES = ('background_deferred', 'background_deferred_poc')
FIELDS = ('AsyncTrackerId', 'ContentRepositoryFileShared', 'UploadedFileName', 'Title')


def selected(request, file):
    if 'deferred_upload' in request and 'experimental_deferred_upload' in request:
        raise ValueError('SPL-DEFERRED: supply only one upload receipt')
    receipt = request.get('deferred_upload', request.get('experimental_deferred_upload'))
    if receipt is None:
        if file['length'] > MAX_FILE_SIZE:
            raise ValueError('SPL-DEFERRED: source exceeds the 2 GB local transfer guard')
        return ({'upload_mode': 'background_deferred', 'upload_required': True}
                if file['length'] > INLINE_LIMIT else {})
    downloaded = (isinstance(receipt, dict) and receipt.get('status') == 'verified_upload'
                  and receipt.get('verified_download') == {k: file[k] for k in ('length', 'sha256')}
                  and bool(receipt.get('verified_at')))
    acknowledged = (isinstance(receipt, dict) and receipt.get('status') == 'upload_complete'
                   and receipt.get('stage') == 'upload_complete'
                   and receipt.get('completion_policy') == 'server_acknowledgement'
                   and receipt.get('completion_basis') == 'accepted_upload_journal'
                   and bool(receipt.get('completed_at'))
                   and receipt.get('download_verification') == {'required': False, 'verified': False}
                   and isinstance(receipt.get('upload_response' if receipt.get('transfer_method') == 'single_file' else 'reassembly'), dict))
    if (not isinstance(receipt, dict)
            or receipt.get('source') != SOURCE or not (downloaded or acknowledged)
            or any(receipt.get(k) != request[k] for k in ('environment', 'host', 'principal'))
            or receipt.get('file') != {k: file[k] for k in ('filename', 'length', 'sha256', 'mime')}
            or not re.fullmatch(r'[a-f0-9]{64}', receipt.get('plan_sha256', ''))):
        raise ValueError('SPL-DEFERRED: exact target/principal/file-bound completed Core upload required')
    tracker = receipt.get('tracker_id')
    if (not isinstance(tracker, str) or not tracker or len(tracker) > 256
            or any(c.isspace() or c in '/\\?#|' for c in tracker)):
        raise ValueError('SPL-DEFERRED: invalid tracker identity')
    steps = receipt.get('steps', [])
    chunk_size, chunk_count = receipt.get('chunk_size'), receipt.get('chunk_count')
    if receipt.get('transfer_method') == 'single_file':
        if (receipt.get('single_file_contract') != 'applcore.attachUpload.multipart.v1'
                or not 0 < file['length'] <= 2097152 or chunk_size is not None or chunk_count is not None):
            raise ValueError('SPL-DEFERRED: qualified whole-file transfer receipt required')
        expected = ['tracker_create', 'upload_file']
    else:
        if (type(chunk_size) is not int or type(chunk_count) is not int
                or not 0 < chunk_size <= file['length']
                or acknowledged and chunk_size > 256 * 1024 * 1024
                or chunk_count != (file['length'] + chunk_size - 1) // chunk_size):
            raise ValueError('SPL-DEFERRED: verified server chunk geometry required')
        if not isinstance(steps, list) or len(steps) != chunk_count + 2:
            raise ValueError('SPL-DEFERRED: incomplete or uncertain transfer journal')
        expected = ['tracker_create'] + ['chunk_' + str(i) for i in range(chunk_count)] + ['reassemble']
    response = receipt.get('upload_response' if receipt.get('transfer_method') == 'single_file' else 'reassembly', {})
    if (acknowledged and ('status' not in response or response['status'] not in (None, 200, 201, 204, 'success'))
            or not isinstance(steps, list) or any(not isinstance(s, dict) for s in steps)
            or [s.get('stage') for s in steps] != expected
            or any(s.get('status') != 'accepted' or not s.get('dispatch_at') for s in steps)):
        raise ValueError('SPL-DEFERRED: incomplete or uncertain transfer journal')
    return {'upload_mode': ('background_deferred_poc' if 'experimental_deferred_upload' in request
                            else 'background_deferred'), 'tracker_id': tracker,
            'upload_receipt_fingerprint': fingerprint(receipt)}


def attachment_fields(file):
    return {'AsyncTrackerId': file['tracker_id'], 'ContentRepositoryFileShared': 'false',
            'UploadedFileName': file['filename'], 'Title': file['filename']}


def main():
    """Local route inspection/receipt binding; no Fusion calls or write approval."""
    import argparse
    import json
    from pathlib import Path
    import self_paced_binary_contract as binary
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--request', type=Path, required=True)
    parser.add_argument('--bind-receipt', type=Path)
    parser.add_argument('--output-request', type=Path)
    args = parser.parse_args()
    request = json.loads(args.request.read_text())
    if args.bind_receipt:
        if not args.output_request:
            parser.error('--bind-receipt requires a new --output-request path')
        if 'deferred_upload' in request or 'experimental_deferred_upload' in request:
            raise ValueError('Do not replace an already bound transfer receipt')
        request['deferred_upload'] = json.loads(args.bind_receipt.read_text())
    file = binary.intent(request)
    if args.bind_receipt:
        with args.output_request.open('x') as stream:
            import os
            os.chmod(args.output_request, 0o600)
            json.dump(request, stream, indent=2)
            stream.write('\n')
    from self_paced_workflow import publication_status
    draft_transfer = (publication_status(request) or request.get('final_status_intent')) == 'ORA_DRAFT'
    deferred_route = file.get('upload_mode') in MODES
    print(json.dumps({'route': 'rest_then_dat' if deferred_route or draft_transfer else 'inline_dat',
                      'status': 'upload_required' if file.get('upload_required') or draft_transfer and not deferred_route else 'ready_for_metadata_checks',
                      'raw_bytes': file['length'], 'inline_limit_bytes': INLINE_LIMIT,
                      'format': file['format'], 'file_sha256': file['sha256']}))


if __name__ == '__main__':
    main()
