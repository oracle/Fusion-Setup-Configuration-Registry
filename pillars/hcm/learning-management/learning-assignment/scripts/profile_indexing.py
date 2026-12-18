"""Profile search indexing after verified creation; Core owns all Fusion I/O.

Imported by the trusted active host, never from workbook flags or approval files.
This index-wide job is independent of learner-record batch ingestion.
"""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

from copy import deepcopy
import json
from pathlib import Path
import time
from types import SimpleNamespace
from urllib.parse import urlsplit

import assignment_followup as F
from assignment_core import CoreESSAdapter

JOB = 'JobDefinition://oracle/apps/ess/fnd/applcore/FndOSCSIndexIngestJob'
INDEX = 'fa-hcm-learningassignmentprofile'
SKILL = 'hcm.learning-management.learning-assignment.learning-assignment-profiles'
MAX_AGE = 300
TERMINAL = {'SUCCEEDED', 'SUCCESS', 'WARNING', 'SUCCEEDED_WITH_WARNINGS',
            'ERROR', 'FAILED', 'CANCELLED', 'CANCELED', 'EXPIRED'}


def terminal(row):
    """Use Core classification, including FINISHED/cause/phase variants."""
    core = F._module('profile_index_status_core',
                     'core/fusion-api/ess-job-submitter/scripts/ess_job_submitter.py')
    if row.get('state') and not core.terminal_by_text(row['state']):
        return False  # A RUNNING state with a completion timestamp conflicts.
    return core.is_terminal_status(row)


def payload():
    return {'jobDefinitionId': JOB, 'application': 'FscmEss', 'requestParameters': [
        {'name': 'submit.argument1', 'paramType': 'STRING', 'value': INDEX}]}


def preview(context):
    """Include this exact job in the normal create preview, before load consent."""
    if (context.get('skill_id') != SKILL
            or context.get('task_code') != 'CUSTOM_LEARNING_ASSIGNMENT_PROFILES'):
        raise ValueError('LAP-PROFILE-INDEX: assignment-profile task required')
    return F.COMMON.prepare(context, [{'id': 'profile_index',
        'purpose': 'Refresh Learning Assignment Profiles search index',
        'scope': 'Entire ' + INDEX + ' index, including other assignment profiles',
        'trigger': 'All creation loads in the approved request finished successfully and all profiles verified; '
                   'current ESS readiness and no overlapping index request',
        'after': [], 'payload': payload()}])


def bind_creation(context, receipt, *, operation, profile_ids, load_status,
                  accepted_at, completed_at, observed_at, readback_status,
                  complete, evidence_ref):
    """Bind all profiles in this create load without requiring a processing ID.

The host must independently reconcile the entire requested profile set, its
saved fields and selected criteria/attachments. Learner outcomes stay separate.
"""
    preview(context)
    F._receipt(receipt)
    if (operation != 'create' or load_status != 'SUCCEEDED'
            or readback_status != 'verified' or complete is not True or not evidence_ref
            or not isinstance(profile_ids, list) or not profile_ids
            or len(set(profile_ids)) != len(profile_ids)
            or not F.timestamp(accepted_at) <= F.timestamp(completed_at) <= F.timestamp(observed_at)):
        raise ValueError('LAP-PROFILE-INDEX: successful create and complete profile readback required')
    ids = [F._id(i) for i in profile_ids]
    if len(set(ids)) != len(ids):
        raise ValueError('LAP-PROFILE-INDEX: duplicate profile identity')
    return {'context_sha256': F.COMMON.digest(context),
            'setup_receipt_sha256': F.COMMON.digest(receipt), 'operation': operation,
            'profile_ids': ids, 'accepted_at': accepted_at,
            'completed_at': completed_at, 'observed_at': observed_at,
            'evidence_ref': evidence_ref}


def bind_batch(context, expected_references, loads):
    """One index binding for the frozen business request, across ALL Core loads.

    expected_references comes from the complete selected proposal before splitting;
    never reconstruct it from just the successful groups. Each load contains its
    actual receipt, reference-to-ID map and independently verified creation.
    """
    if (not isinstance(expected_references, list) or not expected_references
            or any(not isinstance(r, str) or not r.strip() for r in expected_references)
            or len(set(expected_references)) != len(expected_references) or not loads):
        raise ValueError('LAP-PROFILE-INDEX: complete frozen proposal required')
    seen, ids, receipts, creations = set(), [], [], []
    for load in loads:
        receipt, creation, mapping = load['receipt'], load['creation'], load['profiles']
        F._receipt(receipt)
        _binding(context, receipt, creation)
        if (not isinstance(mapping, dict) or not mapping or seen.intersection(mapping)
                or sorted(F._id(i) for i in mapping.values()) != sorted(creation['profile_ids'])):
            raise ValueError('LAP-PROFILE-INDEX: every created profile must match one proposal row')
        seen.update(mapping)
        ids.extend(creation['profile_ids'])
        receipts.append(deepcopy(receipt))
        creations.append({**deepcopy(creation), 'profile_references': deepcopy(mapping)})
    if (seen != set(expected_references) or len(set(ids)) != len(ids)
            or len({str(r['RequestId']) for r in receipts}) != len(receipts)):
        raise ValueError('LAP-PROFILE-INDEX: incomplete, extra or repeated creation load')
    ordered = sorted(zip(receipts, creations), key=lambda pair: int(pair[0]['RequestId']))
    receipt = {'loads': [pair[0] for pair in ordered]}
    creations = [pair[1] for pair in ordered]
    creation = {'context_sha256': F.COMMON.digest(context),
        'setup_receipt_sha256': F.COMMON.digest(receipt), 'operation': 'create',
        'profile_ids': sorted(ids, key=int), 'expected_references': sorted(expected_references),
        'accepted_at': min((c['accepted_at'] for c in creations), key=F.timestamp),
        'completed_at': max((c['completed_at'] for c in creations), key=F.timestamp),
        'observed_at': max((c['observed_at'] for c in creations), key=F.timestamp),
        'evidence_ref': [c['evidence_ref'] for c in creations], 'loads': creations}
    return {'receipt': receipt, 'creation': creation}


def _binding(context, receipt, creation):
    if set(receipt) == {'loads'}:
        if not isinstance(receipt['loads'], list) or not receipt['loads']:
            raise ValueError('LAP-PROFILE-INDEX: complete load receipts required')
        for item in receipt['loads']: F._receipt(item)
        children = creation.get('loads', [])
        if (len(children) != len(receipt['loads'])
                or len({str(r['RequestId']) for r in receipt['loads']}) != len(children)):
            raise ValueError('LAP-PROFILE-INDEX: batch receipt binding changed')
        for item, child in zip(receipt['loads'], children): _binding(context, item, child)
        references = creation.get('expected_references')
        if (not isinstance(references, list) or not references
                or any(not isinstance(r, str) or not r for r in references)
                or len(set(references)) != len(references)
                or len(references) != len(creation['profile_ids'])):
            raise ValueError('LAP-PROFILE-INDEX: complete retained proposal references required')
        mapped = []
        for child in children:
            mapping = child.get('profile_references')
            if (not isinstance(mapping, dict)
                    or sorted(F._id(i) for i in mapping.values()) != sorted(child['profile_ids'])):
                raise ValueError('LAP-PROFILE-INDEX: retained proposal-to-profile mapping changed')
            mapped.extend(mapping)
        if (sorted(i for c in children for i in c['profile_ids']) != sorted(creation['profile_ids'])
                or sorted(mapped) != sorted(references)
                or F.timestamp(creation['observed_at']) != max(F.timestamp(c['observed_at']) for c in children)
                or F.timestamp(creation['completed_at']) != max(F.timestamp(c['completed_at']) for c in children)
                or F.timestamp(creation['accepted_at']) != min(F.timestamp(c['accepted_at']) for c in children)):
            raise ValueError('LAP-PROFILE-INDEX: aggregate profiles or load window changed')
    else:
        F._receipt(receipt)
    if (creation.get('context_sha256') != F.COMMON.digest(context)
            or creation.get('setup_receipt_sha256') != F.COMMON.digest(receipt)
            or creation.get('operation') != 'create' or not creation.get('profile_ids')
            or not creation.get('evidence_ref')
            or not F.timestamp(creation['accepted_at']) <= F.timestamp(creation['completed_at'])
            <= F.timestamp(creation['observed_at'])):
        raise ValueError('LAP-PROFILE-INDEX: creation target/receipt binding changed')
    ids = [F._id(i) for i in creation['profile_ids']]
    if len(set(ids)) != len(ids):
        raise ValueError('LAP-PROFILE-INDEX: duplicate profile identity')


def _fresh(value, now):
    return 0 <= now - F.timestamp(value) <= MAX_AGE


def next_step(context, receipt, creation, qualification, lookup, *, approval=None,
              submission=None, stopped=False, setup_only=False, submit_only=False, now=None):
    """Choose one submit/track/defer action from current host-owned observations."""
    if stopped or setup_only or submit_only:
        return {'action': 'deferred'}
    _binding(context, receipt, creation)
    plan = preview(context)
    if approval is not None:
        # Validate retained consent even when resuming, never just its decision flag.
        consent = F.COMMON.handoff(approval, context, receipt, plan['plan']['jobs'],
                                   'profile_index', {})
        if consent['status'] == 'deferred':
            return {'action': 'deferred'}
    creation_hash = F.COMMON.digest(creation)
    if submission is not None:
        if (submission.get('plan_sha256') != plan['plan_sha256']
                or submission.get('creation_sha256') != creation_hash):
            raise ValueError('LAP-PROFILE-INDEX: retained submission belongs to another create')
        if submission.get('request_id'):
            return {'action': 'track_ingestion', 'request_id': F._id(submission['request_id'])}
        return {'action': 'blocked', 'reason': 'Reconcile reserved or uncertain submission without replay'}
    now = time.time() if now is None else now
    if (qualification.get('context_sha256') != F.COMMON.digest(context)
            or qualification.get('payload') != payload()
            or qualification.get('job_ready') is not True
            or not all(qualification.get(k) for k in ('definition_evidence_ref', 'privilege_evidence_ref'))
            or not _fresh(qualification['observed_at'], now)):
        return {'action': 'blocked', 'reason': 'Qualify current profile-index job, parameter and ESS privilege'}
    if (lookup.get('context_sha256') != F.COMMON.digest(context)
            or lookup.get('creation_sha256') != creation_hash
            or lookup.get('complete') is not True or lookup.get('active_complete') is not True
            or not lookup.get('evidence_ref') or not isinstance(lookup.get('items'), list)
            or F.timestamp(lookup['since']) > F.timestamp(creation['accepted_at'])
            or F.timestamp(lookup['observed_at']) < F.timestamp(creation['observed_at'])
            or not _fresh(lookup['observed_at'], now)):
        return {'action': 'blocked', 'reason': 'Complete current recent and active ESS lookup required'}
    matches = []
    for row in lookup['items']:
        if row.get('jobDefinitionId') != JOB or row.get('application') != 'FscmEss':
            return {'action': 'blocked', 'reason': 'Reconcile unknown job identity in duplicate lookup'}
        state = str(row.get('state', '')).upper()
        # An old terminal request cannot overlap or cover these new writes.
        # Its sparse historical parameters need not block current ingestion.
        if (terminal(row)
                and F.timestamp(row['submissionTime']) < F.timestamp(creation['completed_at'])):
            continue
        params = row.get('requestParameters')
        if not isinstance(params, list) or any(not isinstance(p, dict) for p in params):
            return {'action': 'blocked', 'reason': 'Reconcile unknown index parameters'}
        indexes = [p.get('value') for p in params if p.get('name') == 'submit.argument1']
        if len(indexes) != 1 or not isinstance(indexes[0], str):
            return {'action': 'blocked', 'reason': 'Reconcile missing or ambiguous index parameter'}
        if indexes[0] != INDEX:
            # A blank parameter targets all indexes. It cannot safely overlap ours.
            broader = (not indexes[0].strip() or '*' in indexes[0]
                       or INDEX in [i.strip() for i in indexes[0].split(',')])
            if broader and not terminal(row):
                return {'action': 'blocked', 'reason': 'Wait for the active broader index request'}
            continue
        state = str(row.get('state', '')).upper()
        if not state:
            return {'action': 'blocked', 'reason': 'Reconcile unknown index job state'}
        if F.timestamp(row['submissionTime']) < F.timestamp(creation['completed_at']):
            if not terminal(row):
                return {'action': 'blocked', 'reason': 'Wait for the older active index job; it does not cover this create'}
            continue
        matches.append(F._id(row['requestId']))
    if len(matches) > 1:
        return {'action': 'blocked', 'reason': 'Reconcile multiple matching index jobs'}
    if matches:
        return {'action': 'track_ingestion', 'request_id': matches[0], 'submitted_by_run': False}
    if approval is None:
        return {'action': 'approval_required', 'preview': plan}
    ready = F.COMMON.handoff(approval, context, receipt, plan['plan']['jobs'], 'profile_index',
        {'setup_outcome': 'verified', 'job_ready': True, 'duplicate_check': 'clear',
         'evidence_ref': creation['evidence_ref']})
    return {**ready, 'action': 'submit_profile_index' if ready['status'] == 'ready_for_core_submission'
            else 'blocked', 'plan_sha256': plan['plan_sha256'], 'creation_sha256': creation_hash}


def ingestion_observation(context, plan, creation, request_id, core_result):
    """Default completion observes ESS only; profile search is not checked."""
    if plan != preview(context) or creation.get('context_sha256') != F.COMMON.digest(context):
        raise ValueError('LAP-PROFILE-INDEX: target or plan changed')
    raw = core_result['execution_result'].get('status_payload') or {}
    params = raw.get('requestParameters')
    if (raw.get('application') != 'FscmEss' or not isinstance(params, list)
            or [p.get('value') for p in params if p.get('name') == 'submit.argument1'] != [INDEX]
            or F.timestamp(raw['submissionTime']) < F.timestamp(creation['completed_at'])):
        raise ValueError('LAP-PROFILE-INDEX: index, application or occurrence differs')
    return {**F.ess_observation(core_result, context=context, request_id=request_id, job_definition=JOB),
            'creation_sha256': F.COMMON.digest(creation), 'profile_search_visibility': 'not_checked'}


def submit_once(decision, *, project, journal_directory, core_submit, save, stopped=lambda: False):
    """Reserve durably before a single Core submission, including on unknown results."""
    if stopped():
        return {'status': 'deferred'}
    if decision.get('action') != 'submit_profile_index':
        raise ValueError('LAP-PROFILE-INDEX: approved ready handoff required')
    envelope = decision['ess_delegation_contract']
    import jsonschema
    jsonschema.validate(envelope, json.loads((F.ROOT/'schemas/ess-delegation-contract.schema.json').read_text()))
    context = envelope['audit_context']['context']
    if (envelope['request_payload'] != payload()
            or envelope['approval']['approved_payload_sha256'] != F.COMMON.digest(payload())
            or envelope['audit_context']['plan_sha256'] != preview(context)['plan_sha256']
            or decision['plan_sha256'] != preview(context)['plan_sha256']):
        raise ValueError('LAP-PROFILE-INDEX: exact approved index payload required')
    project, directory = Path(project).resolve(strict=True), Path(journal_directory).resolve(strict=True)
    if (project.parent != (F.ROOT/'project').resolve() or project.name != context['project_id']
            or not directory.is_relative_to(project)):
        raise ValueError('LAP-PERSISTENCE: selected project journal required')
    journal = F.COMMON.reserve(directory, envelope)
    record = {'status': 'submission_reserved', 'request_id': None, 'journal_ref': str(journal),
              'reserved_at': json.loads(journal.read_text())['reserved_at'],
              'plan_sha256': decision['plan_sha256'], 'creation_sha256': decision['creation_sha256']}
    save(deepcopy(record))
    if stopped():
        return record
    try:
        result = core_submit(envelope)
        if (result['audit_summary'].get('environment') != context['environment']
                or result['audit_summary'].get('rest_host') != urlsplit(context['host']).netloc
                or result['execution_result'].get('submitted') is not True):
            raise ValueError('Core receipt mismatch')
        record.update(status='submitted', request_id=F._id(result['execution_result']['requestId']))
    except Exception:
        record['status'] = 'submission_uncertain'
    save(deepcopy(record))
    return record


class CoreProfileIndexAdapter(CoreESSAdapter):
    """Reuse bounded Core status reads; submit through its primitive without POST retries."""
    def observe_ingestion(self, request_id, result):
        return ingestion_observation(self.context, self.plan, self.processing, request_id, result)

    def submit(self, envelope):
        self.preflight()
        if (self.plan != preview(self.context) or envelope['request_payload'] != payload()
                or envelope['audit_context']['context'] != self.context
                or envelope['approval'].get('explicit_submission_approval') is not True
                or envelope['approval'].get('approved_payload_sha256') != F.COMMON.digest(payload())
                or envelope['audit_context']['plan_sha256'] != self.plan['plan_sha256']):
            raise ValueError('LAP-PROFILE-INDEX: exact approved Core envelope required')
        project = (F.ROOT/'project'/self.context['project_id']).resolve(strict=True)
        if project.parent != (F.ROOT/'project').resolve():
            raise ValueError('LAP-PROFILE-INDEX: selected project required')
        control = json.loads((project/'state/project-state.json').read_text())['runbook_control']
        if (control.get('status') != 'active'
                or control.get('active_runbook_ref') != self.context['runbook_ref']
                or control.get('server_url', '').rstrip('/') != self.context['host']):
            raise ValueError('LAP-PROFILE-INDEX: active target Run Book changed')
        props = learning_security.checked_properties(self.core.read_properties(self.properties))
        args = SimpleNamespace(access_token=None, redirect_url=None, auth_code=None,
            open_browser=False, callback_timeout=1, token_cache='auto', force_login=False)
        # Any authentication renewal happens before the write. Never replay a POST.
        token = self.core.get_token(props, args)
        self.core.validate_request_payload(payload())
        response = self.core.submit_job_request(props, token, payload())
        request_id = self.core.extract_request_id(response.body, response.headers)
        return {'execution_result': {'submitted': True, 'requestId': request_id},
                'audit_summary': {'environment': self.context['environment'],
                                  'rest_host': urlsplit(self.context['host']).netloc}}
