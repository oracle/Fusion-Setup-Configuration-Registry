---
skill_id: "erp.financials.general-ledger.manage-journal-sources"
name: "Manage Journal Sources Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Journal Sources under the General Ledger functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "General Ledger"
functional_area_code: "ORA_FIN_GENERAL_LEDGER"
task_code: "GL_MANAGE_JOURNAL_SOURCES"
task_name: "Manage Journal Sources"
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
version: "0.2.1"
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
  - "core.fusion-api.rest-api-client"
uses_core:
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/manage-journal-sources/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/manage-journal-sources/current/"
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
  - "Reads both journal-source lookup domains through ERP BOSS during preflight; core owns OAuth and its private cache."
required_privileges:
  - "Read access to ERP BOSS lookupLists for the two journal-source lookup types in the selected environment."
---

# Manage Journal Sources Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Journal Sources` under `General Ledger`.

## Setup Task Skill Contract

- task_code: `GL_MANAGE_JOURNAL_SOURCES`
- task_name: `Manage Journal Sources`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Journal Sources` under `General Ledger`.

## Setup Task Metadata

- Task name: `Manage Journal Sources`
- Task code: `GL_MANAGE_JOURNAL_SOURCES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Fetch both ERP BOSS lookup domains during preflight through `core.fusion-api.rest-api-client`, as specified in `ora-resource/ora_reference_lookups.md`. Use `core.project-mgmt.artifact-registry-manager`'s existing artifact-path validator before each page/receipt write and again immediately before persistence; persist complete sanitized responses and the validation-attempt receipt only at validated new destinations under the selected project's `validation_result` workspace location. Register successful artifacts; do not overwrite earlier evidence.
3. Validate setup task data with `shared.validation.setup-data-validator` and reference data with `shared.validation.reference-data-validator`. Supply the two captured domains as validation evidence to the invoking Data Loader Task Hook; its local code checks must reject missing, stale, incomplete or conflicting evidence.
4. Import setup task data with `core.data-loader`, after its task-rule, preview and approval lifecycle passes. Keep lookup evidence outside the FSM import ZIP.

## ERP BOSS Preflight Boundary

Before every create/update/check validation attempt, the invoking assisted workflow must execute the two read-only preflight GETs declared in `ora-resource/ora_reference_lookups.md`. Use the selected environment's `boss_scope` and the bundled `boss-rest_client.py`; never send a standard Fusion token to this endpoint or a BOSS token to `genericLookups`. Core owns authentication, bounded read retry, origin restrictions and private token storage. This skill does not create a new transport or authentication implementation.

Read order: `ora_input_validation.md`, `ora_reference_lookups.md`, `ora_dependency_readiness.md`, `ora_defaulting_rules.md`, `ora_design_enforcement.md`, `ora_error_handling.md`, then the compiled `ora_rule_registry.json`, all under `ora-resource/`. The reference resource owns the preflight commands, evidence contract and exact code matching. Its historical discovery section and recorded test domains are provenance only, never fallback allowlists.

Preflight runs before invoking Data Loader validation. The invoker must follow the reference resource's Artifact Destination Gate for every page, receipt and diagnostic: select an initialized project, validate the exact new path, revalidate immediately before exclusive persistence, and stop on rejection or a changed destination. BOSS reads return response JSON to the invoker in memory; do not use the REST client's unchecked `--output` option or redirect authentication stdout into evidence files. `MJS.FREEZE_LOV` and `MJS.DATE_RULE_LOV` remain local `evaluate_result` nodes consuming that attempt's captured evidence. Do not convert them into Task Hook BOSS `reference_lookup` nodes: the current Task Hook's live lookup route uses the standard Fusion client. No core routing change is required or authorized. Missing preflight execution/evidence blocks the handoff before preview/import. The separate existing `MJS.SOURCE_LOV` standard Fusion identity read remains unchanged.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `General Ledger`
- Setup task name: `Manage Journal Sources`
- Setup task code: `GL_MANAGE_JOURNAL_SOURCES`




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
