---
skill_id: "erp.financials.expenses.manage-corporate-card-expense-types-mapping"
name: "Manage Corporate Card Expense Types Mapping Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Corporate Card Expense Types Mapping under the Expenses functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Expenses"
functional_area_code: "FIN_EXPENSES_DEPLOYED"
task_code: "EXM_MANAGE_CORPORATE_CARD_EXPENSE_TYPES_MAPPING"
task_name: "Manage Corporate Card Expense Types Mapping"
parent_skill_id: "erp.financials.expenses"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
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
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.runbook"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-corporate-card-expense-types-mapping/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-corporate-card-expense-types-mapping/current/"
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
  - "Writes local input, candidate, validation and reconciliation artifacts under the active project workspace."
required_privileges: []
---

# Manage Corporate Card Expense Types Mapping Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Corporate Card Expense Types Mapping` under `Expenses`.

## Setup Task Skill Contract

- task_code: `EXM_MANAGE_CORPORATE_CARD_EXPENSE_TYPES_MAPPING`
- task_name: `Manage Corporate Card Expense Types Mapping`
- parent_skill_id: `erp.financials.expenses`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Expenses`
- functional_area_code: `FIN_EXPENSES_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Execution and Qualification Boundary

This skill provides offline workbook intake, contextual validation, candidate construction, exact-candidate validation and reconciliation. The active implementation Run Book owns orchestration; `core.data-loader` owns immutable preview, approval and submission. Follow all six resources and [the preparation contract](references/preparation-contract.md). No local helper makes a network call or grants import approval.

Local static/offline validation is separate from live qualification. Qualify each target environment with a successful mapping import and fresh persisted-state reconciliation before reporting setup completion. Do not report setup completion from generation, rule-plan readiness, upload acceptance or a separate template import. The repository maintenance branch and the environment's Fusion release are separate provenance; verify the actual package schema and release at every handoff.

## Source-Backed Task Behavior

- Change only corporate card expense-type mapping rows. Preserve the template, expense types, policies, project mappings and itemization definitions; their creation or enablement belongs to their owning setup tasks. (SRC-CS-SETUP-BUSINESS-OBJECT-SEED, SRC-CODESEARCH-CANDIDATE-3)
- Identify a mapping by business unit, expense template and corporate card expense-type code. Create requires an absent mapping; update requires exactly one existing mapping. Keys cannot be changed by an update. (SRC-CS-TEMPLATE-EO, SRC-CS-BU-EO, SRC-CS-MAP-EO)
- `Name` identifies the mapped expense type within the selected template. Resolve exactly one contextual match; do not use a global name or first match. (SRC-CODESEARCH-CANDIDATE-1, SRC-CS-TYPE-EO, SRC-CS-MAP-EOIMPL)
- `CardExpenseTypeCode` is an enabled code in `EXM_CARD_EXPENSE_TYPE`; do not infer it from a card issuer name. (SRC-CS-MAP-EO, SRC-CS-LOOKUP-VO)
- `AutomaticItemizationFlag` accepts Y or N. When enabled, the effective mapping needs a default itemization expense type. No business default is inferred for an omitted create flag. (SRC-CS-MAP-EO, SRC-DOC-26D-EXPENSE-TYPES)
- `Name1` identifies the default itemization type; the importer resolves it when automatic itemization is Y. A differing nonblank default must be an allowed itemization child. Changing that default with effective flag N remains blocked pending evidence; preserving an existing value is distinct. (SRC-CODESEARCH-CANDIDATE-3, SRC-CS-ITEMIZE-ASSOCIATION)
- Blank workbook cells preserve omitted update values; this workbook does not express clearing. The candidate contains requested mapping rows and exactly one unchanged existing template ancestor per BU/template. Preserve all ancestor business values and blank audit fields; never create or modify dependency setup. Post-import reconciliation must prove preservation of baseline business values. (SRC-CODESEARCH-CANDIDATE-3; explicit local input and preservation contract)
- No physical deletion or rollback of a created mapping is offered without an established deletion contract. Update rollback requires fresh state, validation and its own approval; importer commits are not atomic. (SRC-CODESEARCH-CANDIDATE-3)

## Resource Read Order

1. ora-resource/ora_input_validation.md
2. ora-resource/ora_dependency_readiness.md
3. ora-resource/ora_reference_lookups.md
4. ora-resource/ora_defaulting_rules.md
5. ora-resource/ora_design_enforcement.md
6. ora-resource/ora_error_handling.md

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Corporate Card Expense Types Mapping` under `Expenses`.

## Setup Task Metadata

- Task name: `Manage Corporate Card Expense Types Mapping`
- Task code: `EXM_MANAGE_CORPORATE_CARD_EXPENSE_TYPES_MAPPING`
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
4. Prepare and validate the workbook-derived candidate with `scripts/prepare_mapping.py` as described in `references/preparation-contract.md`.
5. Return exact artifact and task-rule results to `core.data-loader` for its approval and import workflow.
6. On an explicitly requested status/verification run, use core services for status and a fresh same-task export; run the adapter reconciliation command and report preservation separately.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Expenses`
- Setup task name: `Manage Corporate Card Expense Types Mapping`
- Setup task code: `EXM_MANAGE_CORPORATE_CARD_EXPENSE_TYPES_MAPPING`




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

Use the parent functional-area skill `erp.financials.expenses` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: EXM_CARD_EXP_TYPE_MAP::EXM_EXPENSE_TEMPLATE.BuName, EXM_CARD_EXP_TYPE_MAP::EXM_EXPENSE_TEMPLATE.Name, EXM_CARD_EXP_TYPE_MAP::CardExpenseTypeCode, EXM_CARD_EXP_TYPE_MAP::Name, EXM_CARD_EXP_TYPE_MAP::AutomaticItemizationFlag, EXM_CARD_EXP_TYPE_MAP::Name1 -->
<!-- fscr-update-fields: EXM_CARD_EXP_TYPE_MAP::Name, EXM_CARD_EXP_TYPE_MAP::AutomaticItemizationFlag, EXM_CARD_EXP_TYPE_MAP::Name1 -->
