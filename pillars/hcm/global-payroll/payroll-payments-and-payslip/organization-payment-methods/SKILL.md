---
skill_id: "hcm.global-payroll.payroll-payments-and-payslip.organization-payment-methods"
name: "Organization Payment Methods Setup Task Guidance"
description: "Provides task-specific setup guidance for Organization Payment Methods under the Payroll Payments and Payslip functional area."
layer: "pillar"
pillar: "HCM"
offering: "Global Payroll"
functional_area: "Payroll Payments and Payslip"
functional_area_code: "ORA_PAYROLL_PAYMENTS_AND_PAYSLIP"
task_code: "PAY_MANAGE_ORGANIZATION_PAYMENT_METHODS"
task_name: "Organization Payment Methods"
parent_skill_id: "hcm.global-payroll.payroll-payments-and-payslip"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "HDL"
businessObject: "OrganizationPaymentMethod"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM global payroll pillar team"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-payments-and-payslip/organization-payment-methods/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-payments-and-payslip/organization-payment-methods/current/"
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

# Organization Payment Methods Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Organization Payment Methods` under `Payroll Payments and Payslip`.

## Setup Task Skill Contract

- task_code: `PAY_MANAGE_ORGANIZATION_PAYMENT_METHODS`
- task_name: `Organization Payment Methods`
- parent_skill_id: `hcm.global-payroll.payroll-payments-and-payslip`
- pillar: `HCM`
- offering: `Payroll`
- functional_area: `Payroll Payments and Payslip`
- functional_area_code: `ORA_PAYROLL_PAYMENTS_AND_PAYSLIP`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `HDL`
- businessObject: `OrganizationPaymentMethod`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Organization Payment Methods` under `Payroll Payments and Payslip`.

## Setup Task Metadata

- Task name: `Organization Payment Methods`
- Task code: `PAY_MANAGE_ORGANIZATION_PAYMENT_METHODS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `HDL`
- Data Loader business object: `OrganizationPaymentMethod`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Global Payroll`
- Functional area / Setup Object: `Payroll Payments and Payslip`
- Setup task name: `Organization Payment Methods`
- Setup task code: `PAY_MANAGE_ORGANIZATION_PAYMENT_METHODS`


## HDL Import Workflow

Use `core.data-loader` for setup data imports with:

- Data Loader import mode: `HDL`
- Business object: `OrganizationPaymentMethod`

Prepare and validate the HDL source through the Data Loader workflow. Review the immutable import preview and obtain the required explicit approval before uploading or initiating the load in Fusion.

Never request, populate, modify, default, derive, generate, or copy `SourceSystemOwner` or `SourceSystemId`. Leave both blank in editable sources. Retain both columns in generated DAT METADATA and pass empty values in the corresponding operation-row positions; never use source-key-qualified parent references. Apply this policy to `OrganizationPaymentMethod`, `PaymentSource`, and `PaymentMethodRule` for create, update, copy, and delete. Use supported business keys or freshly validated identifiers. Missing or blank source keys must not block generation; preserve existing Fusion source keys unchanged on edits and deletes. Reject supplied nonblank source keys without requesting replacement values. Follow [FSCR Blank Source-System Values Policy](ora-resource/ora_input_validation.md#fscr-blank-source-system-values-policy) for validation and parent-linkage requirements.

Never expect or request user input for `OrganizationPaymentMethodCode` or `PaymentSourceCode`. For every new OrganizationPaymentMethod, always derive `OrganizationPaymentMethodCode` by copying `OrganizationPaymentMethodName` exactly. For every new PaymentSource, always derive `PaymentSourceCode` by copying `PaymentSourceName` exactly, including when the source is added to an existing OPM. Apply this derivation during initial input normalization, before required-field, hierarchy-reference, or rule-condition checks; do not defer it to `OPM.APPLY_DEFAULTS`. Apply it whether incoming create-code values are absent, blank, or populated, replacing supplied create codes with the corresponding exact names while retaining original input evidence. Use the derived codes consistently in references to new components across all supported input formats and bulk hierarchies. Missing codes must never cause a prompt, blocker, confirmation, dependency, or waiver. If a name is missing or invalid, request or correct the name only; never abbreviate, trim, truncate, case-convert, or invent a code. Preserve verified persisted identities for existing-record references, updates, and deletes; never re-key existing records from their display names. Follow [Mandatory Code Derivation Contract](ora-resource/ora_defaulting_rules.md#mandatory-code-derivation-contract) for the owning derivation rules and [Mandatory Derived-Code Input Policy](ora-resource/ora_input_validation.md#mandatory-derived-code-input-policy) for validation sequencing.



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

Use the parent functional-area skill `hcm.global-payroll.payroll-payments-and-payslip` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
