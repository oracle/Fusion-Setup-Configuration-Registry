---
skill_id: "erp.financials.intercompany.manage-intercompany-system-options"
name: "Manage Intercompany System Options Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Intercompany System Options under the Intercompany functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Intercompany"
functional_area_code: "FIN_INTERCOMPANY_DEPLOYED"
task_code: "FUN_MANAGE_INTERCOMPANY_SYSTEM_OPTIONS"
task_name: "Manage Intercompany System Options"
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
version: "0.1.1"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/intercompany/manage-intercompany-system-options/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/intercompany/manage-intercompany-system-options/current/"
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

# Manage Intercompany System Options Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Intercompany System Options` under `Intercompany`.

## Setup Task Skill Contract

- task_code: `FUN_MANAGE_INTERCOMPANY_SYSTEM_OPTIONS`
- task_name: `Manage Intercompany System Options`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Intercompany System Options` under `Intercompany`.

## Setup Task Metadata

- Task name: `Manage Intercompany System Options`
- Task code: `FUN_MANAGE_INTERCOMPANY_SYSTEM_OPTIONS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

First classify attached files using [attached-file intake](references/file-intake-and-test-guide.md).
The supported native FSM import source is a complete CSV file package ZIP.
A standalone task CSV needs its native package context; it is not a registered
Data Loader REST business object. PDF and narrative TXT files express requested
changes and require preparation before they can enter the import workflow.
An import prompt authorizes validation; submission still requires the existing
Task Hook preview and subsequent approval.

When the user supplies one or a few values to change instead of a complete supported input file, follow the [partial-update preparation flow](references/execution-guide.md#partial-updates-from-requested-values): export current task data with `--data`, preserve the original, prepare a separate copy containing only the requested changes, and pass that copy to the existing validation and Data Loader preview/approval workflow. A template-only export does not supply current values. When a complete file is supplied, use the normal source-validation workflow without imposing this additional export.

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Intercompany`
- Setup task name: `Manage Intercompany System Options`
- Setup task code: `FUN_MANAGE_INTERCOMPANY_SYSTEM_OPTIONS`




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

## Oracle Resource Guidance

Load the task-scoped resources before preparing setup data:

1. [Input validation](ora-resource/ora_input_validation.md).
2. [Reference lookup contracts](ora-resource/ora_reference_lookups.md).
3. [Default derivation](ora-resource/ora_defaulting_rules.md).
4. [Dependency readiness](ora-resource/ora_dependency_readiness.md).
5. [Design enforcement](ora-resource/ora_design_enforcement.md).
6. [Error handling and handoff gates](ora-resource/ora_error_handling.md).

Before consuming the [compiled registry](ora-resource/ora_rule_registry.json), load the [task execution guide](references/execution-guide.md) and resolve the current task through the existing Data Loader Task Hook runtime workflow. Require its ready rule plan before evaluating the registry and source rules. Unresolved `TBD` contracts block execution. The registry validates task readiness and hands off to the existing Data Loader workflow; it does not implement or authorize an import. The FSM business object `FUN_INTERCO_SYSTEM_OPTION` is not a Data Loader REST `businessObject` registration.
