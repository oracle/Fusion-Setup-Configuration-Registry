---
skill_id: "erp.financials.revenue-management.manage-standalone-selling-price-profiles"
name: "Manage Standalone Selling Price Profiles Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Standalone Selling Price Profiles under the Revenue Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Revenue Management"
functional_area_code: "ORA_VRM_REVENUE_MANAGEMENT"
task_code: "ORA_VRM_MANAGE_REVENUE_PRICE_PROFILES"
task_name: "Manage Standalone Selling Price Profiles"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-management/manage-standalone-selling-price-profiles/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-management/manage-standalone-selling-price-profiles/current/"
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
    - "26.10"
    - "27A"
    - "27B"
side_effects: []
required_privileges: []
---

# Manage Standalone Selling Price Profiles Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Standalone Selling Price Profiles` under `Revenue Management`.

## Setup Task Skill Contract

- task_code: `ORA_VRM_MANAGE_REVENUE_PRICE_PROFILES`
- task_name: `Manage Standalone Selling Price Profiles`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Standalone Selling Price Profiles` under `Revenue Management`.

## Setup Task Metadata

- Task name: `Manage Standalone Selling Price Profiles`
- Task code: `ORA_VRM_MANAGE_REVENUE_PRICE_PROFILES`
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
- Setup task name: `Manage Standalone Selling Price Profiles`
- Setup task code: `ORA_VRM_MANAGE_REVENUE_PRICE_PROFILES`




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

## Profile design review

Read [input validation](ora-resource/ora_input_validation.md), [reference lookups](ora-resource/ora_reference_lookups.md), [dependency readiness](ora-resource/ora_dependency_readiness.md), [defaulting rules](ora-resource/ora_defaulting_rules.md), [design enforcement](ora-resource/ora_design_enforcement.md) and [error handling](ora-resource/ora_error_handling.md) in that order. Return a design and unresolved issues. The catalog declares FSM transport support. Executable create and update operations require task-specific persistence and field evidence before implementation handoff. For an approved change to MinimumLineCount on one existing profile, use the [offline header adapter](scripts/fsm_task_adapter.py) to build and validate the forward and reverse candidates against the approved baseline and exact-task template. Submit through the assigned Run Book Data Loader task after preflight and Task Hook validation. Use the adapter's reconcile command on a fresh full export after each authorized operation.

### Export evidence for reconciliation and rollback

Record the **ESS request ID of the post-operation export** from the export job status for the selected environment. Pass it to `reconcile --expected-export-request`. Use the export job's ESS ID, distinct from the setup process ID in the ZIP filename and from the import request ID. If independent job evidence is missing, stop before reporting verification. The adapter requires a completed export for the same environment and release with the expected, newer ESS ID.

For rollback, pass the original export as `--before` and the independently obtained post-forward export as `--current`, with `--expected-current-request`. The rollback restores the approved field from the original export and copies its other header fields from current state. Reconcile using the post-forward baseline, rollback blueprint and a separate post-rollback export. The blueprint binds all four original collections by row digest, including duplicates. A concurrent edit can be preserved during reversal and still cause exact restoration to fail; report that drift. Regenerate older rollback blueprints lacking this binding. The compatibility CLI also requires `--current` and its export ESS ID for rollback, and the observed export ESS ID for either reconciliation direction.

## Source-Backed Task Behavior

- Match the header by Name, the 26D TemplateEO alternate key. Require exactly one baseline match before preparing a MinimumLineCount update.
- Verify references and assignment periods. The FmvProfileServiceAMImpl import path validates them before handing persistence to MigratorHelper.readXML.
- Verify the target template before using the four CSV members observed on build 11.13.27.01.0. A controlled MinimumLineCount update from 26 to 27 and rollback to 26 preserved assignments, price assignments and translations. Both ZIPs contained one header row and all three child CSVs with column headers only. Fresh full exports matched every child field and duplicate count; the rollback also restored the entire header collection.

## Workbook authority and request routing

Use the [SSP workbook guide](references/workbook-guide.md) for 26.10, 27A and 27B. The workbook is the design authority across these releases. Its source labels identify what was inspected. Keep each claim's UI, entity, import, or proposed read context and its evidence status.

For a field, reference, or read-design question, look up the BO occurrence and Field ID before consulting the field contract, LOV or validator. For a proposed query, present the supported design and its authorization prerequisites. An executable query service is unverified. For an approved maintenance update, follow the existing export, preview, Data Loader and reconciliation route. Only the existing-header MinimumLineCount operation has live round-trip evidence.

The empty local privilege list applies to offline planning. Opening the native UI, reading protected data and importing a package each require the permissions for that operation. Registry readiness describes local planning nodes and the qualified adapter. Workbook-wide design completion, query deployment and other mutation capabilities remain unverified.
