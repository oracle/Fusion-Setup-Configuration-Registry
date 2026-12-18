---
skill_id: "hcm.learning-management.learning-catalog.manage-topics"
name: "Manage Topics Setup Task Guidance"
description: "Provides approval-gated creation, maintenance, relationship, membership, contribution, moderation, and reconciliation guidance for Learning Catalog topics."
layer: "pillar"
pillar: "HCM"
offering: "Learning Management"
functional_area: "Learning Catalog"
functional_area_code: "ORA_LEARNING_CATALOG"
task_code: "CUSTOM_TOPICS"
task_name: "Manage Topics"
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
version: "1.12.3"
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
  - "topic_definition"
  - "category_and_learning_relationship_plan"
  - "membership_and_contribution_plan"
  - "verified_process_user_access_job_contract"
  - "skills_and_qualifications_plan"
  - "rating_moderation_plan"
  - "media_and_related_materials"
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
  - "hcm.learning-management.learning-catalog.manage-catalog-administration-profiles"
  - "core.data-loader"
  - "core.fusion-api.ess-job-submitter"
  - "core.fusion-api.rest-api-client"
  - "core.fusion-api.apps-common.profile-options"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.fusion-api.apps-common.lookups"
  - "core.fusion-api.apps-common.value-sets"
  - "core.fusion-api.apps-common.descriptive-flexfields"
  - "hcm.hcm-security.hcm-security-profile"
  - "hcm.hcm-security.hcm-data-role"
uses_core:
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
  - "core.diagnostics.role-access-check"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-catalog/manage-topics/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-catalog/manage-topics/current/"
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
  - "After live registration validation, an exact preview, request-scoped dependency resolution, current-state recheck, and fresh explicit approval, may create or update a Topic through core.data-loader."
  - "After the same gates and unavailable Data Loader operation evidence, may submit a listed Direct REST exception for supported child relationship operations."
  - "When a v7 profile-option trigger applies, may route an exact separately approved option change through the Application Profile Option Foundation capability and require readback before Topic execution."
  - "After any successful individual Required/Voluntary member or Manager role addition, must evaluate Process User Access and verify the requested active userAccess role; submit or track the Expansion job only when the role is still pending/missing, prior automatic processing is reconciled, the job contract is verified, and the exact ESS payload and global scope are covered by the combined setup approval. Use community_membership_session_runner for the captured-input session and automatic continuation after the approved load; do not ask again for an unchanged approved ESS follow-up."
required_privileges:
  - "Authenticated Data Loader access to the registered learningCommunities business object and supported components"
  - "Read-only access to learningCommunities and applicable write access for a listed Direct REST exception"
  - "Learning administrator manage access and manager-scoped or all-items access required by the selected operation"
  - "Operation-specific contribution or rating moderation privilege when requested"
  - "Verified privilege to submit and track the target Process User Access ESS job"
  - "Profile-option administration privilege when an applicable dependency value change is explicitly approved"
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


# Manage Topics Setup Task Guidance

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
Use `resolve_topic_preflight` at TOP.CHECK_DEPENDENCIES; a compiled ready graph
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

Use this skill to plan, validate, preview, execute, and verify Learning Topic
changes described by current task behavior contract. A Topic may remain standalone. This skill never
invents a Category relationship, catalog item, subtype, lifecycle action, or
unavailable write route.

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Topics` under `Learning Catalog`.

## Route Summary

Read the [Run Book handoff contract](../references/runbook-handoff.md) before
planning a Run Book or handing this task to Data Loader. It governs task
identity, preapproval freshness checks, the single loader approval and deferred
verification. Run Book intent selects Oracle Run Book orchestration; only an
explicit document request selects document authoring.

- Canonical parent create and update route: `core.data-loader` with business
  object `learningCommunities` and the exact Topic subtype.
- Resolve one exact live registration, its current template and component
  attributes, supported operation, and subtype before preparing a mutation.
- Use Direct REST for Describe, subtype/identity/current-state reads,
  relationship and dependency lookups, and post-load verification.
- Category, learning, membership, contribution, skills, moderation, media, and
  related-material mutations are Direct REST exceptions only when live Data
  Loader metadata does not expose that exact operation and a current returned
  REST link confirms it. Never fall back automatically.
- Block any mutation without a supported loader operation or a listed,
  target-confirmed exception.

## Supported Scope

- Create an Active Topic from a user-provided title; retrieve or update an
  existing Topic by ID, number, or uniquely resolved title.
- Propose an optional summary generated only from the user-supplied title when
  Generate is enabled and the user permits it. Keep generated text editable
  and visibly generated.
- Maintain target-supported visibility, featured dates, branding, trailer,
  conversation settings, related materials, DFF values, and other confirmed
  child information.
- Maintain Category relationships only through the target-confirmed
  Category/Topic relationship capability. A Topic can remain standalone.
- Add or remove supported self-paced learning, courses, and learning paths,
  including association-level featured dates. Existing Official and Self-service
  Communities are additional Topic child targets through the shared
  [association workflow](../references/association-workflow.md#target-format-and-hierarchy-contract).
  Events remain blocked by the unresolved server contract in the source review.
- Maintain supported membership, manager safety, pending requests, member
  types, criteria or groups, reconciliation, and member contributions.
- Maintain post-create skills and qualifications and perform rating or comment
  moderation only when the applicable capability and privilege are confirmed.
- Process interactive and multi-row requests with stable parent and child row
  identifiers, dependency ordering, independent outcomes, and exact readback.

Draft creation, deactivate, reactivate, and Topic deletion are outside the
current 26C story. Block them with a scoped next step even though the generic
REST root advertises DELETE. Never add a Category as catalog learning, a Topic
as its own child, a duplicate relationship, or a cyclic parent-child graph.

## Source and Route Contract

The approved taxonomy and Learning baseline map Topics to the confirmed BC
REST root `/learningCommunities` and the Product UI route
`redwood/learning-catalog/main/manage-catalog-organization`. The generator
business-object value is `learningCommunities`; its presence does not prove
Data Loader registration in the selected environment.

The user-supplied target Describe identifies `learningCommunities` as a
BusinessObject with 22 resource nodes, 420 attributes, 36 LOV-decorated
attributes, and 359 queryable attributes. It confirms collection GET/POST,
item GET/PATCH/DELETE,
`learningItemType` default `ORA_COMMUNITY`, a runtime-LOV
`learningItemSubType`, status and visibility fields, featured dates,
`allowMemberUploads`, and child surfaces for catalog items, user access,
membership criteria, media, DFFs, forums, ratings, related materials,
translations, summary, rich media, and where-used evidence. Its generic
"Learning Topics" labels do not establish the Topic subtype. Resolve the
exact subtype and all lookup-backed values from the current target.

The Describe supplies no ETag or `If-Match` contract. A normalized
current-state fingerprint detects stale evidence for approval purposes but is
not atomic concurrency control.

The Describe does not prove write routes for Category relationships, skills
and qualifications, every membership-group operation, or rating deletion.
Those operations are request-scoped runtime dependencies: use a current
registered capability when available and otherwise block only the affected
operation. Do not construct a substitute request from a similarly named child
or from UI behavior.

## Related Setup and Profile Options

Use `core.fusion-api.apps-common.profile-options`, the Application Profile
Option Foundation capability, to read the current effective value and scope of
every applicable option before proposal or execution.

- `ORA_WLF_CATG_TOP_REDWOOD_ENABLED` applies when Topic Redwood/UI readiness is separately requested. Require the Site value `Y`; after it is confirmed or changed,
  validate the intended role's Category/Topic privileges and HCM data-role
  access.
- `ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD` applies only when the unified
  Redwood catalog listing or CAP-based administration is used. For that
  trigger, require the applicable Catalog Administration Profiles to exist and
  be validated through the integrated CAP read workflow before using or setting
  the Site value `Y`. This skill blocks on missing CAP evidence, delegates
  supported reads to the integrated CAP child, and never creates CAPs implicitly.
- `ORA_WLF_SS_CATALOG_SEARCH_MODE` applies only when Topic catalog-search
  behavior is being designed or tuned. Ask whether the user wants broader
  recall, balanced matching, or tighter precision; preserve the current value
  unless an exact change is approved, and test representative searches after
  the change.

Record an already-correct applicable option as a satisfied dependency and omit
it from the user dialog. Include every proposed option change, its Site scope,
trigger, prerequisite evidence, and current and proposed values in the exact
approval payload; route only the approved change through the foundation
capability and read it back before continuing.

## Read Order

1. `ora-resource/ora_input_validation.md`
2. `ora-resource/ora_dependency_readiness.md`
3. `ora-resource/ora_reference_lookups.md`
4. `ora-resource/ora_defaulting_rules.md`
5. `ora-resource/ora_design_enforcement.md`
6. `ora-resource/ora_error_handling.md`
7. `ora-resource/ora_rule_registry.json`

## Workflow

1. Normalize the requested operation, exact target environment, one or many
   Topic rows, stable child rows, requested parent and child changes, and
   whether unified catalog listing/CAP administration or search design makes a
   conditional profile option relevant.
2. Validate shape and minimum identity. Create requires a nonblank,
   user-provided title; an existing action requires an ID, number, or title.
3. Use the Application Profile Option Foundation capability to read current
   effective values before proposal or execution. For separately requested UI readiness evaluate
   `ORA_WLF_CATG_TOP_REDWOOD_ENABLED`; evaluate
   `ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD` and
   `ORA_WLF_SS_CATALOG_SEARCH_MODE` only when their documented triggers apply.
4. Record already-correct applicable options as satisfied and omit them from
   the user dialog. Put every proposed option change in the exact approval
   payload and read it back. Block the triggered Single Catalog Listing
   dependency until the integrated CAP read workflow has validated the
   applicable CAPs, even when the option value is already correct; never invent
   or execute CAP setup here.
5. Confirm manage privilege, manager scope or all-items scope, HCM data-role
   access, route support, Topic subtype, status, visibility, required DFFs, and
   operation-specific capabilities through read-only target evidence.
6. Resolve every Category, learning item, person, criteria source, skill,
   qualification, rating, asset, and related-material reference. Require one
   accessible result of the allowed subtype and retain its technical ID.
7. Validate featured dates, association dates, duplicates, manager count,
   contribution or moderation privilege, relationship ordering, and the full
   batch graph. Mark blocked child rows without silently dropping them.
8. Produce an immutable, versioned proposal containing exact IDs and codes,
   applicable profile-option decisions or changes, generated and defaulted
   values, warnings, effects, standalone behavior, parent-first ordering,
   included and excluded rows, and a current-state fingerprint.
9. Complete parent, manager-set, relationship and final-artifact validation
   before Data Loader's one exact approval. Direct REST exceptions keep immediate
   pre-write checks. Changed intent requires a new preview and exact approval.
10. Submit each approved parent create or update once through
    `core.data-loader`. Create and read back the Active parent first, then use
    only a Route Summary exception for an unsupported eligible child operation
    in dependency order. Read back attempted results through automatically selected post-load
    verification; parent-dependent child work waits for that verified identity.
11. Preserve independent successes. Report partial configuration, asynchronous
    status, row-level failures, and safe next actions without automatically
    retrying a write or rolling back unrelated rows.

## CSV and Data Loader Boundary

The effective catalog does not advertise native CSV export/import. Multi-row
files are intake for individually validated Data Loader records and do not
create native task-level CSV support. Do not route task export to
`shared.setup-export.task-level-export`. Route registration discovery, sample
generation, source mapping, immutable artifact validation, approval, upload,
and initiation through `core.data-loader` for `learningCommunities`. Missing or
ambiguous registration blocks mutation while read-only REST planning may
continue.

## Batch Contract

- Assign stable IDs to every Topic row and each Category, Learning,
  membership, skill, media, or moderation child row.
- Classify rows as Valid, Blocked, Warning, or No-op/duplicate. A blocked child
  is corrected or explicitly excluded before a revised proposal is approved.
- Validate parent and child rows independently. An inaccessible Category can
  be excluded so an otherwise valid Topic remains standalone.
- Reject self-reference, duplicate edges, cycles, and references to failed
  parent rows before approval.
- Execute approved valid parents before their children. A child failure does
  not conceal or roll back unrelated parent or row successes.
- Return persisted Topic IDs and numbers plus per-child readback and process
  status. Never summarize a criteria or group row as proof that all people
  processed successfully.

## Approval, Retry, and Diagnostics

Approval is bound to the exact environment, operation, Topic create key or
persisted identity, selected rows, relationship effects, target-resolved codes,
immutable artifacts, and preview fingerprint. Changing any bound value
requires a new proposal and approval.

Refresh cache-managed authentication once for a 401 or 403. Never replace an
explicit token and never automatically retry POST, PATCH, DELETE, upload,
moderation, or group actions. After an uncertain outcome, reconcile through a
safe read before offering a new action. Return the failure class, affected row,
rule, sanitized evidence, verified side effects, and one safe next step without
exposing credentials, opaque identifiers, or full response bodies.

Redact credentials, bearer tokens, authorization headers, opaque identifiers,
and full request and response bodies from diagnostics and durable artifacts in
accordance with `governance/error-handling-guidelines.md`.

## Preflight and Failure Handling

Preflight confirms environment, operation, identity, all applicable
profile-option reads, conditional CAP readiness, approved option changes and
readbacks, privileges and HCM data-role access, scope, route support, subtype,
lookup-backed values, required DFFs, reference resolution, manager safety,
graph validity, current-state fingerprint, exact preview, and fresh approval
before any side effect.

Classify failures as input validation, metadata or capability mismatch,
authentication, authorization, transport or environment, Fusion API, upload,
process timeout, process failed, artifact persistence, stale state, or approval
blocker. Optional child failures remain separate from a successfully verified
parent. Unproven write contracts remain explicit runtime blockers, never
invented payloads or silently omitted steps.

## Coverage and Approval Ownership

See behavior traceability and contract backlog
for requirement ownership, acceptance coverage, recorded contract evidence,
and unresolved operations. Business rules use task behavior contract, updated
2026-09-24 06:19:26; earlier Describe dates remain wire-evidence provenance.
Offline authoring and test results are not live certification.

Before proposal, evaluate the task's applicable profile dependencies and CAP
readiness through their declared owners. A reference read proves only the
returned facts; it does not prove contributor privileges or learner access.

For Data Loader actions, the exact-artifact approval collected by
core.data-loader is authoritative. The task prepares the preview and consumes
that approval once; it must not add a second approval for the same load. A
different profile-value change, Direct REST exception, or learner-assignment
reconciliation still needs its own exact operation approval at its owner.
Changed rows, artifacts, targets, or evidence invalidate the affected approval.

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

Existing Self-paced Learning targets include Document/PDF and other formats
returned by their owner API. New Community plus Self-paced Learning requests use
disclosed parent-first staging; single-DAT nested creation remains unqualified.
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
