---
skill_id: "hcm.workforce-time-management.time-and-labor-foundation.hcm-groups"
name: "HCM Groups Setup Task Guidance"
description: "Provides task-specific setup guidance for HCM Groups under the Time and Labor Foundation functional area."
layer: "pillar"
pillar: "HCM"
offering: "Workforce Time Management"
functional_area: "Time and Labor Foundation"
functional_area_code: "ORA_TIME_AND_LABOR_FOUNDATION"
task_code: "ORA_HWM_MANAGE_GROUPS"
task_name: "HCM Groups"
parent_skill_id: "hcm.workforce-time-management.time-and-labor-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "REST"
businessObject: "hcmGroups"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM workforce time management pillar team"
version: "0.1.1"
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
  - "shared.baseline-assessment.topology-manager.environment-info"
  - "hcm.workforce-time-management.time-and-labor-common.manage-profile-options"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/workforce-time-management/time-and-labor-foundation/hcm-groups/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/workforce-time-management/time-and-labor-foundation/hcm-groups/current/"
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
    - "27B and later"
side_effects: []
required_privileges: []
---

# HCM Groups Setup Task Guidance

## Mandatory Restriction Gate

Before task processing, read [Mandatory Restrictions](ora-resource/ora_design_enforcement.md) and its Restriction Sources. Apply that pre-execution gate to every requested update, field clear and deletion, including direct invocation, prepared-artifact handoff and resumed work. Recheck before preparation and execution when intent, target or evidence changes. Keep the existing graph, release-first order, declared evidence reads and provider approval ownership; passing this gate grants no additional operation or route. Follow its blocked-request disclosure without silently omitting any requested change.

## Release and Feature Availability Gates

User-directed FSCR support policy, 25 November 2026: the fixed minimum release is **27B**. This is a task execution policy, not a claim of Oracle product introduction or live tenant verification.

Before all HCM Groups task processing, including reads, validation, sample generation, preview, provider handoff and resumed work:

1. Retrieve current `environment_version_details` through `shared.baseline-assessment.topology-manager.environment-info`. Before `27B`, stop with the Unsupported release disclosure. Missing, unavailable, ambiguous or uncomparable current-release evidence blocks continuation; do not infer support from a REST version, shipped release, catalog or prior metadata.
2. At `27B` or later, verify `ORA_HWM_HCM_GROUP_REDWOOD_PAGE_ENABLED` through `hcm.workforce-time-management.time-and-labor-common.manage-profile-options`. Require effective current-user `Enabled`; only when that effective value is unavailable may the exact same option's site-level `Y` be accepted. An explicitly disabled effective value blocks even if the site value is `Y`.
3. Only after both gates pass, enter the existing task workflow. Recheck on resume and whenever the environment, authenticated user or gate evidence changes. The gate-provider reads are the only reads permitted before passing these gates. Keep existing metadata, identity, privilege, restriction and Data Loader approval checks. Do not change profile options or substitute a browser, direct REST or another execution route to bypass a blocker.

See [Reference Lookups](ora-resource/ora_reference_lookups.md) for resolver contracts and [Error Handling](ora-resource/ora_error_handling.md#disclosure-rules) for stop messages. Manual application UI guidance is for the user, not an FSCR fallback route.

## Numeric Local Parent-Child Correlation

For a new group, allocate one unique positive numeric local `GroupId` and repeat
it exactly in every new `includedGroups.GroupId`. Allocate a distinct positive
numeric local `GroupIncludedGroupId` for each new child. These are Data Loader
correlations, not persisted Fusion identities. This authored approach follows
Time Layout Sets and Time Device Event Mapping Sets; no separate proof of
server-side key substitution is required.

Review current registration, create actions, field availability, numeric format,
precision and parent-child structure through `core.data-loader` before preparation.
Validate correlations under [Defaulting Rules](ora-resource/ora_defaulting_rules.md)
and [Input Validation](ora-resource/ora_input_validation.md). Updates retain the
verified persisted parent ID and existing child IDs; only newly added children
receive new local child keys. Referenced Group/Value Set IDs remain the verified
persisted selections. Keep the normal Data Loader validation and approval flow.

## Parent Deletion Usage Gate

Before preparing an entire-group deletion, run `check_hcm_group_time_profile_usage` from [Reference Lookups](ora-resource/ora_reference_lookups.md) after verifying the persisted target. Display every matching Time Profile name and assignment start/end date, including future assignments; any match or unresolved read blocks deletion. A complete no-match result covers Time Profiles only. Retain other dependency restrictions and the existing Data Loader approval workflow.

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `HCM Groups` under `Time and Labor`.

## Setup Task Skill Contract

- task_code: `ORA_HWM_MANAGE_GROUPS`
- task_name: `HCM Groups`
- parent_skill_id: `hcm.workforce-time-management.time-and-labor-foundation`
- pillar: `HCM`
- offering: `Time and Labor`
- functional_area: `Time and Labor`
- functional_area_code: `ORA_TIME_AND_LABOR_FOUNDATION`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `REST`
- businessObject: `hcmGroups`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Download Fusion Data Loader Sample

Run this workflow only after the Release and Feature Availability Gates pass.

Use this workflow when `dataloader_import_mode: "REST"` and a Fusion Data Loader sample is needed for the task’s business object.

1. Confirm that `hcmGroups` is the exact registered Data Loader business object.
2. Generate the default editable XLSX sample through `core.data-loader`:

   ```bash
   python3 core/data-loader/scripts/generate_sample_dat.py \
     "hcmGroups" \
     --output-dir "<project-artifact-directory>"
   ```

3. Keep the generated workbooks together:
   - editable sample
   - attribute-details workbook
   - key-fields workbook
4. Review the generated headers and key fields before preparing source data. The operation uses read-only Fusion metadata and does not upload or import data.
5. Use the generated editable workbook as the starting point for the later Data Loader preparation and approval workflow.

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `HCM Groups` under `Time and Labor`.

## Setup Task Metadata

- Task name: `HCM Groups`
- Task code: `ORA_HWM_MANAGE_GROUPS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `REST`
- Business Object: `hcmGroups`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader` using REST mode and `hcmGroups` as the Business Object.

Use this task metadata when invoking those skills:

- Offering: `Time and Labor`
- Functional area / Setup Object: `Time and Labor`
- Setup task name: `HCM Groups`
- Setup task code: `ORA_HWM_MANAGE_GROUPS`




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

Use the parent functional-area skill `hcm.workforce-time-management.time-and-labor-foundation` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
