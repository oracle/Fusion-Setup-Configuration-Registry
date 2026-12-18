---
skill_id: "hcm.global-payroll.payroll-definition-and-calendar.payroll-definitions"
name: "Payroll Definitions Setup Task Guidance"
description: "Provides task-specific setup guidance for Payroll Definitions under the Payroll Definition and Calendar functional area."
layer: "pillar"
pillar: "HCM"
offering: "Global Payroll"
functional_area: "Payroll Definition and Calendar"
functional_area_code: "ORA_PAYROLL_DEFINITION_AND_CALENDAR"
task_code: "PAY_MANAGE_PAYROLL_DEFINITIONS"
task_name: "Payroll Definitions"
parent_skill_id: "hcm.global-payroll.payroll-definition-and-calendar"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "HDL"
businessObject: "PayrollDefinition"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM global payroll pillar team"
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
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-definition-and-calendar/payroll-definitions/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-definition-and-calendar/payroll-definitions/current/"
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

# Payroll Definitions Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Payroll Definitions` under `Payroll Definition and Calendar`.

## Setup Task Skill Contract

- task_code: `PAY_MANAGE_PAYROLL_DEFINITIONS`
- task_name: `Payroll Definitions`
- parent_skill_id: `hcm.global-payroll.payroll-definition-and-calendar`
- pillar: `HCM`
- offering: `Payroll`
- functional_area: `Payroll Definition and Calendar`
- functional_area_code: `ORA_PAYROLL_DEFINITION_AND_CALENDAR`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Payroll Definitions` under `Payroll Definition and Calendar`.

## Setup Task Metadata

- Task name: `Payroll Definitions`
- Task code: `PAY_MANAGE_PAYROLL_DEFINITIONS`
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
- Functional area / Setup Object: `Payroll Definition and Calendar`
- Setup task name: `Payroll Definitions`
- Setup task code: `PAY_MANAGE_PAYROLL_DEFINITIONS`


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

When a ledger is supplied, resolve its exact name or ID through `resolve_payroll_ledger_by_ldg` in [Reference Lookups](ora-resource/ora_reference_lookups.md#ledger-lookup). That procedure uses the configured pod's live ledger LOV contract and maps a confirmed ID to the supported HDL field. Ledger omission remains supported; a supplied display name must not be assumed to be LedgerCode. Resolve payroll eligibility separately when required by target configuration.

Use the parent functional-area skill `hcm.global-payroll.payroll-definition-and-calendar` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
