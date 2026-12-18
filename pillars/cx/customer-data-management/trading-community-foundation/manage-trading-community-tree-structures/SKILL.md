---
skill_id: "cx.customer-data-management.trading-community-foundation.manage-trading-community-tree-structures"
name: "Manage Trading Community Tree Structures Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Trading Community Tree Structures under the Trading Community Foundation functional area."
layer: "pillar"
pillar: "CX"
offering: "Customer Data Management"
functional_area: "Trading Community Foundation"
functional_area_code: "ORA_HZ_CDM_FOUNDATION"
task_code: "ORA_HZ_MANAGE_TREE_STRUCTURES"
task_name: "Manage Trading Community Tree Structures"
parent_skill_id: "cx.customer-data-management.trading-community-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "CX customer data management pillar team"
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
    default_location: "project/{project_id}/artifacts/pillars/cx/customer-data-management/trading-community-foundation/manage-trading-community-tree-structures/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/cx/customer-data-management/trading-community-foundation/manage-trading-community-tree-structures/current/"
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

# Manage Trading Community Tree Structures Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Trading Community Tree Structures` under `Trading Community Foundation`.

## Setup Task Skill Contract

- task_code: `ORA_HZ_MANAGE_TREE_STRUCTURES`
- task_name: `Manage Trading Community Tree Structures`
- parent_skill_id: `cx.customer-data-management.trading-community-foundation`
- pillar: `CX`
- offering: `Customer Data Management`
- functional_area: `Trading Community Foundation`
- functional_area_code: `ORA_HZ_CDM_FOUNDATION`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Trading Community Tree Structures` under `Trading Community Foundation`.

## Setup Task Metadata

- Task name: `Manage Trading Community Tree Structures`
- Task code: `ORA_HZ_MANAGE_TREE_STRUCTURES`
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

- Offering: `Customer Data Management`
- Functional area / Setup Object: `Trading Community Foundation`
- Setup task name: `Manage Trading Community Tree Structures`
- Setup task code: `ORA_HZ_MANAGE_TREE_STRUCTURES`

## Native FSM Import Contract

Use one retained interactive process for validation, preview, approval, and
submission. The inherited adapter uses Core Data Loader's Task Hook and Run
Book gates, retains the immutable FSM ZIP bytes in memory, accepts ordered
`rules`, `preview`, and matching `approve` commands, and then releases only
this native adapter:

```text
cx.customer-data-management.trading-community-foundation.manage-trading-community-tree-structures.native-fsm-import
```

The adapter verifies one `ASM_SETUP_CSV_METADATA.xml` member with
`ObjectShortName=ORA_HZ_MANAGE_TREE_STRUCTURES`, validates the approved path and
archive hash, then creates exactly one task CSV import process with `TaskCode`,
Base64 `FileContent`, and `SourceTargetDiffOkFlag=Y`. It records the returned
`ProcessId`, polls the process, and downloads the `ProcessLog`.

```bash
python3 pillars/cx/customer-data-management/trading-community-foundation/manage-trading-community-tree-structures/scripts/import_manage_trading_community_tree_structures.py \
  --interactive-session \
  --zip-file <approved-zip> \
  --task-context project/<project_id>/artifacts/shared/runbook/current/task-context.json \
  --sequence <task-sequence> \
  --token-cache auto \
  --output-dir project/<project_id>/artifacts/shared/setup-import/task-level-import/manage-trading-community-tree-structures/
```

Keep that process and stdin open across turns. At `awaiting_task_rules`,
evaluate every returned rule resource against the retained source and send one
`{"command":"rules","ruleResults":[...]}` command. After `rulesAccepted`, send
`{"command":"preview"}` and display the returned Markdown. Following contextual
user approval, send `{"command":"approve","previewId":"<pending-id>"}` to the
same process. A changed ZIP, target, task context, lost process, cancellation,
or mismatched preview ID requires a fresh session and approval. Never persist
or replay an approval envelope.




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

Use the parent functional-area skill `cx.customer-data-management.trading-community-foundation` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
