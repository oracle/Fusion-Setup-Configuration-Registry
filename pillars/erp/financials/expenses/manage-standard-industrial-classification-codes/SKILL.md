---
skill_id: "erp.financials.expenses.manage-standard-industrial-classification-codes"
name: "Manage Standard Industrial Classification Codes Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Standard Industrial Classification Codes under the Expenses functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Expenses"
functional_area_code: "FIN_EXPENSES_DEPLOYED"
task_code: "EXM_MANAGE_STANDARD_INDUSTRIAL_CLASSIFICATION_CODES"
task_name: "Manage Standard Industrial Classification Codes"
parent_skill_id: "erp.financials.expenses"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "assisted"
owner_team: "Expenses (EXM)"
version: "0.5.3"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "business_input_file (XLSX, CSV, or JSON)"
  - "target_environment_name_and_https_origin"
  - "explicit_create_intent"
outputs:
  - "normalized_business_input"
  - "row_level_input_findings"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-standard-industrial-classification-codes/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-standard-industrial-classification-codes/current/"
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
  - "Reads local XLSX, CSV, or JSON business input and optionally writes a normalized project artifact. No network activity in the intake helper."
  - "Writes project planning and diagnostic artifacts; import execution remains subject to task-contract and core workflow readiness."
required_privileges:
  - "Read the selected setup task, generic lookup type/codes and reference sets."
  - "Import the exact setup task through the active Run Book and Data Loader."
---

# Manage Standard Industrial Classification Codes Setup Task Guidance

## Input preparation and setup readiness

Local business-input preparation is implemented and can run independently of
Run Book creation, optional release discovery and Fusion connectivity. Follow
[business input and environment selection](references/business-input-workflow.md)
for the executable helper and the setup-creation handoff. Select the target on
every run; there is no hardcoded pod or quarterly-release check.

Before loading the artifact-path provider, input preparation checks its complete
path beneath the selected repository and rejects symlinks, linked ancestors,
and escaping paths. The provider's module origin must match that checked file.
An unsafe helper blocks artifact creation before its code can execute.
When the integration core has no optional artifact-path provider, this task
writes its normalized JSON inside the initialized project's artifacts directory
with the same no-traversal, no-symlink and no-overwrite boundaries. Persistence
opens each directory without following symlinks and creates new private files
relative to those directory handles. It writes and flushes a private temporary
file, then atomically publishes the complete artifact without overwriting an
existing destination. Failed writes remove temporary output and report
`artifact_persistence`; malformed inputs remain `input_validation`.
The reference collector applies the same guard to capture-directory creation,
raw pages, snapshots and diagnostics, and parses and hashes captured bytes
without reopening their output paths. It refuses persistence on platforms without
the required directory-relative, no-follow operations; use dry-run there.
Dry-run input
preparation does not require or load that provider.

The task includes executable business-input normalization, destination reference
collection, source-backed FSM package preparation, structural and semantic checks,
and persisted-code verification. The compiled task registry is ready. The workbook
journey creates codes under the existing `EXM_SIC_CODE` lookup type; the lower-level
adapter also supports source-backed updates when an exact current exported row is
available. Independent lookup-type and translation creation are outside this scope.

Use [the executable setup workflow](references/setup-workflow.md). Import is owned
by the active Run Book, Data Loader and Task Hook. A prepared package is not an
approved or successful setup. Product semantic review and live qualification are
recorded separately in the project; do not infer them from offline tests.

The task adapter transforms and verifies only `EXM_SIC_CODE` maintenance rows
in the fixed SIC export schema. It cannot load an arbitrary task descriptor,
author lookup types or translations, or enable field overrides. Companion CSVs
remain header-only in candidates, and their existing rows are protected during
reconciliation. Authentication, transport, export jobs, imports and approval stay
with the declared shared/core services. Python 3.10 or later is required.
See [adapter ownership](references/adapter-source-review.md#runtime-ownership).

Owner and product reviewer: Expenses (EXM). Compatibility is determined from the
selected environment's exact task metadata and destination references, without a
hardcoded pod or quarterly release. Keep paired exports from one environment and
release; incompatible contracts stop for review.

## Read order

1. [Source notes](references/source-notes.md) and [field contracts](references/field-contracts.json).
2. [Input validation](ora-resource/ora_input_validation.md).
3. [Reference lookups](ora-resource/ora_reference_lookups.md).
4. [Dependency readiness](ora-resource/ora_dependency_readiness.md).
5. [Defaulting](ora-resource/ora_defaulting_rules.md).
6. [Design enforcement](ora-resource/ora_design_enforcement.md).
7. [Error handling](ora-resource/ora_error_handling.md) and the compiled registry.

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Standard Industrial Classification Codes` under `Expenses`.

## Setup Task Skill Contract

- task_code: `EXM_MANAGE_STANDARD_INDUSTRIAL_CLASSIFICATION_CODES`
- task_name: `Manage Standard Industrial Classification Codes`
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

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Standard Industrial Classification Codes` under `Expenses`.

## Setup Task Metadata

- Task name: `Manage Standard Industrial Classification Codes`
- Task code: `EXM_MANAGE_STANDARD_INDUSTRIAL_CLASSIFICATION_CODES`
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
4. Import setup task data with `core.data-loader` only after the task contract is completed, the rule planner reports ready, and the active Run Book/Data Loader preview and approval gates pass. Run the task-specific preparation checks before that handoff.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Expenses`
- Setup task name: `Manage Standard Industrial Classification Codes`
- Setup task code: `EXM_MANAGE_STANDARD_INDUSTRIAL_CLASSIFICATION_CODES`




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

## Task boundary and readiness recovery

The exact task is EXM_MANAGE_STANDARD_INDUSTRIAL_CLASSIFICATION_CODES. Its
observed export scope is lookupType EXM_SIC_CODE and mode edit. Do not substitute
the separate ORA_EXM_SIC_CODES list described in Mapping Rules. Four CSV entities
belong to this one FSM task; package membership does not make every entity an
independently writable business object.

Collect the task-owned source chain, create/edit UI evidence, reference behavior
and independent field operation contracts. Re-author the owning resources,
compile the registry, and validate its plan without a readiness override. Only
then qualify the intended lifecycle through the declared Run Book/Data Loader
workflow. Do not create a missing lookup type, default a set/application/language,
invent a REST endpoint, or use an adjacent task's rules to fill these gaps.

Persist sanitized blockers and evidence under the current project's artifacts
and durable runs; store exports under that project's exports directory. Never
store credentials or token caches in the repository. Return the exact task,
readiness, evidence limitations, and next safe action. Do not silently retry a
possibly accepted import.

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: FUN_APP_GENERIC_LOOKUP::ChangeSinceLastRefresh, FUN_APP_GENERIC_LOOKUP::Description, FUN_APP_GENERIC_LOOKUP::DisplaySequence, FUN_APP_GENERIC_LOOKUP::EnabledFlag, FUN_APP_GENERIC_LOOKUP::EndDateActive, FUN_APP_GENERIC_LOOKUP::LookupCode, FUN_APP_GENERIC_LOOKUP::LookupType, FUN_APP_GENERIC_LOOKUP::Meaning, FUN_APP_GENERIC_LOOKUP::SetCode, FUN_APP_GENERIC_LOOKUP::StartDateActive, FUN_APP_GENERIC_LOOKUP::Tag, FUN_APP_GENERIC_LOOKUP::ViewApplicationId -->
<!-- fscr-update-fields: FUN_APP_GENERIC_LOOKUP::Description, FUN_APP_GENERIC_LOOKUP::DisplaySequence, FUN_APP_GENERIC_LOOKUP::EnabledFlag, FUN_APP_GENERIC_LOOKUP::EndDateActive, FUN_APP_GENERIC_LOOKUP::Meaning, FUN_APP_GENERIC_LOOKUP::StartDateActive, FUN_APP_GENERIC_LOOKUP::Tag -->

## Source-Backed Task Behavior

- Maintain code rows under the existing EXM_SIC_CODE lookup type. The exact task seed and appsLookupServiceAMImpl establish this scope; package membership does not permit independent parent/type or translation authoring.
- Identify code rows by LookupType, LookupCode, ViewApplicationId and portable SetCode. LookupGenericEO uses the resolved SetId; translation CSVs carry parent-prefixed set identity. Resolve destination type/view/set through complete core GET responses before preparation.
- Create supports the twelve fields declared by the create marker. Update supports the seven business fields declared by the update marker; keys and audit columns cannot be changed. Preserve omitted update values and unrelated rows. The workbook journey currently accepts create; updates require an exact exported target and reviewed adapter design.
- LookupGenericEO requires Meaning and bounds code/type to30 characters, Meaning80, Description240 and Tag150. Validate Y/N flags, integer sequence and date ordering when both dates exist. On create only, omitted EnabledFlag defaults toY and ChangeSinceLastRefresh toN; never infer view, set, language, dates or module IDs.
- A source-filtered empty current export does not prove target absence. Require fresh complete destination code identity and reject duplicate code or meaning in the selected type/view/set. Resolve exact set codes before unique display names; zero or ambiguous references stop preparation.
- Preserve exact same-task CSV headers, trailing blanks and XML metadata from the selected source pair. Missing set resolution can skip rows with warnings and imports may commit separate root groups; neither process success nor local atomic ZIP construction proves atomic setup completion.
- Route all writes through the active Run Book and core.data-loader with Task Hook validation and its approval contract. No direct import, browser save, automatic retry, qualified deletion or automatic create rollback is provided. Verify every requested value through fresh export reconciliation and supported destination reads before reporting setup complete.
