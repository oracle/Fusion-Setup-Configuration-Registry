---
skill_id: "hcm.global-payroll.payroll-tools.user-defined-tables"
name: "User-Defined Tables Setup Task Guidance"
description: "Provides task-specific setup guidance for User-Defined Tables under the Payroll Tools functional area."
layer: "pillar"
pillar: "HCM"
offering: "Global Payroll"
functional_area: "Payroll Tools"
functional_area_code: "ORA_PAYROLL_TOOLS"
task_code: "PAY_MANAGE_USER-DEFINED_TABLES"
task_name: "User-Defined Tables"
parent_skill_id: "hcm.global-payroll.payroll-tools"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "HDL"
businessObject: "UserDefinedTable"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-tools/user-defined-tables/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-tools/user-defined-tables/current/"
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

# User-Defined Tables Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `User-Defined Tables` under `Payroll Tools`.

## Setup Task Skill Contract

- task_code: `PAY_MANAGE_USER-DEFINED_TABLES`
- task_name: `User-Defined Tables`
- parent_skill_id: `hcm.global-payroll.payroll-tools`
- pillar: `HCM`
- offering: `Payroll`
- functional_area: `Payroll Tools`
- functional_area_code: `ORA_PAYROLL_TOOLS`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Minimum Release Availability

This task requires the exact target environment's current release to be
**11.13.27.01.0 or later**, inclusive. Before every task-specific operation,
including table and reference reads, metadata requests, sample generation,
export, validation, preparation, preview, or import, execute UDT.LOOKUP_RELEASE
and UDT.CHECK_RELEASE from the compiled ora-resource graph. The lookup contract
is owned by ora-resource/ora_reference_lookups.md; eligibility policy is owned
by ora-resource/ora_design_enforcement.md.

A lower release makes the task unavailable. Missing, invalid, or failed release
verification blocks execution. Both paths stop at UDT.RETURN_ISSUES; no waiver,
alternate route, or registry-readiness override may bypass eligibility.
Informational help may explain availability without executing the task. This
controls FSCR task availability and does not change Fusion server-side API
permissions.

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `User-Defined Tables` under `Payroll Tools`.

## Setup Task Metadata

- Task name: `User-Defined Tables`
- Task code: `PAY_MANAGE_USER-DEFINED_TABLES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

First pass the Minimum Release Availability gate for the exact target environment.

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Global Payroll`
- Functional area / Setup Object: `Payroll Tools`
- Setup task name: `User-Defined Tables`
- Setup task code: `PAY_MANAGE_USER-DEFINED_TABLES`


## Source-System Values

Never request, populate, modify, default, derive, generate, or copy `SourceSystemOwner` or `SourceSystemId` values. Both DAT header attributes are optional: either, both, or neither may be present. Keep editable cells blank when present and pass empty values for any included DAT columns. Missing columns or blank values must not block HDL generation or trigger a prompt. Reject supplied nonblank values without requesting replacements. Apply this to `UserDefinedTable`, `UserDefinedTableColumn`, `UserDefinedTableRow`, and `UserDefinedTableColumnInstance` within their supported operation contracts. Use supported business keys or freshly validated identifiers, never source-key-qualified parent references. Do not copy existing Fusion source keys into the DAT or separately modify them. Follow [Blank Source-System Values Policy](ora-resource/ora_input_validation.md#blank-source-system-values-policy).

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

Use the parent functional-area skill `hcm.global-payroll.payroll-tools` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
