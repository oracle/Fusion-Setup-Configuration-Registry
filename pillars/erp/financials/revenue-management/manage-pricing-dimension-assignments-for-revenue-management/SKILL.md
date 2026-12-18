---
skill_id: "erp.financials.revenue-management.manage-pricing-dimension-assignments-for-revenue-management"
name: "Manage Pricing Dimension Assignments for Revenue Management Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Pricing Dimension Assignments for Revenue Management under the Revenue Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Revenue Management"
functional_area_code: "ORA_VRM_REVENUE_MANAGEMENT"
task_code: "ORA_VRM_MANAGE_REVENUE_PRICING_DIMENSION_ASSIGNMENTS"
task_name: "Manage Pricing Dimension Assignments for Revenue Management"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-management/manage-pricing-dimension-assignments-for-revenue-management/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-management/manage-pricing-dimension-assignments-for-revenue-management/current/"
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

# Manage Pricing Dimension Assignments for Revenue Management Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Pricing Dimension Assignments for Revenue Management` under `Revenue Management`.

## Setup Task Skill Contract

- task_code: `ORA_VRM_MANAGE_REVENUE_PRICING_DIMENSION_ASSIGNMENTS`
- task_name: `Manage Pricing Dimension Assignments for Revenue Management`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Pricing Dimension Assignments for Revenue Management` under `Revenue Management`.

## Setup Task Metadata

- Task name: `Manage Pricing Dimension Assignments for Revenue Management`
- Task code: `ORA_VRM_MANAGE_REVENUE_PRICING_DIMENSION_ASSIGNMENTS`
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
- Setup task name: `Manage Pricing Dimension Assignments for Revenue Management`
- Setup task code: `ORA_VRM_MANAGE_REVENUE_PRICING_DIMENSION_ASSIGNMENTS`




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

## Source-Backed Task Behavior

- Identify the assignment header by Name in a fresh, scoped export. Detail rows and translations refer to the parent name. Preserve siblings when examining a change to one detail.
- Resolve the structure from ApplicationId, KeyFlexfieldCode and StructureInstanceCode. Resolve DocTypeName in the target environment. Each of the thirty source-attribute positions is an AttrName and ObjectLevel pair.
- Keep language-specific values and flexfield contexts intact. A blank value or an omitted child has no qualified removal meaning.
- The 26.10 import service resolves alternate keys before reading the assignment hierarchy. The available export schema was observed on 27A. A field edit needs target-release evidence before candidate preparation. Only a nonblank header Description update has static field evidence. The header entity precision is 240. An enabled header must have a detail row. Validate the exact target-release package and translation preservation before live use.
- Route changes to structure definitions, bands and standalone selling price profiles to their owning tasks.

For create, supply an inactive header, its structure reference, and explicit translation rows with parent Name, Language, Name, Description and SourceLang. Check the candidate against the current export before import review.

## Setup-page access and workbook scope

For a manual visit to the pricing setup page, the 27B workbook records the Receivables task-flow view permission `VRM_MANAGE_REVENUE_SET_UP_ADMINISTRATION_PRIV` for `PriceManagementFlow` (Source Task Permissions v18, row 2). Confirm the grant in the target release when using the UI. FSM export and import use the privileges of their respective core services.

Use `ora-resource/ora_workbook_fields.md` for field-level declarations, LOV selectors and proposed query operations across the five workbook model occurrences.

For a lookup, use a fresh, scoped assignment export and match the portable business key. The workbook's Search and Sort and Current Query Contracts sheets describe ADF model flags and proposed public operators. A proposal or model flag alone does not qualify an interactive filter or sort operation in this skill.

Use detail rows as preserved package dependencies. Fusion resolves a document type to its ID, identifies the configured slots for the selected structure and compares resolved source-column IDs across those slots. The adapter checks complete name/level pairs and repeated identical pairs in preserved details. A detail mapping edit requires its own release-qualified write and reference-resolution contract. The header and detail agent-team history attributes are described in `ora-resource/ora_input_validation.md`.

## Operation declarations

<!-- fscr-supported-operations: create, update -->
<!-- fscr-update-fields: ORA_VRM_REVENUE_PRICING_DIMENSION_ASSIGNMENTS::Description -->

Run the adapter against the selected implementation project. It infers the project from the baseline or source export under `project/{project_id}/`. For a standalone workspace, pass `--project-root`. Give each output a new path within that project. Candidate and report publication requires hard-link support on the project filesystem.
