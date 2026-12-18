---
skill_id: "hcm.learning-management.learning-catalog.manage-events"
name: "Manage Events Setup Task Guidance"
description: "Plans, validates, previews, executes, and verifies approval-gated Learning Catalog event changes."
layer: "pillar"
pillar: "HCM"
offering: "Learning Management"
functional_area: "Learning Catalog"
functional_area_code: "ORA_LEARNING_CATALOG"
task_code: "CUSTOM_EVENTS"
task_name: "Manage Events"
parent_skill_id: "hcm.learning-management.learning-catalog"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "REST"
businessObject: "learningEvents"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "HCM learning management pillar team"
version: "1.20.2"
inputs:
  - "operation_scope"
  - "preflight_evidence"
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "requested_operation"
  - "target_environment"
  - "event_rows"
  - "schedule_and_resource_plans"
  - "current_state_evidence"
  - "execution_intent"
  - "approval"
outputs:
  - "source_backed_readiness"
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "dependency_readiness"
  - "row_results"
  - "change_preview"
  - "execution_authorization"
  - "execution_result"
  - "post_action_verification"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.baseline-assessment.topology-manager.environment-info"
  - "hcm.learning-management.learning-resources.manage-instructors"
  - "hcm.learning-management.learning-resources.manage-training-suppliers"
  - "hcm.learning-management.learning-catalog.manage-catalog-administration-profiles"
  - "core.fusion-api.apps-common.profile-options"
  - "core.data-loader"
  - "core.fusion-api.ess-job-submitter"
  - "core.fusion-api.rest-api-client"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.fusion-api.apps-common.lookups"
  - "core.fusion-api.apps-common.value-sets"
  - "core.fusion-api.apps-common.descriptive-flexfields"
  - "hcm.hcm-security.hcm-security-profile"
  - "hcm.hcm-tool.questionnaire"
uses_core:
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-catalog/manage-events/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-catalog/manage-events/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
oracle_supplied_guidance_files:
  - purpose: "Input, row-scope, operation, and verification rules"
    location: "ora-resource/ora_input_validation.md"
  - purpose: "Conditional dependency readiness"
    location: "ora-resource/ora_dependency_readiness.md"
  - purpose: "Read-only event and resource lookup contracts"
    location: "ora-resource/ora_reference_lookups.md"
  - purpose: "Safe draft and linkage defaults"
    location: "ora-resource/ora_defaulting_rules.md"
  - purpose: "Activation, schedule, resource, lifecycle, and stale-state gates"
    location: "ora-resource/ora_design_enforcement.md"
  - purpose: "Approval, execution, error, reconciliation, and refusal rules"
    location: "ora-resource/ora_error_handling.md"
oracle_supplied_guidance_status: "source-aligned with task behavior contract, public REST guidance, and sanitized target Describe evidence"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "26.10 or newer"
side_effects:
  - "After separate exact approval, may add Cover Art/Trailer or Related Materials to a verified Draft through Events-local adapters using Core transport; preserves no-replay journals and independently verifies attachment metadata/content."
  - "After exact existing-asset readback and separate approval, may select that non-primary Cover Art/Trailer using primary=Y on its returned item link, only when no competing primary exists; no reupload or replacement."
  - "An explicit Generate choice may invoke one Fusion AI descriptors job and poll its status; proposed text needs review before use and is not an Event save/load approval."
  - "After live registration validation, an exact row-scoped preview, and fresh explicit approval, may create or update eligible events through core.data-loader."
  - "Unsupported Data Loader operations remain blocked; no direct REST mutation fallback."
  - "After all requested operations and verified readback, ask for final UI visibility choice; only explicit consent permits one global fa-hcm-learningitem OSCS ingest through Core ESS. No UI verification; preserve duplicate checks and no-replay journals."
required_privileges:
  - "For optional Generate, access to the descriptors generator using the configured Fusion AI resource scope"
  - "Authenticated Data Loader access to the registered learningEvents business object and supported components"
  - "Read-only access to learningEvents for declared validation and readback"
  - "Read access to applicable course, supplier, instructor, classroom, virtual-classroom, lookup, and extensibility resources"
  - "Learning administrator privileges required by the selected operation"
---

# Manage Events Setup Task Guidance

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

## Required creation dialogue

For instructor and training-supplier references, use the Learning Resources
owner-aligned selectors and current Active status in `event_resources.py`.
Resource status consumes `ORA_WLF_RESOURCE_STATUS`, independently of event
status. Do not add optional `SysEffectiveDate` object parameters to current,
non-date-effective resource identities. A future temporal resource contract
requires separate qualification. Instructor person visibility and exact activity
schedule/availability remain independent blockers; empty results never authorize
new resources or configuration changes.

When the unified catalog profile is off, follow the
[enable-or-continue dialogue](references/disabled-catalog-profile.md).
Do not silently change Site values or treat the feature setting as an access
denial. A user may explicitly defer unified-catalog features for Public Draft
creation after acknowledging the limitations. Preserve the N finding and all
independent security, CAP and Data Loader checks. This explicit user-selected
policy takes precedence over the older blanket profile blocker in Design Rules.

Before preparing a create request, follow [guided single/bulk intake](references/guided-creation-intake.md).
Apply [resource and activity policy requirements](references/resources-and-activity-policies.md)
when qualifying templates, resolving delivery resources and validating enrollment
settings. Preserve unsupported selections and their blockers; do not infer support.
For every applicable LOV field, including optional fields, follow the LOV dialogue
in that reference: ask whether the user knows the value or wants the available
values, validate supplied choices, and allow omission only when truly optional.
Use the same readable Events/Activities/Audience workbook for one or many events.
Use the versioned blank-template cache only after fresh checks of current target
registration/template, Describe, applicable owner lookups and Events business rules.
Unchanged fingerprints permit a clean cached copy; changed fingerprints require
qualification and regeneration. Follow guided intake; the static scaffold is not
an authoritative complete template and filled samples are never cached blanks.
Activities and audiences select an Event title; users do not invent internal
reference keys. Capture Standalone/Linked to course and Course Number separately
on Events, qualifying that relationship before execution.
At final review immediately before the Data Loader approval/upload, ask whether
to **Save as Draft** (recommended) or **Create and activate**, retaining an explicit
prior answer. Do not ask during initial intake. Omit Creation Outcome from new templates;
collect the choice per event at final review.
Both routes create and verify a Draft first; activation uses a fresh, separately
approved Data Loader update. This preference never authorizes a load by itself.
Ask whether the user wants **one event or many events using an Excel upload**,
unless they have already explicitly selected the mode. A title alone is not a
mode selection. Preserve prior answers and ask only for missing inputs.
For every activity, explicitly ask delivery mode and whether it needs a VILT
provider meeting, a meeting URL, or neither. Selecting a classroom does not
answer the meeting question. Do not infer in-person-only from a classroom.
For bulk, generate the marked, dropdown-enabled template using
`event_workbook.write_bulk_template`, then validate the returned workbook with
`read_bulk_template`. This is business intake, not a transport workbook.
An upload is not approval. Current registration, owner validations and Core's
live-session approval remain required for each executable event graph.

## Implementation ownership

Follow [Events read performance and prerequisites](references/read-performance.md)
for Events-only in-process Core GETs, identity-bound phase metadata reuse,
runtime time-zone checks, status-only activation preparation and timing evidence.

Keep Events implementation and compatibility extensions inside Learning Management.
The business template renderer lives in `learning-catalog/scripts`.
Events-local `scripts/event_workbook_adapter.py` supplies Windows compatibility around the
unchanged Core workbook serializer; `scripts/event_rest_client.py` routes authentication
diagnostics to stderr around the unchanged Core client. Use those local adapters;
do not modify Core FSCR files for this workflow. Other Catalog tasks retain their
original Core REST client route. Core remains responsible for
transport, authentication, serialization and Data Loader session approval.

## Remaining capabilities and owner gates

Follow [Draft activity maintenance and current blockers](references/remaining-capabilities.md)
for add/update/remove/rescheduling through Data Loader and the exact live limitations.
Use `event_activity_update.prepare_request` before identity binding; retain returned
import keys across unchanged revalidation. Activity operations are separate exact
approvals against Public in-person Drafts; Active/Private maintenance remains blocked.
Revalidate resources for each proposed window using the qualified AM/PM finder
clock format. Undefined availability blocks; never treat it as Available.
For status-only activation, preserve the exact saved schedules and instructor
assignments from a fresh activation snapshot. Continue instructor identity,
person eligibility and Active-status validation, but do not revalidate instructor
booking availability. Record "Not revalidated: saved-booking exclusion unavailable."
with no availability code. Changed or new activities cannot use this exception;
their availability checks remain mandatory. Classroom, capacity, provider,
audience, access and other activation validations remain independent.
Follow [instructor availability API qualification](references/instructor-availability-api.md)
for exact schedule reads, UI search limitations and persisted own-booking exclusion.
Verify every affected activity,
unchanged parent fields and derived event boundaries after terminal processing.

`event_activity_policies.collect` validates supplied activity policies against
current registration, Describe and configured LOVs, with attendance percentage
and duration bounds. Preserve them in activation and Draft update snapshots.
For attendance outcome dialogue use `event_attendance_choices.discover`; follow
[Event-context dropdowns](references/attendance-dropdowns.md), not the full common
activity-status lookup. The same context applies to workbook and preflight values.
Private audience references now accept exact person names/work emails as well as
numbers; separate directory/person-scope/loader denials remain blockers even
when audience-create access is granted.

`event_capabilities.inspect` reports metadata gaps and owner handoffs. It never
authorizes execution. Do not interpret copy's POST, writable status or generic
MERGE_DELETE as a supported copy/lifecycle/delete contract. Live acceptance is
separate from implementation and offline tests.

## Current creation and activation route

After all requested operations finish with terminal successful loads and exact
readback, ask whether the user wants the item visible in the Learning Catalog UI.
Only an explicit Yes authorizes the disclosed global `fa-hcm-learningitem` OSCS
job. Run it once at the very end, using Core ESS, duplicate checks and a no-replay
journal. Do not run indexing between Draft creation, audience loading and requested
activation. Do not verify from the UI. Report persisted data and ESS results
separately; ESS success does not certify visibility. Follow
[final optional indexing](references/automatic-indexing.md).

Follow [the live Events Data Loader procedure](references/session-create-and-activate.md)
for creation and activation. It supersedes historical saved-preflight, archive,
and file-approval instructions below. The functional baseline is requirements version 14
(implementation requirement): its six acceptance groups replace the older eight-group index.
Use the Core live session and Events capture adapter. Creation of the parent and
all scheduled activities must use Data Loader together; no direct REST creation
or parent-first workaround is permitted. Activation uses a separately validated
and approved Data Loader update after verified Draft readback.

Use `event_intake.normalise` for disclosed Public/Draft defaults and the default
CAP proposal, preserving explicit alternatives. Fusion-generated numbers require
verified registered import-key linkage. Offer the basic Events/Activities workbook
through `event_workbook`; keep technical fields out of business input sheets.
The adapter never replaces negative owner findings with successful row validation.
For new Private requests, follow [private audience qualification](references/private-audience-contract.md).
Person/User Group intake, exact read-only resolution, current generated-key and
access qualification, and the separate `learningItemAudiences` Core session are
implemented. Qualify the entire audience route before creating a Private Draft.
After verified Draft/activity readback, use `event_audience_session.prepare_request`,
collect fresh evidence and present a separate Core approval for associations.
Verify the exact complete audience set with its finder before separately approved
activation. Preserve partial results and block activation; never replay associations.
Existing-event audience maintenance remains outside this scope. Live processing
and learner access acceptance must be reported separately from offline coverage.

For Events, the final opt-in indexing policy above supersedes the common combined
setup/ESS approval default. Core transport, exact payload approval, duplicate checks
and no-replay requirements still apply.

## Transport and pre-import checks

Read [Learning transport recovery and import checks](../../learning-management-common/references/transport-and-import-checks.md) before
login, live lookup or import preparation, including direct invocation.
Do not export solely for duplicate detection. Optional duplicate hints
are bounded and nonblocking; required identity and create-only guards
retain their task contracts. Use the same guidance for proxy recovery
and evidence-based post-import outcome reporting. After an accepted load, follow
[automatic Data Loader monitoring](../../learning-management-common/references/data-loader-monitoring.md):
check every 30 seconds, announce how to stop, and require no extra status prompt.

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
Use `resolve_event_preflight` at EVT.CHECK_DEPENDENCIES; a compiled ready graph
is an executable instruction plan, not evidence that live checks passed.
Initial proposals may contain unresolved findings. Only a final result with
`execution_approval_ready=true`, plus all existing task-specific gates, may
reach the existing executor's exact approval. Never accept bare verified flags.

Sequence: normalize intent -> early identity/access and applicable foundations ->
refine proposal -> final artifact/dependency validation -> exact approval ->
existing executor -> automatic load monitoring and declared verification.
Reuse matching fresh evidence only; principal, target, operation, scope or artifact changes invalidate it.
For Data Loader, finish live checks before its one exact-artifact approval; do
not add a second approval or refresh unchanged loads after approval. Unobserved post-approval concurrent
changes remain a limitation, not full stale-state protection.


### Loader access compatibility

For Data Loader operations, use the catalog-local assessed-access policy in
`../references/preflight-contract.md`. Absent independent loader audit evidence
may produce `assessed` only from current verified identity and successful
request-bound loader metadata reads, with no known denial or failed reads.
Disclose `grantsVerified: false` and Fusion enforcement of the exact approved
operation. Invalid supplied evidence remains blocking. All other task checks
and the single exact-artifact approval remain required; CAP is unchanged.


## Purpose

Use this skill to plan, validate, preview, execute, and verify the Event
scenarios in Learning Catalog design specification v14
(Events section, six grouped acceptance criteria). It implements standalone
events, Draft capture with required scheduled activities, activation-ready schedules, multiple
activities, row-scoped mixed inputs, and safe lifecycle changes.

A title or approved title proposal is enough to begin a create proposal. An event
number, visibility, and complete scheduled activity are required before a create
preview can be approved or submitted. The requirements' title-only Draft example is a
proposal path, not an executable create: the source-confirmed Fusion create rule
requires an activity even for Draft. Keep the missing values visible as gaps.

## Canonical Task Contract

- Skill ID: `hcm.learning-management.learning-catalog.manage-events`
- Task code: `CUSTOM_EVENTS`
- Task name: `Events`
- Functional area code: `ORA_LEARNING_CATALOG`
- Data Loader business object: `learningEvents`
- Import mode: Data Loader BC REST through `core.data-loader`; CSV
  export/import is not a catalog-supported transfer route.

The word *row* means one logical event request, whether it came from a prompt,
JSON, a table, or a user-supplied CSV used only as intake. A CSV does not turn
this task into a CSV import operation.

## Route Summary

Read the [Run Book handoff contract](../references/runbook-handoff.md) before
planning a Run Book or handing this task to Data Loader. It governs task
identity, preapproval freshness checks, the single loader approval and deferred
verification. Run Book intent selects Oracle Run Book orchestration; only an
explicit document request selects document authoring.

- Canonical create and update route: `core.data-loader` with the exact live
  registration for `learningEvents`.
- Resolve the registration, current template and components, and supported
  operation before preparing an immutable loader artifact.
- Use Direct REST for Describe, duplicate and current-state reads, resource
  lookups, and post-load verification.
- All event and activity mutations require supported Data Loader contracts.
- Missing registration or backend support blocks the affected action and requires
  owner handoff. Never substitute a direct REST mutation.
- See [current extension capability status](references/extension-capabilities.md)
  for implemented, verified, conditional and blocked scopes.

Before any create preview, read the [source-confirmed create contract](references/create-contract.md).
Create, including Draft, requires at least one scheduled activity in the same
create operation. Reject parent schedule writes and caller-supplied activity
identifiers even when Describe marks them writable or mandatory. The event's
schedule is derived from its activities. A root-only loader template is a
blocker before approval or upload; parent-first creation followed by the first
activity is not a supported workaround. Direct REST mutations are prohibited.

Use the [Events activity eligibility provider](references/activity-create-eligibility.md)
for live parent/activity mapping and final core-prepared ZIP checks. Core
Data Loader owns mapping validation, serialization and submission; no separate
backend-source proof is required.

Use the contract's offline checker during assisted Task Hook create validation,
with the event graph reconstructed from core-verified final artifact facts. A passing result is only eligibility for further
validation, not approval or proof of live success.

## Source and Route Contract

Use the user-selected Learning guide baseline
for the Learning Catalog Events scope and business-object mapping, and
Requirements section 2.0 Events
for functional behavior (version 14).
Read [baseline and requirements traceability](references/baseline-and-requirements.md) for source
roles, acceptance coverage targets and implementation gaps. A baseline REST
mapping does not authorize bypassing the declared Data Loader route.

The requirements define the intended business behavior. Oracle's public
Learning Events REST guide documents the event and activity resources. Current
target Describe metadata contains 21 resource nodes, 365 attributes, 56
LOV-decorated attributes, and 283 queryable attributes. It confirms:

- [Oracle Learning Events REST endpoints](https://docs.oracle.com/en/cloud/saas/human-resources/farws/api-learning-events.html)
- sanitized raw target `learningEvents` Describe and auxiliary-resource
  Describes supplied for this implementation; raw files and target hosts are
  not persisted in this skill

- collection GET and POST create;
- item GET and PATCH;
- the `copy` action;
- `findByLearningItemNumber` and `PrimaryKey` finders;
- activity collection GET and POST and activity item GET, PATCH, and DELETE;
- required, defaulted, writable, and read-only fields and exact lookup routes.

The raw contract does not expose parent-event DELETE or a finalize action.
Those operations remain blocked until their current Data Loader contract and
state/learner-impact prerequisites are qualified. The Describe advertises upsert metadata, but this
release intentionally exposes explicit create versus update plans only.

During Event creation, follow [default-first CAP intake](../references/course-create-intake.md).
Offer the default CAP first; request a name or number only if the user chooses
another profile. Reuse a course-level choice or an already accepted default.
Resolve the selection through the CAP owner, retain its exact `cap_number`,
and validate its usable state and scope before including it in the Event
payload and preview. Missing intent never automatically selects a profile.

Ordinary create intake never asks for an event number: resolve automatic numbering
through the current target contract, generating a unique value during preparation
when the target requires an explicit number. Preserve supplied integration numbers.
Default omitted visibility to Public and disclose it in the existing preview;
preserve an explicit alternative. These intake defaults do not waive final payload
validation. The current create contract requires identity and visibility and defaults
status to `ORA_DRAFT`. This skill sends Draft explicitly when Draft behavior
is intended. The only confirmed standard DFF context is
`WLF_LEARNING_ITEM`; actual target segments must be read from live metadata.
No supplied payload advertises ETag or `If-Match` support.

Source-confirmed business validation restricts these metadata claims. In
particular, parent eventTimezone is rejected at runtime, parent eventStartDate
and eventEndDate are derived readback values, and activity create identifiers
must be omitted. The create-contract reference records the observed failure
separately from source-confirmed restrictions that still require live validation.

Auxiliary raw target Describes establish read-only validation contracts for:

- `learningCourses` for exact course linkage;
- `learningTrainingSuppliers` for exact supplier identity;
- `learningInstructors` for identity, status, schedule availability, and its
  `learningVirtualClassrooms` child;
- `learningClassrooms` for identity, status, location, schedule availability,
  and capacity;
- `commonLookupsLOV` routes named by the Event and auxiliary schemas.

These auxiliary resources are validators only. This skill never creates,
updates, deletes, or upserts a course, supplier, instructor, classroom, or
provider account.

## Read Order

1. `ora-resource/ora_input_validation.md`
2. `ora-resource/ora_dependency_readiness.md`
3. `ora-resource/ora_reference_lookups.md`
4. `ora-resource/ora_defaulting_rules.md`
5. `ora-resource/ora_design_enforcement.md`
6. `ora-resource/ora_error_handling.md`
7. `ora-resource/ora_rule_registry.json`

## Supported Operations

For optional Event materials and notifications, follow
[Related Materials and notifications](references/related-materials-and-notifications.md).
Related Materials now have a separate approval-bound post-Draft FILE/URL
addition adapter, with current visibility qualification and independent readback.
Its previously observed target acceptance remains unverified. Custom notification authoring and
reminders remain unsupported; keeping defaults makes no notification mutation.

| Operation | Authoritative route | Execution rule |
|---|---|---|
| Read or duplicate check | Event collection finder, then the server-returned item link | Read-only; require zero or one exact business-key result as appropriate |
| Create Draft | Data Loader BC REST for learningEvents | Require a scheduled activity and linked parent/activity rows in the same core-validated artifact; only optional activation requirements may remain gaps |
| Draft parent update | Data Loader live session | Implemented for qualified metadata/policies; preserve omissions; live extension acceptance pending |
| Copy | Blocked | Current copy action has batchEnabled=false; require supported Data Loader mapping |
| Activate | Data Loader update only after verified Draft and activity readback | Require the live session procedure and separate exact update approval |
| Cancel, reactivate, reschedule, or close | Blocked pending qualified Data Loader contract | Require transition, access, learner outcomes and notification impact evidence |
| Create activity | Data Loader component operation only; block when unsupported | Omit activityId and activityNumber; require startDate, endDate and timezone plus applicable resource fields; do not use this route to supply the first activity after creating an empty parent |
| Read activity | GET the returned activities link or exact activity item link | Read-only |
| Update activity | Data Loader only; adapter qualification pending | Require current identities, child access, mapping, schedule and impact evidence |
| Delete activity | Data Loader only; adapter qualification pending | Require exact registration, usage/enrollment/history safety and current approval |
| Finalize event | No authoritative route | Unsupported; stop before approval |
| Delete parent event | No authoritative route | Unsupported; stop before approval |

Never manufacture an opaque item hash. Follow the link returned by the exact
finder or collection response for the parent and child item routes.

## Draft and Activation Boundary

Every create, including Draft, requires at least one activity with startDate,
endDate and timezone in the same create operation. Parent schedule fields are
derived from the activities, not a replacement for them. An incomplete optional
capacity plan, instructor, classroom, or webinar resource does not block an
otherwise valid Draft when the operation does not require that resource. The
preview must list every missing activation requirement; the parent remains Draft.
An activation request is stricter: every activity must fit inside the event
boundary, all required schedule and enrollment fields must be complete, every
applicable resource must resolve and be available, classroom capacity must
cover planned demand unless the Resource Warning Policy establishes a
target-supported advisory exception with explicit approval, and the status transition must be live-valid and
eligible.

Do not use Draft permissiveness to omit REST-required identity or visibility,
to send unsupported fields, or to bypass a dependency explicitly included in
the Draft payload.

## Row-Scoped Workflow

1. Normalize one or more event rows and assign each a stable local row key.
2. Validate identity, operation, target environment, supplied fields, and the
   operation-specific minimum for each row. Reject finalize and parent delete
   immediately. Apply the source-confirmed create restrictions and required
   activity schedule checks; Describe cannot waive these business rules.
3. Resolve current state and only the dependencies applicable to that row.
   For create, prove that the loader carries the complete parent-plus-activity
   graph in the same core-validated artifact; block a root-only or separate-call route.
   An unresolved row does not erase valid rows or make the entire task
   registry unavailable.
4. Apply safe defaults and enforce Draft-versus-activation, schedule,
   capacity, resource, lifecycle, and stale-state rules per row.
5. Return one row result: `READY_FOR_PREVIEW`, `DRAFT_WITH_ACTIVATION_GAPS`,
   `BLOCKED`, or `NO_CHANGE`.
6. Build an immutable preview for every row selected for execution. Bind the
   target, operation, parent and child payload intent, current-state and
   dependency fingerprints, and expected readback to that preview.
7. Complete current-state, resource and final-artifact validation before asking
   for Data Loader approval; refresh only stale or changed preparation evidence.
8. Delegate fresh exact-artifact approval to Data Loader once. Mixed input never
   implies approval for all rows. A changed request needs a new preview and exact approval.
9. Submit each still-valid create or update once through `core.data-loader`, in
   deterministic row order. Use only a Route Summary exception for an
   unsupported loader action or child operation. Do not batch unrelated rows
   into one assumed transaction and do not automatically retry any load,
   write, upload, or action call.
10. After terminal load processing, or on a later status/results request, follow server-returned
    links and read back identity, lifecycle, schedule,
    capacity, activities, learner-impact metrics, usage, and last-modified
    state. Report each row independently as verified, partial, failed,
    indeterminate, or blocked.

## Resource Validation

Before selecting instructors, classrooms or training suppliers, follow
[Set-aware resource selection and session refresh](references/resource-policy-implementation.md#set-aware-resource-selection-and-session-refresh).
Empty results require a user decision; never silently omit a supplied resource
or disable filtering. After any filtering change, stop for Fusion logout/login,
Core authentication renewal and fresh profile/resource evidence before resuming.

- Course linkage uses one exact active course by number or ID.
- Supplier linkage uses `findByTrainingSupplierNumber` and a live enabled
  `ORA_WLF_LI_STATUS` value.
- Instructor validation always resolves `findByInstructorNumber`; activation
  or active scheduling additionally uses the schedule-aware `findByWord`
  contract with the exact activity window and course ID where supported. Record the target's `instructorAvailability` and meaning, then apply the
  Resource Warning Policy; mandatory unavailability remains blocking.
  `hasFutureBookings` is informational only.
- Classroom validation always resolves `findByClassroomNumber`; activation or
  active scheduling additionally uses the schedule-aware `findByWord`
  contract. Record the target's `classroomAvailability`, meaning and
  `classroomCapacity` against planned demand, then apply Resource Warning
  Policy; mandatory unavailability or capacity failure remains blocking.
- Virtual-only and mixed delivery uses `event_vilt_intake.prepare` followed by
  `event_delivery.collect` for explicit Meeting URL or Instructor Account choices.
  Teams/Zoom account qualification stays separate from delivery mapping. Capture
  and workbook preparation independently enforce both facts. Teams breakout rooms
  additionally require effective advanced meeting options Y. Existing meeting
  changes and template-based providers need separate qualified contracts.
- Provider-backed webinars resolve one virtual-classroom account by its exact
  raw finder. Teams/Zoom activation uses the source-backed
  `event_provider_validation` request and result contract described in
  [provider-managed implementation](references/provider-managed-implementation.md).
  It reads the existing instructor account username and validates that exact
  association; missing values, errors and uncertain calls block without replay.
  Other provider contracts remain conditional. A fixed meeting URL remains
  governed by the Event schema and does not automatically require this action.
- Event ad hoc-resource child rows prove assignment, not a global resource or
  conflict contract. A row requesting an ad hoc resource stops until an
  approved provider supplies exact identity, quantity, and availability
  evidence. Rows without ad hoc resources continue.

## Concurrency, Approval, and Retry Discipline

Because there is no confirmed atomic conditional-write mechanism, use a
defensive sequence: preflight read, final validation, immutable preview fingerprint,
exact approval, one submit, and declared post-load readback. Data Loader does not
refresh unchanged loads after approval.
This detects but cannot eliminate every race. State that limitation in the
preview.

Approval is valid only for the exact target, row set, operation, payload
intent, event/activity identities, schedule, enrollment and capacity counts,
resource evidence, lifecycle state, and fingerprint shown. Any change requires
a new preview and approval. A cache-managed authentication refresh may occur
once for a read; a POST, PATCH, DELETE, or action call is never replayed
automatically.

## Preflight, Failure, and Redaction

Preflight each selected row against its current event, activity, enrollment,
resource, route, fingerprint, privilege, and approval evidence immediately
before submission. Apply the row-scoped error handling classifications in
`ora_error_handling.md` to every validation, execution, and verification
failure. Never print or persist credentials, tokens, environment hostnames,
raw request or response bodies, or sensitive learner and provider data; redact
diagnostics to the minimum sanitized identifiers and evidence needed for a
safe next action.

## Refusal Rules

- Do not write without an immutable preview and fresh explicit approval.
- Do not bypass `core.data-loader` for any event or activity mutation.
  Unsupported operations remain blocked for owner handoff.
- Do not treat an incomplete Draft as activation-ready.
- Do not infer lookup codes, availability meanings, provider payload members,
  ad hoc-resource routes, DFF segments, or opaque item hashes.
- Do not finalize or delete a parent event.
- Do not expose Describe-advertised upsert as a user-facing operation.
- Do not retry an uncertain write, claim transactionality across rows, or
  claim success until readback matches the approved result.
- Do not persist credentials, raw payloads, environment hostnames, or sensitive
  response bodies in project artifacts.

## Implementation Notes

Use the parent functional-area skill for cross-task sequencing. Track token
usage only when this task writes a project artifact or skill-run record.

## Coverage and Approval Ownership

See behavior traceability and contract backlog
for requirement ownership, acceptance coverage, recorded contract evidence,
and unresolved operations. Business intent uses design specification v14, updated
2026-10-14; source-confirmed create restrictions and current target
metadata govern executable payloads. Earlier Describe dates remain wire-evidence provenance.
Offline authoring and test results are not live certification.

Before proposal, evaluate the task's applicable profile dependencies and CAP
readiness through their declared owners. A reference read proves only the
returned facts; it does not prove contributor privileges or learner access.

For Data Loader actions, the exact-artifact approval collected by
core.data-loader is authoritative. The task prepares the preview and consumes
that approval once; it must not add a second approval for the same load. A
different profile-value change or learner-assignment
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

## Resource Warnings

Apply the design resource's Resource Warning Policy to scheduling conflicts
and classroom capacity mismatches. Mandatory failures remain blockers; only
a verified advisory condition permits an explicit warning/proceed choice.
Unverified distinctions return LC-WARNINGS. Finalize and parent deletion remain
unsupported.


### Qualified policy mappings

Follow [policy lookup mappings](references/policy-lookup-mappings.md) for the
Events-specific completion, attendance, waitlist and descriptive field adapters.
Use current owner reads through `event_workbook.qualify_policy_template`, retain
optional inputs, then apply `event_intake.apply_policies` to the normalized
single-event proposal before Core capture. Never merge new values into an
approved session. Mapping availability alone does not establish delivery/provider
applicability or successful live processing. Keep those validation gates.

The default template is basic definition/delivery input. Collect advanced
policies separately; use `include_policies=True` when qualifying those inputs
or a previously issued detailed workbook, and preserve its explicit values.

New templates omit skill-managed preparation/review columns and explicitly name
prerequisite fields beside dependent inputs. Follow the friendly input design in
[guided intake](references/guided-creation-intake.md). Preserve older workbook
values and explicit user alternatives during normalization.

### Instructor, supplier, capacity and waitlist implementation

Follow [resource and policy implementation](references/resource-policy-implementation.md).
Resolve supplied supplier/instructor names, numbers or IDs through the read-only
owner. Use prepare_supplier before capture; revalidate resources during preflight.
Instructor list encoding is source-verified; date eligibility and schedule checks
still gate execution. Never drop supplied instructor selections. Capacity and waitlist checks, including the
configured joining rule, run on the actual graph before approval and submission.


## Current design specification v14 acceptance groups

Track each variant separately. A group with conditional branches is not wholly
passed because one offline or live scenario passed. Older eight-group IDs are
historical traceability, not the current acceptance contract.

| ID | Required behavior | Current acceptance boundary |
|---|---|---|
| EVT-AT-01 | Template/intake retains each parent/activity group, readable file lineage and missing-input corrections | Guided dialogue and linked templates implemented; partial input never authorizes creation |
| EVT-AT-02 | One/multiple scheduled activities, overnight schedules and compatible delivery; verify parent and every child | Public in-person creation/activation previously live verified; Draft activity maintenance offline verified, live resource-blocked; other delivery conditional |
| EVT-AT-03 | Disclose actual defaults, validate capacity/waitlist/attendance/enrollment/visibility metadata and preserve explicit choices | Current mapped policy validation implemented; sample policy owner qualification passed; learner outcomes and remaining metadata adapters pending |
| EVT-AT-04 | Resolve valid Private Person/User Group audience separately from CAP administration, with no implicit enrollment | Exact resolution and separate Data Loader session implemented; current Person route qualified; live association/learner access not run |
| EVT-AT-05 | Validate chronology, timezone, resources, duplicates, mixed valid/blocked rows and partial results; never blindly replay | Offline capture/identity/schedule/reconciliation checks implemented; preserve successful records and require exact terminal/readback evidence |
| EVT-AT-06 | Bind approvals to exact actions, changed/stale state and learner impact; Draft-only never activates | Separate activation implemented; current Draft child state rechecked before approval; cancel/reactivate/close/delete/copy remain conditional or blocked |

Never fall back automatically to direct REST mutation when a Data Loader contract
is missing or rejects an operation. Do not replace a lifecycle contract with an
unqualified status change.

There is no automatic fallback to direct business-object writes when Data Loader validation, import or processing fails. Preserve the failed stage and obtain fresh evidence before any new proposal.


### Event details and field coverage

Offer **Enter manually**, **Generate**, or **Leave unspecified** for Summary,
Learning Objective, Description and Ideal Learner. Follow
[Generate descriptive text](references/generate-descriptive-text.md) for the
Events-owned async agent adapter, durable job tracking, review and Excel intent.
Generation creates an AI job and proposed text only; it never creates or activates
an Event. Core authentication and transport are reused unchanged.

Follow the ordered detail questions in [guided intake](references/guided-creation-intake.md)
before activities. `event_detail_fields.py` defines retained answers, text-field
qualification and recursive Describe/loader coverage. Qualified Excel templates
mark business requirements separately from REST mandatory metadata; optional
resource/media answers must remain visible and block upload while unresolved.
Follow [qualified Event details and media](references/event-details-and-media.md)
for live Publisher/language/supplier mappings and the explicit attachment stage
after verified Draft creation. Media plans remain outside the Data Loader graph;
each asset addition requires its exact preview approval and byte readback before
activation. This route does not replace a failed Data Loader operation.
Use `event_field_coverage_report.cjs` for a local metadata coverage workbook,
not an upload artifact. Read-only fields are outputs, never editable wire inputs.
