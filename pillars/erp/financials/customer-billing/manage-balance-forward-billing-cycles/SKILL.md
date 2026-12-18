---
skill_id: "erp.financials.customer-billing.manage-balance-forward-billing-cycles"
name: "Manage Balance Forward Billing Cycles Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Balance Forward Billing Cycles under the Customer Billing functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Customer Billing"
functional_area_code: "ORA_FIN_CUST_BILL"
task_code: "AR_MANAGE_BALANCE_FORWARD_BILLING_CYCLES"
task_name: "Manage Balance Forward Billing Cycles"
parent_skill_id: "erp.financials.customer-billing"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customer-billing/manage-balance-forward-billing-cycles/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customer-billing/manage-balance-forward-billing-cycles/current/"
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

# Manage Balance Forward Billing Cycles Setup Task Guidance

## Purpose

Plan a balance forward billing cycle and inspect an exact-task export. Start with the cycle name, first billing date, frequency and repeat interval. For a quarterly bill, choose monthly with a repeat interval of three. For weekly billing specify a weekday. For monthly billing specify a numbered day or the last day and ask whether weekends are excluded. For daily billing specify the number of days and the weekend choice. The first billing date establishes the schedule anchor. Confirm the intended values without inferring a target-specific import default. [Oracle Financials cycle setup](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/overview-of-balance-forward-billing.html)

A balance forward payment term selects the cycle for the billing process. Record any downstream term or account/site dependency as a separate setup decision. [Oracle Financials payment terms](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/what-s-the-difference-between-balance-forward-payment-terms-and.html)

## Inspect the schedule

Use `python3 scripts/fsm_task_adapter.py manifest --package <zip> --environment <environment> --base-url <https-origin> --template-only false` from this skill's directory. Supply the exact environment name and origin from the authorized export receipt. Set `--template-only true` for the template. The report includes row counts by object, a typed schedule inventory for each cycle, the number of billable dates, and translation languages. Names, dates, translation language codes and schedule components are preserved from the source. Use the returned package SHA-256 to identify the baseline.

Select a header by exact `CycleName`. Join billable dates by parent cycle and `BillableDate`; join language rows by parent cycle and `Language`. The CSV member for translations exists alongside the registered header and date objects. Missing, duplicate and orphan identities require a fresh complete export before investigating a discrepancy.

To compare two complete exports from the same release and environment, run `python3 scripts/fsm_task_adapter.py compare --baseline <original-zip> --current <fresh-zip> --base-url <https-origin>`. The comparison reports added and removed keys and field-level changes across header, date and translation rows. It excludes service-maintained audit columns. Both commands write their results to standard output.

## Execution boundary

Use read-only inspection and assisted schedule design. Every header update, including a description change, can delete all existing dates for that cycle. The billing-cycle service can suppress date regeneration during import. New-cycle date generation and translation propagation require separate qualification. Decline an import, rollback, deletion, date edit, translation edit or multi-cycle mutation before producing a candidate. Direct all schedule changes back to the implementation owner for a separate, qualified workflow.

## Setup Task Skill Contract

- task_code: `AR_MANAGE_BALANCE_FORWARD_BILLING_CYCLES`
- task_name: `Manage Balance Forward Billing Cycles`
- parent_skill_id: `erp.financials.customer-billing`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Customer Billing`
- functional_area_code: `ORA_FIN_CUST_BILL`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill to plan and inspect balance forward billing cycles in Customer Billing.

## Setup Task Metadata

- Task name: `Manage Balance Forward Billing Cycles`
- Task code: `AR_MANAGE_BALANCE_FORWARD_BILLING_CYCLES`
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
4. Record the findings in the implementation project. The current skill has no qualified write operation. A future qualified import would require the separate `core.data-loader` workflow.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Customer Billing`
- Setup task name: `Manage Balance Forward Billing Cycles`
- Setup task code: `AR_MANAGE_BALANCE_FORWARD_BILLING_CYCLES`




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


Use the parent functional-area skill `erp.financials.customer-billing` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
