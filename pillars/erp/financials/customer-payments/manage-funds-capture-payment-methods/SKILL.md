---
skill_id: "erp.financials.customer-payments.manage-funds-capture-payment-methods"
name: "Manage Funds Capture Payment Methods Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Funds Capture Payment Methods under the Customer Payments functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Customer Payments"
functional_area_code: "ORA_FIN_CUSTOMER_PAYMENTS"
task_code: "IBY_MANAGE_FUNDS_CAPTURE_PAYMENT_METHODS"
task_name: "Manage Funds Capture Payment Methods"
parent_skill_id: "erp.financials.customer-payments"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customer-payments/manage-funds-capture-payment-methods/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customer-payments/manage-funds-capture-payment-methods/current/"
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

# Manage Funds Capture Payment Methods Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Funds Capture Payment Methods` under `Customer Payments`.

## Setup Task Skill Contract

- task_code: `IBY_MANAGE_FUNDS_CAPTURE_PAYMENT_METHODS`
- task_name: `Manage Funds Capture Payment Methods`
- parent_skill_id: `erp.financials.customer-payments`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Customer Payments`
- functional_area_code: `ORA_FIN_CUSTOMER_PAYMENTS`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Funds Capture Payment Methods` under `Customer Payments`.

## Setup Task Metadata

- Task name: `Manage Funds Capture Payment Methods`
- Task code: `IBY_MANAGE_FUNDS_CAPTURE_PAYMENT_METHODS`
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
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Customer Payments`
- Setup task name: `Manage Funds Capture Payment Methods`
- Setup task code: `IBY_MANAGE_FUNDS_CAPTURE_PAYMENT_METHODS`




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

Use the parent functional-area skill `erp.financials.customer-payments` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Source-backed task behavior

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: IBY_FC_PAYMENT_METHOD::Attribute1, IBY_FC_PAYMENT_METHOD::Attribute10, IBY_FC_PAYMENT_METHOD::Attribute11, IBY_FC_PAYMENT_METHOD::Attribute12, IBY_FC_PAYMENT_METHOD::Attribute13, IBY_FC_PAYMENT_METHOD::Attribute14, IBY_FC_PAYMENT_METHOD::Attribute15, IBY_FC_PAYMENT_METHOD::Attribute2, IBY_FC_PAYMENT_METHOD::Attribute3, IBY_FC_PAYMENT_METHOD::Attribute4, IBY_FC_PAYMENT_METHOD::Attribute5, IBY_FC_PAYMENT_METHOD::Attribute6, IBY_FC_PAYMENT_METHOD::Attribute7, IBY_FC_PAYMENT_METHOD::Attribute8, IBY_FC_PAYMENT_METHOD::Attribute9, IBY_FC_PAYMENT_METHOD::AttributeCategory, IBY_FC_PAYMENT_METHOD::Code, IBY_FC_PAYMENT_METHOD::Description, IBY_FC_PAYMENT_METHOD::EndDate, IBY_FC_PAYMENT_METHOD::FormatValue, IBY_FC_PAYMENT_METHOD::InactiveDate, IBY_FC_PAYMENT_METHOD::InstrumentType, IBY_FC_PAYMENT_METHOD::PaymentChannelCode, IBY_FC_PAYMENT_METHOD::PaymentChannelName, IBY_FC_PAYMENT_METHOD::SeededFlag, IBY_FC_PAYMENT_METHOD::StartDate, IBY_FC_PAYMENT_METHOD_TRANSLATION::Description, IBY_FC_PAYMENT_METHOD_TRANSLATION::Language, IBY_FC_PAYMENT_METHOD_TRANSLATION::PaymentChannelCode, IBY_FC_PAYMENT_METHOD_TRANSLATION::PaymentChannelName, IBY_FC_PAYMENT_METHOD_TRANSLATION::SourceLang, ORA_IBY_FC_PAYMENT_METH_ATTR::AttributeApplicability, ORA_IBY_FC_PAYMENT_METH_ATTR::AttributeCode, ORA_IBY_FC_PAYMENT_METH_ATTR::PaymentFlow, ORA_IBY_FC_PAYMENT_METH_ATTR::PaymentMethodCode -->
<!-- fscr-update-fields: IBY_FC_PAYMENT_METHOD::Attribute1, IBY_FC_PAYMENT_METHOD::Attribute10, IBY_FC_PAYMENT_METHOD::Attribute11, IBY_FC_PAYMENT_METHOD::Attribute12, IBY_FC_PAYMENT_METHOD::Attribute13, IBY_FC_PAYMENT_METHOD::Attribute14, IBY_FC_PAYMENT_METHOD::Attribute15, IBY_FC_PAYMENT_METHOD::Attribute2, IBY_FC_PAYMENT_METHOD::Attribute3, IBY_FC_PAYMENT_METHOD::Attribute4, IBY_FC_PAYMENT_METHOD::Attribute5, IBY_FC_PAYMENT_METHOD::Attribute6, IBY_FC_PAYMENT_METHOD::Attribute7, IBY_FC_PAYMENT_METHOD::Attribute8, IBY_FC_PAYMENT_METHOD::Attribute9, IBY_FC_PAYMENT_METHOD::AttributeCategory, IBY_FC_PAYMENT_METHOD::Code, IBY_FC_PAYMENT_METHOD::Description, IBY_FC_PAYMENT_METHOD::EndDate, IBY_FC_PAYMENT_METHOD::FormatValue, IBY_FC_PAYMENT_METHOD::InactiveDate, IBY_FC_PAYMENT_METHOD::InstrumentType, IBY_FC_PAYMENT_METHOD::PaymentChannelName, IBY_FC_PAYMENT_METHOD::StartDate, IBY_FC_PAYMENT_METHOD_TRANSLATION::Description, IBY_FC_PAYMENT_METHOD_TRANSLATION::PaymentChannelName, IBY_FC_PAYMENT_METHOD_TRANSLATION::SourceLang, ORA_IBY_FC_PAYMENT_METH_ATTR::AttributeApplicability -->

- This task supports creating and updating funds capture payment methods and explicitly scoped applicability/translation rows. End-dating is an update; physical deletion is not established. Select stable business keys from the current task export; preserve other parents, payment flows, language rows and unspecified fields. Do not ask for internal database IDs.

- Read ora_input_validation.md, ora_dependency_readiness.md, ora_reference_lookups.md, ora_defaulting_rules.md, ora_design_enforcement.md and ora_error_handling.md in ora-resource. Use the compiled task registry and the central rule planner. Resolve only relevant conditional requirements; missing DFF semantic mapping does not block ordinary blank/preserve requests.

- Run Book owns business intake and orchestration. The task runtime scripts/fsm_task_adapter.py provides offline normalization, package preparation, validation and reconciliation under e2e-adapter.json; it is not an import client. Use the exact same-task template and a fresh baseline, show the complete normalized business design and sourced defaults, then follow core.data-loader for its preview, approval and import workflow. Keep dataloader_import_mode FSM and businessObject empty. Exact ASM_SETUP_CSV_METADATA.xml ObjectShortName supplies archive identity.

- The transport Code equals PaymentChannelCode on both create and update; it is never an independently editable alias. The no-end-date sentinel is 4712-12-31; omitted updates preserve baseline. Child applicability uses full-word REQUIRED/OPTIONAL/DISABLED. Do not promise CVV transaction enforcement from a stored security-code requirement. Refresh relevant installed-language/instrument and configured-flexfield metadata through the resource contracts.

- After import, compare a fresh same-task export for every requested target and all preserved non-target rows. Reconcile root and translated business text independently; do not assume automatic language propagation. Follow error handling for uncertain outcomes, reverse updates and synchronization failures. A process success alone is not completion.

## CSV date and metadata provenance

Keep normalized business dates as ISO calendar dates; serialize only declared date fields using the exact unambiguous same-column format from the current baseline. Empty, mixed or invalid date-format evidence blocks preparation. Preserve template structure and baseline metadata bytes separately. Validation and reconciliation retain raw requested/candidate/export values while comparing declared dates semantically; timestamps and free text are unchanged. This does not assert that any alternate wire format is rejected by Fusion.
