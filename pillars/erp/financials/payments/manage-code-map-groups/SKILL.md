---
skill_id: "erp.financials.payments.manage-code-map-groups"
name: "Manage Code Map Groups Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Code Map Groups under the Payments functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Payments"
functional_area_code: "ORA_FIN_PAYMENTS"
task_code: "IBY_MANAGE_CODE_MAP_GROUPS"
task_name: "Manage Code Map Groups"
parent_skill_id: "erp.financials.payments"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/payments/manage-code-map-groups/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/payments/manage-code-map-groups/current/"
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

# Manage Code Map Groups Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Code Map Groups` under `Payments`.

## Setup Task Skill Contract

- task_code: `IBY_MANAGE_CODE_MAP_GROUPS`
- task_name: `Manage Code Map Groups`
- parent_skill_id: `erp.financials.payments`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Payments`
- functional_area_code: `ORA_FIN_PAYMENTS`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Code Map Groups` under `Payments`.

## Setup Task Metadata

- Task name: `Manage Code Map Groups`
- Task code: `IBY_MANAGE_CODE_MAP_GROUPS`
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
- Functional area / Setup Object: `Payments`
- Setup task name: `Manage Code Map Groups`
- Setup task code: `IBY_MANAGE_CODE_MAP_GROUPS`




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

Use the parent functional-area skill `erp.financials.payments` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.


<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: IBY_CODE_MAP_GROUP::CodeMapGroupCode, IBY_CODE_MAP_GROUP::CodeMapGroupName, IBY_CODE_MAP_GROUP::Description, IBY_CODE_MAP_GROUP_TRANSLATION::CodeMapGroupCode, IBY_CODE_MAP_GROUP_TRANSLATION::CodeMapGroupName, IBY_CODE_MAP_GROUP_TRANSLATION::Description, IBY_CODE_MAP_GROUP_TRANSLATION::IBY_CODE_MAP_GROUP.CodeMapGroupCode, IBY_CODE_MAP_GROUP_TRANSLATION::IBY_CODE_MAP_GROUP.CodeMapGroupName, IBY_CODE_MAP_GROUP_TRANSLATION::Language, IBY_CODE_MAP_GROUP_TRANSLATION::SourceLang, ORA_IBY_CODE_MAP_FIELD::CodeMapFieldName, ORA_IBY_CODE_MAP_FIELD::CodeMapGroupCode, ORA_IBY_CODE_MAP_FIELD::DefaultValue, ORA_IBY_CODE_MAP_FIELD::IBY_CODE_MAP_GROUP.CodeMapGroupCode, ORA_IBY_CODE_MAP_FIELD::IBY_CODE_MAP_GROUP.CodeMapGroupName, ORA_IBY_CODE_MAP_FIELD::InputValueSet, ORA_IBY_CODE_MAP_FIELD::OutputValueSet, ORA_IBY_CODE_MAP_FIELD::ReturnInputFlag, ORA_IBY_CODE_MAP_FIELD_VALUE::IBY_CODE_MAP_GROUP.CodeMapGroupCode, ORA_IBY_CODE_MAP_FIELD_VALUE::IBY_CODE_MAP_GROUP.CodeMapGroupName, ORA_IBY_CODE_MAP_FIELD_VALUE::InputValue, ORA_IBY_CODE_MAP_FIELD_VALUE::ORA_IBY_CODE_MAP_FIELD.CodeMapFieldName, ORA_IBY_CODE_MAP_FIELD_VALUE::ORA_IBY_CODE_MAP_FIELD.CodeMapGroupCode, ORA_IBY_CODE_MAP_FIELD_VALUE::OutputValue -->
<!-- fscr-update-fields: IBY_CODE_MAP_GROUP::CodeMapGroupName, IBY_CODE_MAP_GROUP::Description, IBY_CODE_MAP_GROUP_TRANSLATION::CodeMapGroupName, IBY_CODE_MAP_GROUP_TRANSLATION::Description, IBY_CODE_MAP_GROUP_TRANSLATION::SourceLang, ORA_IBY_CODE_MAP_FIELD::DefaultValue, ORA_IBY_CODE_MAP_FIELD::ReturnInputFlag, ORA_IBY_CODE_MAP_FIELD_VALUE::OutputValue -->

## Source-Backed Task Behavior

- Supports create and update through the active Run Book and core.data-loader workflow. No live execution is performed by the offline adapter. Source: SRC-IMPL-003.
- Root identity is CodeMapGroupCode; group name is separately unique. Field and value identities use portable alternate keys. Do not use numeric internal identifiers as business input. Sources: SRC-IMPL-003, SRC-IMPL-059, SRC-IMPL-061.
- Read all six ora-resource files and compile/plan the task graph. Use the supported reference resolvers and exact scope; dynamic domains are not fixed enumerations. Reference evidence does not grant import authority.
- Blank included cells can clear nullable values. Preserve unchanged values from a fresh baseline. Omitted children are not implicit deletions; preserve and reconcile them. Sources: SRC-DEEP-CSV, SRC-DEEP-NULL, SRC-DEEP-MERGE.
- Match every child to its owning ancestor and include coherent ancestor rows. Name/description changes require session-language alignment and an exact root/TL effects preview. Preserve independent translations and reconcile every baseline/derived translation and parent alias. Sources: SRC-DEEP-CSV, SRC-DEEP-TL, SRC-DEEP-TLMAP, SRC-DEEP-LANG.
- Lookup types cannot change on existing fields. Require nonblank group/translation names, translation SourceLang, field ReturnInputFlag and mapping OutputValue. DefaultValue and blank lookup types remain optional; do not import UI-only requirements into the service contract.
- No task CSV delete/end-date contract is established. Failed imports require fresh reconciliation; do not promise whole-package atomic rollback or retry automatically. Reverse updates must reject drift in fields they would restore and account for exact translation effects. Sources: SRC-IMPL-003, SRC-DEEP-MERGE, SRC-DEEP-TL.
- Read [the semantic input contract](references/semantic-input-contract.md) before normalization. Obtain genuine session/language and applicable scoped lookup evidence, review all derived ancestor/translation effects, and validate the exact candidate before Data Loader handoff. Offline receipt checks verify structure and baseline binding; they do not authenticate external evidence.
