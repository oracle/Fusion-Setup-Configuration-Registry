---
skill_id: "hcm.learning-management.learning-catalog.manage-categories"
name: "Manage Categories Setup Task Guidance"
description: "Provides approval-gated creation, retrieval, update, Topic-relationship, membership, branding, and reconciliation guidance for Learning Catalog Categories."
layer: "pillar"
pillar: "HCM"
offering: "Learning Management"
functional_area: "Learning Catalog"
functional_area_code: "ORA_LEARNING_CATALOG"
task_code: "CUSTOM_CATEGORIES"
task_name: "Manage Categories"
parent_skill_id: "hcm.learning-management.learning-catalog"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "REST"
businessObject: "learningCommunities"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "HCM learning management pillar team"
version: "1.12.2"
inputs:
  - "optional_community_intake_workbook"
  - "operation_scope"
  - "preflight_evidence"
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "requested_operation"
  - "cap_intent"
  - "require_redwood_summary_equivalence"
  - "target_environment"
  - "category_definition"
  - "topic_relationship_plan"
  - "membership_plan"
  - "verified_process_user_access_job_contract"
  - "current_state_evidence"
  - "execution_intent"
  - "approval"
outputs:
  - "community_workbook_validation_and_unit_manifest"
  - "source_backed_readiness"
  - "community_create_resolution"
  - "community_create_preview"
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "dependency_readiness"
  - "change_preview"
  - "execution_authorization"
  - "execution_result"
  - "post_action_verification"
  - "membership_processing_result"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.baseline-assessment.topology-manager.environment-info"
  - "core.data-loader"
  - "core.fusion-api.ess-job-submitter"
  - "core.fusion-api.rest-api-client"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.fusion-api.apps-common.profile-options"
  - "core.fusion-api.apps-common.lookups"
  - "core.fusion-api.apps-common.descriptive-flexfields"
  - "hcm.hcm-security.hcm-security-profile"
  - "hcm.hcm-security.hcm-data-role"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-catalog/manage-categories/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-catalog/manage-categories/current/"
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
oracle_supplied_guidance_status: "Reviewed 2026-10-05 against Learning Catalog Setup requirements v10, task requirements and Redwood Community Management/Categories and Topics designs; source differences and unverified child execution are explicit in references/end-to-end-contract.md"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "26.10 or newer"
side_effects:
  - "After live registration validation, exact preview, dependency validation, and fresh explicit approval, may create or update an Active Category through core.data-loader."
  - "After the same gates and unavailable Data Loader operation evidence, may perform a listed Direct REST exception for target-confirmed Topic, membership, or branding child operations."
  - "When a v7 profile-option trigger applies, may route an exact separately approved option change through the Application Profile Option Foundation capability and require readback before Category execution."
  - "After any successful individual Required/Voluntary member or Manager role addition, must evaluate Process User Access and verify the requested active userAccess role; submit or track the Expansion job only when the role is still pending/missing, prior automatic processing is reconciled, the job contract is verified, and the exact ESS payload and global scope are covered by the combined setup approval. Use community_membership_session_runner for the captured-input session and automatic continuation after the approved load; do not ask again for an unchanged approved ESS follow-up."
required_privileges:
  - "Authenticated Data Loader access to the registered learningCommunities business object and supported components"
  - "Read-only access to learningCommunities and applicable write access for a listed Direct REST exception"
  - "Learning administrator view/manage privileges and Category manager or all-items access required by the selected operation"
  - "Profile-option administration privilege when an applicable dependency value change is explicitly approved"
  - "Verified privilege to submit and track the target Process User Access ESS job"
---

## Current Data Loader session route

For one new parent followed by memberships or child work, use the maintained
[parent session and identity continuation](../references/community-parent-session.md).
It binds a complete pre-create baseline to the current Core session and accepted
receipt; parent-only rule readiness does not qualify this handoff.

For import execution, follow [CAP and Community session imports](../references/session-import.md).
This supersedes legacy file-based preflight, saved approval and separate submit
instructions below. Existing native sources and privately staged sources from
reviewed Community intent use the Learning session launcher. Resolve business
fields before staging; evaluate captured rows against current evidence in the
session. Preserve all business checks. Do not invoke retired handoffs or persist
generated execution payloads in project artifacts.


# Manage Categories Setup Task Guidance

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

## Community Run Book scope

Before mapping a Run Book request to this task, apply the
[community Run Book scope default](../references/runbook-handoff.md#community-run-book-scope-default).
An unqualified HCM Learning community Run Book includes Official Communities,
Topics and Categories; this skill's selection must not silently narrow that scope.
Explicit subtype requests keep their stated scope.

## Required template presentation

For create/update intake, a new community project or CRUD Run Book, or a request
for setup details or required fields, apply the
[template presentation gate](../references/community-workbook-intake.md#template-presentation-gate)
before the first substantive response. Deliver and link a private working copy
of the Community request workbook in that response; saying a template is
available or providing only a field checklist does not satisfy the gate.
Workbook use remains optional. Respect explicit chat-only input and reuse an
already supplied or delivered workbook as described in the shared gate.

## Transport and pre-import checks

Read [Learning transport recovery and import checks](../../learning-management-common/references/transport-and-import-checks.md) before
login, live lookup or import preparation, including direct invocation.
Do not export solely for duplicate detection. Optional duplicate hints
are bounded and nonblocking; required identity and create-only guards
retain their task contracts. Use the same guidance for proxy recovery
and evidence-based post-import outcome reporting. After an accepted load, follow
[automatic Data Loader monitoring](../../learning-management-common/references/data-loader-monitoring.md):
check every 30 seconds, announce how to stop, and require no extra status prompt.

## End-to-end implementation detail

For business intake, membership/relationship decisions or implementation work,
read [the task end-to-end contract](references/end-to-end-contract.md).
It maps the current documented requirements and all eight task acceptance cases to
required evidence. Read [the shared source review and capability backlog](../references/community-end-to-end-readiness.md)
when a route is missing or design sources disagree. These references distinguish
existing parent preparation from unimplemented or target-unverified child flows;
they do not authorize a new adapter or bypass the workflow below.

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
Use `resolve_category_preflight` at CAT.CHECK_DEPENDENCIES; a compiled ready graph
is an executable instruction plan, not evidence that live checks passed.
Initial proposals may contain unresolved findings. Only a final result with
`execution_approval_ready=true`, plus all existing task-specific gates, may
reach the existing executor's exact approval. Never accept bare verified flags.

Sequence: normalize intent -> early identity/access and applicable foundations ->
refine proposal -> final artifact/dependency validation -> exact approval ->
existing executor -> automatic load monitoring and declared verification.
Reuse matching fresh evidence only; principal, target, operation, scope or artifact changes invalidate it.
For Data Loader, finish live checks before its one exact-artifact approval; do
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
and the single exact-artifact approval remain required; CAP is unchanged.


## Optional Excel intake

Apply the required template presentation gate above. Read the
[versioned workbook route](../references/community-workbook-intake.md) before
workbook delivery or processing. Use the declared metadata reads only when
project-specific visibility choices are requested and their prerequisites pass. Keep filled intake and parsed JSON outside the repository;
only redacted intake summaries belong in project records. The local parser retains cell provenance and
blocks the whole request on errors. Resolve every included unit, then prepare
selected units through the existing parent, combined-create or association
adapter. Workbook content never grants approval; use core.data-loader's exact
preview approval once. This intake permits Data Loader association previews only.

## Purpose

Use this skill to plan, validate, preview, execute, and verify Categories
changes described by current task behavior contract. It creates Categories as
Active, preserves manager and relationship safety, and verifies every attempted
parent and child operation.

## Route Summary

Read the [Run Book handoff contract](../references/runbook-handoff.md) before
planning a Run Book or handing this task to Data Loader. It governs task
identity, preapproval freshness checks, the single loader approval and deferred
verification. Run Book intent selects Oracle Run Book orchestration; only an
explicit document request selects document authoring.

- Canonical parent create and update route: `core.data-loader` with business
  object `learningCommunities` and the exact Category subtype.
- Require one exact live registration, current template and component
  attributes, supported operation, and subtype before mutation preparation.
- Use Direct REST for Describe, subtype/identity/current-state reads,
  dependency lookups, and post-load verification.
- Topic relationships, membership, branding, and other child mutations are
  Direct REST exceptions only when live Data Loader metadata does not expose
  that exact operation and a current returned REST link confirms it. Never
  fall back automatically.
- Block any mutation without a supported loader operation or a listed,
  target-confirmed exception.

## Supported Scope

- Create, retrieve, and update an Active Learning Category with a
  user-provided title, optional summary, visibility, featured dates, branding
  image, and target-confirmed DFF values.
- Resolve an existing Category by ID, number, or subtype-filtered unique title.
- Add or remove accessible Topics and manage association-level featured dates
  only through a target-confirmed Category-to-Topic write contract.
- Add Category managers after creation only through target-confirmed person
  selection. Manage required or voluntary members through target-confirmed
  person, CSV, filtered-list, analysis, user-group, hierarchy-manager, and
  directs capabilities.
- Preserve the creator as initial manager and at least one active manager.
- Treat criteria/group processing as asynchronous when applicable and report
  parent, child, and row outcomes independently.

Direct learning, skills and qualifications, member contributions, and
self-service conversations belong to Topics rather than Categories. Draft,
deactivate, reactivate, object deletion, and generic upsert are outside this
story and must not be exposed.

## Source and Route Contract

The approved baseline maps Categories to the Redwood
`redwood/learning-catalog/main/manage-catalog-organization` experience and to
the BC REST `/learningCommunities` resource. The supplied sanitized file is a
target-specific Describe containing 22 resource nodes, 420 attributes, 36
LOV-decorated attributes, and 359 queryable attributes. It confirms collection
GET/POST, item GET/PATCH,
identity finders, subtype and visibility LOVs, assets, DFFs, membership
criteria, and user access. Its generic DELETE and upsert capabilities are not
authorization to expose operations excluded by the task behavior contract.

The shared endpoint does not itself distinguish Category intent. Resolve and
retain the live Category subtype before every read or write. The supplied
Describe does not prove the subtype code values, Data Loader registration,
every group-selection route, or a writable Category-to-Topic association
contract. It also supplies no ETag or If-Match concurrency contract. Those
capabilities are runtime gates: retain the requested
operation, identify the exact missing capability, and block only affected
parent or child rows. Never invent a path or payload.

## task behavior contract Related Setup and Dependencies

Before proposal or execution, use the Application Profile Option Foundation
Skill through `core.fusion-api.apps-common.profile-options` to read the current
effective values. Evaluate only options whose trigger applies. Record an
already-correct option as satisfied and omit it from the user dialog. Include
every proposed change in the exact immutable approval payload, execute it only
through the governed provider, and read it back before dependent Category work.

| Profile Option | When Relevant | Required Handling |
|---|---|---|
| ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD | Categories are managed through unified Redwood catalog listing or CAP-based administration | Require applicable Catalog Administration Profiles to be created or validated through the integrated CAP child read workflow, then set Site to Y only with exact approval/readback and verify intended category or catalog administrator access |
| ORA_WLF_CATG_TOP_REDWOOD_ENABLED | Category management is in scope | Set Site to Y when needed through exact approval/readback, then validate related Category/Topic privileges and HCM data-role access for the intended role |
| ORA_WLF_SS_CATALOG_SEARCH_MODE | Catalog search behavior is being designed or tuned for Categories | Ask whether search should favor broader recall, balanced matching, or tighter precision; preserve the current value unless an exact change is approved, then read it back and test representative searches |

## Read Order

1. `ora-resource/ora_input_validation.md`
2. `ora-resource/ora_dependency_readiness.md`
3. `ora-resource/ora_reference_lookups.md`
4. `ora-resource/ora_defaulting_rules.md`
5. `ora-resource/ora_design_enforcement.md`
6. `ora-resource/ora_error_handling.md`
7. `ora-resource/ora_rule_registry.json`

## Workflow

1. Normalize the operation, target environment, one or many parent rows,
   Category identity, definition, Topic rows, membership rows, branding, and
   whether unified catalog listing/CAP administration or catalog-search design
   makes a conditional profile option relevant.
2. Validate rows independently and preserve stable parent/child row IDs through
   correction, exclusion, versioning, and approval.
3. Use the Application Profile Option Foundation capability to read current
   effective values before proposal or execution. For separately requested UI readiness evaluate
   `ORA_WLF_CATG_TOP_REDWOOD_ENABLED`; evaluate
   `ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD` only for unified catalog listing or
   CAP-based administration, and `ORA_WLF_SS_CATALOG_SEARCH_MODE` only when
   Category search behavior is being designed or tuned.
4. Record already-correct applicable options as satisfied and omit them from
   the user dialog. Put every proposed option change in the exact approval
   payload, route it through the governed provider, and read it back. A Single
   Catalog Listing change additionally requires applicable Catalog
   Administration Profiles to be validated through the integrated CAP child read
   workflow. Explicit CAP changes use its unchanged owner policy, not this task.
5. Resolve access, Category subtype, visibility, current Category state, Topic
   references, people, and applicable DFF or asset metadata through documented
   read-only routes. For UI readiness, after the Category/Topic Site value is Y, validate the
   intended role's related privileges and HCM data-role access.
6. Resolve advanced membership and child-write capabilities. Block only the
   rows whose registered route, payload, privilege, or runtime contract is not
   proven.
7. Validate Active-on-create behavior, featured-date ordering, duplicate and
   wrong-subtype relationships, and the post-operation one-manager minimum.
8. Complete current-state and final-artifact validation before exact Data Loader
   approval. Produce an immutable versioned preview with exact environment, identities,
   applicable option decisions or changes, generated/defaulted values,
   relationship effects, asynchronous behavior, and fingerprint. Obtain
   Data Loader's one approval bound to that preview.
9. Only Direct REST exceptions reread immediately before mutation. Then
   execute each approved parent create or update once through
   `core.data-loader` before its eligible children. Use only a Route Summary
   exception for an unsupported child operation; never automatically retry an
   uncertain load or write.
10. After terminal load processing, or on a later verification request, follow returned item links and read back the persisted Category and every
   attempted child result without rolling back unrelated successes.

## CSV and Data Loader Boundary

The effective catalog does not advertise native CSV export/import. A multi-row
input is intake for independently validated Data Loader records and is not
native task-level CSV support. The raw Describe does not prove registration.
Use `core.data-loader` for exact registration, template, component, and
operation discovery; missing or ambiguous registration blocks mutation while
read-only REST planning may continue.

## Approval, Retry, and Diagnostics

Approval binds the exact target environment, Category identity or create key,
operation, selected parent and child rows, every proposed profile-option
change, generated/defaulted values,
relationship effects, asynchronous behavior, and preview fingerprint. Refresh
cache-managed authentication once for a 401 or 403. Never automatically retry
POST, PATCH, association, asset, membership, or group writes. Return the
failure class, affected stable row, current rule, sanitized evidence, verified
side effects, and one safe next action without exposing credentials, opaque
identifiers, or full response bodies.

## Preflight and Failure Handling

Preflight requires target identity; all applicable profile-option reads,
conditional CAP readiness, approved changes, and readbacks; manual Redwood and
HCM Filtered Lists readiness where applicable; privileges and HCM data-role
access; subtype isolation; current-state evidence; registered route and payload
capability; an exact preview; and fresh approval. Error handling classifies
input, metadata, authorization, transport, Fusion API, timeout, process,
persistence, and approval failures. Report unproven Category-to-Topic, group,
or other child write capabilities as precise operation-scoped blockers. Redact
credentials, tokens, secrets, opaque identifiers, unnecessary personal data,
and full response bodies from diagnostics and durable artifacts.

## Shared parent creation resolution

Use [the shared source and executable contract](../references/community-create-contract.md)
and ../scripts/community_create_resolver.py for bounded parent create. It owns
the create-specific interpretation of the broader operation guidance above.
Reuse the active project/Run Book and retained inputs; resolve natural-language
type independently of words in the title and generate explicit technical codes.

The resolver reports parent_creation_ready and full_request_ready separately.
Only full_request_ready permits ../scripts/community_create_handoff.py to
prepare the source, run shared preflight and build the unapproved Task Hook
preview. No upload, initiation or community creation occurs in either helper.
A supplied CAP without cap_intent needs context-versus-association clarification;
never discard the number or invent an AccessPermissionId association.

Plain-text summary means learningItemDescription; current Redwood Summary
binding is separately checked only when explicitly required. Official Community
contributions use Y/N; Topic enablement requires current capability evidence;
Categories exclude contributions. Account access is assessed using the CAP/core
policy, never inferred as verified from GET success. UI profile absence and CAP
Needs Processing alone do not block basic REST parent creation. Required DFF
values, metadata failures and unsupported requested associations remain precise
blockers. Disclose attempted creator-manager assignment and verify it during
declared post-load readback. The single exact-artifact approval, parent-before-
child order and no uncertain-write retries are unchanged.

## Parent workflow adapter

Use [the parent workflow](references/parent-workflow.md) for parent read, create,
update, immutable preview preparation and independent verification. This adapter
uses the existing core Data Loader approval and submission workflow. Child and
lifecycle mutations remain outside this adapter.

## Association removal readback

For requested read-only removal acceptance, use the [association verification route](../references/association-removal-verification.md). It verifies parent and target survival, selected-edge absence and the supplied unrelated-edge baseline through existing core GET clients. It adds no association mutation capability.

## Association add and removal adapter

Use the [association workflow](../references/association-workflow.md) for exact add/remove/list/readback work. This separate adapter preserves parent workflow boundaries and requires current relationship access, child capability, exact approval and independent verification. Known mappings use live PARENT-key metadata for the older add shape or the reviewed ParentCommunityNumber/shared LOCAL shape for add/remove. Verified active managers use the source-backed association access assessment. Unproven key/date shapes remain blocked; implementation is not live mutation acceptance.

## Association target formats

Category targets may be Topics or Official Communities. Use exact subtype
selection and preserve the child Community and its content. A new Category with
an Official Community child uses disclosed parent-first staging.
Follow the shared [target and lookup contract](../references/association-workflow.md#target-format-and-hierarchy-contract).
Qualified title search must be followed by exact owner readback. Missing search
evidence requires number/ID selection. Events and legacy target adapters remain
unqualified. Implementation support does not establish live acceptance.

## Combined parent and association creation

For an explicit request to create one community with existing catalog items, use
[the combined creation contract](../references/combined-community-create-contract.md).
Explicit-number mode prepares one parent-and-children Data Loader artifact with
one exact approval and independent readback. The optional `fusion_generated`
mode initializes a persisted loader-only `TopicImportKey`, validates both
registered key mappings and omits the parent number. Generated mode uses complete API mapping evidence or the narrowly scoped deployment evidence in the combined contract. Before/after candidate reconciliation verifies business state without claiming load provenance. Offline serialization is not deployed acceptance. Existing
parent and child-only routes remain available.

### Existing child featuring

Use the shared [association workflow](../references/association-workflow.md)
`feature` operation for non-null dates on an existing catalog association.
Data Loader is the only mutation route. Preserve exact relationship identity
and unrelated links; setting dates does not implement clearing or removal.

Workbook v2 exposes Feature Start Date and Feature End Date for parent creation/updates and existing child Feature actions. Follow the versioned [workbook intake contract](../references/community-workbook-intake.md); v1 workbooks remain accepted. Clearing dates remains unsupported. Requests to create a community and associations with any feature dates use staged Data Loader previews: create and verify the parent, add and verify children, then feature children. Use Communities and Content Links in the original workbook and the documented continue-stages command. Date-free combined creation remains available; clearing dates remains unsupported.

## Members and managers metadata discovery

For membership implementation or readiness requests, use the read-only
[membership and processing workflow](../references/community-membership-workflow.md).
For individual Required/Voluntary member and Manager additions, use
`../scripts/community_membership_session_runner.py`. It runs the current Catalog/Core
session, presents the load preview and conditional Expansion proposal together,
and continues through load monitoring, process reconciliation and exact active-role
readback. Keep the host attached until completion or a reported recovery condition.
See the shared workflow for its command protocol and limitations. Other membership
operations retain their existing session evaluators and do not run Expansion.

## Bulk parent creation and updates

For multiple parent records, follow [bulk parent session imports](../references/parent-batch-import.md).
Reuse current owner evidence and the public Core session; compatible rows share one
DAT, with a maximum of 20 rows per load. Keep child and lifecycle flows separate.

## Community intake and addition batches

Use [Community workbook sessions](../references/community-workbook-sessions.md)
for the Members and v4 Member Groups sheets, individual person selectors,
comma-separated content numbers and compatible addition batches of up to 20
rows. Keep v1/v2/v3 inputs compatible. Resolve every populated row and report unsupported requests; do not
silently skip them. Core owns each preview/approval and the existing membership
runner owns conditional Process User Access. New parent dependencies must pass
identity readback before child or member preparation.

For existing-parent addition work, prefer `community_addition_batch.prepare` and
the session runner’s `--consolidated-additions` route described in that reference.
Content, Required/Voluntary members and Managers may share one DAT with separate
component sections, including multiple parents of this same task. Keep other
operations and unresolved dependencies on their existing routes.

Existing User Group additions use `community_workbook_sessions.group_memberships`
and the runner’s separate `--group-membership` route. Select Required or Voluntary
and Once/Continuous settings (omitted Required/Voluntary evaluation defaults to Continuous and omitted Continuous withdrawal to Yes). Check the current group capability and
source-backed Once qualification scope in the shared reference; never discard
unsupported evaluation settings. Verify both the criterion and expanded active
roles. Group row counts and participant counts are separate. Existing individual
and consolidated addition routes retain their current behavior.

## Optional membership rows and completion links

In consultant workbook intake, rows with both selection method and person/group
empty request no membership. Skip these rows with source sheet/row disclosure in
the preview; continue preparing the community and content. If only one selection
field is supplied, request the missing value. Preserve populated additions and
all existing role, identity and approval checks.

For single and bulk completion responses, include one Learning Catalog listing
link when its full URL is available from the selected environment's validated UI
navigation or retained route evidence. Use the active project environment; do not
invent a URL from a REST resource or reuse another environment's link. If the UI
URL is unavailable, report that briefly alongside the verified results. A link
is navigation assistance, not evidence of successful loading or membership.

### Managers selected from a User Group

For an explicit one-time request, use the Member Groups sheet with Role Manager,
Evaluation Once and blank withdrawal, or equivalent business intake.
`community_workbook_sessions.memberships` resolves the current active group
participants into individual Manager additions, batches at the existing limit,
and uses the existing Manager session and conditional ESS flow. Disclose the
snapshot count, already-active Managers, exact additions and lack of future group
synchronization before Core approval. Keep captured people fixed through that
approval; never silently refresh the snapshot after approval. Required/Voluntary
group rules continue through `group_memberships`.

## Workbook execution schedule

After resolving the workbook, use `community_execution_batches.prepare` (or the
`community_workbook_workflow.py batches` action) to group compatible parent rows,
content/person additions and User Group criteria automatically. Keep each task,
Run Book, column shape and dependency stage separate. Review one Core preview per
actual batch. Retain original source rows and any applied defaults. For group
criteria batches use `--group-membership-batch`; verify every criterion and its
expanded roles before declaring success. See
[Community workbook sessions](../references/community-workbook-sessions.md).
