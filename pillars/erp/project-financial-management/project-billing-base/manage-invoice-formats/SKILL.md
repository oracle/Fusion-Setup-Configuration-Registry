---
skill_id: "erp.project-financial-management.project-billing-base.manage-invoice-formats"
name: "Manage Invoice Formats Setup Task Guidance"
description: "Plans and validates create or update requests for Project Billing invoice formats through the approved FSM and CSV workflow."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Billing Base"
functional_area_code: "ORA_PJB_PROJ_BILLING_BASE_FA"
task_code: "PJB_MANAGE_INVOICE_FORMATS"
task_name: "Manage Invoice Formats"
parent_skill_id: "erp.project-financial-management.project-billing-base"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project financial management pillar team"
version: "0.1.2"
inputs:
  - "operation"
  - "invoice_format_header"
  - "invoice_format_details"
  - "project_context"
  - "approved_setup_data_artifact"
outputs:
  - "validated_invoice_format_request"
  - "current_reference_choice_tables"
  - "FSM_CSV_preparation_plan"
  - "validation_checkpoints"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.runbook"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-billing-base/manage-invoice-formats/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-billing-base/manage-invoice-formats/current/"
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
  - "Delegates approved status updates for verified routed variation rows to the Run Book skill."
required_privileges: []
---
# Manage Invoice Formats

For native FSM execution follow this task's [public Core import handoff](references/core-import-handoff.md), including retained preflight, final-archive rule evaluation, preview, approval and archive verification. This handoff uses the current installed public Core contracts; local validation does not authorize submission.

## Purpose

Plan and validate create or update requests for Project Billing invoice formats through the approved FSM and CSV workflow, resolving current target references before an immutable package is handed to the owning import workflow.

Use this skill when planning or validating a create or update request for `PJB_MANAGE_INVOICE_FORMATS` under Project Billing Base.

## Run Book completion for routed variations

Check the current request and task handoff for the originating variation before preparing the execution preview. A direct parent request follows the regular parent workflow and preview. A variation row already in a Run Book is eligible only if the current request and handoff include its catalog task code.

- `PJB_MANAGE_INVOICE_FORMATS_FOR_INTERCOMPANY_BILLING`
- `PJB_MANAGE_INVOICE_FORMATS_FOR_INTERPROJECT_BILLING`

1. Keep the parent and each requested variation in the plan. Before presenting the parent execution for approval, use the selected Fusion profile and Run Book to resolve their assigned rows by catalog task code. Record the Run Book ID, the parent and variation `ParentWorkerJourneyId` and `WorkerJourneyTaskId` values, and the exact requested change for each variation in the project execution context. If a row is missing or ambiguous, report its unresolved tracking and leave it pending.
2. Add the exact variation row and proposed **Completed at 100% after successful readback** update to the same preview as the parent execution. Present the setup and Run Book updates for approval together. An explicit end-to-end auto-approval for the current request covers the exact conditional Run Book updates disclosed in this preview. An approval scoped to import covers that import alone.
3. After the approved parent execution reaches terminal success, independently verify the saved setup for each requested variation through this skill's supported readback. Resume this step from the saved execution context when verification happens in a later turn. Reread the recorded parent and variation rows in the same Run Book.
4. When the parent is Completed and the exact approved variation is verified and still Not Started, call the [existing Run Book task update](../../../../../core/runbook/SKILL.md#update-the-current-task) with that variation's allocation and task IDs and the payload `{"status":"completed","taskPercentage":100}`. Skip a row already Completed. Leave rows with missing evidence, unexpected status, or a missing approval pending and explain the reason. For an uncertain write, read the row and follow the Run Book recovery procedure before any further action.
5. Refresh the live Run Book after reconciliation and show its actual statuses. Keep the preview, readback, update result and final Run Book read with the execution evidence.

## Scope

- Supported operations are create and update with one header and one or more detail rows.
- Use the native FSM+CSV package members `PJB_INVOICE_FORMAT.csv` and `PJB_INVOICE_FORMAT_DETAIL.csv`.
- Direct task REST CRUD is not selected. The internal Invoice Format service/application module is not a public task REST contract.
- Do not call framework Python functions directly. Delegate export to `shared.setup-export.task-level-export`, validation to the declared validation workflows, and approved import execution to `core.data-loader`.

## Read Order

1. `ora-resource/ora_input_validation.md`
2. `ora-resource/ora_dependency_readiness.md`
3. `ora-resource/ora_reference_lookups.md`
4. `ora-resource/ora_defaulting_rules.md`
5. `ora-resource/ora_design_enforcement.md`
6. `ora-resource/ora_error_handling.md`

## Required input

Header fields are `Name`, `InvoiceFormatType`, `StartDateActive`, `EndDateActive`, `CustomerInvoiceFlag`, `InternalInvoiceFlag`, `FixedFormatFlag`, and `InvoiceGroupName`. Detail fields are `PJB_INVOICE_FORMAT.Name`, `StartPosition`, `EndPosition`, `InvoiceGroupColumnName`, `Text`, `RightJustifyFlag`, and `ExcludeFlag`.

## Runtime reference tables

Resolve Grouping Options and Grouping Columns as described in [reference lookups](ora-resource/ora_reference_lookups.md) and offer these table or CSV shapes.

| InvoiceFormatType | InvoiceGroupId | InvoiceGroupName | GroupTypeCode | SelectionStatus | BlockerReason |
|---|---|---|---|---|---|

| InvoiceFormatType | InvoiceGroupId | InvoiceGroupName | InvoiceGroupColumnId | InvoiceGroupColumnName | ColumnCode | CustomerInvoiceFlag | InternalInvoiceFlag | SelectionStatus | BlockerReason |
|---|---|---|---|---|---|---|---|---|---|

Resolve names exactly within their documented reference scope: Format Type by lookup code, Grouping Option by selected Format Type plus Grouping Option name, and Grouping Column by selected Grouping Option plus column name. Stop for zero or multiple reference matches. A resolved Grouping Option or Grouping Column is reusable by multiple Invoice Format headers; only the Invoice Format `Name` is unique. The Grouping Option LOV is filtered by Format Type, while the Grouping Column LOV is filtered by the selected Grouping Option. Offer `IC RECEIVER PROJECT NUMBER` and `IC RECEIVER PROJECT NAME` only when Customer Invoices is `N` and Internal Invoices is `Y`.

Validate the reference scope against the exact native header and details with `scripts/validate_grouping_selection.py` before Task Hook preview. FSM export remains the source for the template, baseline and independent saved-state comparison.

### Create when no Invoice Formats exist

Use the current task-bound FSM template for the native package schema. A
completed, scope-verified setup-data export containing only headers can
establish that the requested format name is unused. Use it as the format
baseline. Resolve the Format Type, Grouping Option and Grouping Column
separately through the approved reference workflows. A template alone, a
failed or partial export, or an export with unknown coverage cannot establish
name availability. An update requires the exact existing format and its details.

## Workflow

1. Validate inputs and operation.
2. Verify the requested name against the current format baseline and resolve reference evidence through the approved [reference lookup workflow](ora-resource/ora_reference_lookups.md) before package preparation.
3. Resolve exact Format Type, Grouping Option, and Grouping Column.
4. Apply defaults and business rules; validate the native package and references.
5. Hand the approved immutable package to `core.data-loader`; it owns approval, submission, status, and retained output.
6. Independently read back task setup data through the approved export/read workflow before reporting completion.

## Refusal rules

Stop for missing, ambiguous, unavailable, or ineligible references; a schema mismatch; an unsupported operation; or an attempt to bypass an owning workflow. Never fabricate target values or submit without the owning workflow approval gate.
