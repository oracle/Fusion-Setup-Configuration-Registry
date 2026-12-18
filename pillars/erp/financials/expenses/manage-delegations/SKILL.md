---
skill_id: "erp.financials.expenses.manage-delegations"
name: "Manage Delegations Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Delegations under the Expenses functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Expenses"
functional_area_code: "FIN_EXPENSES_DEPLOYED"
task_code: "ORA_EXM_MANAGE_DELEGATIONS"
task_name: "Manage Delegations"
parent_skill_id: "erp.financials.expenses"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-delegations/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-delegations/current/"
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
  - "Writes planning, validation, run and token-usage records in the active project workspace."
  - "Authorized exports are delegated to the governed export workflow; the adapter performs local package processing."
required_privileges:
  - "EXM_MANAGE_DELEGATIONS_PRIV"
---

# Manage Delegations Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Delegations` under `Expenses`.

## Setup Task Skill Contract

- task_code: `ORA_EXM_MANAGE_DELEGATIONS`
- task_name: `Manage Delegations`
- parent_skill_id: `erp.financials.expenses`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Expenses`
- functional_area_code: `FIN_EXPENSES_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Delegations` under `Expenses`.

## Setup Task Metadata

- Task name: `Manage Delegations`
- Task code: `ORA_EXM_MANAGE_DELEGATIONS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

The local adapter prepares and checks one individual delegation or a Comments-only update. For identity and candidate scope, read [the task resources](#local-preparation-and-read-order). The adapter consumes reviewed person evidence without querying PersonPVO.

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Reuse reviewed identity evidence through `shared.validation.reference-data-validator`.
4. Use the adapter for offline normalization, archive validation and export reconciliation. Later submission requires a fresh baseline and the governed `core.data-loader` approval workflow.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Expenses`
- Setup task name: `Manage Delegations`
- Setup task code: `ORA_EXM_MANAGE_DELEGATIONS`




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

Use the parent functional-area skill `erp.financials.expenses` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Local preparation and read order

Prepare one individual delegation and a Comments-only update using the local adapter. Read the task resources before following import routing:

1. [Input contract](ora-resource/ora_input_validation.md)
2. [Reference resolution](ora-resource/ora_reference_lookups.md)
3. [Dependencies](ora-resource/ora_dependency_readiness.md)
4. [Defaults](ora-resource/ora_defaulting_rules.md)
5. [Design gates](ora-resource/ora_design_enforcement.md)
6. [Errors](ora-resource/ora_error_handling.md)

The local adapter verifies CSV handling and the controlled record design. A future live run must use a fresh baseline, reviewed person selectors, the governed Data Loader workflow and exact reconciliation. Physical deletion is outside this contract.

Place all output paths for an adapter CLI invocation under the active project's `project/<project-id>/artifacts/` directory. Use one project per invocation and new filenames for reports, blueprints and ZIPs. The adapter rejects output paths outside that directory, through linked directories, or pointing to an existing file.

The verified business-object registration is ORA_EXM_DELEGATIONS, using EXM_DELEGATIONS.xml and /SetupDelegationsVO/SetupDelegationsVORow. The CSV member is ORA_EXM_DELEGATIONS.csv with ASM_SETUP_CSV_METADATA.xml. Keep businessObject empty for FSM routing; use the exact package metadata identity. Internal surrogate keys are not portable user inputs.

The active Run Book owns inputs and orchestration. Data Loader owns package processing, immutable preview, approval and writes. Follow the selected core's current retention and status protocol; this skill never authorizes a direct service call or retry. Verify the effective privilege for the actual authenticated identity before an authorized export. Do not create security grants as a side effect.

Opening the setup UI can run and commit maintenance. Treat UI inspection according to its actual side effects. Import can have conditional notification behavior; do not promise notification-free execution.

For a blocked request, return the requested operation, unresolved contract or resolver, affected fields, source references, and next evidence needed in the validation result. Record no candidate or import handoff and no successful mutation. Persist sanitized planning evidence using the declared project services and workspace locations; do not persist tokens, credentials, or copied export rows in diagnostic records. Export artifacts belong only in the active project's exports folder through the export workflow.
