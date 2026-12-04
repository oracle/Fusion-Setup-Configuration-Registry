---
skill_id: "erp.financials.customer-payments.manage-receivables-reversal-reason-to-category-mappings"
name: "Manage Receivables Reversal Reason to Category Mappings Setup Task Guidance"
description: "Creates Receivables reversal reason to category mappings from business choices using target lookups, a BOSS-first duplicate check and an approved FSM Data Loader package."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Customer Payments"
functional_area_code: "ORA_FIN_CUSTOMER_PAYMENTS"
task_code: "ORA_AR_MANAGE_RECEIVABLES_REVERSAL_REASON_TO_CATEGORY_MAPPING"
task_name: "Manage Receivables Reversal Reason to Category Mappings"
parent_skill_id: "erp.financials.customer-payments"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "project_id"
  - "fusion_environment_context"
  - "requested_mappings"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "normalized_mappings"
  - "validated_fsm_candidate"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customer-payments/manage-receivables-reversal-reason-to-category-mappings/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customer-payments/manage-receivables-reversal-reason-to-category-mappings/current/"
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
  - "Reads target setup and reference data and delegates task exports to the shared FSM exporter."
  - "Writes versioned project evidence and delegates approved creation to Data Loader in FSM mode."
required_privileges:
  - "Access to this Receivables setup task and its reference lookups"
  - "Read access to the selected BOSS mapping view for the primary duplicate check"
  - "Export Import Functional Setups User and privileges required by the routed Data Loader workflow"
---

# Manage Receivables Reversal Reason to Category Mappings

## Purpose

Create one mapping per existing reversal reason. Receivables uses these mappings to derive categories for rejected automatic receipts. Reviewers are the Financials Receivables pillar maintainers.

## Project selection and intake

1. Enter through the implementation router. Honor a selected project. Otherwise enumerate `project/*/state/project-state.json` directly, including Git-ignored workspaces, and inspect their target, task scope and Run Book binding. Ask for a selection if multiple projects fit. Delegate new project initialization to the router when needed.
2. Reuse the bound Run Book and applicable readiness decisions. Resolve project selection before asking about prevalidation. Apply the owning workflow’s initial run-or-skip choice only when applicable. Recheck changed scope or environment.
3. For each row ask “Which reversal reason should map to which reversal category?” Offer the current target choices in the user’s language. Ask for Enabled or Payment Standard only when the user wants to override their displayed defaults. Disclose both defaults. Accept codes, labels or a batch. Collect missing choices together. Multiple reasons may share a category.
4. Reuse an explicit request to export all current mappings for this task, project and environment if the primary duplicate check fails. If it is missing, include this choice once with the intake questions: “If the BOSS check fails, should I export all current reversal mappings from the selected environment to check for duplicates?” Record the answer and its scope. A declined or unanswered export choice still permits the BOSS check.
5. Persist supplied answers, resolved codes, unresolved choices and current stage in the selected project. Merge replies and resume at the first unresolved check. Collect business choices before requiring a template, an import file or a duplicate-check receipt.

## Create workflow

1. Verify target, task identity, catalog flags, access and project paths. Apply the [input rules](ora-resource/ora_input_validation.md) and [new-row defaults](ora-resource/ora_defaulting_rules.md). Resolve the two lookup lists through the [reference contracts](ora-resource/ora_reference_lookups.md). Retain the displayed labels and canonical codes in the design.
2. Check every reason against the target, including disabled mappings. Read the registered BOSS view first. A qualified hit blocks CREATE. A qualified complete zero continues. On an unavailable or failed mapping read, pass the matching explicit export request to `shared.setup-export.task-level-export` and compare exact reason codes. With that request, fallback proceeds automatically. Without it, record the duplicate result as unknown and stop before export or creation. Preserve both source outcomes. No equivalent public ADF mapping collection was verified for 26D.
3. Obtain the target task template through the shared exporter. Using its ASM metadata and the four ordered columns in the reference contract, write a new candidate with only the requested rows. Resolve dependencies, enforce the [design rules](ora-resource/ora_design_enforcement.md) and validate through `shared.validation.reference-data-validator` and `shared.validation.setup-data-validator`. Historical full exports provide shape evidence only.
4. Pass the exact task, selected Run Book sequence, immutable candidate ZIP and evidence to `core.data-loader` in FSM mode. Its `data-load` Task Hook consumes the [compiled registry](ora-resource/ora_rule_registry.json) and owning resources under [Task Rule Registry Execution](../../../../../core/data-loader/references/task-rule-registry-execution.md). Reuse target-bound receipts while fresh. Show the target, code/label pairs, flag and standard for each row, defaults, duplicate source and candidate fingerprint. Data Loader owns preview, approval and submission.
5. Report initiation with the request ID. Follow the owning monitoring contract. Claim creation only after terminal success and a fresh, complete BOSS or FSM read confirms one row per reason and all four requested values. A lagging extract cannot disprove a recent write. After a timeout or ambiguous result, reconcile before considering a retry.

## Persistence and scope

Save normalized requests, validation receipts and versioned candidates under this manifest’s project artifact locations. Store source exports under `project/{project_id}/exports/`, register artifacts and runs, and record token usage. Keep tenant rows and credentials out of reusable resources. Restrict writes to new mappings. Updating an existing mapping, creating a lookup code, and processing receipts require their own scope.

Use the [dependency rules](ora-resource/ora_dependency_readiness.md) and [failure and recovery rules](ora-resource/ora_error_handling.md) throughout. Return row-level outcomes and a safe resume point for blocked batches.
