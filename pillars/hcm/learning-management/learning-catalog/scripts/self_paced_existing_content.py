"""Preserve an existing content association during sparse parent maintenance.

Reads attachment identity/metadata through returned links. No file staging,
upload, media processing, learner launch, or assertion of external URL reachability.
"""
from copy import deepcopy

from catalog_access import fingerprint

FILES = frozenset(('ORA_PDF', 'ORA_VIDEO', 'ORA_PPT', 'ORA_SCORM_12', 'ORA_SCORM_2004', 'ORA_CMI5'))
SUPPORTED = FILES | {'ORA_WEBLINK', 'ORA_HACP'}
SOURCE = 'self_paced_existing_content.collect'


def collect(reads, item, collections):
    import self_paced_state as state
    from self_paced_binary_readback import nested_link, ATTACHMENT_FIELDS
    rows = state.page_items(collections['content'])
    if len(rows) != 1 or rows[0].get('type') not in SUPPORTED:
        raise ValueError('SPL-CONTENT: one supported existing content association required')
    child = rows[0]
    if child['type'] == 'ORA_WEBLINK':
        return None
    content_path = state.returned(reads, item, 'child', 'content')
    child_path = nested_link(reads, child, 'self', content_path)
    independent = reads.get(child_path)
    if str(independent.get('contentId')) != str(child.get('contentId')) or independent.get('type') != child['type']:
        raise ValueError('SPL-CONTENT: independent existing content identity differs')
    path = nested_link(reads, independent, 'child', child_path, 'contentBinaries')
    attachments = state.page_items(state.pages(reads, path, {'fields': ATTACHMENT_FIELDS}))
    values = []
    for attachment in attachments:
        href = nested_link(reads, attachment, 'self', path)
        actual = reads.get(href, {'fields': ATTACHMENT_FIELDS})
        if str(actual.get('AttachedDocumentId')) != str(attachment.get('AttachedDocumentId')):
            raise ValueError('SPL-CONTENT: independent attachment identity differs')
        length = state.fields.number(actual.get('UploadedFileLength'))
        if (length <= 0 or actual.get('DatatypeCode') != 'FILE'
                or not actual.get('FileName') or not actual.get('UploadedFileContentType')):
            raise ValueError('SPL-CONTENT: incomplete existing attachment metadata')
        values.append({k: deepcopy(actual.get(k)) for k in ATTACHMENT_FIELDS.split(',')})
    if len(values) > 1 or child['type'] in FILES and len(values) != 1:
        raise ValueError('SPL-CONTENT: exact single-file attachment required')
    return {'source': SOURCE, 'content_id': str(child['contentId']),
            'parent_id': str(item['learningItemId']), 'attachments': values,
            'verification': 'independent_identity_and_metadata; bytes_not_downloaded'}


def ready(fact):
    import self_paced_state as state
    rows = state.page_items(fact['collections']['content'])
    if len(rows) != 1:
        raise ValueError('SPL-CONTENT: exact existing content required')
    row = rows[0]
    if row.get('type') not in SUPPORTED or not row.get('contentId') or row.get('status') != 'ORA_ACTIVE':
        raise ValueError('SPL-CONTENT: supported, active existing content required')
    if row['type'] == 'ORA_WEBLINK':
        return state.content_ready(fact)
    identity = fact.get('existing_content_identity', {})
    if (identity.get('source') != SOURCE or identity.get('content_id') != str(row['contentId'])
            or identity.get('parent_id') != str(fact['parent']['learningItemId'])
            or not isinstance(identity.get('attachments'), list)):
        raise ValueError('SPL-CONTENT: independent existing attachment observation required')
    files = identity['attachments']
    if row['type'] == 'ORA_HACP' and not files:
        state.content.validate_url_format(row.get('sourceLaunchURL', ''))
        if row.get('autoCommit') != 'P' or row.get('displayMode') != 'ORA_WLF_NOT_EMBED':
            raise ValueError('SPL-CONTENT: preserve the qualified AICC URL player/completion settings')
    else:
        # Match imported-file readback: SCORM/cmi5/AICC use runtime commit (P),
        # while PDF, video and presentation content use Y. Never patch this value.
        expected_commit = 'P' if row['type'] in ('ORA_SCORM_12', 'ORA_SCORM_2004', 'ORA_CMI5', 'ORA_HACP') else 'Y'
        if len(files) != 1 or row.get('autoCommit') != expected_commit:
            raise ValueError('SPL-CONTENT: existing file identity and completion setting required')
    return row


def finding(request, fact):
    """Current active content plus complete processing signals, without launch."""
    import self_paced_state as state
    from self_paced_processing import signals
    ready(fact)
    current = signals(fact)
    if (not current['complete'] or current['processing_failure_observed']
            or current['messages'] != 'none_observed' or current['catalog_changes'] != 'none_observed'):
        raise ValueError('SPL-CONTENT: resolve existing messages or catalog changes')
    ref = SOURCE + ':' + fingerprint(fact)
    return {k: deepcopy(fact[k]) for k in ('binding', 'checked_at', 'expires_at')} | {
        'source': SOURCE, 'provider': state.PROVIDER, 'baseline_fingerprint': state.baseline_digest(fact),
        'checks': [{'name': name, 'result': 'pass', 'evidence_ref': ref}
                   for name in ('content_type_supported', 'content_usable')],
        'usability_basis': 'existing_active_association_and_independent_attachment_metadata',
        'external_url_launched': False}
