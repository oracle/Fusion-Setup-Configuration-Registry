---
skill_id: "erp.financials.revenue-management.manage-pricing-dimension-bands-for-revenue-management"
name: "Manage Pricing Dimension Bands for Revenue Management Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Pricing Dimension Bands for Revenue Management under the Revenue Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Revenue Management"
functional_area_code: "ORA_VRM_REVENUE_MANAGEMENT"
task_code: "ORA_VRM_MANAGE_REVENUE_PRICING_DIMENSION_BANDS"
task_name: "Manage Pricing Dimension Bands for Revenue Management"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-management/manage-pricing-dimension-bands-for-revenue-management/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-management/manage-pricing-dimension-bands-for-revenue-management/current/"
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
    - "26D"
    - "27A"
    - "27B"
side_effects: []
required_privileges: []
---

# Manage Pricing Dimension Bands for Revenue Management Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Pricing Dimension Bands for Revenue Management` under `Revenue Management`.

## Setup Task Skill Contract

- task_code: `ORA_VRM_MANAGE_REVENUE_PRICING_DIMENSION_BANDS`
- task_name: `Manage Pricing Dimension Bands for Revenue Management`
- parent_skill_id: `erp.financials.revenue-management`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Revenue Management`
- functional_area_code: `ORA_VRM_REVENUE_MANAGEMENT`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- Data Loader routing: FSM using the exact-task CSV package. See the seeded associations below.
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Pricing Dimension Bands for Revenue Management` under `Revenue Management`.

## Setup Task Metadata

- Task name: `Manage Pricing Dimension Bands for Revenue Management`
- Task code: `ORA_VRM_MANAGE_REVENUE_PRICING_DIMENSION_BANDS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Enabled FSM seed associations: `ORA_VRM_PRICING_DIM_BAND_HDR` and `ORA_VRM_PRICING_DIMENSION_BAND`. Both have import sequence 0. The exact-task package also carries a header translation child. The four logical view occurrences in the workbook describe model projections. See **FSM BO Metadata!C2**, **Logical BO Roles** and **Translation Persistence!B2:E6**.

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Revenue Management`
- Setup task name: `Manage Pricing Dimension Bands for Revenue Management`
- Setup task code: `ORA_VRM_MANAGE_REVENUE_PRICING_DIMENSION_BANDS`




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

- Identify a header by Name. Identify a detail by its parent Name, SegmentValue, CurrencyCode and MappingSetValue, retaining blank currency and mapping components. Reconcile a translation by parent Name and Language.
- For a value-set-backed detail, FSM resolves the value-set code in the target environment, then looks up the value using the resolved set ID, independent value and value. Preserve the independent-value element even when blank. Missing matches require review.
- For an existing header description update, retain the original Name and limit Description to 240 UTF-16 code units. Compare all existing headers, details and languages in a fresh post-import export. Record an exact US source-language description mirror under the [reconciliation rule](ora-resource/ora_design_enforcement.md). Independent translation updates and create-time defaults need further evidence.
- Check quantity and amount ranges for gaps and interpret a shared endpoint in the lower range. For a set band review individual member-to-segment mappings instead of applying numeric range rules.

### Applicability and qualification

Use the same workbook rules for 26D, 27A and 27B. The 27B FPH workbook describes the model and UI. The 26D product reference explains transaction classification at shared endpoints. The qualified FSM write updates an existing header Description. For each environment, validate its exact-task template and current export before building the candidate.

The Receivables task flow has a seeded view permission, `VRM_MANAGE_REVENUE_SET_UP_ADMINISTRATION_PRIV`. Verify the executing user's effective privileges through the routed export/import services. Workbook model flags, captured UI controls and proposed typed search contracts describe different capabilities. For both 27A and 27B, consult the [field-level workbook trace and proposed read authorization sequence](ora-resource/ora_reference_lookups.md#proposed-read-contracts-by-field). The workbook identifies no qualified ESS consumer or refresh obligation for this setup. See **Source Task Permissions v18!A2:E2**, **Design Status!B2:B15** and **ESS Relationships!A2:G2**.

Use the [model validation rules](ora-resource/ora_input_validation.md) for numeric boundaries and duplicate checks, the [UI workflow notes](ora-resource/ora_design_enforcement.md) for editability, and the [workbook example map](ora-resource/ora_reference_lookups.md) for qualification status.

## Local adapter usage

Pass the canonical private project directory as --workspace-root for each adapter CLI command. Choose distinct, new output files beneath that directory. For a manifest, the authorized Fusion host identifies the expected export ProcessEnv. When using an authorized alias, supply the verified source with --source-environment.
