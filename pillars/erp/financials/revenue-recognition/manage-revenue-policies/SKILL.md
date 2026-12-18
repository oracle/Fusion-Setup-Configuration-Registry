---
skill_id: "erp.financials.revenue-recognition.manage-revenue-policies"
name: "Manage Revenue Policies Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Revenue Policies under the Revenue Recognition functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Revenue Recognition"
functional_area_code: "ORA_FIN_REV_REC"
task_code: "AR_MANAGE_REVENUE_POLICIES"
task_name: "Manage Revenue Policies"
parent_skill_id: "erp.financials.revenue-recognition"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-recognition/manage-revenue-policies/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-recognition/manage-revenue-policies/current/"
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

# Manage Revenue Policies Setup Task Guidance

## Purpose

Review the proposed automatic revenue deferral policy for one Receivables business unit. Identify the business unit by its full name and ask which policy setting should change. A policy can cover any of the following decisions.

| Policy decision | Values to obtain | Expected transaction behavior |
| --- | --- | --- |
| Creditworthiness | Up to three high-risk credit classifications, verified against the customer profile classification choices | A matching customer classification defers the entire transaction. Revenue is recognized as payment arrives. |
| Refund period | The enterprise's standard refund period in days | A contract line with a longer refund period defers that line's revenue until its refund period expires. |
| Extended payment terms | The maximum payment term in days, measured through the final installment | An installment beyond the threshold defers the entire transaction, even if earlier installments are due within the threshold. Recognition follows receipts. |

For example, with a threshold of 90 days, a final installment on day 90 meets the policy. An otherwise identical transaction with a final installment on day 91 exceeds it. Include both cases in the proposed validation plan. This example uses synthetic values. [Oracle Financials 26D, Guidelines for Defining Revenue Policies](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/guidelines-for-defining-revenue-policies.html).

## Source-Backed Task Behavior

- Resolve one existing business unit before changing its policies. Preserve unrelated system options and every unrequested row.
- Validate the maximum payment term and refund period as durations in days. A payment term triggers the extended-terms contingency only when it exceeds the threshold.
- Require a verified target value before changing a credit classification. Up to three classifications can be recorded.

## Policy change procedure

1. Resolve the business unit and locate its existing policy in an exact-task baseline. Report a missing business unit or multiple matching records. Ask for the intended treatment of each changed policy setting, including whether an existing classification should be preserved, replaced or cleared.
2. Show the before and proposed values for the affected business unit. Keep unspecified settings as they were. When changing a credit classification, validate the precise value in the target environment. Identify the scope of deferral (transaction or line) and the event that releases it.
3. Source seed metadata associates this task with the shared `AR_SYSTEM_OPTIONS` object. Its business-unit key is `BUName`. The five policy attributes are `CreditClassification1`, `CreditClassification2`, `CreditClassification3`, `StandardRefund` and `PaymentThreshold`. The refund **period** is distinct from the minimum monetary refund amount. Treat other system options as outside this change, even if they appear in a task export.
4. Bind a package to the exact task, environment and verified BU row. A package exported for Manage Receivables System Options is a different task. Do not construct an import solely from the object name. Verify the current template, column mapping, blank-field semantics and update path before handing a reviewed candidate to the active workflow.
5. After an approved and successful change, compare a fresh exact-task export with the prior baseline for the same BU. Check the five policy fields and confirm that unrelated settings are preserved. For functional validation, state the expected contingency and release event for each affected policy, including a transaction at the threshold and one exceeding it.

## Setup Task Skill Contract

- task_code: `AR_MANAGE_REVENUE_POLICIES`
- task_name: `Manage Revenue Policies`
- parent_skill_id: `erp.financials.revenue-recognition`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Revenue Recognition`
- functional_area_code: `ORA_FIN_REV_REC`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Revenue Policies` under `Revenue Recognition`.

## Setup Task Metadata

- Task name: `Manage Revenue Policies`
- Task code: `AR_MANAGE_REVENUE_POLICIES`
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
- Functional area / Setup Object: `Revenue Recognition`
- Setup task name: `Manage Revenue Policies`
- Setup task code: `AR_MANAGE_REVENUE_POLICIES`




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

Use the parent functional-area skill `erp.financials.revenue-recognition` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

<!-- fscr-supported-operations: update -->
<!-- fscr-update-fields: AR_SYSTEM_OPTIONS::PaymentThreshold, AR_SYSTEM_OPTIONS::StandardRefund, AR_SYSTEM_OPTIONS::CreditClassification1, AR_SYSTEM_OPTIONS::CreditClassification2, AR_SYSTEM_OPTIONS::CreditClassification3 -->
