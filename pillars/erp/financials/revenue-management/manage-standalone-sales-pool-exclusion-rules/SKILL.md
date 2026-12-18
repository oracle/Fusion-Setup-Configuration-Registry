---
skill_id: "erp.financials.revenue-management.manage-standalone-sales-pool-exclusion-rules"
name: "Manage Standalone Sales Pool Exclusion Rules Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Standalone Sales Pool Exclusion Rules under the Revenue Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Revenue Management"
functional_area_code: "ORA_VRM_REVENUE_MANAGEMENT"
task_code: "ORA_VRM_MANAGE_STANDALONE_SALES_POOL_EXCLUSION_RULES"
task_name: "Manage Standalone Sales Pool Exclusion Rules"
parent_skill_id: "erp.financials.revenue-management"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: "ORA_VRM_STANDALONE_SALES_POOL_EXCLUSION_RULE"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-management/manage-standalone-sales-pool-exclusion-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-management/manage-standalone-sales-pool-exclusion-rules/current/"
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
required_privileges:
  - "VRM_MANAGE_REVENUE_SET_UP_ADMINISTRATION_PRIV (source task entry; verify route-specific grants)"
---

# Manage Standalone Sales Pool Exclusion Rules Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Standalone Sales Pool Exclusion Rules` under `Revenue Management`.

## Setup Task Skill Contract

- task_code: `ORA_VRM_MANAGE_STANDALONE_SALES_POOL_EXCLUSION_RULES`
- task_name: `Manage Standalone Sales Pool Exclusion Rules`
- parent_skill_id: `erp.financials.revenue-management`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Revenue Management`
- functional_area_code: `ORA_VRM_REVENUE_MANAGEMENT`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: `ORA_VRM_STANDALONE_SALES_POOL_EXCLUSION_RULE`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Standalone Sales Pool Exclusion Rules` under `Revenue Management`.

## Setup Task Metadata

- Task name: `Manage Standalone Sales Pool Exclusion Rules`
- Task code: `ORA_VRM_MANAGE_STANDALONE_SALES_POOL_EXCLUSION_RULES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: `ORA_VRM_STANDALONE_SALES_POOL_EXCLUSION_RULE`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. For an unchanged replay that passes the [design checks](ora-resource/ora_design_enforcement.md#unchanged-replay), hand the original ZIP to `core.data-loader` for preview and approval. Re-export to verify the rule and reconcile the package against the baseline.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Revenue Management`
- Setup task name: `Manage Standalone Sales Pool Exclusion Rules`
- Setup task code: `ORA_VRM_MANAGE_STANDALONE_SALES_POOL_EXCLUSION_RULES`




## Task decisions

Begin with the requested operation. For local package inspection, use the [rule registry](ora-resource/ora_rule_registry.json), [input checks](ora-resource/ora_input_validation.md) and [scoped identity](ora-resource/ora_reference_lookups.md). For business design or read requests, consult [workbook coverage](references/workbook-index.json) and the named chapter in [design contracts](references/design-contracts.json). The current query contract by Field ID takes precedence over earlier search proposals.

1. Establish applicability, caller scope and the fixed VRM context and group using [dependency readiness](ora-resource/ora_dependency_readiness.md).
2. Resolve the field in [field contracts](references/field-contracts.json) and its rule in [rule contracts](references/rule-contracts.json). Use the [defaulting rules](ora-resource/ora_defaulting_rules.md) for editor and effective-read behavior.
3. Apply the [design and preservation rules](ora-resource/ora_design_enforcement.md). Check availability of a qualified read or write route for the requested operation. A proposed search can be described without querying Fusion.
4. For missing evidence or a failed operation use [error handling](ora-resource/ora_error_handling.md). Record persisted changes only after a matching post-import export. Downstream selling-price effects require independent observation.

To verify the supplied workbook or inspect any historical or supporting row, run `python scripts/read_design_workbook.py WORKBOOK.xlsx` from this skill directory. Add `--sheet "Query Builder Behavior" --row 7` for the editor defaults. Use a dedicated Python environment with the two [pinned workbook dependencies](scripts/requirements.txt) for the reader, reference generator, and source reconciliation test. The offline reader checks every sheet against its content fingerprint. Supply an authorized local copy of the workbook named in the worksheet index.

The workbook is the common design baseline for the 26.10, 27A and 27B branches. Its 27B FPH chapters include source observations, design proposals, historical evidence and open items. Attribute Design v70 covers 218 model fields, 49 declarations and 30 LOV bindings. Original Security and Lifecycle sheets have headings only; consult the later security and mode chapters. The 265 predicate vectors and 18 reference branches are conditional test designs.

**Live evidence: 27A only.** On CPTCXCSQY-PKCE, the template and current-data exports contained eight CSV objects. After a disabled rule was created in the UI, APP_IMPL_CONSULTANT re-imported current-data export `300104835866640` unchanged. FSM request `279467` succeeded with all eight objects loaded and zero failures. Post-import export `300104836791804` contained exactly one rule with the original query identity, disabled flag (`N`), and byte-for-byte identical serialized condition for the case-sensitive Document Ship To Customer Number equality test. This verifies duplicate prevention for this unchanged replay. Shipment-status behavior remains unverified. The 27B runtime is unqualified.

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
