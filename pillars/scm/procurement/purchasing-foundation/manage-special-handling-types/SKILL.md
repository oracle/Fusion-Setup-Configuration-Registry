---
skill_id: "scm.procurement.purchasing-foundation.manage-special-handling-types"
name: "Manage Special Handling Types Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Special Handling Types under the Purchasing Foundation functional area."
layer: "pillar"
pillar: "SCM"
offering: "Procurement"
functional_area: "Purchasing Foundation"
functional_area_code: "ORA_PO_PURCHASING_FOUNDATION"
task_code: "ORA_PO_MANAGE_SPECIAL_HANDLING_TYPES"
task_name: "Manage Special Handling Types"
parent_skill_id: "scm.procurement.purchasing-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "REST"
businessObject: "specialHandlingTypes"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "SCM procurement pillar team"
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
    default_location: "project/{project_id}/artifacts/pillars/scm/procurement/purchasing-foundation/manage-special-handling-types/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/scm/procurement/purchasing-foundation/manage-special-handling-types/current/"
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

# Manage Special Handling Types Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Special Handling Types` under `Purchasing Foundation`.

## Setup Task Skill Contract

- task_code: `ORA_PO_MANAGE_SPECIAL_HANDLING_TYPES`
- task_name: `Manage Special Handling Types`
- parent_skill_id: `scm.procurement.purchasing-foundation`
- pillar: `SCM`
- offering: `Procurement`
- functional_area: `Purchasing Foundation`
- functional_area_code: `ORA_PO_PURCHASING_FOUNDATION`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `REST`
- businessObject: `specialHandlingTypes`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Special Handling Types` under `Purchasing Foundation`.

## Setup Task Metadata

- Task name: `Manage Special Handling Types`
- Task code: `ORA_PO_MANAGE_SPECIAL_HANDLING_TYPES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `REST`
- Business Object: `specialHandlingTypes`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader` using specialHandlingTypes as the BusinessObject.

Use this task metadata when invoking those skills:

- Offering: `Procurement`
- Functional area / Setup Object: `Purchasing Foundation`
- Setup task name: `Manage Special Handling Types`
- Setup task code: `ORA_PO_MANAGE_SPECIAL_HANDLING_TYPES`


## Client-Side Input Preparation

Use the task-local resources for basic checks on the supplied business-facing
fields: Special Handling Type, Description, Code, Header Context, Line Context,
and optional Requires Single Supplier. Validate required fields, types, maximum
lengths, batch-local identity uniqueness, and the acceptance-criteria code
prefix rule. On create, default Requires Single Supplier to true only when
omitted; preserve an explicit false. No other client-side defaults are added.

Map the UI label `Code` to the Data Loader attribute
`SpecialHandlingTypeCode` (display label `Special Handling Type Code`). Preserve
the supplied code. When writing Boolean values as text in a workbook or loader
artifact, use lowercase `true` or `false` for every Boolean field; preserve the
value. JSON input uses Boolean literals `true` and `false`, not strings.

Read ora_input_validation.md, ora_design_enforcement.md, ora_defaulting_rules.md,
and ora_error_handling.md in the ora-resource folder through the selected
Data Loader Task Hook workflow. The compiled graph owns the local rule order.
Local completion does not prove that the backend accepts the data.

Refer to [Manage Special Handling Types — Oracle Procurement 26D](https://docs.oracle.com/en/cloud/saas/procurement/26d/oapro/manage-special-handling-types.html)
for product settings and the linked 26D REST reference in the resources for
field limits. Existing-record uniqueness, context validity, remaining defaults,
and lifecycle enforcement remain backend responsibilities.

Continue through core.data-loader for generic metadata/source checks, preview,
approval, execution, verification, and diagnostics. Shared validation retains
its generic artifact/reference scope; Task Hook owns these task-specific rules.

## Download Fusion Data Loader Sample

Use this workflow when `dataloader_import_mode: "REST"` and a Fusion Data Loader sample is needed for the task’s business object.

1. Confirm that `specialHandlingTypes` is the exact registered Data Loader business object.
2. Generate the default editable XLSX sample through `core.data-loader`:

   ```bash
   python3 core/data-loader/scripts/generate_sample_dat.py \
     "specialHandlingTypes" \
     --output-dir "<project-artifact-directory>"
   ```

3. Keep the generated workbooks together:
   - editable sample
   - attribute-details workbook
   - key-fields workbook
4. Review the generated headers and key fields before preparing source data. The operation uses read-only Fusion metadata and does not upload or import data.
5. Use the generated editable workbook as the starting point for the later Data Loader preparation and approval workflow.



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

Use the parent functional-area skill `scm.procurement.purchasing-foundation` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
