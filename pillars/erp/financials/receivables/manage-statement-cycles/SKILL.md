---
skill_id: "erp.financials.receivables.manage-statement-cycles"
name: "Manage Statement Cycles Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Statement Cycles under the Receivables functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Receivables"
functional_area_code: "FIN_RECEIVABLES_DEPLOYED"
task_code: "AR_MANAGE_STATEMENT_CYCLES"
task_name: "Manage Statement Cycles"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/receivables/manage-statement-cycles/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/receivables/manage-statement-cycles/current/"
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

# Manage Statement Cycles Setup Task Guidance

<!-- fscr-supported-operations: update -->
<!-- fscr-evidence-unresolved-operations: create, delete, copy -->
<!-- fscr-update-fields: AR_STATEMENT_CYCLE::Description -->

The offline adapter prepares a description change for exactly one uniquely identified existing cycle per package. Keep all other header fields, each unit's dates, skip decisions, print history and interval definitions in the baseline comparison. The standard create, delete and calendar-rekey paths remain unqualified. Calendar design and gap analysis remain available for these requests.

Use [input validation](ora-resource/ora_input_validation.md), [dependencies](ora-resource/ora_dependency_readiness.md), [reference lookups](ora-resource/ora_reference_lookups.md), [defaults](ora-resource/ora_defaulting_rules.md), [design checks](ora-resource/ora_design_enforcement.md) and [error handling](ora-resource/ora_error_handling.md). Start offline execution through the commands in [the adapter descriptor](e2e-adapter.json). Verify the [rule registry](ora-resource/ora_rule_registry.json) before handoff. Run Book and Data Loader own later execution approval.

## Purpose

Use this task to plan when Receivables sends statements. Define a named cycle and its interval, then review the statement dates and any dates to skip for each participating business unit. Assigning the cycle to a customer account or bill-to site and running Create Customer Statements are downstream activities. An interval by itself does not supply a calendar of approved dates. [How You Use Statement Cycles, Financials 26D](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/how-you-use-statement-cycles.html)

## Setup Task Skill Contract

- task_code: `AR_MANAGE_STATEMENT_CYCLES`
- task_name: `Manage Statement Cycles`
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

## Source-Backed Task Behavior

- Identify an existing header by exact cycle Name. The local adapter accepts one nonblank replacement Description up to 50 characters and preserves the current interval, day, status and other header fields.
- Identify a statement date by cycle Name, business unit name and StatementDate. Preserve the parent link and each unit's calendar independently. The import service resolves the business unit before writing the date.
- Preserve Printed (Skip) and PrintDate (Date Printed) together. Setting a print date in the source entity can also set Printed, so the description adapter rejects calendar and print-history edits.
- Reconcile interval rows by exact IntervalName and preserve the LowDay and HighDay values. Retain historical case differences during a description change.
- A controlled import can change one uniquely named header that has no matching dates across business units. Both descriptions must be nonblank, distinct and at most 50 characters. Submit one header row with all other values, including descriptive flexfields, preserved and empty date and interval CSVs with their original headers. Confirm the full unfiltered export independently. Reconcile the complete business data after import. For recovery, require the verified forward value and the original representable value, then obtain a separate approval and verify full restoration.

## Design the calendar

1. Record the cycle name, intended interval (weekly, monthly or quarterly), business units, planning horizon and the existing cycle, if any. Resolve the selected interval in the target's list of values. Display labels do not establish FSM import codes.
2. Collect the actual statement dates and skip decisions for each unit. Check that the dates are valid, review gaps against the requested horizon and flag duplicate entries for the same cycle, unit and date. Equal dates in different units can be intentional.
3. Review skipped dates with the business owner. Skipping a date suppresses that issue of the statement. A later statement includes activity since the last printed statement, including the skipped interval. Do not drop that activity or shift its dates when designing the calendar.
4. For changes, compare the proposed schedule with the current schedule by unit. Identify each added or changed date and any existing rows absent from the request. Leave omission, deletion, change of interval and rekeying unresolved until their effect on existing schedules and print history is established.

For example, a quarterly cycle with two participating units needs a decision for each unit on each intended issue date. One unit can skip a date while the other issues a statement. Keep the two decisions separate. [Statement Cycle extract, Financials 26D](https://docs.oracle.com/en/cloud/saas/financials/26d/oadsr/StatementCycleExtractPVO.html)

For a new customer-defined cycle, require a unique name up to 15 characters. Reject a name beginning with `ORA_` in any letter case. Allow an optional description up to 50 characters. The reviewed `StatementCycleEO` declares the name and interval non-null and validates uniqueness on name alone. It also declares the numeric `Day` attribute non-null. Obtain the import path's suppliedness or default for that field before constructing a create request. An example value from an existing cycle cannot establish the default. Source: `StatementCycleEO.xml`, lines 237–349 and 973–1009.

## Identify the exported objects

The FSM seed associates three enabled objects with this task. It registers `StatementCycleService` for all three. Use the XML paths below to identify the roles of the objects when reviewing a same-task export. Read the actual CSV member names, columns, order, types and scoped keys from the selected template and metadata.

| FSM object | Seeded XML member and path | Review |
| --- | --- | --- |
| `AR_STATEMENT_CYCLE` | `AR_STMT_CYCLE.xml`, `/StatementCycleVO/StatementCycleVORow` | `Name` is a declared alternate-key attribute. `FsmOrganizationId` is internal. Resolve the requested cycle uniquely in the approved scope. |
| `AR_STATEMENT_CYCLE_DATE` | Same member, nested `StatementCycleDate/StatementCycleDateVORow` under a cycle | The seed declares business unit (`BuName`), parent cycle (`Name`) and statement date (`StatementDate`) as alternate-key attributes. `Printed` is labeled **Skip**. `PrintDate` is labeled **Date Printed**. Preserve print history as observed state. |
| `AR_STATEMENT_CYCLE_INTERVAL` | `AR_STMT_CYCLE_INTERVAL.xml`, `/StatementCycleIntervalVO/StatementCycleIntervalVORow` | A separate root with alternate key `IntervalName`. Verify interval membership before selecting a value. A request to schedule dates does not entail modifying this reference list. |

The reviewed Receivables seed declares the relationships and field labels above. See the Statement Cycles task entry in `SetupTaskBusinessObjectSD.xml` (line 1494) and the three Statement Cycle object entries beginning at line 8171 of `SetupBusinessObjectSD.xml`. The import service's handling of absent dates, blank values, create defaults and partially failed imports still requires verification.

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. For import, obtain a fresh same-task template and complete unfiltered current export, then follow the design enforcement rule for the bounded description change. Its Task Hook checks the source, design and immutable archive before approval. Return the offline design and exact missing prerequisite for other changes.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Receivables`
- Setup task name: `Manage Statement Cycles`
- Setup task code: `AR_MANAGE_STATEMENT_CYCLES`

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

Return a cycle-level plan, a per-business-unit date schedule, the proposed changes, reference match counts and unresolved decisions. If a later authorized run imports changes, record the process ID and reconcile a fresh export with the approved schedule. Check preserved dates, skip choices and print history separately. Process success alone does not establish the expected schedule.
