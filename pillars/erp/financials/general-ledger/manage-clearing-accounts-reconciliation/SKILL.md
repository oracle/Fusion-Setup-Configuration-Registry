---
skill_id: "erp.financials.general-ledger.manage-clearing-accounts-reconciliation"
name: "Manage Clearing Accounts Reconciliation Setup Task Guidance"
description: "Inspect, create, update or inactivate General Ledger clearing account reconciliation types. Validate scope, account matching, manual tolerances and FSM task data."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "General Ledger"
functional_area_code: "ORA_FIN_GENERAL_LEDGER"
task_code: "ORA_GL_MANAGE_CLEARING_ACCOUNTS_RECONCILIATION"
task_name: "Manage Clearing Accounts Reconciliation"
parent_skill_id: "erp.financials.general-ledger"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/manage-clearing-accounts-reconciliation/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/manage-clearing-accounts-reconciliation/current/"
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
oracle_supplied_guidance_status: "Draft for review on 26.10.main. Native FSM package and identity mappings require qualification."
oracle_supplied_guidance_files:
  - purpose: "Task inputs and editable fields"
    location: "ora-resource/ora_input_validation.md"
  - purpose: "Chart, ledger, reconciliation type and package lookups"
    location: "ora-resource/ora_reference_lookups.md"
  - purpose: "Ledger and natural account prerequisites"
    location: "ora-resource/ora_dependency_readiness.md"
  - purpose: "Sparse changes, defaults and manual tolerances"
    location: "ora-resource/ora_defaulting_rules.md"
  - purpose: "Identity, comparison and FSM handoff rules"
    location: "ora-resource/ora_design_enforcement.md"
  - purpose: "Outcomes, partial success and readback"
    location: "ora-resource/ora_error_handling.md"
side_effects:
  - "In project runs, records the plan and validation evidence in the selected project."
  - "An explicitly requested populated export is performed by the shared exporter. An authorized FSM import is performed by core.data-loader."
required_privileges:
  - "For online inspection, access to the selected General Ledger setup task, the relevant scope and the reference reads used."
  - "For requested transfer operations, access to export or import this specific setup task through the invoking framework."
---

# Manage Clearing Accounts Reconciliation

**Draft for review on 26.10.main.** This skill guides a General Ledger implementation consultant through inspecting, defining and maintaining clearing account reconciliation types. Its business rules are ready to review. The native FSM archive layout, key handling and filter encoding still require a release-matched export before the execution planner can produce a runnable plan.

## Setup Task Skill Contract

| Catalog field | Value |
|---|---|
| Skill ID | `erp.financials.general-ledger.manage-clearing-accounts-reconciliation` |
| Parent | `erp.financials.general-ledger` |
| Placement | ERP → Financials → General Ledger |
| Task | Manage Clearing Accounts Reconciliation |
| Task code | `ORA_GL_MANAGE_CLEARING_ACCOUNTS_RECONCILIATION` |
| Functional area code | `ORA_FIN_GENERAL_LEDGER` |
| Availability and transfer | Available, scope supported, task export/import and CSV export/import supported |
| Data Loader | FSM task CSV. Resolve the native package through the task exporter |
| Catalog | `knowledge/setup-task-catalog/effective/setupTasksAll.json` |

## Usage

In Setup and Maintenance, open **Financials → General Ledger → Manage Clearing Accounts Reconciliation**. Choose inspect, create, update or inactivate and identify the target environment. An inspection can list types in a stated scope or show one existing definition. Requests to reconcile journal lines, run Automatic Reconciliation or reverse a group belong to the operational reconciliation workflows.

1. **Choose the scope.** A chart-level type omits the ledger and applies to the chart's associated primary and secondary ledgers enabled for reconciliation. Choose a ledger-level type when a ledger needs different rules. Resolve it to one reconciliation-enabled primary or secondary ledger using that same chart.
2. **Check clearing account eligibility for a new type.** Check **Enable reconciliation** in **Specify Ledger Options** for a named participating ledger. In **Manage Chart of Accounts Value Set Values**, the affected natural accounts must have **Reconcile = Yes**. If this attribute changed, use the result of **Inherit Segment Value Attributes** and the effective values on affected existing combinations to verify propagation.
3. **Define the type.** Collect a unique name, chart and scope, account matching rule, account filter, reconciliation start date and active status. Description and two manual tolerances are optional. Require a meaningful condition on at least one segment and preserve leading zeros. Journal lines become eligible when their accounting date is after the reconciliation start date.
4. **Compare with current setup.** Check the original record and the proposed name in the target environment. A type name must be unique across charts and ledgers. Report an exact repeat as `no_change` only with a complete, comparable baseline. Surface a same-name conflict with field-level differences.
5. **Maintain an existing type.** Name, description, manual amount/percentage tolerances, start date and active status are editable. Preserve omitted fields. Chart, ledger, matching rule and filter are fixed at creation. A different definition requires a distinct name. Inactivation stops future matching and preserves previously reconciled groups. Display the last successful automatic reconciliation date as read-only information when available.

### Matching rule and account filter

| Account matching rule | How eligible journal lines are grouped |
|---|---|
| By Primary Balancing Segment, Natural Account | Each primary balancing segment and natural account pair forms a group |
| By Primary Balancing Segment, Natural Account, Cost Center | Each primary balancing segment, natural account and cost center combination forms a group |
| By Account Combination | Each complete account combination forms a group |

The filter selects the combinations eligible for matching. An unconstrained segment includes all its underlying child values. For example, suppose the filter permits cost centers `010` and `020` for natural account `22100`. Under the first rule, lines from both cost centers can match in the same group for a given balancing value and account. Under the second rule, they form separate groups. Resolve the segment roles and values against the chosen chart.

### Manual tolerances

An amount tolerance must be nonnegative and is expressed in ledger currency. A percentage must be between 0 and 100 inclusive and applies to the larger of the grouped debit or credit totals. With both set, the stricter limit applies. Leaving both blank allows no tolerance. For an update, a missing field preserves its prior value. Treat a supplied zero and an explicit request to clear a field distinctly.

## CSV Export, Import, and Validation Workflow

1. Resolve the exact task through `shared.setup-export.task-level-export`. The default template can establish the native layout. Request a populated export explicitly when current configuration is required. Record the environment, scope, process and capture time. Only sufficient current visibility can establish that a name is unused.
2. Compare the native task specification with the requested operation. Qualify members, headers, keys, matching-rule codes, filter serialization and clear/rename semantics before constructing a candidate. The 26.10 product entity and service schema document the business model. They do not establish CSV column names.
3. Apply the [input checks](ora-resource/ora_input_validation.md), [lookups](ora-resource/ora_reference_lookups.md), [dependencies](ora-resource/ora_dependency_readiness.md), [preservation rules](ora-resource/ora_defaulting_rules.md) and [design rules](ora-resource/ora_design_enforcement.md). Route prepared data to `shared.validation.setup-data-validator` and `shared.validation.reference-data-validator`. Return the exact intended changes, identity and any remaining issues.
4. For a qualified, requested change, hand the immutable candidate to `core.data-loader` in FSM mode for its normal preview, authorization and process tracking. A read-only result, no-change result or unresolved mapping ends before handoff.
5. After an authorized import, use the original process ID and a fresh independent read of the affected type. Compare identity, chart and ledger scope, rule, filter, date, status, description and tolerances. An incomplete process or mismatched readback returns the specific uncertainty before another submission is considered. Follow the [outcome rules](ora-resource/ora_error_handling.md).

## Inputs and outputs

The inputs are the requested operation, target project and environment, type selectors, intended business values and any scope-qualified setup artifacts. Return an inspection or proposed change with the original and intended values, prerequisite results, validation issues and available process/readback evidence. Use the parent skill for functional-area sequencing and the manifest's existing project record locations when invoked in an implementation project.

## Review scenarios

| Request | Expected result |
|---|---|
| Create a chart-level type with a filter for account 22100 | Preview the chart, absent ledger, explicit rule and filter. Preserve a blank ledger on readback |
| Repeat the same ledger-specific create | With complete evidence and identical values, return the existing definition as no_change. A duplicate name on another ledger or chart returns a conflict |
| Change only the percentage from 1 to 0 | Preserve amount, identity, eligibility filter, scope and active status. Accept 0 and 100. Reject a negative amount or a percentage outside the inclusive bounds |
| Rename an existing definition | Identify it by its original identity, check the new name across scopes, and qualify the native update key before preparing the archive |
| Change only the filter, omit a new type's filter, or choose a ledger from another chart | Identify each field or scope conflict before handoff. A changed filter needs a separate new definition |
| Inactivate a type | Change only active status, verify the result by rereading the same type, and retain its reconciliation history |
| Receive a process timeout or partial success | Report the original process and affected records. Reconcile their current state before any correction |

## Source evidence

- Oracle Financials 26D documents setup dependencies, filter and grouping behavior, lifecycle and manual tolerances. [Set Up Clearing Accounts Reconciliation](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/set-up-clearing-accounts-reconciliation.html) · [Reconciliation Types](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/reconciliation-types.html)
- The reference client uses the documented ledger and chart collections. [Get all ledgers](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-ledgerslov-get.html) · [Get all charts of accounts](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-chartofaccountslov-get.html)
- Product source on `FUSIONAPPS_11.13.26.10.0_LINUX.X64_261120.0600` under `fin/components/ledger/gl/journalSetup/reconRules` corroborates name and description lengths, create-only attributes, filter validation, and tolerance bounds in `GlReconciliationRulesEO.xml` and `GlReconciliationRulesEOImpl.java`.
