---
skill_id: "erp.financials.fixed-assets.manage-asset-distribution-sets"
name: "Manage Asset Distribution Sets Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Asset Distribution Sets under the Fixed Assets functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Fixed Assets"
functional_area_code: "FIN_FIXED_ASSETS_DEPLOYED"
task_code: "FA_MANAGE_DISTRIBUTION_SET"
task_name: "Manage Asset Distribution Sets"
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
version: "0.2.2"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "requested_operation"
  - "distribution_set_headers"
  - "distribution_set_lines"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "erp.financials.fixed-assets.manage-asset-books"
  - "erp.financials.fixed-assets.manage-asset-locations"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/fixed-assets/manage-asset-distribution-sets/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/fixed-assets/manage-asset-distribution-sets/current/"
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
  - "Reads current book, ledger, account, location and requested person evidence through declared services; delegates approved FSM imports to core.data-loader."
required_privileges:
  - "Read access to the selected book and ledger, account combinations, Assets locations, optional public workers and setup-task exports."
  - "Task import privileges through core.data-loader for a separately reviewed artifact."
---

# Manage Asset Distribution Sets Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Asset Distribution Sets` under `Fixed Assets`.

## Setup Task Skill Contract

- task_code: `FA_MANAGE_DISTRIBUTION_SET`
- task_name: `Manage Asset Distribution Sets`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Asset Distribution Sets` under `Fixed Assets`.

## Setup Task Metadata

- Task name: `Manage Asset Distribution Sets`
- Task code: `FA_MANAGE_DISTRIBUTION_SET`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Obtain a template/spec package with `shared.setup-export.task-level-export`
   only when package-shape evidence is needed. Obtain populated task data only
   when the applicable task-specific `ora-resource` rule selects it.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Fixed Assets`
- Setup task name: `Manage Asset Distribution Sets`
- Setup task code: `FA_MANAGE_DISTRIBUTION_SET`

## Resource Routing

Apply the task-local ora-resource files by responsibility:

- ora_input_validation.md: scope, required inputs and field validation.
- ora_reference_lookups.md: resolver mechanics and existing-state classification.
- ora_dependency_readiness.md: prerequisite and final import readiness.
- ora_defaulting_rules.md: defaults and omitted-value handling.
- ora_design_enforcement.md: permitted design and business changes.
- ora_error_handling.md: task-specific failures and execution handoff.

Use the compiled ora_rule_registry.json and its current execution plan.

## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`
- `requested_operation`
- `distribution_set_headers`
- `distribution_set_lines`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent erp.financials.fixed-assets skill for shared previews, approvals,
import scope, encoding, post-import verification and project-state safeguards.
Track artifacts, runs and token usage under the manifest policy.
