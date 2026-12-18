---
skill_id: "scm.manufacturing-and-supply-chain-materials-management.carriers-and-transit-times.manage-transit-times"
name: "Manage Transit Times Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Transit Times under the Carriers and Transit Times functional area."
layer: "pillar"
pillar: "SCM"
offering: "Manufacturing and Supply Chain Materials Management"
functional_area: "Carriers and Transit Times"
functional_area_code: "ORA_RCS_CARRIERS_TRANSIT_TIMES"
task_code: "WSH_MANAGE_TRANSIT_TIMES"
task_name: "Manage Transit Times"
parent_skill_id: "scm.manufacturing-and-supply-chain-materials-management.carriers-and-transit-times"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "REST"
businessObject: "transitTimes"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "SCM manufacturing and supply chain materials management pillar team"
version: "0.2.0"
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
    default_location: "project/{project_id}/artifacts/pillars/scm/manufacturing-and-supply-chain-materials-management/carriers-and-transit-times/manage-transit-times/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/scm/manufacturing-and-supply-chain-materials-management/carriers-and-transit-times/manage-transit-times/current/"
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
  - "When selected by an authorized project workflow, resolves internal-location names with read-only locationsLov requests before preparing loader source data."
required_privileges:
  - "Access to locationsLov in the selected Fusion environment when resolving internal locations."
---

# Manage Transit Times Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Transit Times` under `Carriers and Transit Times`.

## Setup Task Skill Contract

- task_code: `WSH_MANAGE_TRANSIT_TIMES`
- task_name: `Manage Transit Times`
- parent_skill_id: `scm.manufacturing-and-supply-chain-materials-management.carriers-and-transit-times`
- pillar: `SCM`
- offering: `Manufacturing and Supply Chain Materials Management`
- functional_area: `Carriers and Transit Times`
- functional_area_code: `ORA_RCS_CARRIERS_TRANSIT_TIMES`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `REST`
- businessObject: `transitTimes`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Transit Times` under `Carriers and Transit Times`.

## Setup Task Metadata

- Task name: `Manage Transit Times`
- Task code: `WSH_MANAGE_TRANSIT_TIMES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `REST`
- Business Object: `transitTimes`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader` using transitTimes as the BusinessObject.

Use this task metadata when invoking those skills:

- Offering: `Manufacturing and Supply Chain Materials Management`
- Functional area / Setup Object: `Carriers and Transit Times`
- Setup task name: `Manage Transit Times`
- Setup task code: `WSH_MANAGE_TRANSIT_TIMES`


## Download Fusion Data Loader Sample

Use this workflow when `dataloader_import_mode: "REST"` and a Fusion Data Loader sample is needed for the task’s business object.

1. Confirm that `transitTimes` is the exact registered Data Loader business object.
2. Generate the default editable XLSX sample through `core.data-loader`:

   ```bash
   python3 core/data-loader/scripts/generate_sample_dat.py \
     "transitTimes" \
     --output-dir "<project-artifact-directory>"
   ```

3. Keep the generated workbooks together:
   - editable sample
   - attribute-details workbook
   - key-fields workbook
4. Review the generated headers and key fields before preparing source data. The operation uses read-only Fusion metadata and does not upload or import data.
5. Use the generated editable workbook as the starting point for the later Data Loader preparation and approval workflow.

## Prepare Internal Locations from User Names

For an authorized transit-time preparation request, read
[internal-location resolution](references/internal-location-resolution.md) before
populating a loader workbook. Users may supply the Origin or Destination location
name; they do not need to know IDs, technical location codes or location sets.
For each side whose type is LI, use the shared core REST client to resolve that
name through locationsLov and fill the matching InternalLocationId,
InternalLocationCode and InternalLocationSetName from one verified result.
Do not run this lookup or populate internal-location fields for Z, R or LE sides.
Retain the user-facing Origin/Destination value for object and parent keys.

This is a source-preparation step before core.data-loader captures its immutable
session data. It is not a Task Hook transformation and must not modify a pending
preview. Complete normal loader validation and its fresh preview/approval flow
after resolution. Skill authoring or a sample-only request does not authorize a
live lookup or load; live checks require the selected project workflow.

Confirm that the published internal-location foreign keys use dedicated
InternalLocationCode/InternalLocationSetName inputs instead of the shared
Origin/Destination fields. A shared field can incorrectly trigger the internal
lookup for a Zone or other non-LI side. A name-to-ID lookup in this skill does
not repair that server registration. Stop preparation for submission when this
known applicability defect remains unresolved; do not invent an ID for a non-LI
side or change its type to satisfy the lookup.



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

Use the parent functional-area skill `scm.manufacturing-and-supply-chain-materials-management.carriers-and-transit-times` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
