---
skill_id: "hcm.goal-management.review-period.review-periods"
name: "Review Periods Setup Task Guidance"
description: "Provides task-specific setup guidance for Review Periods under the Review Period functional area."
layer: "pillar"
pillar: "HCM"
offering: "Goal Management"
functional_area: "Review Period"
functional_area_code: "ORA_REVIEW_PERIOD"
task_code: "ORA_HRG_MANAGE_REVIEW_PERIODS"
task_name: "Review Periods"
parent_skill_id: "hcm.goal-management.review-period"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "HCM goal management pillar team"
version: "0.1.0"
inputs:
  - "goal_management_rest_execution_preview"
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "goal_management_execution_control"
outputs:
  - "goal_management_rest_execution_result"
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.runbook"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/goal-management/review-period/review-periods/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/goal-management/review-period/review-periods/current/"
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
    - "Current Oracle Fusion Cloud release"
side_effects:
  - "After Core Data Loader preview approval, delegates Review Period create/update loading to core.data-loader."
  - "After exact preview approval, delegates Goal Management REST mutations through the local execution gate to core REST."
required_privileges:
  - "Fusion privileges appropriate to the selected Goal Management operation."
---

# Review Periods Setup Task Guidance

## Review Period prerequisite guidance

This task establishes the time boundary for regular Goal Plans. Goal Management
planning must validate the Review Period before dependent plan-definition work.
The shared implementation-planning services own executable task sequencing.

## Purpose

For create-status intent and post-create activation decisions, follow
[the lifecycle follow-up contract](../../goal-management-common/lifecycle-follow-up.md).

Before any mutation preview, require an `allowed` Goal Management execution
control whose exact task identity, Review Period functional area, sequence,
skill path, and approved plan fingerprint match this task. The resolved queue
may contain any number of tasks. A request to create or activate a Review
Period cannot bypass the earliest unfinished applicable task. Missing, stale,
stopped, or mismatched control returns `BLOCKED` before target lookup.

Support the consultant lifecycle `get`, `list`, `search`, `create`, `update`, `inactivate`,
metadata-gated `delete`, `csv_export`, and `csv_import`. Use
`reviewPeriodsLOV` only for safe ID resolution. Supplied UI/runtime evidence
establishes create, fetch, and update behavior and the fields Review Period ID,
name, description, start/end dates, status, `InUseFlag`, and concurrency state.
It does not establish DELETE. Prefer the validated relative standard root
`/hcmRestApi/resources/latest/reviewPeriods`, confirm the operation through
`/describe`, and use returned same-host item links only after validation.
Resolve a volatile current runtime root only when the standard collection is
not exposed; reject placeholder roots such as `rv:null`. Keep any fallback in
memory only and execute through the core REST client. Do not launch a browser
to fetch Review Periods.

## Best-practice context

Consult sections 2-7 and 14 of the [HCM Goal Management best-practice
reference](../../goal-management-common/best-practice-rules/hcm-goal-management/README.md)
for tenant route selection, lifecycle, naming, date design, integration
checks, and the create/update checklist. Treat it as advisory only: this task
contract, current Oracle documentation, and target-tenant behavior control the
operation, validation, approval, and deletion rules.

## Deterministic operation and safety

For explicit REST batch intent, read [REST batch workflow](../../goal-management-common/rest-batch.md).
Reuse this skill's current create/update contracts and validation for every period.
Resolve parent CRUD batch eligibility through the maintained Goal Management
capability resolver plus current Review Period describe methods. Do not require a
`batchEnabled` field on the collection or reuse the search action's flag. Batch
preparation does not authorize execution or bypass usage checks.

Resolve exactly one Review Period for get/update/inactivate/delete. Create
requires no exact-name duplicate. Require a nonblank name and valid inclusive
date range; dates are validated but do not distinguish duplicate Review Periods.
Before date change, inactivation, or deletion, re-read `InUseFlag` and usage by Goal Plans and
other exposed consumers. Prefer a new period and inactivation when it is in
use; deletion additionally requires that current authoritative metadata
explicitly advertises DELETE, proven zero usage, and separate approval.

Safe item, list, and search reads require no write approval, including the
read-only advanced-search action whose transport method is POST. Every mutation and CSV import requires a
final preview, exact approval, one submission, and fresh verification. A stale
target or changed fingerprint invalidates approval. Do not retry an ambiguous
write; return `UNKNOWN_AFTER_SUBMISSION` and reconcile by reading.

## Outcomes

Return exactly one of `READ`, `CREATED`, `UPDATED`, `INACTIVATED`, `DELETED`,
`CSV_READY`, `NO_CHANGE`, `MISSING`, `BLOCKED`, `FAILED`, or
`UNKNOWN_AFTER_SUBMISSION`, together with sanitized diagnostics and a resume
context.

## Business duplicate comparison

Before any HDL or standard create, follow [the shared duplicate identity contract](../../goal-management-common/duplicate-identity.md). Use its executable helper for candidate comparison and incoming-row checks. After complete pagination, an exact Review Period name match is a duplicate regardless of dates.

## Goal Management mutation execution boundary

Use [the loader-only execution boundary](../../goal-management-common/rest-execution.md). Direct REST writes, batches
and saved REST recovery approvals cannot execute. Existing REST payload and
preview guidance describes domain validation only. Use the registered Core Data
Loader operation with all owning business checks and Core approval; stop with a
capability gap if that operation is unsupported. Read/search and delegated
provider workflows retain their declared contracts.

## Review Period Data Loader route

The registered loader below remains the initial approach. When its create/update
capabilities do not cover the request, follow
[provider capability routing](../../goal-management-common/mutation-routing.md)
and pass current capability evidence to the selector. Resolve capability before entering the selected provider's validation nodes.
Preserve business rules and use Core Data Loader for supported writes; direct REST is disabled.


A default create/update or explicit HDL/HCM Data Loader/data-load request selects `data_loader` with
`PREFLIGHT_REQUIRED`. Delegate to `core.data-loader` using the exact registered
business object `reviewPeriods`, type `ADF_REST`. This route supports create and
update only; block delete, lifecycle-only, mixed/ambiguous operations, and
unsupported source selections before preview. For default create/update, a
proven unavailable dedicated registration or insufficient operation/field support
returns to capability resolution before any submission. Evaluate remaining
providers through the existing selector using fresh exact evidence; do not infer
that all Review Period HDL is unavailable from one missing discriminator.
After HDL exhaustion or failure, stop with diagnostics; no REST fallback is
available. Explicit loader selections retain their provider constraint. Read-only routes are unchanged. The generated FSM catalog fields above describe setup
transfer, not this separately declared registered-object loader route.

1. Require the same allowed execution control, current project/Runbook task
   identity and sequence as REST. Resolve environment and privileges before
   target reads. Normalize functional input into business rows; preserve supplied
   DAT/TXT/CSV/XLSX/ZIP bytes and use Core's source-selection contract. Do not
   pass documents, directories, or unrelated object files as loader payloads.
2. Apply existing Review Period name, inclusive-date, exact-name duplicate,
   incoming-row duplicate, and usage checks. For update, resolve exactly one
   existing `ReviewPeriodId` and re-read its current state. Apply only requested
   writable changes; protect audit/read-only attributes and preserve omitted
   values. A template column alone does not establish writability. Resolve
   operation-specific keys and required values from current authoritative
   metadata; never use placeholder IDs or infer successful target validation
   from Core's structural source validation.
3. Have Core resolve the exact live registration, `ADF_REST` type, components,
   attributes and UCM template. Require a real `METADATA|reviewPeriods|...`
   section. A proven missing exact registration makes this candidate unavailable
   for default create/update and returns to capability resolution before submission.
   Ambiguous, mismatched, inaccessible or comment-only metadata remains a
   catalog/metadata blocker; it does not establish an unavailable capability.
   Sample-generation fallback is not permission to load. Do not use local HDL
   mappings, enrichers or `hdl_dat_preflight.py` for this object.
4. Bind create to `RestAction=POST` and update to `RestAction=PATCH`. Hand
   resolved business values or the supplied source to Core; use its sample and
   source-validation helpers as applicable. Preserve ADF_REST date strings;
   do not apply ADF_VO date conversion. Recheck identity, duplicates and usage
   before opening the execution session and again immediately before forwarding
   approval through the shared loader guard. Changed preconditions require a fresh
   preview; block when required concurrency safeguards cannot be honored.
5. Use Core's persistent `upload_and_initiate.py --interactive-session` flow
   with exact task context, task name and sequence. Core owns source capture,
   metadata validation, Task Hook, in-memory preview and contextual approval.
   Only after that approval may Core serialize DAT/ZIP, upload and initiate.
   Do not create a second local approval gate, saved approval, direct REST
   write, standalone upload, or separate loader implementation.
6. Follow Core's monitoring contract; initiation alone is not `CREATED` or
   `UPDATED`. When completion checking is requested, use Core status/error
   helpers, then the existing declared read route to reconcile the exact ID and
   requested fields. Do not retry uncertain uploads/imports. Preserve partial
   failures and return an unresolved outcome on timeout or uncertain submission.
   Persist only sanitized diagnostics/run references using the existing project
   contract; never persist Core's in-memory preview, approvals or payloads.

## Required loader validation handoff

For every Data Loader mutation, use
[the shared loader validation contract](../../goal-management-common/loader-validation.md)
and `goal_management_loader_guard.py:GuardedApproval` around the existing Core
persistent session. This includes generated and supplied sources. Preserve
all owning-task business rules; no skipped guidance or validation override is
allowed. Refresh applicable business evidence and parent execution control
immediately before forwarding the user's Core preview approval. Core retains
transport, serialization and its single contextual approval.

## Shared reference execution requirement

Apply [Review Period and Goal Plan reference resolution](../../goal-management-common/goal-object-reference-resolution.md)
at the LOOKUPS node for every selected transport. Use the shared adapter to
resolve supplied meanings and IDs, bind the final captured rows, and repeat
reference reads during approval refresh. This also applies to supported child
operations; retain all existing owner business rules and identity checks.

## Saved REST recovery choice

Use supported Core Data Loader operations with current owner validations and
Core approval. Native HDL precedes FSCR HDL only when capability evidence shows
that native cannot support the requested scope. Any loader failure stops with
sanitized diagnostics; reconcile uncertain submissions before a new attempt.
Direct REST mutations and saved REST recovery choices are unsupported. If no
loader contract supports the operation, report a capability gap. Existing read,
FSM, ESS and Common provider handoffs retain their declared contracts.

## Error handling and redaction

Follow [the error-handling guidelines](../../../../../governance/error-handling-guidelines.md). Classify failures,
preserve verified partial outcomes, and stop on unsupported capability, missing
approval, or an uncertain submission. Core owns authentication, bounded retries,
polling, and provider diagnostics; never replay a live load or ESS request to
recover an unknown result.

Redact diagnostic output before displaying or persisting it. Never print or
persist credentials, authorization headers, tokens, token-cache contents, private
keys, tenant secrets, full base64 payloads, or sensitive employee/customer details.
Do not copy raw request/response bodies or provider logs into reports. Retain only
the sanitized failure class, stage, environment identifier, endpoint path, safe
object/job identifiers, status, ECID when available, artifact references, and
recommended action under the active project workspace. If a provider log contains
sensitive data, summarize the error safely rather than reproducing that data.
