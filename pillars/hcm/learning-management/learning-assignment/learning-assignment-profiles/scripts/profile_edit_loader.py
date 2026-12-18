"""Learning Profile edits and cancellation through single-approval Core loader.

The host supplies workflow-selected readers and Core arguments. Preparation is
read-only. Core captures a private XLSX and owns rules, preview, approval, DAT/ZIP,
upload and initiation. No REST writer, transport fallback or replay lives here.
"""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[3] / 'learning-management-common/scripts'))
import learning_security

from copy import deepcopy
from pathlib import Path
import sys
from zoneinfo import ZoneInfo

import lifecycle as lifecycle
import lifecycle_rules as rules
import profile_edit_registration as registration
import profile_loader_keys as loader_keys
from lifecycle_rules import require, common

CORE = common.REPO_ROOT / 'core/data-loader/scripts'
if str(CORE) not in sys.path:
    sys.path.insert(0, str(CORE))
sys.path.insert(0, str(common.REPO_ROOT / 'pillars/hcm/learning-management/learning-management-common/scripts'))
import learning_core
core_session = learning_core.session_module()
import learning_workbook_storage as storage
import learning_workbook as workbook

ROOT = 'learningAssignmentProfiles'
CHILD = rules.CRITERIA
TASK = 'CUSTOM_LEARNING_ASSIGNMENT_PROFILES'
SKILL = 'pillars/hcm/learning-management/learning-assignment/learning-assignment-profiles'
RESOURCES = ('ora_input_validation.md', 'ora_dependency_readiness.md',
             'ora_reference_lookups.md', 'ora_defaulting_rules.md',
             'ora_design_enforcement.md', 'ora_error_handling.md')


def route(operation):
    """Select the loader route before preparing or approving any capture."""
    require(operation in ('create', 'update', 'cancel'), 'UNSUPPORTED_OPERATION')
    return {'create': 'core-data-loader-create', 'update': 'core-data-loader-profile-edit',
            'cancel': 'core-data-loader-profile-cancel'}[operation]


def capture_requests(request, current_profile, *, family=None, now=None, time_zone=None):
    """Plan ordered captures; this neither prepares nor approves a load.

    Actual root changes and audience actions use separate normal Core sessions.
    The host must verify the first save before preparing the next capture from
    fresh state. Retain a successful first edit if the second cannot complete.
    Structured renewal comparisons require the catalog family and the same
    aware time/product zone used by lifecycle validation.
    """
    rules.validate_request(request)
    require(request.get('operation') in ('update', 'cancel'), 'EDIT_ONLY_LOADER_ROUTE')
    require(isinstance(current_profile, dict)
            and current_profile.get('assignmentProfileNumber') == request['profile_number'],
            'PROFILE_IDENTITY_MISMATCH', 'catalog_mismatch')
    if request['operation'] == 'cancel' or not (request.get('add') or request.get('remove')):
        return (deepcopy(request),)
    if request.get('renewal') is not None:
        require(family in ('Course', 'Learning Path', 'Self-Paced Learning')
                and now is not None and common.text(time_zone),
                'RENEWAL_PLANNING_CONTEXT_REQUIRED')
        now = lifecycle.instant(now)
    changes = rules.requested_profile_changes(request, current_profile,
        family=family, now=now, time_zone=time_zone)
    if not changes:
        return (deepcopy(request),)
    root = deepcopy(request)
    audience = {'operation': 'update', 'profile_number': request['profile_number']}
    for name in ('add', 'remove'):
        if name in root:
            audience[name] = root.pop(name)
    return root, audience


def encoded(value):
    # Backend ADF loader semantics: omission preserves; #NULL clears. Never
    # convert workbook blanks into clears or accept a user-provided sentinel.
    if value is None:
        return '#NULL'
    require(type(value) in (str, int) and bool(str(value).strip())
            and str(value).strip().upper() not in ('#NULL', '#RETAIN', '#N/A')
            and not any(c in str(value) for c in '|\r\n\x00'), 'UNSAFE_LOADER_VALUE')
    return str(value)


def components_for(preview):
    return ((ROOT, CHILD) if preview['payload']['parts'][0]['payload'].get(CHILD)
            or preview['audience_changes']['remove'] else (ROOT,))


def rows_for(preview, *, current_title=None, schema=None, registration_evidence=None):
    require(preview.get('operation') in ('update', 'cancel'), 'EDIT_ONLY_LOADER_ROUTE')
    changes = deepcopy(preview['payload']['parts'][0]['payload'])
    if preview['operation'] == 'cancel':
        # A cancellation is one root PATCH, never an audience DELETE or an
        # ordinary edit hidden inside a lifecycle load.
        rules.validate_request({'operation': 'cancel', 'profile_number': preview['profile_number'],
                                'changes': changes})
        require(len(preview['payload']['parts']) == 1
                and not any(preview['audience_changes'].values())
                and changes.get('assignmentProfileStatus') == rules.INACTIVE
                and changes.get('excludeEnrollmentFromHistory') in ('Y', 'N'),
                'INVALID_CANCELLATION')
    additions = changes.pop(CHILD, [])
    if not changes:
        # A loader may submit children as separate batch parts. Keep its root
        # PATCH nonempty and invoke the profile processor even for add-only
        # requests, using the exact freshly verified title (no title change).
        require(common.text(current_title, 250), 'TITLE_REQUIRED')
        changes['assignmentProfileTitle'] = current_title
    key = registration.item_key(preview)
    try:
        field = loader_keys.root_key(schema) if schema is not None else 'assignmentProfileId'
        if schema is not None and (additions or preview['audience_changes']['remove']):
            loader_keys.parent_key(schema)
    except (ValueError, KeyError, AttributeError):
        raise rules.LifecycleError('PROFILE_LOADER_KEY_MAPPING_REQUIRED', 'catalog_mismatch') from None
    value = preview['profile_number'] if field == 'assignmentProfileNumber' else preview['profile_id']
    parent = {field: value, 'AssignmentProfileImportKey': key}
    # Never turn the existing root into a create/upsert.
    root = dict(parent, RestAction='PATCH', effectiveOf='RangeMode=UPDATE',
                **{k: encoded(v) for k, v in changes.items()})
    result = {ROOT: [root]}
    children = [dict(parent, RestAction='POST', **{k: encoded(v) for k, v in row.items()})
                for row in additions]
    for row in preview['audience_changes']['remove']:
        child = dict(parent, RestAction='DELETE',
            assignmentProfileCriteriaId=encoded(row['assignmentProfileCriteriaId']))
        if registration.removal_is_effective_dated(registration_evidence):
            child['effectiveOf'] = 'RangeMode=DELETE_CHANGES'
        children.append(child)
    if children:
        result[CHILD] = children
    return result


def qualify(schema, rows):
    """Verify current Core-owned registration, exact keys and selected columns.

    Do not accept a caller's qualified flag or a sample as schema evidence.
    Core must independently capture the same schema when it captures the XLSX.
    """
    require(schema.discriminator == ROOT and schema.object_type == 'ADF_REST'
            and schema.schema_source == 'UCM_TEMPLATE', 'PROFILE_LOADER_SCHEMA_REQUIRED', 'catalog_mismatch')
    for component, values in rows.items():
        spec = schema.components.get(component, {})
        section = schema.sections_by_discriminator.get(component)
        require(section is not None and spec.get('BusObjFileDiscriminator') == component
                and spec.get('ParentBusObjFileDiscriminator') in ((None, '') if component == ROOT else (ROOT,))
                and spec.get('SupportedActionsCode') in ('MERGE', 'MERGE_DELETE'),
                'PROFILE_LOADER_COMPONENT_REQUIRED', 'catalog_mismatch')
        names = list(section.attribute_names)
        attrs = schema.attributes.get(component, ())
        used = set().union(*(set(row) for row in values))
        require(len(names) == len(set(names)) and used <= set(names)
                and all(sum(a.get('AttributeName') == k for a in attrs) == 1
                        for k in used - {'RestAction'}),
                'PROFILE_LOADER_COLUMN_MAPPING_REQUIRED', 'catalog_mismatch', used - set(names))
        try:
            field = loader_keys.root_key(schema) if component == ROOT else loader_keys.parent_key(schema)['AttributeName']
        except (ValueError, KeyError, AttributeError):
            raise rules.LifecycleError('PROFILE_LOADER_KEY_MAPPING_REQUIRED', 'catalog_mismatch') from None
        keys = {field: ('LOCAL', 'ORA_SURROGATE_KEY') if component == ROOT
                else ('PARENT', 'ORA_PARENT_SURROGATE_KEY')}
        if any(row['RestAction'] == 'DELETE' for row in values):
            require(spec.get('SupportedActionsCode') == 'MERGE_DELETE',
                    'PROFILE_LOADER_DELETE_UNAVAILABLE', 'catalog_mismatch')
            keys['assignmentProfileCriteriaId'] = ('LOCAL', 'ORA_SURROGATE_KEY')
        for name, (reference, typ) in keys.items():
            matches = [a for a in attrs if a.get('AttributeName') == name]
            require(len(matches) == 1 and matches[0].get('AttributeMapKeyReferenceType') == reference
                    and matches[0].get('AttributeType') == typ,
                    'PROFILE_LOADER_KEY_MAPPING_REQUIRED', 'catalog_mismatch')
            if name == field:
                require(matches[0].get('UserKeyAttrNames') == 'AssignmentProfileImportKey',
                        'PROFILE_LOADER_PARENT_LINK_REQUIRED', 'catalog_mismatch')
        for row in values:
            require(row['RestAction'] in (('PATCH',) if component == ROOT else ('POST', 'DELETE')),
                    'EDIT_ONLY_LOADER_ROUTE')
            require(component == ROOT or row['RestAction'] != 'POST'
                    or 'assignmentProfileCriteriaId' not in row, 'GENERATED_CRITERION_ID_FORBIDDEN')
            if (component == CHILD and row['RestAction'] == 'POST'
                    and row.get('assignmentProfileCriteriaType') in rules.NUMBER_TYPES):
                require(rules.policy.positive_id(row.get('assignmentProfileCriteriaTypeId')),
                        'RESOLVED_CRITERION_ID_REQUIRED', 'catalog_mismatch',
                        ['assignmentProfileCriteriaTypeId'])
                require(common.text(row.get('assignmentProfileCriteriaTypeNumber'), 255),
                        'CRITERION_NUMBER_REQUIRED', 'catalog_mismatch')


def layout(rows):
    result = {}
    for component, values in rows.items():
        headers = tuple(dict.fromkeys(k for row in values for k in row))
        result[component] = (headers, [tuple(row.get(k, '') for k in headers) for row in values])
    return result


def stage(schema, rows):
    qualify(schema, rows)
    directory = storage.create_directory(prefix='fscr-profile-edit-')
    path = directory / (ROOT + '.xlsx')
    try:
        # The current profile template also contains unselected components
        # (materials, files, records, etc.). Keep their sheets empty; Core's
        # writer needs a layout for every registered section.
        sections = {s.discriminator: (tuple(s.attribute_names), None) for s in schema.sections}
        sections.update(layout(rows))
        workbook.write_sample_workbook(schema, sections, path)
        storage.secure_file(path)
        return path
    except BaseException:
        storage.remove_directory(directory)
        raise


def discard(path):
    path = Path(path)
    require(path.name == ROOT + '.xlsx' and path.parent.name.startswith('fscr-profile-edit-')
            and not path.is_symlink() and not path.parent.is_symlink(), 'UNSAFE_EDIT_STAGING_PATH')
    storage.validate_directory(path.parent)
    storage.validate_file(path)
    require(list(path.parent.iterdir()) == [path], 'UNEXPECTED_EDIT_STAGING_CONTENT')
    path.unlink()
    path.parent.rmdir()


def captured_rows(event):
    require(event.get('state') == 'awaiting_task_rules' and not event.get('nativeSources')
            and len(event.get('records', [])) == 1, 'ONE_CAPTURED_EDIT_SOURCE_REQUIRED')
    record = event['records'][0]
    require(not record.get('setCommands'), 'EDIT_SET_COMMANDS_FORBIDDEN')
    result = {}
    for section in record.get('sections', []):
        name, headers = section['discriminator'], list(section['headers'])
        require(name not in result and len(headers) == len(set(headers))
                and not section.get('directives'), 'AMBIGUOUS_EDIT_CAPTURE')
        values = []
        for row in section['rows']:
            require(len(row) == len(headers), 'INVALID_EDIT_ROW')
            values.append({k: str(v) for k, v in zip(headers, row) if v not in (None, '')})
        if values:
            result[name] = values
    return result


def evaluate(core, semantic, rows, schema, registration_evidence=None):
    """Evaluate the actual Core capture, never reread the staged workbook."""
    event = core.event()
    require(not core.allow_override and core.config['host'].rstrip('/') == semantic.client.context['origin']
            and core.config.get('environment') == semantic.client.context['environment'],
            'EDIT_TARGET_OR_READINESS_MISMATCH', 'catalog_mismatch')
    require(len(core.schemas) == 1 and registration.schema_contract(core.schemas[0]) == registration.schema_contract(schema),
            'EDIT_SCHEMA_CHANGED_RECAPTURE', 'catalog_mismatch')
    qualify(core.schemas[0], rows)
    require(captured_rows(event) == rows, 'EDIT_CAPTURE_DIFFERS_FROM_INTENT')
    plan = event['taskValidation']
    resolve_task_rules = learning_core.task_rules().resolve_task_rules
    current = resolve_task_rules(repository_root=common.REPO_ROOT,
        skill_path=SKILL, task_name='Learning Assignment Profiles', task_code=TASK)
    require(all(plan.get(k) == current.get(k) for k in
                ('taskCode', 'taskName', 'skillPath', 'ruleResources'))
            and plan.get('taskValidationStatus') == 'ready',
            'CURRENT_UNWAIVED_PROFILE_RULE_PLAN_REQUIRED', 'catalog_mismatch')
    require(tuple(r['file'] for r in current['ruleResources']) == RESOURCES,
            'EDIT_RULE_COVERAGE_CHANGED', 'catalog_mismatch')
    return [{'source': name, 'status': 'passed', 'changes': [], 'issues': [
        {'severity': 'info', 'message': ('Profile cancellation' if semantic.request['operation'] == 'cancel'
            else 'Profile edit') + ': current lifecycle rules and exact Core capture passed.'},
        {'severity': 'warning', 'message': 'Queued Data Loader changes have no If-Match guarantee; verify saved configuration and learner outcomes.'}]
        + [{'severity': 'warning', 'message': message}
           for message in registration.warnings(registration_evidence or {})]
    } for name in RESOURCES]


class EditSession:
    """One host-held edit/cancel Core session; REST approval is not reusable.

    open() uses Core's normal factory and enforces project/Run Book binding.
    Constructing directly is for offline tests or a host already holding that
    exact Core capture. No serializable approval or private evidence is returned.
    """
    def __init__(self, semantic, schema, core, *, journal, now=None, registration_reader=None,
                 verification_scope='full'):
        require(verification_scope in ('full', 'configuration'), 'EDIT_VERIFICATION_SCOPE_REQUIRED')
        self.verification_scope = verification_scope
        require(isinstance(semantic, lifecycle.LifecycleSession)
                and semantic.request['operation'] in ('update', 'cancel')
                and semantic.state == 'prepared' and semantic._approval is None, 'EDIT_ONLY_LOADER_ROUTE')
        require(semantic.request['operation'] != 'cancel' or verification_scope == 'full',
                'CANCELLATION_FULL_VERIFICATION_REQUIRED')
        self._semantic, self._schema, self._core = semantic, deepcopy(schema), core
        self._registration_reader = registration_reader or registration.read_current
        self._registration_started_at = lifecycle.instant(now).isoformat()
        self._registration = deepcopy(self._registration_reader(core.config, self._schema,
            components_for(semantic._preview)))
        self._rows = rows_for(semantic.preview()['preview'],
            current_title=semantic.baseline['profile'].get('assignmentProfileTitle'),
            schema=schema, registration_evidence=self._registration)
        registration.qualify(self._registration, schema, self._rows, semantic._preview)
        self._journal = journal
        self._digest = common.digest(self._rows)
        self._key = common.digest({'route': route(semantic.request['operation']), 'target': semantic.client.context,
                                   'baseline': semantic._preview['baseline_sha256'], 'rows': self._digest})
        self._receipt = None
        self.state, self._preview_id = 'captured', None
        self._results = evaluate(core, semantic, self._rows, schema, self._registration)
        self._observed_semantic = semantic
        self._presented_at = None
        self._check_intent(now)

    def _read_registration(self, semantic):
        evidence = self._registration_reader(self._core.config, self._schema, tuple(self._rows))
        registration.qualify(evidence, self._schema, self._rows, semantic._preview)
        return deepcopy(evidence)

    def __getstate__(self):
        raise TypeError('A profile edit session and approval must stay in memory')

    def _check_intent(self, now=None):
        at = lifecycle.instant(now)
        require(self._semantic.client.context == self._semantic._preview['context'],
                'TARGET_CHANGED', 'auth/authz')
        require(at.astimezone(ZoneInfo(self._semantic.time_zone)).date().isoformat()
                == self._semantic._preview['product_date'], 'PRODUCT_DATE_CHANGED', 'approval_blocker')
        require(common.digest(self._rows) == self._digest, 'EDIT_INTENT_CHANGED', 'approval_blocker')
        require(common.digest(self._semantic._preview) == self._semantic._digest,
                'EDIT_INTENT_CHANGED', 'approval_blocker')

    def _fresh_observations(self, now=None):
        at = lifecycle.instant(now)
        for observed_at in (*self._observed_semantic.observation_times,
                            self._registration_started_at):
            lifecycle.fresh(observed_at, at)

    def _revalidate(self, now=None):
        """Refresh every fact; compare to the original capture, never rebase it."""
        original = self._semantic
        refreshed = lifecycle.LifecycleSession(original.client, original.request,
            identity=original.identity, owners=original.owners, journal=None,
            time_zone=original.time_zone, now=now)
        require(refreshed._preview['baseline_sha256'] == original._preview['baseline_sha256']
                and refreshed.references_sha256 == original.references_sha256
                and refreshed.metadata == original.metadata and refreshed.access == original.access
                and rows_for(refreshed._preview,
                    current_title=refreshed.baseline['profile'].get('assignmentProfileTitle'),
                    schema=self._schema, registration_evidence=self._registration) == self._rows,
                'EDIT_CHANGED_REPREVIEW_REQUIRED', 'approval_blocker')
        registration_started_at = lifecycle.instant(now).isoformat()
        require(self._read_registration(refreshed) == self._registration,
                'EDIT_REGISTRATION_CHANGED_REPREVIEW_REQUIRED', 'approval_blocker')
        self._observed_semantic = refreshed
        self._registration_started_at = registration_started_at
        self._check_intent(now)
        self._fresh_observations(now)

    def preview(self, *, now=None):
        require(self.state == 'captured', 'EDIT_PREVIEW_ALREADY_CREATED')
        try:
            self._check_intent(now)
            try:
                self._fresh_observations(now)
            except rules.LifecycleError as error:
                if error.code != 'STALE_LIFECYCLE_SESSION':
                    raise
                # A slow capture may age the first read. Refresh once before
                # showing anything, without changing the captured intent.
                self._revalidate(now)
            self._core.handle({'command': 'rules', 'ruleResults': self._results})
            answer = self._core.handle({'command': 'preview'})
            require(answer.get('state') == 'awaiting_approval' and answer.get('previewId'),
                    'CORE_EDIT_PREVIEW_REQUIRED', 'approval_blocker')
            self._check_intent(now)
            self._fresh_observations(now)
            self._presented_at = lifecycle.instant(now).isoformat()
        except BaseException:
            self.state = 'blocked'
            self._core.handle({'command': 'cancel'})
            raise
        self._preview_id, self.state = answer['previewId'], 'awaiting_approval'
        return answer  # Render Core markdown verbatim, including its approval question.

    def summary(self):
        p = self._semantic._preview
        result = {'route': 'Data Loader', 'operation': p['operation'], 'profile_number': p['profile_number'],
                'verification_scope': self.verification_scope,
                'environment': p['context']['environment'], 'field_changes': deepcopy(p['field_changes']),
                'audience_changes': deepcopy(p['audience_changes']), 'warnings': deepcopy(p['warnings'])
                + registration.warnings(self._registration) + [
                    'A queued load cannot enforce REST If-Match versions. Concurrent changes remain possible.']}
        if p['operation'] == 'cancel':
            result['observed_assignment_record_count'] = len(self._semantic.baseline['records'])
            result['affected_active_assignment_count'] = sum(
                row.get('assignmentStatus') == 'ORA_ASSN_REC_ACTIVE'
                for row in self._semantic.baseline['records'])
        return result

    def approve(self, preview_id, *, user_authorized=False, now=None):
        require(self.state == 'awaiting_approval' and user_authorized is True
                and preview_id == self._preview_id, 'CURRENT_CORE_EDIT_APPROVAL_REQUIRED', 'approval_blocker')
        # Any failed pre-submit read consumes this adapter's approval opportunity.
        self.state = 'revalidating'
        try:
            approved_at = lifecycle.instant(now)
            lifecycle.fresh(self._presented_at, approved_at)
            self._check_intent(now)
            original = self._semantic
            self._revalidate(now)
            at = lifecycle.instant(now)
            # User response and pre-dispatch observations have independent
            # five-minute windows. Preparation never consumes response time.
            lifecycle.fresh(approved_at.isoformat(), at)
            self._receipt = {'schema_version': 1, 'route': route(original.request['operation']),
                'operation': original.request['operation'],
                'verification_scope': self.verification_scope,
                'task_code': TASK, 'environment': original.client.context['environment'],
                'origin': original.client.context['origin'], 'profile_id': original._preview['profile_id'],
                'baseline_sha256': original._preview['baseline_sha256'], 'rows_sha256': self._digest,
                'attempt_key': self._key, 'status': 'dispatching', 'dispatched_at': at.isoformat()}
            self._journal.reserve(self._key, deepcopy(self._receipt))
        except BaseException:
            self.state = 'blocked'
            self._core.handle({'command': 'cancel'})
            raise
        self.state = 'dispatching'
        try:
            answer = self._core.handle({'command': 'approve', 'previewId': preview_id})
        except Exception:
            self.state = 'indeterminate'
            self._save_receipt()
            raise
        self.state = 'accepted' if answer.get('state') == 'success' else 'indeterminate'
        self._save_receipt()
        return answer  # Core receipt, not proof of import or business completion.

    def _save_receipt(self):
        self._receipt.update(status=self.state,
            load_request_ids=[str(r['RequestId']) for r in self._core.confirmed
                              if rules.policy.positive_id(r.get('RequestId'))],
            uploaded_content_ids=[r['contentId'] for r in self._core.uploaded
                                  if common.text(r.get('contentId'), 256)])
        self._journal.update(self._key, deepcopy(self._receipt))

    def receipt(self):
        return deepcopy(self._receipt)

    def check(self):
        require(self.state in ('accepted', 'indeterminate'), 'NO_LOADER_ATTEMPT_TO_RECONCILE')
        semantic = self._semantic
        current = semantic.client.snapshot(semantic.request['profile_number'])
        errors = rules.check_saved(semantic._preview, current)
        expected = semantic._preview['payload']['parts'][0]['payload']
        preserve = rules.METADATA | rules.configuration.FIELDS | {
            'assignmentProfileNumber', 'assignmentSubType', 'assignmentType', 'learningItemId',
            'learningItemType', 'processingRule'}
        for field in preserve - set(expected) - rules.renewal_managed_clears(expected):
            # Expiry fields may be derived by the application while enabling
            # renewals, so the existing lifecycle readback owns those fields.
            if expected.get('enableRenewals') == 'Y' and field in rules.configuration.EXPIRY_FIELDS:
                continue
            if not rules.scalar_equal(field, semantic.baseline['profile'].get(field), current['profile'].get(field)):
                errors.append({'code': 'UNREQUESTED_PROFILE_CHANGE', 'field': field})
        removed = {str(row['assignmentProfileCriteriaId']) for row in semantic._preview['audience_changes']['remove']}
        surviving = {str(row.get('assignmentProfileCriteriaId')): row for row in current['criteria']}
        for row in semantic.baseline['criteria']:
            key = str(row.get('assignmentProfileCriteriaId'))
            if key not in removed:
                try:
                    unchanged = key in surviving and rules.criterion_identity(row) == rules.criterion_identity(surviving[key])
                except rules.LifecycleError:
                    unchanged = False
                if not unchanged:
                    errors.append({'code': 'EXISTING_CRITERION_CHANGED'})
        outcomes = lifecycle.record_outcomes(semantic._preview, semantic.baseline, current)
        cancelling = semantic.request['operation'] == 'cancel'
        target = rules.INACTIVE if cancelling else rules.ACTIVE
        processed = current['profile'].get('assignmentProfileStatus') == target and (
            cancelling or lifecycle.processed_after(current['profile'].get('lastProcessedDate'),
                semantic.baseline['profile'].get('lastProcessedDate'), self._receipt['dispatched_at']))
        if semantic.outcome_reader and processed and not errors and not outcomes['errors']:
            observed = semantic.outcome_reader(deepcopy(semantic._preview), deepcopy(semantic.baseline), deepcopy(current))
            require(isinstance(observed, dict) and observed.get('complete') is True
                    and observed.get('preview_sha256') == semantic._digest
                    and observed.get('snapshot_sha256') == rules.fingerprint(current)
                    and isinstance(observed.get('errors'), list) and isinstance(observed.get('pending'), list),
                    'INDEPENDENT_OUTCOME_READBACK_REQUIRED', 'fusion_api')
            outcomes = dict(observed, verified=not observed['errors'] and not observed['pending'])
        learner_verified = processed and outcomes['verified']
        self._receipt.update(configuration_verified=not errors, processing_observed=processed,
            learner_outcomes_verified=learner_verified, checked_at=lifecycle.instant().isoformat(),
            readback_error_codes=sorted({e['code'] for e in errors + outcomes['errors']}))
        self._journal.update(self._key, deepcopy(self._receipt))
        # This is a separate readback layer. Core monitoring owns import status;
        # matching values alone cannot prove this particular load succeeded.
        scope_errors = errors + (outcomes['errors'] if self.verification_scope == 'full' else [])
        scope_verified = not scope_errors and (self.verification_scope == 'configuration'
                                               or (processed and outcomes['verified']))
        return {'configuration_verified': not errors, 'processing_observed': processed,
                'verification_scope': self.verification_scope, 'requested_scope_verified': scope_verified,
                'learner_outcomes_verified': learner_verified, 'errors': scope_errors,
                'learner_outcome_errors': outcomes['errors'],
                'pending': outcomes['pending'], 'load_status': 'check_core_receipt',
                'readback_result_code': 0 if scope_verified else 1,
                'future_renewals_verified': False, 'search_visibility': 'not_checked'}

    def cancel(self):
        require(self.state in ('captured', 'awaiting_approval'), 'EDIT_ALREADY_ATTEMPTED')
        answer = self._core.handle({'command': 'cancel'})
        self.state = 'cancelled'
        return answer


def open_session(client, request, *, identity, owners, time_zone, schema, args, journal, now=None,
                 outcome_reader=None, registration_reader=None, registration_observer=None,
                 deployment_confirmation=None, verification_scope='full'):
    """Host entry point after routed project/readiness and current schema reads.

    `schema` comes from data_loader_metadata.load_business_object_schema for this
    exact environment. Core reads it independently during source capture.
    `args` is the normal upload_and_initiate parser namespace; never a new CLI.
    """
    require(request.get('operation') in ('update', 'cancel'), 'EDIT_ONLY_LOADER_ROUTE')
    require(verification_scope in ('full', 'configuration'), 'EDIT_VERIFICATION_SCOPE_REQUIRED')
    require(request['operation'] != 'cancel' or verification_scope == 'full',
            'CANCELLATION_FULL_VERIFICATION_REQUIRED')
    require(registration_reader is None or registration_observer is None,
            'ONE_REGISTRATION_READER_REQUIRED', 'catalog_mismatch')
    require(deployment_confirmation is None or (registration_reader is None and registration_observer is not None),
            'ONE_REGISTRATION_READER_REQUIRED', 'catalog_mismatch')
    reader = registration_reader or registration.reader_for_edit(observe=registration_observer,
        deployment_confirmation=deployment_confirmation)
    require(not args.allow_readiness_override and not getattr(args, 'companion_file', ())
            and args.task_name == 'Learning Assignment Profiles', 'EDIT_CORE_ARGUMENTS_REQUIRED')
    semantic = lifecycle.LifecycleSession(client, request, identity=identity, owners=owners,
        journal=None, time_zone=time_zone, now=now, outcome_reader=outcome_reader)
    require(len(capture_requests(request, semantic.baseline['profile'],
                family=semantic._preview['family'], now=lifecycle.instant(now),
                time_zone=time_zone)) == 1,
            'SEQUENTIAL_PROFILE_AND_AUDIENCE_CAPTURES_REQUIRED', 'input_validation')
    config = learning_security.checked_config(core_session.metadata.read_config(args.properties, **core_session.metadata.oauth_kwargs(args)))
    initial_registration = reader(config, schema, components_for(semantic._preview))
    rows = rows_for(semantic._preview,
        current_title=semantic.baseline['profile'].get('assignmentProfileTitle'),
        schema=schema, registration_evidence=initial_registration)
    qualify(schema, rows)
    registration.qualify(initial_registration, schema, rows, semantic._preview)
    path = stage(schema, rows)
    core = None
    try:
        selected = deepcopy(args)
        selected.source_path, selected.ide_file = str(path), []
        selected.business_object = ROOT
        core = core_session.create_session(selected)
        result = EditSession(semantic, schema, core, journal=journal, now=now, registration_reader=reader,
                             verification_scope=verification_scope)
        require(result._registration == initial_registration,
                'EDIT_REGISTRATION_CHANGED_REPREVIEW_REQUIRED', 'catalog_mismatch')
        return result
    except BaseException:
        if core is not None:
            core.handle({'command': 'cancel'})
        raise
    finally:
        try:
            discard(path)  # Core retained private bytes; never reread the file.
        except BaseException:
            if core is not None and core.state not in core_session.TERMINAL:
                core.handle({'command': 'cancel'})
            raise
