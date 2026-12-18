---
skill_id: "hcm.global-payroll.elements-earnings-and-deductions.element-classifications"
name: "Element Classifications Setup Task Guidance"
description: "Provides task-specific setup guidance for Element Classifications under the Elements, Earnings and Deductions functional area."
layer: "pillar"
pillar: "HCM"
offering: "Global Payroll"
functional_area: "Elements, Earnings and Deductions"
functional_area_code: "ORA_ELEMENTS_EARNINGS_AND_DEDUCTIONS"
task_code: "PAY_MANAGE_ELEMENT_CLASSIFICATIONS"
task_name: "Element Classifications"
parent_skill_id: "hcm.global-payroll.elements-earnings-and-deductions"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/elements-earnings-and-deductions/element-classifications/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/elements-earnings-and-deductions/element-classifications/current/"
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

# Element Classifications Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Element Classifications` under `Elements, Earnings and Deductions`.

## Setup Task Skill Contract

- task_code: `PAY_MANAGE_ELEMENT_CLASSIFICATIONS`
- task_name: `Element Classifications`
- parent_skill_id: `hcm.global-payroll.elements-earnings-and-deductions`
- pillar: `HCM`
- offering: `Payroll`
- functional_area: `Elements, Earnings and Deductions`
- functional_area_code: `ORA_ELEMENTS_EARNINGS_AND_DEDUCTIONS`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Minimum Release Availability

This task requires the exact target environment's current release to be
**11.13.27.01.0 or later**, inclusive. Before every task-specific operation,
including element and reference reads, metadata requests, sample generation,
export, validation, preparation, preview, or import, execute ELE_CLASS.LOOKUP_RELEASE
and ELE_CLASS.CHECK_RELEASE from the compiled ora-resource graph. The lookup contract
is owned by ora-resource/ora_reference_lookups.md; eligibility policy is owned
by ora-resource/ora_design_enforcement.md.

A lower release makes the task unavailable. Missing, invalid, or failed release
verification blocks execution. Both paths stop at ELE_CLASS.RELEASE_BLOCKED; no waiver,
alternate route, or registry-readiness override may bypass eligibility.
Informational help may explain availability without executing the task. This
controls FSCR task availability and does not change Fusion server-side API
permissions.

After ELE_CLASS.RELEASE_ELIGIBLE, continue through the existing task metadata
routing below. The release preflight grants no task-execution or mutation
authorization; all normal workflow prerequisites and approvals remain required.

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Element Classifications` under `Elements, Earnings and Deductions`.

## Setup Task Metadata

- Task name: `Element Classifications`
- Task code: `PAY_MANAGE_ELEMENT_CLASSIFICATIONS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`

## CSV Export, Import, and Validation Workflow

First pass the Minimum Release Availability gate for the exact target environment.

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Global Payroll`
- Functional area / Setup Object: `Elements, Earnings and Deductions`
- Setup task name: `Element Classifications`
- Setup task code: `PAY_MANAGE_ELEMENT_CLASSIFICATIONS`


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

Use the parent functional-area skill `hcm.global-payroll.elements-earnings-and-deductions` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
