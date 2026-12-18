"""Current SPL interaction contract. No transport, approval or inferred capability."""
from copy import deepcopy
from html import escape
import json

from catalog_access import fingerprint, validate_envelope

# All stages consume this table; target qualification remains a separate check.
CAPABILITIES = {
    'URL': {'status': 'supported', 'route': 'web_url', 'final_statuses': ('ORA_DRAFT', 'ORA_ACTIVE'),
            'checks': ['registration', 'access', 'url_syntax', 'numbering', 'publication_readback', 'readback']},
    'AICC URL': {'status': 'supported', 'route': 'aicc_url', 'final_statuses': ('ORA_DRAFT', 'ORA_ACTIVE'),
                 'checks': ['registration', 'access', 'url_syntax', 'numbering', 'publication_readback', 'readback']},
    'File': {'status': 'awaiting_qualification', 'route': 'uploaded_file', 'final_statuses': ('ORA_DRAFT', 'ORA_ACTIVE'),
             'final_statuses_by_upload_mode': {'inline_dat': ('ORA_ACTIVE',),
                                               'background_deferred': ('ORA_DRAFT', 'ORA_ACTIVE')},
             'formats': ['PDF', 'MP4', 'PPTX', 'PPSX', 'SCORM 1.2', 'SCORM 2004', 'HACP', 'CMI5'],
             'checks': ['registration', 'access', 'instruction_language', 'binary_size', 'numbering', 'processing', 'readback']},
    'Questionnaire': {'status': 'awaiting_qualification', 'route': 'assessment', 'final_statuses': ('ORA_DRAFT', 'ORA_ACTIVE'), 'checks': ['registration', 'access', 'exact_active_assessment_questionnaire', 'numbering', 'readback']},
}
# No Learning-specific file, DAT or capture ceiling. Core and server limits still apply.
# Optional limits remain injectable for bounded callers and parser regression tests.
MAX_RAW_BYTES = None
MAX_METADATA_BYTES = 1024 * 1024
MAX_DAT_BYTES = None
MAX_EVENT_BYTES = None


def capability(source_kind, *, visibility='Public'):
    result = deepcopy(CAPABILITIES.get(source_kind, {'status': 'unsupported', 'route': None, 'checks': ['source_kind']}))
    from self_paced_visibility import visibility as visibility_code
    if visibility_code(visibility) == 'PRIVATE':
        result['checks'] += ['private_visibility', 'selected_audience_readiness', 'audience_readback']
    return result


def request_capability(request):
    inputs = request.get('inputs', {})
    kind = inputs.get('source_selection', {}).get('source_kind') or ('File' if 'binary_reference' in inputs else 'Questionnaire' if {'questionnaire_number', 'questionnaire_name'} & inputs.keys() else 'AICC URL' if inputs.get('content_format_intent') == 'AICC URL' else 'URL')
    result = capability(kind, visibility='Public' if inputs.get('learningItemVisibility') == 'PUBLIC' else 'Private')
    if kind == 'Questionnaire':
        from self_paced_assessment import purpose
        if purpose(request) == 'Observation Checklist':
            result['route'] = 'observation_checklist'
            result['checks'] = [c.replace('exact_active_assessment_questionnaire', 'exact_active_observation_checklist_questionnaire') for c in result['checks']]
    return result


def publication_status(request):
    """New creation intent is explicit and receipt-bound; legacy requests keep their contract."""
    intent = request.get('publication_intent')
    if intent is None:
        return None
    expected = {'publish': 'ORA_ACTIVE', 'draft': 'ORA_DRAFT'}.get(intent)
    if 'url_publication' in request:
        from self_paced_url_lifecycle import original
        original(request)
        return 'ORA_DRAFT'  # This phase's check; final Active intent stays explicit.
    if (request.get('operation') != 'create' or expected is None
            or request.get('inputs', {}).get('learningItemStatus') != expected
            or request.get('final_status_intent', expected) != expected):
        raise ValueError('SPL-LIFECYCLE: publication intent must match the approved creation status')
    return expected


def require_file_creation_route(request):
    """Reject a Draft promise on the inline route before preparing a new load.

    FileContents creation enters Pending upload -> Pending processing -> Active.
    A verified AsyncTrackerId takes a different server branch. Do not use this
    preflight in readback: accepted receipts retain their original intent and
    must still report a mismatch if an explicitly requested Draft became Active.
    Legacy initial-status-only requests retain their existing readback contract.
    """
    if request.get('operation') != 'create' or request_capability(request)['route'] != 'uploaded_file':
        return
    desired = publication_status(request) or request.get('final_status_intent')
    if desired != 'ORA_DRAFT':
        return
    if not any(key in request for key in ('deferred_upload', 'experimental_deferred_upload')):
        raise ValueError('SPL-LIFECYCLE-ROUTE: inline file processing publishes the item; '
                         'Draft requires a separately verified deferred upload and current lifecycle evidence')
    import self_paced_binary_contract as binary
    from self_paced_deferred_upload import MODES
    file = binary.intent(request)
    if file.get('upload_mode') not in MODES or file.get('upload_required') or not file.get('tracker_id'):
        raise ValueError('SPL-LIFECYCLE-ROUTE: a verified deferred upload is required to preserve Draft')


def require_file_lifecycle(request, evidence, now=None):
    if request_capability(request)['route'] != 'uploaded_file':
        return
    require_file_creation_route(request)
    # Draft publication intent needs the same proof as an explicit final-status
    # promise. Default Active publication keeps its existing runtime checks.
    desired = request.get('final_status_intent') or ('ORA_DRAFT' if publication_status(request) == 'ORA_DRAFT' else None)
    if desired is None:
        return
    proof = evidence.get('foundations', {}).get('file_lifecycle', {})
    if (not validate_envelope(request, proof, now)
            or proof.get('provider') != 'learning-catalog.manage-self-paced-learning'
            or proof.get('source') != 'reviewed_owner_evaluation' or not proof.get('evidence_ref')
            or proof.get('expected_final_status') != desired
            or desired not in ('ORA_DRAFT', 'ORA_ACTIVE')
            or proof.get('processing_effect') not in ('not_required', 'retains_draft', 'becomes_active', 'retains_active')
            or desired == 'ORA_DRAFT' and proof.get('processing_effect') not in ('not_required', 'retains_draft')
            or desired == 'ORA_ACTIVE' and proof.get('processing_effect') == 'retains_draft'):
        raise ValueError('SPL-LIFECYCLE: file creation needs reviewed evidence only for an explicitly requested final status')


def serialized_size(value):
    """Match the public CLI's JSON encoding, including its newline."""
    return len(json.dumps(value, ensure_ascii=False, allow_nan=False).encode('utf-8')) + 1


def check_capture_size(event):
    size = serialized_size(event)
    if MAX_EVENT_BYTES is not None and size > MAX_EVENT_BYTES:
        raise ValueError('SPL-SIZE: serialized Core capture exceeds the bounded session allowance')
    return size


def preflight_source(path):
    """Measure actual source JSON before session startup, without external reads.

    Core still captures independently. Reserve 1 MiB for its bounded Task Hook
    envelope and check its real complete event again before rule evaluation.
    """
    import hashlib
    from pathlib import Path
    from community_create_handoff import shared
    selected = Path(path)
    if (selected.is_symlink() or not selected.is_file()
            or MAX_DAT_BYTES is not None and selected.stat().st_size > MAX_DAT_BYTES):
        raise ValueError('SPL-SIZE: bounded regular source file required')
    data = selected.read_bytes()
    if selected.suffix.lower() == '.dat':
        body = {'records': [], 'nativeSources': [{'source': str(selected), 'text': data.decode('utf-8-sig')}]}
    elif selected.suffix.lower() == '.xlsx':
        reader = shared('spl_size_workbook_reader', 'core/data-loader/scripts/xlsx_sample_workbook.py')
        rows, _, _ = reader.read_xlsx_rows(selected)
        body = {'records': [{'source': str(selected), 'sections': [
            {'discriminator': r[0], 'headers': r[1], 'rows': r[2]} for r in rows]}], 'nativeSources': []}
    else:
        raise ValueError('SPL-SIZE: ordinary current SPL sessions require one prepared DAT or XLSX source')
    size = serialized_size(body)
    if MAX_EVENT_BYTES is not None and size + MAX_METADATA_BYTES > MAX_EVENT_BYTES:
        raise ValueError('SPL-SIZE: serialized input exceeds the bounded session allowance')
    return {'source_sha256': hashlib.sha256(data).hexdigest(), 'serialized_source_bytes': size,
            'reserved_envelope_bytes': MAX_METADATA_BYTES, 'max_event_bytes': MAX_EVENT_BYTES}


def business_summary(request, snapshot=None):
    """Only called after exact captured rows match this request; never grants assent."""
    inputs = request['inputs']
    safe = lambda value: escape(str(value)).replace('|', '&#124;').replace('\n', '<br>').replace('\r', '')
    source = inputs.get('content_url', inputs.get('sourceLaunchURL', request.get('file_resolution', {}).get('source_ref',
                        inputs.get('binary_reference', 'No new content'))))
    if request_capability(request).get('route') in ('assessment', 'observation_checklist'):
        from self_paced_assessment import purpose
        selection = inputs.get('source_selection', inputs)
        source = purpose(request) + ' questionnaire: ' + str(selection.get('questionnaire_name', selection.get('questionnaire_number')))
        if selection.get('questionnaire_version'):
            source += ' (version ' + selection['questionnaire_version'] + ')'
    cap = inputs.get('learningItemCatalogProfileNumber', request.get('cap_number', 'Unresolved'))
    if request.get('cap_intent') == 'system_default':
        cap = str(cap) + ' (system default)'
    options = {
        'Environment': request['environment'],
        'Operation': request['operation'],
        'Title': inputs.get('learningItemTitle', ((snapshot or {}).get('parent') or {}).get('learningItemTitle', request.get('object_key', 'Existing item'))),
        'Format': inputs.get('learningItemTypeIntent', inputs.get('learningItemType', 'Preserved')),
        'Source': source,
        'Catalog profile': cap,
        'Visibility in the Learning Catalog': {'PUBLIC': 'Open', 'PRIVATE': 'Private'}.get(inputs.get('learningItemVisibility'), 'Preserved'),
        'Status': {'ORA_DRAFT': 'Draft', 'ORA_ACTIVE': 'Active (published)'}.get(inputs.get('learningItemStatus'), 'Preserved'),
        'Number': inputs.get('learningItemNumber', 'Generated by Fusion' if request['operation'] == 'create' else request.get('object_key')),
    }
    if request.get('operation') == 'deactivate':
        intent = request['deactivation_intent']
        options.update({'Status': 'Active → Inactive',
            'Deactivation date': intent['date'] + ' (' + intent['administrator_timezone'] + ')',
            'Reason': str((snapshot or {}).get('deactivation', {}).get('meaning') or inputs['learningItemInactiveReasonCode'])
                      + ' [' + inputs['learningItemInactiveReasonCode'] + ']',
            'Content and attachment': 'Preserved; no content write',
            'Scope': 'Immediate deactivation; Fusion processes learner and dependency impact'})
        if snapshot is not None:
            from self_paced_deactivation import impact_summary
            impact = impact_summary(snapshot)
            labels = {'activeCountLearners':'Active learners', 'completedCount':'Completions',
                      'currentCountEnrollments':'Current enrollments', 'currentCountLearners':'Current learners',
                      'preactiveCountLearners':'Preactive learners', 'futureCountLearners':'Future learners',
                      'inProgressCount':'In progress', 'whereUsedCount':'Reported where-used count',
                      'waitlistedLearners':'Waitlisted learners', 'futureCountEnrollments':'Future enrollments'}
            options['Observed usage'] = ', '.join(labels[k] + '=' + v for k, v in impact['usage'].items())
            options['Reported where-used count'] = impact['reported_where_used_count']
            options['Visible dependencies'] = ', '.join(row['number'] for row in impact['visible_dependencies']) or 'None returned'
            options['Impact verification'] = 'Server processing is verified separately; individual learner/dependency outcomes are not certified'
        if 'learningItemStatusComment' in inputs:
            options['Comment'] = inputs['learningItemStatusComment']
    if 'evaluation' in inputs:
        from self_paced_evaluation import intent as evaluation_intent
        evaluation = evaluation_intent(request)
        selection = evaluation['questionnaire_selection']
        options['Evaluation questionnaire'] = selection.get('questionnaire_name', selection.get('questionnaire_number'))
        if selection.get('questionnaire_version'):
            options['Evaluation questionnaire version'] = selection['questionnaire_version'] + ' (unique active code required; version is not a write field)'
        options['Evaluation required'] = 'Yes' if evaluation['requireFeedback'] == 'Y' else 'No'
        options['Evaluation available when'] = evaluation['condition']
    from self_paced_visibility import OVERRIDES
    if any(field in inputs for field in OVERRIDES.values()):
        options['Learning Items That Can Override the Selected Visibility'] = ', '.join(
            label for label, field in OVERRIDES.items() if inputs.get(field) == 'Y') or 'None'
    if request.get('audience_intent'):
        options['Audience'] = '; '.join(r['type'] + ': ' + r['reference']['value'] for r in request['audience_intent'])
    if request_capability(request)['route'] == 'aicc_url':
        options['Content format'] = 'AICC URL (external player)'
    if request['operation'] == 'create' and request_capability(request)['route'] == 'uploaded_file':
        options['Content format'] = inputs.get('content_format_intent', 'Unresolved')
        for label, key in (('Content display', 'displayMode'), ('Auto launch', 'autoLaunchOnPageOpen'),
                           ('Storage provider', 'storageProviderNumber'), ('Delivery provider', 'deliveryProviderNumber')):
            if key in inputs:
                options[label] = inputs[key]
        resolution = request.get('file_resolution', {}).get('pdf_setup_resolution')
        if resolution and resolution.get('provider_mode') == 'fusion_default':
            options.pop('Storage provider', None)
            options.pop('Delivery provider', None)
            options['Content display'] = next(r['label'] for r in resolution['options']['pdf']['display_modes']
                                              if r['value'] == inputs['displayMode'])
            options['Auto launch'] = {'Y': 'Yes', 'N': 'No'}[inputs['autoLaunchOnPageOpen']]
        elif resolution:
            source = resolution['source']
            options['PDF setup'] = 'Same setup as ' + source['title'] + ' (' + source['number'] + ')'
            options.pop('Storage provider', None)
            options.pop('Delivery provider', None)
            options['Content display'] = next(r['label'] for r in resolution['options']['pdf']['display_modes']
                                              if r['value'] == inputs['displayMode'])
            options['Auto launch'] = {'Y': 'Yes', 'N': 'No'}[inputs['autoLaunchOnPageOpen']]
        options['Initial status'] = options.pop('Status')
        options['After file processing'] = request.get('final_status_intent') or 'Fusion determines status; processing may make the item Active'
    target = publication_status(request)
    if target is not None:
        options['Required final state'] = ('Active (published), with usable content' if target == 'ORA_ACTIVE' else 'Draft')
        if 'After file processing' in options:
            options['After file processing'] = 'Verify the requested parent state and usable content before reporting completion'
    if 'url_publication' in request:
        options['Required final state'] = 'Active (published); Draft creation alone is incomplete'
        options['Publication sequence'] = 'Create Draft, verify ready content, then review a separate activation preview'
        if request['url_publication']['mode'] == 'controlled_acceptance':
            options['Lifecycle qualification'] = 'Controlled trial; this sequence is not yet verified on the target'
    from self_paced_intake import LABELS, INPUT_ONLY
    labels = {value:key for key,value in LABELS.items()}
    optional = {key for key in labels if key not in INPUT_ONLY | {'learningItemNumber', 'learningItemTitle'}}
    for key in sorted(optional & inputs.keys()):
        options[labels[key]] = inputs[key]
    selected_references = request.get('reference_resolution', {}).get('selections', {})
    if selected_references.get('format'):
        options['Format'] = selected_references['format']['Meaning']
    if selected_references.get('languages'):
        options['Languages'] = ', '.join(r['Name'] for r in selected_references['languages'])
    options['Omitted optional fields' if request['operation'] == 'create' else 'Unchanged optional fields'] = ', '.join(
        labels[key] for key in sorted(optional - inputs.keys())) or 'None'
    text = 'Self-paced learning details\n\n| Detail | Value |\n| --- | --- |\n'
    text += '\n'.join('| ' + key + ' | ' + safe(value) + ' |' for key, value in options.items())
    if request.get('operation') == 'create' and request_capability(request)['route'] in ('web_url', 'aicc_url') and target == 'ORA_ACTIVE':
        text += ('\n\nPublication is verified after submission. Fusion may leave the item unpublished or processing; '
                 'a successful load alone is not publication. If that happens, retain the item and receipt, '
                 'pause dependent work, and reconcile without automatically repeating creation.')
    if request.get('operation') == 'update' and snapshot is not None:
        from self_paced_state import proposed
        changes = {k:v for k,v in proposed(request).items() if k not in ('RestAction', 'effectiveOf', 'learningItemNumber')}
        text += '\n\n| Change | Before | After |\n| --- | --- | --- |'
        for key, value in sorted(changes.items()):
            before = snapshot['parent'].get(key)
            if key == 'learningItemCatalogProfileNumber' and snapshot.get('cap_replacement'):
                from self_paced_cap_replacement import summary
                delta = summary(request, snapshot)
                before = delta['before']['name'] + ' (' + delta['before']['learningCatalogProfileNumber'] + ')'
                value = delta['after']['name'] + ' (' + delta['after']['learningCatalogProfileNumber'] + ')'
            text += '\n| ' + safe(labels.get(key, 'Catalog profile' if key == 'learningItemCatalogProfileNumber' else key)) + ' | ' + safe(before) + ' | ' + safe(value) + ' |'
    if request.get('create_linkage') == 'import_key_fusion_generated':
        text += '\n\nIdentity recovery uses guarded discovery. An identical concurrent external create requires reconciliation; this request will not be replayed.'
    return text
