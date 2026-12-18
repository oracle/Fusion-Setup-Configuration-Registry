---
skill_id: "erp.financials.budgetary-control-and-encumbrance-accounting.manage-general-ledger-encumbrance-carry-forward-rules"
name: "Manage General Ledger Encumbrance Carry Forward Rules Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage General Ledger Encumbrance Carry Forward Rules under the Budgetary Control and Encumbrance Accounting functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Budgetary Control and Encumbrance Accounting"
functional_area_code: "ORA_XCC_PUBLICSECTOR"
task_code: "ORA_GL_ENCUMBRANCE_CARRY_FORWARD_RULES"
task_name: "Manage General Ledger Encumbrance Carry Forward Rules"
parent_skill_id: "erp.financials.budgetary-control-and-encumbrance-accounting"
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
  - "fusion_environment_context"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/budgetary-control-and-encumbrance-accounting/manage-general-ledger-encumbrance-carry-forward-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/budgetary-control-and-encumbrance-accounting/manage-general-ledger-encumbrance-carry-forward-rules/current/"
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
  - "May perform routed read-only Fusion GET lookups against the selected project environment."
required_privileges:
  - "Read access to the applicable Fusion reference resources in the selected project environment when lookups are required."
---

# Manage General Ledger Encumbrance Carry Forward Rules Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage General Ledger Encumbrance Carry Forward Rules` under `Budgetary Control and Encumbrance Accounting`.

## Setup Task Skill Contract

- task_code: `ORA_GL_ENCUMBRANCE_CARRY_FORWARD_RULES`
- task_name: `Manage General Ledger Encumbrance Carry Forward Rules`
- parent_skill_id: `erp.financials.budgetary-control-and-encumbrance-accounting`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Budgetary Control and Encumbrance Accounting`
- functional_area_code: `ORA_XCC_PUBLICSECTOR`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage General Ledger Encumbrance Carry Forward Rules` under `Budgetary Control and Encumbrance Accounting`.

## Setup Task Metadata

- Task name: `Manage General Ledger Encumbrance Carry Forward Rules`
- Task code: `ORA_GL_ENCUMBRANCE_CARRY_FORWARD_RULES`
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

Use `core.fusion-api.rest-api-client` for the standard Fusion GET lookups in [Reference Lookups](ora-resource/ora_reference_lookups.md). Take the environment context from the invoking project workflow and verify the selected properties profile against it before any request. Use the same context for the native baseline, lookup results, and Data Loader handoff. If the context is missing or differs at any stage, stop the affected candidate before preview.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Budgetary Control and Encumbrance Accounting`
- Setup task name: `Manage General Ledger Encumbrance Carry Forward Rules`
- Setup task code: `ORA_GL_ENCUMBRANCE_CARRY_FORWARD_RULES`

## Verified FSM Import Behavior

The verified live tests used unscoped native FSM packages. Use a fresh complete task export as the baseline and the compatible native template for the import package.

- **Create.** Confirm that the exact Name is absent across the baseline and resolve the selected chart. The tested package supplied a description and one filter with full `EQUALTO` XML, exact textual operand, and matching segment columns and aggregates. The re-export showed one new rule and one linked filter with the approved business values.
- **Create with Between and Is Last Descendant Of.** The verified package had one rule and two separate linked filter rows, each with one condition and its own native child match key. Re-export matched the exact Between bounds, the hierarchy node and assigned tree, both filter XML values, and all segment projections. Verify active, ordered bounds in the assigned value set and an exact node in the active assigned tree context before preview.
- **Name and Description limits on create.** Three separate creates with one linked Equals filter verified an exact 30-character ASCII Name, an exact 240-character ASCII Description, and a blank Description. The blank CSV field stayed blank after re-export.
- **Description-only update.** Resolve exactly one existing rule by Name and confirm its chart. Copy the saved parent and its linked filter into the native package. Change only the supplied nonblank `Description`. Preserve the filter's parent link, XML, segment columns, and all three aggregate keys. The re-export showed the exact new description, one unchanged linked filter, and unchanged business values for the other rows covered by the baseline.

The positive create and description-only update tests completed with two business objects loaded per ZIP, zero failures, and zero warnings. The packages left audit fields blank and relied on FSM for IDs and derivation. Reconcile saved business values by re-export and keep DFF opaque.

### Controlled exception tests

- **Invalid child link.** Data Loader reported success, but the native log recorded two business objects with warnings. Re-export found the new parent and no linked or orphan filter row.
- **Unknown Equals operand.** The operand failed the assigned value-set lookup. The waived load saved the parent and filter without native warnings. Re-export retained the unknown operand in XML and segment projections. The display summary was the only compared filter field that changed.
- **Inconsistent low aggregate.** The waived load saved the parent and filter without warnings. Re-export showed that the low projection had regained the missing final LF and agreed with the positional values.
- **Explicit Description clear.** A blank Description cell cleared the saved description. The original filter and other compared rule fields were preserved.
- **Child omission.** A header-only child CSV retained the existing filter for the unchanged synthetic parent.

Each exception test used an explicit case-specific waiver and separate exact-archive submission approval. Keep parent-link and active-operand checks, exact segment projections, and complete-baseline update checks in force. Use loader status, native process logs, and the re-export together to establish what persisted. Preserve saved Description and child rows when preparing ordinary updates.

## Scope and Pending Behavior

The task catalog flags scope availability. The native task export showed Scope Enabled set to No for both the rule and account rule in the tested configuration, with Add Scope disabled. The verified native template is unscoped. A scoped import requires independent evidence of a supported scope and its native package metadata.

Live tests remain pending for duplicate identity and ambiguous context, multibyte and over-limit inputs, Description omission as distinct from an explicit blank cell, rename, chart changes, explicit filter removal or replacement, rejected range or hierarchy inputs, other operators, multiple conditions in a single filter, blank-XML fallback, and other native rejection, warning or partial-persistence paths.

## Inputs

- `implementation_objective`
- `project_context`
- `fusion_environment_context` for the selected project, including its environment label, approved standard REST HTTPS origin, and explicit properties profile for live lookups
- `setup_task_scope`
- `setup_data_artifacts`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `erp.financials.budgetary-control-and-encumbrance-accounting` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
