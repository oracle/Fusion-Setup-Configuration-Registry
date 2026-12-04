---
skill_id: "erp.financials.receivables.manage-approval-limits"
name: "Manage Approval Limits Setup Task Guidance"
description: "Collects UI-equivalent approval limits, checks current target identity and duplicates, and delegates approved CREATE to Data Loader in FSM mode."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Receivables"
functional_area_code: "FIN_RECEIVABLES_DEPLOYED"
task_code: "AR_MANAGE_APPROVAL_LIMITS"
task_name: "Manage Approval Limits"
parent_skill_id: "erp.financials.receivables"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.2.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.fusion-api.apps-common.descriptive-flexfields"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/receivables/manage-approval-limits/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/receivables/manage-approval-limits/current/"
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
  - "Writes project designs and evidence; delegates read-only reference queries and FSM exports to existing providers."
  - "Delegates approved creation of user approval authority to core.data-loader in FSM mode."
required_privileges:
  - "Set Up Receivables Approval Management for the selected target"
  - "Selected reference-read, FSM export and Data Loader privileges"
---

# Manage Approval Limits

## Purpose

Create new user approval limits from business input, singly or in batches.
Use the exact catalog identity above and Data Loader in FSM mode. Each row is
one username, document type and currency, with explicit minimum and maximum
amounts. Updates, deletes, user provisioning, credit-memo workflow configuration
and transaction approvals belong to separate workflows. Never implement CREATE
as an upsert when an existing key is found.

This task follows the current UI: Adjustment, Credit Memo Refund, and Receipt
write off. Legacy CM export rows are evidence of historical data, not permission
to expose Credit Memo creation, reason-specific limits or primary approver
selection. The standard resources contain the current field and source contract.

## Resumable business intake

1. Enter through router.implementation-router. Resolve the user's selected
   project, environment and task mapping before asking readiness questions.
   Discover ignored project state with rg --files --hidden --no-ignore project
   -g project-state.json; a newest directory or matching hostname does not
   select a project. Reuse an unambiguously selected active Run Book without
   resetting it. For a new pending project use the owning prevalidation and
   Run Book gates, honoring an explicit applicable run-or-skip choice.
2. Collect exact User Name (not only display name), Document Type, Currency,
   Minimum Approval Amount and Maximum Approval Amount. Accept prose, a table,
   or a file; each row must remain independently attributable to its input.
   Collect DFF context/segments only when requested or required in the target.
   Delegate DFF definition/metadata work to
   core.fusion-api.apps-common.descriptive-flexfields under its own gates;
   this task only consumes the resolved existing segment contract and values.
   Do not ask users for GUIDs, numeric record IDs, WHO columns or ASM metadata.
3. Ask once for all currently knowable missing business choices. Preserve
   supplied answers and pending questions. Persist normalized intake, stage,
   fingerprints and evidence through the project services so later replies
   resume the first unresolved gate. No username, currency, document type or
   monetary amount has a business default. Show all omission-only defaults.
4. Resolve the recipient and authenticated operator independently. Oracle
   prevents users from maintaining their own approval limits. Never switch
   identities, fabricate another user or suppress this check to make a test pass.

## Resource contract

Read core/data-loader/references/task-rule-registry-execution.md and then:

1. [Input validation](ora-resource/ora_input_validation.md).
2. [Defaults](ora-resource/ora_defaulting_rules.md).
3. [Reference, duplicate and package contracts](ora-resource/ora_reference_lookups.md).
4. [Dependencies](ora-resource/ora_dependency_readiness.md).
5. [Design enforcement](ora-resource/ora_design_enforcement.md).
6. [Errors and execution gate](ora-resource/ora_error_handling.md).
7. [Compiled registry](ora-resource/ora_rule_registry.json).

Runbooks supply inputs and construct packages. Task rules validate those inputs;
they do not implement transport, authentication, package generation or imports.
Use Data Loader's single Task Hook on its final immutable artifact. A ready
graph is a rule-definition result, not evidence of a successful load.

## Duplicate selection and creation

1. Qualify target, deployed release, authenticated operator, catalog flags,
   reference access and output paths through the active project workflow.
2. Apply the REST-first feasibility and evidence contract in the lookup
   resource: qualified BOSS BO/BV GET or RODS extract first when feasible,
   otherwise a verified public ADF resource. The reviewed standard BOSS views
   omit user identity and are not sufficient for absence checking; no public
   ADF approval-limit collection was located. Record that specific capability
   failure and automatically delegate a full task data export through
   shared.setup-export.task-level-export. Never invent a URL or treat a view's
   empty result as absence when it lacks the key or current RODS coverage.
3. A complete qualified REST result decides without a duplicate FSM export.
   REST failure, unavailable contract, incomplete key or stale coverage selects
   the FSM fallback. Fresh completed unfiltered data covering every relevant
   user is required; a template, attachment, stale export, or filtered search
   is not absence evidence. Match Username + DocumentType + CurrencyCode,
   irrespective of amount range, reason or primary flag. Any existing match
   stops CREATE. Unknown fallback evidence blocks creation.
4. Obtain a fresh target template separately, resolve user and currency,
   apply defaults and validate the business design. The caller constructs
   only requested new rows and preserves the target CSV/ASM contract. Use the
   package rules in the lookup resource. Never replay rows from the reference
   export or copy its environment, users, amounts, IDs or audit values.
5. Delegate setup-data and reference validation to the declared shared skills,
   then hand exact task identity, evidence and candidate to core.data-loader
   in FSM mode. Its normal data-load route prepares the final immutable
   artifact, invokes Task Hook and owns preview, creation approval, upload,
   initiation and monitoring. Do not invoke Task Validator separately.
6. The preview shows environment, operator, recipient, document type, currency,
   signed bounds, effective defaults, DFF values, duplicate source and as-of
   time, warnings and immutable artifact fingerprint. Approval grants the
   displayed approval authority. Honor Data Loader's existing approval rules
   without a second task approval. After approval use its retained envelope;
   do not rebuild or rerun lookups during approved submission. Material changes
   require new validation and approval through the owning workflow.
7. Submission is initiation only. Claim creation after terminal success and
   fresh reconciliation of each intended key, amount bounds and requested DFFs.
   Report per-row partial results. A lookup followed by FSM merge is not an
   atomic create-only transaction; reconcile uncertain outcomes before retry.

## Persistence and recovery

Use manifest workspace outputs for versioned normalized designs, candidate
archives, validation receipts, fingerprints, diagnostics and skill runs. Store
all FSM exports under project/{project_id}/exports/financials/receivables/manage-approval-limits/.
Register artifacts and state through the declared project services; append the
token usage record. Use new paths and verify realpath containment, no symlink
escape and no overwrite before calling providers. Keep credentials and token
caches outside the repository and project; never print them.

Return exact task identity, status/current node, completed path, validated facts,
missing items, evidence references, verified side effects and one safe resume
step. Classify failures and use the owning provider's timeouts and redacted
diagnostics. Never replay a possibly successful mutation automatically.

## Authoring evidence boundary

The source and UI observations in the resources establish reusable rules.
They do not certify every target release or every combination of DFF deployment,
currency and user access. Browser exploration is authoring research explicitly
requested by the developer; it is not a runtime fallback. Runtime requires no
Code Search, ALM, developer generator or task-local script.

Required reviewers: Receivables Pillar Development Lead or SME and an FSCR
A-Team/core reviewer. Security review applies to the approval-authority grant.
