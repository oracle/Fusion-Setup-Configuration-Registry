---
skill_id: "erp.financials.revenue-management.manage-source-document-types"
name: "Manage Source Document Types Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Source Document Types under the Revenue Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Revenue Management"
functional_area_code: "ORA_VRM_REVENUE_MANAGEMENT"
task_code: "ORA_VRM_MANAGE_SOURCE_DOCUMENT_TYPES"
task_name: "Manage Source Document Types"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-management/manage-source-document-types/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-management/manage-source-document-types/current/"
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
side_effects: ["Browser qualification can create, update or delete a disposable test row."]
required_privileges: ["Browser qualification requires access to the task and privileges for the selected operation."]
---

# Manage Source Document Types Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Source Document Types` under `Revenue Management`.

## Setup Task Skill Contract

- task_code: `ORA_VRM_MANAGE_SOURCE_DOCUMENT_TYPES`
- task_name: `Manage Source Document Types`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Source Document Types` under `Revenue Management`.

## Setup Task Metadata

- Task name: `Manage Source Document Types`
- Task code: `ORA_VRM_MANAGE_SOURCE_DOCUMENT_TYPES`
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
- Setup task name: `Manage Source Document Types`
- Setup task code: `ORA_VRM_MANAGE_SOURCE_DOCUMENT_TYPES`




## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`

## Outputs

For local adapter commands, use fresh output names under the implementation project containing the source export. For standalone exports, outputs default to the source directory. Pass `--workspace-root` to select another authorized existing directory. Include reports in the same workspace.

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `erp.financials.revenue-management` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Source-Backed Task Behavior

- Match the root by exact Name and validate DocumentTypeCode independently for uniqueness.
- For a new customer-defined type, collect its name, unique code and satisfaction measurement model. Ask for the intended active status. Preserve all other existing rows and translations.
- For an existing customer-defined type, the qualified update field is ActiveFlag (Y or N). Treat a request already satisfied by the current export as a no-op.

- Review task-local ora-resource rules before preparing a candidate. Verify ownership in the scoped export and clarify ambiguous ownership. Hold seeded changes, identity changes, child writes and default revenue rule edits. Use the Run Book and core.data-loader for immutable preview and approved import. The reviewed 26.10 migration service identifies the root by Name. Its create and update tests verify ActiveFlag after XML reimport. Validate exact CSV shape and release compatibility against the destination before execution.
## Assisted package preparation

The implementation router selects the project and the environment. Before running the offline adapter, resolve the project root and each input and output path. Use the approved source exports and task contract. Allocate new output names in a private, per-attempt directory under the selected project's artifacts. Resolve the output directory on disk and verify it is inside that project. Reject linked directories, symlinks, existing destinations, duplicate destinations and aliases of any input, including the optional report on failure. The caller selects file paths. Business prompts and CSV values supply business data only.

Use the same selected environment and task code for the baseline, Run Book, Data Loader preview and verification export. For a customer-defined type, live qualification covers changing ActiveFlag and restoring its original value. Live create testing verified a two-record import with unique names and document type codes, one active and one inactive, both using ORA_MEASURE_QUANTITY_SATISFIED. A fresh export preserved all existing rows and showed four new translation rows for the two new types. This test used explicit permission to retain both records. Recheck fixture ownership, key absence and retention or cleanup for each new run. Other measurement models and deletion require separate qualification.

Use a completed FSM source export (ProcessStatus `COMPLETED`). Review the source environment and release in the design preview against the selected target before confirming. Reconciliation checks all three packages against that confirmed environment and release. For an older blueprint without this binding, normalize it from the approved baseline and confirm the new preview before reconciling.

See [column validation and ownership rules](ora-resource/ora_input_validation.md) before constructing a create or update.

## Assisted browser qualification

For explicit setup-page testing, select SDT-UI (26.10) and follow the [browser qualification procedure](ora-resource/browser-qualification.md). Use the observed UI results for page prevalidation. Package implementation uses the FSM contract below.

## Operation contract

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: ORA_VRM_SOURCE_DOCUMENT_TYPE::Name, ORA_VRM_SOURCE_DOCUMENT_TYPE::DocumentTypeCode, ORA_VRM_SOURCE_DOCUMENT_TYPE::ActiveFlag, ORA_VRM_SOURCE_DOCUMENT_TYPE::DefaultSatisMeasureModel -->
<!-- fscr-update-fields: ORA_VRM_SOURCE_DOCUMENT_TYPE::ActiveFlag -->
