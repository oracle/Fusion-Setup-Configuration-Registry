---
skill_id: "erp.financials.cash-management.manage-cash-positioning-and-forecasting-transaction-grouping"
name: "Manage Cash Positioning and Forecasting Transaction Grouping Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Cash Positioning and Forecasting Transaction Grouping under the Cash Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Cash Management"
functional_area_code: "ORA_CE_CASH_MGMT_BANK"
task_code: "ORA_CE_MANAGE_CASH_POSITIONING_AND_FORECASTING_TRANSACTION_GROUPING"
task_name: "Manage Cash Positioning and Forecasting Transaction Grouping"
parent_skill_id: "erp.financials.cash-management"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/manage-cash-positioning-and-forecasting-transaction-grouping/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/cash-management/manage-cash-positioning-and-forecasting-transaction-grouping/current/"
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
  - "Creates local normalized designs, previews, candidate packages and validation/reconciliation reports at explicitly selected project artifact paths; no Fusion mutation client"
required_privileges:
  - "Effective ORA_CE_MANAGE_CASH_POSITIONING_AND_FORECASTING_TRANSACTION_GROUPING_PRIV for the documented Create/Edit UI; verify FSM export/import privileges independently through the routed shared/core workflow"
---

# Manage Cash Positioning and Forecasting Transaction Grouping Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Cash Positioning and Forecasting Transaction Grouping` under `Cash Management`.

## Setup Task Skill Contract

- task_code: `ORA_CE_MANAGE_CASH_POSITIONING_AND_FORECASTING_TRANSACTION_GROUPING`
- task_name: `Manage Cash Positioning and Forecasting Transaction Grouping`
- parent_skill_id: `erp.financials.cash-management`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Cash Management`
- functional_area_code: `ORA_CE_CASH_MGMT_BANK`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Cash Positioning and Forecasting Transaction Grouping` under `Cash Management`.

## Setup Task Metadata

- Task name: `Manage Cash Positioning and Forecasting Transaction Grouping`
- Task code: `ORA_CE_MANAGE_CASH_POSITIONING_AND_FORECASTING_TRANSACTION_GROUPING`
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
- Functional area / Setup Object: `Cash Management`
- Setup task name: `Manage Cash Positioning and Forecasting Transaction Grouping`
- Setup task code: `ORA_CE_MANAGE_CASH_POSITIONING_AND_FORECASTING_TRANSACTION_GROUPING`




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

Use the parent functional-area skill `erp.financials.cash-management` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Source-Backed Task Behavior

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: ORA_CE_CP_TRANSACTION_GROUPING::InterfaceColumn, ORA_CE_CP_TRANSACTION_GROUPING::Name, ORA_CE_CP_TRANSACTION_GROUPING::Description, ORA_CE_CP_DIMENSION_SOURCE::ORA_CE_CP_TRANSACTION_GROUPING.InterfaceColumn, ORA_CE_CP_DIMENSION_SOURCE::Source, ORA_CE_CP_DIMENSION_SOURCE::SourceSystemType, ORA_CE_CP_DIMENSION_SOURCE::SourceTable, ORA_CE_CP_DIMENSION_SOURCE::SourceColumn, ORA_CE_CP_DIMENSION_SOURCE::SourceDefaultValue -->
<!-- fscr-update-fields: ORA_CE_CP_TRANSACTION_GROUPING::Name, ORA_CE_CP_TRANSACTION_GROUPING::Description, ORA_CE_CP_DIMENSION_SOURCE::SourceDefaultValue -->

- This task manages global cash-positioning/forecasting grouping roots and their source mappings. No business-unit, ledger or reference-set input exists in the reviewed CSV entities. The parent InterfaceColumn is the portable import key; Name is the required unique display name.
- Create and update are supported operations within the field contracts below. Root creates accept Name and optional Description, derive the technical InterfaceColumn from a fresh complete baseline, and preserve all existing slots. Reject arbitrary slot changes, noncontiguous allocation baselines and collisions. Recheck freshness before the governed import.
- Update a grouping only by its preserved InterfaceColumn; only Name and Description are business changes. Match a source row by exact parent InterfaceColumn plus Source, SourceSystemType, SourceTable and SourceColumn; only SourceDefaultValue is mutable. Changing the mapping tuple is a different create, with no implicit deletion.
- Create source mappings only for an exact existing or explicitly requested same-candidate parent. Derive the serialized child parent-reference column from that parent. Do not collect service surrogate IDs. Keep all audit/history fields outside business input. Preserve full audit values in source evidence, omit the ten explicitly reviewed audit columns from import CSVs under the descriptor policy, and let Fusion manage audit history. Blank import audit cells are not an omission.
- For source create, propose NOVALUE only when SourceDefaultValue is omitted, disclose that UI-derived proposal, and serialize it explicitly. FSM import does not execute the UI initializer. Preserve omitted updates; SourceDefaultValue cannot be explicitly cleared because the import entity requires a value.
- Normalize reviewed enabled application/source/table codes and their case-insensitive labels through the descriptor. Enforce source-dependent table choices, including payroll; never offer disabled ORA_EBS or ORA_CE_BANK_BRANCHES_V. SourceColumn needs selected-table-specific environment evidence. These UI/seed mechanisms do not prove import-time lookup enforcement.
- Keep Other application Source/null/NOVALUE representation and nullable child-key behavior unresolved. UI save clears Source and its getter displays NOVALUE, whereas the import EO requires Source. Do not invent a translation.
- Show source precision differences without transferring UI limits to import: parent import80/360/100 versus UI32/128/32; default import80 versus UI360. Exact byte/character units are unresolved. Reject clear precision violations; retain a blocker for multibyte package values that cross the precision while database length units remain unproven. Do not assign an invented byte/character maxLength or silently truncate.
- Extraction locks grouping setup. Confirm applicable environment readiness through the active workflow. Cash Position Data Deletion is a separate destructive task and is never automatic unlocking or grouping cleanup.
- Use atomic local preflight for all rows and preserve all unspecified rows/fields. The import hook allows partial failure; local preflight cannot guarantee server atomicity. A failed or uncertain import requires diagnostics, fresh export and reconciliation before any new decision.
- No end-date business field exists. Physical CSV delete is not qualified; UI deletion removes children and renumbers later slots. Do not substitute it. No maximum grouping or bulk volume is established.
- Use the six ora-resource files and compiled registry for validation; route collection/orchestration through Run Book and package preview/approval/import through the active core.data-loader contract. This task runtime performs offline normalization, build, validation and reconciliation only.

## Resource Read Order

1. [ ora_defaulting_rules.md ](ora-resource/ora_defaulting_rules.md)
2. [ ora_input_validation.md ](ora-resource/ora_input_validation.md)
3. [ ora_reference_lookups.md ](ora-resource/ora_reference_lookups.md)
4. [ ora_dependency_readiness.md ](ora-resource/ora_dependency_readiness.md)
5. [ ora_design_enforcement.md ](ora-resource/ora_design_enforcement.md)
6. [ ora_error_handling.md ](ora-resource/ora_error_handling.md)

## Governed Execution and Diagnostics

Run Book selects the project, task and environment and collects material inputs. Validate the full design, baseline and exact-package shape before handing a candidate to core.data-loader. Follow its immutable preview and separate approval gate immediately before mutation. Changed inputs invalidate approvals. No direct write client, automatic retries or implicit cleanup is provided. On timeout preserve the original process identity and use only the active status workflow; on failure disclose row errors and possible partial successes, then stop. Register permitted blueprint, validation and diagnostic artifacts in the project workspace and track token usage using the generated manifest policy.

## Evidence and Qualification

Current source review: Oracle Financials 26D Help/EDM and task-specific ADF import/UI code. Static support is not proof of successful import or restoration. Candidate-specific environment reference and cube-readiness checks remain required.

## Evidence

- SRC-CS-IMPORT: CubeExtensibilitySetupServiceAMImpl.java; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
- SRC-CS-PEO: CeCpCubeDimensionsEO.xml; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
- SRC-CS-CEO: CeCpDimensionSourcesEO.xml; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
- SRC-CS-UIAM: CubeDimensionAMImpl.java; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
- SRC-CS-LOOKUPS: CeLookupTypeSD.xml; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
- SRC-DOC-HELP: https://docs.oracle.com/en/cloud/saas/financials/26d/faipp/how-you-set-up-cash-positioning-and-forecasting.html
- SRC-DOC-OVERVIEW: https://docs.oracle.com/en/cloud/saas/financials/26d/fappp/overview-of-cash-positioning-and-forecasting.html
- SRC-DOC-EDM-P: https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpcubedimensions-11434.html
- SRC-DOC-EDM-C: https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/cecpdimensionsources-11437.html

## Access Boundary

Oracle Help requires ORA_CE_MANAGE_CASH_POSITIONING_AND_FORECASTING_TRANSACTION_GROUPING_PRIV for Create/Edit UI access. UI access is not proof of FSM export/import privilege. Verify the effective environment privileges required by shared.setup-export.task-level-export and core.data-loader before their respective external operations.
