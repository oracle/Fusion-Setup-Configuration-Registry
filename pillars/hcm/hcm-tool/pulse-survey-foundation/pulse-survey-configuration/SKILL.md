---
skill_id: "hcm.hcm-tool.pulse-survey-foundation.pulse-survey-configuration"
name: "Pulse Survey Configuration Setup Task Guidance"
description: "Provides task-specific setup guidance for Pulse Survey Configuration under the Pulse Survey Foundation functional area."
layer: "pillar"
pillar: "HCM"
offering: "HCM Tool"
functional_area: "Pulse Survey Foundation"
functional_area_code: "CUSTOM_PULSE_SURVEY_FOUNDATION"
task_code: "CUSTOM_PULSE_SURVEY_CONFIGURATION"
task_name: "Pulse Survey Configuration"
parent_skill_id: "hcm.hcm-tool.pulse-survey-foundation"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "HDL"
businessObject: "Checklist"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM hcm tool pillar team"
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
  - "hcm.hcm-tool.questionnaire"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-tool/pulse-survey-foundation/pulse-survey-configuration/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-tool/pulse-survey-foundation/pulse-survey-configuration/current/"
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

# Pulse Survey Configuration Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, import, and validation guidance for `Pulse Survey Configuration` under `Pulse Survey Foundation`.

## Setup Task Skill Contract

- task_code: `CUSTOM_PULSE_SURVEY_CONFIGURATION`
- task_name: `Pulse Survey Configuration`
- parent_skill_id: `hcm.hcm-tool.pulse-survey-foundation`
- pillar: `HCM`
- offering: `HCM Tool`
- functional_area: `Pulse Survey Foundation`
- functional_area_code: `CUSTOM_PULSE_SURVEY_FOUNDATION`
- available_flag: `Y`
- export_import_supported_flag: `N`
- csv_export_import_supported_flag: `N`
- dataloader_import_mode: `HDL`
- businessObject: `Checklist`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, importing, or validating setup data for `Pulse Survey Configuration` under `Pulse Survey Foundation`.

## Setup Task Metadata

- Task name: `Pulse Survey Configuration`
- Task code: `CUSTOM_PULSE_SURVEY_CONFIGURATION`
- Available: `Y`
- Export/import supported: `N`
- CSV export/import supported: `N`
- CSV export/import routing: `not supported`
- Data Loader import mode: `HDL`
- Business Object: `Checklist`

## Questionnaire Selection

1. When creating a survey task, let the user select an existing questionnaire or create a new one. Honor a choice already supplied.
2. For a new questionnaire, follow [Questionnaire](../../questionnaire/SKILL.md) with the same project and target environment, operation `create`, and subscriber `Touchpoints`. That skill owns creation and its approval workflow.
3. Continue with the selected questionnaire once it resolves through `resolve_checklist_task_questionnaire_type`. If creation is incomplete or lookup validation fails, stop before preparing the Checklist source.

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `N`, so CSV export and import are not supported for this task. Use `core.data-loader` to import HDL setup data with the `Checklist` business object. Validate supplied setup artifacts with `shared.validation.setup-data-validator` and validate reference data with `shared.validation.reference-data-validator` when required.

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

Use the parent functional-area skill `hcm.hcm-tool.pulse-survey-foundation` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
