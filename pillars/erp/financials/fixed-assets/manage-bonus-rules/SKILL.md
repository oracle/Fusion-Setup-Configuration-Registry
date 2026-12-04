---
skill_id: "erp.financials.fixed-assets.manage-bonus-rules"
name: "Manage Bonus Rules Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Bonus Rules under the Fixed Assets functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Fixed Assets"
functional_area_code: "FIN_FIXED_ASSETS_DEPLOYED"
task_code: "FA_MANAGE_BONUS_RULE"
task_name: "Manage Bonus Rules"
parent_skill_id: "erp.financials.fixed-assets"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.1.1"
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
  - "erp.financials.fixed-assets.manage-fixed-assets-flexfield-value-sets"
  - "erp.financials.fixed-assets.manage-asset-calendars"
uses_core:
  - "core.fusion-api.apps-common.descriptive-flexfields"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/fixed-assets/manage-bonus-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/fixed-assets/manage-bonus-rules/current/"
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
  - "Routes authorized task exports through the shared exporter and approved immutable FSM imports through core.data-loader."
required_privileges:
  - "Fusion access appropriate to the selected Bonus Rules export/import and reference-verification operation."
---

# Manage Bonus Rules Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Bonus Rules` under `Fixed Assets`.

## Setup Task Skill Contract

- task_code: `FA_MANAGE_BONUS_RULE`
- task_name: `Manage Bonus Rules`
- parent_skill_id: `erp.financials.fixed-assets`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Fixed Assets`
- functional_area_code: `FIN_FIXED_ASSETS_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, creating, comparing, exporting, importing, or validating setup data for `Manage Bonus Rules` under `Fixed Assets`. Follow [Creation Scope](ora-resource/ora_input_validation.md#creation-scope); existing-rule updates, deletion and rate additions are outside the current route.

## Setup Task Metadata

- Task name: `Manage Bonus Rules`
- Task code: `FA_MANAGE_BONUS_RULE`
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
4. Import the approved immutable package with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Fixed Assets`
- Setup task name: `Manage Bonus Rules`
- Setup task code: `FA_MANAGE_BONUS_RULE`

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

Use the parent functional-area skill `erp.financials.fixed-assets` for functional-area sequencing, scope decisions, approval, import-status, and project-state safeguards. Track token usage for any generated project artifact or skill-run record using the manifest policy.

Apply the task-local `ora-resource` rules for input validation, defaults, reference lookups, dependency readiness, design enforcement and error handling. Final Import Readiness is owned by dependency readiness; the error-handling execution gate consumes that result before parent/Data Loader handoff. Keep technical export and package metadata internal.
