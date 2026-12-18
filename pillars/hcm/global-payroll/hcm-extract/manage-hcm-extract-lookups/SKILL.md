---
skill_id: "hcm.global-payroll.hcm-extract.manage-hcm-extract-lookups"
name: "Manage HCM Extract Lookups Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage HCM Extract Lookups under the HCM Extract functional area."
layer: "pillar"
pillar: "HCM"
offering: "Global Payroll"
functional_area: "HCM Extract"
functional_area_code: "ORA_HCM_EXTRACT"
task_code: "PER_MANAGE_EXTRACT_LOOKUPS"
task_name: "Manage HCM Extract Lookups"
parent_skill_id: "hcm.global-payroll.hcm-extract"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM global payroll pillar team"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/hcm-extract/manage-hcm-extract-lookups/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/hcm-extract/manage-hcm-extract-lookups/current/"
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
    - "11.13.27.01.0 or later"
side_effects: []
required_privileges: []
---

# Manage HCM Extract Lookups Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage HCM Extract Lookups` under `HCM Extract`.

## Setup Task Skill Contract

- task_code: `PER_MANAGE_EXTRACT_LOOKUPS`
- task_name: `Manage HCM Extract Lookups`
- parent_skill_id: `hcm.global-payroll.hcm-extract`
- pillar: `HCM`
- offering: `Payroll`
- functional_area: `HCM Extract`
- functional_area_code: `ORA_HCM_EXTRACT`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Minimum Release Availability

This task requires the exact target environment's current release to be
**11.13.27.01.0 or later**, inclusive. Before every task-specific operation,
including extract and reference reads, metadata requests, sample generation,
export, validation, preparation, preview, or import, execute HCM_EXT_LOOKUPS.LOOKUP_RELEASE
and HCM_EXT_LOOKUPS.CHECK_RELEASE from the compiled ora-resource graph. The lookup contract
is owned by ora-resource/ora_reference_lookups.md; eligibility policy is owned
by ora-resource/ora_design_enforcement.md.

A lower release makes the task unavailable. Missing, invalid, or failed release
verification blocks execution. Both paths stop at HCM_EXT_LOOKUPS.RELEASE_BLOCKED; no waiver,
alternate route, or registry-readiness override may bypass eligibility.
Informational help may explain availability without executing the task. This
controls FSCR task availability and does not change Fusion server-side API
permissions.

After HCM_EXT_LOOKUPS.RELEASE_ELIGIBLE, continue through the existing task
metadata routing below. The release preflight grants no task-execution or
mutation authorization; all normal workflow prerequisites and approvals remain required.

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage HCM Extract Lookups` under `HCM Extract`.

## Setup Task Metadata

- Task name: `Manage HCM Extract Lookups`
- Task code: `PER_MANAGE_EXTRACT_LOOKUPS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

First pass the Minimum Release Availability gate for the exact target environment.

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Global Payroll`
- Functional area / Setup Object: `HCM Extract`
- Setup task name: `Manage HCM Extract Lookups`
- Setup task code: `PER_MANAGE_EXTRACT_LOOKUPS`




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

Use the parent functional-area skill `hcm.global-payroll.hcm-extract` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
