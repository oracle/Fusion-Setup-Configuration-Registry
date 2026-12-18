---
skill_id: "erp.financials.receivables.manage-credit-case-folder-templates"
name: "Manage Credit Case Folder Templates Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Credit Case Folder Templates under the Receivables functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Receivables"
functional_area_code: "FIN_RECEIVABLES_DEPLOYED"
task_code: "ORA_AR_MANAGE_CREDIT_CASE_FOLDER_TEMPLATES"
task_name: "Manage Credit Case Folder Templates"
parent_skill_id: "erp.financials.receivables"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/receivables/manage-credit-case-folder-templates/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/receivables/manage-credit-case-folder-templates/current/"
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

# Manage Credit Case Folder Templates Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Credit Case Folder Templates` under `Receivables`.

## Setup Task Skill Contract

- task_code: `ORA_AR_MANAGE_CREDIT_CASE_FOLDER_TEMPLATES`
- task_name: `Manage Credit Case Folder Templates`
- parent_skill_id: `erp.financials.receivables`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Receivables`
- functional_area_code: `FIN_RECEIVABLES_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Credit Case Folder Templates` under `Receivables`.


## Source-Backed Task Behavior

- Update one existing credit case folder template description using exactly one current header named by CfTemplateName. Ask for the exact existing name and the new nonblank description, up to 240 characters. Resolve the name against a fresh, complete current-data export for this task. If the name is absent or ambiguous, return the discrepancy. If the requested value already matches, report the no-op.

- Credit classification and review type govern template selection. The default template applies when no matching pair is available. Selecting a scoring model does not automatically include its data points. Preserve inclusion rules, default and enabled flags, effective dates, model association and translations. Include zero detail or shared data point rows in the candidate. Reconcile all header, template detail, data point and translation rows by their business identities. The current implementation supports description changes only. Creation, lifecycle changes, changes to data points, and selecting a new currency or scoring model need separate qualification. A saved end date is irreversible in the documented UI. [Oracle product guidance](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/create-a-credit-case-folder-template.html)

- Use the [offline adapter](scripts/fsm_task_adapter.py) and its [customer contract](e2e-adapter.json) for normalization, building a deterministic candidate, validation, and comparison with a fresh export. Use new output filenames in the project workspace. Record the original description before execution and verify the complete business data after an approved import. If the original description is blank, restoration requires independent evidence of supported clear behavior before a reversible trial. Route the approved business design through the Run Book and immutable candidate through Data Loader.

## Setup Task Metadata

- Task name: `Manage Credit Case Folder Templates`
- Task code: `ORA_AR_MANAGE_CREDIT_CASE_FOLDER_TEMPLATES`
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
- Functional area / Setup Object: `Receivables`
- Setup task name: `Manage Credit Case Folder Templates`
- Setup task code: `ORA_AR_MANAGE_CREDIT_CASE_FOLDER_TEMPLATES`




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

Use the parent functional-area skill `erp.financials.receivables` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

<!-- fscr-supported-operations: update -->
<!-- fscr-update-fields: ORA_AR_CM_CASE_FOLDER_TEMPLATE::Description -->
