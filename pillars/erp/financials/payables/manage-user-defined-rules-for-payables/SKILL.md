---
skill_id: "erp.financials.payables.manage-user-defined-rules-for-payables"
name: "Manage User-Defined Rules for Payables Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage User-Defined Rules for Payables under the Payables functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Payables"
functional_area_code: "FIN_PAYABLES_DEPLOYED"
task_code: "ORA_MANAGE_PAYABLES_QUEUE_DEFINITIONS"
task_name: "Manage User-Defined Rules for Payables"
parent_skill_id: "erp.financials.payables"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "ESS"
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
  - "erp.financials.application-extensions.manage-workflow-rules-in-spreadsheet"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/payables/manage-user-defined-rules-for-payables/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/payables/manage-user-defined-rules-for-payables/current/"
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
required_privileges:
  - "Financial Application Administrator (ORA_FUN_FINANCIAL_APPLICATION_ADMINISTRATOR_JOB) or an approved custom role with the associated configuration privilege"
  - "Manage Financial Applications Workflow Rules (FUN_MANAGE_FINANCIAL_APPLICATIONS_WORKFLOW_RULES_PRIV)"
---

# Manage User-Defined Rules for Payables Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage User-Defined Rules for Payables` under `Payables`.

## Setup Task Skill Contract

- task_code: `ORA_MANAGE_PAYABLES_QUEUE_DEFINITIONS`
- task_name: `Manage User-Defined Rules for Payables`
- parent_skill_id: `erp.financials.payables`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Payables`
- functional_area_code: `FIN_PAYABLES_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `ESS`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage User-Defined Rules for Payables` under `Payables`.

## Setup Task Metadata

- Task name: `Manage User-Defined Rules for Payables`
- Task code: `ORA_MANAGE_PAYABLES_QUEUE_DEFINITIONS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `ESS`
- Business Object: ``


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

Use the parent functional-area skill `erp.financials.payables` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Common spreadsheet workflow route

This task owns catalog identity, workflow selection and configuration access.
Delegate template copies, policy preparation, review, ZIP upload and ESS processing
to [Manage Workflow Rules in Spreadsheet](../../application-extensions/manage-workflow-rules-in-spreadsheet/SKILL.md); do not copy its adapters.
Pass originating FSM task `ORA_MANAGE_PAYABLES_QUEUE_DEFINITIONS` and the exact workflow code:

- Payables Queue Management: `FinApInvoiceExceptions`.
- Exception Invoice Owner: `FinApInvoiceExceptionsOwner`.
- User-Defined Holds: `FinApUserHolds`.

Select through the common [workflow directory](../../application-extensions/manage-workflow-rules-in-spreadsheet/references/supported-workflows.md). A shared task code does not select a workflow.
Honor the selected product references, enablement and adapter limits. Non-approval
actions remain blocked at dependent preparation where validator coverage is absent.
Catalog export/import flags do not replace this SRC route: do not route these rule
packages through FSM/CSV import or Data Loader. Keep the active project, identity,
review, immutable-artifact, deployment and recovery gates of the common task.

## Configuration security

The common task reads [this task's security requirements](references/security-requirements.json).
The seeded job role is **Financial Application Administrator** (`ORA_FUN_FINANCIAL_APPLICATION_ADMINISTRATOR_JOB`).
Its associated configuration privilege is **Manage Financial Applications Workflow Rules** (`FUN_MANAGE_FINANCIAL_APPLICATIONS_WORKFLOW_RULES_PRIV`).
An administrator may instead provision an approved custom role containing that
privilege; the operator need not also hold the broad seeded role. Declare these
requirements without checking role assignments or effective grants, requesting
access evidence, or adding a separate security confirmation. Follow the common
[security guidance](../../application-extensions/manage-workflow-rules-in-spreadsheet/references/manage-workflow-rules-security.md).
Shared BOSS permissions are additional requirements; this task
does not grant access.
Display both the seeded option and the privilege needed for a custom role at selection.
Proceed with normal workflow checks and approvals. If a downstream operation
denies access, preserve its diagnostics and present the declared requirements as
possible user checks; do not retry writes automatically or switch identities.
