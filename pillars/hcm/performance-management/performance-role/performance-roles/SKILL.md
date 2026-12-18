---
skill_id: "hcm.performance-management.performance-role.performance-roles"
name: "Performance Roles Setup Task Guidance"
description: "Provides task-specific setup guidance for Performance Roles under the Performance Role functional area."
layer: "pillar"
pillar: "HCM"
offering: "Performance Management"
functional_area: "Performance Role"
functional_area_code: "ORA_PERFORMANCE_ROLE"
task_code: "HRA_MANAGE_PERFORMANCE_ROLES"
task_name: "Performance Roles"
parent_skill_id: "hcm.performance-management.performance-role"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM performance management pillar team"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/performance-management/performance-role/performance-roles/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/performance-management/performance-role/performance-roles/current/"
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

# Performance Roles Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Performance Roles` under `Performance Role`.

## Setup Task Skill Contract

- task_code: `HRA_MANAGE_PERFORMANCE_ROLES`
- task_name: `Performance Roles`
- parent_skill_id: `hcm.performance-management.performance-role`
- pillar: `HCM`
- offering: `Performance Management`
- functional_area: `Performance Role`
- functional_area_code: `ORA_PERFORMANCE_ROLE`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Performance Roles` under `Performance Role`.

Before answering any performance role question that mentions an attribute, read the [Performance Role UI labels](references/ui-labels.md). Use those exact labels in explanations, clarification questions, plans, previews, validation findings, and results, whether the input is a prompt, document, or CSV. Keep native CSV headers, JSON keys, and code identifiers unchanged; pair an identifier with its verified UI label when explaining a technical mapping.

## Setup Task Metadata

- Task name: `Performance Roles`
- Task code: `HRA_MANAGE_PERFORMANCE_ROLES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

### Dependency ownership

This task owns Performance Role definitions. An existing-role request is a
reference dependency: resolve the exact name/ID and current state through
[Reference Lookups](ora-resource/ora_reference_lookups.md), then apply the
requested operation's authorization and in-use restrictions. Missing or
ambiguous lookup results never turn an update, delete, or reuse request into
a create request.

When a consuming task explicitly requests a new role, use this task's normal
validation and approved Data Loader workflow. Preserve the requested role
type, manager relationship, dates and environment; do not invent a WORKER
role. Return the verified role reference and outcome to the consumer, which
owns its own association and approval. A completed role load does not prove
that a template association has been made. If the consumer fails, preserve the
role and report partial completion without recreating or deleting it.

Permission to manage a Performance Role is a caller prerequisite, not a
request to provision security roles or worker/manager assignments. No
profile-option or external configuration dependency is declared for this
task. Do not add unrelated setup or a feature-enablement workflow. Stop on
missing privileges or an unsupported readback route rather than substituting
a browser or treating loader acceptance as verified completion.

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Apply the offering-wide [CSV Import Guidance](../../csv_import_guidance.md)
when preparing an import archive.

Use this task metadata when invoking those skills:

- Offering: `Performance Management`
- Functional area / Setup Object: `Performance Role`
- Setup task name: `Performance Roles`
- Setup task code: `HRA_MANAGE_PERFORMANCE_ROLES`

## CSV Export Result Summary

After a successful export, inspect every `*.csv` member in the downloaded ZIP
or extracted folder. Count data rows only, excluding the header row, and exclude
non-CSV files. Include this in the final response with comma-formatted counts:

The ZIP contains **<total> total data records** across its CSV files.

| File | Records |
| --- | ---: |
| `<CSV filename>` | `<data-row count>` |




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

Use the parent functional-area skill `hcm.performance-management.performance-role` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Post-import verification

After Fusion reports an import as successful, include this clickable verification link in the final result: [Open Performance Roles]({restBaseUrl}/fscmUI/redwood/performance/performance-roles/roles-search). Resolve `{restBaseUrl}` from the active target Fusion environment and remove any trailing slash; never hard-code an environment URL. The link lets the user verify the data and must not be opened automatically or used to imply an import succeeded before Fusion reports success.
