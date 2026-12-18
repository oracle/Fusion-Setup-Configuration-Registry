---
skill_id: "erp.financials.intercompany.manage-additional-intercompany-balancing-and-clearing-options"
name: "Manage Additional Intercompany Balancing and Clearing Options Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Additional Intercompany Balancing and Clearing Options under the Intercompany functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Intercompany"
functional_area_code: "FIN_INTERCOMPANY_DEPLOYED"
task_code: "FUN_MANAGE_LEDGER_BALANCING_OPTIONS"
task_name: "Manage Additional Intercompany Balancing and Clearing Options"
parent_skill_id: "erp.financials.intercompany"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: "FUN_BALANCING_INTRACOMPANY_RULE"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/intercompany/manage-additional-intercompany-balancing-and-clearing-options/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/intercompany/manage-additional-intercompany-balancing-and-clearing-options/current/"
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

# Manage Additional Intercompany Balancing and Clearing Options Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Additional Intercompany Balancing and Clearing Options` under `Intercompany`.

## Setup Task Skill Contract

- task_code: `FUN_MANAGE_LEDGER_BALANCING_OPTIONS`
- task_name: `Manage Additional Intercompany Balancing and Clearing Options`
- parent_skill_id: `erp.financials.intercompany`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Intercompany`
- functional_area_code: `FIN_INTERCOMPANY_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: `FUN_BALANCING_INTRACOMPANY_RULE`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Additional Intercompany Balancing and Clearing Options` under `Intercompany`.

## Setup Task Metadata

- Task name: `Manage Additional Intercompany Balancing and Clearing Options`
- Task code: `FUN_MANAGE_LEDGER_BALANCING_OPTIONS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: `FUN_BALANCING_INTRACOMPANY_RULE`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `Intercompany`
- Setup task name: `Manage Additional Intercompany Balancing and Clearing Options`
- Setup task code: `FUN_MANAGE_LEDGER_BALANCING_OPTIONS`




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

Use the parent functional-area skill `erp.financials.intercompany` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Task Execution Contract

Supports creating new options rules only. Reject updates, clears, date changes and deletes before target lookups. Skip verified exact repeats. Apply the [row disposition procedure](../references/row-dispositions.md) to every input, including native packages. Reject invalid records individually and preview all valid new rows. Read [execution guidance](references/execution-guide.md),
then the six task-local `ora-resource/ora_*.md` files. Build the normal plan from
`ora-resource/ora_rule_registry.json` using the resource-authoring planner; require
`planned` and readiness `ready`, without an override. Execute the declared graph
with runtime evidence; a compiled registry is not proof that a lookup or import ran.

Use [input and acceptance scenarios](references/acceptance-scenarios.md) for review.
The shared [local preparation helpers](../scripts/balancing_input.py) perform no
network requests, reference discovery, approval or import. Call them only with
verified target metadata; they supplement rather than replace the task rules.

On HANDOFF, core.data-loader owns the persisted preflight artifact, Task Hook preview, approval and FSM submission.
Do not call Fusion writes directly or introduce a second approval. Store native
exports in the active project's exports directory, prepared artifacts in its task
workspace, and sanitized run/token evidence according to this manifest. Never
commit user setup data. Report actual row outcomes and verify a same-scope
re-export after an authorized import; reconcile uncertain outcomes before retry.
