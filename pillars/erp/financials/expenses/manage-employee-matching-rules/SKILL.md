---
skill_id: "erp.financials.expenses.manage-employee-matching-rules"
name: "Manage Employee Matching Rules"
description: "Generates an environment-specific Excel input workbook and validates employee matching lookup changes for corporate cards."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Expenses"
functional_area_code: "FIN_EXPENSES_DEPLOYED"
task_code: "EXM_MANAGE_EMPLOYEE_MATCHING_RULES"
task_name: "Manage Employee Matching Rules"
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
  - "fusion_environment_context"
  - "input_workbook (optional)"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "generated_intake_workbook"
  - "workbook_preflight"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-employee-matching-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-employee-matching-rules/current/"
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
  - "Reads target lookup metadata through the shared Fusion REST client."
  - "Writes the generated workbook in the active project workspace."
required_privileges:
  - "Permission to view the EXM_EMP_MATCH_RULE standard lookup on the selected environment."
---

# Manage Employee Matching Rules Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Employee Matching Rules` under `Expenses`.

## Setup Task Skill Contract

- task_code: `EXM_MANAGE_EMPLOYEE_MATCHING_RULES`
- task_name: `Manage Employee Matching Rules`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Employee Matching Rules` under `Expenses`.

## Excel intake and lookup preflight

1. Resolve the active project and the selected Fusion environment. Verify their identity using the active connection configuration. Use the [lookup rule](ora-resource/ora_reference_lookups.md) to generate a workbook in the project's artifacts directory and provide that workbook to the implementor. The [blank template](assets/ManageEmployeeMatchingRules_Input.xlsx) provides the layout for offline review.
2. Ask the implementor to select one existing lookup code per row and supply Meaning, Description, or Display Sequence for review. Blank update fields preserve their current values. Keep the worksheet names and header row.
3. Validate the returned workbook using the same selected environment. Preflight reads the live configuration level and code inventory again. It catches missing existing codes, repeated rows, invalid input types, and protected fields supplied through an older workbook. The workbook's Lookup Values sheet is for selection only.
4. Return the normalized rows as a validation result. Use the task's FSM adapter with the exact-task template and current-data export. Resolve each row to the exported lookup type, code, view application ID, and set. The adapter copies untouched business fields. Follow the Data Loader workflow below for approval and verification.

<!-- fscr-supported-operations: update -->
<!-- fscr-update-fields: FUN_APP_GENERIC_LOOKUP::Description, FUN_APP_GENERIC_LOOKUP::DisplaySequence, FUN_APP_GENERIC_LOOKUP::Meaning -->

Use the supported Expenses workbook Python environment described in the
[Expenses skill](../SKILL.md). Run the helper only through the selected
read-only lookup workflow. The properties file must belong to the selected
environment. Verify the approved signed-in Fusion account through the core
authentication workflow before reading lookups, especially after a user switch.
The workbook helper uses that cached session for every page. Reauthenticate
through core authentication if the session expires or loses access.

```bash
"$FSCR_WORKBOOK_PYTHON" pillars/erp/financials/expenses/manage-employee-matching-rules/scripts/lookup_workbook.py \
  template --project <initialized-project> --environment <name> --properties <environment-properties-file> \
  --output <project-artifact-folder>/ManageEmployeeMatchingRules_Input.xlsx

"$FSCR_WORKBOOK_PYTHON" pillars/erp/financials/expenses/manage-employee-matching-rules/scripts/lookup_workbook.py \
  validate --environment <name> --properties <environment-properties-file> <completed-workbook.xlsx>
```

`ready_for_review` means workbook and lookup preflight passed. Reload the
lookup for each workbook generation and validation. Preserve the result in the
active project and follow the task rule registry before preview.

Run the offline adapter from a supported Expenses runtime with
directory-relative no-follow file operations. Use new output names in the
selected project's artifacts directory for candidates, previews, and reports.

## Data Loader and translation verification

- Use the active Run Book and Data Loader to submit the independently validated FSM ZIP after approval. Select the FSM file-import route with `sourceType: FSM`. The package updates the selected base lookup-code row. The translation CSV has headers and no submitted translation operations.
- A Display Sequence-only update preserved the other business fields and both full translation rows in the subsequent FSM export. Separate Meaning and Description updates persisted and synchronized the corresponding American English source-language values. The Korean translation and other business fields were preserved in both tests. Include the possible source-language change in the design preview for a text update and confirm it before packaging.
- A confirmed restore can carry an explicit empty Description in the normalized FSM design. A blank workbook cell continues to mean preserve the current value. In the restore test, the live lookup confirmed that the explicit clear persisted.
- After the load succeeds, export the exact task again. Compare the selected code and exact translation identities against the baseline. Report system-managed audit changes separately. When the export fails, the same lookup code in **Manage Standard Lookups** exposes Meaning, Description, and Source Language through **Translation Editor**. Record that UI comparison as evidence for those fields. Full export-column comparison remains pending a successful export.

## Setup Task Metadata

- Task name: `Manage Employee Matching Rules`
- Task code: `EXM_MANAGE_EMPLOYEE_MATCHING_RULES`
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
4. After the exact FSM package and requested lifecycle behavior are qualified, use the active Run Book and `core.data-loader` for the governed import.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Expenses`
- Setup task name: `Manage Employee Matching Rules`
- Setup task code: `EXM_MANAGE_EMPLOYEE_MATCHING_RULES`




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
