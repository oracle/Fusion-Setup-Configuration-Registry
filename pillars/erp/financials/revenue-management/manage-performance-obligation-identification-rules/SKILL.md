---
skill_id: "erp.financials.revenue-management.manage-performance-obligation-identification-rules"
name: "Manage Performance Obligation Identification Rules Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Performance Obligation Identification Rules under the Revenue Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Revenue Management"
functional_area_code: "ORA_VRM_REVENUE_MANAGEMENT"
task_code: "ORA_VRM_MANAGE_PERFORMANCE_OBLIGATION_IDENTIFICATION_RULES"
task_name: "Manage Performance Obligation Identification Rules"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-management/manage-performance-obligation-identification-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-management/manage-performance-obligation-identification-rules/current/"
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

# Manage Performance Obligation Identification Rules Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Performance Obligation Identification Rules` under `Revenue Management`.

If a request combines a performance obligation rule change with a separate setup task and leaves their scope or order unclear, identify both work items and pause for one scope decision. Ask which task to handle first, or whether the implementor wants a combined plan. Wait for that answer before requesting configuration values for either task. If the request already gives a clear sequence, follow it.

## Setup Task Skill Contract

- task_code: `ORA_VRM_MANAGE_PERFORMANCE_OBLIGATION_IDENTIFICATION_RULES`
- task_name: `Manage Performance Obligation Identification Rules`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Performance Obligation Identification Rules` under `Revenue Management`.

## Setup Task Metadata

- Task name: `Manage Performance Obligation Identification Rules`
- Task code: `ORA_VRM_MANAGE_PERFORMANCE_OBLIGATION_IDENTIFICATION_RULES`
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
- Setup task name: `Manage Performance Obligation Identification Rules`
- Setup task code: `ORA_VRM_MANAGE_PERFORMANCE_OBLIGATION_IDENTIFICATION_RULES`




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

Pass the selected initialized project directory to the adapter with `--project-root project/<project_id>`. Use a fresh path inside that project for each JSON report, design artifact, and candidate ZIP. Relative output paths resolve from the working directory. For programmatic calls, select the same workspace with `FSCR_PROJECT_ROOT`.

On POSIX, the adapter validates staged files and publishes completed outputs using exclusive hard links in the destination filesystem. If a later link fails after publication starts, the error lists already published files for reconciliation. Choose fresh destinations for a retry.

Use the parent functional-area skill `erp.financials.revenue-management` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Source-Backed Task Behavior

- Generate a numeric source mapping ID for each new header and preserve the exported ID for updates. In the 26.10 and 27.01 source, the import hook parses `PerfObligationGroupRuleId` as a Java `long` before mapping source IDs to target rules by name.
- Identify a rule by its exact name. Include the parent name and priority when serializing child references.
- Identify a grouping criterion by its parent rule, matching group and source document type. Resolve the selected column name together with its object level before building the package.
- For an enabled rule, allow at most one copy-to-reference selection per matching group. Preserve the other grouping criteria and translations.
- For an existing rule, preview only explicitly requested changes and verify all related rows in a fresh export. For a header description update, verify the US and KO translation descriptions follow the requested text when sourced from US and previously identical to the header. Preserve independently translated text and every other translation field.
- Preserve seeded setup, flexfield context and omitted rows. Keep deletion, reordering, translation edits and other unqualified changes pending operation-specific evidence.
