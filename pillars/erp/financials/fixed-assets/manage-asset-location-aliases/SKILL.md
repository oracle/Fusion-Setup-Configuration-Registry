---
skill_id: "erp.financials.fixed-assets.manage-asset-location-aliases"
name: "Manage Asset Location Aliases Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Asset Location Aliases under the Fixed Assets functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Fixed Assets"
functional_area_code: "FIN_FIXED_ASSETS_DEPLOYED"
task_code: "ORA_FA_MANAGE_ASSET_LOCATION_ALIAS"
task_name: "Manage Asset Location Aliases"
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
version: "0.2.4"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "requested_operation"
  - "alias_rows"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "erp.financials.fixed-assets.manage-system-controls"
  - "erp.financials.fixed-assets.manage-fixed-assets-key-flexfields"
  - "erp.financials.fixed-assets.manage-fixed-assets-flexfield-value-sets"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/fixed-assets/manage-asset-location-aliases/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/fixed-assets/manage-asset-location-aliases/current/"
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
  - "Reads current setup evidence through routed shared services; delegates approved FSM imports to core.data-loader."
required_privileges:
  - "Read access to the selected setup tasks, flexfield and value-set metadata, alias state, and requested language scope."
  - "Task import privileges through core.data-loader for a separately reviewed operation."
---

# Manage Asset Location Aliases Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation
guidance for Manage Asset Location Aliases under Fixed Assets.

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating
setup data for Manage Asset Location Aliases under Fixed Assets.

## CSV Export, Import, and Validation Workflow

1. Export task data with shared.setup-export.task-level-export.
2. Validate task data with shared.validation.setup-data-validator.
3. Validate references with shared.validation.reference-data-validator.
4. Import the approved artifact with core.data-loader.

Use this manifest's task_code, task_name, offering, and functional_area when
invoking those services.

## Resource Routing

Apply the task-local ora-resource files by responsibility:

- ora_input_validation.md: scope, required inputs and field validation.
- ora_reference_lookups.md: resolver mechanics and existing-state classification.
- ora_dependency_readiness.md: prerequisite and final import readiness.
- ora_defaulting_rules.md: defaults and omitted-value handling.
- ora_design_enforcement.md: alias design policy.
- ora_error_handling.md: task-specific failures and execution handoff.

Use the compiled ora_rule_registry.json and its current execution plan.

## Implementation Notes

Use the parent erp.financials.fixed-assets skill for shared previews, approvals,
import scope, encoding, post-import verification and project-state
safeguards. Track artifacts, runs and token usage under the manifest policy.
