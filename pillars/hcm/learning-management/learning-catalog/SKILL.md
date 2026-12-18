---
skill_id: "hcm.learning-management.learning-catalog"
name: "Learning Catalog Implementation Guidance"
description: "Routes all seven current-release Learning Catalog tasks and the existing Catalog Administration Profiles capability through operation-specific readiness and approval checks."
layer: "pillar"
pillar: "HCM"
offering: "Learning Management"
functional_area: "Learning Catalog"
functional_area_code: "ORA_LEARNING_CATALOG"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "HCM learning management pillar team"
version: "1.14.5"
inputs:
  - "operation_scope"
  - "preflight_evidence"
  - "implementation_objective"
  - "project_context"
  - "learning_catalog_scope"
  - "learning_catalog_requirements"
  - "requested_operation"
  - "target_environment"
  - "current_state_evidence"
  - "execution_intent"
  - "approval"
outputs:
  - "source_backed_readiness"
  - "functional_area_setup_plan"
  - "configuration_guidance"
  - "validation_checkpoints"
  - "dependency_readiness"
  - "change_preview"
  - "execution_authorization"
  - "execution_result"
  - "post_action_verification"
  - "skill_run_record"
  - "token_usage_record"
  - "catalog_structure_recommendation"
depends_on:
  - "shared.baseline-assessment.topology-manager.environment-info"
  - "shared.implementation-planning.offering-task-map-builder"
  - "shared.implementation-planning.task-dependency-resolver"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.fusion-api.rest-api-client"
  - "core.fusion-api.apps-common.profile-options"
  - "core.fusion-api.apps-common.lookups"
  - "core.fusion-api.apps-common.value-sets"
  - "core.fusion-api.apps-common.descriptive-flexfields"
  - "hcm.hcm-security.hcm-security-profile"
  - "hcm.hcm-security.hcm-data-role"
  - "hcm.hcm-tool.questionnaire"
  - "core.fusion-ai.workflow-agent-invoker"
uses_core:
  - "core.runbook"
  - "core.project-mgmt.project-workspace-initializer"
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
  - "design_decisions"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "setup_task_sequence"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-catalog/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-catalog/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/learning-catalog/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "CUSTOM_SELF_PACED_LEARNING"
  - "CUSTOM_EVENTS"
  - "CUSTOM_COURSES"
  - "CUSTOM_LEARNING_PATHS"
  - "CUSTOM_OFFICIAL_COMMUNITIES"
  - "CUSTOM_CATEGORIES"
  - "CUSTOM_TOPICS"
  - "CUSTOM_MANAGE_CATALOG_ADMINISTRATION_PROFILES"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "26.10 or newer"
side_effects:
  - "After task validation, an immutable preview, and fresh explicit approval, a child skill may submit one supported Learning Catalog mutation to the exact target environment."
required_privileges:
  - "Authenticated access to the selected Data Loader BC REST business object through core.data-loader"
  - "Read-only access to the applicable Learning Catalog REST resources for Describe, preflight, and verification"
  - "Write access to an explicitly documented Direct REST exception when the selected task and operation require one"
  - "Product privileges required for the selected Learning Catalog operation"
---

# Learning Catalog Implementation Guidance

When this skill uses Core workbook parsing or Data Loader, select the
[Learning parser/session adapter](../learning-management-common/references/interactive-import.md#learning-parser-transport).
Retain the task's declared execution route and approval gates.

## FA pod release support

Supported pod release: **26.10 or newer**. Before pod-specific routing, setup
guidance or live work, apply [Learning REST/release support](../learning-management-common/references/pod-release-support.md).
Use the Environment Information skill for `releaseVersion` and `releaseName`;
compare the selected REST resources with the canonical map. Local explanations
and source preparation may continue without a pod lookup, with support unverified.
Release eligibility does not waive this skill's operation, privilege or approval checks.

Apply [combined setup and ESS approval](../learning-management-common/references/ess-follow-up-approval.md) to this skill’s declared one-time follow-ups. Include exact jobs in the final preview and continue automatically under that approval; honor setup-only and stop requests.

## Community Run Book planning

For a generic community project or CRUD Run Book request in HCM Learning, use
[the community Run Book scope default](references/runbook-handoff.md#community-run-book-scope-default):
include Official Communities, Topics and Categories as separate tasks without a
subtype question. Preserve explicit narrower scope. Apply the shared template
presentation gate in the same response. This planning default does not choose
the subtype of a concrete record to create or update.

## Transport and pre-import checks

Read [Learning transport recovery and import checks](../learning-management-common/references/transport-and-import-checks.md) before
login, live lookup or import preparation, including direct invocation.
For import/upload, use the [live Learning Data Loader route](../learning-management-common/references/interactive-import.md);
it supersedes retired file-based handoff submission stages in this area. Courses
select the [Course session adapter](manage-courses/references/session-workflow.md),
which delegates execution to Core and retains Course-specific business validation.
Do not export solely for duplicate detection. Optional duplicate hints
are bounded and nonblocking; required identity and create-only guards
retain their task contracts. Use the same guidance for proxy recovery
and evidence-based post-import outcome reporting. After an accepted load, follow
[automatic Data Loader monitoring](../learning-management-common/references/data-loader-monitoring.md):
check every 30 seconds for up to 30 minutes, announce how to stop, and require
no extra status prompt. Honor an explicit submit-only instruction.

## Purpose

Orchestrates the current-release Learning Catalog setup scope under Learning
Management. The offering-level
[delivery coverage](../learning-management-common/references/delivery-coverage.md) controls which tasks may
be offered. It routes each execution request to its task-local skill; Run Book
planning may include multiple tasks. It never
treats a functional-area plan, prior approval, or batch approval as
authorization for a Fusion mutation.

## When to Use

Use for currently delivered Learning Catalog setup involving Catalog
Administration Profiles, Self-Paced Learning, Events, Courses, Learning Paths,
Official Communities, Categories or Topics. Route by the primary
object: a course that references a CAP stays with Courses; a request to change
that profile belongs to CAP. Learner enrollment and security role grants are
not CAP operations; return to the implementation router for them. Access Groups
remain outside this release. Block only an unsupported operation, preserving
independently verified parent or child work and reporting partial outcomes.

For a request to design or restructure a catalog, read the
[catalog structure advisor](references/catalog-structure-advisor.md). Keep this
advisory route separate from object creation. It may recommend Events and
Learning Paths as part of the target design. A recommendation does not establish
live readiness; the selected task must pass its own operation-specific checks.

## Setup Tasks

1. [Manage Self-Paced Learning](manage-self-paced-learning/SKILL.md)
   (`CUSTOM_SELF_PACED_LEARNING`, `learningSelfPacedItems`, `learningItemAudiences`)
2. [Manage Events](manage-events/SKILL.md)
   (`CUSTOM_EVENTS`, `learningEvents`)
3. [Manage Courses](manage-courses/SKILL.md)
   (`CUSTOM_COURSES`, `learningCourses`)
4. [Manage Learning Paths](manage-learning-paths/SKILL.md)
   (`CUSTOM_LEARNING_PATHS`, `learningPaths`)
5. [Manage Official Communities](manage-official-communities/SKILL.md)
   (`CUSTOM_OFFICIAL_COMMUNITIES`, `learningCommunities`)
6. [Manage Categories](manage-categories/SKILL.md)
   (`CUSTOM_CATEGORIES`, `learningCommunities`)
7. [Manage Topics](manage-topics/SKILL.md)
   (`CUSTOM_TOPICS`, `learningCommunities`)
8. [Manage Catalog Administration Profiles](manage-catalog-administration-profiles/SKILL.md)
   (`CUSTOM_MANAGE_CATALOG_ADMINISTRATION_PROFILES`, `learningCatalogProfiles`)

The list above preserves the complete authored task structure; it is not the
customer-facing delivery list. Current delivery status is:

| Task | Delivery status |
| --- | --- |
| Manage Catalog Administration Profiles | Available |
| Manage Self-Paced Learning | Available |
| Manage Courses | Available |
| Manage Events | Available |
| Manage Learning Paths | Available |
| Manage Official Communities | Available |
| Manage Categories | Available |
| Manage Topics | Available |

All seven tasks are in the approved current-release scope. Availability permits
planning and routed execution of verified features; it does not certify every
operation on every environment. Use the [REST and registration reconciliation](references/rest-registration-contract.md)
before mapping supplied workbooks. Preserve each task's requirements restrictions even
when Describe advertises broader actions. CAP retains its existing contract.

## Data Loader BC REST Route Policy

For Run Book planning and task execution, first read the
[Run Book handoff contract](references/runbook-handoff.md). It defines Oracle
Run Book intent, separate task identity for shared registrations, preapproval
validation timing and the boundary between load initiation and verification.
Pass execution blockers into the plan without treating them as a reason to
generate a document or as proof that Run Book creation itself is unavailable.

The approved taxonomy and each child manifest select **Data Loader BC REST**.
`dataloader_import_mode: REST` and `businessObject` identify the registered
Data Loader business object; they do not authorize a caller to bypass
`core.data-loader` and invoke the similarly named Fusion REST collection.

- Route supported create and update mutations through `core.data-loader`.
- Before preparing a mutation, require one exact live Data Loader registration,
  its current template and component attributes, and operation support for the
  selected business object. A raw REST Describe is not registration evidence.
- Use Direct REST for Describe, duplicate/current-state reads, dependency
  lookups, and post-load readback.
- A Direct REST mutation is allowed only when the child skill names that exact
  operation as an exception and live Data Loader metadata proves the operation
  is unavailable. Never fall back automatically.
- If neither a supported Data Loader operation nor a documented exception is
  available, return an operation-scoped blocker without constructing or
  submitting a substitute request.

The route labels are:

| Task | Data Loader Business Object |
|---|---|
| Self-Paced Learning | learningSelfPacedItems |
| Events | learningEvents |
| Courses | learningCourses |
| Learning Paths | learningPaths |
| Official Communities | learningCommunities |
| Categories | learningCommunities |
| Topics | learningCommunities |

## Source Authority

Customer execution uses the packaged guidance and declared target-pod checks.
Private authoring links and product-source checkouts are not prerequisites.
For a missing target permission or registration, report the exact failed check
and required administrator action; do not request access to authoring systems.

Use these sources in order:

1. The offering-level [delivery coverage](../learning-management-common/references/delivery-coverage.md)
   for the capabilities that may be offered now.
2. The effective Learning taxonomy for canonical functional-area and task
   identity. Catalog membership does not establish delivery availability.
3. Current public Oracle Fusion Cloud documentation for supported product and
   REST behavior.
4. The selected child skill's packaged validation, dependency, defaulting,
   design and error-handling contracts.
5. Current target-environment Describe metadata, Data Loader registration,
   live LOVs, DFF metadata, privileges and current-state evidence.

When sources conflict, stop and record the conflict. A taxonomy resource name
does not prove Data Loader registration. Describe evidence establishes the
wire contract only for its identified preproduction target; it does not make
target-specific Courses or Learning Paths behavior publicly portable. No
payload advertises ETag or `If-Match`, so do not claim atomic concurrency.

## Routing and Behavior

Apply the selected child's packaged behavior and operation boundaries. CAP uses
its own task contract. Do not transfer a rule or supported operation between
sibling tasks merely because they share a REST root.

Route by the requested primary object. A request spanning tasks produces one
task-local plan per object; the parent does not encode cross-task mutation
order. Each child loads its compiled `ora-resource/ora_rule_registry.json`
before evaluating readiness.

- Self-Paced Learning covers required-input failure, supported URL and
  evidence-gated binary creation, row-scoped invalid-content or processing
  failures, private publish
  with catalog-administration-profile and audience checks, content replacement,
  lifecycle and deletion safety, mixed-row batches, stale approval, and
  no-input demonstration generation defaulting to ten records and honoring
  positive explicit counts.
- For starter or demonstration proposals limited to currently available
  Self-Paced Learning and Courses, the owning child may propose public
  visibility and one verified usable system-default CAP when its contract
  permits them. Show those defaults before mutation and retain exact validation,
  approval and readback. Do not require a custom CAP merely to draft starter
  data, and do not extend this shortcut to unqualified object types.
- Events covers missing identity, valid single- or multi-activity creation and
  activation, schedule/resource/capacity errors, enrolled-event rescheduling,
  lifecycle requests, duplicate-to-Draft, mixed-row CSV, and stale resource or
  event state. Finalize and parent deletion remain unsupported by the REST
  contract even when the requested business scope includes them.
- Courses covers missing identity, Draft creation, child eligibility,
  activation readiness, assignment-safe default or child updates, copy and
  retirement, mixed-row upload, and stale relationship evidence. Parent and
  activity deletion remain unsupported.
- Learning Paths covers required identity and structure, valid multi-section
  paths, membership and cycle errors, activation readiness, assignment-safe
  structural updates, renewal and validity, grouped-graph batches, and stale
  path or child state. Copy remains unsupported.
- Official Communities covers Active creation, retrieval and update, catalog
  learning, membership and groups, assignment profiles, contributions,
  skills and qualifications, moderation, media, related materials, DFFs, and
  translations. Tenant summary rules and every capability are runtime gates.
- Categories covers Active creation, retrieval and update, Topic
  relationships and relationship featured dates, membership and groups,
  branding, DFFs, and supported child data. Direct learning, skills,
  contributions, and self-service conversations remain outside this task.
- Topics covers Active creation, retrieval and update, Category and catalog
  learning relationships, membership and groups, contributions, skills and
  qualifications, moderation, media, related materials, and DFFs. A Topic may
  remain standalone; self-reference and relationship cycles are blocked.
- Catalog Administration Profiles covers proposals, exact lookup, listing,
  evidence-gated root creation, and sparse name/description/visibility updates.
  Use its declared shared GET, Data Loader, or shared REST update workflow;
  the parent does not substitute a generic client. Contributor mutations,
  status/lifecycle writes, defaults, certificates, and explicit reconciliation
  remain blocked by the child contract.

## Dependency Readiness

Before detailed business intake for an available task, render the applicable
checks through the concise
[foundation readiness summary](references/foundation-readiness-summary.md).
Show only findings that require attention or establish an important
prerequisite unless the user asks for the complete inventory. Empty, denied or
ambiguous reads are Unverified, never proof that configuration is missing.

For the first seven tasks, first apply the [early preflight contract](references/preflight-contract.md)
and the selected task's access/foundation contracts immediately after intent
normalization. Unknown functional access may remain in an initial proposal, but blocks
execution-ready approval. Loader access alone may use the disclosed assessed
compatibility policy after its required identity and metadata reads; write
grants remain unverified and all other gates remain in force. Run declared owner reads before requesting technical
evidence. A compiled ready graph is not a completed live check. CAP's separate
runtime policy remains unchanged.

- Resolve field-specific lifecycle values through the exact live LOV routes
  exposed by Describe; never invent enabled values.
- Resolve an HCM list read-only through `hcmLists` by `ListId` or `findByWord`
  with `Subscriber` and `ObjectName`. Require exactly one active result with a
  compatible returned scope. This proves identity and active state only; it
  does not authorize a Learning Catalog association write.
- Resolve Event course, supplier, instructor, classroom, and provider-account
  references through their exact target finders. Use schedule-aware
  availability and capacity evidence. Ad hoc resources and an opaque or
  indeterminate `validateProviderUser` result block only requests that need
  them; they are not blanket Event readiness failures.
- Resolve Course default instructors and type-routed facilitators through
  `learningInstructors`, `learningTrainingSuppliers`, and live
  `ORA_WLF_FACILITATOR_TYPE` values. New-child eligibility and
  course-versus-path exclusivity block only requests that add or change those
  relationships.
- Learning Path new-activity eligibility blocks only requests that add or
  replace activities. Existing membership and read-only operations continue
  when their own evidence is complete.
- Self-Paced owner/coordinator and language-label resolution are request-scoped
  gates when the caller supplies labels rather than accepted technical values.
- The raw payloads confirm `WLF_LEARNING_ITEM` for the seven catalog-item and
  community task routes and
  `WLF_LI_SPECIALIZATION` for Learning Paths. Exact target DFF segments and
  values still require live metadata.
- Before proposal or execution, use the Application Profile Option Foundation
  dependency to read current effective values. Show and propose only profile
  options whose task behavior contract trigger applies and whose current value needs a user
  decision or change; record already-correct values as satisfied and omit them
  from the user dialog. Include every proposed profile change in the exact
  approval payload and read it back after execution.
- When an object is managed through the unified Redwood catalog listing or
  Catalog Administration Profile (CAP)-based administration,
  `ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD` is a conditional gate. The
  applicable CAP must already exist and validate through its separately scoped
  owner before this package can propose Site=`Y`; afterward, verify access with
  the intended object or catalog administrator. A non-CAP catalog request does
  not implicitly create or modify the profile; route an explicit CAP operation
  to the integrated CAP child.
- For Official Communities in scope, runtime-discover
  `ORA_WLF_COMMUNITIES_REDWOOD_ENABLED`; do not hard-code or propose it when
  the target does not expose the control, and verify both the effective value
  and community-management surface when it is present. For Categories and
  Topics with separately requested Redwood/UI readiness, require Site=`Y` for `ORA_WLF_CATG_TOP_REDWOOD_ENABLED`, then verify
  the applicable privilege and HCM data-role access for the intended role.
- When catalog search behavior is explicitly designed or tuned,
  `ORA_WLF_SS_CATALOG_SEARCH_MODE` is a conditional gate. Ask whether broader
  recall, balanced matching, or tighter precision is intended, preserve the
  current value unless a change is explicitly approved, and test
  representative searches after an approved change.
- Also require the applicable manage privilege and manager-scoped or all-items
  access for the selected object.
- Resolve the exact `learningItemSubType`, status, visibility, and tenant DFF
  values before preview. The shared endpoint's generic "Learning Topics"
  labels and `ORA_COMMUNITY` item-type default do not prove a task subtype.
- Visual Builder/Redwood availability and HCM Filtered Lists are manual
  provider gates. Do not invent dependency skill IDs for them. HCM Data Role
  readiness is represented by `hcm.hcm-security.hcm-data-role`.
- The supplied Describe confirms catalog-item, user-access, membership-
  criteria, asset, content, DFF, forum, rating, related-material, translation,
  summary, rich-media, and where-used surfaces. Assignment, skills and
  qualifications, every group action, rating deletion, and Category-Topic
  writes require a current registered capability; block only the affected
  operation when no supported route is available.

## Execution Contract

CAP delegates operation readiness and execution to its child workflow. Read/list
readiness never grants write readiness. Parent dependencies are request-scoped:
do not add HCM lists, questionnaires, or the other tasks' object prerequisites
to CAP. Its declared business-skill dependencies remain empty, while its shared
technical prerequisites still apply. A CAP association in another task does
not authorize creating or modifying the profile itself.

For CAP Data Loader operations, use core.data-loader's authoritative exact-load
approval once, including the child's supported aggregate approval bound to every
member. This is not blanket parent-level batch approval. For its non-import
REST updates, obtain fresh exact-payload approval at the child's declared step.
Do not impose another parent approval on an already approved loader task action.
The numbered mutation sequence below retains the other seven tasks' contract;
CAP follows its linked child contract and reports loader completion separately
from CAP processing and independent readback.

1. Normalize the requested task, operation, exact target environment, and
   request row or grouped object.
2. Route to exactly one child and evaluate its compiled task graph.
3. Resolve the exact Data Loader business-object registration, current
   template, component attributes, supported operations, identity, current
   state, request-scoped dependencies, privileges, and target capability with
   read-only operations.
4. Produce a sanitized preview and fingerprint covering the environment,
   identity, operation, business effect, and immutable request or artifact.
5. Obtain fresh explicit approval bound to that fingerprint. In a multi-row
   request, approval and execution readiness remain row- or group-scoped.
6. Submit each approved supported create or update once through
   `core.data-loader`. Use a child-declared Direct REST mutation exception only
   after its operation-specific Data Loader support check fails closed and the
   exception has its own exact preview and approval. Never automatically retry
   POST, PATCH, DELETE, import, upload, or action calls.
7. Report accepted Data Loader initiation separately from processing and verification.
   Automatically monitor the accepted import under the Learning monitoring
   contract, including Course sessions, unless submit-only was requested.
   Add no second loader approval.
8. After terminal load processing, use declared readback and compare with the
   approved preview unless monitoring was stopped or submit-only was requested.
   Existing Direct REST exceptions keep their own checks.

An unresolved required value, ambiguous identity, stale preview, changed
artifact, failed dependency, or unavailable registration returns a bounded
`MISSING` or `FAILED` result without mutating the affected request. One invalid
row never authorizes dropping, rewriting, or silently executing another row.

## Deferred Scope

- Manage Access Groups uses the `learningAccessGroups` release requirement in
  the canonical REST/release map. Derive pod eligibility and report the missing
  owning task contract separately; do not invent an executor.
- Catalog Administration Profiles is now routed to its integrated nested child;
  its unsupported operations remain deferred, not enabled by this integration.
- The optional Learning Catalog Assistant
  (`ORA_HCM_LEARNING_CATALOG_MANAGEMENT_ASSISTANT`) remains non-executable until
  its provider contract and configuration readiness are confirmed.

## Diagnostics and Recovery

Preflight checks confirm the environment, task, operation, identity,
privilege, current state, request-scoped dependencies, target capability,
registry readiness, preview fingerprint, and approval before a side effect.

Classify failures as input validation, catalog or metadata mismatch,
authentication, authorization, transport or environment, Fusion API, process
timeout, process failed, artifact persistence, or approval blocker. Refresh a
cache-managed token once for a 401 or 403; do not replace an explicit token.
Never replay an uncertain write. Reconcile first with a safe read, redact
credentials and payload bodies, and persist durable diagnostics only inside
the selected project workspace.

## Capability Boundary

Use the delivery contract and the selected task's runtime rules before
assessing coverage. Self-Paced Learning, Events, Courses, Learning Paths,
Official Communities, Categories and Topics retain separate operation
boundaries; CAP retains its own contract. Development traceability and offline
test results are not runtime guidance or current target certification.

The first four tasks now own the complete applicable profile-option rules,
including migration and assignment-management prerequisites. Communities and
Topics delegate supported CAP reads to the integrated CAP workflow; they do
not perform CAP writes or infer contributor authorization from readable CAPs.
Learner audience eligibility is a separate requirement from CAP visibility.

For all six changed tasks, core.data-loader owns exact-artifact approval once.
The parent's preview/approval sequence delegates that step to the loader for
its actions and must not add a duplicate prompt. Profile changes, Direct REST
exceptions and supported reconciliation actions retain their owner-specific
exact approvals. Post-write readback is not learner-assignment reconciliation.
No live validation is claimed by the offline alignment.

## Community creation intent

Route Official Community to Official Communities, Topic/Topic Community to Topics, and Category/Category Community to Categories. Extract type from the requested action, never the title. For concrete record creation, generic community or conflicting type requires clarification; Run Book planning uses the separate three-task default above. Use the [shared create resolver](references/community-create-contract.md), active Run Book and retained inputs; never ask users for lookup codes.

## Course parent-only identity recovery

Route one Draft/Public Course with a generated or custom number and no activities through the
[Course parent-only contract](manage-courses/references/parent-only-create.md).
Its mandatory preapproval title baseline, final artifact checks and separate
load/identity/field verification use Catalog helpers and existing core services.

## Course field maintenance and independent batches

Follow [Course field updates](manage-courses/references/field-update.md) for one existing Draft/Active Public Course with complete field-specific impact evidence.
Catalog foundations collect `field_update_snapshot`; Course handoff validates one
sparse PATCH from Core’s captured input and Core’s live-session approval remains authoritative.
On requested Course verification use `course_readback` with the versioned submission for separate load, identity,
changed-field and unchanged-field results. Offline implementation is not live
acceptance. Association and activation remain separately scoped; languages and
DFF serialization are outside the scalar writer.

Course-specific extensions and their remaining owner dependencies are recorded in
[the Course capability matrix](manage-courses/references/capability-matrix.md).
Multiple Course creates, field updates or activations use [one combined approval per operation](manage-courses/references/batch-and-monitoring.md);
this does not change sibling task behavior or Data Loader approval ownership.


## Self-Paced Learning execution evidence

The SPL child now requires request-bound current-state and exact-artifact
checks for Draft creation, separate activation and sparse Draft/Active
maintenance. Use its [state and verification contract](manage-self-paced-learning/references/state-and-verification.md)
and [remaining qualification blockers](manage-self-paced-learning/references/current-execution.md).
Loader success and Active flags do not establish catalog processing completion.
SPL validates enrollment mode with publication/enrollment dates; independent
enrollment windows require a qualified Specific date range mode. Inconclusive
title searches never establish absence. Item persistence, title visibility and
attributable catalog processing are reported separately; a successful search
index ingestion job does not prove item processing.
Automatic bounded monitoring and durable per-row receipts preserve partial
success and uncertain submissions without replay. Core approval ownership and
other child-skill execution contracts are unchanged.

SPL specialist title discovery and published-key validation follow its
[state and verification contract](manage-self-paced-learning/references/state-and-verification.md).
The bounded index adapter is SPL-owned and does not change sibling search routes.

## SPL fixed execution compatibility

For SPL only, follow [the fixed execution contract](manage-self-paced-learning/references/fixed-execution.md).
The captured-input adapter, source-freeze checks and loader/ESS monitor do not
grant approval. SPL contract 4 binds Core's retained session receipt to its
original independent baseline without saved approval snapshots or fake archive
hashes. Failure settlement can use an explicitly complete operator request
inventory corroborated by fresh individual Core reads; its provenance remains
separate from a Core-discovered hierarchy. The SPL evidence store shares unchanged
metadata without extending observation expiry or changing validation fingerprints.
Other
child skills retain their own execution and approval contracts.

## SPL registration and intake release

Self-paced learning uses the [requirements v14 business-intake and registration contract](manage-self-paced-learning/references/intake-and-registration.md).
The business workbook is separate from Core loader input. New published import-key
registrations require complete semantic qualification; historical receipts retain
their original contract. This adds no execution capability to sibling tasks.

## Dependency ownership and audit names

The HCM dependency audit uses the names in the first column. Resolve them to
the current owners below; legacy names are not additional executable skills.
Only dependencies required by the selected, supported operation apply. Provider
availability alone does not establish a supported Learning operation.

| Audit dependency name | Current owner | Use and boundary |
| --- | --- | --- |
| `core.fusion-api.apps-common.profile-options` | [core.fusion-api.apps-common.profile-options](../../../../core/fusion-api/apps-common/profile-options/SKILL.md) | Profile definitions and values; only when the selected task requires them. |
| `core.fusion-api.apps-common.profile-options.lookup` | [core.fusion-api.apps-common.lookups](../../../../core/fusion-api/apps-common/lookups/SKILL.md) | Legacy audit name; lookups are a sibling of profile-options. |
| `core.fusion-api.apps-common.profile-options.value-sets` | [core.fusion-api.apps-common.value-sets](../../../../core/fusion-api/apps-common/value-sets/SKILL.md) | Legacy audit name; value sets are a sibling of profile-options. |
| `core.fusion-api.apps-common.profile-options.descriptive-flex` | [core.fusion-api.apps-common.descriptive-flexfields](../../../../core/fusion-api/apps-common/descriptive-flexfields/SKILL.md) | Legacy audit name; use the descriptive flexfields owner. |
| `hcm.hcm-tool.questionnaire` | [hcm.hcm-tool.questionnaire](../../hcm-tool/questionnaire/SKILL.md) | Questionnaire design belongs to HCM Tool; this reference does not enable unsupported Learning content types. |
| `hcm.hcm-tool.hcm-filtered-lists` | Unavailable provider | No matching skill exists in this repository. Filtered-list setup remains blocked pending its HCM Tool owner; do not substitute person lookup, security profiles or a generic REST call. |
