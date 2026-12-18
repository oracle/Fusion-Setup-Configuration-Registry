---
skill_id: "hcm.learning-management.learning-catalog.manage-courses"
name: "Manage Courses Setup Task Guidance"
description: "Creates, updates, activates or copies Learning Catalog courses with Open/Private scope, one exact approval per operation and independent verification."
layer: "pillar"
pillar: "HCM"
offering: "Learning Management"
functional_area: "Learning Catalog"
functional_area_code: "ORA_LEARNING_CATALOG"
task_code: "CUSTOM_COURSES"
task_name: "Manage Courses"
parent_skill_id: "hcm.learning-management.learning-catalog"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "REST"
businessObjects:
  - "learningCourses"
  - "learningItemAudiences"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "HCM learning management pillar team"
version: "1.26.2"
inputs:
  - "audience_intent (Person, User Group, or mixed exact references for an audience-only update)"
  - "operation_scope"
  - "preflight_evidence"
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "requested_operation"
  - "effective_date_intent"
  - "target_environment"
  - "course_definition"
  - "catalog_visibility_and_override_choices"
  - "course_requests"
  - "field_owner_findings"
  - "replacement_cap_intent"
  - "cap_name"
  - "dff_values"
  - "monitoring_options"
  - "offering_and_relationship_plan"
  - "current_state_evidence"
  - "execution_intent"
  - "approval"
outputs:
  - "audience_load_receipt_and_additive_membership_verification"
  - "source_backed_readiness"
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "course_contract_validation"
  - "dependency_readiness"
  - "change_preview"
  - "execution_authorization"
  - "execution_result"
  - "post_action_verification"
  - "course_row_outcomes"
  - "course_monitoring_checkpoint"
  - "course_search_verification"
  - "course_index_followup_result"
  - "course_diagnostics"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.baseline-assessment.topology-manager.environment-info"
  - "hcm.learning-management.learning-catalog.manage-catalog-administration-profiles"
  - "core.fusion-api.apps-common.profile-options"
  - "core.data-loader"
  - "core.fusion-api.rest-api-client"
  - "core.fusion-api.ess-job-submitter"
  - "hcm.learning-management.learning-catalog.manage-self-paced-learning"
  - "hcm.learning-management.learning-catalog.manage-events"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.fusion-api.apps-common.lookups"
  - "core.fusion-api.apps-common.value-sets"
  - "core.fusion-api.apps-common.descriptive-flexfields"
  - "hcm.hcm-security.hcm-security-profile"
uses_core:
  - "core.project-mgmt.project-workspace-initializer"
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
persists_project_state: true
token_usage_tracking:
  enabled: true
  granularity: "per_skill_run"
  artifact_type: "token_usage_record"
  default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
  estimation_method: "chars/4 estimate unless exact tokenizer or API accounting is available"
  required_fields:
    - "activity_start_time"
    - "skill_id"
    - "task"
    - "trigger"
    - "artifacts_written"
    - "files_read"
    - "estimated_input_tokens"
    - "estimated_output_tokens"
    - "estimated_total_tokens"
    - "estimation_method"
    - "notes"
state_updates:
  - "setup_task_sequence"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-catalog/manage-courses/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-catalog/manage-courses/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
oracle_supplied_guidance_files:
  - purpose: "Input contract and verification rules"
    location: "ora-resource/ora_input_validation.md"
  - purpose: "Dependency readiness"
    location: "ora-resource/ora_dependency_readiness.md"
  - purpose: "Read-only lookup contracts"
    location: "ora-resource/ora_reference_lookups.md"
  - purpose: "Safe default behavior"
    location: "ora-resource/ora_defaulting_rules.md"
  - purpose: "Mandatory design gates"
    location: "ora-resource/ora_design_enforcement.md"
  - purpose: "Approval, error, and recovery gates"
    location: "ora-resource/ora_error_handling.md"
oracle_supplied_guidance_status: "Public Oracle guidance and runtime target metadata are combined with request-scoped child-eligibility gates"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "26.10 or newer"
side_effects:
  - "After a separate captured-input Core approval, adds missing Person/User Group associations to a verified Private Course using standalone learningItemAudiences; never removes existing members."
  - "After verified creation, current search and ESS qualification, and the disclosed combined-preview approval, may submit one conditional global fa-hcm-learningitem index ingest through Core ESS; skips already-searchable Courses."
  - "After live registration validation, an exact preview, applicable dependency resolution, and fresh explicit approval, may create or update a course through core.data-loader."
  - "After exact live preview approval and unavailable Data Loader operation evidence, may copy one Course through the source-qualified Direct REST Copy action, including server-managed Private audience and profile-copy effects."
  - "After the same gates, may use the listed lifecycle Direct REST exception when qualified."
required_privileges:
  - "Exact Course read/update access and current CAN_EDIT hint; audience-create allow audit or source-backed role mapping, otherwise disclosed Course-only Fusion-enforcement assessment; scoped Person/User Group reads and registered audience loader access; explicit denials block"
  - "Specialist Learning Catalog search access and qualified ESS submission access for an applicable index follow-up"
  - "Authenticated Data Loader access to the registered learningCourses business object"
  - "Read-only access to learningCourses and applicable write access for a listed Direct REST exception"
  - "Learning administrator privileges required by the selected operation"
---

# Manage Courses Setup Task Guidance

When this skill uses Core workbook parsing or Data Loader, select the
[Learning parser/session adapter](../../learning-management-common/references/interactive-import.md#learning-parser-transport).
Retain the task's declared execution route and approval gates.

## FA pod release support

Supported pod release: **26.10 or newer**. Before pod-specific routing, setup
guidance or live work, apply [Learning REST/release support](../../learning-management-common/references/pod-release-support.md).
Use the Environment Information skill for `releaseVersion` and `releaseName`;
compare the selected REST resources with the canonical map. Local explanations
and source preparation may continue without a pod lookup, with support unverified.
Release eligibility does not waive this skill's operation, privilege or approval checks.

Apply [combined setup and ESS approval](../../learning-management-common/references/ess-follow-up-approval.md) to this skill’s declared one-time follow-ups. Include exact jobs in the final preview and continue automatically under that approval; honor setup-only and stop requests.

## Course intake

Use [Course and new-item intake](../references/course-create-intake.md) for
default-first CAP selection, normalized parent/child requests and conditional
YouTube delivery. Preserve previously accepted choices across task handoffs.

For CAP selection in creation and maintenance, follow
[Course CAP integration](references/cap-integration.md). Active, processed custom
CAPs support Everyone or Contributors only visibility. Establish Course permission
and CAP scope independently; profile readability or processing never proves
contributor access. Preserve the current CAP on updates unless replacement is
explicitly requested, then resolve the destination separately.

For **Catalog Visibility -> Scope**, accept **Open** or **Private**. When Private
is selected, offer **Learning Items That Can Override the Selected Visibility**:
**Specialization**, **Community**, both or neither. Retain already supplied
answers. Normalize these business labels before readiness using
`catalog_create_intake.normalize`; see [Course catalog visibility](references/catalog-visibility.md)
for independent flag mapping, omission, conflict and readback rules. The same
choices apply to parent-only and combined existing SPL/Event creation.

## Transport and pre-import checks

Read [Learning transport recovery and import checks](../../learning-management-common/references/transport-and-import-checks.md) before
login, live lookup or import preparation, including direct invocation.
Do not export solely for duplicate detection. Optional duplicate hints
are bounded and nonblocking; required identity and create-only guards
retain their task contracts. Use the same guidance for proxy recovery
and evidence-based post-import outcome reporting. Follow the
[Course live-session workflow](references/session-workflow.md). After accepted
submission, follow [automatic Data Loader monitoring](../../learning-management-common/references/data-loader-monitoring.md)
and then receipt-bound processing checks and independent verification, unless
the user explicitly requested submit-only.

For one new Draft Course with Public or Private visibility and no activities, using a generated or custom number, follow
[parent-only creation and generated identity](references/parent-only-create.md).
Its exact-title baseline is a mandatory create/recovery guard based on the
functional owner's Fusion-enforced uniqueness clarification. It is not an optional
duplicate hint. Use integrated Catalog foundations and captured-input checks, then
the existing loader approval and Course result-evaluation readback.

## Release contract reconciliation

Read [REST and registration reconciliation](../references/rest-registration-contract.md)
for the requirements version 10 review and supplied Describe/workbook discrepancies.
This task is in the current release; independently verified operations may
proceed through the existing approval route while unsupported operations remain
explicitly blocked. Static metadata is not live acceptance evidence.

## Early readiness gate

Before detailed proposal refinement, read [the preflight contract](../references/preflight-contract.md),
[task access mappings](references/access-contract.json), and
[task foundation routes](references/foundation-contract.json).
As soon as task, operation and target are known, normalize retained intent and run
`../scripts/catalog_preflight.py` through the declared read-only route.
Use `resolve_course_preflight` at CRS.CHECK_DEPENDENCIES; a compiled ready graph
is an executable instruction plan, not evidence that live checks passed.
For access findings, read [Courses access evidence](references/course-access-evidence.md).
The reviewed mappings cover read/create/update and the separate Course activation
status PATCH through verified identity and a
complete exact-user SCIM role read. Functional permission, CAP scope, loader
access and operation readiness remain separate; an unknown mapping is not a
permission denial. Passing access checks does not authorize submission.
Initial proposals may contain unresolved findings. Only a final result with
`execution_approval_ready=true`, plus all existing task-specific gates, may
reach the existing executor's exact approval. Never accept bare verified flags.

Sequence: normalize intent -> early identity/access and applicable foundations ->
refine proposal -> Core capture -> final captured-input/business validation ->
Core live preview and approval -> accepted submission -> automatic monitoring and verification.
Reuse matching fresh evidence only; principal, target, operation, scope or artifact changes invalidate it.
For Data Loader, finish live checks before its one live-session approval; do
not add a second approval or refresh unchanged loads after approval. Direct REST
exceptions keep immediate pre-write checks. Unobserved post-approval concurrent
changes remain a limitation, not full stale-state protection.


### Loader access compatibility

For Data Loader operations, use the catalog-local assessed-access policy in
`../references/preflight-contract.md`. Absent independent loader audit evidence
may produce `assessed` only from current verified identity and successful
request-bound loader metadata reads, with no known denial or failed reads.
Disclose `grantsVerified: false` and Fusion enforcement of the exact approved
operation. Invalid supplied evidence remains blocking. All other task checks
and the single live-session approval remain required; CAP is unchanged.


## Purpose

Use this skill to plan, validate, preview, execute, and verify supported Courses
changes. The current taxonomy identity is Courses; the older Manage Courses
wording is accepted only as a routing synonym.

## Route Summary

For **Copy**, follow [Course copy](references/copy-course.md) and the separate
`course_copy_workflow.py` live approval session. It implements the declared
Direct REST exception with source-qualified access/effects, current metadata,
immediate checks, no replay and independent readback. Copy does not clone Course
activities or learner assignments. The standard Course Data Loader runner does
not submit Copy actions.

Read the [Run Book handoff contract](../references/runbook-handoff.md) before
planning a Run Book or handing this task to Data Loader. It governs task
identity, preapproval freshness checks, the single loader approval and deferred
verification. Run Book intent selects Oracle Run Book orchestration; only an
explicit document request selects document authoring.

- Canonical create and update route: `core.data-loader` with business object
  `learningCourses`.
- Before a mutation, require one exact live registration, the current template
  and component attributes, and support for the intended operation.
- Use Direct REST for Describe, identity/current-state reads, dependency
  resolution, and post-load readback.
- Copy and lifecycle PATCH are Direct REST exceptions only when live Data
  Loader metadata does not expose the exact operation and current REST metadata
  still confirms it. There is no automatic fallback.
- Parent/activity deletion remains unsupported. Block any other mutation when
  neither Data Loader nor a listed exception provides an authoritative route.

## Supported Scope

- Create a Draft course with Open (PUBLIC) or Private (PRIVATE) visibility and an optional user-supplied course number.
- Set independent Specialization/Community visibility overrides during parent-only
  creation or combined creation with supported existing activities. Validate each
  supplied flag against current Course Describe and loader metadata and compare
  every approved value during independent readback.
- Private visibility is a parent field; it does not request learner audience creation
  or association. Route explicit Person/User Group additions through
  [Course audience additions](references/private-audiences.md), even when optional
  scope flags are false. Audience removals and replacement remain unsupported. Preserve the chosen visibility in captured input
  and independently verify it after processing. CAP administration and learner
  access remain separate. See [Private creation](references/parent-only-create.md#private-visibility).
- Read and update lifecycle, visibility, publication, validity, renewal,
  default capacity, waitlist, facilitator, instructors, activities, metrics,
  usage, and applicable change requests.
- Validate default instructors and type-routed facilitators through read-only
  instructor and training-supplier contracts.
- Treat the activities child as current membership and assignment-impact
  evidence, not as proof that a new child is eligible.
- Copy through the exact three-parameter target action only as a Route Summary
  exception and verify the returned copy is Draft before claiming success.
- Activate or retire through Data Loader update when supported; otherwise use
  the listed learningItemStatus PATCH exception after live value and
  supported lifecycle-transition validation.
- Reject parent deletion, activity deletion, and user-facing upsert because
  they are outside the confirmed release contract.

Existing SPL/Event add/retain proposals use the read-only
[Course selector contract](references/spl-eligibility.md), including exact
SPL/Event owner identity, complete current Course membership and the fixed
`findItemsToAddToCourse` specialist search. Missing or false scope flags cannot
bypass retained activity intent. Other child operations remain unsupported.
The finder supplies course-versus-learning-path selection evidence.
Selection eligibility alone does not enable association. The separate mapping
and captured child-input gates can pass for existing Draft/Active Course additions through
[Course preparation](references/association-and-activation.md); unresolved or
unsupported changes retain LC-ASSOCIATION. Pod acceptance remains pending.
These gates do not block parent-only work that does not add or replace a child.

## Source and Route Contract

The sanitized raw learningCourses Describe supplied for the preproduction
target contains 15 resource nodes, 307 attributes, 46 LOV-decorated
attributes, and 252 queryable attributes. It confirms collection GET/POST,
item GET/PATCH, copy, exact number and ID finders, writable/read-only fields,
activities, defaults, lookup routes, WLF_LEARNING_ITEM and WLF_LI_COURSE. Parent DELETE and
activity DELETE are absent. Both DFF contexts require current deployed metadata;
segment names are tenant-specific. DFF loader serialization remains blocked
until child keys, effective dates and parent linking are qualified.

The target defaults type to ORA_COURSE, status to ORA_ACTIVE, and visibility
to PUBLIC. Draft-first creation must send and live-validate ORA_DRAFT explicitly.
Copy accepts learningItemNumber, learningItemTitle, and
learningItemCatalogProfileNumber. Follow returned item links rather than
constructing opaque hashes. The payload declares no ETag or If-Match contract.
The Courses contract remains target-scoped until Oracle publishes a portable
public contract.

The supplied auxiliary Describes confirm read-only validation contracts for
learningInstructors and learningTrainingSuppliers and their exact number
finders. The Course Describe supplies ORA_WLF_FACILITATOR_TYPE and the
read-only courseDefaultInstructorDetails child. Do not derive
courseDefaultInstructors request serialization from that read-only child.
Parent and activity deletion are unsupported.

## Read Order

1. `ora-resource/ora_input_validation.md`
2. `ora-resource/ora_dependency_readiness.md`
3. `ora-resource/ora_reference_lookups.md`
4. `ora-resource/ora_defaulting_rules.md`
5. `ora-resource/ora_design_enforcement.md`
6. `ora-resource/ora_error_handling.md`
7. `ora-resource/ora_rule_registry.json`

Before preparing a parent create or PATCH, also read
[the course write contract](references/course-write-contract.md). Run its
captured-input validator on Core’s live event, retained description intent and
current loader evidence during preapproval Task Hook validation. See the
[session workflow](references/session-workflow.md); legacy artifact validation is
for historical investigation only.

## Description intake

Preserve explicit short-description or summary intent as `short_description`; do
not collapse it into generic `description`. Use the Courses-local
`description_values()` normalization documented in the write contract. Short and
long text remain independent. Never write the derived `learningItemDescription`,
even when Describe or the loader template advertises it as writable. Clarify
explicit technical plain-description input before preparing a replacement.

## Workflow

For creation, include [search verification and conditional indexing](references/search-and-indexing.md)
in the original live preview and automatic post-load continuation. Reuse Common
ESS consent and Core submission; poll every 30 seconds for up to 30 minutes with
user interruption and same-request resume. An already-searchable Course needs no
new ingest. Creation verification and search visibility are separate outcomes.

1. Normalize the operation, environment, one or many rows, identity, parent
   definition, defaults, offerings, relationships, validity, and lifecycle.
2. Validate each row independently; correct, version, exclude, or retain it
   without silently changing other rows.
3. Resolve existing identity with findByLearningItemNumber or
   findByLearningItemId, follow the returned item link, and read defaults,
   instructors, activities, metrics, usage, and change-request state.
4. Resolve each supplied default instructor, facilitator type, and type-routed
   facilitator. Resolve owner/person labels through the documented read-only
   Worker contract when a technical identifier is not supplied.
5. Resolve existing SPL/Event add/retain intent through `resolve_course_spl_eligibility`.
   Keep each candidate's outcome and block missing/unknown selector evidence.
   Preserve unsupported child operations and the separate `LC-ASSOCIATION` gate;
   selector success never makes a child write execution-ready.
6. Validate explicit Draft status, defaults, assignment impact, lifecycle
   readiness, and copy parameters. For multiple creates, collect every required
   value and prepare one combined source and preview; retain per-item findings.
7. Complete loader current-state and contract checks before Core’s live-session approval.
   Submit unchanged approved rows once through `core.data-loader`; do not repeat
   live checks on later approval. Already-authorized Direct REST exceptions
   retain immediate pre-write state checks. Never automatically retry or fall back.
8. Show accepted loader initiation separately from verified success. Automatically
   check status every 30 seconds for up to 30 minutes under
   [Learning Data Loader monitoring](../../learning-management-common/references/data-loader-monitoring.md).
   Announce the
   stop option. After terminal load processing, reconcile and read back
   identity, lifecycle, defaults, relationships and applicable impact evidence.
   Distinguish verified status from unexposed effective-date boundaries.

## CSV and Data Loader Boundary

The effective catalog does not advertise native CSV export/import. Multi-row
inputs are intake for individually validated Data Loader records and are not
native task-level CSV support. The raw Describe does not prove registration.
Use `core.data-loader` to resolve the exact live business object, template,
components, and operation; missing or ambiguous registration blocks mutation
while read-only REST planning may continue.

## Approval, Retry, and Diagnostics

Approval is bound to the exact environment, course identity or create key,
operation, selected rows, relationship effects, and preview fingerprint.
Refresh cache-managed authentication once for a 401 or 403. Never
automatically retry POST, PATCH, or copy. Return the failure class, affected
row, current rule, sanitized evidence, verified side effects, and one safe
next action without exposing credentials, opaque identifiers, or full
response bodies.

## Preflight and Failure Handling

Preflight checks confirm target identity, privileges, operation support,
course identity or create key, applicable dependencies, current-state
fingerprint, exact preview, and fresh approval before any side effect. Error
handling classifies input, metadata, authorization, transport, Fusion API,
timeout, process, persistence, and approval failures. Redact credentials,
tokens, secrets, opaque identifiers, and full response bodies from diagnostics
and durable artifacts.

## Coverage and Approval Ownership

Use the task-local validation, dependency, defaulting, design and error-handling
rules for current coverage, including the unresolved CRS-AT-08 gap. Development
traceability and offline test results are not runtime guidance or live
certification.

Before proposal, evaluate the task's applicable profile dependencies and CAP
readiness through their declared owners. A reference read proves only the
returned facts; it does not prove contributor privileges or learner access.

For Data Loader actions, the live-session approval collected by
core.data-loader is authoritative. The task displays Core's unchanged preview and
consumes that approval once; it must not add a second approval for the same load. A
different profile-value change, Direct REST exception, or learner-assignment
reconciliation still needs its own exact operation approval at its owner.
Changed rows, artifacts, targets, or evidence invalidate the affected approval.

## Profile Dependency Execution

Use the profile-option Design Rules and named read resolver before proposal.
Already-correct values are satisfied and omitted from the dialog, but do not
skip a separate migration, assignment-management, CAP or intended-role check.
Each change preview identifies option, level, old/new value, trigger and
prerequisites. Use the profile-options owner's exact approval and readback
before dependent catalog execution. Support-directed player settings are not
proactive tuning; bounded diagnostics restore the prior value afterward.

## Existing-Item Title Intake

Accept an item title and apply the reference file's Title Search Policy. A title
is never serialized as the mutation key; unsupported search returns a precise
contract blocker and the ID/number alternative.

## Learner-Assignment Reconciliation Boundary

For a change affecting learner assignments, preview active/completed counts,
before/after structure and rules, offering overrides where applicable, and
whether reconciliation is required. An explicit decision must be bound to the
approved proposal. If reconciliation is required, its supported action, payload,
privileges, completion-history behavior and verification must be established
before the dependent mutation. LC-RECONCILE remains blocked in this package;
approval alone cannot supply the missing contract. A documented no-reconciliation
decision may proceed only with current impact evidence and the normal gates.

Post-write readback verifies the approved persisted change. Reading metrics or
polling changeRequests is not learner-assignment reconciliation and cannot
satisfy its execution requirement.

## Date-Effective Parent Updates

For an unqualified activation or supported parent update, default to Fusion's
current context date with loader `effectiveOf=RangeMode=UPDATE`. Show
"Effective on Fusion's current date when processed" in the existing preview;
do not ask a separate date question. An explicit calendar date uses
`RangeStartDate=YYYY-MM-DD`. Never send the literal `sysdate`, derive this default
from the laptop clock, or substitute publication dates. No end date or correction
mode is added automatically. Explicit-date activation has prior target evidence;
the default-date loader path still requires separately approved live certification.

The course-local checker is required before approval, not after it. Its eligible
result is partial offline validation only. The shared loader's lack of a
postapproval state refresh remains a task contract gap, not permission to bypass its owner.

## Association and activation preparation

Read [the bounded association and activation contract](references/association-and-activation.md).
Eligible existing SPLs and Events may be **Draft or Active**, including additions
to Active Courses. See [activity status and preservation](references/activity-association-status.md).
Association preserves each item's observed status; activation remains separate.
Use the Catalog [Course session runner](../scripts/course_session_runner.py) for
existing Draft/Active Course additions, numberless Draft creation with eligible Draft/Active
SPL additions or one eligible Draft/Active Event, and separate Draft-to-Active preparation.
For combined creation, correlate the parent and children with CourseImportKey
in the selected source before starting the session. The Course checker retains
parent-only behavior and validates both sections only in explicit
create_with_activities mode. Saved course_write_handoff.py previews are retired.
Recover generated identity from exact selected-owner parent fields and verify every component.
Separate creation and child-only association remain available for maintenance and
approved repair. Never replay creation after an unresolved outcome. Each later
load uses the existing single live-session approval. Offline coverage is not live acceptance.

Combined creation with one Active SPL passed target acceptance on 2026-10-07 in
the recorded test environment through the Learning Course Surrogate Test Oct-7 project. Exact SPL-parent
readback verified the generated number, Draft status, approved fields and complete
membership. Two ZIPs/two DATs sufficed. The single existing-Event extension retains
the same surrogate mapping. On 2026-10-08, controlled acceptance in the recorded test environment
verified one Active ORA_IN_PERSON Event through one ZIP/one DAT, including the
generated Course number, Draft/Public fields, default CAP and complete membership.
ORA_WEBINAR and multiple-SPL combined creation remain offline-tested; these runs
do not certify other deployments, association, activation or recovery scenarios.

## Course field maintenance and batches

Follow [Course field updates](references/field-update.md) for one existing Draft/Active Public Course with complete field-specific impact evidence.
Catalog foundations collect `field_update_snapshot`; Course handoff validates one
sparse PATCH in Core’s captured input and Core’s live approval remains authoritative.
On requested verification use `course_readback` and its field evaluator for separate load, identity,
changed-field and unchanged-field results. Offline implementation is not live
acceptance. Reference and setting compatibility can require attributable owner findings;
unknown impact and required reconciliation block. Languages and DFF serialization
remain outside this scalar writer. See [the capability matrix](references/capability-matrix.md),
[October evidence reconciliation](references/october-2026-evidence.md), and
[creation batches and monitoring](references/batch-and-monitoring.md).

## Replace a Course catalog administration profile

Follow [CAP replacement](references/cap-replacement.md) within the field-update
workflow for Draft or Active Public Courses. Preserve the current CAP for access
checks and resolve the requested destination separately. Include CAP replacement
alone or with supported field changes; omission preserves it, and an exact
same-CAP request submits no redundant change. Display the bound before/after
summary before Core's unchanged single approval. Offline coverage does not
certify the target's mapping, permissions or live result.

## Course activation, visibility and CAP maintenance

Use [activation](references/association-and-activation.md),
[Private CAP/visibility maintenance](references/private-cap-replacement.md), and
[source-backed access effects with controlled acceptance](references/course-access-effects.md).
Retain the exact created Course ID/number, project and environment across follow-ups;
re-read that Course before each operation. Activation readiness is independent of
learner readiness. Preserve current metadata-advertised fields, never obsolete
unadvertised names. Status-only activation does not need assignment counts or a
manually asserted no-reconciliation finding. Verify status, fields, membership
and child statuses after processing.

Support explicit PUBLIC/PRIVATE changes and all three CAP replacement transitions
on Draft/Active Courses through the existing Core session and its single approval.
Same-CAP requests are no-ops. Preview expected audience effects; use the declared
read-only UI step during controlled acceptance to verify them separately from CAP
administration relationships. No empty-registry prerequisite or direct-write fallback.
Do not claim live completion from offline tests. DFF updates remain excluded.

## Multiple Course creates, updates or activations

When a user requests multiple Course creates, field updates or activations, collect all required information before
one complete preview and one Core approval. Use `course_workbook.stage_batch` and
`course_session_runner.py --batch-manifest` to submit every requested Course in
one Data Loader request per operation. Keep creation, field maintenance and activation
in separate batches; every member retains its own current evidence and checks.
For updates, show each before/after value and access effect; for activation, show
each status transition and learner-readiness result. Association remains separately
scoped. Keep generated numbers omitted and validate supplied
numbers independently. Existing eligible SPL/Event additions retain their own
CourseImportKey links. Follow [creation batches and monitoring](references/batch-and-monitoring.md);
do not start separate approvals in a per-item loop. Missing or invalid
items block the combined preview until corrected or explicitly removed from scope.

## Private Course audience additions

Use [the audience-only workflow](references/private-audiences.md) for Person, User Group, or mixed additions to an existing Draft/Active Private Course. For a new Course, finish parent creation and independent readback first, then bind the verified Course number into a separate audience-only update. The parent approval does not approve the later audience load. Never pass audience intent to the scalar Course writer or reuse an SPL parent receipt as Course evidence.
