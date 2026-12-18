---
skill_id: "erp.financials.expenses.manage-expense-report-receipt-and-notification-rules"
name: "Manage Expense Report Receipt and Notification Rules Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Expense Report Receipt and Notification Rules under the Expenses functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Expenses"
functional_area_code: "FIN_EXPENSES_DEPLOYED"
task_code: "EXM_MANAGE_RECEIPT_AND_NOTIFICATION_RULES"
task_name: "Manage Expense Report Receipt and Notification Rules"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-expense-report-receipt-and-notification-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-expense-report-receipt-and-notification-rules/current/"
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
  - "Reads the signed-in Fusion user's Self Details for approved receipt-rule imports."
  - "Delegates approved FSM upload and initiation to Data Loader."
required_privileges: []
---

# Manage Expense Report Receipt and Notification Rules Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Expense Report Receipt and Notification Rules` under `Expenses`.

## Setup Task Skill Contract

- task_code: `EXM_MANAGE_RECEIPT_AND_NOTIFICATION_RULES`
- task_name: `Manage Expense Report Receipt and Notification Rules`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Expense Report Receipt and Notification Rules` under `Expenses`.

## Setup Task Metadata

- Task name: `Manage Expense Report Receipt and Notification Rules`
- Task code: `EXM_MANAGE_RECEIPT_AND_NOTIFICATION_RULES`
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
- Setup task name: `Manage Expense Report Receipt and Notification Rules`
- Setup task code: `EXM_MANAGE_RECEIPT_AND_NOTIFICATION_RULES`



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

## Receipt Rule Execution Contract

<!-- fscr-supported-operations: create, update -->

Use the exact package keys to create or update a receipt rule. Verify applicable field behavior and destination lookup visibility before building an import. Use the end-date verification procedure below when the export omits an ended assignment.
Do not hand off an executable candidate until the applicable operation, identity,
field and reference contracts are established.

Read the task resources in this order: [input validation](ora-resource/ora_input_validation.md),
[reference lookups](ora-resource/ora_reference_lookups.md),
[dependencies](ora-resource/ora_dependency_readiness.md),
[defaults](ora-resource/ora_defaulting_rules.md),
[design enforcement](ora-resource/ora_design_enforcement.md), and
[errors](ora-resource/ora_error_handling.md). Compile and plan the task registry
through the current resource-authoring core; a reachable TBD blocks readiness.

Run Book owns task input and orchestration. Data Loader owns payload/package
processing, immutable preview, approval and Fusion writes. Follow the selected
core's active session protocol; never substitute task-local live REST or SOAP
submission. CSV support does not itself qualify every lifecycle operation.

For receipt-rule imports, collect the exact Fusion username and put it in
`finalData.expectedFusionUser` alongside the archive digest before creating
the Task Hook preview. When requesting approval, show the username, environment,
and exact archive. Complete the standard Data Loader preflight and Task Hook
approval steps. Keep the envelopes produced by those steps intact.

After approval, use `scripts/submit_receipt_rule_import.py` as the submission
entry point for this task. Pass the exact username confirmed by the user as
`--approved-fusion-user`, together with `--approved-preflight-envelope`,
`--task-validation-envelope`, and `--approve-upload`. Use the same
`--properties` and `--run-config` overrides as preflight, if any. The script
checks the approved context and uses Fusion Self Details to verify the signed-in
user. It hands the same bearer to Data Loader in memory for upload and
initiation. If verification fails, stop before upload. To replace another
user's cached credentials, run the submission entry point with `--force-login`
and sign in as the approved user. A different username requires a fresh preview
and approval. The offline package adapter remains a separate entry point.

The package contains receipt-rule definitions and business-unit assignments.
The parent key is Name. Match an assignment using BuName, RuleSetType and EffectiveStartDate in the selected enterprise. Preserve the explicit parent-link column.
The assignment export omits records whose end date is today or earlier, so
absence from that export cannot prove deletion or successful retirement.

## Oracle Help

- [Options for Setting Up Receipt Management Rules](https://docs.oracle.com/en/cloud/saas/financials/26d/faiex/options-for-setting-up-receipt-management-rules.html)
- [How You Set Up Expense Report Auditing](https://docs.oracle.com/en/cloud/saas/financials/26d/faiex/how-you-set-up-expense-report-auditing.html)

## Verify an ended assignment after import

Use the [assignment reconciliation contract](references/assignment-reconciliation.md)
as part of the task's post-import verification. After Data Loader records a
successful FSM import, obtain its fresh export and compare the expected
assignment. When an ended row is filtered out, a qualified implementor reads
the All Rule Assignments view and supplies a bound observation to the same
adapter reconcile command. Preserve the import result and UI evidence in the
implementation project's governed run artifacts. The adapter works offline.
