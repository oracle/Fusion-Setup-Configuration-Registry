---
skill_id: "hcm.succession-management-and-talent-pool.succession-management-and-talent-pool-common.manage-profile-options"
name: "Manage Profile Options Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Profile Options under the Succession Management and Talent Pool Common functional area."
layer: "pillar"
pillar: "HCM"
offering: "Succession Management and Talent Pool"
functional_area: "Succession Management and Talent Pool Common"
functional_area_code: "ORA_SUCCESSION_MANAGEMENT_COMMON"
task_code: "FND_MANAGE_PROFILE_OPTIONS"
task_name: "Manage Profile Options"
parent_skill_id: "hcm.succession-management-and-talent-pool.succession-management-and-talent-pool-common"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM succession management and talent pool pillar team"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/succession-management-and-talent-pool/succession-management-and-talent-pool-common/manage-profile-options/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/succession-management-and-talent-pool/succession-management-and-talent-pool-common/manage-profile-options/current/"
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

# Manage Profile Options Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Profile Options` under `Succession Management and Talent Pool Common`.

## Setup Task Skill Contract

- task_code: `FND_MANAGE_PROFILE_OPTIONS`
- task_name: `Manage Profile Options`
- parent_skill_id: `hcm.succession-management-and-talent-pool.succession-management-and-talent-pool-common`
- pillar: `HCM`
- offering: `Succession Management and Talent Pool`
- functional_area: `Succession Management and Talent Pool Common`
- functional_area_code: `ORA_SUCCESSION_MANAGEMENT_COMMON`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Profile Options` under `Succession Management and Talent Pool Common`.

## Setup Task Metadata

- Task name: `Manage Profile Options`
- Task code: `FND_MANAGE_PROFILE_OPTIONS`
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

- Offering: `Succession Management and Talent Pool`
- Functional area / Setup Object: `Succession Management and Talent Pool Common`
- Setup task name: `Manage Profile Options`
- Setup task code: `FND_MANAGE_PROFILE_OPTIONS`

## Redwood Succession Scope

Oracle's [Enable Succession Organization Charts](https://docs.oracle.com/en/cloud/saas/talent-management/fahsm/enable-succession-organization-charts.html) and [Set Up Suggested Successor](https://docs.oracle.com/en/cloud/saas/talent-management/fahsm/set-up-suggested-successor.html) configure existing succession profile **values** through `Manage Administrator Profile Values`. Use the [profile-values skill](../manage-administrator-profile-values/SKILL.md) for those settings. The guide does not direct implementers to create or edit profile-option definitions through this `Manage Profile Options` task.




## Redwood Talent Pool Scope

The supplied Oracle guide **Implement talent pools for Redwood** (`G58510-01`,
2026) calls for enabling Redwood Talent Pool pages through existing profile
values. Use [Manage Administrator Profile Values](../manage-administrator-profile-values/SKILL.md#redwood-talent-pool-profile-values)
for global/page enablement, release-specific checks, and effective-value
verification. This requirement does not call for creating or editing
profile-option definitions through this task.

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

Use the parent functional-area skill `hcm.succession-management-and-talent-pool.succession-management-and-talent-pool-common` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
