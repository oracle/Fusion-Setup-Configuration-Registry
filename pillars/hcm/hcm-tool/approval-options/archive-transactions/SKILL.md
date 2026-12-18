---
skill_id: "hcm.hcm-tool.approval-options.archive-transactions"
name: "Archive Transactions Setup Task Guidance"
description: "Provides task-specific setup guidance for Archive Transactions under the Approval Options functional area."
layer: "pillar"
pillar: "HCM"
offering: "HCM Tool"
functional_area: "Approval Options"
functional_area_code: "CUSTOM_APPROVAL_OPTIONS"
task_code: "CUSTOM_ARCHIVE_TRANSACTIONS"
task_name: "Archive Transactions"
parent_skill_id: "hcm.hcm-tool.approval-options"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "REST"
businessObject: "archiveTransactions"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM hcm tool pillar team"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-tool/approval-options/archive-transactions/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-tool/approval-options/archive-transactions/current/"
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

# Archive Transactions Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Archive Transactions` under `Approval Options`.

## Setup Task Skill Contract

- task_code: `CUSTOM_ARCHIVE_TRANSACTIONS`
- task_name: `Archive Transactions`
- parent_skill_id: `hcm.hcm-tool.approval-options`
- pillar: `HCM`
- offering: `HCM Tool`
- functional_area: `Approval Options`
- functional_area_code: `CUSTOM_APPROVAL_OPTIONS`
- available_flag: `Y`
- export_import_supported_flag: `N`
- csv_export_import_supported_flag: `N`
- dataloader_import_mode: `REST`
- businessObject: `archiveTransactions`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Process Selection

Apply the parent skill's [Fresh Process Selection for Multiple Matches](../SKILL.md#fresh-process-selection-for-multiple-matches) for every report, configuration request, and verification lookup. Multiple returned records always require a fresh choice of Process Name or ProcessId. Do not resolve ambiguity from chat history or reuse a selection from an earlier request. A reply may resolve only the pending lookup's displayed candidates.

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Archive Transactions` under `Approval Options`.

## Setup Task Metadata

- Task name: `Archive Transactions`
- Task code: `CUSTOM_ARCHIVE_TRANSACTIONS`
- Available: `Y`
- Export/import supported: `N`
- CSV export/import supported: `N`
- CSV export/import routing: `not supported`
- Data Loader import mode: `REST`
- Business Object: `archiveTransactions`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `N`, so this task is not marked as CSV export/import supported in the effective setup-task catalog.

Do not route CSV export work to `shared.setup-export.task-level-export` or CSV import work to `core.data-loader` unless live Fusion metadata or Oracle guidance confirms support. Use `shared.validation.setup-data-validator` only when a setup data artifact is available for review. Use `shared.validation.reference-data-validator` when the task depends on cross-pillar reference data.


## Post-Data-Loader Verification

Follow the parent [Post-Data-Loader Verification](../SKILL.md#post-data-loader-verification) policy after any submitted Archive Transactions load. Use read-only verification of the selected process's archive-period setting. Do not submit or request approval for a manual REST write or fallback action after Data Loader submission. If readback differs, report the change as not yet verified and stop without another mutation; use the Data Loader workflow for any later user-requested diagnosis or corrective load.

## Download Fusion Data Loader Sample

Use this workflow when `dataloader_import_mode: "REST"` and a Fusion Data Loader sample is needed for the task’s business object.

1. Confirm that `archiveTransactions` is the exact registered Data Loader business object.
2. Generate the default editable XLSX sample through `core.data-loader`:

   ```bash
   python3 core/data-loader/scripts/generate_sample_dat.py \
     "archiveTransactions" \
     --output-dir "<project-artifact-directory>"
   ```

3. Keep the generated workbooks together:
   - editable sample
   - attribute-details workbook
   - key-fields workbook
4. Review the generated headers and key fields before preparing source data. The operation uses read-only Fusion metadata and does not upload or import data.
5. Use the generated editable workbook as the starting point for the later Data Loader preparation and approval workflow.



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

Use the parent functional-area skill `hcm.hcm-tool.approval-options` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
