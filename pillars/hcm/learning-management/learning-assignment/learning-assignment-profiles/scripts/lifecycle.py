"""Memory-session lifecycle workflow for the routed Learning Profiles task.

The host owns project/task selection, verified OAuth identity, reference readers,
user dialogue and approval. No CLI flag, file or dictionary can restore approval.
Runtime journals contain digests/status/IDs only, never payloads or learner rows.
"""
from copy import deepcopy
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
import time
from zoneinfo import ZoneInfo
from urllib.parse import urlsplit

import lifecycle_rules as rules
from lifecycle_rules import LifecycleError, require, common, policy

CORE_REST_SCRIPTS = common.REPO_ROOT / 'core/fusion-api/rest-api-client/scripts'
if str(CORE_REST_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(CORE_REST_SCRIPTS))
from trusted_http import validate_destination

MAX_AGE = 300
OWNER = {
    'ORA_DEST_INDIVIDUAL': 'resolve_assignment_person',
    'ORA_DEST_DIRECT': 'resolve_assignment_person',
    'ORA_DEST_ORG': 'resolve_assignment_person',
    'ORA_LEARNING_ORGANIZATION': 'resolve_assignment_user_group',
    'ORA_WORKER_ASGN_FLTRD_LST': 'resolve_assignment_worker_filtered_list',
    'ORA_LEARNER_ASGN_FLTRD_LST': 'resolve_assignment_learning_filtered_list',
    'ORA_DEST_ANALYSIS': 'resolve_assignment_analysis_report',
}


def instant(now=None):
    value = now or datetime.now(timezone.utc)
    require(isinstance(value, datetime) and value.utcoffset() is not None, 'AWARE_TIME_REQUIRED')
    return value


def fresh(value, now):
    try:
        age = (now - datetime.fromisoformat(value)).total_seconds()
        require(0 <= age <= MAX_AGE, 'STALE_LIFECYCLE_SESSION', 'approval_blocker')
    except (TypeError, ValueError):
        raise LifecycleError('STALE_LIFECYCLE_SESSION', 'approval_blocker') from None


def resolve_references(request, snapshot, client, owners, now=None):
    """Check owner timestamps after reads; explicit now is for fixed-clock tests."""
    require(callable(owners.get('catalog')), 'CATALOG_OWNER_REQUIRED', 'catalog_mismatch')
    catalog = owners['catalog'](deepcopy(snapshot['profile']), deepcopy(client.context))
    require(isinstance(catalog, dict) and catalog.get('context') == client.context
            and catalog.get('owner') == 'resolve_assignment_learning_item'
            and str(catalog.get('learning_item')) == client.context['learning_item']
            and catalog.get('family') in ('Course', 'Learning Path', 'Self-Paced Learning', 'Event'),
            'CURRENT_CATALOG_REFERENCE_REQUIRED', 'catalog_mismatch')
    observed_times = [catalog.get('observed_at')]
    fresh(observed_times[0], instant(now))
    observations, additions = [], []
    for reference in request.get('add', []):
        require(isinstance(reference, dict) and set(reference) <= {'type', 'reference', 'identifier_kind'}
                and reference.get('type') in OWNER and common.text(reference.get('reference')),
                'AUDIENCE_BUSINESS_REFERENCE_REQUIRED')
        owner = OWNER[reference['type']]
        require(callable(owners.get(owner)), 'AUDIENCE_OWNER_REQUIRED', 'catalog_mismatch')
        observed = owners[owner](deepcopy(reference), deepcopy(client.context), deepcopy(snapshot['profile']))
        require(isinstance(observed, dict) and observed.get('owner') == owner
                and observed.get('context') == client.context and observed.get('reference') == reference
                and observed.get('status') == 'resolved' and isinstance(observed.get('criterion'), dict)
                and observed['criterion'].get('assignmentProfileCriteriaType') == reference['type'],
                'CURRENT_AUDIENCE_REFERENCE_REQUIRED', 'catalog_mismatch')
        observed_times.append(observed.get('observed_at'))
        fresh(observed_times[-1], instant(now))
        additions.append(observed['criterion'])
        observations.append({k: v for k, v in observed.items() if k != 'observed_at'})
    # Later reads can age an earlier observation out of the allowed window.
    checked_at = instant(now)
    for observed_at in observed_times:
        fresh(observed_at, checked_at)
    return catalog['family'], additions, common.digest({
        'catalog': {k: v for k, v in catalog.items() if k != 'observed_at'},
        'audiences': observations}), observed_times


class Journal:
    """Exclusive durable reservation prevents automatic replay across sessions."""
    def __init__(self, project_root):
        project = Path(project_root)
        resolved = project.resolve()
        require(project == resolved and resolved.parent == (common.REPO_ROOT / 'project').resolve()
                and resolved.name != '_template' and resolved.is_dir(), 'ACTIVE_PROJECT_REQUIRED', 'artifact_persistence')
        self.directory = resolved / 'artifacts/pillars/hcm/learning-management/learning-assignment/learning-assignment-profiles/lifecycle-attempts'
        self.project = resolved

    def _path(self, key):
        require(isinstance(key, str) and len(key) == 64 and all(c in '0123456789abcdef' for c in key),
                'INVALID_ATTEMPT_KEY')
        require(self.directory.resolve().is_relative_to(self.project), 'UNSAFE_JOURNAL_PATH', 'artifact_persistence')
        self.directory.mkdir(parents=True, exist_ok=True)
        return self.directory / (key + '.json')

    def reserve(self, key, receipt):
        path = self._path(key)
        try:
            with path.open('x', encoding='utf-8') as stream:
                os.chmod(path, 0o600)
                json.dump(receipt, stream, sort_keys=True)
                stream.flush()
                os.fsync(stream.fileno())
            self._sync_directory()
        except FileExistsError:
            raise LifecycleError('ATTEMPT_EXISTS_RECONCILE_WITHOUT_REPLAY', 'approval_blocker') from None
        except OSError:
            raise LifecycleError('JOURNAL_RESERVATION_FAILED', 'artifact_persistence') from None

    def _sync_directory(self):
        descriptor = os.open(self.directory, os.O_RDONLY)
        try:
            os.fsync(descriptor)
        finally:
            os.close(descriptor)

    def update(self, key, receipt):
        path = self._path(key)
        temporary = path.with_suffix('.pending')
        try:
            require(path.is_file() and not path.is_symlink(), 'JOURNAL_REQUIRED', 'artifact_persistence')
            with temporary.open('x', encoding='utf-8') as stream:
                os.chmod(temporary, 0o600)
                json.dump(receipt, stream, sort_keys=True)
                stream.flush()
                os.fsync(stream.fileno())
            os.replace(temporary, path)
            self._sync_directory()
        except OSError:
            raise LifecycleError('JOURNAL_UPDATE_FAILED', 'artifact_persistence') from None


def batch_result(response, preview):
    """A successful outer HTTP status alone is never a successful batch."""
    parts = response.get('parts') if isinstance(response, dict) else None
    if not isinstance(parts, list):
        return 'indeterminate'
    wanted = {p['id']: p for p in preview['payload']['parts']}
    seen = set()
    for part in parts:
        if not isinstance(part, dict) or part.get('id') not in wanted or part['id'] in seen:
            return 'indeterminate'
        seen.add(part['id'])
        status = part.get('status')
        if type(status) is int and status >= 400:
            return 'rejected'
        if part.get('error') or part.get('errors') or part.get('o:errorDetails'):
            return 'rejected'
        if status is not None and (type(status) is not int or not 200 <= status < 300):
            return 'indeterminate'
        # Standard ADF responses echo operation/path/payload without an HTTP
        # status per part. Require the echoed identity when status is absent.
        if status is None:
            expected = wanted[part['id']]
            echoed_path = part.get('path')
            if not isinstance(echoed_path, str):
                return 'indeterminate'
            try:
                returned = urlsplit(echoed_path)
                if returned.scheme or returned.netloc:
                    validate_destination(echoed_path, preview['context']['origin'])
            except ValueError:
                return 'indeterminate'
            path = returned.path
            if returned.scheme and path.startswith(rules.BASE):
                path = path[len(rules.BASE):]
            if (path != expected['path'] or part.get('operation') != expected['operation']
                    or returned.query or returned.fragment):
                return 'indeterminate'
            if expected['operation'] == 'update' and not isinstance(part.get('payload'), dict):
                return 'indeterminate'
            if isinstance(part.get('payload'), dict) and any(k in part['payload']
                    for k in ('o:errorDetails', 'errors', 'error')):
                return 'rejected'
    return 'accepted' if seen == set(wanted) else 'indeterminate'


def record_outcomes(preview, baseline, current):
    """Conservative default verification using complete owner record collections.

    Never treat absence as Deleted, withdrawal as guaranteed by criterion removal,
    or completed history as an active cancellation candidate. Advanced updates
    require the host's selected learner-rule reader to attest overrides/latest
    renewals; root storage cannot establish these facts.
    """
    errors, pending = [], []
    before, after = {}, {}
    for source, target in ((baseline['records'], before), (current['records'], after)):
        for row in source:
            key = row.get('assignmentRecordId')
            if (not policy.positive_id(key) or str(key) in target or
                    str(row.get('assignmentProfileId')) != preview['profile_id'] or
                    str(row.get('learningItemId')) != preview['context']['learning_item']):
                errors.append({'code': 'INVALID_ASSIGNMENT_RECORD'})
                continue
            target[str(key)] = row
    for row in after.values():
        if row.get('assignmentProcessingStatus') == 'ORA_ERROR' or row.get('assignmentStatus') == 'ORA_ASSN_REC_ERRORED':
            error = {'code': 'ASSIGNMENT_PROCESSING_ERROR', 'record_id': str(row['assignmentRecordId'])}
            if common.text(row.get('reasonCodeMeaning'), 4000):
                error['reason_meaning'] = row['reasonCodeMeaning']
            errors.append(error)
        elif row.get('assignmentProcessingStatus') != 'ORA_CREATED':
            pending.append({'code': 'ASSIGNMENT_PROCESSING_PENDING', 'record_id': str(row['assignmentRecordId'])})
    expected = preview['payload']['parts'][0]['payload']
    if preview['operation'] == 'cancel':
        wanted = ('ORA_ASSN_REC_DELETED' if expected['excludeEnrollmentFromHistory'] == 'Y'
                  else expected['targetAssignmentStatus'])
        active = [r for r in before.values() if r.get('assignmentStatus') == 'ORA_ASSN_REC_ACTIVE']
        for row in active:
            key = str(row['assignmentRecordId'])
            if after.get(key, {}).get('assignmentStatus') != wanted:
                pending.append({'code': 'CANCEL_ASSIGNMENT_OUTCOME_UNVERIFIED', 'record_id': key})
        for key, row in before.items():
            if row.get('assignmentStatus') != 'ORA_ASSN_REC_ACTIVE' and (
                    after.get(key, {}).get('assignmentStatus') != row.get('assignmentStatus')):
                pending.append({'code': 'HISTORICAL_ASSIGNMENT_CHANGED', 'record_id': key})
        for key in after.keys() - before.keys():
            # A queued cancellation can race profile evaluation. New rows have
            # no approved baseline; never declare the full outcome verified
            # simply because every originally observed Active row transitioned.
            pending.append({'code': 'UNEXPECTED_CANCELLATION_ASSIGNMENT', 'record_id': key})
        # Completed/withdrawn/historical rows are retained as observations, not
        # forced into the selected cancellation state.
    elif any(f in expected for f in rules.configuration.FIELDS | {
                'assignmentDueDateType', 'assignmentDueDate', 'assignmentDueIn',
                'ongoingDueDateType', 'ongoingAssignmentDueDate', 'ongoingDueIn', 'withdrawOnProcessing'}):
        pending.append({'code': 'LEARNER_RULE_OR_POPULATION_READBACK_REQUIRED'})
    elif rules.CRITERIA in expected or len(preview['payload']['parts']) > 1:
        # Removing a criterion never authorizes deleting completed history.
        # Check this even when dynamic membership needs a separate provider.
        for key, row in before.items():
            if row.get('assignmentStatus') != 'ORA_ASSN_REC_ACTIVE' and (
                    after.get(key, {}).get('assignmentStatus') != row.get('assignmentStatus')):
                errors.append({'code': 'HISTORICAL_ASSIGNMENT_CHANGED', 'record_id': key})
        if current['profile'].get('enableRenewals') == 'Y':
            pending.append({'code': 'LATEST_RENEWAL_OUTCOME_READBACK_REQUIRED'})
        # Direct-person criteria provide an independently resolved exact union.
        # Dynamic criteria require their secured owner population reader.
        def persons(rows):
            if any(row.get('assignmentProfileCriteriaType') != 'ORA_DEST_INDIVIDUAL' or
                   not policy.positive_id(row.get('assignmentProfileCriteriaTypeId')) for row in rows):
                return None
            return {str(row['assignmentProfileCriteriaTypeId']) for row in rows}
        previous_people, current_people = persons(baseline['criteria']), persons(current['criteria'])
        if previous_people is None or current_people is None:
            pending.append({'code': 'SECURED_POPULATION_READBACK_REQUIRED'})
        else:
            active_people = {str(r.get('assignedToId')) for r in after.values()
                             if r.get('assignmentStatus') == 'ORA_ASSN_REC_ACTIVE'}
            if not current_people <= active_people:
                pending.append({'code': 'AUDIENCE_ADDITION_OR_REACTIVATION_UNVERIFIED'})
            removed = previous_people - current_people
            withdraw = current['profile'].get('withdrawOnProcessing')
            if withdraw not in ('Y', 'N'):
                pending.append({'code': 'WITHDRAWAL_POLICY_UNVERIFIED'})
            else:
                wanted = 'ORA_ASSN_REC_WITHDRAWN' if withdraw == 'Y' else 'ORA_ASSN_REC_ACTIVE'
                for key, row in before.items():
                    if str(row.get('assignedToId')) in removed and row.get('assignmentStatus') == 'ORA_ASSN_REC_ACTIVE':
                        if after.get(key, {}).get('assignmentStatus') != wanted:
                            pending.append({'code': 'REMOVED_PERSON_OUTCOME_UNVERIFIED', 'record_id': key})
            retained_active = {str(r.get('assignedToId')) for r in before.values()
                               if r.get('assignmentStatus') == 'ORA_ASSN_REC_ACTIVE'}
            if active_people - current_people - (retained_active if withdraw == 'N' else set()):
                pending.append({'code': 'UNEXPECTED_ACTIVE_ASSIGNMENT'})
    else:
        # Metadata-only edits must preserve observed record identities/statuses.
        if set(before) != set(after) or any(before[k].get('assignmentStatus') != after[k].get('assignmentStatus')
                                           for k in set(before) & set(after)):
            pending.append({'code': 'ASSIGNMENT_CHANGE_REQUIRES_REVIEW'})
    return {'complete': True, 'errors': errors, 'pending': pending,
            'verified': not errors and not pending, 'future_renewals_verified': False}


def processed_after(current, previous, dispatched_at):
    try:
        parsed = datetime.fromisoformat(current.replace('Z', '+00:00'))
        submitted = datetime.fromisoformat(dispatched_at)
        earlier = datetime.fromisoformat(previous.replace('Z', '+00:00')) if previous else None
        return (parsed.utcoffset() is not None and parsed >= submitted.replace(microsecond=0)
                and (earlier is None or parsed > earlier))
    except (AttributeError, TypeError, ValueError):
        return False


class LifecycleSession:
    """One exact preview, one immediate approval and at most one write attempt."""
    def __init__(self, client, request, *, identity, owners, journal, time_zone, now=None,
                 outcome_reader=None):
        rules.validate_request(request)  # Before any external reads.
        self.client, self.owners, self.journal = client, owners, journal
        self.request, self.identity = deepcopy(request), deepcopy(identity)
        self.time_zone = time_zone
        at = instant(now)
        try:
            today = at.astimezone(ZoneInfo(time_zone)).date()
        except (ValueError, TypeError, KeyError):
            raise LifecycleError('PRODUCT_TIME_ZONE_REQUIRED') from None
        require(client.effective_date == today.isoformat(), 'PROFILE_EFFECTIVE_DATE_MISMATCH')
        self.access = client.access(identity)
        self.baseline = client.snapshot(request['profile_number'])
        require(self.baseline.get('effective_date') == client.effective_date,
                'PROFILE_EFFECTIVE_DATE_MISMATCH')
        family, additions, self.references_sha256, reference_times = resolve_references(
            request, self.baseline, client, owners, now)
        self._preview = rules.plan(request, self.baseline, additions, context=client.context,
                                  family=family, now=at, time_zone=time_zone, today=today)
        self.metadata = client.metadata(self._preview, today)
        prepared_at = instant(now)
        fresh(at.isoformat(), prepared_at)
        for observed_at in reference_times:
            fresh(observed_at, prepared_at)
        # Loader capture and registration checks can outlive preparation. Keep
        # each original observation time for the final pre-dispatch age check.
        self.observation_times = (at.isoformat(), *reference_times)
        require(prepared_at.astimezone(ZoneInfo(time_zone)).date() == today,
                'PRODUCT_DATE_CHANGED', 'approval_blocker')
        self._preview['metadata'] = deepcopy(self.metadata)
        self._preview['access'] = deepcopy(self.access)
        self._preview['references_sha256'] = self.references_sha256
        self._digest = common.digest(self._preview)
        self.outcome_reader = outcome_reader
        self.state, self._approval = 'prepared', None
        self.attempt_key = common.digest({'context': client.context,
            'baseline': self._preview['baseline_sha256'], 'payload': self._preview['payload']})
        self.receipt = {'schema_version': 1, 'operation': request['operation'],
            'task_code': 'CUSTOM_LEARNING_ASSIGNMENT_PROFILES',
            'environment': client.context['environment'], 'origin': client.context['origin'],
            'profile_id': self._preview['profile_id'], 'preview_sha256': self._digest,
            'payload_sha256': common.digest(self._preview['payload']),
            'baseline_sha256': self._preview['baseline_sha256'], 'attempt_key': self.attempt_key,
            'status': 'prepared', 'request_id': None}

    def preview(self):
        return {'preview': deepcopy(self._preview), 'sha256': self._digest}

    @classmethod
    def resume(cls, client, *, preview, baseline, receipt, journal, identity, outcome_reader=None):
        """Restore read-only checks from exact original private evidence.

        No approval survives a restart. If original evidence is unavailable,
        inspect the saved profile and journal manually; never manufacture a
        baseline or claim the old request's business effects were verified.
        """
        require(client.effective_date == preview.get('product_date')
                and baseline.get('effective_date') == client.effective_date,
                'PROFILE_EFFECTIVE_DATE_MISMATCH')
        client.access(identity)
        require(receipt.get('status') in ('dispatching', 'accepted', 'indeterminate', 'rejected',
                    'checking_result', 'verified', 'partial')
                and preview.get('context') == client.context
                and common.digest(preview) == receipt.get('preview_sha256')
                and rules.fingerprint(baseline) == receipt.get('baseline_sha256')
                and common.digest(preview.get('payload')) == receipt.get('payload_sha256'),
                'ORIGINAL_ATTEMPT_EVIDENCE_REQUIRED', 'artifact_persistence')
        session = cls.__new__(cls)
        session.client, session.journal, session.outcome_reader = client, journal, outcome_reader
        session._preview, session.baseline, session.receipt = deepcopy(preview), deepcopy(baseline), deepcopy(receipt)
        session._digest = receipt['preview_sha256']
        session.request = {'operation': preview['operation'], 'profile_number': preview['profile_number']}
        session.attempt_key, session._approval = receipt['attempt_key'], None
        session.state = 'indeterminate' if receipt['status'] == 'dispatching' else receipt['status']
        return session

    def approve(self, displayed_sha256, *, now=None):
        """Host calls only after explicit approval of this displayed preview."""
        at = instant(now)
        require(self.state == 'prepared' and displayed_sha256 == self._digest
                and common.digest(self._preview) == self._digest,
                'EXACT_PREVIEW_APPROVAL_REQUIRED', 'approval_blocker')
        fresh(self._preview['created_at'], at)
        self._approval, self.state = at, 'approved'

    def submit(self, *, now=None):
        at = instant(now)
        require(self.state == 'approved' and self._approval is not None
                and common.digest(self._preview) == self._digest,
                'LIVE_APPROVAL_REQUIRED', 'approval_blocker')
        fresh(self._approval.isoformat(), at)
        fresh(self._preview['created_at'], at)
        require(self.client.context == self._preview['context'], 'TARGET_CHANGED', 'auth/authz')
        require(self.client.effective_date == self._preview['product_date'],
                'PROFILE_EFFECTIVE_DATE_MISMATCH', 'approval_blocker')
        require(at.astimezone(ZoneInfo(self.time_zone)).date().isoformat() == self._preview['product_date'],
                'PRODUCT_DATE_CHANGED', 'approval_blocker')
        # A failure consumes this approval; rebuild and show the changed preview.
        approved_at = self._approval
        self.state, self._approval = 'checking', None
        require(self.client.access(self.identity) == self.access, 'ACCESS_CHANGED', 'auth/authz')
        current = self.client.snapshot(self.request['profile_number'])
        require(rules.fingerprint(current) == self._preview['baseline_sha256'],
                'BASELINE_CHANGED_REPREVIEW', 'approval_blocker')
        _, _, refs, reference_times = resolve_references(self.request, current, self.client, self.owners, now)
        require(refs == self.references_sha256, 'REFERENCE_CHANGED_REPREVIEW', 'approval_blocker')
        require(self.client.metadata(self._preview, at.astimezone(ZoneInfo(self.time_zone)).date()) == self.metadata,
                'METADATA_CHANGED_REPREVIEW', 'catalog_mismatch')
        # Revalidation takes real time. Approval, preview and product date must
        # still qualify after those reads, before reserving or sending a write.
        dispatched_at = instant(now)
        fresh(approved_at.isoformat(), dispatched_at)
        fresh(self._preview['created_at'], dispatched_at)
        for observed_at in reference_times:
            fresh(observed_at, dispatched_at)
        require(dispatched_at.astimezone(ZoneInfo(self.time_zone)).date().isoformat()
                == self._preview['product_date'], 'PRODUCT_DATE_CHANGED', 'approval_blocker')
        self.receipt.update(status='dispatching', dispatched_at=dispatched_at.isoformat())
        self.journal.reserve(self.attempt_key, deepcopy(self.receipt))
        self.state = 'dispatching'
        try:
            response = self.client.batch(deepcopy(self._preview['payload']))
            self.state = batch_result(response, self._preview)
        except Exception as error:
            self.state = 'indeterminate'
            self.receipt['failure_class'] = getattr(error, 'failure_class', 'transport/environment')
            self.receipt['error_code'] = getattr(error, 'code', 'WRITE_RESULT_UNKNOWN')
        self.receipt['status'] = self.state
        self.journal.update(self.attempt_key, deepcopy(self.receipt))
        return deepcopy(self.receipt)

    def check(self, *, now=None):
        """Read-only reconciliation is allowed even after an uncertain dispatch."""
        require(self.state in ('accepted', 'indeterminate', 'rejected', 'checking_result', 'verified', 'partial'),
                'NO_DISPATCH_TO_RECONCILE')
        at = instant(now)
        require(self.client.effective_date == self._preview['product_date'],
                'PROFILE_EFFECTIVE_DATE_MISMATCH')
        current = self.client.snapshot(self.request['profile_number'])
        errors = rules.check_saved(self._preview, current)
        status = current['profile'].get('assignmentProfileStatus')
        target = rules.INACTIVE if self.request['operation'] == 'cancel' else rules.ACTIVE
        previous_date = self.baseline['profile'].get('lastProcessedDate')
        current_date = current['profile'].get('lastProcessedDate')
        # Active can be the pre-edit state: require a new processing observation.
        processed = status == target and (target == rules.INACTIVE or processed_after(
            current_date, previous_date, self.receipt['dispatched_at']))
        outcomes = record_outcomes(self._preview, self.baseline, current)
        if self.outcome_reader and processed and not errors and not outcomes['errors']:
            observed = self.outcome_reader(deepcopy(self._preview), deepcopy(self.baseline), deepcopy(current))
            # This reader is a selected trusted owner, not a user input envelope.
            require(isinstance(observed, dict) and observed.get('complete') is True
                    and observed.get('preview_sha256') == self._digest
                    and observed.get('snapshot_sha256') == rules.fingerprint(current)
                    and isinstance(observed.get('errors'), list) and isinstance(observed.get('pending'), list),
                    'INDEPENDENT_OUTCOME_READBACK_REQUIRED', 'fusion_api')
            outcomes = dict(observed, verified=not observed['errors'] and not observed['pending'])
        errors.extend(outcomes['errors'])
        verified = processed and not errors and outcomes['verified']
        self.state = 'verified' if verified else 'partial' if processed else 'checking_result'
        request_id = current['profile'].get('processId')
        if policy.positive_id(request_id):
            self.receipt['request_id'] = str(request_id)
        self.receipt.update(status=self.state, checked_at=at.isoformat(), last_profile_status=status,
                            last_processed_date=current_date, error_codes=sorted({e['code'] for e in errors}))
        self.journal.update(self.attempt_key, deepcopy(self.receipt))
        return {'status': self.state, 'result_code': 0 if verified else 1,
                'configuration_verified': not rules.check_saved(self._preview, current),
                'processing_observed': processed, 'learner_outcomes_verified': outcomes['verified'],
                'future_renewals_verified': False, 'search_visibility': 'not_checked',
                'errors': errors, 'pending': outcomes['pending'], 'receipt': deepcopy(self.receipt),
                'next_action': 'none' if verified else 'Continue read-only reconciliation; do not replay the change.'}

    def monitor(self, *, timeout=1800, interval=30, wait=time.sleep, stopped=lambda: False,
                progress=lambda result: None, monotonic=time.monotonic):
        require(type(timeout) is int and 1 <= timeout <= 1800 and type(interval) is int and 1 <= interval <= 30,
                'BOUNDED_MONITOR_REQUIRED')
        started, result = monotonic(), None
        while True:
            if stopped():
                return {'status': 'stopped', 'result_code': 1, 'receipt': deepcopy(self.receipt),
                        'next_action': 'Resume read-only checks; the Fusion operation was not cancelled.'}
            result = self.check()
            progress(result)
            if result['status'] in ('verified', 'partial'):
                return result
            elapsed = monotonic() - started
            if elapsed >= timeout:
                return dict(result, status='timeout', failure_class='process_timeout', elapsed_seconds=elapsed,
                    next_action='Resume checks for the recorded profile/request ID; do not resubmit.')
            wait(min(interval, timeout - elapsed))
