---
skill_id: "hcm.learning-management.recommendations.manage-recommendation-profiles"
name: "Manage Recommendation Profiles Setup Task Guidance"
description: "Assess administrator recommendation profile creation inputs locally for specific resources, automatic resources and objectives. Individual withdrawal planning has a separate protected-action contract; supported creation is released through Core Data Loader with operation-specific gates."
layer: "pillar"
pillar: "HCM"
offering: "Learning Management"
functional_area: "Recommendations"
functional_area_code: "ORA_RECOMMENDATIONS"
task_code: "CUSTOM_MANAGE_RECOMMENDATION_PROFILES"
task_name: "Manage Recommendation Profiles"
parent_skill_id: "hcm.learning-management.recommendations"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "REST"
businessObject: "wlfRecommendationProfiles"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "HCM learning management pillar team"
version: "0.2.5"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "normalized_recommendation_request"
  - "optional_conversational_text_source"
  - "current_target_and_dependency_evidence"
  - "optional_owner_search_control_configuration_for_diagnostics"
  - "objective_summary_history_scope_and_optional_request_ids"
  - "existing_processing_evidence_scope"
  - "optional_trusted_work_ticket_target_context_provider"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "local_intake_assessment"
  - "unresolved_reference_checks"
  - "request_bound_catalog_identity_evidence_or_classified_owner_blocker"
  - "objective_summary_history_qualification"
  - "validation_checkpoints"
  - "processing_capture_record"
  - "work_ticket_input_readiness_and_scoped_verification_gaps"
  - "skill_run_record"
  - "token_usage_record"
uses_core:
  - "core.fusion-api.apps-common.lookups"
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/recommendations/manage-recommendation-profiles/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/learning-management/recommendations/manage-recommendation-profiles/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "26.10 or newer"
side_effects:
  - "Owner-qualified internal work-ticket verification performs bounded private GETs through Core; no live route is enabled without the owning target-context provider."
  - "Specific Career Role name resolution reads active Job model profiles through Core GETs; it does not submit a profile or process recipients."
  - "Routed title discovery collects current Catalog access and identity evidence without requiring fixture controls; it does not create control items."
  - "Approved bounded maintenance updates existing profile settings or bounded audience/resource/recommender children through Core Data Loader; independent preservation readback is required."
  - "Reads existing summary-job history through Core ESS for applicable objective prerequisites; never submits prerequisite jobs."
  - "Supported creation can write recommendation profiles and trigger automatic Fusion processing through approved Core Data Loader execution."
  - "Current target checks, immutable Core preview and exact-load approval are mandatory; protected withdrawal remains planning only."
  - "Only explicitly requested deeper diagnostics can inspect Scheduled Processes UI or download existing logs into the private project exports directory."
required_privileges:
  - "Qualified private work-ticket reads require effective WLF_REST_SERVICE_ACCESS_EXTERNAL_RECOMMENDATIONS_RO_PRIV and owner-verified data-security scope."
  - "For Career Role name resolution, Use REST Service - Model Profiles List of Values (HRT_REST_SERVICE_ACCESS_MODEL_PROFILES_LOV_PRIV), plus current model-profile data access."
  - "Manage Recommendation Profiles by Administrator and target Data Loader access."
  - "For existing-job UI capture only, require access to the selected Scheduled Processes requests and attachments."
depends_on:
  - "shared.baseline-assessment.topology-manager.environment-info"
  - "hcm.learning-management.learning-audience"
  - "core.data-loader"
  - "core.fusion-api.rest-api-client"
  - "core.fusion-api.ess-job-submitter"
  - "core.fusion-api.apps-common.profile-options"
  - "core.fusion-api.apps-common.lookups"
---

# Manage Recommendation Profiles Setup Task Guidance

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

## Purpose

Provides local requirements and validation guidance for creating recommendation profiles under `Recommendations`. The current release boundary below governs every referenced service and command.

## Setup Task Skill Contract

- task_code: `CUSTOM_MANAGE_RECOMMENDATION_PROFILES`
- task_name: `Manage Recommendation Profiles`
- parent_skill_id: `hcm.learning-management.recommendations`
- pillar: `HCM`
- offering: `Learning Management`
- functional_area: `Recommendations`
- functional_area_code: `ORA_RECOMMENDATIONS`
- available_flag: `Y`
- export_import_supported_flag: `N`
- csv_export_import_supported_flag: `N`
- dataloader_import_mode: `REST`
- businessObject: `wlfRecommendationProfiles`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill to assess recommendation creation requirements, perform bounded Name/Description/Comments/Recommend As/date/processing-rule/matching maintenance and separate bounded audience/resource/recommender maintenance through Core Data Loader, and plan separately protected individual withdrawal. Other maintenance, historical loading and enrollment changes remain excluded from execution.

## Setup Task Metadata

- Task name: `Manage Recommendation Profiles`
- Task code: `CUSTOM_MANAGE_RECOMMENDATION_PROFILES`
- Available: `Y`
- Export/import supported: `N`
- CSV export/import supported: `N`
- CSV export/import routing: `not supported`
- Data Loader import mode: `REST`
- Business Object: `wlfRecommendationProfiles`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `N`, so this task is not marked as CSV export/import supported in the effective setup-task catalog.

Do not route CSV export work to `shared.setup-export.task-level-export` or CSV import work to `core.data-loader` unless live Fusion metadata or Oracle guidance confirms support. Use `shared.validation.setup-data-validator` only when a setup data artifact is available for review. Use `shared.validation.reference-data-validator` when the task depends on cross-pillar reference data.


## Core Data Loader integration

Use `core/data-loader/SKILL.md` for supported creation of `wlfRecommendationProfiles`.
Before target reads, sample generation or loads, complete the routed project and
Run Book checks and Core prerequisites. Verify registration, supported fields and
children, current metadata, identity recovery, privileges and the exact immutable
load preview. Use Core’s approval and submission workflow; no direct REST or
development host replaces it. Missing adapters or operation contracts block the
affected operation rather than permitting a fallback.
For ordinary administrator creation, apply the
[creation access policy](references/create-access-policy.md): a separate Role
Access Check provider, administrator-create permission reader or access-check
certificate is not required. Actual failed required checks remain blockers.

## Controlled native CSV-file creation

For a controlled new native person-number/email-file profile, use the
[native-file creation integration](references/native-file-creation-integration.md).
The versioned contract retains current schema/capture checks, all actual task
findings and Core approval. Saved configuration/attachment metadata, processing
and optional byte/population/delivery diagnostics remain distinct.

## Inputs

For explicitly requested profile-maintenance development, use the
[maintenance qualification route](references/profile-maintenance.md).
It declares bounded single-profile Name/Description/Comments/Recommend As/date/processing-rule/matching execution and separate bounded audience/resource/recommender execution through unchanged
Core Data Loader, bounded batches of two to ten independently supported updates, and local candidate assessment for other maintenance categories.
The candidate compiler alone never authorizes submission.

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `hcm.learning-management.recommendations` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Implementation and release boundary

Customer delivery is available under the parent delivery contract for supported
profile creation through Core Data Loader. Local assessment precedes live work;
current project, environment, privilege, metadata, dependency, payload and approval
checks remain mandatory. Conditional objective and audience contracts must pass
for the selected operation. Assess ordinary creation access under the
[creation access policy](references/create-access-policy.md); maintenance keeps
its operation-specific access contract. Individual withdrawal remains planning
only pending a qualified protected-action contract.
Read [operation coverage](references/operation-contract.md) before selecting an
operation. A registered BO or previous test does not prove current target readiness.
Do not use missing-task-guidance skips now that this task has an executable registry.
For objective creation, use [objective prerequisites](references/objective-prerequisites.md)
to separate pre-preview configuration/summary-history checks from processing and
recipient outcomes. It selects read-only Core ESS history qualification; it never
submits prerequisite jobs or waives the separate work-system/current-role gates.

## Requirements and contract assessment

Capture the requested operation, title, type, audience, recommender, resources,
schedule and expected supported REST readbacks. Preserve unresolved values explicitly.
Accept destination names, specific Career Role names and learning-item titles using [name resolution](references/name-resolution.md)
for creation and maintenance; resolve supported unique matches internally before
asking for a number/ID, and ask for a choice when matches are ambiguous.
For named Directs managers, select the [Directs name route](references/name-resolution.md#directs-manager-names)
and call `recommendation_directs.prepare_and_capture_audiences` at REC-LOOKUPS.
Resolve unique exact names internally; ask only to disambiguate matches or correct an unmatched name.
Assess normalized creation input with `scripts/recommendation_intake.py --input
<private-input.json> --dry-run`. This produces local findings, never live readiness.
Use [business intake](references/business-intake.md) and
[operation boundaries](references/operation-contract.md) to assess local inputs.
Before constructing a conversational request or asking about backslashes, run
`scripts/recommendation_text_intake.py --input <private-source.txt> --dry-run`
for a labeled Name/Summary/Recommendation Comments request. Use its interpreted
fields and retain the original source as `textSource` in the local review; do not
reconstruct source from the interpreted fields. Repeated presentation backslashes
alone are not conflicting literal intent. Apply the
[Markdown and literal text rules](references/business-intake.md#markdown-and-literal-text)
to Name, Summary and Recommendation Comments, then show their interpreted values
together. Preserve literal structured input and intentional backslashes; resolve
genuinely conflicting intent before name discovery or load preparation. If the
bounded helper returns `needs_interpretation`, follow the same literal/prose
rules for the unsupported layout; that status alone is not a user question.
For a single conversational request, use the business-intake conversational review
and `scripts/recommendation_intake_review.py` to retain original intent, ask for
missing minimum inputs, disclose editable suggestions and bind their acceptance
to the exact review. This remains local assessment, not live default verification
or execution approval. Use its `matchingReview` output for applicable matching
question candidates, following the [matching question contract](references/business-intake.md#matching-questions-in-conversational-intake).
Recompute on resume or changed input; never infer applicability from Describe fields.
For omitted Processing Rule or Priority, use the business-intake administrator
default qualification with supplied, scoped Core lookup evidence. It is bounded
to the mapper's explicit administrator context; Recommend As remains required.
For multiple profiles, use the [linked workbook](references/bulk-workbook.md) and
its local assessment, bounded mapping and separate withdrawal planning contracts.
For any request to download the recommendation workbook, execute the
[customer download flow](references/bulk-workbook.md#customer-download-flow).
Supply only its `ready` artifact as `recommendation_profiles_template.xlsx`.
Never link the static repository template or a historical target copy as the
ordinary customer download. This read-only route does not select a profile load.
Do not replace a requested audience with an empty placeholder or infer effective
membership, authorization or generation from a valid local input.

For automatic gap profiles, apply [matching controls](references/matching-controls.md).
Preserve each applicable independent effective value, qualify fresh site-level skills
prerequisites and enforce resource restrictions before preview. Separate
catalog-search settings from outcome-match settings in the saved configuration.
Detailed synonym and matching-behavior qualification is separately requested;
accepted switches and successful processing alone do not prove those effects.

## Common execution and completion

**Normal verification uses supported REST checks only.** Requests to verify a
profile, processing, recipients, delivery, or visibility do not by themselves
select deeper diagnostics. Do not open the application UI or a recipient session,
inspect Scheduled Processes in a browser, or collect/download processing logs
unless the user explicitly requests deeper diagnostics (including an explicit
request to inspect the UI or collect logs for that diagnostic scope). A missing
reader, missing result IDs, zero results, pending/failed jobs, a failed REST call,
or a chat named Evidence does not supply that request.

Use `recommendation_verification.plan()` for the ordinary observation plan.
Before selecting an observation route, hosts call
`recommendation_verification.require_operation(operation)`; application_ui,
recipient_ui and processing_logs require `deeper_diagnostics=True`, reflecting
an explicit current user request, never an inferred flag. This policy selects
no transport and grants no privileges. New immutable creation proposals carry
the normal policy; existing proposals remain readable and reconciliation uses
the same default. Diagnostic selection never authorizes writes or retries.

Use the common Learning flow for routine profile creation:

1. Complete Core's current metadata, task, identity and prerequisite checks and
   the [creation access assessment](references/create-access-policy.md). Retain
   any unverified write-grant limitation in the task findings; present the
   immutable Core preview and obtain the single exact-load approval.
2. Submit through Core and retain the receipt. Verify terminal loader status and
   errors, then observe the profile's automatic processing through the declared
   Core status route. Follow [shared Learning monitoring](../../learning-management-common/references/data-loader-monitoring.md)
   with its existing intervals, wait budgets, stop and resume behavior. Processing
   that takes minutes remains in scope; an accepted submission is not completion.
3. Recover the exact profile identity and use supported, bounded REST reads to
   verify root/child settings, audience/resource criteria and the declared results
   for the selected scenario. Reconcile uncertain receipts or identities through
   those reads without replaying writes. Retain incomplete or unavailable required
   readbacks as verification gaps; do not invent a reader or substitute a browser.
4. Report load, configuration, processing and observed REST results separately.
   Where the selected scenario has no supported current result reader or exact
   identities, report recipient results/visibility as unverified and give the
   specific limitation. Do not escalate to UI/log collection, ask the user to
   sign in as recipients, or block normal configuration completion solely to
   obtain those optional diagnostics.
   Pending processing, timeouts, failed jobs, relevant child errors and readback
   mismatches remain pending, partial or failed as appropriate. For future-dated
   work, distinguish verified scheduling from processing that is not yet due.

Routine FSCR completion covers this common flow. Learner UI, exact internal
creation lineage, healthy internal access-check proof and exhaustive matching or
engagement behavior are separate diagnostic/QA scopes. Their absence alone does
not block routine creation completion. Successful configuration or processing
does not prove delivery or access denial; preserve zero results, known defects
and unverified behavior explicitly without claiming a broader business pass.
Release acceptance does not waive required common-flow checks or enable excluded
operations.

## Error handling and recovery

Classify input validation, catalog mismatch, auth/authz, transport/environment,
Fusion API, process timeout, process failed, artifact persistence and approval
blockers. Core owns authentication and permitted read retries. Never retry a
POST/PATCH/DELETE, upload, import or ESS submission automatically. Reconcile an
uncertain receipt before proposing another action. On polling timeout report the
target, request/process ID, last status and next-check command. Retain sanitized
receipts and verification summaries in the project; exclude people, credentials,
tokens and source attachments. Existing sample outputs require explicit revision
paths rather than overwriting unrelated work.

No extra ESS submission is currently declared: profile writes can auto-submit
processing. Inspect that job first. Future explicit follow-ups must adopt the
Learning ESS approval contract and correlate authorization to the load receipt.

Core status and error reads remain part of the common flow. For separately
requested deeper diagnostics, use the offline
[processing evidence assessment](references/processing-evidence.md) to assess
supplied job, exclusion or automatic-result evidence. Its stricter lineage and
access assertions do not gate routine creation completion. Empty results and
successful jobs do not prove delivery or access denial. This assessment does not
select a live route.

Only after the user explicitly requests deeper diagnostics for an existing
profile (such as inspecting its processing logs),
select the [existing-job log capture procedure](references/existing-job-log-capture.md).
It declares bounded administrator UI inspection and attachment download, with
Core retaining API status reads and authentication ownership. Complete its scope,
identity, access and artifact checks before inspecting requests. Capture may be
performed by an implementer or by an authorized computer-use client; identify
the performer and evidence method. It does not enable submissions or replay.
The Learning pillar owners review this procedure and its evidence assertions.
Generic requests to verify processing or recipient visibility are not log-capture
requests. Normal status/error REST checks remain required; do not silently replace
them with log collection. Core authentication retains its separate owning route.

## Local proposal and recovery integration

Live recommendation withdrawal is unsupported and deferred. The direct REST
execution route has been removed. Do not authenticate, request approval or make
external calls to execute a withdrawal. Return an unsupported-operation blocker;
there is no developer-mode, browser or profile-load fallback. Historical REST
results are evidence of past activity, not an available execution route.

For integrated local withdrawal review, duplicate/subset handling, synthetic
attempt recovery and explicit no-change profile reuse, use the
[local withdrawal workflow](references/withdrawal-local-workflow.md). Its
coordinator and journal provide no live adapter, authenticated approval or
external calls; all protected-action and preservation capability gates remain.

Use [local preparation](references/local-preparation.md) for named CSV/TSV tables,
scoped supplied-reference qualification, explicit subset proposals, six-switch
Learning Items mapping and per-profile receipt reconciliation. The unified
`scripts/recommendation_prepare.py --input <private.json> --dry-run` entry point
returns a local proposal only. Core retains ownership of current metadata,
immutable artifact capture, approval and execution. Conditional objective and
withdrawal service gaps do not enable fallback routes.

Use [additional profile mappings](references/variant-mapping.md) for objective
and work-system candidates, supported resource categories, exact Analysis names
and fixed person-list expansion. Reuse Learning Audience's pure identity rules;
the dependency does not select its live reader or authorize a new external call.

Saved-worker-list input supports explicit `audienceAssurance: native` with complete
scoped definition/item/access observations, or `strict` with captured extraction.
Omitted assurance retains legacy strict semantics. See the
[saved-list assurance contract](references/saved-list-assurance.md). Bare IDs and
unscoped definition-only evidence still block mapping. The
[selection-access adapter](references/saved-list-selection-access.md) now supplies
current Recommendations-specific role/audit observations through the existing
REC-LOOKUPS Core GET route, retaining assessment limitations and expiry.
New ordinary native Learning Item proposals use the versioned
[native creation integration](references/native-creation-integration.md): staged
dependency checks, exact Core capture/preview and independent configuration and
bounded result readers. Existing proposals, strict extraction, native files and
other resource scenarios retain their prior gates. Complete audience and profile
lineage remain separate unverified diagnostics, not routine save prerequisites.
The proposal preserves the dynamic criterion and rechecks the evaluated snapshot's
scope and freshness. Individual withdrawal capture normalizes the exact resource
response into the separate New/Read/ETag guard. Neither helper selects live
extraction or withdrawal; the implementation and release boundary still applies.

Assess individual withdrawal results using the offline
[result and preservation contract](references/withdrawal-result-evidence.md).
Require independent exact-target readback and scoped before/after profile,
enrollment, completion and unselected-recommendation evidence. HTTP success or a
matching status alone cannot establish preservation. Keep uncertain submission
attribution, already-withdrawn no-action results and per-target next steps; never
replay automatically. This assessor does not provide a live capture or mutation
route and does not close RW-AT-06 from supplied evidence alone.

Before withdrawal planning, use the explicit reason-selection flow in
[local preparation](references/local-preparation.md). Present the current
individual record catalog `ORA_WLF_RECOM_REC_RSN` with no selected option.
Require the customer's exact selection; never default Other or carry a previous
test choice into another request. Profile and assignment reason catalogs do not
supply individual recommendation choices. The local choice helper does not
enable a live reader or execution route.

After the withdrawal reason is selected, offer the optional comments prompt
described in [withdrawal intake](references/bulk-workbook.md#individual-withdrawal-planning).
Use `recommendation_withdrawal_fields.comments_intake` to preserve exact supplied
text or an explicit leave-blank decision. Omission sends no comments field and
does not clear existing comments. Do not ask again after a response has been
captured for the same request. A qualified required-comments policy takes
precedence over the optional prompt; a selected reason still needs independent
catalog applicability verification.

Resolve withdrawal identities separately using [exact target resolution](references/withdrawal-targets.md).
Its local intake asks for a recommendation number/ID before any read; its bounded
resolver retains scoped, versioned snapshots and rejects missing, ambiguous or
conflicting observations. The supplied Core adapter is available only to an
explicitly authorized developer read-only workflow. Target resolution does not
qualify reasons, eligibility or execution and does not enable the customer route.

## Preflight and diagnostic redaction

Preflight validates the selected project and environment, exact task scope,
source shape, current owner metadata, privileges and task-rule results before
preparing an immutable Core approval preview. Missing or ambiguous evidence
blocks only the affected operation. Approval never supplies a missing contract.

Redact credentials, tokens, private keys, signed download URLs and sensitive
person or business payloads from diagnostics. Retain only sanitized stage,
failure class, target identity, artifact references and returned request IDs in
the project record. Never replay a failed or uncertain write automatically;
check the accepted receipt and current state before proposing a fresh operation.


## Individual withdrawal reason selection

Use [the individual withdrawal UI reference](references/individual-withdrawal-ui.md)
for the record/profile reason distinction and customer interaction. Require an
explicit reason choice with no default or preselection, then offer optional
comments. Profile-status reason choices are a separate catalog. This guidance
does not select a live execution route or confer approval.

## REC-LOOKUPS title preparation entry

For typed Event/Path/Self-Paced or unspecified-kind specific learning-item titles,
use `scripts/recommendation_item_discovery.py::prepare_and_capture_resources`.
Follow [automatic qualification preparation](references/name-resolution.md#automatic-self-paced-qualification-preparation).
The lower-level `capture_resources` remains for internal callers with current owner access.
Ordinary chat execution must use the preparation entry. Active/Draft test-item
configuration is optional diagnostic setup and must not block title lookup.
Exact Course/number/ID routes and selected-item verification are unchanged.


## REC-LOOKUPS Career Role preparation entry

For creation of specific Career Roles profiles, use
`recommendation_career_roles.prepare_and_capture_resources(project, unit, scope)`
under [Career Role name resolution](references/career-role-name-resolution.md).
It reads the scoped active Job model LOV through the existing Core adapter,
requires an independent exact-ID reread, and retains choice/provenance through
ordinary mapping and immutable proposal preparation. Only a complete
`resolved_locally` result supplies mapping resources. Questions and classified
blockers remain visible. This selects read-only name resolution; Core's existing
registration, creation privilege, approval and post-load checks still govern
execution. Automatic career-role objectives retain their existing route.

## Work-ticket input verification

For ticket objective preparation, retain the explicit unavailable dependency
finding and [work-ticket input contract](references/work-ticket-input-readiness.md).
The internal staged reader checks existing private external-recommendation inputs
through Core only after its owning target-context provider is qualified. Its
absence remains unknown before authentication. REC-LOOKUPS acquisition and
REC-GATE freshness are mandatory; observation seals stay in memory. No import,
connector, purge, job, approval bypass or sibling category activation is added.
