---
skill_id: "erp.financials.transaction-tax.manage-tax-determining-factor-sets"
name: "Manage Tax Determining Factor Sets Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Tax Determining Factor Sets under the Transaction Tax functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Transaction Tax"
functional_area_code: "FIN_APPLICABILITY_ZX"
task_code: "ZX_MANAGE_TAX_DETERMINING_FACTOR_SETS"
task_name: "Manage Tax Determining Factor Sets"
parent_skill_id: "erp.financials.transaction-tax"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.1.2"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/transaction-tax/manage-tax-determining-factor-sets/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/transaction-tax/manage-tax-determining-factor-sets/current/"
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

# Manage Tax Determining Factor Sets Setup Task Guidance

Before lookup, candidate preparation or import, apply the parent's
[security and execution boundary](../SKILL.md#security-and-execution-boundary).
Pass the selected environment properties explicitly, keep candidate files in one
selected project, and follow Data Loader's own preview and approval contract.


## Ownerless factor-set roots and owner-bearing children

Factor Set roots in the current template have no legal-entity owner carrier; do
not add one. The package also contains rule/result members with owner columns.
Populate such children only when explicitly requested and separately mapped by
their owning workflow, using the shared [FIRST_PARTY encoding](../ora-resource/ora_tax_identity_and_duplicate_validation.md#fsm-legal-entity-owner-encoding)
for a logical LE and all applicable parent-key copies. Their presence in this
template does not enable the agreed manual Tax Rules or Condition Sets tasks.


## Source values and defaults

Follow the functional-area rule in [`../SKILL.md#explicit-csv-values-and-validation-prompts`](../SKILL.md#explicit-csv-values-and-validation-prompts): documented or user-confirmed defaults fill blank or omitted cells only. Preserve a populated, supported source value even when it differs from a default; that difference alone is not an error, blocker, or reason to skip setup. If a specific validation or Fusion row error rejects a supplied value, identify the task, row, exact field, supplied value, evidence, and proposed replacement, then ask whether to override that field and continue. Do not silently change values or make skipping the object the default option. Preserve the system-controlled `RecordTypeCode=USER_DEFINED` exception and resolve target-owned identifiers only through the declared target lookup.

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Tax Determining Factor Sets` under `Transaction Tax`.

## Setup Task Skill Contract

- task_code: `ZX_MANAGE_TAX_DETERMINING_FACTOR_SETS`
- task_name: `Manage Tax Determining Factor Sets`
- parent_skill_id: `erp.financials.transaction-tax`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Transaction Tax`
- functional_area_code: `FIN_APPLICABILITY_ZX`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Tax Determining Factor Sets` under `Transaction Tax`.

Task-specific validation is governed by [`ora-resource/ora_rule_registry.json`](ora-resource/ora_rule_registry.json). Every supplied determining-factor name or code must be checked against the current target class-filtered LOV, including values copied from EBS. Require an exact match or a customer-confirmed suggestion from the complete LOV; never normalize a mismatch into a code automatically. Record EBS source file/row as provenance, not as a substitute for target validation. The class-filtered BOSS route and name/code fields are verified. Confirm access and complete pagination for each target environment before resolving a candidate.

## Setup Task Metadata

- Task name: `Manage Tax Determining Factor Sets`
- Task code: `ZX_MANAGE_TAX_DETERMINING_FACTOR_SETS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## Comments

- **BOSS Business Object/view:** Uses `taxRuleDeterminingFactorsView`, filtered by the resolved determining-factor class, to resolve factor names and `taxParameter.code` values. Confirm access and complete pagination before relying on a no-match result.
- **Fusion REST API:** Uses `standardLookups/ZX_DETERMINING_FACTOR_CLASS` only to resolve the class when that read is authorized and available.
- **Import route:** Uses FSM through `core.data-loader`; `businessObject` is blank in this task manifest. Do not treat similarly named extract definitions as REST endpoints or import objects.
- **Additional details:** Factor-name suggestions require user confirmation and must remain within the selected class. The target BOSS view is the factor LOV source; the extract definitions do not establish that contract.

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Transaction Tax`
- Setup task name: `Manage Tax Determining Factor Sets`
- Setup task code: `ZX_MANAGE_TAX_DETERMINING_FACTOR_SETS`

### Root-row field semantics

The current FSM import contract has two distinct root fields: `DetFactorTemplName` is the determining-factor-set display name, while the generic `Name` field is consumed as a Ledger BO reference. Keep those meanings separate. If the source supplies a ledger ID or name, resolve it through the target ledger lookup and put the exact returned ledger name in `Name`; put the supplied or reviewed set name in `DetFactorTemplName`. When the set name is blank, propose the set code for `DetFactorTemplName`, never for `Name`. If the selected task export does not establish these field meanings, stop and resolve the current contract before preview. A Data Loader preview does not replace this semantic field-mapping check.

## Determining Factor Class and Name Resolution

Resolve each factor row as a dependent class and factor pair. Use the active target class lookup to resolve a supplied class code or meaning to one canonical code. Then use the workflow-authorized class-filtered factor LOV to resolve the supplied name or code. Serialize only the canonical values returned by those target lookups.

If an exact match is unavailable, suggest candidates only from a complete active response for the selected class. Show the candidate values and matching basis, then require user confirmation before using a suggestion. Stop on incomplete results, ambiguity, missing access, unexpected fields, or null codes. Never infer codes from wording, search another class, or use a crosswalk.

Use current task metadata to validate package fields and parent-child relationships. Preserve optional values only when supplied or confirmed. Keep candidate-specific mappings and lookup evidence in the candidate artifact; do not include customer, environment, or sample-specific values in reusable guidance. See [`ora-resource/ora_input_validation.md`](ora-resource/ora_input_validation.md) and [`ora-resource/ora_reference_lookups.md`](ora-resource/ora_reference_lookups.md).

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

For the required user-facing outcome after any Determining Factor Set import,
follow [Transaction Tax post-load result reporting](../ora-resource/ora_transaction_tax_result_reporting.md).

Use the parent functional-area skill `erp.financials.transaction-tax` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
