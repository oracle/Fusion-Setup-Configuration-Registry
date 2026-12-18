---
skill_id: "hcm.workforce-time-management.time-clock-device.time-device-export-data"
name: "Time Device Export Data Setup Task Guidance"
description: "Provides task-specific setup guidance for Time Device Export Data under the Time Clock Device functional area."
layer: "pillar"
pillar: "HCM"
offering: "Workforce Time Management"
functional_area: "Time Clock Device"
functional_area_code: "ORA_TIME_CLOCK_DEVICE"
task_code: "ORA_HWM_MANAGE_TIME_DEVICE_EXPORT_DATA"
task_name: "Time Device Export Data"
parent_skill_id: "hcm.workforce-time-management.time-clock-device"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "REST"
businessObject: "timeDeviceExportDataDefinitions"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM workforce time management pillar team"
version: "0.1.3"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/workforce-time-management/time-clock-device/time-device-export-data/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/workforce-time-management/time-clock-device/time-device-export-data/current/"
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

# Time Device Export Data Setup Task Guidance

## Mandatory Restriction Gate

Before task processing, read [Mandatory Restrictions](ora-resource/ora_design_enforcement.md) and its Restriction Sources. Apply that pre-execution gate to every requested update, field clear and deletion, including direct invocation, prepared-artifact handoff and resumed work. Recheck before preparation and execution when intent, target or evidence changes. Keep the existing graph, release-first order, declared evidence reads and provider approval ownership; passing this gate grants no additional operation or route. Follow its blocked-request disclosure without silently omitting any requested change.

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Time Device Export Data` under `Time Clock Device`.

## Setup Task Skill Contract

- task_code: `ORA_HWM_MANAGE_TIME_DEVICE_EXPORT_DATA`
- task_name: `Time Device Export Data`
- parent_skill_id: `hcm.workforce-time-management.time-clock-device`
- pillar: `HCM`
- offering: `Time and Labor`
- functional_area: `Time Clock Device`
- functional_area_code: `ORA_TIME_CLOCK_DEVICE`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `REST`
- businessObject: `timeDeviceExportDataDefinitions`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Download Fusion Data Loader Sample

Use this workflow when `dataloader_import_mode: "REST"` and a Fusion Data Loader sample is needed for the task’s business object.

1. Confirm that `timeDeviceExportDataDefinitions` is the exact registered Data Loader business object.
2. Generate the default editable XLSX sample through `core.data-loader`:

   ```bash
   python3 core/data-loader/scripts/generate_sample_dat.py \
     "timeDeviceExportDataDefinitions" \
     --output-dir "<project-artifact-directory>"
   ```

3. Keep the generated workbooks together:
   - editable sample
   - attribute-details workbook
   - key-fields workbook
4. Review the generated headers and key fields before preparing source data. The operation uses read-only Fusion metadata and does not upload or import data.
5. Use the generated editable workbook as the starting point for the later Data Loader preparation and approval workflow.

## Usage

### Boolean values

Use `true`/`false` for the five export-selection business flags in prepared data
and user-facing summaries. Use native Booleans in JSON and lowercase text in
plain-text workbook/loader cells; omitted optional flags remain omitted. Follow
[the Boolean Value Contract](ora-resource/ora_input_validation.md#boolean-value-contract)
and cancel/revalidate any pending load whose captured values use an older
representation.

### Populated create preparation gate

For Create or Update, follow the creation intake and required Start
Date rules in [input validation](ora-resource/ora_input_validation.md). A valid
Name and explicit Start Date are required; period and batch values must be
positive whole numbers. Never infer a Start Date.

Before generating a populated workbook or preparing a create payload, complete
the preparation gate in
[design enforcement](ora-resource/ora_design_enforcement.md#populated-create-preparation-gate).
The full paginated duplicate check follows
[reference lookups](ora-resource/ora_reference_lookups.md): exact Name, partial
Name, then every supplied non-Name business attribute together. Display all
matches and obtain the user's use-existing/create-new choice before continuing.
Do not treat sample-generation intent as that duplicate choice.

Resolve this task's rule plan and follow its declared transitions. The
`create-none` and `create-new-confirmed` search outcomes must pass
`TDEDEXPORT_PREPARATION_GATE` before
defaulting, populated workbook generation, or provider handoff. Missing search
evidence, incomplete pagination, undisclosed matches, or a pending duplicate
choice stop preparation. An unpopulated schema template does not satisfy this
gate. Revalidate and repeat the search if proposed values or environment change.

Use the same reuse/create decision pattern as Time Device Event Mappings:
`create-match` pauses for a duplicate choice; `create-use-existing` returns one
verified definition and ends the create path; `create-new-confirmed` continues
new-record preparation. Search-only and read-only reuse do not require create
fields or trigger an update. See
[operation-specific outcomes](ora-resource/ora_reference_lookups.md#search-reuse-and-create-outcomes).

This is a rules-and-guidance workflow gate within Workforce Time Management.
It adds no executable scripts and changes no shared core service. The selected
Data Loader provider still owns subsequent validation and live-load approval.

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Time Device Export Data` under `Time Clock Device`.

## Setup Task Metadata

- Task name: `Time Device Export Data`
- Task code: `ORA_HWM_MANAGE_TIME_DEVICE_EXPORT_DATA`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `REST`
- Business Object: `timeDeviceExportDataDefinitions`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Time and Labor`
- Functional area / Setup Object: `Time Clock Device`
- Setup task name: `Time Device Export Data`
- Setup task code: `ORA_HWM_MANAGE_TIME_DEVICE_EXPORT_DATA`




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

Use the parent functional-area skill `hcm.workforce-time-management.time-clock-device` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
