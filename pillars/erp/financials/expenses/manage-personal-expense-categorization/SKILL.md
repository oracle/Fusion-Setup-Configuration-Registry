---
skill_id: "erp.financials.expenses.manage-personal-expense-categorization"
name: "Manage Personal Expense Categorization Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Personal Expense Categorization under the Expenses functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Expenses"
functional_area_code: "FIN_EXPENSES_DEPLOYED"
task_code: "ORA_EXM_MANAGE_PERSONAL_EXPENSE"
task_name: "Manage Personal Expense Categorization"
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
  - "environment_input_workbook"
  - "candidate_preview"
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
  - "core.fusion-api.apps-common.lookups"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-personal-expense-categorization/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-personal-expense-categorization/current/"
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
  - "Reads eligible lookups from the selected Fusion environment and writes local project artifacts."
required_privileges:
  - "Read the three Expenses standard lookups and export the selected setup task."
---

# Manage Personal Expense Categorization Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Personal Expense Categorization` under `Expenses`.

## Setup Task Skill Contract

- task_code: `ORA_EXM_MANAGE_PERSONAL_EXPENSE`
- task_name: `Manage Personal Expense Categorization`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Personal Expense Categorization` under `Expenses`.

## Workbook intake and preflight

Start by confirming the destination and initialized project. When the user has
no workbook, generate one and provide its link before asking for classification
rows. Use the selected project's approved Fusion profile and authenticated
session through the core OAuth and REST workflow. Verify the approved
signed-in Fusion account before lookup collection, especially after a user
switch. Every page uses the same cached session. Reauthenticate through core
authentication if the session expires or loses access. The workbook contains
Merchant Category Codes and Card Expense Types input sheets plus Lookup
Choices. On either input sheet, select a literal Lookup Code and a Personal
choice starting in row 5. Use `Y` to mark a code personal and `N` to clear
its personal classification. Submit the completed workbook.

Use the externally provisioned Expenses workbook Python environment for
workbook generation, preview, and parsing.
Run artifact-writing commands where directory-relative no-follow file operations
are available. Use new output names under the selected project's artifacts directory.

```text
python <task-directory>/scripts/categorization_workbook.py workbook
  --project <project> --environment <name> --properties <profile>
  --output <project>/artifacts/<run>/ManagePersonalExpenseCategorization_Input.xlsx
```

When the workbook returns, obtain fresh current-data and template exports with
`shared.setup-export.task-level-export` and retain both under the same
project's exports. The prepare command rereads all three lookup collections.
It validates the complete workbook against that fresh destination evidence
and the task export before assembling a candidate.

```text
python <task-directory>/scripts/categorization_workbook.py prepare
  --project <project> --environment <name> --properties <profile>
  --input <completed-workbook> --template <template-export.zip> --baseline <current-export.zip>
  --output <project>/artifacts/<new-run>
```

Review `preview.json` and the candidate before invoking Data Loader. A
`NO_OP` preview has no candidate. If `requiresLiveNoQualification` is true,
hold that candidate for qualification of the No change against a fresh
post-import export in a governed test. Bring the validated local candidate
and ordered results from [the task rules](ora-resource/ora_rule_registry.json)
to the core Data Loader workflow for exact preview, contextual approval and
submission. A Task Hook invocation consumes retained evidence and must not
reopen workbook intake, run an export, or issue lookup calls.

## Setup Task Metadata

- Task name: `Manage Personal Expense Categorization`
- Task code: `ORA_EXM_MANAGE_PERSONAL_EXPENSE`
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

- Offering: `Financials`
- Functional area / Setup Object: `Expenses`
- Setup task name: `Manage Personal Expense Categorization`
- Setup task code: `ORA_EXM_MANAGE_PERSONAL_EXPENSE`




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
