#!/usr/bin/env python3
"""Local policy-to-SRC stages with immutable evidence and native Excel handoff.

The LLM interprets policy in any readable source format directly into SRC JSON.
This runner validates that output; it does not prescribe policy extraction or
transformation.
"""
from __future__ import annotations
import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path
import sys
import time
from zipfile import BadZipFile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from xml.etree import ElementTree as ET
import src_contract as contract
import product_knowledge
import workbook_readback
import policy_source
import src_authoring
import workflow_selection
from src_engine.models import TemplateContract
from src_engine.capabilities import assess as assess_capabilities
from src_engine.provenance import implementation_evidence
from src_engine.serialization import native_document
from runtime_safety import load_helper, write_artifact, reject_links

ROOT = Path(__file__).resolve().parents[6]
UPLOAD = ROOT / 'pillars/erp/financials/application-extensions/manage-workflow-rules-in-spreadsheet/scripts/workflow_rule_upload.py'
NATIVE = Path(__file__).with_name('excel_runner.py')
PREPARED_ZIP_MARKER = b'FSCR-reviewed-workbook-prepared-json-v1'
MANUAL_REVIEW_HANDOFF = 'handed_off_for_review'
REVIEW_RECEIPT_STATUSES = {MANUAL_REVIEW_HANDOFF, 'opened_for_review'}
MANUAL_EXCEL = 'manual_excel'


def load_module(name, path):
    return load_helper(name, path)


def output_destination(folder, synthetic_fixture=False, project_root=None, area='artifacts'):
    folder = Path(folder).absolute()
    if area == 'exports':
        native = load_module('src_export_paths', NATIVE)
        native.export_path(folder, project_root)
        if folder.exists():
            raise ValueError('Output path already exists')
        return folder
    if area != 'artifacts':
        raise ValueError('Unsupported project output area')
    if project_root is not None:
        paths = load_module('src_project_paths', ROOT / 'core/project-mgmt/artifact-registry-manager/scripts/project_artifact_paths.py')
        return paths.validate_artifact_path(folder, project_root)
    if '..' in folder.parts:
        raise ValueError('Output path must not contain traversal')
    if folder.is_relative_to(ROOT / 'project'):
        raise ValueError('Project artifacts require --project-root and an initialized workspace')
    if folder.is_relative_to(ROOT) and not synthetic_fixture:
        raise ValueError('Customer artifacts must stay outside FSCR; repository/project output requires an explicitly synthetic fixture')
    if folder.exists() or any(p.is_symlink() for p in [folder, *folder.parents]):
        raise ValueError('Require a new output directory without symlink ancestors')
    return folder


def write_new(folder, values, synthetic_fixture=False, project_root=None, area='artifacts'):
    folder = output_destination(folder, synthetic_fixture, project_root, area)
    encoded = {}
    for name, data in values.items():
        if Path(name).name != name:
            raise ValueError('Invalid artifact name')
        encoded[name] = data if isinstance(data, bytes) else (json.dumps(data, indent=2, ensure_ascii=False) + '\n').encode('utf-8')
    folder.mkdir(parents=True, exist_ok=False)
    for name, data in encoded.items():
        write_artifact(folder / name, data)


def profile_context(profile_path, template, task_code=None):
    p = workflow_selection.load_profile(profile_path, task_code)
    contract.require(isinstance(p, dict), 'Product profile must be an object')
    if p.get('schemaVersion') != 2 or p.get('contractProfile') != 'src-template-rules-v1':
        raise ValueError('Unsupported product profile; onboard its contract and tests explicitly')
    if not workflow_selection.supported_task(p.get('workflowName'), p.get('fsmTaskCode')):
        raise ValueError('Unsupported originating FSM task for this contract profile')
    workflow_selection.validate_profile(profile_path, p)
    meta = contract.metadata(template)
    if p['workflowName'] != meta['workflowName']:
        raise ValueError('Workflow/template profile mismatch')
    refs = (Path(profile_path) / p['productReferences']).resolve()
    if not refs.is_relative_to(ROOT):
        raise ValueError('Product reference root must stay within the repository')
    catalog = product_knowledge.index(refs)
    from src_engine.bindings import bind
    attrs, unavailable, bindings = bind(meta, catalog)
    return p, meta, {'workflowName': p['workflowName'], 'fsmTaskCode': p['fsmTaskCode'],
                     'templateVersion': meta['templateVersion'],
                     'templateSha256': meta['templateSha256'], 'attributes': attrs,
                     'unavailableAttributes': unavailable, 'bindingEvidence': bindings,
                     'runtime_requirements': p['runtimeRequirements']}, catalog


def select_template(profile_path, supplied=None):
    """Use the maintained seeded Basic Template; resumed/explicit inputs stay pinned."""
    if supplied is not None:
        return Path(supplied)
    return workflow_selection.basic_template(profile_path)


def prepare(policy, template, profile, draft, evidence, validation_scope='native', json_encoding='utf-16', task_code=None):
    template = select_template(profile, template)
    p, meta, context, catalog = profile_context(profile, template, task_code)
    src = contract.read_json(draft)
    mapping = contract.read_json(evidence)
    contract.require(isinstance(mapping, dict), 'Interpretation evidence must be an object')
    if mapping.get('policySha256') != contract.sha(policy) or mapping.get('rulesSha256') != contract.sha(draft):
        raise ValueError('Interpretation evidence must bind the policy and exact SRC draft')
    if mapping.get('unresolved') != []:
        raise ValueError('Resolve policy ambiguities before producing a native import candidate')
    require_scope = validation_scope in {'native', 'authoring'} and json_encoding in {'utf-8', 'utf-16'}
    contract.require(require_scope, 'Unknown validation scope or output encoding')
    assessment = assess_capabilities(src, meta, context, p)
    operation = 'authoring' if validation_scope == 'authoring' else 'nativePreparation'
    eligibility = assessment['operations'][operation]
    contract.require(eligibility['status'] == 'eligible', eligibility.get('reason', 'Preparation coverage is unresolved'))
    if validation_scope == 'native':
        for dependent in ('savedWorkbookVerification', 'exportComparison'):
            coverage = assessment['operations'][dependent]
            contract.require(coverage['status'] == 'eligible', dependent + ': ' + coverage.get('reason', 'Coverage is unresolved'))
    authoring = assessment['authoringReport']
    counts = authoring['counts'] if validation_scope == 'authoring' else eligibility['counts']
    block_names = {b.get('blockName', s['sheetName'] + '#block1')
                   for s in src['stageBlock'][0]['stages'] for b in s['ruleBlock']}
    if set(mapping.get('blocks', {})) != block_names:
        raise ValueError('Every authored block needs policy provenance')
    if any(not isinstance(refs, list) or not refs or
           any(not isinstance(ref, str) or not ref.strip() for ref in refs)
           for refs in mapping['blocks'].values()):
        raise ValueError('Invalid or empty policy source locators')
    candidate_text = json.dumps(native_document(src), indent=2, ensure_ascii=False) + '\n'
    candidate_bytes = (b'\xff\xfe' + candidate_text.encode('utf-16-le')
                       if json_encoding == 'utf-16' else candidate_text.encode('utf-8'))
    implementation = implementation_evidence()
    validation = {'status': 'passed', 'scope': 'local SRC output validation', 'counts': counts,
                  'preparationContractVersion': 4,
                  'engineImplementationSha256': implementation['sha256'],
                  'compiledContractSha256': assessment['contractSha256'],
                  'capabilityAssessmentSha256': hashlib.sha256((json.dumps(assessment, indent=2, ensure_ascii=False) + '\n').encode()).hexdigest(),
                  'bindingSha256': hashlib.sha256(json.dumps(context, sort_keys=True).encode()).hexdigest(),
                  'fsmTaskCode': p['fsmTaskCode'],
                  'policySha256': contract.sha(policy), 'rulesSha256': mapping['rulesSha256'],
                  'evidenceSha256': hashlib.sha256((json.dumps(mapping, indent=2, ensure_ascii=False) + '\n').encode()).hexdigest(),
                  'candidateSha256': hashlib.sha256(candidate_bytes).hexdigest(),
                  'jsonEncoding': json_encoding,
                  'templatePath': str(Path(template).resolve()),
                  'templateSha256': meta['templateSha256'], 'profileSha256': workflow_selection.profile_sha(profile),
                  'profilePath': str(Path(profile).absolute()),
                  'knowledgeDigest': hashlib.sha256(json.dumps(catalog['sources'], sort_keys=True).encode()).hexdigest(),
                  'nativeSpreadsheetImportVerified': False, 'combinedZipVerified': False,
                  'replacementReady': False, 'deploymentReady': False}
    if validation_scope == 'authoring':
        validation.update(status='authoring_checked', scope='native JSON shape and reference integrity only',
                          authoring=authoring, nativeAdapterEligible=False,
                          nextAction='Resolve binding/semantic review items, then prepare with native coverage before desktop execution')
    values = {src['workflowName'] + '.json': candidate_bytes, 'validation.json': validation,
            'compiled-template-contract.json': TemplateContract.from_metadata(meta).evidence(),
            'engine-implementation.json': implementation,
            'capability-assessment.json': assessment,
            'product-context.json': context, 'template-metadata.json': meta,
            'interpretation-evidence.json': mapping}
    return values


# Compatibility exports for existing package callers.
from src_engine.comparison import semantic, native_export_projection, compare_documents


def verify_zip(path, expected, source_template, environment, reviewer, profile_path, packaging_recovery=None, task_code=None):
    """Use the existing bounded ZIP validator, then compare native export meaning."""
    archive_validator = load_module('src_existing_zip', UPLOAD.parent / 'rule_zip.py')
    path = Path(path)
    if path.is_symlink() or path.stat().st_size > 100 * 1024 * 1024:
        raise ValueError('Require bounded regular ZIP')
    with ZipFile(path) as archive:
        names = archive.namelist()
        prepared_packaging = archive.comment == PREPARED_ZIP_MARKER
    xlsm = [n for n in names if n.lower().endswith('.xlsm')]
    js = [n for n in names if n.lower().endswith('.json')]
    if len(xlsm) != 1 or len(js) != 1 or len(names) != 2:
        raise ValueError('Selected workflow combined ZIP must contain one XLSM and one JSON')
    candidate = contract.read_json(expected)
    profile, metadata, context, _ = profile_context(profile_path, source_template, task_code)
    contract.validate(candidate, metadata, context)
    template_contract = {'workflowCode': candidate['workflowName'], 'templateVersion': candidate['templateVersion'],
                         'reviewed': True, 'xlsm_member': xlsm[0], 'json_member': js[0]}
    if packaging_recovery is not None:
        template_contract['packagingRecoveryAuthorization'] = packaging_recovery
    validation = archive_validator.validate(path, template_contract, environment, candidate['workflowName'], reviewer)
    with ZipFile(path) as z:
        raw = z.read(js[0])
        encoding = 'utf-16' if raw.startswith((b'\xff\xfe', b'\xfe\xff')) else 'utf-8-sig'
        exported = contract.parse_json(raw.decode(encoding))
        if prepared_packaging:
            if raw != Path(expected).read_bytes():
                raise ValueError('Prepared JSON bytes differ from the exact imported candidate')
            expected_native = candidate
            serialization = {'method': 'prepared-json', 'nativeGeneratorCompleted': False}
        else:
            expected_native, serialization = native_export_projection(candidate, metadata, profile)
        compare_documents(expected_native, exported)
        embedded = io.BytesIO(z.read(xlsm[0]))
        readback = workbook_readback.verify(embedded, candidate, source_template)
    if contract.sha(path) != validation['zip_sha256']:
        raise ValueError('ZIP changed during semantic/readback verification')
    if prepared_packaging:
        validation.update(packagingMethod='reviewed-workbook-prepared-json', nativeGeneratorCompleted=False)
    return {'status': 'passed', 'zipSha256': validation['zip_sha256'], 'members': names,
            'packagingMethod': 'reviewed-workbook-prepared-json' if prepared_packaging else 'native-export',
            'fsmTaskCode': profile['fsmTaskCode'],
            'environment': environment, 'reviewer': reviewer, 'workflowCode': candidate['workflowName'],
            'templateContract': template_contract, 'uploadValidationEvidence': validation,
            'semanticRoundTripVerified': True, 'nativeSerialization': serialization,
            'runtimeRecipientResolutionVerified': False,
            'workbookReadback': readback, 'deploymentReady': False}


def prepared_inputs(folder, template, *, verification_only=False):
    folder = Path(folder)
    evidence = contract.read_json(folder / 'validation.json')
    meta = contract.read_json(folder / 'template-metadata.json')
    candidate = folder / (meta['workflowName'] + '.json')
    source_evidence = folder / 'interpretation-evidence.json'
    if not source_evidence.is_file() or evidence.get('evidenceSha256') != contract.sha(source_evidence):
        raise ValueError('Prepared source evidence changed or lacks bound evidence; prepare again')
    if (evidence.get('status') != 'passed' or evidence.get('candidateSha256') != contract.sha(candidate)
            or evidence['templateSha256'] != contract.sha(template)):
        raise ValueError('Prepared candidate/template changed or is not validated')
    if verification_only:
        # Readback of a completed save must survive a verifier correction. Bind
        # the historical contract rather than pretending new code ran the import.
        compiled = contract.read_json(folder / 'compiled-template-contract.json')
        recorded = TemplateContract.from_metadata(meta)
        context = contract.read_json(folder / 'product-context.json')
        engine = contract.read_json(folder / 'engine-implementation.json')
        engine_payload = {key: value for key, value in engine.items() if key != 'sha256'}
        engine_digest = hashlib.sha256(json.dumps(engine_payload, sort_keys=True, separators=(',', ':')).encode()).hexdigest()
        if (evidence.get('preparationContractVersion') != 4
                or compiled != recorded.evidence()
                or evidence.get('compiledContractSha256') != recorded.sha256
                or evidence.get('bindingSha256') != hashlib.sha256(json.dumps(context, sort_keys=True).encode()).hexdigest()
                or evidence.get('engineImplementationSha256') != engine.get('sha256')
                or engine_digest != engine.get('sha256')):
            raise ValueError('Recorded preparation evidence changed; cannot reverify')
        return candidate
    if workflow_selection.profile_sha(evidence['profilePath']) != evidence['profileSha256']:
        raise ValueError('Product profile changed after preparation')
    _, current_meta, context, catalog = profile_context(evidence['profilePath'], template, evidence.get('fsmTaskCode'))
    if evidence.get('preparationContractVersion') != 4:
        raise ValueError('Preparation predates the current contract; prepare again without changing historical evidence')
    implementation = implementation_evidence()
    if (evidence.get('engineImplementationSha256') != implementation['sha256']
            or not (folder / 'engine-implementation.json').is_file()
            or (folder / 'engine-implementation.json').is_symlink()
            or contract.read_json(folder / 'engine-implementation.json') != implementation):
        raise ValueError('SRC implementation changed after preparation; prepare again without rewriting historical evidence')
    compiled = contract.read_json(folder / 'compiled-template-contract.json')
    actual_contract = TemplateContract.from_metadata(current_meta)
    if (compiled != actual_contract.evidence()
            or evidence.get('compiledContractSha256') != actual_contract.sha256
            or evidence.get('bindingSha256') != hashlib.sha256(json.dumps(context, sort_keys=True).encode()).hexdigest()):
        raise ValueError('Compiled template contract or product binding changed after preparation; prepare again')
    assessment = contract.read_json(folder / 'capability-assessment.json')
    if (evidence.get('capabilityAssessmentSha256') != contract.sha(folder / 'capability-assessment.json')
            or assessment != assess_capabilities(contract.read_json(candidate), current_meta, context,
                                                 workflow_selection.load_profile(evidence['profilePath'], evidence.get('fsmTaskCode')))):
        raise ValueError('Operation capability assessment changed after preparation; prepare again')
    if hashlib.sha256(json.dumps(catalog['sources'], sort_keys=True).encode()).hexdigest() != evidence['knowledgeDigest']:
        raise ValueError('Product knowledge changed after preparation')
    contract.validate(contract.read_json(candidate), current_meta, context)
    return candidate


def require_workbook_review(review_path, workbook, candidate):
    """Require an explicit user decision bound to the exact handed-off workbook."""
    if not review_path:
        raise PermissionError('User workbook acceptance is required before deployment preparation')
    review = contract.read_json(review_path)
    if review.get('decision') != 'accepted':
        raise PermissionError('User has not accepted the populated workbook')
    workbook = Path(workbook)
    if review.get('reconciliation'):
        record_path = Path(review['reconciliation'])
        if review.get('reconciliationSha256') != contract.sha(record_path):
            raise ValueError('Reconciliation evidence changed')
        record = verify_reconciliation(record_path, workbook, candidate)
        if (any(not isinstance(review.get(k), str) or not review[k].strip()
                for k in ('reviewedBy', 'userResponse', 'reviewedAt'))
                or review.get('workbook') != str(workbook.resolve())
                or review.get('workbookSha256') != contract.sha(workbook)
                or review.get('candidateSha256') != contract.sha(candidate)
                or review.get('displayEvidenceSha256') != record['sourceDisplaySha256']):
            raise ValueError('Reconciled workbook acceptance is missing or stale')
        return review
    display_path = workbook.parent / 'review-display.json'
    display = contract.read_json(display_path)
    binding = {'workbook': str(workbook.resolve()),
               'workbookSha256': contract.sha(workbook),
               'candidateSha256': contract.sha(candidate)}
    if (any(not isinstance(review.get(k), str) or not review[k].strip()
                   for k in ('reviewedBy', 'userResponse', 'reviewedAt'))
            or review.get('displayEvidenceSha256') != contract.sha(display_path)
            or display.get('status') not in REVIEW_RECEIPT_STATUSES
            or any(review.get(k) != v or display.get(k) != v for k, v in binding.items())):
        raise ValueError('Workbook review is missing, declined, stale or belongs to another artifact')
    if display.get('method') == MANUAL_EXCEL:
        if display['status'] != MANUAL_REVIEW_HANDOFF:
            raise ValueError('Manual Excel review requires a verified handoff receipt')
    else:
        result = contract.read_json(workbook.parent / 'result.json')
        if (result.get('status') != 'verified' or result.get('nativeVerified') is not True
                or result.get('workbookSha256') != binding['workbookSha256']):
            raise ValueError('Workbook review lacks matching historical native verification')
    return review


def verify_reconciliation(record_path, workbook, candidate):
    """Validate an immutable saved-file snapshot and its original native evidence."""
    record_path, workbook, candidate = map(reject_links, (record_path, workbook, candidate))
    record = contract.read_json(record_path)
    if (record.get('status') != 'verified' or record.get('nativeImportReplayed') is not False
            or record.get('workbook') != str(workbook.resolve())
            or record.get('workbookSha256') != contract.sha(workbook)
            or record.get('candidateSha256') != contract.sha(candidate)):
        raise ValueError('Reconciled snapshot or candidate changed')
    for source in record['sourceEvidence']:
        if contract.sha(reject_links(source['path'])) != source['sha256']:
            raise ValueError('Original reconciliation evidence changed')
    if record.get('recoveryMethod') == 'consumer-saved-import-v1':
        return verify_saved_import(record, workbook, candidate)
    native = load_module('src_reconciliation_paths', NATIVE)
    plan = contract.read_json(record['sourcePlan'])
    native.validate_project_paths(plan)
    native.export_path(workbook, plan['projectRoot'])
    prior = contract.read_json(record['sourceResult'])
    display = contract.read_json(record['sourceDisplay'])
    original = contract.read_json(record['sourceReadback'])
    if (prior.get('status') != 'verified' or prior.get('nativeVerified') is not True
            or prior.get('planSha256') != native.digest(plan)
            or Path(plan['runDirectory'], 'native-stage.txt').read_text().strip() != 'complete'
            or display.get('status') not in REVIEW_RECEIPT_STATUSES
            or display.get('workbook') != plan['workingWorkbook']
            or prior.get('workbook') != plan['workingWorkbook']
            or display.get('workbookSha256') != prior.get('workbookSha256')
            or original.get('workbookSha256') != prior.get('workbookSha256')
            or display.get('candidateSha256') != contract.sha(candidate)
            or plan['rulesSha256'] != contract.sha(candidate)
            or plan['sourceSha256'] != contract.sha(record['template'])):
        raise ValueError('Reconciliation lacks a verified native import and workbook review handoff')
    readback = workbook_readback.verify(workbook, contract.read_json(candidate), record['template'])
    if readback['vbaBinaryComparison']['savedSha256'] != original.get('vbaSha256'):
        raise ValueError('Saved workbook macro payload changed since native verification')
    return record


def verify_saved_import(record, workbook, candidate):
    """Verify consumer-saved provenance without promoting a timed-out native save."""
    native = load_module('src_saved_import_paths', NATIVE)
    plan = contract.read_json(record['sourcePlan'])
    native.validate_project_paths(plan)
    native.export_path(workbook, plan['projectRoot'])
    prior = contract.read_json(record['sourceResult'])
    confirmation = contract.read_json(record['consumerConfirmation'])
    marker = Path(plan['runDirectory']) / 'native-stage.txt'
    if (plan.get('operation') not in {'import', 'import-opened'}
            or prior.get('status') != 'timeout' or prior.get('stage') != 'native_import'
            or prior.get('planSha256') != native.digest(plan)
            or marker.read_text().strip() != 'native_import'
            or plan['rulesSha256'] != contract.sha(candidate)
            or plan['sourceSha256'] != contract.sha(record['template'])
            or any(confirmation.get(k) is not True for k in
                   ('importSuccessConfirmed', 'savedAndClosedConfirmed', 'consumerReviewed'))
            or any(not isinstance(confirmation.get(k), str) or not confirmation[k].strip()
                   for k in ('confirmedBy', 'confirmedAt', 'userResponse'))
            or confirmation.get('workbook') != plan['workingWorkbook']
            or confirmation.get('workbookSha256') != contract.sha(workbook)
            or confirmation.get('candidateSha256') != contract.sha(candidate)
            or record['sourceDisplaySha256'] != contract.sha(record['consumerConfirmation'])):
        raise ValueError('Saved-import recovery requires correlated timeout and explicit consumer confirmation')
    readback = workbook_readback.verify(workbook, contract.read_json(candidate), record['template'])
    if readback.get('vbaSha256') != record.get('savedVbaSha256'):
        raise ValueError('Recovered snapshot macro payload changed')
    return record


def recover_saved_import(plan_dir, confirmation_path, output_dir, dry_run=False):
    """Freeze a confirmed saved-and-closed import; never invoke Excel or rewrite native history."""
    folder = reject_links(plan_dir)
    plan_path, context_path = folder / 'native-plan.json', folder / 'workflow-context.json'
    plan, context = contract.read_json(plan_path), contract.read_json(context_path)
    native = load_module('src_saved_import_paths', NATIVE)
    native.validate_project_paths(plan)
    candidate = prepared_inputs(context['preparedDirectory'], context['sourceTemplate'], verification_only=True)
    if context['candidateSha256'] != contract.sha(candidate):
        raise ValueError('Saved-import candidate differs from the import context')
    workbook = native.regular(plan['workingWorkbook'])
    output_dir = native.export_path(output_dir, plan['projectRoot'])
    if output_dir.exists():
        raise ValueError('Saved-import recovery requires a fresh snapshot directory')
    confirmation_path = reject_links(confirmation_path)
    # Confirmation and all provenance stay in the same initialized project.
    if Path(plan['projectRoot']).resolve() / 'artifacts' not in confirmation_path.resolve().parents:
        raise ValueError('Consumer confirmation must be in the selected project artifacts')
    run = Path(plan['runDirectory'])
    sources = [plan_path, context_path, run / 'result.json', run / 'native-stage.txt', confirmation_path]
    readback = settled_workbook_readback(workbook, contract.read_json(candidate), context['sourceTemplate'])
    record = {'status': 'verified', 'recoveryMethod': 'consumer-saved-import-v1',
              'nativeImportReplayed': False, 'nativeSaveObserved': False,
              'saveProvenance': 'consumer-confirmed saved and closed workbook',
              'createdAt': datetime.now(timezone.utc).isoformat(),
              'sourcePlan': str(plan_path.resolve()), 'sourceResult': str((run / 'result.json').resolve()),
              'consumerConfirmation': str(confirmation_path.resolve()),
              'sourceDisplaySha256': contract.sha(confirmation_path),
              'sourceWorkbook': str(workbook), 'workbook': str(workbook),
              'workbookSha256': readback['workbookSha256'], 'candidateSha256': contract.sha(candidate),
              'template': context['sourceTemplate'], 'savedVbaSha256': readback['vbaSha256'],
              'vbaIntegrityVerified': False,
              'sourceEvidence': [{'path': str(f.resolve()), 'sha256': contract.sha(f)} for f in sources]}
    verify_saved_import(record, workbook, candidate)
    if dry_run:
        return {**record, 'status': 'dry-run'}
    payload = workbook.read_bytes()
    if hashlib.sha256(payload).hexdigest() != record['workbookSha256']:
        raise ValueError('Saved workbook changed during recovery')
    output_dir.mkdir()
    snapshot = output_dir / 'WorkflowRules.xlsm'
    write_artifact(snapshot, payload)
    record['workbook'] = str(snapshot.resolve())
    record_path = output_dir / 'reconciliation.json'
    write_artifact(record_path, json.dumps(record, indent=2) + '\n')
    write_artifact(output_dir / 'workbook-readback.json', json.dumps(readback, indent=2) + '\n')
    verify_reconciliation(record_path, snapshot, candidate)
    snapshot.chmod(0o444)
    return record


def reconcile_native(plan_dir, output_dir, dry_run=False):
    """Freeze a policy-equivalent saved workbook without Excel or import replay."""
    folder = reject_links(plan_dir)
    plan = contract.read_json(folder / 'native-plan.json')
    context = contract.read_json(folder / 'workflow-context.json')
    native = load_module('src_reconciliation_paths', NATIVE)
    native.validate_project_paths(plan)
    run = Path(plan['runDirectory'])
    workbook = native.regular(plan['workingWorkbook'])
    candidate = prepared_inputs(context['preparedDirectory'], context['sourceTemplate'], verification_only=True)
    output_dir = native.export_path(output_dir, plan['projectRoot'])
    if output_dir.exists():
        raise ValueError('Reconciliation requires a fresh snapshot directory')
    current_hash = contract.sha(workbook)
    sources = [folder / 'native-plan.json', folder / 'workflow-context.json',
               run / 'result.json', run / 'review-display.json', run / 'workbook-readback.json',
               run / 'native-stage.txt']
    record = {'status': 'verified', 'nativeImportReplayed': False,
              'createdAt': datetime.now(timezone.utc).isoformat(),
              'sourcePlan': str(sources[0]), 'sourceResult': str(sources[2]),
              'sourceDisplay': str(sources[3]), 'sourceReadback': str(sources[4]),
              'sourceDisplaySha256': contract.sha(sources[3]),
              'sourceWorkbook': str(workbook), 'workbook': str(output_dir / 'WorkflowRules.xlsm'),
              'workbookSha256': current_hash, 'candidateSha256': contract.sha(candidate),
              'template': context['sourceTemplate'],
              'sourceEvidence': [{'path': str(f), 'sha256': contract.sha(f)} for f in sources],
              'verificationImplementationSha256': implementation_evidence()['sha256']}
    # Validate against the current saved file before creating any output.
    readback = workbook_readback.verify(workbook, contract.read_json(candidate), context['sourceTemplate'])
    prior = contract.read_json(run / 'result.json')
    display = contract.read_json(run / 'review-display.json')
    original = contract.read_json(run / 'workbook-readback.json')
    if (prior.get('status') != 'verified' or prior.get('nativeVerified') is not True
            or prior.get('planSha256') != native.digest(plan)
            or prior.get('workbook') != str(workbook)
            or (run / 'native-stage.txt').read_text().strip() != 'complete'
            or display.get('status') not in REVIEW_RECEIPT_STATUSES
            or display.get('workbook') != str(workbook)
            or display.get('workbookSha256') != prior.get('workbookSha256')
            or original.get('workbookSha256') != prior.get('workbookSha256')
            or context['candidateSha256'] != contract.sha(candidate)
            or display.get('candidateSha256') != contract.sha(candidate)
            or plan['rulesSha256'] != contract.sha(candidate)
            or plan['sourceSha256'] != contract.sha(context['sourceTemplate'])
            or readback['vbaBinaryComparison']['savedSha256'] != original.get('vbaSha256')):
        raise ValueError('Saved workbook cannot be reconciled to its native import and review')
    if dry_run:
        return {**record, 'status': 'dry-run'}
    payload = workbook.read_bytes()
    if hashlib.sha256(payload).hexdigest() != current_hash:
        raise ValueError('Workbook changed during reconciliation')
    output_dir.mkdir()
    write_artifact(output_dir / 'WorkflowRules.xlsm', payload)
    record_path = output_dir / 'reconciliation.json'
    write_artifact(record_path, json.dumps(record, indent=2) + '\n')
    verify_reconciliation(record_path, output_dir / 'WorkflowRules.xlsm', candidate)
    return record


def open_review(prepared, native_run, dry_run=False, *, project_root):
    """Hand off a verified workbook for the customer to review in Excel."""
    artifacts = load_module('src_native_review_artifacts', NATIVE)
    native_run = artifacts.export_path(native_run, project_root)
    result = contract.read_json(artifacts.regular(native_run / 'result.json'))
    if result.get('status') != 'verified' or result.get('nativeVerified') is not True:
        raise ValueError('Native import and independent readback must pass before review')
    workbook = artifacts.regular(artifacts.export_path(result['workbook'], project_root))
    if workbook.parent != native_run:
        raise ValueError('Review workbook must belong to the verified native run')
    validation = contract.read_json(Path(prepared) / 'validation.json')
    template = validation.get('templatePath')
    if not template:
        raise ValueError('Prepared evidence lacks a pinned template; prepare again')
    candidate = prepared_inputs(prepared, template, verification_only=bool(result.get('reverificationRef')))
    workbook_hash = contract.sha(workbook)
    if workbook_hash != result.get('workbookSha256'):
        raise ValueError('Workbook changed since native verification; verify again')
    candidate_hash = contract.sha(candidate)
    workbook_readback.verify(workbook, contract.read_json(candidate), template)
    if contract.sha(workbook) != workbook_hash or contract.sha(candidate) != candidate_hash:
        raise ValueError('Workbook or candidate changed while preparing the review handoff')
    artifacts.export_path(workbook.parent / 'review-display.json', project_root)
    return review_handoff(workbook, workbook_hash, candidate_hash, dry_run)


def review_handoff(workbook, workbook_hash, candidate_hash, dry_run, method=None):
    binding = {'workbook': str(workbook), 'workbookSha256': workbook_hash, 'candidateSha256': candidate_hash}
    if not dry_run:
        receipt = workbook.parent / 'review-display.json'
        display = {'status': MANUAL_REVIEW_HANDOFF, **binding,
                   'handedOffAt': datetime.now(timezone.utc).isoformat()}
        if method:
            display['method'] = method
        try:
            write_artifact(receipt, json.dumps(display, indent=2) + '\n')
        except FileExistsError:
            existing = contract.read_json(receipt)
            if (existing.get('status') not in REVIEW_RECEIPT_STATUSES
                    or existing.get('method') != method
                    or (method == MANUAL_EXCEL and existing.get('status') != MANUAL_REVIEW_HANDOFF)
                    or any(existing.get(k) != v for k, v in binding.items())):
                raise ValueError('Existing review receipt refers to different artifacts; use a fresh native run') from None
    return {'status': 'ready_for_review' if dry_run else MANUAL_REVIEW_HANDOFF, **binding,
            'businessReview': 'pending',
            'customerInstructions': [
                'Switch to the verified workbook in desktop Excel if it is already open. Otherwise, open the linked workbook in read-only mode.',
                'Check the rule conditions, thresholds, approvers and sequence against the intended workflow. Leave the review workbook unchanged.',
                'Reply that the rules are correct, or list the changes you need. Report any unsaved changes or mismatch before accepting.',
            ],
            'nextAction': 'Show the customer instructions, the verified workbook link, the target and the rule summary. Stop for explicit workbook acceptance. If deployment was requested, finish the remaining checks, verify the ZIP and obtain approval of the exact deployment plan before dispatch.'}


def manual_excel_inputs(prepared, workbook, project_root):
    artifacts = load_module('src_manual_excel_artifacts', NATIVE)
    workbook = artifacts.regular(artifacts.export_path(workbook, project_root))
    validation = contract.read_json(Path(prepared) / 'validation.json')
    template = artifacts.regular(validation['templatePath'])
    if workbook.suffix.lower() != '.xlsm' or workbook == template:
        raise ValueError('Use an independent XLSM working copy in the project exports directory')
    return workbook, template, prepared_inputs(prepared, template), validation


def manual_excel_handoff(prepared, workbook, project_root, output_dir, dry_run=False):
    workbook, template, candidate, validation = manual_excel_inputs(prepared, workbook, project_root)
    if contract.sha(workbook) != validation['templateSha256']:
        raise ValueError('Manual import requires a fresh copy of the pinned template')
    output_dir = output_destination(output_dir, project_root=project_root, area='exports')
    candidate_bytes = candidate.read_bytes()
    if hashlib.sha256(candidate_bytes).hexdigest() != validation['candidateSha256']:
        raise ValueError('Prepared candidate changed before manual import handoff')
    text = candidate_bytes.decode('utf-16' if validation['jsonEncoding'] == 'utf-16' else 'utf-8')
    native = load_module('src_manual_import_payload', NATIVE)
    projected, updates = native.macro_input(text, template)
    import_json = output_dir / candidate.name
    if updates:
        candidate_bytes = (b'\xff\xfe' + projected.encode('utf-16-le') if validation['jsonEncoding'] == 'utf-16'
                           else projected.encode('utf-8'))
    instructions = [
        'Open the linked working copy in supported desktop Excel. Follow your organization’s workbook trust process.',
        'Choose Import Rules and select the linked JSON file. Confirm that Excel imports the rules successfully.',
    ]
    if updates:
        instructions.append('After import, apply the listed routing changes only to the specified cells.')
    instructions.append('Save the same workbook and return it for verification. Generate the rule ZIP after the workbook is accepted.')
    if contract.sha(workbook) != validation['templateSha256']:
        raise ValueError('Workbook changed before manual import handoff')
    response = {'status': 'dry-run' if dry_run else 'ready_for_manual_import', 'workbook': str(workbook),
                'importJson': str(import_json), 'candidateSha256': validation['candidateSha256'],
                'importJsonSha256': hashlib.sha256(candidate_bytes).hexdigest(),
                'routingUpdates': updates, 'customerInstructions': instructions}
    if not dry_run:
        write_new(output_dir, {import_json.name: candidate_bytes, 'manual-import.json': response},
                  project_root=project_root, area='exports')
    return response


def review_manual_workbook(prepared, workbook, project_root, dry_run=False):
    workbook, template, candidate, validation = manual_excel_inputs(prepared, workbook, project_root)
    workbook_hash = contract.sha(workbook)
    candidate_hash = validation['candidateSha256']
    workbook_readback.verify(workbook, contract.read_json(candidate), template)
    if contract.sha(workbook) != workbook_hash or contract.sha(candidate) != candidate_hash:
        raise ValueError('Workbook or candidate changed while preparing the review handoff')
    result = review_handoff(workbook, workbook_hash, candidate_hash, dry_run, MANUAL_EXCEL)
    result['nextAction'] = ('Present the workbook link and customer instructions, then stop for explicit acceptance. '
                            'After acceptance, ask the customer to generate the rule ZIP from this workbook in Excel.')
    return result


def verify_manual_excel_zip(zip_path, candidate, template, workbook, environment, reviewer, profile_path, task_code=None):
    verified = verify_zip(zip_path, candidate, template, environment, reviewer, profile_path, task_code=task_code)
    if verified['packagingMethod'] != 'native-export':
        raise ValueError('Use the rule ZIP generated in Excel from the accepted workbook')
    with ZipFile(workbook) as archive:
        reviewed_vba_hash = hashlib.sha256(archive.read('xl/vbaProject.bin')).hexdigest()
    packaged_vba_hash = verified['workbookReadback']['vbaBinaryComparison']['savedSha256']
    verified['acceptedWorkbookVbaComparison'] = {
        'acceptedSha256': reviewed_vba_hash, 'packagedSha256': packaged_vba_hash,
        'status': 'matched' if reviewed_vba_hash == packaged_vba_hash else 'different',
        'enforcement': 'informational'}
    return verified


def package_placeholder(prepared, template, output, synthetic_fixture=False, dry_run=False, project_root=None):
    """Explicit offline alternative: copied template, rules, ZIP and upload preview.

    This does not run Excel or manufacture native/upload verification evidence.
    The owning ZIP validator rejects the archive's explicit preview marker.
    """
    candidate = prepared_inputs(prepared, template)
    evidence = contract.read_json(Path(prepared) / 'validation.json')
    rules = contract.read_json(candidate)
    workbook_bytes, rules_bytes = Path(template).read_bytes(), candidate.read_bytes()
    if (hashlib.sha256(workbook_bytes).hexdigest() != evidence['templateSha256'] or
            hashlib.sha256(rules_bytes).hexdigest() != evidence['candidateSha256']):
        raise ValueError('Prepared inputs changed during packaging')
    out = Path(output).absolute()
    output_destination(out, project_root=project_root, area='exports')
    workbook_name = 'WorkflowRules.PLACEHOLDER.xlsm'
    zip_name = 'WorkflowRules.PLACEHOLDER.zip'
    members = {workbook_name: workbook_bytes, candidate.name: rules_bytes}
    existing_zip = load_module('src_placeholder_zip_contract', UPLOAD.parent / 'rule_zip.py')
    buffer = io.BytesIO()
    with ZipFile(buffer, 'w') as archive:
        archive.comment = existing_zip.PLACEHOLDER_MARKER
        for name, content in members.items():
            entry = ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            entry.compress_type = ZIP_DEFLATED
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, content)
    zipped = buffer.getvalue()
    with ZipFile(io.BytesIO(zipped)) as archive:
        if archive.testzip() is not None or any(archive.read(name) != content for name, content in members.items()):
            raise ValueError('Placeholder archive content/CRC mismatch')
    status = {
        'schemaVersion': 1, 'mode': 'placeholder', 'status': 'packaged_for_preview',
        'workflowCode': rules['workflowName'], 'templateVersion': rules['templateVersion'],
        'rules': {'file': candidate.name, 'sha256': evidence['candidateSha256'],
                  'status': 'validated', 'counts': evidence['counts']},
        'workbook': {'file': workbook_name, 'sha256': evidence['templateSha256'],
                     'status': 'unchanged_basic_template_placeholder', 'populated': False},
        'zip': {'file': zip_name, 'sha256': hashlib.sha256(zipped).hexdigest(),
                'members': list(members), 'size': len(zipped),
                'checks': 'CRC and exact source bytes verified', 'nativeGenerated': False},
        'nativeSpreadsheetImportVerified': False, 'semanticRoundTripVerified': False,
        'deploymentReady': False, 'fusionOperations': 0,
        'resume': 'Import the rules into a fresh template copy, verify and obtain acceptance of the saved workbook, package it with the exact imported JSON, and use upload-handoff with real target readiness. Do not remove the placeholder marker to reuse this archive.'}
    script = str(UPLOAD.relative_to(ROOT))
    preview = {
        'schemaVersion': 1, 'status': 'preview_only', 'mode': 'placeholder',
        'workflowCode': rules['workflowName'], 'templateVersion': rules['templateVersion'],
        'package': zip_name, 'zipSha256': status['zip']['sha256'],
        'environment': None, 'workflowId': None, 'uploadId': None,
        'callingSkill': 'erp.financials.application-extensions.manage-workflow-rules-in-spreadsheet',
        'executionScript': script, 'fusionOperations': 0, 'executionAllowed': False,
        'stages': [
            {'stage': 'validate-zip', 'status': 'deferred_until_native_workbook',
             'requires': ['Verified populated workbook', 'Verified workbook-plus-JSON ZIP', 'Reviewed template-member contract', 'Target and complete supplied rule-set review'],
             'produces': ['zip-validation.json', 'zip-verification.json']},
            {'stage': 'prepare-upload', 'status': 'planned_not_executed',
             'requires': ['Verified environment/workflow', 'Valid native ZIP and validation evidence', 'Exact plan approval'],
             'produces': ['Upload ID', 'Document ID and signed WCC parameters']},
            {'stage': 'complete-upload', 'status': 'planned_not_executed',
             'requires': ['Verified WCC transfer', 'Same immutable native ZIP', 'Declared attachment contract and exact plan approval'],
             'produces': ['Verified attachment association and content/hash evidence']},
            {'stage': 'submit-ess', 'status': 'planned_not_executed',
             'requires': ['Upload/attachment/ZIP evidence', 'Verified CreateWorkflowRules job contract', 'Exact plan approval'],
             'parameters': ['UploadID', 'WorkflowID', 'Comments'],
             'produces': ['ESS request ID', 'Terminal status and available process log']}
        ],
        'note': 'A target-independent flow preview, not a live dry-run response. No tenant IDs, successful uploads, attachments or ESS responses are fabricated.'}
    values = {'package-status.json': status, 'upload-handoff-preview.json': preview}
    if not dry_run:
        write_new(out, {}, project_root=project_root, area='exports')
        for name, content in members.items():
            write_artifact(out / name, content)
        write_artifact(out / zip_name, zipped)
        # Exercise the same owning-workflow entry that a prepared ZIP uses.
        template_contract = {'workflowCode': rules['workflowName'], 'templateVersion': rules['templateVersion'],
                             'reviewed': True, 'xlsm_member': workbook_name, 'json_member': candidate.name}
        try:
            existing_zip.validate(out / zip_name, template_contract, 'LOCAL_PREVIEW', rules['workflowName'], 'placeholder packaging check')
        except ValueError as ex:
            if not str(ex).startswith('Placeholder package is preview-only'):
                raise
            status['liveUploadGuardVerified'] = True
        else:
            raise ValueError('Placeholder package must be rejected by the live upload validator')
        for name, value in values.items():
            write_artifact(out / name, json.dumps(value, indent=2) + '\n')
    return {'status': 'dry-run' if dry_run else 'packaged_for_preview', 'outputDirectory': str(out),
            'outputs': [*members, zip_name, *values], 'package': status, 'uploadPreview': preview}


def settled_workbook_readback(workbook, candidate, template, quiet_seconds=20, timeout=60):
    """Verify one stable post-save snapshot; never reuse a pre-settlement hash."""
    workbook = Path(workbook)
    deadline = time.monotonic() + timeout
    previous = None
    stable_since = None
    while True:
        now = time.monotonic()
        payload = workbook.read_bytes()
        digest = hashlib.sha256(payload).hexdigest()
        if digest != previous:
            previous, stable_since = digest, now
        if now - stable_since >= quiet_seconds:
            readback = workbook_readback.verify(io.BytesIO(payload), candidate, template)
            if contract.sha(workbook) != digest:
                raise ValueError('Workbook changed during independent verification')
            if readback.get('workbookSha256') != digest:
                raise ValueError('Readback does not bind the verified workbook snapshot')
            return readback
        if now >= deadline:
            raise TimeoutError('Workbook did not settle after native save within the bounded wait')
        time.sleep(1)


def reverify_native(plan_dir, dry_run=False, settle_post_save=False):
    """Recheck a completed, unchanged native save without rerunning Excel."""
    folder = Path(plan_dir)
    p = contract.read_json(folder / 'native-plan.json')
    context = contract.read_json(folder / 'workflow-context.json')
    native = load_module('src_native_runner', NATIVE)
    native.validate_project_paths(p)
    run = Path(p['runDirectory'])
    result_path = native.regular(run / 'result.json')
    prior_hash = contract.sha(result_path)
    previous = contract.read_json(result_path)
    marker = native.regular(run / 'native-stage.txt').read_text(encoding='utf-8-sig').strip()
    if (p['operation'] not in {'import', 'import-opened', 'save-opened'}
            or previous.get('planSha256') != native.digest(p)
            or previous.get('stage') not in {'complete', 'independent_verification'}
            or previous.get('status') not in {'verified', 'failed', 'native_finished'}
            or marker != 'complete' or previous.get('workbook') != p['workingWorkbook']):
        raise ValueError('Reverification requires a correlated completed native save')
    workbook = native.regular(p['workingWorkbook'])
    if settle_post_save and ((run / 'review-display.json').exists()
                            or previous.get('status') != 'verified'
                            or previous.get('nativeVerified') is not True):
        raise ValueError('Post-save recovery requires a verified import before its first review')
    if workbook.parent != run.absolute() or (not settle_post_save and contract.sha(workbook) != previous.get('workbookSha256')):
        raise ValueError('Saved workbook changed; reconcile before reverification')
    candidate = prepared_inputs(context['preparedDirectory'], context['sourceTemplate'], verification_only=True)
    if (p['rulesSha256'] != contract.sha(candidate)
            or context['candidateSha256'] != contract.sha(candidate)
            or p['sourceSha256'] != contract.sha(context['sourceTemplate'])):
        raise ValueError('Reverification inputs differ from the completed native plan')
    readback = (settled_workbook_readback(workbook, contract.read_json(candidate), context['sourceTemplate'])
                if settle_post_save else workbook_readback.verify(workbook, contract.read_json(candidate), context['sourceTemplate']))
    verified_hash = readback['workbookSha256'] if settle_post_save else previous['workbookSha256']
    if (contract.sha(result_path) != prior_hash
            or contract.sha(workbook) != verified_hash):
        raise ValueError('Native evidence changed during reverification')
    record_path = run / ('reverification-' + prior_hash[:16] + '.json')
    result = {**previous, 'status': 'verified', 'nativeVerified': True, 'stage': 'complete',
              'verificationImplementationSha256': implementation_evidence()['sha256'],
              'validationPolicy': workbook_readback.VALIDATION_POLICY,
              'message': 'Completed native save reverified using SRC policy-content validation',
              'recommendedAction': 'Complete remaining prerequisites before consumer review',
              'reverificationRef': str(record_path), 'previousResultSha256': prior_hash}
    if settle_post_save:
        result.update(workbookSha256=verified_hash, preReviewRecovery=True)
    result.pop('failureClass', None)
    if not dry_run:
        # Preserve the old failure and the new readback before updating status.
        with record_path.open('x', encoding='utf-8') as output:
            json.dump({'previousResult': previous, 'previousResultSha256': prior_hash,
                       'readback': readback, 'result': result}, output, indent=2)
            output.write('\n')
        write_artifact(result_path, json.dumps(result, indent=2) + '\n', replace=True)
    return {**result, 'status': 'dry-run' if dry_run else 'verified'}


def upload_handoff(zip_path, candidate, template, environment, reviewer, readiness, profile_path, task_code=None):
    ready = contract.read_json(readiness)
    if (ready.get('environment') != environment or ready.get('candidateSha256') != contract.sha(candidate)
            or ready.get('workflowCode') != contract.read_json(candidate)['workflowName']
            or ready.get('completeRuleSetReviewed') is not True
            or not ready.get('reviewedBy')
            or ready.get('businessReview') != 'approved'):
        raise ValueError('Require target-bound complete rule-set and business review from the owning workflow')
    review_path = ready.get('workbookReview')
    if not review_path or ready.get('workbookReviewSha256') != contract.sha(review_path):
        raise PermissionError('Require recorded user workbook acceptance before assisted upload handoff')
    accepted = contract.read_json(review_path)
    require_workbook_review(review_path, accepted['workbook'], candidate)
    receipt = ({} if accepted.get('reconciliation')
               else contract.read_json(Path(accepted['workbook']).parent / 'review-display.json'))
    if receipt.get('method') == MANUAL_EXCEL:
        verified = verify_manual_excel_zip(zip_path, candidate, template, accepted['workbook'],
                                           environment, reviewer, profile_path, task_code)
        if (verified['zipSha256'] != ready.get('zipSha256')
                or contract.sha(accepted['workbook']) != accepted['workbookSha256']
                or contract.sha(candidate) != accepted['candidateSha256']):
            raise ValueError('ZIP confirmation, accepted workbook or prepared rules changed')
        return handoff_values(verified, zip_path, environment, readiness, profile_path, 'sop')
    packaging = {}
    if ready.get('packagingMethod') == 'fscr-native-output-recovery':
        recovery = load_module('src_zip_recovery', NATIVE.with_name('native_zip_recovery.py'))
        packaging = recovery.verify_handoff(ready, zip_path, candidate, template, environment, sys.modules[__name__])
    elif ready.get('packagingMethod') not in (None, 'native'):
        raise ValueError('Unsupported packaging method in deployment readiness')
    verified = verify_zip(zip_path, candidate, template, environment, reviewer, profile_path,
                          packaging_recovery=packaging.get('packagingRecoveryAuthorization'), task_code=task_code)
    verified.update(packaging)
    return handoff_values(verified, zip_path, environment, readiness, profile_path, 'sop', packaging)


def prepared_zip_handoff(zip_path, environment, reviewer, readiness, profile_path, task_code=None):
    profile = workflow_selection.load_profile(profile_path, task_code)
    workflow_selection.validate_profile(profile_path, profile)
    ready = contract.read_json(readiness)
    archive = load_module('src_manual_zip', UPLOAD.parent / 'rule_zip.py')
    zip_hash = archive.bounded_zip_digest(zip_path, check_ancestors=True)
    if (ready.get('environment') != environment or ready.get('workflowCode') != profile['workflowName']
            or ready.get('zipSha256') != zip_hash
            or ready.get('completeRuleSetReviewed') is not True
            or ready.get('businessReview') != 'approved' or not ready.get('reviewedBy')):
        raise ValueError('Require target-bound confirmation of the complete supplied ZIP and replacement scope')
    verified = archive.inspect_prepared(zip_path, environment, profile['workflowName'], reviewer)
    if verified['zipSha256'] != zip_hash:
        raise ValueError('ZIP changed after deployment confirmation; review the new artifact')
    verified['fsmTaskCode'] = profile['fsmTaskCode']
    return handoff_values(verified, zip_path, environment, readiness, profile_path, 'prepared-zip')


def handoff_values(verified, zip_path, environment, readiness, profile_path, entry_mode, packaging=None):
    packaging = packaging or {}
    context = {'fsmTaskCode': verified['fsmTaskCode'],
               'profileSha256': workflow_selection.profile_sha(profile_path), 'entryMode': entry_mode}
    verified['uploadValidationEvidence'].update(context)
    return {'zip-verification.json': verified,
            'template-contract.json': verified['templateContract'],
            'zip-validation.json': verified['uploadValidationEvidence'],
            'upload-handoff.json': {
                'status': 'ready_for_upload_plan', 'environment': environment,
                'fsmTaskCode': verified['fsmTaskCode'],
                **context,
                'workflowCode': verified['workflowCode'], 'local_rule_zip': str(Path(zip_path).absolute()),
                'zip_sha256': verified['zipSha256'], 'readinessEvidenceSha256': contract.sha(readiness),
                'callingSkill': 'erp.financials.application-extensions.manage-workflow-rules-in-spreadsheet',
                **packaging,
                'executionScript': str(UPLOAD.relative_to(ROOT)),
                'remainingStages': ['local task validation', 'exact ZIP approval', 'prepare-upload',
                                    'WCC upload', 'complete-upload', 'WCC hash verification',
                                    'ESS submission', 'record-submission', 'ESS monitoring'],
                'executionApproval': 'Approve the exact ZIP, target and SRC deployment plan and confirm required access before dispatch',
                'completionScope': 'terminal ESS success; delayed jobs remain submitted and monitored',
                'executionPrerequisites': 'Verify target authorization and upload/attachment/ESS prerequisites at their declared stages'}}


def qualification_report(plan_dirs, package_results, project_root):
    """Correlate recorded local evidence; never resume or replay an operation."""
    contract.require(bool(plan_dirs), 'Require at least one recorded native plan')
    native = load_module('src_qualification_paths', NATIVE)
    project = reject_links(project_root)
    native.export_path(project / 'exports/.src-report-preflight', project)

    def local(path, area):
        path = reject_links(path)
        contract.require(path.is_relative_to(project / area), 'Qualification evidence must stay in the selected project ' + area)
        return native.regular(path)

    def record(path, area):
        path = local(path, area)
        contract.require(path.stat().st_size <= 10_000_000, 'Qualification JSON exceeds size limit')
        return contract.read_json(path)

    packages = [(local(path, 'exports'), record(path, 'exports')) for path in package_results]
    contract.require(len({str(path) for path, _ in packages}) == len(packages), 'Duplicate package result')
    rows, used_packages, seen = [], set(), set()
    entries = workflow_selection.directory_entries()
    for directory in plan_dirs:
        plan_path = local(Path(directory) / 'native-plan.json', 'artifacts')
        contract.require(plan_path not in seen, 'Duplicate native plan')
        seen.add(plan_path)
        plan = record(plan_path, 'artifacts')
        context = record(plan_path.with_name('workflow-context.json'), 'artifacts')
        contract.require(plan['operation'] == 'import' and plan['platform'] in {'mac', 'windows'},
                         'Qualification report requires a recorded native import plan')
        contract.require(reject_links(plan['projectRoot']) == project, 'Native plan project mismatch')
        candidate = local(plan['rulesPath'], 'artifacts')
        contract.require(contract.sha(candidate) == plan['rulesSha256'] == context['candidateSha256'],
                         'Recorded native candidate changed')
        document = record(candidate, 'artifacts')
        matches = [entry for entry in entries if entry['workflowCode'] == document['workflowName']]
        contract.require(len(matches) == 1, 'Native evidence requires one registered workflow')
        folder = ROOT / matches[0]['profile']
        template = select_template(folder)
        profile, meta, product, _ = profile_context(folder, template)
        contract.require(reject_links(plan['sourceWorkbook']) == reject_links(template)
                         == reject_links(context['sourceTemplate'])
                         and plan['sourceSha256'] == meta['templateSha256'], 'Native evidence template mismatch')
        assessment = assess_capabilities(document, meta, product, profile)
        result_path = local(Path(plan['runDirectory']) / 'result.json', 'exports')
        result = record(result_path, 'exports')
        contract.require(result['planSha256'] == native.digest(plan)
                         and result['operation'] == 'import' and result['platform'] == plan['platform'],
                         'Native result does not match its recorded plan')
        contract.require(result['status'] in {'verified', 'failed', 'timeout'}, 'Native result is not terminal')
        observation = {'status': result['status'], 'stage': result.get('stage'), 'platform': plan['platform'],
                       'plan': str(plan_path), 'planSha256': native.digest(plan),
                       'result': str(result_path), 'resultSha256': contract.sha(result_path),
                       'templateSha256': plan['sourceSha256'], 'candidateSha256': plan['rulesSha256'],
                       'adapterSha256': plan['adapterSha256'],
                       'executionImplementationSha256': plan['engineImplementationSha256'],
                       'scope': 'recorded local execution evidence, not independent attestation or target certification'}
        saved = {'status': 'not_verified', 'reason': 'Recorded native operation did not pass independent verification'}
        packaged = []
        if result['status'] == 'verified':
            contract.require(result.get('nativeVerified') is True, 'Verified native result lacks verification flag')
            book = local(result['workbook'], 'exports')
            contract.require(book == reject_links(plan['workingWorkbook']), 'Recorded workbook path mismatch')
            if contract.sha(book) != result['workbookSha256']:
                saved = {'status': 'changed', 'reason': 'Workbook bytes differ from the recorded native result; retain reconciliation separately'}
            else:
                checked = workbook_readback.verify(book, document, template)
                saved = {'status': 'verified', 'checks': len(checked['checks']), 'workbookSha256': result['workbookSha256']}
                for path, package in packages:
                    if (package.get('candidateSha256') != plan['rulesSha256']
                            or package.get('workbookSha256') != result['workbookSha256']):
                        continue
                    contract.require(package['status'] == 'verified', 'Package result is not verified')
                    archive = local(package['zip'], 'exports')
                    contract.require(contract.sha(archive) == package['zipSha256'], 'Recorded ZIP changed')
                    verified = verify_zip(archive, candidate, template, 'LOCAL_EVIDENCE_REVIEW',
                                          'read-only qualification report', folder)
                    contract.require(verified['zipSha256'] == package['zipSha256'], 'ZIP changed during verification')
                    used_packages.add(path)
                    packaged.append({'status': 'verified', 'result': str(path), 'resultSha256': contract.sha(path),
                                     'zip': str(archive), 'zipSha256': package['zipSha256'],
                                     'scope': 'current package verification; no business acceptance or deployment'})
        rows.append({'workflowCode': meta['workflowName'], 'requestedFeatures': assessment['requestedFeatures'],
                     'templateFeatures': meta['features'], 'assessment': assessment,
                     'nativeObservation': observation, 'savedWorkbook': saved, 'packages': packaged,
                     'targetQualification': 'not_assessed'})
    contract.require(len(used_packages) == len(packages), 'Package evidence has no intact matching native run')
    return {'schemaVersion': 1, 'scope': 'explicitly supplied native runs and packages only', 'cases': rows,
            'verificationImplementationSha256': implementation_evidence()['sha256'],
            'targetQualification': 'not_assessed', 'deploymentReady': False,
            'limitations': ['Recorded results are local evidence, not authenticated execution attestations',
                            'Historical execution identity and current artifact verification are separate',
                            'Omitted workflows, features and platforms remain unassessed']}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(dest='command', required=True)
    selection = cmds.add_parser('select-workflow', help='Infer a registered workflow and offer manual/SOP options')
    selection.add_argument('--request', default='')
    selection.add_argument('--workflow-code')
    selection.add_argument('--task-code')
    listing = cmds.add_parser('list-templates', help='List maintained seeded templates without opening them')
    listing.add_argument('--profile', required=True, type=Path)
    assessment = cmds.add_parser('assess-capabilities', help='Read-only policy-specific operation coverage; no desktop or target calls')
    assessment.add_argument('--profile', required=True, type=Path)
    assessment.add_argument('--template', type=Path)
    assessment.add_argument('--draft', required=True, type=Path)
    assessment.add_argument('--task-code')
    report = cmds.add_parser('capability-report', help='Read-only coverage summary for explicitly supplied workflow documents')
    report.add_argument('--draft', required=True, nargs='+', type=Path)
    report.add_argument('--format', choices=['json', 'markdown'], default='json')
    qualification = cmds.add_parser('qualification-report', help='Read-only correlation of recorded native imports and optional direct packages; never replay')
    qualification.add_argument('--plan-dir', required=True, nargs='+', type=Path)
    qualification.add_argument('--package-result', nargs='*', type=Path, default=[])
    qualification.add_argument('--project-root', required=True, type=Path)
    qualification.add_argument('--format', choices=['json', 'markdown'], default='json')
    copying = cmds.add_parser('copy-template', help='Provide a fresh working copy; never edit the seed')
    copying.add_argument('--profile', required=True, type=Path)
    copying.add_argument('--name', required=True, help='Exact name returned by list-templates')
    copying.add_argument('--output-dir', required=True, type=Path)
    copying.add_argument('--project-root', type=Path)
    copying.add_argument('--synthetic-fixture', action='store_true')
    copying.add_argument('--dry-run', action='store_true')
    i = cmds.add_parser('intake')
    i.add_argument('--policy', required=True, type=Path)
    i.add_argument('--template', type=Path, help='Override the latest bundled template for the selected product')
    i.add_argument('--profile', type=Path, required=True, help='Registered workflow directory; common defaults and optional Markdown exceptions')
    i.add_argument('--output-dir', required=True, type=Path)
    i.add_argument('--extract-text', action='store_true', help='Optional DOCX/TXT/MD text view for LLM reading, never policy interpretation')
    i.add_argument('--dry-run', action='store_true')
    c = cmds.add_parser('prepare')
    for name in ('policy', 'output-dir'):
        c.add_argument('--' + name, required=True, type=Path)
    c.add_argument('--template', type=Path, help='Override the latest bundled template for the selected product')
    c.add_argument('--draft', required=True, type=Path, help='LLM-authored SRC rules JSON to validate without policy transformation')
    c.add_argument('--evidence', required=True, type=Path, help='Policy/rules hashes, source references and unresolved decisions')
    c.add_argument('--profile', type=Path, required=True, help='Same workflow directory selected at intake')
    c.add_argument('--dry-run', action='store_true')
    c.add_argument('--validation-scope', choices=['native', 'authoring'], default='native', help='authoring preserves advanced native JSON with shape/reference checks only; cannot enter native execution')
    c.add_argument('--json-encoding', choices=['utf-8', 'utf-16'], default='utf-16', help='Rules JSON encoding: default UTF-16LE with BOM for SRC file import on Mac/Windows; use UTF-8 only for a verified compatible consumer')
    for command in (i, c):
        command.add_argument('--project-root', type=Path, help='Initialized project workspace; register outputs and run/token evidence through project services')
    recheck = cmds.add_parser('reverify-native', help='Revalidate a completed native save; never rerun Excel')
    recheck.add_argument('--plan-dir', required=True, type=Path)
    recheck.add_argument('--dry-run', action='store_true')
    recheck.add_argument('--settle-post-save', action='store_true', help='Before first review only: reverify settled saved bytes, preserving original native evidence')
    reconcile = cmds.add_parser('reconcile-native', help='Verify and snapshot a later save without reimporting')
    reconcile.add_argument('--plan-dir', required=True, type=Path)
    reconcile.add_argument('--output-dir', required=True, type=Path)
    reconcile.add_argument('--dry-run', action='store_true')
    saved_import = cmds.add_parser('recover-saved-import', help='Freeze an explicitly confirmed saved-and-closed import; no Excel or macro replay')
    saved_import.add_argument('--plan-dir', required=True, type=Path)
    saved_import.add_argument('--confirmation', required=True, type=Path)
    saved_import.add_argument('--output-dir', required=True, type=Path)
    saved_import.add_argument('--dry-run', action='store_true')
    review = cmds.add_parser('open-review', help='Hand off the verified workbook for manual review in Excel')
    review.add_argument('--prepared', required=True, type=Path)
    review.add_argument('--native-run-dir', required=True, type=Path)
    review.add_argument('--project-root', required=True, type=Path)
    review.add_argument('--dry-run', action='store_true')
    import_handoff = cmds.add_parser('manual-excel-handoff', help='Provide the JSON and instructions for manual Excel import')
    manual_review = cmds.add_parser('review-manual-workbook', help='Verify the manually saved workbook and prepare customer review')
    for command in (import_handoff, manual_review):
        for name in ('prepared', 'workbook', 'project-root'):
            command.add_argument('--' + name, required=True, type=Path)
        command.add_argument('--dry-run', action='store_true')
    import_handoff.add_argument('--output-dir', required=True, type=Path)
    excel_zip = cmds.add_parser('verify-excel-zip', help='Verify the customer-generated ZIP against the accepted workbook and rules')
    for name in ('prepared', 'workbook-review', 'zip', 'project-root'):
        excel_zip.add_argument('--' + name, required=True, type=Path)
    excel_zip.add_argument('--environment', required=True)
    excel_zip.add_argument('--reviewer', required=True)
    h = cmds.add_parser('upload-handoff')
    for name in ('zip', 'candidate', 'template', 'readiness', 'output-dir'):
        h.add_argument('--' + name, required=True, type=Path)
    h.add_argument('--environment', required=True)
    h.add_argument('--reviewer', required=True)
    h.add_argument('--profile', type=Path, required=True, help='Workflow directory selected for this candidate and ZIP')
    h.add_argument('--dry-run', action='store_true')
    h.add_argument('--project-root', type=Path, help='Initialized project workspace for upload handoff artifacts')
    manual = cmds.add_parser('prepared-zip-handoff', help='Enter the shared upload flow with a user-generated ZIP')
    for name in ('zip', 'readiness', 'profile', 'output-dir'):
        manual.add_argument('--' + name, required=True, type=Path)
    manual.add_argument('--environment', required=True)
    manual.add_argument('--reviewer', required=True)
    manual.add_argument('--project-root', type=Path)
    manual.add_argument('--dry-run', action='store_true')
    placeholder = cmds.add_parser('package-placeholder', help='Package the unchanged basic template with validated rules for local review; never upload')
    for name in ('prepared', 'template', 'output-dir'):
        placeholder.add_argument('--' + name, required=True, type=Path)
    placeholder.add_argument('--dry-run', action='store_true')
    placeholder.add_argument('--project-root', type=Path, required=True)
    for command in (i, c, h, manual, placeholder):
        command.add_argument('--synthetic-fixture', action='store_true', help='Allow fictional fixture output inside the FSCR workspace')
    for command in (copying, i, c, h, manual):
        command.add_argument('--task-code', help='Registered originating FSM task from workflow selection; defaults to the shared owner')
    a = parser.parse_args()
    stage = 'input_validation'
    try:
        if a.command == 'select-workflow':
            result = workflow_selection.select(a.request, a.workflow_code, a.task_code)
            print(json.dumps(result, indent=2))
            return 0 if result['status'] == 'selected' else 2
        if a.command == 'list-templates':
            workflow_selection.validate_profile(a.profile, workflow_selection.load_profile(a.profile))
            print(json.dumps({'templates': workflow_selection.templates(a.profile)}, indent=2))
            return 0
        if a.command == 'assess-capabilities':
            template = select_template(a.profile, a.template)
            profile, meta, context, _ = profile_context(a.profile, template, a.task_code)
            report = assess_capabilities(contract.read_json(a.draft), meta, context, profile)
            print(json.dumps(report, indent=2))
            return 1 if report['operations']['authoring']['status'] == 'invalid' else 0
        if a.command == 'capability-report':
            from src_engine.reports import summarize, markdown
            entries = workflow_selection.directory_entries()
            assessments = []
            for path in a.draft:
                document = contract.read_json(path)
                matches = [e for e in entries if isinstance(document, dict) and e['workflowCode'] == document.get('workflowName')]
                contract.require(len(matches) == 1, 'Document requires one registered workflow identity')
                folder = ROOT / matches[0]['profile']
                template = select_template(folder)
                profile, meta, context, _ = profile_context(folder, template)
                assessments.append(assess_capabilities(document, meta, context, profile))
            report = summarize(assessments)
            print(markdown(report) if a.format == 'markdown' else json.dumps(report, indent=2))
            return 1 if any(r['operations']['authoring'] == 'invalid' for r in report['workflows']) else 0
        if a.command == 'qualification-report':
            from src_engine.reports import qualification_markdown
            report = qualification_report(a.plan_dir, a.package_result, a.project_root)
            print(qualification_markdown(report) if a.format == 'markdown' else json.dumps(report, indent=2))
            return 0
        if a.command == 'copy-template':
            workflow_selection.validate_profile(a.profile, workflow_selection.load_profile(a.profile))
            values = workflow_selection.copy_values(a.profile, a.name, a.task_code)
            output_destination(a.output_dir, a.synthetic_fixture, a.project_root, area='exports')
            if not a.dry_run:
                write_new(a.output_dir, values, a.synthetic_fixture, a.project_root, area='exports')
            print(json.dumps({'status': 'dry-run' if a.dry_run else 'copied',
                'outputs': [str(a.output_dir / name) for name in values],
                'selection': values['template-copy.json'],
                'projectRegistrationRequired': bool(a.project_root) and not a.dry_run}))
            return 0
        if a.command in {'intake', 'prepare'}:
            output_destination(a.output_dir, a.synthetic_fixture, a.project_root)
        if a.command == 'package-placeholder':
            print(json.dumps(package_placeholder(a.prepared, a.template, a.output_dir, a.synthetic_fixture, a.dry_run, a.project_root), indent=2))
            return 0
        if a.command == 'reconcile-native':
            print(json.dumps(reconcile_native(a.plan_dir, a.output_dir, a.dry_run), indent=2))
            return 0
        if a.command == 'recover-saved-import':
            print(json.dumps(recover_saved_import(a.plan_dir, a.confirmation, a.output_dir, a.dry_run), indent=2))
            return 0
        if a.command == 'reverify-native':
            print(json.dumps(reverify_native(a.plan_dir, a.dry_run, a.settle_post_save), indent=2))
            return 0
        if a.command == 'open-review':
            print(json.dumps(open_review(a.prepared, a.native_run_dir, a.dry_run,
                                         project_root=a.project_root), indent=2))
            return 0
        if a.command == 'manual-excel-handoff':
            print(json.dumps(manual_excel_handoff(a.prepared, a.workbook, a.project_root,
                                                 a.output_dir, a.dry_run), indent=2))
            return 0
        if a.command == 'review-manual-workbook':
            print(json.dumps(review_manual_workbook(a.prepared, a.workbook, a.project_root, a.dry_run), indent=2))
            return 0
        if a.command == 'verify-excel-zip':
            accepted = contract.read_json(a.workbook_review)
            workbook, template, candidate, validation = manual_excel_inputs(a.prepared, accepted['workbook'], a.project_root)
            require_workbook_review(a.workbook_review, workbook, candidate)
            artifacts = load_module('src_manual_zip_artifact', NATIVE)
            zip_path = artifacts.regular(artifacts.export_path(a.zip, a.project_root))
            verified = verify_manual_excel_zip(zip_path, candidate, template, workbook, a.environment,
                                               a.reviewer, validation['profilePath'], validation.get('fsmTaskCode'))
            require_workbook_review(a.workbook_review, workbook, candidate)
            print(json.dumps(verified, indent=2))
            return 0
        if a.command == 'prepared-zip-handoff':
            values = prepared_zip_handoff(a.zip, a.environment, a.reviewer, a.readiness, a.profile, a.task_code)
        elif a.command == 'upload-handoff':
            values = upload_handoff(a.zip, a.candidate, a.template, a.environment, a.reviewer, a.readiness, a.profile, a.task_code)
        elif a.command == 'intake':
            a.template = select_template(a.profile, a.template)
            p, m, context, catalog = profile_context(a.profile, a.template, a.task_code)
            source = {'policySha256': contract.sha(a.policy), 'sourceName': a.policy.name}
            values = {'policy-source.json': source,
                      'template-selection.json': {'path': str(a.template.resolve()),
                          'templateSha256': m['templateSha256'], 'templateVersion': m['templateVersion'],
                          'workflowName': m['workflowName']},
                      'template-metadata.json': m, 'product-context.json': context,
                      'compiled-template-contract.json': TemplateContract.from_metadata(m).evidence(),
                      'engine-implementation.json': implementation_evidence(),
                      'product-knowledge.json': catalog, 'resolved-workflow-profile.json': p}
            if a.extract_text:
                values['policy-text-view.json'] = policy_source.read_text(a.policy)
        else:
            values = prepare(a.policy, a.template, a.profile, a.draft, a.evidence, a.validation_scope, a.json_encoding, a.task_code)
        if not getattr(a, 'dry_run', False):
            stage = 'artifact_persistence'
            write_new(a.output_dir, values, a.synthetic_fixture, getattr(a, 'project_root', None))
        result = {'status': 'dry-run' if getattr(a, 'dry_run', False) else 'written', 'outputs': list(values)}
        if 'validation.json' in values:
            result['validation'] = values['validation.json']
        if getattr(a, 'project_root', None) and not a.dry_run:
            result['projectRegistrationRequired'] = True
            result['nextAction'] = 'Register artifact records, update project state and append run/token usage using the selected persistence workflow before completing the skill'
        print(json.dumps(result))
        return 0
    except (ValueError, KeyError, TypeError, OSError, ET.ParseError, BadZipFile) as ex:
        if isinstance(ex, PermissionError):
            stage = 'approval_blocker'
        action = 'Correct the inputs or choose a fresh output directory; do not overwrite partial outputs'
        print(json.dumps({'status': 'failed', 'stage': a.command, 'failureClass': stage,
                          'message': str(ex) if isinstance(ex, (ValueError, PermissionError)) else 'Input could not be read or artifacts could not be persisted',
                          'recommendedAction': action,
                          'environment': None, 'externalIds': [], 'errors': [stage]}))
        return 1


if __name__ == '__main__':
    sys.exit(main())
