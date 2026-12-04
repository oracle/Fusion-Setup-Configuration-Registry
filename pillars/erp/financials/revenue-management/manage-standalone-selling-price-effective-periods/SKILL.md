---
skill_id: "erp.financials.revenue-management.manage-standalone-selling-price-effective-periods"
name: "Manage Standalone Selling Price Effective Periods Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Standalone Selling Price Effective Periods under the Revenue Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Revenue Management"
functional_area_code: "ORA_VRM_REVENUE_MANAGEMENT"
task_code: "ORA_VRM_MANAGE_REVENUE_PRICE_EFFECTIVE_PERIODS"
task_name: "Manage Standalone Selling Price Effective Periods"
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
  - "core.auth.fusion-oauth-authentication"
  - "core.data-loader.task-hook"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-management/manage-standalone-selling-price-effective-periods/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-management/manage-standalone-selling-price-effective-periods/current/"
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

# Manage Standalone Selling Price Effective Periods Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Standalone Selling Price Effective Periods` under `Revenue Management`.

## Setup Task Skill Contract

- task_code: `ORA_VRM_MANAGE_REVENUE_PRICE_EFFECTIVE_PERIODS`
- task_name: `Manage Standalone Selling Price Effective Periods`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Standalone Selling Price Effective Periods` under `Revenue Management`.

## Setup Task Metadata

- Task name: `Manage Standalone Selling Price Effective Periods`
- Task code: `ORA_VRM_MANAGE_REVENUE_PRICE_EFFECTIVE_PERIODS`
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
- Functional area / Setup Object: `Revenue Management`
- Setup task name: `Manage Standalone Selling Price Effective Periods`
- Setup task code: `ORA_VRM_MANAGE_REVENUE_PRICE_EFFECTIVE_PERIODS`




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

## Task-specific workflow

Begin implementation through router/implementation-router and an active Run Book. This task owns period definitions and translations, not SSP prices, profiles or contract processing. The parent area owns sequencing.

Read [evidence and limitations](references/evidence.md) and [assisted preparation](references/assisted-preparation.md). Task Hook selects the compiled task graph and its required execution guide. Incomplete nodes remain explicit. Any framework-governed readiness override preserves key, ownership, privilege and approval controls.

Before any live task command, apply [assisted execution safeguards](references/execution-safeguards.md). This task requires fresh, user-supervised account selection for each invocation and an exclusive private export destination. Pass the same explicit environment profile with `--force-login --no-open-browser`; cached-token reuse and unattended execution are outside this task's supported route. Stop if the account or destination preconditions cannot be established. These execution preconditions are not business-rule waivers or extra import approvals.

For FSM keep businessObject empty and use exact ObjectShortName from same-task metadata. Obtain template and fresh export through shared.setup-export.task-level-export. Preserve metadata bytes, header order, parent references, unspecified rows and unchanged values. Do not invent date serialization, translation defaults, flex segment meanings or public CRUD endpoints.

Create and same-key update are intended scope; field-level and generic import semantics remain independently evidenced. Changing date or Language keys is not an ordinary update. Delete, automatic cleanup and key-changing end-date are unqualified.

Use shared.validation.setup-data-validator for shared artifact checks and reference-data-validator for its declared scope. Data Loader Task Hook owns ordered evaluation of these Ora Resources, task preview and approval-envelope binding. Live import runs exclusively through core.data-loader under the active Run Book and its current approval and persistence contract. Conditional DFF and translation rules block only applicable changes. Registry readiness is not completed validation or live qualification.

Before import, apply the overlap and continuity checks in [design enforcement](ora-resource/ora_design_enforcement.md). Detected overlaps or gaps within intended continuous coverage stop prevalidation and require corrected dates; never shift dates automatically. The user-supplied UI error VRM-3765140 supports this policy; FSM enforcement remains unqualified.

Internal rule and dependency IDs use `SSP_EFF_PRD`; resolver names use the matching lowercase `ssp_eff_prd` prefix.

### Rule resources

- [Input validation](ora-resource/ora_input_validation.md)
- [Reference lookups](ora-resource/ora_reference_lookups.md)
- [Dependencies](ora-resource/ora_dependency_readiness.md)
- [Defaults](ora-resource/ora_defaulting_rules.md)
- [Design enforcement](ora-resource/ora_design_enforcement.md)
- [Error handling](ora-resource/ora_error_handling.md)

<!-- fscr-update-fields:  -->

## SSP business-rule validation

Use the pure `validate_period_changes` function in `scripts/ssp_eff_prd_rules.py` for parsed parent-period intent and baseline rows, as described in [assisted preparation](references/assisted-preparation.md). It performs no file, ZIP, CSV, authentication or network operations. Task Hook still evaluates every applicable rule and binds results to the actual prepared artifact.

Package preparation and post-import comparison are assisted. This skill does not ship an automatic package builder, reconciliation engine or rollback engine. Existing shared export and Data Loader services are consumed unchanged; no core extension is required.
