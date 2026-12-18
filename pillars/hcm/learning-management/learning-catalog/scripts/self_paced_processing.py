"""SPL processing evidence interpretation; no job submission or inferred success.

Core owns ESS reads. A global search-ingest receipt is diagnostic context, not
an item-specific catalog processing finding. Empty child lists are not proof.
"""
from catalog_access import validate_envelope
from course_parent_readback import timestamp
import self_paced_fields as fields
from course_field_update import page_items
from catalog_access import fingerprint


def signals(observed, request=None, submission=None):
    """Describe current item signals without inventing a processing/job receipt."""
    parent = {**(observed.get('parent') or {}), **observed.get('diagnostics', {})}
    collections = observed.get('collections', {})
    result = {'content': 'unverified', 'catalog_changes': 'unverified', 'messages': 'unverified',
              'knowledge_indexing': {'requested': parent.get('learningItemNeedsKnowledgeIndexing'),
                                     'status': parent.get('learningItemKnowledgeIndexingStatus')},
              'processing_failure_observed': False}
    result['complete'] = True
    def rows(name):
        try:
            return page_items(collections[name])
        except (ValueError, KeyError, TypeError, AttributeError):
            result['complete'] = False
            return None
    content, changes, messages = (rows(k) for k in ('content', 'changeRequests', 'messages'))
    if content is not None:
        result['content_ids'] = [str(r.get('contentId')) for r in content]
        result['content_states'] = [r.get('status') for r in content]
        result['content_types'] = [r.get('type') for r in content]
        result['content'] = ('active_observed' if content and all(r.get('status') == 'ORA_ACTIVE' for r in content)
                             else 'pending' if any(r.get('status') in ('ORA_NEW', 'ORA_INIT_REPROCESS') for r in content)
                             else 'unverified')
    if changes is not None:
        result['catalog_changes'] = 'requires_owner_evaluation' if changes else 'none_observed'
        if request is not None and request.get('operation') == 'deactivate':
            from self_paced_deactivation import change_requests
            result['catalog_changes'] = change_requests(request, observed, submission)
            result['processing_failure_observed'] = result['catalog_changes'] == 'failed'
    if messages is not None:
        result['message_codes'] = [r.get('messageCode') for r in messages]
        result['messages'] = 'pending' if any(r.get('messageCode') == 'OLC-MSG-102' for r in messages) else 'present' if messages else 'none_observed'
        result['processing_failure_observed'] = result['processing_failure_observed'] or any(str(r.get('messageSeverity', '')).upper() == 'ERROR' for r in messages)
    return result


def operation_scope(request, before, observed):
    """Bind qualification to affected fields, lifecycle, content and learner impact."""
    from self_paced_state import proposed, METRICS
    # Accepted hashes are verified against server bytes; an expired temporary
    # upload file is not a post-load readback dependency.
    payload = proposed(request, verify_content=False)
    parent = observed['parent']
    content = page_items(observed['collections']['content'])
    metrics = page_items(observed['collections']['metrics'])
    if len(metrics) != 1 or str(metrics[0].get('learningItemId')) != str(parent['learningItemId']):
        raise ValueError('SPL-PROCESSING: exact complete usage evidence required')
    counts = {k: str(fields.number(metrics[0][k])) for k in METRICS}
    changes = {k: v for k, v in payload.items() if k not in ('RestAction', 'effectiveOf', 'learningItemNumber')}
    return {'operation': request['operation'], 'prior_status': (before.get('parent') or {}).get('learningItemStatus'),
            'status': parent['learningItemStatus'], 'changed_fields': sorted(changes),
            'intent_fingerprint': fingerprint(changes), 'content_types': sorted({r['type'] for r in content}),
            'content_ids': sorted(str(r['contentId']) for r in content), 'usage': counts,
            'where_used_fingerprint': fingerprint(page_items(observed['collections']['whereUsed']))}


def ess_summary(owner_result):
    """Preserve the provider's raw state and any conflicting normalized flag."""
    result = owner_result.get('execution_result', {})
    raw = result.get('status_payload') or result.get('status') or {}
    state = str(raw.get('state') or '').upper()
    return {'request_id': result.get('requestId'), 'reported_state': state or None,
            'core_success': result.get('success'),
            'classification_discrepancy': state == 'SUCCEEDED' and result.get('success') is False,
            'job_definition': raw.get('jobDefinitionId'),
            'item_processing_verified': False,
            'reason': 'A job state alone does not bind its definition, parameters, item or post-load effects'}


def assess(request, observed, evidence, baseline_fingerprint, now=None, *, before=None, submission=None):
    result = {'status': 'pending_or_unverified', 'kind': 'catalog_changes',
              'reason': 'Independent item-specific catalog processing evidence is unavailable'}
    if not isinstance(evidence, dict):
        return result
    parent = observed.get('parent') or {}
    item_id = str(parent.get('learningItemId', ''))
    if (not validate_envelope(request, evidence, now) or evidence.get('provider') != fields.PROVIDER
            or evidence.get('source') != 'reviewed_owner_evaluation' or not evidence.get('report_reference')
            or evidence.get('baseline_fingerprint') != baseline_fingerprint):
        result['reason'] = 'Processing finding is stale, incomplete or bound to another request/observation'
        return result
    try:
        if timestamp(evidence['checked_at']) < timestamp(observed['checked_at']):
            return result
    except (ValueError, TypeError, KeyError):
        return result
    if evidence.get('processing_kind') != 'catalog_changes':
        result['reason'] = 'Search-index ingestion cannot substitute for item-specific catalog processing'
        return result
    rows = evidence.get('fields')
    row = rows.get('learningItemId') if isinstance(rows, dict) else None
    if not isinstance(row, dict):
        return result
    if row.get('value') != item_id or not row.get('evidence_ref'):
        return result
    checks = row.get('checks', {})
    if not isinstance(checks, dict):
        return result
    # An attributed failure wins over an attempted not-applicable declaration.
    outcome_checks = ('terminal_success', 'content_usable', 'no_pending_changes')
    if row.get('result') == 'fail' or any(isinstance(checks.get(k), dict) and checks[k].get('result') == 'fail'
                                        and checks[k].get('evidence_ref') for k in outcome_checks):
        return {**result, 'status': 'failed', 'reason': 'Independent catalog processing finding reports failure'}
    current = signals(observed, request, submission)
    if current['processing_failure_observed']:
        return {**result, 'status': 'failed', 'reason': 'Independent item messages or change processing report an error; owner review required'}
    if (current.get('complete') is not True or current['content'] != 'active_observed'
            or current['messages'] == 'pending' or current['catalog_changes'] not in ('none_observed', 'terminal_deactivation_observed')):
        return {**result, 'reason': 'Content or change-request processing is pending, incomplete or requires owner evaluation'}
    if evidence.get('completion_basis') == 'qualified_item_state':
        # A qualified item-level terminal witness is sufficient; no synthetic ESS
        # receipt is required. This never infers a contract from status alone.
        required = ('source_contract', 'deployment_contract', 'target_configuration',
                    'operation_completion_contract', 'terminal_success', 'content_usable', 'no_pending_changes')
        try:
            scope_matches = evidence.get('operation_scope') == operation_scope(request, before, observed)
        except (ValueError, KeyError, TypeError, AttributeError):
            scope_matches = False
        if (evidence.get('applicability', 'required') != 'required' or row.get('result') != 'pass'
                or not scope_matches or not all(isinstance(checks.get(k), dict)
                and checks[k].get('result') == 'pass' and checks[k].get('evidence_ref') for k in required)):
            return {**result, 'reason': 'Item-state completion requires exact operation/impact and qualified target contract'}
        return {**result, 'status': 'verified', 'basis': 'qualified_item_state',
                'reason': 'Qualified item-level completion witness matches this operation and observation'}
    if evidence.get('applicability') == 'not_applicable':
        content_types = {r.get('type') for page in observed.get('collections', {}).get('content', [])
                         for r in page.get('items', [])}
        scope = evidence.get('applicability_scope', {})
        expected = {'operation': request['operation'], 'status': parent.get('learningItemStatus'),
                    'learning_item_type': parent.get('learningItemType'),
                    'content_type': next(iter(content_types)) if len(content_types) == 1 else None}
        required = ('source_contract', 'deployment_contract', 'target_configuration',
                    'operation_not_applicable', 'content_usable', 'no_pending_changes')
        if (row.get('result') == 'not_applicable' and scope == expected and expected['content_type']
                and evidence.get('applicability_reason') and all(isinstance(checks.get(k), dict)
                and checks[k].get('result') == 'pass' and checks[k].get('evidence_ref') for k in required)):
            return {**result, 'status': 'not_applicable',
                    'reason': evidence['applicability_reason'], 'source_contract': checks['source_contract']['evidence_ref']}
        result['reason'] = ('Not-applicable processing requires deployment-qualified source, current target '
                            'configuration and exact operation, lifecycle and content scope')
        return result
    if evidence.get('applicability', 'required') != 'required':
        return result
    try:
        fields.owner_checks(request, {'processing': evidence}, 'processing',
                            {'learningItemId': item_id}, baseline_fingerprint, now)
        return {**result, 'status': 'verified', 'reason': 'Independent attributable catalog-processing checks passed'}
    except (ValueError, TypeError, AttributeError):
        return result
