---
skill_id: "erp.financials.intercompany.manage-intercompany-organizations"
name: "Manage Intercompany Organizations Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Intercompany Organizations under the Intercompany functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Intercompany"
functional_area_code: "FIN_INTERCOMPANY_DEPLOYED"
task_code: "FUN_MANAGE_INTERCOMPANY_ORGANIZATIONS"
task_name: "Manage Intercompany Organizations"
parent_skill_id: "erp.financials.intercompany"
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
  - "core.data-loader.task-hook"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/intercompany/manage-intercompany-organizations/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/intercompany/manage-intercompany-organizations/current/"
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
side_effects:
  - "Delegates authorized reference reads and native FSM package operations to governed shared/Core workflows."
  - "Persists sanitized validation and Core-approved evidence under the selected project."
required_privileges:
  - "Export Import Functional Setups User and task-specific setup privileges for delegated live operations."
---

# Manage Intercompany Organizations Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Intercompany Organizations` under `Intercompany`.

## Setup Task Skill Contract

- task_code: `FUN_MANAGE_INTERCOMPANY_ORGANIZATIONS`
- task_name: `Manage Intercompany Organizations`
- parent_skill_id: `erp.financials.intercompany`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Intercompany`
- functional_area_code: `FIN_INTERCOMPANY_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Branch Execution Contract

Use [the Intercompany Data Loader handoff](../references/data-loader-handoff.md)
for preflight, rule evaluation, preview, approval-envelope persistence and
immutable-artifact submission on this branch. Task resources own domain rules;
Core owns execution and approval. These tasks use native FSM packages and GET
reference reads, with no ApplCore write operation.

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Intercompany Organizations` under `Intercompany`.

## Setup Task Metadata

- Task name: `Manage Intercompany Organizations`
- Task code: `FUN_MANAGE_INTERCOMPANY_ORGANIZATIONS`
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
- Functional area / Setup Object: `Intercompany`
- Setup task name: `Manage Intercompany Organizations`
- Setup task code: `FUN_MANAGE_INTERCOMPANY_ORGANIZATIONS`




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

Use the parent functional-area skill `erp.financials.intercompany` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Task Validation and Data Loader Handoff

Keep intercompany validation policy and pending-import disclosures in this task's
`ora-resource/` guidance. Read
[`ora_error_handling.md`](ora-resource/ora_error_handling.md) and
[`ora_design_enforcement.md`](ora-resource/ora_design_enforcement.md) before
handing the prepared data to `core.data-loader`.
Complete the retained preflight checks and disclose applicable pending native
checks in the task response before the Core approval preview. Record the same
notices in the task's rule results using the existing Task Hook contract.

Use the standard Core preview and approval protocol unchanged. A passed preflight
does not establish that Fusion's native checks passed or that import completed.
Do not copy or override shared preflight, approval, import, or workbook-generation
code in this folder. Shared generator failures follow this task's error-handling
guidance and require a separate Core fix.
