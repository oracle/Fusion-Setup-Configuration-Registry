---
skill_id: "erp.financials.payables.manage-tax-regions"
name: "Manage Tax Regions Setup Task Guidance"
description: "Creates and updates Payables income tax region records through validated FSM packages, with input checks, approval and persisted-value verification."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Payables"
functional_area_code: "FIN_PAYABLES_DEPLOYED"
task_code: "AP_MANAGE_TAX_REGIONS"
task_name: "Manage Tax Regions"
parent_skill_id: "erp.financials.payables"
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
  - "fusion_environment_context"
  - "approved_region_changes"
  - "region_baseline"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "region_comparison"
  - "execution_blockers"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/payables/manage-tax-regions/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/payables/manage-tax-regions/current/"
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
    - "United States"
side_effects:
  - "Writes plans, comparisons, validation results, and run records to the selected project workspace."
  - "Delegated FSM import can change tax-region setup only after the task readiness gates and Data Loader workflow pass."
required_privileges:
  - "Manage Payables Income Tax Regions; verify effective grants for the selected interface and scope."
oracle_supplied_guidance_files:
  - purpose: "Input contracts and seven-field mappings"
    location: "ora-resource/ora_input_validation.md"
  - purpose: "Record-maintenance dependencies"
    location: "ora-resource/ora_dependency_readiness.md"
  - purpose: "Baseline reads and exact-State verification"
    location: "ora-resource/ora_reference_lookups.md"
  - purpose: "Value preservation and defaulting boundaries"
    location: "ora-resource/ora_defaulting_rules.md"
  - purpose: "Record scope, package and execution gates"
    location: "ora-resource/ora_design_enforcement.md"
  - purpose: "Failure handling, verification, and recovery"
    location: "ora-resource/ora_error_handling.md"
oracle_supplied_guidance_status: "Record-maintenance contract authored; use the compiled planner and per-request Data Loader checks to assess readiness."
---

# Manage Tax Regions Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Tax Regions` under `Payables`.

Use for Payables income tax regions consumed by US 1099 combined filing.
Transaction tax regimes, jurisdictions, zones, VAT/GST rates, and geography
hierarchies belong to other setup tasks. The physical table
`AP_INCOME_TAX_REGIONS` and audit object `Tax Regions` identify the setup domain;
neither is an import schema or a direct-write interface.

## Readiness and Ownership

Owner: ERP financials pillar team. Reviewers: Payables Pillar Lead/SME,
FSCR A-Team/core, and QA.

The skill maintains region records in the selected environment. It does not
validate reporting calculations, filing eligibility, tax-year thresholds, or
BU/supplier/distribution configuration. Those concerns are separate workflows
and are not prerequisites for creating or updating a region.

State and Method are required. Ask for either missing value; never default
Method. Code is optional; when supplied it must be a unique integer from 1
through 99. Description, Amount, From Date and To Date are optional.
The exported FSM contract uses AP_INCOME_TAX_REGION and the original 27-column
template. Supported operations include creation, same-State update/replay,
optional-field clearing, all three Method codes, Compare-method null/zero
Amount, and paired date maintenance.

The supported route uses a fresh complete populated FSM data-export baseline, validated immutable package,
Data Loader preflight, Task Hook evaluation, exact-load approval, and
post-import verification from a new populated FSM data export. Tax Regions REST
GETs are optional cross-checks, not baseline or verification prerequisites.
Unknown reporting behavior is not a readiness blocker.
State renaming, omitted CSV columns, alternative clear markers, cross-scope
migration, deletion and automatic rollback are outside this contract; reject an
affected request without blocking ordinary supported record maintenance.
Catalog scopeAvailable=Y does not establish scope dimensions.

### Saved-row maintenance

State (RegionShortName) is insert-only for every saved row. Match updates by
its existing exact State and reject any attempt to rename it. Apply the same
business-field validation rules to all rows, regardless of who created or last
updated them. Code, Description, Amount, Method and dates follow the existing
field, package, approval and verification rules in ora-resource/.

SEED_DATA_FROM_APPLICATION in LAST_UPDATED_BY is audit metadata only. Neither
that value nor any other CreatedBy/LastUpdatedBy value adds a maintenance
restriction, requires an origin-specific waiver, or changes field validation.
Retain audit values in the baseline evidence; do not copy them into import rows.

Every proposed change still needs its own current baseline, applicable field
checks, immutable package, exact-load approval and independent verification.

## Resource Read Order

1. Read the [task rule registry execution guide](../../../../../core/data-loader/references/task-rule-registry-execution.md).
2. Load [input validation](ora-resource/ora_input_validation.md),
   [reference lookups](ora-resource/ora_reference_lookups.md), and
   [dependency readiness](ora-resource/ora_dependency_readiness.md).
3. Load [defaulting rules](ora-resource/ora_defaulting_rules.md),
   [design enforcement](ora-resource/ora_design_enforcement.md), and
   [error handling](ora-resource/ora_error_handling.md).
4. Validate [the compiled registry](ora-resource/ora_rule_registry.json) with
   the resource-authoring planner. Compilation alone does not establish readiness.

Task-local Rule ID inventory: `TR.INPUT`, `TR.LOOKUPS`, `TR.DEPENDENCIES`,
`TR.DEFAULTS`, `TR.DESIGN`, `TR.GATE`, `TR.DONE`, `TR.ERROR`, and `RETURN_ISSUES`.
The explicit success terminal means task-rule evaluation completed,
not that setup was imported or a filing was validated.

## Setup Task Skill Contract

- task_code: `AP_MANAGE_TAX_REGIONS`
- task_name: `Manage Tax Regions`
- parent_skill_id: `erp.financials.payables`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Payables`
- functional_area_code: `FIN_PAYABLES_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Tax Regions` under `Payables`.

## Setup Task Metadata

- Task name: `Manage Tax Regions`
- Task code: `AP_MANAGE_TAX_REGIONS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

These routes are conditional on the active implementation workflow, target
identity, effective access, verified scope, and complete task resources. The
catalog flag alone must not initiate a call. Do not substitute a direct API,
SQL, browser, or inferred CSV payload for a blocked route.

1. Export populated setup task data with `shared.setup-export.task-level-export`
   and explicit `--data`; a template-only package cannot supply the baseline.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Payables`
- Setup task name: `Manage Tax Regions`
- Setup task code: `AP_MANAGE_TAX_REGIONS`




## Export Baseline and Persisted Verification

Use the selected project and environment with the shared task exporter:

```bash
python3 shared/setup-export/task-level-export/scripts/export_setup_task_csv.py \
  --task-code AP_MANAGE_TAX_REGIONS \
  --offering-name Financials --functional-area-name Payables \
  --project-id '<selected-project>' --data --token-cache auto
```

Follow that export skill's approval, status, failure and persistence rules.
Validate the completed export, environment/task/object, full 27-column schema,
unfiltered scope, all rows, exact-State uniqueness and capture metadata through
ora_reference_lookups.md before using it as a baseline. The seven business fields
are available in AP_INCOME_TAX_REGION.csv; compare by column name rather than
CSV/XML position. Keep source audit columns as evidence, not writable inputs.

When an authorized Data Loader status/results step establishes import completion,
obtain a new populated export from the same environment. Compare all seven fields
and unchanged rows against the before-export and approved field intent. Never
use the submitted ZIP, pre-import export or template as proof of saved values.
This does not authorize automatic import polling after initiation.

REST may be explicitly selected as an independent convenience cross-check.
Missing REST access alone does not invalidate complete export evidence; actual
conflicting data still requires reconciliation. Successful export verification
alone does not establish import success or authorize a further mutation. Apply
the existing field and operation rules to every row and verify each approved
import independently.

## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`
- `fusion_environment_context`: selected environment.
- `approved_region_changes`: regions and explicit unchanged/set/clear intent per field.
- `region_baseline`: source, capture time, completeness, and artifact reference.

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `region_comparison`: exact state, before/after values, field intent,
  and unchanged/proposed-change/missing-evidence/conflict result per row.
- `execution_blockers`: missing inputs, invalid values, unsupported operations, or failed route prerequisites.
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `erp.financials.payables` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

Prepare the comparison and reviewable plan from supplied artifacts first. Record
operation-specific unknowns. Reporting calculations and tax-year correctness are outside this skill's record-maintenance scope.
Before execution, resolve the canonical resource blockers, recompile, and require
a ready planner result. A plan must identify the exact environment, state keys,
before/after fields, supported operation, artifact, and
verification/recovery steps. Delegate import through the selected Data Loader
workflow and its approval gate. Preserve its results and independently verify
persisted fields before reporting success.

Store runtime plans and comparisons in the manifest's project artifact location,
baselines under project/{project_id}/baselines/, exports under
project/{project_id}/exports/, decisions under project/{project_id}/decisions/,
and run diagnostics under project/{project_id}/state/runs/. Register artifacts
through the declared core services. Keep customer configuration and credentials
out of the reusable skill. No tenant operation is implied by authoring these files.
