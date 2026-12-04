---
skill_id: "erp.financials.customer-payments.manage-accepted-credit-card-brands"
name: "Manage Accepted Credit Card Brands Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Accepted Credit Card Brands under the Customer Payments functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Customer Payments"
functional_area_code: "ORA_FIN_CUSTOMER_PAYMENTS"
task_code: "IBY_MANAGE_ACCEPTED_CREDIT_CARD_BRANDS"
task_name: "Manage Accepted Credit Card Brands"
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
outputs:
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customer-payments/manage-accepted-credit-card-brands/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customer-payments/manage-accepted-credit-card-brands/current/"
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
side_effects: []
required_privileges: []
---

# Manage Accepted Credit Card Brands Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Accepted Credit Card Brands` under `Customer Payments`.

## Setup Task Skill Contract

- task_code: `IBY_MANAGE_ACCEPTED_CREDIT_CARD_BRANDS`
- task_name: `Manage Accepted Credit Card Brands`
- parent_skill_id: `erp.financials.customer-payments`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Customer Payments`
- functional_area_code: `ORA_FIN_CUSTOMER_PAYMENTS`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Accepted Credit Card Brands` under `Customer Payments`.

## Setup Task Metadata

- Task name: `Manage Accepted Credit Card Brands`
- Task code: `IBY_MANAGE_ACCEPTED_CREDIT_CARD_BRANDS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Customer Payments`
- Setup task name: `Manage Accepted Credit Card Brands`
- Setup task code: `IBY_MANAGE_ACCEPTED_CREDIT_CARD_BRANDS`




## Inputs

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

Use the parent functional-area skill `erp.financials.customer-payments` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.


## Source-Backed Task Behavior

- This is a fixed Card Brands preparation extension, not a descriptor-driven FSM framework. The descriptor must agree with the implemented brand, translation and issuer-range model and cannot install another task or new rule families. See [preparation boundary](references/runtime-boundary.md). Existing CLI commands remain compatible; Core owns live validation, approval and import.

- Read all six task-local ora-resource Markdown files and the compiled rule registry before preparing changes. The task-owned offline runtime validates and constructs the candidate; Run Book and core.data-loader own approval and execution.

- Issuer ranges are seed reference/preservation data, not business create/update targets. Preserve their values and identities. A newly observed null-length baseline requires investigation; never repair it silently.

- CardIssuerCode is immutable. Derive transient Code equal to that key for every emitted root; a fresh export may leave Code blank. Audit attributes are not business inputs. DigitCheckFlag defaults to Y only for omitted create input and must appear in preview. Accepted has no import default. Omitted update intent preserves the baseline; an included blank CSV cell clears the value.

- For root creation or root name/description changes, supply resolvedScope.translationContext with installedLanguages (Oracle language codes), sessionLanguage and an evidence reference. Obtain this context through supported read-only environment evidence; never infer it from ISO names or one export's rows. The runtime expands source-backed inherited translation effects into the preview, preserves independent translations and rejects conflicting root/child intent. It does not translate text automatically. Review every induced row alongside requested changes.

- Source string precision uses UTF-16 code units. Invalid XML characters and unpaired surrogates are rejected. Root/translation and issuer-range files may commit separately; a successful first file does not imply atomic completion. Stop after failure or uncertain submission and inspect the original attempt before any retry.

- Supported writes require a fresh exact-task baseline, deterministic candidate validation, an immutable preview and current candidate-bound Data Loader approval. Reconcile through a fresh export. Update rollback is a separately previewed and approved change. Physical deletion and automatic cleanup of creates are not established.

- Use the task contract and functional references for package preparation. Live import, environment compatibility and qualification of the active Data Loader remain separate from offline validation.

- Translation-bearing packages disclose parent-correlation and sibling-preservation rows separately in packageDependencies; they do not increase business-operation counts. Review these rows before candidate approval. Direct translation text also requires evidenced installed/session language context. Independent session-language text changes require matching explicit root after-state. Verify translation association, intended values and reverse-update restoration through fresh exports in the selected environment. Prior task testing does not qualify a different Data Loader revision. See references/translation-parent-context.md.

- Before invoking the offline CLI, verify input and output paths against the active project's approved workspace. Use new versioned destinations. JSON and ZIP outputs use exclusive creation, refuse existing files and final links, and traverse ordinary directories without following links. POSIX writes are relative to opened directory handles; Windows holds directory handles without delete sharing, rejects reparse points, and requires ordinary local-drive paths. The caller still selects the approved project root. An interrupted write may leave a new partial artifact; quarantine it and use a new destination rather than overwriting or retrying it.
