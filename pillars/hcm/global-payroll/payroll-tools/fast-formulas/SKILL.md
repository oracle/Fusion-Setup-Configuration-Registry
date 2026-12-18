---
skill_id: "hcm.global-payroll.payroll-tools.fast-formulas"
name: "Fast Formulas Setup Task Guidance"
description: "Provides task-specific setup guidance for Fast Formulas under the Payroll Tools functional area."
layer: "pillar"
pillar: "HCM"
offering: "Global Payroll"
functional_area: "Payroll Tools"
functional_area_code: "ORA_PAYROLL_TOOLS"
task_code: "PAY_MANAGE_FAST_FORMULA"
task_name: "Fast Formulas"
parent_skill_id: "hcm.global-payroll.payroll-tools"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "HDL"
businessObject: "FastFormula"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-tools/fast-formulas/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-tools/fast-formulas/current/"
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

# Fast Formulas Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Fast Formulas` under `Payroll Tools`.

## Setup Task Skill Contract

- task_code: `PAY_MANAGE_FAST_FORMULA`
- task_name: `Fast Formulas`
- parent_skill_id: `hcm.global-payroll.payroll-tools`
- pillar: `HCM`
- offering: `Payroll`
- functional_area: `Payroll Tools`
- functional_area_code: `ORA_PAYROLL_TOOLS`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Fast Formulas` under `Payroll Tools`.

When formula source must first be generated or refined from business requirements,
route to [Formula Generation with Codex](formula-generation/SKILL.md). That
authoring subworkflow resolves the Formula Type and starter template, prepares
language context and produces a reviewed source artifact. Return here for the
existing HDL import and compilation workflow; generation alone does not create
or compile a formula in Fusion.

## Setup Task Metadata

- Task name: `Fast Formulas`
- Task code: `PAY_MANAGE_FAST_FORMULA`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Global Payroll`
- Functional area / Setup Object: `Payroll Tools`
- Setup task name: `Fast Formulas`
- Setup task code: `PAY_MANAGE_FAST_FORMULA`


## Source-System Values

Never request, populate, modify, default, derive, generate, or copy `SourceSystemOwner` or `SourceSystemId` values. Keep editable values blank when present. Both DAT header attributes are optional: either, both, or neither may be present. Pass an empty value for each included source-key column. Missing columns or blank source-key input must not block generation; never add columns solely to satisfy this policy. Reject supplied nonblank values without asking for replacements. Use supported business keys or freshly validated existing-record identifiers, never source-key-qualified parent references. Do not copy existing Fusion source keys into the DAT or perform a separate update to them. Apply this policy within the supported MERGE contract; it does not enable DELETE. Follow [Blank Source-System Values Policy](ora-resource/ora_input_validation.md#blank-source-system-values-policy).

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
