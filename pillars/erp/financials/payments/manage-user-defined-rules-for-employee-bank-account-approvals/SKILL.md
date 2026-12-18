---
skill_id: "erp.financials.payments.manage-user-defined-rules-for-employee-bank-account-approvals"
name: "Manage User-Defined Rules for Employee Bank Account Approvals Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage User-Defined Rules for Employee Bank Account Approvals under the Payments functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Payments"
functional_area_code: "ORA_FIN_PAYMENTS"
task_code: "ORA_IBY_MANAGE_USER_DEFINED_RULES_FOR_EMP_BANK_ACCT_APPROVALS"
task_name: "Manage User-Defined Rules for Employee Bank Account Approvals"
parent_skill_id: "erp.financials.payments"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "SPREADSHEET"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/payments/manage-user-defined-rules-for-employee-bank-account-approvals/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/payments/manage-user-defined-rules-for-employee-bank-account-approvals/current/"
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

# Manage User-Defined Rules for Employee Bank Account Approvals Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage User-Defined Rules for Employee Bank Account Approvals` under `Payments`.

## Setup Task Skill Contract

- task_code: `ORA_IBY_MANAGE_USER_DEFINED_RULES_FOR_EMP_BANK_ACCT_APPROVALS`
- task_name: `Manage User-Defined Rules for Employee Bank Account Approvals`
- parent_skill_id: `erp.financials.payments`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Payments`
- functional_area_code: `ORA_FIN_PAYMENTS`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `SPREADSHEET`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage User-Defined Rules for Employee Bank Account Approvals` under `Payments`.

## Setup Task Metadata

- Task name: `Manage User-Defined Rules for Employee Bank Account Approvals`
- Task code: `ORA_IBY_MANAGE_USER_DEFINED_RULES_FOR_EMP_BANK_ACCT_APPROVALS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `SPREADSHEET`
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

Use the parent functional-area skill `erp.financials.payments` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Common spreadsheet workflow route

This task owns catalog identity, workflow selection and configuration access for
the supplied Payments External Bank Account Approval objective. Retain originating
FSM task `ORA_IBY_MANAGE_USER_DEFINED_RULES_FOR_EMP_BANK_ACCT_APPROVALS`.
The existing task is associated with Financials / Payments through the custom
association catalog and materialized in the effective hierarchy. This repository
association does not prove tenant task visibility.
Confirm employee-bank scope and the selected target template;
do not infer support for every external bank account from the task name.

Select `FinPmtExtBankAccountApproval` in the common [workflow directory](../../application-extensions/manage-workflow-rules-in-spreadsheet/references/supported-workflows.md)
and load only its [product references](../../payments/references/workflows/external-bank-account-approval/README.md).
Delegate preparation, ZIP verification, upload, ESS processing and recovery to
`erp.financials.application-extensions.manage-workflow-rules-in-spreadsheet`,
retaining this task as the originating FSM task. The common spreadsheet entry
is also registered; its use retains the same product metadata and security owner.

Metadata discovery and byte-preserving template copies are available. Offer
SOP-assisted preparation only when the registration's adapter coverage supports
it. Check the selected template's sheet-specific actions and declared limits;
registration alone does not certify native Excel execution or tenant readiness.
Preserve unsupported policy requirements and record the precise adapter gap.

Catalog flags and generated `SPREADSHEET` import-mode metadata do not establish
an alternative rule-package execution route. Use the common route's project,
review, immutable-artifact, deployment and recovery gates; do not substitute
FSM/CSV, Data Loader, browser or direct REST execution for a missing stage.

## Configuration security

Declare [this task's security requirements](references/security-requirements.json).
The seeded option is **Financial Application Administrator**
(`ORA_FUN_FINANCIAL_APPLICATION_ADMINISTRATOR_JOB`), or an approved custom role
containing **Manage Financial Applications Workflow Rules**
(`FUN_MANAGE_FINANCIAL_APPLICATIONS_WORKFLOW_RULES_PRIV`). This follows the
repository's [common-privilege clarification](../../application-extensions/manage-workflow-rules-in-spreadsheet/references/manage-workflow-rules-security.md),
rather than the original matrix's dedicated bank-account privilege.

Display both role and privilege names/codes without checking assignments or
effective grants, requesting evidence, or adding a separate security confirmation.
This skill does not grant access. Shared BOSS requirements
apply when their corresponding common execution stages are selected.
