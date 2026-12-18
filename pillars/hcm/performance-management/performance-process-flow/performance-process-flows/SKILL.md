---
skill_id: "hcm.performance-management.performance-process-flow.performance-process-flows"
name: "Performance Process Flows Setup Task Guidance"
description: "Provides task-specific setup guidance for Performance Process Flows under the Performance Process Flow functional area."
layer: "pillar"
pillar: "HCM"
offering: "Performance Management"
functional_area: "Performance Process Flow"
functional_area_code: "ORA_PERFORMANCE_PROCESS_FLOW"
task_code: "HRA_MANAGE_PROCESS_FLOW_DEFINITIONS"
task_name: "Performance Process Flows"
parent_skill_id: "hcm.performance-management.performance-process-flow"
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
  - "hcm.performance-management.performance-management-common.manage-administrator-profile-values"
  - "hcm.hcm-tool.approval-rules.configure-rules"
  - "hcm.hcm-tool.approval-task.configure-task"
  - "hcm.compensation.workforce-compensation-plan.workforce-compensation-plans"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/performance-management/performance-process-flow/performance-process-flows/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/performance-management/performance-process-flow/performance-process-flows/current/"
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

# Performance Process Flows Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Performance Process Flows` under `Performance Process Flow`.

## Setup Task Skill Contract

- task_code: `HRA_MANAGE_PROCESS_FLOW_DEFINITIONS`
- task_name: `Performance Process Flows`
- parent_skill_id: `hcm.performance-management.performance-process-flow`
- pillar: `HCM`
- offering: `Performance Management`
- functional_area: `Performance Process Flow`
- functional_area_code: `ORA_PERFORMANCE_PROCESS_FLOW`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Performance Process Flows` under `Performance Process Flow`.

Before answering any process flow question that mentions an attribute, read the [Performance Process Flow UI labels](references/ui-labels.md). Use those exact labels in explanations, clarification questions, plans, previews, validation findings, and results, whether the input is a prompt, document, or CSV. Keep native CSV headers, JSON keys, and code identifiers unchanged; pair an identifier with its verified UI label when explaining a technical mapping.

Apply the [Performance Management](../../SKILL.md) Infer First Intake Policy before requesting setup fields. Preserve stated business decisions in the configuration blueprint, use task-declared lookups for reference values, and identify integrations or operating-process requirements as related work rather than as missing process-flow fields.

## Setup Task Metadata

- Task name: `Performance Process Flows`
- Task code: `HRA_MANAGE_PROCESS_FLOW_DEFINITIONS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

### Dependency ownership and resume

Apply [conditional dependency planning](../../performance-guidance-dependencies.md).
When approvals are included, [Configure task](../../../hcm-tool/approval-task/configure-task/SKILL.md)
and [Configure Rules](../../../hcm-tool/approval-rules/configure-rules/SKILL.md)
own approval-management configuration, distinct from process-flow approval flags.
When Workforce Compensation calibration is explicitly enabled by the approved
design, [Workforce Compensation Plans](../../../compensation/workforce-compensation-plan/workforce-compensation-plans/SKILL.md)
owns the selected plan/cycle setup. Its current calibration-specific verification
route is unavailable; do not infer readiness from the profile check or invent a
route. For standalone reusable flow creation, retain consumer deployment checks
as pending handoff work rather than requiring a template or compensation plan.
None of these declarations authorizes setup creation or settings changes.

Resolve existing flow and task-definition references through
[Reference Lookups](ora-resource/ora_reference_lookups.md). A missing or
ambiguous reference blocks the affected operation; it does not authorize a
replacement flow, a new catalog task definition, or a new Performance Role.
Process task-role display names are not Performance Role records.

For applicable feature profiles, invoke Performance Management's
[Manage Administrator Profile Values](../../performance-management-common/manage-administrator-profile-values/SKILL.md)
with the exact profile code, effective-read operation, environment, and project
context. That owner uses the shared core profile provider; do not call it
directly from this task. Require current effective value, target/session,
verification time, and source evidence. Disabled, missing, ambiguous, and
unreadable values are distinct blockers, not permission to clear an explicitly
requested feature or enable a profile silently.

If the user requests changing a prerequisite, pass the exact code, requested
value and scope to that owner. Its preview and approval govern the change;
process-flow approval cannot authorize it. Honor any required re-login, then
repeat the effective read and this task's affected checks before preparing a
fresh process-flow preview. Preserve a successful profile change if the flow
later fails; report partial completion without replaying either operation.

Retain safe offline planning with the owner and unresolved prerequisite named,
but hold the affected import until readiness passes. A missing provider route
is a blocker, not permission to use a browser or another write route. Existing
parent-child flag normalization remains mandatory and is distinct from
silently dropping a requested feature because its profile is unavailable.

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Apply the offering-wide [CSV Import Guidance](../../csv_import_guidance.md)
when preparing an import archive.

Use this task metadata when invoking those skills:

- Offering: `Performance Management`
- Functional area / Setup Object: `Performance Process Flow`
- Setup task name: `Performance Process Flows`
- Setup task code: `HRA_MANAGE_PROCESS_FLOW_DEFINITIONS`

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

Use the parent functional-area skill `hcm.performance-management.performance-process-flow` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Post-import verification

After Fusion reports an import as successful, include this clickable verification link in the final result: [Open Performance Process Flows]({restBaseUrl}/fscmUI/redwood/performance/performance-process-flow/process-flow-search). Resolve `{restBaseUrl}` from the active target Fusion environment and remove any trailing slash; never hard-code an environment URL. The link lets the user verify the data and must not be opened automatically or used to imply an import succeeded before Fusion reports success.
