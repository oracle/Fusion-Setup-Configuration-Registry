---
skill_id: "erp.project-financial-management.capital-projects.manage-standard-unit-costs"
name: "Manage Standard Unit Costs Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Standard Unit Costs under the Capital Projects functional area."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Capital Projects"
functional_area_code: "PJC_CAPITAL_PROJECTS"
task_code: "PJC_MANAGE_STANDARD_UNIT_COSTS"
task_name: "Manage Standard Unit Costs"
parent_skill_id: "erp.project-financial-management.capital-projects"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project financial management pillar team"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/capital-projects/manage-standard-unit-costs/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/capital-projects/manage-standard-unit-costs/current/"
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
  - "Records a task proposal or validation findings in the active implementation project."
required_privileges:
  - "Authorized access to any separately routed target setup-data evidence."
---

# Manage Standard Unit Costs Setup Task Guidance

## Purpose

Plan creation of a standard asset unit cost or an explicit amount-only update for a verified book and category pair.

## Setup Task Skill Contract

- task_code: `PJC_MANAGE_STANDARD_UNIT_COSTS`
- task_name: `Manage Standard Unit Costs`
- parent_skill_id: `erp.project-financial-management.capital-projects`
- pillar: `ERP`
- offering: `Project Financial Management`
- functional_area: `Capital Projects`
- functional_area_code: `PJC_CAPITAL_PROJECTS`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Standard Unit Costs` under `Capital Projects`.

## Setup Task Metadata

- Task name: `Manage Standard Unit Costs`
- Task code: `PJC_MANAGE_STANDARD_UNIT_COSTS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `catalog eligible; see workflow for execution scope`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

The catalog identifies FSM as the native import family. This skill provides local proposal and validation guidance for standard unit costs keyed by an asset book and target asset category. Use `shared.setup-export.task-level-export` only when the routed workflow explicitly selects and authorizes an exact target and task export. Use the owning setup-data and reference validators where the active workflow provides the corresponding read or evidence contract.

For a non-production create preview, use the native preparation checks below, then route the exact artifact through `core.data-loader` for Task Hook validation and its immutable preview. Hold this handoff if any prerequisite cannot be verified. Updates, direct REST writes, and other operations lack this create-preview contract. Submission requires the owning workflow's approval of the exact preview.

Use the current target template and ASM. A create preview can carry one absent asset book and category pair. Require the exact book code, target category segment value, target category structure and positive decimal amount. Obtain currency from the book. Verify that the fresh populated task export contains no matching pair and that another exported row confirms the native category segment value for that target structure. Verify the saved pair and preservation through a fresh task export after any later approved load.

Use this task metadata when invoking those skills:

- Offering: `Project Financial Management`
- Functional area / Setup Object: `Capital Projects`
- Setup task name: `Manage Standard Unit Costs`
- Setup task code: `PJC_MANAGE_STANDARD_UNIT_COSTS`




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

Use the parent functional-area skill `erp.project-financial-management.capital-projects` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Runtime Rule Execution

Begin in the active implementation workflow. Read `ora-resource/ora_rule_registry.json` and the task-local Markdown anchors for the selected task and operation. Verify exact task identity, reachable source anchors and registry readiness before evaluating the local proposal graph. Follow the declared transitions and prerequisites. Stop on stale anchors, unresolved prerequisites or unknown outcomes. The graph uses supplied target evidence and declares no external mutation action. Return the exact target, action, verified starting state, proposed values, preserved rows, unresolved checks and next step. Persist sanitized results through the active project workflow.

A greenfield plan can start with no costs for a verified asset book and category. Missing book, ledger, category or category structure belongs to Fixed Assets setup and holds the affected pair. An existing unrelated pair stays untouched. Existing identity changes, delete and cost clearing remain held.

## Example

Plan a cost of 125.50 for DEMO_CORP and EQUIPMENT-LAB using an independently verified target category structure and book currency. Show whether the pair is absent, already matches or needs an amount-only change.
