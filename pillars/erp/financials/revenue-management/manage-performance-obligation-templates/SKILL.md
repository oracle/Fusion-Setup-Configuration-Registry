---
skill_id: "erp.financials.revenue-management.manage-performance-obligation-templates"
name: "Manage Performance Obligation Templates Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Performance Obligation Templates under the Revenue Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Revenue Management"
functional_area_code: "ORA_VRM_REVENUE_MANAGEMENT"
task_code: "ORA_VRM_MANAGE_PERFORMANCE_OBLIGATION_TEMPLATES"
task_name: "Manage Performance Obligation Templates"
parent_skill_id: "erp.financials.revenue-management"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-management/manage-performance-obligation-templates/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-management/manage-performance-obligation-templates/current/"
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

# Manage Performance Obligation Templates Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Performance Obligation Templates` under `Revenue Management`.

## Setup Task Skill Contract

- task_code: `ORA_VRM_MANAGE_PERFORMANCE_OBLIGATION_TEMPLATES`
- task_name: `Manage Performance Obligation Templates`
- parent_skill_id: `erp.financials.revenue-management`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Revenue Management`
- functional_area_code: `ORA_VRM_REVENUE_MANAGEMENT`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Performance Obligation Templates` under `Revenue Management`.

## Setup Task Metadata

- Task name: `Manage Performance Obligation Templates`
- Task code: `ORA_VRM_MANAGE_PERFORMANCE_OBLIGATION_TEMPLATES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

When the build returns `NO_OP`, the current export already satisfies the request. Record completion and stop before package validation, approval, or import.

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Revenue Management`
- Setup task name: `Manage Performance Obligation Templates`
- Setup task code: `ORA_VRM_MANAGE_PERFORMANCE_OBLIGATION_TEMPLATES`




## Task selection and operation boundaries

When the request does not identify an exact setup task, ask which task is intended and wait before collecting task-specific inputs. When a request combines this task with another, ask which task to handle first. For a vague update to this task, resolve the template name first and collect the remaining change details after that answer.

For an existing template, identify the header by Name. Read Priority from the matching baseline row. The header supports an end-date update. For a new header, collect Name, a unique Priority, and an explicit satisfaction method. Live creation was verified for a copy of an exported header with ITEM assignments. Creating a header from scratch and creating MEMO_LINE assignments remain unqualified. Treat rename, permanent deletion, and transfer to a different owning scope as unsupported operations. Stop before asking for a replacement identity or suggesting an eligibility check for those operations.

For a verification request, obtain a fresh exact-task export through the export owner and reconcile it against the confirmed request and pre-import baseline. For an existing import request, monitor the original process ID through the governed loader.

The offline adapter uses the selected project workspace for outputs. For sources outside a project, it defaults to the source directory. Pass `--workspace-root` to select an existing authorized output workspace. Confirm the blueprint against the baseline export environment and release before import. Reconciliation of an older blueprint without this information requires a fresh normalization and confirmation.

## Source-Backed Task Behavior

- Check template name and priority independently against the fresh export and the full batch.
- Require the effective start date to precede the end date when both are supplied.
- Read usage from the fresh baseline. For an in-use template or an unknown usage flag, permit only an end-date change.
- Preserve unspecified attributes on update and request unresolved inputs on create. An explicitly cleared header end date is an empty CSV cell. Rollback restores the pre-change export value, including an empty cell. Verify the exact target row and its empty end date in a fresh export.
- Validate assignment references for the selected assignment type before building the three-member CSV payload.
- To copy a template, identify its header and item assignments in a fresh export. Give the new header a unique name and priority. Initialize its `ObjectVersionNumber` to `1` and preserve the exported format of its start date. Use the new parent's name and priority on each assignment, preserving the source organization, item number and group. After import, reconcile the header and each assignment against a fresh export. Live qualification ran on pod revision `11.13.27.01.0`. Exact 26.10 runtime parity remains unverified. A retry that changed only the date format still returned `JBO-26041`. The successful import also initialized the new header version to `1`. The underlying database constraint remains unknown.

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

Use the parent functional-area skill `erp.financials.revenue-management` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
