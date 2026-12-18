---
skill_id: "erp.financials.expenses.manage-corporate-card-transaction-submission-policies"
name: "Manage Corporate Card Transaction Submission Policies Setup Task Guidance"
description: "Generate a target-populated Excel workbook, validate completed corporate card transaction age-limit policies against fresh lookups and setup data, and prepare an exact-task FSM preview."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Expenses"
functional_area_code: "FIN_EXPENSES_DEPLOYED"
task_code: "EXM_MANAGE_CORPORATE_CARD_TRANSACTION_SUBMISSION_POLICIES"
task_name: "Manage Corporate Card Transaction Submission Policies"
parent_skill_id: "erp.financials.expenses"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "ERP financials pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "completed_input_workbook"
  - "destination_reference_snapshot"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
  - "environment_input_workbook"
  - "candidate_and_reconciliation_plan"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.runbook"
  - "core.fusion-api.apps-common.lookups"
uses_core:
  - "core.fusion-api.rest-api-client"
  - "core.auth.fusion-oauth-authentication"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-corporate-card-transaction-submission-policies/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-corporate-card-transaction-submission-policies/current/"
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
  - "Reads the selected Fusion environment via the routed export and read-only reference clients."
  - "Writes implementor workbooks, validation artifacts, and offline FSM candidates in the active project."
  - "Delegates separately approved import to the active Run Book and Data Loader."
required_privileges:
  - "Read the setup task, financial business units, and standard lookup codes."
  - "Appropriate privileges for a separately approved FSM import."
---

# Manage Corporate Card Transaction Submission Policies Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Corporate Card Transaction Submission Policies` under `Expenses`.

## Setup Task Skill Contract

- task_code: `EXM_MANAGE_CORPORATE_CARD_TRANSACTION_SUBMISSION_POLICIES`
- task_name: `Manage Corporate Card Transaction Submission Policies`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Corporate Card Transaction Submission Policies` under `Expenses`.

## Setup Task Metadata

- Task name: `Manage Corporate Card Transaction Submission Policies`
- Task code: `EXM_MANAGE_CORPORATE_CARD_TRANSACTION_SUBMISSION_POLICIES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

1. Resolve the active project and target through the implementation router.
   Use `shared.setup-export.task-level-export` for the exact-task template and
   current-data exports. Keep both under the active project's exports folder.
2. Refresh active financial business units and effective lookup choices through
   [the reference rules](ora-resource/ora_reference_lookups.md). Generate the
   implementor's workbook from these values. Provide it before requesting input.
3. After the workbook returns, refresh the exact current export and both live
   reference collections. Validate the workbook, resulting policy state, and
   scoped FSM candidate using the [workbook workflow](references/workbook-workflow.md).
   Show validation issues and the changed policies before opening the loader preview.
4. Route only the verified task candidate through the active Run Book and
   `core.data-loader`. Use the loader's approval and submission workflow and
   reconcile the resulting global and specific-unit settings using a fresh
   exact-task current export. Report import and reconciliation separately.

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: EXM_ORG_SETTING::BuName, EXM_ORG_SETTING::SettingCode, EXM_ORG_SETTING::SettingValue, EXM_ORG_SETTING::SettingValueDecoded -->
<!-- fscr-update-fields: EXM_ORG_SETTING::SettingValue, EXM_ORG_SETTING::SettingValueDecoded -->

This task owns the corporate card transaction age limit only. An existing
business-unit override can be reset to inheritance in the Fusion setup UI.
The FSM workbook flow accepts inheritance as a no-op when no override exists.
Physical deletion and end-dating have no route in this skill.

Read the six `ora-resource` files and the compiled task registry before
preparation. The task helpers validate and package offline. They perform no
import or Run Book mutation.

## Preflight, failure handling and redaction

Verify the selected environment, lookup privileges, matching task exports,
workbook inputs and project paths before candidate preparation. Authentication,
transport, lookup, workbook or package failures stop the workflow until the
cause is resolved. Capture redacted diagnostics and the classification in the
project. Never print access tokens, credentials, private origins or full service
responses. Leave exact source exports and generated data in the active project.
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
