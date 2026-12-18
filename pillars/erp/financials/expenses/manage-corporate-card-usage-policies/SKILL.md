---
skill_id: "erp.financials.expenses.manage-corporate-card-usage-policies"
name: "Manage Corporate Card Usage Policies Setup Task Guidance"
description: "Prepare and validate corporate-card usage policies by business unit and expense category, including cash limits, warning/error tolerances and warning display, with governed FSM import routing."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Expenses"
functional_area_code: "FIN_EXPENSES_DEPLOYED"
task_code: "EXM_MANAGE_CORPORATE_CARD_USAGE_POLICIES"
task_name: "Manage Corporate Card Usage Policies"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-corporate-card-usage-policies/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-corporate-card-usage-policies/current/"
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
  - "Reads business-unit reference metadata through the core REST client and writes project-local evidence."
required_privileges:
  - "Read access to finBusinessUnitsLOV for business-unit prevalidation."
  - "Access to Manage Corporate Card Usage Policies and task-level CSV export; live import privileges are verified by core.data-loader."
---

# Manage Corporate Card Usage Policies Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Corporate Card Usage Policies` under `Expenses`.

## Setup Task Skill Contract

- task_code: `EXM_MANAGE_CORPORATE_CARD_USAGE_POLICIES`
- task_name: `Manage Corporate Card Usage Policies`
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

Use this task to configure corporate-card usage policy limits by business unit and expense category. It governs cash expense submission thresholds, warning/error tolerances and warning display. It does not configure corporate card programs, card credit limits or transaction matching.

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: EXM_SUBMISSION_LIMIT::BuName, EXM_SUBMISSION_LIMIT::ExpenseTypeCategoryCode, EXM_SUBMISSION_LIMIT::LimitAmount, EXM_SUBMISSION_LIMIT::WarningTolerancePerc, EXM_SUBMISSION_LIMIT::ErrorTolerancePerc, EXM_SUBMISSION_LIMIT::DisplayToUserFlag -->
<!-- fscr-update-fields: EXM_SUBMISSION_LIMIT::LimitAmount, EXM_SUBMISSION_LIMIT::WarningTolerancePerc, EXM_SUBMISSION_LIMIT::ErrorTolerancePerc, EXM_SUBMISSION_LIMIT::DisplayToUserFlag -->

## Read Order and Supported Actions

1. [Input validation](ora-resource/ora_input_validation.md): exact fields, business keys and final-row constraints.
2. [Dependencies](ora-resource/ora_dependency_readiness.md): active business unit, enabled expense category and baseline identity.
3. [Reference lookups](ora-resource/ora_reference_lookups.md): exact matching and confirmed FSM fallback.
4. [Defaulting](ora-resource/ora_defaulting_rules.md): no invented defaults; preserve omitted update fields.
5. [Design enforcement](ora-resource/ora_design_enforcement.md): operation boundaries and pre-preview checks.
6. [Error handling](ora-resource/ora_error_handling.md): disclosure, safe stops, verification and rollback limitations.

The [compiled registry](ora-resource/ora_rule_registry.json) orders local readiness checks. [Source evidence](references/source-evidence.md) records the implementation basis. The generated adapter prepares and validates packages locally; it cannot authorize or perform live writes.

## Inputs and Field Contract

Require project context, exact setup-task scope, operation, exact BuName and ExpenseTypeCategoryCode, requested policy values, and a fresh task baseline. Accept field names as exported; resolve business labels explicitly before normalization.

| Field | Create | Update | Meaning |
| --- | --- | --- | --- |
| BuName | Required | Immutable target key | Exact enterprise-scoped active business unit name |
| ExpenseTypeCategoryCode | Required | Immutable target key | Enabled EXM_EXPENSE_TYPE_CATEGORY code, at most 30 characters |
| LimitAmount | Optional | Editable | Nonnegative finite cash expense limit in the business unit primary-ledger currency |
| WarningTolerancePerc | Optional | Editable | Nonnegative finite warning tolerance; requires limit |
| ErrorTolerancePerc | Optional | Editable | Nonnegative finite error tolerance; requires limit; strictly above warning when both are present |
| DisplayToUserFlag | Optional | Editable | Y or N; no proven default |
| CreationDate, CreatedBy, LastUpdateDate, LastUpdatedBy, LastUpdateLogin | System-owned | System-owned | Retain schema columns; reject business input |

Create and update are supported by the FSM migrator and field metadata. End-date and delete are unsupported by this package. Do not infer FSM deletion from service metadata. An update must preserve omitted fields and validate the resulting complete row; clearing a limit while retaining a tolerance is invalid.

## Source-Backed Task Behavior

- Identify each policy by exact BuName and ExpenseTypeCategoryCode. Both are required portable keys and cannot be changed by an update; category length is at most 30 characters (SRC-BO, SRC-VO, SRC-EO).
- Create supports the six non-audit fields; update supports only LimitAmount, WarningTolerancePerc, ErrorTolerancePerc and DisplayToUserFlag. Delete and end-date have no verified task-package representation (SRC-AMIMPL, SRC-AM, SRC-VO, SRC-EO).
- LimitAmount, WarningTolerancePerc and ErrorTolerancePerc are optional finite nonnegative decimals. Zero is valid; no maximum percentage is inferred (SRC-EO).
- Either tolerance requires a LimitAmount; when both tolerances are present, warning must be strictly less than error. Validate the final merged row, including preserved update values and explicit clears (SRC-EO).
- DisplayToUserFlag is optional Y/N with explicit Yes/No mapping. Never infer a default of N or zero for omitted policy values. Preserve omitted update values; omitted optional create values remain blank (SRC-EO, SRC-EOJAVA, SRC-UIEDIT).
- The five audit fields are system-owned. Keep their columns, blank import candidate audit cells, and retain source audit values only as baseline evidence (SRC-VO, SRC-EO; adapter candidate contract).
- Business unit names resolve within the current enterprise and must reference active units; category codes must be enabled EXM_EXPENSE_TYPE_CATEGORY lookup values. Require the documented read-only BU preflight before preview; the importer still resolves enterprise context. Category enabled-status validation may use the disclosed FSM fallback (SRC-BU-REST, SRC-AMIMPL, SRC-BU, SRC-LOOKUP, SRC-EO).
- Limit amounts are cash-expense thresholds using the business unit primary-ledger currency. The package has no currency field and no automatic conversion is authorized. UI category choices are not treated as the exhaustive import code domain (SRC-UIEDIT, SRC-UI).

## Workflow and Execution Discipline

1. Enter through the implementation router and active Run Book. Confirm Financials / Expenses / EXM_MANAGE_CORPORATE_CARD_USAGE_POLICIES. Persist artifacts in the current project and record token usage.
2. Obtain the same-task CSV template and fresh baseline through `shared.setup-export.task-level-export`. Use exact metadata and EXM_SUBMISSION_LIMIT.csv headers. Refresh evidence on schema/release drift.
3. Apply all six resources. Run the mandatory exact-name business-unit preflight in [Reference lookups](ora-resource/ora_reference_lookups.md); require PASS for the candidate name and environment. Missing, ambiguous, inactive or unavailable BU resolution blocks preview. The LOV does not establish FSM enterprise context. Only unavailable category enabled-status checks may use the disclosed FSM fallback.
4. Normalize only supported operations and fields. Build an immutable candidate using exact template metadata and baseline. Independently validate archive safety, row widths including trailing blanks, key uniqueness, final-row semantics, and changes outside scope. Reject unsafe or unrelated ZIP members.
5. Route validation through `shared.validation.setup-data-validator` and `shared.validation.reference-data-validator`. Route every import through `core.data-loader`, with `dataloader_import_mode: FSM` and empty `businessObject`. Archive identity comes from ASM_SETUP_CSV_METADATA.xml ObjectShortName, not a substituted business object.
6. Follow the checked-out Data Loader's current source/preview/approval contract. The first submission is validation and immutable preview only. Obtain separate candidate-specific approval before mutation. Changing the artifact invalidates approval. Never invoke an import directly or automatically retry an uncertain/failed import.
7. Monitor the original accepted process under the selected workflow. Success requires a fresh same-task export, exact requested-state reconciliation, and checks for unintended changes. Report Fusion outcome, persisted-state verification and Run Book synchronization separately. Human disposition is Completed, In Progress or evidence-backed Not Applicable.
8. A rollback restoring an updated row is a new approved import using its original values. A created policy has no verified delete cleanup through this task; disclose retention before approval.

## Outputs and Persistence

For project-backed adapter commands, validate the selected project with the artifact registry and pass the canonical project artifact directory as `--workspace-root`. Select new destinations under it. The adapter rejects symlinked output ancestors and existing files.

Produce the task plan, validated candidate/preview, reference-check disposition, verification result, source/evidence links, run record and token-usage record under the manifest's project paths. Keep credentials and environment-specific setup values out of portable task files. Core authentication owns access tokens outside the repository.

## Refusal Rules

Stop for unknown fields or operations, key/audit edits, ambiguous business intent, unsafe archives, schema mismatch, invented defaults, absent exact baseline, unsupported direct writes, or missing Data Loader approval. Do not use import failures to discover known field rules. Do not claim a successful process alone proves the business outcome.
