---
skill_id: "hcm.global-payroll.payroll-payments-and-payslip.personal-payment-method-preferences"
name: "Personal Payment Method Preferences Setup Task Guidance"
description: "Provides task-specific setup guidance for Personal Payment Method Preferences under the Payroll Payments and Payslip functional area."
layer: "pillar"
pillar: "HCM"
offering: "Global Payroll"
functional_area: "Payroll Payments and Payslip"
functional_area_code: "ORA_PAYROLL_PAYMENTS_AND_PAYSLIP"
task_code: "CUSTOM_PERSONAL_PAYMENT_METHOD_PREFERENCES"
task_name: "Personal Payment Method Preferences"
parent_skill_id: "hcm.global-payroll.payroll-payments-and-payslip"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "REST"
businessObject: "PaymentMethodOptions"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM global payroll pillar team"
version: "0.2.0"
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
uses_core:
  - "core.auth.fusion-oauth-authentication"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-payments-and-payslip/personal-payment-method-preferences/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-payments-and-payslip/personal-payment-method-preferences/current/"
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
    - "11.13.27.01.0 or later"
side_effects:
  - "Read-only release eligibility preflight; shared OAuth may refresh its local gitignored Fusion Common token cache."
required_privileges:
  - "Authenticated Fusion Common access to target-environment release information"
---

# Personal Payment Method Preferences Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Personal Payment Method Preferences` under `Payroll Payments and Payslip`.

## Setup Task Skill Contract

- task_code: `CUSTOM_PERSONAL_PAYMENT_METHOD_PREFERENCES`
- task_name: `Personal Payment Method Preferences`
- parent_skill_id: `hcm.global-payroll.payroll-payments-and-payslip`
- pillar: `HCM`
- offering: `Payroll`
- functional_area: `Payroll Payments and Payslip`
- functional_area_code: `ORA_PAYROLL_PAYMENTS_AND_PAYSLIP`
- available_flag: `Y`
- export_import_supported_flag: `N`
- csv_export_import_supported_flag: `N`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Minimum Release Availability

This task requires the exact target environment's current release to be
**11.13.27.01.0 or later**, inclusive. Before every task-specific operation,
including preference reads, metadata requests, sample generation, validation,
preparation, preview, or load, execute PPMP.LOOKUP_RELEASE and PPMP.CHECK_RELEASE
from the compiled ora-resource graph. The lookup contract is owned by
ora-resource/ora_reference_lookups.md; eligibility policy is owned by
ora-resource/ora_design_enforcement.md.

A lower release makes the task unavailable. Missing, invalid, or failed release
verification blocks execution. Both paths stop at RETURN_ISSUES; no waiver,
alternate route, or registry-readiness override may bypass eligibility.
Informational help may explain availability without executing the task. This
controls FSCR task availability and does not change Fusion server-side API
permissions.

## Download Fusion Data Loader Sample

Use this workflow when `dataloader_import_mode: "REST"` and a Fusion Data Loader sample is needed for the task’s business object.

1. Pass the Minimum Release Availability gate, then confirm that `PaymentMethodOptions` is the exact registered Data Loader business object.
2. Generate the default editable XLSX sample through `core.data-loader`:

   ```bash
   python3 core/data-loader/scripts/generate_sample_dat.py \
     "PaymentMethodOptions" \
     --output-dir "<project-artifact-directory>"
   ```

3. Keep the generated workbooks together:
   - editable sample
   - attribute-details workbook
   - key-fields workbook
4. Review the generated headers and key fields before preparing source data. The operation uses read-only Fusion metadata and does not upload or import data.
5. Use the generated editable workbook as the starting point for the later Data Loader preparation and approval workflow.

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Personal Payment Method Preferences` under `Payroll Payments and Payslip`.

## Setup Task Metadata

- Task name: `Personal Payment Method Preferences`
- Task code: `CUSTOM_PERSONAL_PAYMENT_METHOD_PREFERENCES`
- Available: `Y`
- Export/import supported: `N`
- CSV export/import supported: `N`
- CSV export/import routing: `not supported`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `N`, so this task is not marked as CSV export/import supported in the effective setup-task catalog.

Do not route CSV export work to `shared.setup-export.task-level-export` or CSV import work to `core.data-loader` unless live Fusion metadata or Oracle guidance confirms support. Use `shared.validation.setup-data-validator` only when a setup data artifact is available for review. Use `shared.validation.reference-data-validator` when the task depends on cross-pillar reference data.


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
