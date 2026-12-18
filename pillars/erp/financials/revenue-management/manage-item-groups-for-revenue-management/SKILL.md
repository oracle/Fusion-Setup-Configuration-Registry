---
skill_id: "erp.financials.revenue-management.manage-item-groups-for-revenue-management"
name: "Manage Item Groups for Revenue Management Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Item Groups for Revenue Management under the Revenue Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Revenue Management"
functional_area_code: "ORA_VRM_REVENUE_MANAGEMENT"
task_code: "ORA_VRM_MANAGE_REVENUE_ITEM_GROUPS"
task_name: "Manage Item Groups for Revenue Management"
parent_skill_id: "erp.financials.revenue-management"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-management/manage-item-groups-for-revenue-management/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-management/manage-item-groups-for-revenue-management/current/"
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

# Manage Item Groups for Revenue Management Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Item Groups for Revenue Management` under `Revenue Management`.

## Setup Task Skill Contract

- task_code: `ORA_VRM_MANAGE_REVENUE_ITEM_GROUPS`
- task_name: `Manage Item Groups for Revenue Management`
- parent_skill_id: `erp.financials.revenue-management`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Revenue Management`
- functional_area_code: `ORA_VRM_REVENUE_MANAGEMENT`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Item Groups for Revenue Management` under `Revenue Management`.

## Setup Task Metadata

- Task name: `Manage Item Groups for Revenue Management`
- Task code: `ORA_VRM_MANAGE_REVENUE_ITEM_GROUPS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

When the build returns `NO_OP`, the current export already satisfies the request. Record completion and stop before package validation, approval, or import.

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Revenue Management`
- Setup task name: `Manage Item Groups for Revenue Management`
- Setup task code: `ORA_VRM_MANAGE_REVENUE_ITEM_GROUPS`




## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`

## Outputs

For local adapter commands, use fresh output names under the implementation project containing the source export. For standalone exports, outputs default to the source directory. Pass `--workspace-root` to select another authorized existing directory. Include reports in the same workspace.

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `erp.financials.revenue-management` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Source-Backed Task Behavior

- Select the group by Name. For an assignment, supply its parent group, organization code, item number and original start date. Compare the requested end date to that start date. A same-day assignment is valid. Preserve existing translations and all unrelated groups and assignments. Hold rename, reassignment, deletion, direct translation edits and flexfield changes until their import behavior is verified.

- Use a fresh export for the target environment and release. Route an approved immutable candidate through the Run Book and Data Loader. Check persisted rows after import before recording completion. A status value has no qualified fixed list in this skill. A changed Status requires its own field authority. Group names longer than 60 ASCII positions exceed the persistence column width; verify multibyte limits in the target deployment.

- When restoring an assignment, use the original exact-task export for its EndDate. If the original cell was blank, explicitly clear EndDate on that assignment and verify the blank value in a fresh export. Stop if the current end date differs from the forward change.

For an assignment import, include its parent in ORA_VRM_ITEM_GROUP.csv once. Copy the existing parent from the current export, preserve its business fields, and clear audit fields. An assignment submitted without its parent can be skipped even when Data Loader reports success. Verify the assignment itself in a fresh task export.

## Operation declarations

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: ORA_VRM_ITEM_GROUP::Name, ORA_VRM_ITEM_GROUP_ASSIGNMENT::ORA_VRM_ITEM_GROUP.Name, ORA_VRM_ITEM_GROUP_ASSIGNMENT::OrganizationCode, ORA_VRM_ITEM_GROUP_ASSIGNMENT::ItemNumber, ORA_VRM_ITEM_GROUP_ASSIGNMENT::StartDate, ORA_VRM_ITEM_GROUP_ASSIGNMENT::EndDate -->
<!-- fscr-update-fields: ORA_VRM_ITEM_GROUP_ASSIGNMENT::EndDate -->
