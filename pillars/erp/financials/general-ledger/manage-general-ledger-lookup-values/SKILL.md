---
skill_id: "erp.financials.general-ledger.manage-general-ledger-lookup-values"
name: "Manage General Ledger Lookup Values Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage General Ledger Lookup Values under the General Ledger functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "General Ledger"
functional_area_code: "ORA_FIN_GENERAL_LEDGER"
task_code: "GL_MANAGE_GENERAL_LEDGER_LOOKUPS"
task_name: "Manage General Ledger Lookup Values"
parent_skill_id: "erp.financials.general-ledger"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/manage-general-ledger-lookup-values/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/manage-general-ledger-lookup-values/current/"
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

# Manage General Ledger Lookup Values Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage General Ledger Lookup Values` under `General Ledger`.

## Setup Task Skill Contract

- task_code: `GL_MANAGE_GENERAL_LEDGER_LOOKUPS`
- task_name: `Manage General Ledger Lookup Values`
- parent_skill_id: `erp.financials.general-ledger`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `General Ledger`
- functional_area_code: `ORA_FIN_GENERAL_LEDGER`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage General Ledger Lookup Values` under `General Ledger`.

## Setup Task Metadata

- Task name: `Manage General Ledger Lookup Values`
- Task code: `GL_MANAGE_GENERAL_LEDGER_LOOKUPS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

<!-- fscr-supported-operations: update -->
<!-- fscr-evidence-unresolved-operations: create -->
<!-- fscr-update-fields: FUN_APP_GENERIC_LOOKUP::Description -->

The catalog and service evidence support staging an existing-row update contract. The adapter retains the unresolved field dispositions and the translation ownership limits. Complete the applicable field, package, and restore validation before generating the candidate. Choose new output paths under the active project's artifacts directory for adapter-generated files.

Use the exact package metadata `ObjectShortName`, `GL_MANAGE_GENERAL_LEDGER_LOOKUPS`, as the archive identity. Preserve the two parent entities and their translation children, all ordered headers, and complete parent links. Data Loader keeps `businessObject` empty for FSM.

Use the task resources for the field, dependency, resolver, default, and enforcement contract. Read [input validation](ora-resource/ora_input_validation.md), [dependency readiness](ora-resource/ora_dependency_readiness.md), [reference lookups](ora-resource/ora_reference_lookups.md), [defaulting rules](ora-resource/ora_defaulting_rules.md), [design enforcement](ora-resource/ora_design_enforcement.md), and [error handling](ora-resource/ora_error_handling.md).

Route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. When operation evidence and governance gates are satisfied, use Run Book and `core.data-loader` for immutable preview and explicit approval of the FSM archive. The approved loader route uploads via `POST /documents/files/data` and submits the FSM archive via `POST /hcmRestApi/resources/latest/dataLoaderDataSets/action/initiateDataLoad`. Verify results through a fresh task export and reconcile the affected keys.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `General Ledger`
- Setup task name: `Manage General Ledger Lookup Values`
- Setup task code: `GL_MANAGE_GENERAL_LEDGER_LOOKUPS`




## Source-Backed Task Behavior

- Lookup code identity combines lookup type, lookup code, view application and reference set. Keep the portable SetCode in the package. The FSM import service resolves the target SetId. A missing match produces a row warning and skips the affected code row.
- A lookup code's EnabledFlag accepts Y or N. When both active dates are supplied, the start date must be on or before the end date.
- Preserve the complete parent identity and language for translations. Verify translation ownership separately for each requested business operation.
- Keep create, end-date and physical deletion unresolved. Apply the unresolved field and rollback guards to the staged existing-row update contract.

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

Use the parent functional-area skill `erp.financials.general-ledger` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
