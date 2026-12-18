"""Verify uploaded-file identity through returned parent/content/attachment links.

No inferred download URL, transport, ESS execution or retry. The route remains
gated until target acceptance supplies this exact independent readback shape.
"""
import base64
import hashlib
from urllib.parse import urlsplit, unquote

import self_paced_state as state
from self_paced_diagnostics import VerificationMismatch

ATTACHMENT_FIELDS = 'AttachedDocumentId,FileName,UploadedFileContentType,UploadedFileLength,CategoryName,DatatypeCode'


def assigned_providers(content):
    from self_paced_pdf_choices import PAIR
    from course_child_eligibility import number
    try:
        return {key: number(content.get(key)) for key in PAIR}
    except (ValueError, AttributeError):
        raise ValueError('SPL-PDF-PROVIDERS: Fusion has not confirmed both PDF providers') from None


def nested_link(reads, item, rel, parent, name=None):
    links = item.get('links', []) + item.get('@context', {}).get('links', [])
    found = {v.get('href') for v in links if v.get('rel') == rel and (name is None or v.get('name') == name)}
    if len(found) != 1 or not isinstance(next(iter(found)), str):
        raise ValueError('SPL-BINARY-READBACK: one returned nested link required')
    href = next(iter(found)); target, host = urlsplit(href), urlsplit(reads.host)
    prefix = urlsplit(parent).path + ('/child/' + name if rel == 'child' else '/')
    if (target.username or target.password or target.query or target.fragment
            or target.scheme and not target.netloc
            or not target.path.startswith('/') or '\\' in unquote(target.path)
            or any(part in ('.', '..') for part in unquote(target.path).split('/'))
            # Fusion returns composite content keys with encoded commas.
            # Allow that separator only; encoded slashes, traversal and double
            # encoding must still fail, and the raw parent prefix must match.
            or unquote(target.path) != target.path.replace('%2C', ',').replace('%2c', ',')
            or target.netloc and (target.scheme, target.hostname, target.port or 443) != (host.scheme, host.hostname, host.port or 443)
            or (target.path != prefix if rel == 'child' else not target.path.startswith(prefix)
                or not target.path[len(prefix):] or '/' in target.path[len(prefix):])):
        raise ValueError('SPL-BINARY-READBACK: returned nested link leaves selected parent')
    return href


def qualified_draft_upload(request, facts, validated_at):
    """Qualify only the immutable, accepted completed-tracker Draft route.

    The caller first validates the submission/facts binding. Lifecycle evidence
    is checked at that original validation time, never refreshed for recovery.
    No private source file or new upload is needed to reconcile the receipt.
    """
    from catalog_access import validate_envelope
    from course_parent_readback import timestamp
    from self_paced_deferred_upload import selected as transfer, MODES
    from self_paced_workflow import publication_status
    selected = facts['child_eligibility']['selected']
    desired = publication_status(request) or request.get('final_status_intent')
    if (request.get('operation') != 'create' or desired != 'ORA_DRAFT'
            or request.get('inputs', {}).get('learningItemStatus') != 'ORA_DRAFT'
            or selected.get('upload_mode') not in MODES or selected.get('upload_required')):
        return False
    bound = transfer(request, selected)
    lifecycle = facts.get('file_lifecycle', {})
    return (bool(bound.get('tracker_id'))
            and all(selected.get(k) == v for k, v in bound.items())
            and validate_envelope(request, lifecycle, timestamp(validated_at))
            and lifecycle.get('provider') == 'learning-catalog.manage-self-paced-learning'
            and lifecycle.get('source') == 'reviewed_owner_evaluation'
            and bool(lifecycle.get('evidence_ref'))
            and lifecycle.get('expected_final_status') == 'ORA_DRAFT'
            and lifecycle.get('processing_effect') == 'retains_draft')


def collect(reads, observed, selected, *, metadata_only=False, qualified_draft=False, verify_download=False):
    """Read server metadata by default; byte comparison is an explicit diagnostic."""
    parent = state.resolve(reads, number_value=observed['parent']['learningItemNumber'],
                           id_value=observed['parent']['learningItemId'])
    content_path = state.returned(reads, parent, 'child', 'content')
    children = state.page_items(observed['collections']['content'])
    if len(children) != 1:
        raise ValueError('SPL-BINARY-READBACK: exactly one content child required')
    child = children[0]
    child_path = nested_link(reads, child, 'self', content_path)
    if not urlsplit(child_path).path.startswith(urlsplit(content_path).path + '/'):
        raise ValueError('SPL-BINARY-READBACK: content link leaves recovered parent')
    independent = reads.get(child_path)
    if str(independent.get('contentId')) != str(child.get('contentId')):
        raise ValueError('SPL-BINARY-READBACK: independent content identity mismatch')
    attachment_path = nested_link(reads, independent, 'child', child_path, 'contentBinaries')
    pages = state.pages(reads, attachment_path, {'fields': ATTACHMENT_FIELDS})
    attachments = state.page_items(pages)
    if len(attachments) != 1:
        raise ValueError('SPL-BINARY-READBACK: exactly one attachment required')
    candidate = attachments[0]
    item_path = nested_link(reads, candidate, 'self', attachment_path)
    if not urlsplit(item_path).path.startswith(urlsplit(attachment_path).path + '/'):
        raise ValueError('SPL-BINARY-READBACK: attachment link leaves content')
    attachment = reads.get(item_path, {'fields': ATTACHMENT_FIELDS})
    if str(attachment.get('AttachedDocumentId')) != str(candidate.get('AttachedDocumentId')):
        raise ValueError('SPL-BINARY-READBACK: independent attachment identity mismatch')
    proof = {'source': 'self_paced_binary_readback.collect_metadata',
        'parent_id': str(parent['learningItemId']), 'content_id': str(independent['contentId']),
        'attachment_id': str(attachment['AttachedDocumentId']), 'filename': attachment.get('FileName'),
        'mime': attachment.get('UploadedFileContentType'), 'category': attachment.get('CategoryName'),
        'datatype': attachment.get('DatatypeCode'), 'reported_length': str(attachment.get('UploadedFileLength')),
        'download_verification': {'required': False, 'verified': False}}
    if selected.get('provider_mode') == 'fusion_default':
        assigned = assigned_providers(independent)
        if any(child.get(key) != value for key, value in assigned.items()):
            raise ValueError('SPL-PDF-PROVIDERS: assigned providers differ between independent reads')
        proof['server_assigned_providers'] = assigned
    _attachment_identity(observed, selected, proof)
    if verify_download:
        full_attachment = reads.get(item_path)
        if str(full_attachment.get('AttachedDocumentId')) != proof['attachment_id']:
            raise ValueError('SPL-BINARY-READBACK: independent attachment identity mismatch')
        data = attachment_bytes(reads, full_attachment, item_path, selected['length'])
        proof.update(source='self_paced_binary_readback.collect', sha256=hashlib.sha256(data).hexdigest(),
                     length=len(data), download_verification={'required': False, 'verified': True})
    verify_attachment(observed, selected, proof, allow_pending_zip=metadata_only, qualified_draft=qualified_draft)
    if metadata_only:
        return proof
    verify(observed, selected, proof)
    return proof


def attachment_bytes(reads, attachment, item_path, expected_length):
    encoded = attachment.get('FileContents')
    if isinstance(encoded, str):
        if len(encoded) > 4 * ((expected_length + 2) // 3):
            raise VerificationMismatch('SPL-BINARY-BYTES', 'attachment.bytes')
        try:
            data = base64.b64decode(encoded, validate=True)
        except ValueError:
            raise VerificationMismatch('SPL-BINARY-BYTES', 'attachment.bytes') from None
    elif encoded is None:
        # The live attachment resource exposes raw bytes through an enclosure,
        # not inline JSON. Follow only its returned link on this exact item.
        href = nested_link(reads, attachment, 'enclosure', item_path + '/enclosure', 'FileContents')
        if urlsplit(href).path != urlsplit(item_path).path + '/enclosure/FileContents':
            raise ValueError('SPL-BINARY-READBACK: wrong attachment enclosure')
        data = reads.get(href, binary=True)
    else:
        raise VerificationMismatch('SPL-BINARY-BYTES', 'attachment.bytes')
    if not isinstance(data, bytes) or len(data) != expected_length:
        raise VerificationMismatch('SPL-BINARY-BYTES', 'attachment.bytes')
    return data


def _attachment_identity(observed, selected, proof):
    """Verify exact parent, content and independently read attachment metadata."""
    children = state.page_items(observed['collections']['content'])
    if (len(children) != 1 or proof.get('source') not in (
            'self_paced_binary_readback.collect', 'self_paced_binary_readback.collect_metadata')
            or proof.get('parent_id') != str(observed['parent']['learningItemId'])
            or proof.get('content_id') != str(children[0].get('contentId'))
            or not proof.get('attachment_id') or proof.get('datatype') != 'FILE'
            or proof.get('reported_length') != str(selected['length'])
            or any(proof.get(k) != selected[k] for k in ('filename', 'mime', 'category'))):
        raise VerificationMismatch('SPL-BINARY-IDENTITY', 'attachment.identity')
    if selected.get('provider_mode') == 'fusion_default':
        from self_paced_pdf_choices import PAIR
        assigned = proof.get('server_assigned_providers')
        if (not isinstance(assigned, dict) or set(assigned) != set(PAIR)
                or assigned_providers(assigned) != assigned_providers(children[0])):
            raise ValueError('SPL-PDF-PROVIDERS: assigned providers are missing or inconsistent')
    if (any(key in proof for key in ('sha256', 'length'))
            and any(proof.get(key) != selected[key] for key in ('sha256', 'length'))):
        raise VerificationMismatch('SPL-BINARY-BYTES', 'attachment.bytes')
    return children[0]


def _pending_zip(parent, child, selected, *, qualified_draft=False):
    # LearningContentAttachmentsUtil maps application/zip to ORA_UNKNOWN;
    # DLAttachmentPostCreateRule moves a bulk upload to Pending Upload/New.
    # See file-content-dataloader-procedure.md#pending-zip-subtype.
    pending_parent = (parent.get('learningItemStatus') == 'ORA_PENDING_UPLOAD'
                      and parent.get('learningItemDraftExists') == 'N')
    draft_parent = (qualified_draft and parent.get('learningItemStatus') == 'ORA_DRAFT'
                    and parent.get('learningItemDraftExists') == 'Y')
    return (selected.get('content_type') in ('ORA_SCORM_12', 'ORA_SCORM_2004', 'ORA_HACP', 'ORA_CMI5')
            and selected.get('mime') == 'application/zip'
            and parent.get('learningItemType') == 'ORA_ONLINE_COURSE'
            and (pending_parent or draft_parent)
            and parent.get('learningItemPublishedExists') == 'N'
            and child.get('type') == 'ORA_UNKNOWN'
            and child.get('status') == 'ORA_NEW' and child.get('autoCommit') == 'Y')


def verify_attachment(observed, selected, proof, *, allow_pending_zip=False, qualified_draft=False):
    """Exact upload identity, including metadata for a pending ZIP.

    Only upload reconciliation can accept the source-backed Unknown/New state.
    Final verification requires the requested subtype and its derived commit mode.
    """
    child = _attachment_identity(observed, selected, proof)
    pending = (allow_pending_zip
               and _pending_zip(observed['parent'], child, selected, qualified_draft=qualified_draft))
    if child.get('type') != selected['content_type'] and not pending:
        raise VerificationMismatch('SPL-BINARY-TYPE', 'content.type', selected['content_type'], child.get('type'))
    return child


def verify(observed, selected, proof):
    child = verify_attachment(observed, selected, proof)
    if (proof.get('source') == 'self_paced_binary_readback.collect'
            and any(proof.get(k) != selected[k] for k in ('sha256', 'length'))
            or proof.get('source') == 'self_paced_binary_readback.collect_metadata'
            and proof.get('download_verification') != {'required': False, 'verified': False}):
        raise VerificationMismatch('SPL-BINARY-BYTES', 'attachment.bytes')
    # ImportAMImpl.saveRepositoryToDB sets P for imported SCORM and cmi5 content.
    # Uploaded HACP also returns P (independent post-media readback, Nov 2026).
    # PDF/video/presentation retain Y.
    # These are readback expectations, never fields patched on the server.
    expected_commit = 'P' if selected['content_type'] in ('ORA_SCORM_12', 'ORA_SCORM_2004', 'ORA_HACP', 'ORA_CMI5') else 'Y'
    if child.get('status') != 'ORA_ACTIVE':
        raise VerificationMismatch('SPL-BINARY-STATUS', 'content.status', 'ORA_ACTIVE', child.get('status'))
    if child.get('autoCommit') != expected_commit:
        raise VerificationMismatch('SPL-BINARY-COMMIT', 'content.autoCommit', expected_commit, child.get('autoCommit'))
    if any(child.get(k) != v for k, v in selected['options'].items()):
        raise VerificationMismatch('SPL-BINARY-OPTIONS', 'content.options')
    return child
