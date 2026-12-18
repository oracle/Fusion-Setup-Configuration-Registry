---
skill_id: "hcm.hcm-communicate.employee-communications.manage-communicate-info"
name: "Manage Communicate Info Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Communicate Info under the Employee Communications functional area."
layer: "pillar"
pillar: "HCM"
offering: "HCM Communicate"
functional_area: "Employee Communications"
functional_area_code: "ORA_IRC_EMPLOYEE_CAMPAIGNS"
task_code: "ORA_IRC_EMP_CAMP_INFORMATION"
task_name: "Manage Communicate Info"
parent_skill_id: "hcm.hcm-communicate.employee-communications"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM hcm communicate pillar team"
version: "0.3.0"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-communicate/employee-communications/manage-communicate-info/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-communicate/employee-communications/manage-communicate-info/current/"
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

# Manage Communicate Info Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Communicate Info` under `Employee Communications`.

## Setup Task Skill Contract

- task_code: `ORA_IRC_EMP_CAMP_INFORMATION`
- task_name: `Manage Communicate Info`
- parent_skill_id: `hcm.hcm-communicate.employee-communications`
- pillar: `HCM`
- offering: `HCM Communicate`
- functional_area: `Employee Communications`
- functional_area_code: `ORA_IRC_EMPLOYEE_CAMPAIGNS`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Communicate Info` under `Employee Communications`.

## Capabilities

- Check the current campaign-numbering setup.
- Change campaign numbering to Automatic or Manual.
- Set a new campaign starting number when the user provides one.
- Keep the existing starting number when only the numbering method changes.

This capability applies only to campaign numbering.

## Example Requests

- “Use automatic campaign numbering and keep the current starting number.”
- “Set manual campaign numbering with a starting number of `1000`.”
- “Show me the current campaign-numbering setup.”

## Setup Task Metadata

- Task name: `Manage Communicate Info`
- Task code: `ORA_IRC_EMP_CAMP_INFORMATION`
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

## Prompt Example

**Prompt:** I don't want to manually populate campaign numbers when creating
new campaigns, can you configure Communicate's campaign numbering system to
automatic?

**Response behavior:** Confirm that campaign numbering can be set to
Automatic, preserve the current starting number, and prepare the governed
change for review before it is submitted. Do not change any other campaign
numbering setting.

Use this task metadata when invoking those skills:

- Offering: `HCM Communicate`
- Functional area / Setup Object: `Employee Communications`
- Setup task name: `Manage Communicate Info`
- Setup task code: `ORA_IRC_EMP_CAMP_INFORMATION`




## Prepare setup data for approval

Follow the [setup data session contract](../references/communicate-setup-data-session.md).
Supported task operations: `numbering-update`.
The offering-local adapter preserves unchanged Core and this task's business rules.
Do not use legacy offline artifact builders for live candidate preparation.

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

Use the parent functional-area skill `hcm.hcm-communicate.employee-communications` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
