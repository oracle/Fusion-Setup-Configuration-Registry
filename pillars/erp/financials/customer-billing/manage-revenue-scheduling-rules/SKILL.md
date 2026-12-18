---
skill_id: "erp.financials.customer-billing.manage-revenue-scheduling-rules"
name: "Manage Revenue Scheduling Rules Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Revenue Scheduling Rules under the Customer Billing functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Customer Billing"
functional_area_code: "ORA_FIN_CUST_BILL"
task_code: "AR_MANAGE_REVENUE_SCHEDULING_RULES"
task_name: "Manage Revenue Scheduling Rules"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customer-billing/manage-revenue-scheduling-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customer-billing/manage-revenue-scheduling-rules/current/"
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

# Manage Revenue Scheduling Rules Setup Task Guidance

## Purpose

Plan how revenue from an invoice line will be recognized over accounting periods. Obtain the target reference data set and the rule name together. Identically named rules in different sets must be reviewed separately. Record the description, rule type and intended deferred-revenue treatment.

| Rule type | Setup decision | Information supplied on the transaction line |
| --- | --- | --- |
| Fixed Schedule | Specify the number of periods. Equal percentages are the default. A custom distribution must total exactly 100 percent. | The line uses the rule's period count and a rule start date. |
| Variable Schedule | Optionally specify the first-period percentage. | Specify the start date and the number of periods. The remaining amount is distributed over the remaining periods. |
| Daily Revenue Rate, All Periods | Calculate each period's allocation from the daily rate. | Supply both the start and end dates. |
| Daily Revenue Rate, Partial Periods | Apply the daily rate to partial periods and divide the remaining revenue evenly between full periods. | Supply both the start and end dates. |

For example, a three-period fixed schedule with 25, 35 and 40 percent is balanced. With the last percentage changed to 39 the total is 99 percent. Return the difference and ask for the intended distribution. Never silently adjust a period to balance the schedule. [Oracle Financials 26D, How Revenue Scheduling Rules Are Used](https://docs.oracle.com/en/cloud/saas/financials/26d/faofc/how-revenue-scheduling-rules-are-used.html).

## Source-Backed Task Behavior

- Identify each header by rule name and reference set. Identify each period by its parent's name and reference set plus period number.
- For a fixed rule, verify the period count and a 100 percent total across all periods, including periods that the request preserves.
- For a variable rule, allow an optional first-period allocation. For both daily rule types, obtain scheduling dates from the transaction and omit setup period allocations.
- Before creating a header or changing unresolved lookup values, verify the applicable target set and choices. Preserve the parent references and schedule dates of existing periods.

## Scheduling rule change procedure

1. Verify that the reference data set and requested period type exist for the target business context. Match an existing rule on set and name. For a fixed schedule, list the number, percentage and applicable date of each period in order. For a variable schedule, keep the transaction's period count out of the setup definition.
2. The FSM task references `AR_ACCOUNTING_RULE`, `AR_ACCOUNTING_RULE_SCHEDULE` and `AR_PERIOD_TYPES`. Seed data identifies the header by `Name` and `SetCode`. Each schedule row refers to its header by name and set, and adds `PeriodNumber` to distinguish its installment. Validate every parent reference, period count and duplicate period number in the proposed change. Treat period types as reference dependencies unless the exact task contract establishes an intended change to one.
3. Inspect the exact-task template and baseline for member names, column order, lookup values and supported updates. Retain the existing header and other periods when previewing a single-period change. If percentages would no longer total 100, show the total and request the corrected allocation.
4. Record the deferred revenue decision explicitly. Deferred revenue is held in unearned revenue until scheduling occurs. For an approved change, reconcile the header and each affected schedule row using set, rule and period. Verify line-level recognition expectations separately with an invoice in the target set and calendar. [Oracle Financials 26D, Examples of Deferred and Non-Deferred Revenue Scheduling Rules](https://docs.oracle.com/en/cloud/saas/financials/26d/faofc/examples-of-deferred-and-non-deferred-revenue-scheduling-rules.html).

## Setup Task Skill Contract

- task_code: `AR_MANAGE_REVENUE_SCHEDULING_RULES`
- task_name: `Manage Revenue Scheduling Rules`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Revenue Scheduling Rules` under `Customer Billing`.

## Setup Task Metadata

- Task name: `Manage Revenue Scheduling Rules`
- Task code: `AR_MANAGE_REVENUE_SCHEDULING_RULES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

Use the [task adapter](scripts/fsm_task_adapter.py) with the [operation and field contract](e2e-adapter.json) to normalize the design against a fresh baseline, review its requirements, build the local candidate, and validate it against the exact task template. Use the adapter's `determinism`, `rollback`, and `reconcile` commands for the corresponding offline checks. The adapter's `--help` lists each command and its file arguments. Review candidate changes and obtain separate authorization before submitting anything to the target.

Follow the [task rule registry](ora-resource/ora_rule_registry.json) for local design review. Its successful terminal returns a plan. The catalog advertises CSV transport support. An exact-task package, verified field and operation contracts, reconciled preview, and the active workflow's approval are prerequisites for using the following routes:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Customer Billing`
- Setup task name: `Manage Revenue Scheduling Rules`
- Setup task code: `AR_MANAGE_REVENUE_SCHEDULING_RULES`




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

<!-- fscr-supported-operations: create, update -->
<!-- fscr-update-fields: AR_ACCOUNTING_RULE::Description, AR_ACCOUNTING_RULE::Type, AR_ACCOUNTING_RULE::Occurrences, AR_ACCOUNTING_RULE::Frequency, AR_ACCOUNTING_RULE::DeferredRevenueFlag, AR_ACCOUNTING_RULE::Status, AR_ACCOUNTING_RULE_SCHEDULE::Percent -->
<!-- fscr-create-fields: AR_ACCOUNTING_RULE::Name, AR_ACCOUNTING_RULE::SetCode, AR_ACCOUNTING_RULE::Description, AR_ACCOUNTING_RULE::Type, AR_ACCOUNTING_RULE::Occurrences, AR_ACCOUNTING_RULE::Frequency, AR_ACCOUNTING_RULE::DeferredRevenueFlag, AR_ACCOUNTING_RULE::Status, AR_ACCOUNTING_RULE_SCHEDULE::AR_ACCOUNTING_RULE.Name, AR_ACCOUNTING_RULE_SCHEDULE::AR_ACCOUNTING_RULE.SetCode, AR_ACCOUNTING_RULE_SCHEDULE::PeriodNumber, AR_ACCOUNTING_RULE_SCHEDULE::Percent, AR_ACCOUNTING_RULE_SCHEDULE::RuleDate, AR_ACCOUNTING_RULE_SCHEDULE::SetCode -->
