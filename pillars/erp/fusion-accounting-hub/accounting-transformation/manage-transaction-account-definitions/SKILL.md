---
skill_id: "erp.fusion-accounting-hub.accounting-transformation.manage-transaction-account-definitions"
name: "Manage Transaction Account Definitions Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Transaction Account Definitions under the Accounting Transformation functional area."
layer: "pillar"
pillar: "ERP"
offering: "Fusion Accounting Hub"
functional_area: "Accounting Transformation"
functional_area_code: "ORA_FIN_ACCOUNT_TRANSFORM"
task_code: "XLA_MANAGE_TRANSACTION_ACCOUNT_DEFINITION"
task_name: "Manage Transaction Account Definitions"
parent_skill_id: "erp.fusion-accounting-hub.accounting-transformation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP fusion accounting hub pillar team"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/manage-transaction-account-definitions/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/manage-transaction-account-definitions/current/"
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

# Manage Transaction Account Definitions Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Transaction Account Definitions` under `Accounting Transformation`.

## Setup Task Skill Contract

- task_code: `XLA_MANAGE_TRANSACTION_ACCOUNT_DEFINITION`
- task_name: `Manage Transaction Account Definitions`
- parent_skill_id: `erp.fusion-accounting-hub.accounting-transformation`
- pillar: `ERP`
- offering: `Fusion Accounting Hub`
- functional_area: `Accounting Transformation`
- functional_area_code: `ORA_FIN_ACCOUNT_TRANSFORM`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Transaction Account Definitions` under `Accounting Transformation`.

## Setup Task Metadata

- Task name: `Manage Transaction Account Definitions`
- Task code: `XLA_MANAGE_TRANSACTION_ACCOUNT_DEFINITION`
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
4. Run `core.data-loader` preflight with `--task-routed` and `--preflight-envelope-output` for the single native FSM ZIP recorded by the task preparation or export. Retain the active Run Book binding and require a verified persisted preflight with `sourceType: FSM`, `taskRouted: true`, and `mappingComplete: true` before invoking Task Hook or presenting approval feedback.
5. Use the file-based [Data Loader Task Hook](../../../../../core/data-loader/task-hook/SKILL.md) `data-load` route with the selected Run Book task context, exact task name, and positive sequence. Evaluate the returned rules, including the [FSM package checks](ora-resource/ora_input_validation.md#field-validation), against the exact final ZIP identified by the persisted preflight. After all applicable validation passes, send the ordered `ruleResults` and the verified ZIP digest as `finalData.archiveSha256` to `build-data-load-preview`.
6. Follow [Data Loader's approval workflow](../../../../../core/data-loader/SKILL.md#task-hook-routing). After authorization, use `approve-data-load-preview` and `verify-approved-data-load-archive` on that same ZIP. Submit through Data Loader using `--approved-preflight-envelope`, the unchanged `taskValidationEnvelope` via `--task-validation-envelope`, and `--approve-upload`.

Use this task metadata when invoking those skills:

- Offering: `Fusion Accounting Hub`
- Functional area / Setup Object: `Accounting Transformation`
- Setup task name: `Manage Transaction Account Definitions`
- Setup task code: `XLA_MANAGE_TRANSACTION_ACCOUNT_DEFINITION`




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

Use the parent functional-area skill `erp.fusion-accounting-hub.accounting-transformation` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
