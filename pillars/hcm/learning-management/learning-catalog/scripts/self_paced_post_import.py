"""Deterministic per-upload ESS payloads for approved SPL file imports.

Learning retains combined-preview consent. Core ESS owns submission and polling.
"""
import argparse
import hashlib
import json
from pathlib import Path
from catalog_access import fingerprint, validate_envelope

from self_paced_binary_contract import FORMATS

PROCESS_JOB = 'JobDefinition://oracle/apps/ess/hcm/engagement/videoshare/DigitalLearningRichMediaJob'
OSCS_JOB = 'JobDefinition://oracle/apps/ess/fnd/applcore/FndOSCSIndexIngestJob'
INDEX = 'fa-hcm-learningitem'


def followup_owner():
    from community_create_resolver import module
    return module('learning_ess_followup',
        'pillars/hcm/learning-management/learning-management-common/scripts/learning_ess_followup.py')


def index_eligible(request, snapshot=None):
    if request.get('operation') == 'activate' and request.get('url_activation_origin') is not None:
        return True  # Only after independent publication checks; disclosed in this phase's preview.
    if request.get('operation') == 'create':
        return request['inputs'].get('learningItemStatus') == 'ORA_ACTIVE'
    return (request.get('operation') == 'update'
            and (snapshot or {}).get('parent', {}).get('learningItemStatus') == 'ORA_ACTIVE')


def preview_followups(request, capture_fingerprint, project_id, snapshot=None):
    """Exact jobs before load approval; execution requires verified item/content."""
    from self_paced_content_contract import binary_applies
    if not binary_applies(request) and not index_eligible(request, snapshot):
        return None
    planned = (processing_jobs([request['inputs']['content_format_intent']]) if binary_applies(request)
               else {'essRequests': [{'sequence': 1, 'purpose': 'OSCS Learning item ingest', 'payload': ingest_payload()}],
                     'processingClasses': []})
    jobs = []
    for item in planned['essRequests']:
        media = item['sequence'] < len(planned['essRequests'])
        jobs.append({'id': 'media' if media else 'oscs', 'purpose': item['purpose'],
            'scope': ('Global eligible pending ORA_BULK ' + planned['processingClasses'][0]) if media
                     else 'Global fa-hcm-learningitem index',
            'trigger': ('Verified upload, including task-qualified Warning attachment reconciliation' if media
                        else 'Media processing completed and exact item verified' if planned['processingClasses']
                        else 'Exact published item and content independently verified'),
            'after': [] if media or not planned['processingClasses'] else ['media'], 'payload': item['payload']})
    context = {'skill_id': 'hcm.learning-management.learning-catalog.manage-self-paced-learning',
        'task_name': 'Manage Self-Paced Learning', 'task_code': 'CUSTOM_SELF_PACED_LEARNING',
        'project_id': project_id, 'operation_ref': request['row_id'], 'setup_fingerprint': capture_fingerprint,
        **{k: request[k] for k in ('principal', 'runbook_ref', 'environment', 'host')}}
    return followup_owner().prepare(context, jobs)


def followup_handoff(request, submission, project_id, job_id, prerequisites, *, snapshot=None, **state):
    """No new consent prompt for unchanged, previously disclosed follow-ups."""
    from self_paced_load_session import validate_record
    receipt = validate_record(request, submission)
    preview = preview_followups(request, submission['captured_artifact_fingerprint'], project_id, snapshot)
    record = submission.get('ess_followup_authorization')
    if request.get('operation') == 'update' and snapshot is None and record is not None:
        # Receipt recovery consumes its original immutable plan. Never infer a
        # new Active state or renew consent from an old load receipt alone.
        plan = followup_owner().validate(record['preview'])
        ctx = plan['context']
        expected = {'project_id': project_id, 'operation_ref': request['row_id'],
                    'setup_fingerprint': submission['captured_artifact_fingerprint'],
                    **{k: request[k] for k in ('principal','runbook_ref','environment','host')}}
        if (any(ctx.get(k) != v for k,v in expected.items()) or len(plan['jobs']) != 1
                or plan['jobs'][0]['id'] != 'oscs' or plan['jobs'][0]['payload'] != ingest_payload()):
            raise ValueError('SPL-ESS: retained update indexing plan differs from this receipt')
        preview = record['preview']
    if preview is None:
        return {'status': 'not_applicable'}
    if record is None:
        return {'status': 'approval_required', 'preview': preview}
    return followup_owner().handoff(record, preview['plan']['context'], receipt,
        preview['plan']['jobs'], job_id, prerequisites, **state)


def process_payload(content_type):
    if content_type not in ('ORA_VIDEO_CONTENT_TYPE', 'ORA_OTH_CONT_TYPE'):
        raise ValueError('SPL-ESS: unsupported media processing class')
    return {'jobDefinitionId': PROCESS_JOB, 'application': 'EarHcmEss', 'requestParameters': [
        {'name': 'submit.argument1', 'paramType': 'STRING', 'value': 'ORA_BULK'},
        {'name': 'submit.argument2', 'paramType': 'STRING', 'value': content_type}]}


def ingest_payload():
    return {'jobDefinitionId': OSCS_JOB, 'application': 'FscmEss', 'requestParameters': [
        {'name': 'submit.argument1', 'paramType': 'STRING', 'value': INDEX}]}


def plan(environment, archive_sha256, load_request_id, formats):
    """Historical archive contract only; current sessions use plan_submission()."""
    if not isinstance(environment, str) or not environment.strip():
        raise ValueError('SPL-ESS: exact target environment required')
    if not isinstance(archive_sha256, str) or len(archive_sha256) != 64 or any(c not in '0123456789abcdef' for c in archive_sha256):
        raise ValueError('SPL-ESS: immutable Data Loader archive SHA-256 required')
    if not isinstance(load_request_id, str) or not load_request_id.isdecimal() or int(load_request_id) <= 0:
        raise ValueError('SPL-ESS: accepted Data Loader request ID required')
    return {'environment': environment, 'archiveSha256': archive_sha256,
            'dataLoaderRequestId': load_request_id, **processing_jobs(formats)}


def processing_jobs(formats):
    if not isinstance(formats, list) or not formats or any(f not in FORMATS for f in formats):
        raise ValueError('SPL-ESS: at least one supported uploaded-file format required')
    classes = {FORMATS[f][4] for f in formats}
    ordered = [typ for typ in ('ORA_VIDEO_CONTENT_TYPE', 'ORA_OTH_CONT_TYPE') if typ in classes]
    requests = [process_payload(typ) for typ in ordered] + [ingest_payload()]
    return {'itemCount': len(formats),
            'processingClasses': ordered, 'essRequests': [
                {'sequence': i + 1, 'purpose': 'Process Learning Catalog Items' if i < len(ordered) else 'OSCS Learning item ingest',
                 'payload': payload,
                 'payloadSha256': hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(',', ':')).encode()).hexdigest()}
                for i, payload in enumerate(requests)],
                'submissionPolicy': 'Verify upload and task prerequisites. Reuse exact combined-preview consent; submit each approved job once without another prompt, verify before advancing, and never retry uncertainty'}


def plan_submission(request, facts, submission, load, formats, processing_evidence=None, now=None, *, upload_observation=None):
    """Current receipt/capture binding and explicit lifecycle check. Plans never approve ESS."""
    import self_paced_readback as readback
    from self_paced_load_result import completed
    from self_paced_workflow import request_capability, publication_status
    import re
    receipt = readback.validate_submission(request, facts, submission)
    capture = submission.get('captured_artifact_fingerprint', '')
    if submission.get('validation_contract') != 4 or not re.fullmatch(r'[a-f0-9]{64}', capture):
        raise ValueError('SPL-ESS: accepted captured-input receipt and completed load required')
    reconciled = None
    if not completed(request, receipt, load, submission['accepted_at'], now, submission=submission):
        try:
            reconciled = readback.verify_warning_upload(request, facts, submission, load, upload_observation or {}, now)
        except (ValueError, KeyError, TypeError) as exc:
            raise ValueError('SPL-ESS: completed load or exact Warning attachment reconciliation required') from exc
    capability = request_capability(request)
    if capability['route'] != 'uploaded_file' or formats != [request['inputs'].get('content_format_intent')]:
        raise ValueError('SPL-ESS: one file request required for current single-item planning')
    proof = processing_evidence or {}
    desired = request.get('final_status_intent')
    if desired is not None and (desired not in ('ORA_DRAFT', 'ORA_ACTIVE') or not validate_envelope(request, proof, now)
            or proof.get('provider') != 'learning-catalog.manage-self-paced-learning'
            or proof.get('source') != 'reviewed_owner_evaluation' or not proof.get('evidence_ref')
            or proof.get('submission_fingerprint') != fingerprint(submission)
            or proof.get('expected_final_status') != desired):
        raise ValueError('SPL-LIFECYCLE: reviewed processing outcome must match the promised final status')
    result = {'environment': request['environment'], 'dataLoaderRequestId':receipt['RequestId'], **processing_jobs(formats)}
    result.update(contract='spl.post-import.capture.v1', receipt=receipt,
                  capturedInputFingerprint=capture, submissionFingerprint=fingerprint(submission),
                  requestedFinalStatus=publication_status(request) or desired, processingEvidenceFingerprint=fingerprint(proof) if proof else None,
                  lifecycleNotice=('Verify the requested parent state and usable content before reporting completion.'
                                   if publication_status(request) else
                                   'Fusion determines the post-processing status; the item may become Active. Verify exact item and content afterward.'))
    if reconciled is not None:
        result['uploadReconciliation'] = reconciled
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--historical-archive', action='store_true')
    for name in ('environment', 'archive-sha256', 'load-request-id'):
        parser.add_argument('--' + name)
    for name in ('request', 'facts', 'submission', 'load', 'processing-evidence', 'upload-observation'):
        parser.add_argument('--' + name, type=Path)
    parser.add_argument('--format', action='append', required=True, choices=tuple(FORMATS))
    args = parser.parse_args()
    if args.historical_archive:
        result = plan(args.environment, args.archive_sha256, args.load_request_id, args.format)
    else:
        names = ('request', 'facts', 'submission', 'load')
        if not all(getattr(args, name) for name in names):
            parser.error('current plans require request, facts, submission and load')
        values = [json.loads(getattr(args, name).read_text()) for name in names]
        proof = json.loads(args.processing_evidence.read_text()) if args.processing_evidence else None
        observation = json.loads(args.upload_observation.read_text()) if args.upload_observation else None
        result = plan_submission(*values, args.format, proof, upload_observation=observation)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
