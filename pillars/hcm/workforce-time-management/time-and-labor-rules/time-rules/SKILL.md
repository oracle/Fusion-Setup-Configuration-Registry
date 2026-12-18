---
skill_id: "hcm.workforce-time-management.time-and-labor-rules.time-rules"
name: "Time Rules Setup Task Guidance"
description: "Provides task-specific setup guidance for Time Rules under the Time and Labor Rules functional area."
layer: "pillar"
pillar: "HCM"
offering: "Workforce Time Management"
functional_area: "Time and Labor Rules"
functional_area_code: "ORA_TIME_AND_LABOR_RULES"
task_code: "ORA_HWM_MANAGE_RULES"
task_name: "Time Rules"
parent_skill_id: "hcm.workforce-time-management.time-and-labor-rules"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM workforce time management pillar team"
version: "0.1.2"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "template_field_contract"
  - "input_output_resolution"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/workforce-time-management/time-and-labor-rules/time-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/workforce-time-management/time-and-labor-rules/time-rules/current/"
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

# Time Rules Setup Task Guidance

## Mandatory Restriction Gate

Before task processing, read [Mandatory Restrictions](ora-resource/ora_design_enforcement.md) and its Restriction Sources. Apply that pre-execution gate to every requested update, field clear and deletion, including direct invocation, prepared-artifact handoff and resumed work. Recheck before preparation and execution when intent, target or evidence changes. Keep the existing graph, release-first order, declared evidence reads and provider approval ownership; passing this gate grants no additional operation or route. Follow its blocked-request disclosure without silently omitting any requested change.

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Time Rules` under `Time and Labor Rules`.

## Setup Task Skill Contract

- task_code: `ORA_HWM_MANAGE_RULES`
- task_name: `Time Rules`
- parent_skill_id: `hcm.workforce-time-management.time-and-labor-rules`
- pillar: `HCM`
- offering: `Time and Labor`
- functional_area: `Time and Labor Rules`
- functional_area_code: `ORA_TIME_AND_LABOR_RULES`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Time Rules` under `Time and Labor Rules`.

## Setup Task Metadata

- Task name: `Time Rules`
- Task code: `ORA_HWM_MANAGE_RULES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

For a Time Rule create or update, treat the prepared Time Rules CSV ZIP as an
FSM setup-data import. Do not require or invent a direct REST create contract:
after the required current Time Rules and Time Rule Templates baseline exports,
prepare the minimal CSV package, validate it through `core.data-loader`, bind
the immutable archive to the required approval preview, and execute only
through `core.data-loader` after explicit approval.

## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`

## Outputs

- `template_field_contract`
- `input_output_resolution`
- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Template-Driven Input and Output Resolution

For non-exact create or explicitly requested update proposals, load
[the compiled task registry](ora-resource/ora_rule_registry.json) and follow its
declared transitions. Read [reference lookups](ora-resource/ora_reference_lookups.md)
for the selected template field contract and candidate evidence,
[input validation](ora-resource/ora_input_validation.md) for field states and
validation, [design enforcement](ora-resource/ora_design_enforcement.md) for
suggestions, clarification and confirmation, [dependency readiness](ora-resource/ora_dependency_readiness.md)
before package generation, and [error handling](ora-resource/ora_error_handling.md)
for blocked outcomes.

Return a `template_field_contract` and `input_output_resolution` containing
supported input/output fields, metadata evidence, suggested values and reasons,
defaults, intentional optional blanks, and confirmed ambiguity decisions bound
to the selected template and policy. Persist these task-local values through
the existing configuration blueprint and skill-run outputs. No package may be
generated with invalid values, unresolved required business fields, or
unconfirmed ambiguous choices. Missing requiredness or default metadata alone
does not block preparation when the selected template supports the confirmed
values; record unavailable metadata without inventing a value. Creation still requires the existing
immutable Data Loader approval preview and approval; confirmation of a
suggestion does not authorize an import.

## Implementation Notes

Use the parent functional-area skill `hcm.workforce-time-management.time-and-labor-rules` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
