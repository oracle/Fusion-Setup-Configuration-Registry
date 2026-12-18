"""Independent SPL completion bound to approved bytes, baseline and load receipt."""
from copy import deepcopy
from datetime import datetime, timezone
import hashlib

from catalog_access import binding, fingerprint, validate_envelope
from course_parent_readback import timestamp, validate_load, succeeded
from self_paced_load_result import succeeded as load_succeeded, reconciliation_candidate
import self_paced_fields as fields
import self_paced_state as state
import self_paced_processing as processing_evidence

SOURCE = 'self_paced_readback.collect'
SUBMISSION_SOURCE = 'self_paced_readback.bind_submission'


def bind_submission(request, facts, preflight, receipt, validated_at, artifact_bytes):
    """Consume existing exact-load approval/executor output; this grants no approval."""
    if state.create_linkage.generated(request):
        raise ValueError('SPL-GENERATED-IDENTITY: generated creates require the retained Core live session')
    if (preflight.get('host') != request['host'] or preflight.get('environment') != request['environment']
            or preflight.get('runID') != request['runbook_ref'] or preflight.get('taskRouted') is not True
            or preflight.get('mappingComplete') is not True or preflight.get('archiveSha256') != request.get('artifact_sha256')
            or state.validate_artifact(request, facts, artifact_bytes, timestamp(validated_at))):
        raise ValueError('SPL-SUBMISSION: retain exact validated archive, target and snapshot')
    result = {'source': SUBMISSION_SOURCE, 'validation_contract': 3, 'binding': binding(request), 'facts_fingerprint': fingerprint(facts),
              'baseline_fingerprint': state.baseline_digest(facts['self_paced_snapshot']),
              'archive_sha256': hashlib.sha256(artifact_bytes).hexdigest(),
              'validated_at': validated_at, 'receipt': deepcopy(receipt)}
    validate_submission(request, facts, result)
    return result


def validate_submission(request, facts, submission):
    if submission.get('validation_contract') == 4:
        from self_paced_load_session import validate_record
        receipt = validate_record(request, submission)
        snapshot = facts['self_paced_snapshot']
        if (submission['facts_fingerprint'] != fingerprint(facts)
                or submission['baseline_fingerprint'] != state.baseline_digest(snapshot)
                or submission['registration_fingerprint'] != snapshot['loaderContract']['registration_contract']['fingerprint']
                or state.assess(request, snapshot, timestamp(submission['validated_at']), contract_version=3)['status'] != 'satisfied'):
            raise ValueError('SPL-SESSION: original independent baseline, mapping or facts changed')
        if state.create_linkage.generated(request):
            import self_paced_generated_identity as discovery
            discovery.validate(request, submission['pre_submit_discovery']['qualification'],
                snapshot['loaderContract']['registration_contract'], timestamp(submission['pre_submit_discovery']['checked_at']))
        return receipt
    if (submission.get('source') != SUBMISSION_SOURCE or submission.get('binding') != binding(request)
            or submission.get('facts_fingerprint') != fingerprint(facts)
            or submission.get('baseline_fingerprint') != state.baseline_digest(facts['self_paced_snapshot'])
            or submission.get('archive_sha256') != request.get('artifact_sha256')
            or state.assess(request, facts['self_paced_snapshot'], timestamp(submission['validated_at']),
                            contract_version=submission.get('validation_contract', 1))['status'] != 'satisfied'):
        raise ValueError('SPL-SUBMISSION: approved baseline, request or archive changed')
    receipt = submission['receipt']
    state.item_id(receipt.get('RequestId'))
    if receipt.get('archiveSha256') != request.get('artifact_sha256') or any(
            not isinstance(receipt.get(k), str) or not receipt[k].strip() for k in ('ContentId', 'dataSetName')):
        raise ValueError('SPL-RECEIPT: exact accepted load identity required')
    return receipt


def collect(request, facts, submission, load, evidence, reads, now=None, *, describe=None, catalog_qualification=None,
            upload_only=False):
    observed = {'source': SOURCE, 'binding': binding(request), 'submission_fingerprint': fingerprint(submission),
                'load_fingerprint': fingerprint(load), 'errors': []}
    try:
        receipt = validate_submission(request, facts, submission)
        validate_load(request, receipt, load, submission['validated_at'])
        warning = False
        if submission.get('validation_contract') == 4:
            from self_paced_load_result import validate_observation, completed, warning_candidate
            validate_observation(request, receipt, load, submission['accepted_at'], now)
            warning = reconciliation_candidate(request, receipt, load, submission['accepted_at'], now, submission=submission)
            if not completed(request, receipt, load, submission['accepted_at'], now, submission=submission) and not warning:
                return observed
        if not load_succeeded(load, submission) and not warning:
            return observed
        state.require_reads(request, evidence, reads, now)
        if state.create_linkage.generated(request):
            import self_paced_generated_identity as discovery
            observed.update(discovery.recover(request, facts['self_paced_snapshot'], evidence, reads, now))
        else:
            observed.update(state.snapshot(reads, state.proposed(request, verify_content=False)['learningItemNumber'], request.get('object_id'),
                                           preserve_content=request['operation'] != 'create'))
        if 'evaluation' in request.get('inputs', {}):
            from self_paced_evaluation import collect_readback
            observed['evaluation'] = collect_readback(reads, observed)
        if request['operation'] == 'create' and state.content.binary_applies(request):
            import self_paced_binary_readback as binary_readback
            selected = facts['child_eligibility']['selected']
            observed['binary_identity'] = (binary_readback.collect(reads, observed, selected, metadata_only=True,
                qualified_draft=binary_readback.qualified_draft_upload(request, facts, submission['validated_at']))
                                           if upload_only else binary_readback.collect(reads, observed, selected))
        # Receipt/time correlation is evaluated after checked_at is recorded.
        observed['processing_signals'] = processing_evidence.signals(observed)
        if request.get('audience_intent'):
            from self_paced_audience import readback as audience_readback
            observed['audience'] = audience_readback(request, facts['learner_audience'], reads, observed['parent'])
        catalog_qualification = (catalog_qualification if catalog_qualification is not None
                                 else evidence.get('foundations', {}).get('title_search_qualification'))
        if catalog_qualification is not None:
            observed['catalog_search_visibility'] = state.catalog_search.collect(request, evidence, reads,
                observed['parent']['learningItemTitle'], catalog_qualification, now)
        if describe is not None:
            try:
                parent = observed['parent']
                found = state.page_items(state.search(reads, parent['learningItemTitle'], describe,
                                                      control_number=parent['learningItemNumber']))
                exact = any(state.item_id(r['learningItemId']) == state.item_id(parent['learningItemId']) for r in found)
                observed['search_visibility'] = {'status': 'visible' if exact else 'unavailable',
                    'route': 'learningSelfPacedItems.q.learningItemTitle', 'candidate_count': len(found)}
            except (ValueError, state.ResolutionError, KeyError, TypeError, AttributeError):
                observed['search_visibility'] = {'status': 'unavailable',
                    'reason': 'Title-only lookup failed qualification; exact number/ID reads remain authoritative'}
    except (ValueError, state.ResolutionError, KeyError, TypeError, AttributeError) as error:
        from self_paced_diagnostics import diagnostic
        # Snapshot diagnostics is a mapping of item processing flags, not a
        # list. Preserve it when recording a failed independent read.
        observed.setdefault('readback_diagnostics', []).append(diagnostic(error, 'independent_readback', submission_possible=True))
        observed['errors'].append('SPL-READBACK: independent complete item/child reads unavailable; resume the retained receipt')
    finally:
        # Timestamp the completed independent reads, never the start of a write.
        observed['checked_at'] = (now or datetime.now(timezone.utc)).isoformat()
    return observed


def verify_warning_upload(request, facts, submission, load, observed, now=None):
    """Receipt-bound attachment reconciliation. Does not certify processing."""
    from self_paced_load_result import warning_candidate
    from self_paced_binary_readback import verify_attachment, qualified_draft_upload
    receipt = validate_submission(request, facts, submission)
    if (submission.get('validation_contract') != 4
            or not reconciliation_candidate(request, receipt, load, submission['accepted_at'], now, submission=submission)):
        raise ValueError('SPL-WARNING: complete terminal file or batch reconciliation evidence required')
    if (observed.get('source') != SOURCE or observed.get('binding') != binding(request)
            or observed.get('submission_fingerprint') != fingerprint(submission)
            or observed.get('load_fingerprint') != fingerprint(load)
            or observed.get('errors') != []
            or timestamp(observed['checked_at']) < timestamp(load['observedAt'])
            or not 0 <= ((now or datetime.now(timezone.utc)) - timestamp(observed['checked_at'])).total_seconds() <= 900):
        raise ValueError('SPL-WARNING: fresh independent readback for the exact receipt required')
    parent = observed['parent']
    if state.create_linkage.generated(request):
        from self_paced_generated_identity import verify_recovery
        verify_recovery(request, facts['self_paced_snapshot'], observed, now)
    elif (parent.get('learningItemNumber') != state.proposed(request, verify_content=False)['learningItemNumber']
          or request.get('object_id') is not None and str(parent.get('learningItemId')) != str(request['object_id'])):
        raise ValueError('SPL-WARNING: attachment belongs to another item')
    state.item_id(parent.get('learningItemId'))
    if parent.get('learningItemTitle') != request['inputs']['learningItemTitle']:
        raise ValueError('SPL-WARNING: recovered title differs from accepted intent')
    verify_attachment(observed, facts['child_eligibility']['selected'], observed.get('binary_identity', {}),
                      allow_pending_zip=True,
                      qualified_draft=qualified_draft_upload(request, facts, submission['validated_at']))
    return {'status': 'server_verified_upload', 'loader_status': load['status'],
            'raw_status': load['raw_status'], 'receipt_fingerprint': fingerprint(receipt),
            'load_fingerprint': fingerprint(load), 'observation_fingerprint': fingerprint(observed),
            'attachment_id': observed['binary_identity']['attachment_id']}


def comparable(value, *, content=False):
    """Remove only transport/derived links; preserve unknown configuration fields."""
    volatile = {'links', '@context'} | ({'deliveryURL', 'coverArtHighRenditionLink', 'coverArtLowRenditionLink',
                                       'coverArtMedRenditionLink'} if content else set())
    if isinstance(value, dict):
        return {k: comparable(v, content=content) for k, v in value.items() if k not in volatile}
    if isinstance(value, list):
        return sorted((comparable(v, content=content) for v in value), key=fingerprint)
    return value


def catalog_visibility(found, parent):
    """A same-title candidate is not visibility evidence for this exact item."""
    result = deepcopy(found)
    result['discovery_status'] = result.get('status', 'not_checked')
    if found.get('complete') is True and found.get('qualification') == 'qualified':
        matched = any(str(r.get('learningItemId')) == str(parent.get('learningItemId'))
                      and r.get('learningItemNumber') == parent.get('learningItemNumber')
                      for r in found.get('candidates', []))
        result['status'] = 'visible' if matched else 'no_index_match'
    return result


def assess(request, facts, submission, load, observed, processing=None, now=None, *, qualified_effects=None):
    result = {'readback_contract': 4, 'outcome': 'ISSUES', 'load': 'unverified', 'identity': 'unverified', 'lifecycle': 'unverified',
              'content': 'unverified', 'changed_fields': 'unverified', 'preserved_fields': 'unverified',
              'processing': 'unverified', 'search_visibility': {'status': 'not_checked'},
              'differences': [], 'derived_changes': [], 'errors': [],
              'automaticRetry': False, 'recovery': 'Resume independent reads for the same receipt; never replay the write'}
    result.update(binding=binding(request), receipt_fingerprint=fingerprint(submission.get('receipt')),
                  load_fingerprint=fingerprint(load))
    try:
        receipt = validate_submission(request, facts, submission)
        status = validate_load(request, receipt, load, submission['validated_at'])
        warning = False
        if submission.get('validation_contract') == 4:
            from self_paced_load_result import validate_observation, completed, warning_candidate
            validate_observation(request, receipt, load, submission['accepted_at'], now)
            warning = reconciliation_candidate(request, receipt, load, submission['accepted_at'], now, submission=submission)
            if load_succeeded(load, submission) and not completed(request, receipt, load, submission['accepted_at'], now, submission=submission):
                result.update(load='pending_or_unverified', outcome='AWAITING_LOAD_VERIFICATION')
                return result
        result['load'] = 'succeeded' if load_succeeded(load, submission) else status
        if warning:
            result['load'] = 'batch_reconciliation' if submission.get('batch_context') else status
            if state.content.binary_applies(request):
                result['upload_reconciliation'] = verify_warning_upload(request, facts, submission, load, observed, now)
            elif not submission.get('batch_context'):
                raise ValueError('SPL-READBACK: file-only warning reconciliation required')
        if not load_succeeded(load, submission) and not warning:
            result['outcome'] = 'IN_PROGRESS' if status in ('Accepted', 'In Progress') else 'ISSUES'
            return result
        if (observed.get('source') != SOURCE or observed.get('binding') != binding(request)
                or observed.get('submission_fingerprint') != fingerprint(submission)
                or observed.get('load_fingerprint') != fingerprint(load)
                or timestamp(observed['checked_at']) < timestamp(load['observedAt'])
                or not 0 <= ((now or datetime.now(timezone.utc)) - timestamp(observed['checked_at'])).total_seconds() <= 900):
            raise ValueError('SPL-READBACK: observation not bound to this completed load or time')
        if observed.get('errors'):
            raise ValueError('SPL-READBACK: incomplete independent read')
        result['search_visibility'] = deepcopy(observed.get('search_visibility', {'status': 'not_checked'}))
        result['catalog_search_visibility'] = catalog_visibility(
            observed.get('catalog_search_visibility', {'status': 'not_checked'}), observed['parent'])
        result['processing_signals'] = processing_evidence.signals(observed, request, submission)
        old, new = facts['self_paced_snapshot']['parent'] or {}, observed['parent']
        payload = state.proposed(request, verify_content=False)
        qualified = None
        if qualified_effects is not None:
            from self_paced_derived import QualifiedEffects
            qualified = QualifiedEffects(request, facts['self_paced_snapshot'], qualified_effects, now,
                                         observed=observed, submission=submission)
            result['qualification_fingerprint'] = fingerprint(qualified_effects)
        if state.create_linkage.generated(request):
            import self_paced_generated_identity as discovery
            result['identity_recovery'] = discovery.verify_recovery(request, facts['self_paced_snapshot'], observed, now)
        if (not state.PRESERVE <= new.keys() or ('learningItemNumber' in payload and new['learningItemNumber'] != payload['learningItemNumber'])
                or request.get('object_id') is not None and state.item_id(new['learningItemId']) != state.item_id(request['object_id'])):
            raise ValueError('SPL-IDENTITY: wrong or incomplete parent readback')
        state.item_id(new['learningItemId'])
        result['identity'] = 'verified'
        deactivating = request.get('operation') == 'deactivate'
        expected_status = 'ORA_INACTIVE' if deactivating else payload.get('learningItemStatus', old.get('learningItemStatus'))
        binary_create = request['operation'] == 'create' and state.content.binary_applies(request)
        if binary_create:
            from self_paced_workflow import publication_status
            desired = publication_status(request) or request.get('final_status_intent')
            accepted_statuses = (desired,) if desired is not None else ('ORA_DRAFT', 'ORA_ACTIVE')
            expected_status = new['learningItemStatus'] if new['learningItemStatus'] in accepted_statuses else None
            result['actual_status'] = new['learningItemStatus']
        elif request.get('operation') == 'create' and request.get('proposal_binding'):
            from self_paced_workflow import request_capability
            supported = request_capability(request)
            if supported['status'] == 'unsupported' or expected_status not in supported.get('final_statuses', ()):
                raise ValueError('SPL-LIFECYCLE: requested outcome does not match the current capability contract')
        flags = ('Y', 'N') if expected_status == 'ORA_DRAFT' else ('N', 'Y')
        result['publication'] = {'expected_status': expected_status,
            'actual_status': new['learningItemStatus'],
            'draft_exists': new['learningItemDraftExists'],
            'published_exists': new['learningItemPublishedExists']}
        result['lifecycle'] = 'verified' if (new['learningItemStatus'], new['learningItemDraftExists'], new['learningItemPublishedExists']) == (expected_status, *flags) else 'mismatch'
        if deactivating:
            result['lifecycle'] = 'verified' if state.deactivation.lifecycle(new) else 'mismatch'
        changed = {k: v for k, v in payload.items() if k not in ('RestAction', 'effectiveOf')}
        if deactivating:
            changed['learningItemStatus'] = expected_status
            result['derived_changes'].append({'field': 'learningItemStatus', 'before': old['learningItemStatus'],
                'after': expected_status, 'source': state.deactivation.CONTRACT})
        if binary_create and result['lifecycle'] == 'verified':
            if changed.get('learningItemStatus') != expected_status:
                result['derived_changes'].append({'field': 'learningItemStatus',
                    'before': changed.get('learningItemStatus'), 'after': expected_status,
                    'source': 'Fusion uploaded-file processing; independent processing verification still required'})
            changed['learningItemStatus'] = expected_status
        missing = [k for k, v in changed.items() if k not in new or not fields.equal(k, v, new[k])]
        result['changed_fields'] = 'mismatch' if missing else 'verified'
        result['differences'].extend({'field': k, 'kind': 'changed'} for k in missing)
        # Legacy accepted receipts are checked against their original rules.
        # They remain strict about requested dates; no inferred default can
        # excuse the B1/B2 November-versus-October mismatch.
        derived = fields.enrollment(payload, old)['derived_changes'] if submission.get('validation_contract', 1) >= 2 else []
        expected_derived = {row['field']: row for row in derived}
        drift = []
        for k, row in expected_derived.items():
            if k not in new or not fields.equal(k, row['after'], new[k]):
                drift.append(k)
            else:
                result['derived_changes'].append(row)
        for k, v in old.items():
            if k in changed or k in expected_derived or k in ('learningItemDraftExists', 'learningItemPublishedExists'):
                continue
            if request['operation'] == 'activate' and k == 'completionWorkflowEnabled' and v is None and new.get(k) == 'N':
                result['derived_changes'].append({'field': k, 'before': None, 'after': 'N', 'source': 'SPL_detailed.har entry 187 (1-based)'})
            elif k not in new or not fields.equal(k, v, new[k]):
                drift.append(k)
        result['differences'].extend({'field': k, 'kind': 'preserved'} for k in drift)
        result['preserved_fields'] = 'mismatch' if drift else 'verified'
        for name in state.CHILDREN:
            state.page_items(observed['collections'][name])
        binary_create = request['operation'] == 'create' and state.content.binary_applies(request)
        if binary_create:
            import self_paced_binary_readback as binary_readback
            current_content = binary_readback.verify(observed, facts['child_eligibility']['selected'], observed.get('binary_identity', {}))
        elif request['operation'] == 'create' and state.content.intent(request)['meaning'] in ('Assessment', 'Observation Checklist'):
            import self_paced_assessment as assessment
            selected = state.content.assess(request, facts.get('child_eligibility'), timestamp(submission['validated_at']))
            current_content = assessment.verify(observed, selected)
        elif request['operation'] != 'create':
            from self_paced_existing_content import ready as existing_content_ready
            current_content = existing_content_ready(observed)
        else:
            expected_type = facts['child_eligibility']['content_type']
            aicc_url = request['operation'] == 'create' and state.content.intent(request)['meaning'] == 'AICC URL'
            current_content = state.content_ready(observed, expected_type=expected_type,
                                                  expected_auto_commit='P' if aicc_url else 'Y')
            if aicc_url and current_content.get('displayMode') != 'ORA_WLF_NOT_EMBED':
                raise ValueError('SPL-CONTENT: AICC URL must use the external player')
        before = (state.page_items(facts['self_paced_snapshot']['collections']['content'])
                  if request['operation'] != 'create' else [])
        projection = qualified.language_projection(payload) if qualified else None
        qualified_projection = projection is not None
        if projection is None:
            # A new submission may have a separately qualified preparation
            # baseline. Its original evidence is validated at submission time;
            # it never substitutes for fresh post-load qualification.
            projection = fields.content_language_projection(payload, old, before)
        projection_matches = qualified_projection or projection is None or (
            'sourceSupportedLanguages' in current_content
            and fields.equal(fields.LANGUAGES, projection['after'], current_content['sourceSupportedLanguages']))
        if request['operation'] == 'create':
            selected = (facts['child_eligibility']['selected'] if binary_create else
                        state.content.assess(request, facts.get('child_eligibility'), timestamp(submission['validated_at'])))
            expected_content = {'type': selected['content_type'], **selected['options']}
            if selected.get('meaning') in ('Assessment', 'Observation Checklist'):
                expected_content.update({k: selected['questionnaire'][k] for k in ('questionnaireId', 'questionnaireCode', 'questionnaireVersion')})
            elif not binary_create:
                expected_content['sourceLaunchURL'] = selected['url']
            good = all(current_content.get(k) == v for k, v in expected_content.items())
        else:
            expected = deepcopy(before)
            if projection is not None and projection_matches:
                expected[0]['sourceSupportedLanguages'] = current_content['sourceSupportedLanguages']
            good = comparable(expected, content=True) == comparable([current_content], content=True)
            if facts['self_paced_snapshot'].get('existing_content_identity') != observed.get('existing_content_identity'):
                good = False
                result['differences'].append({'field': 'content.attachment_identity', 'kind': 'content'})
            if not good and len(expected) == 1:
                left, right = comparable(expected[0], content=True), comparable(current_content, content=True)
                result['differences'].extend({'field': 'content.' + k, 'kind': 'content'}
                    for k in sorted(left.keys() | right.keys()) if k not in left or k not in right or left[k] != right[k])
        if not projection_matches:
            difference = {'field': 'content.sourceSupportedLanguages', 'kind': 'content'}
            if difference not in result['differences']:
                result['differences'].append(difference)
        elif projection is not None and (qualified_projection or not fields.equal(fields.LANGUAGES, projection['before'], current_content['sourceSupportedLanguages'])):
            result['derived_changes'].append({**projection, 'after': current_content['sourceSupportedLanguages']})
        good = good and projection_matches
        if 'evaluation' in request.get('inputs', {}):
            from self_paced_evaluation import verify
            evaluation = verify(request, facts.get('child_eligibility', {}).get('evaluation'), observed.get('evaluation'), timestamp(submission['validated_at']))
            result['evaluation'] = evaluation['status']
            if evaluation['status'] != 'verified':
                good = False
                result['differences'].append({'field': 'learnerFeedback', 'kind': 'evaluation'})
        result['content'] = 'verified' if good else 'mismatch'
        if request.get('audience_intent'):
            from self_paced_audience import numeric_id
            audience = observed.get('audience', {})
            expected = sorted((r['sourceType'], numeric_id(r['sourceTypeId']))
                              for r in facts.get('learner_audience', {}).get('rows', []))
            result['audience'] = 'verified' if (audience.get('complete') is True
                and audience.get('binding') == binding(request)
                and audience.get('learningItemId') == numeric_id(new['learningItemId'])
                and sorted(tuple(v) for v in audience.get('actual', [])) == expected
                and len(expected) == len(request['audience_intent'])) else 'pending'
        if old:
            for name in ('learningItemDFF', 'assets', 'relatedMaterials'):
                expected_rows = state.page_items(facts['self_paced_snapshot']['collections'][name])
                current_rows = state.page_items(observed['collections'][name])
                derived_row = None
                if name == 'learningItemDFF':
                    from self_paced_derived import dff_row_split
                    expected_rows, derived_row = dff_row_split(request, facts['self_paced_snapshot'], expected_rows, current_rows)
                if comparable(expected_rows) != comparable(current_rows):
                    result['preserved_fields'] = 'mismatch'
                    result['differences'].append({'field': name, 'kind': 'preserved_child'})
                elif derived_row is not None:
                    result['derived_changes'].append(derived_row)
        # Status flags are derived from status in the backend. They cannot prove
        # CoordinateLearningCatalogChangesJob completion. Require independent,
        # source-backed processing findings for this exact post-load snapshot.
        result['processing_details'] = processing_evidence.assess(request, observed, processing,
            state.baseline_digest(observed), now, before=facts['self_paced_snapshot'], submission=submission)
        result['processing'] = result['processing_details']['status']
        if deactivating:
            result['deactivation_impact'] = {'before': state.deactivation.impact_summary(facts['self_paced_snapshot']),
                                            'after': state.deactivation.impact_summary(observed)}
            if not state.deactivation.processing_ready(request, facts['self_paced_snapshot'], observed, submission):
                result['processing'] = 'pending_or_unverified'
                result['processing_details'] = {'status': 'pending_or_unverified',
                    'reason': 'Used-item deactivation needs a receipt-correlated successful change request'}
        item_verified = all(result[k] == 'verified' for k in
                            ('identity', 'lifecycle', 'content', 'changed_fields', 'preserved_fields'))
        publication_pending = (expected_status == 'ORA_ACTIVE'
            and (new['learningItemStatus'], new['learningItemDraftExists'], new['learningItemPublishedExists'])
                == ('ORA_PENDING_PROCESSING', 'N', 'N')
            and all(result[k] == 'verified' for k in ('identity', 'content', 'preserved_fields'))
            and all(d['field'] == 'learningItemStatus' for d in result['differences']))
        if publication_pending:
            result['outcome'] = 'AWAITING_PUBLICATION'
        elif (request.get('url_publication') is not None and item_verified
                and result['processing'] in ('verified', 'not_applicable')):
            from self_paced_url_lifecycle import original
            original(request)
            result.update(outcome='AWAITING_ACTIVATION', required_final_status='ORA_ACTIVE',
                          recovery='Retain this Draft receipt; prepare and approve activation for this same item')
        elif item_verified and request.get('audience_intent') and result.get('audience') != 'verified':
            result['outcome'] = 'AWAITING_AUDIENCE_CONFIGURATION'
        elif result['processing'] in ('verified', 'not_applicable') and item_verified:
            result.update(outcome='VERIFIED', recovery=None)
        elif result['processing'] == 'pending_or_unverified' and item_verified:
            result['outcome'] = 'AWAITING_PROCESSING_VERIFICATION'
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        result['errors'].append(str(exc))
    return result
