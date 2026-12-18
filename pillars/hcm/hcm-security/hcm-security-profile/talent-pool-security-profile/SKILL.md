---
skill_id: "hcm.hcm-security.hcm-security-profile.talent-pool-security-profile"
name: "Talent Pool Security Profile Setup Task Guidance"
description: "Provides task-specific setup guidance for Talent Pool Security Profile under the HCM Security Profile functional area."
layer: "pillar"
pillar: "HCM"
offering: "HCM Security"
functional_area: "HCM Security Profile"
functional_area_code: "ORA_HCM_SECURITY_PROFILE"
task_code: "ORA_HRM_TALENT_POOL_SECURITY_PROFILE"
task_name: "Talent Pool Security Profile"
parent_skill_id: "hcm.hcm-security.hcm-security-profile"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM hcm security pillar team"
version: "0.1.2"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-security/hcm-security-profile/talent-pool-security-profile/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-security/hcm-security-profile/talent-pool-security-profile/current/"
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

# Talent Pool Security Profile Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Talent Pool Security Profile` under `HCM Security Profile`.

## Setup Task Skill Contract

- task_code: `ORA_HRM_TALENT_POOL_SECURITY_PROFILE`
- task_name: `Talent Pool Security Profile`
- parent_skill_id: `hcm.hcm-security.hcm-security-profile`
- pillar: `HCM`
- offering: `HCM Security`
- functional_area: `HCM Security Profile`
- functional_area_code: `ORA_HCM_SECURITY_PROFILE`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Talent Pool Security Profile` under `HCM Security Profile`.

## Setup Task Metadata

- Task name: `Talent Pool Security Profile`
- Task code: `ORA_HRM_TALENT_POOL_SECURITY_PROFILE`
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

- Offering: `HCM Security`
- Functional area / Setup Object: `HCM Security Profile`
- Setup task name: `Talent Pool Security Profile`
- Setup task code: `ORA_HRM_TALENT_POOL_SECURITY_PROFILE`




## Existing Profile Updates

For an explicit update, require the exact existing profile name and requested
enable/disable choice or additive Business Unit, Department, or Job Family
changes. Explicitly enabling the corresponding SecureBy flag is supported only
with a requested addition in that dimension. Removal, replacement, renaming,
other parent-field edits, and disabling a SecureBy flag are unsupported and
must return issues; omitting a relationship never deletes it. Use the update
branch in the task rule registry; do not
apply new-profile name uniqueness or blank-parent-ID defaults to an update.
Resolve the current profile and scope relationships through the declared
read-only lookups before preparing a load. Preserve unrelated current settings.
The update branch validates preparation only; it does not perform a write.
Use core.data-loader for source validation, the immutable preview, approval,
and submission. Do not switch from FSM to HDL or direct REST as a fallback.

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

Use the parent functional-area skill `hcm.hcm-security.hcm-security-profile` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
