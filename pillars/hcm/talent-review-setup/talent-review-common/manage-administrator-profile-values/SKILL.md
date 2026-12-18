---
skill_id: "hcm.talent-review-setup.talent-review-common.manage-administrator-profile-values"
name: "Manage Administrator Profile Values Setup Task Guidance"
description: "Routes Manage Administrator Profile Values requests from the Talent Review taxonomy to the owning provider, preserving its supported operations and approval workflow."
layer: "pillar"
pillar: "HCM"
offering: "Talent Review Setup"
functional_area: "Talent Review Common"
functional_area_code: "ORA_TALENT_REVIEW_COMMON"
task_code: "FND_MANAGE_ADMINISTRATOR_PROFILE_VALUES"
task_name: "Manage Administrator Profile Values"
parent_skill_id: "hcm.talent-review-setup.talent-review-common"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM talent review setup pillar team"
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
  - "core.fusion-api.apps-common.profile-options"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/talent-review-setup/talent-review-common/manage-administrator-profile-values/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/talent-review-setup/talent-review-common/manage-administrator-profile-values/current/"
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

# Manage Administrator Profile Values Setup Task Guidance

## Purpose

Preserve the Talent Review catalog identity for `Manage Administrator Profile Values` and delegate dependency guidance, reads, and requested maintenance through the provider below.

## Setup Task Skill Contract

- task_code: `FND_MANAGE_ADMINISTRATOR_PROFILE_VALUES`
- task_name: `Manage Administrator Profile Values`
- parent_skill_id: `hcm.talent-review-setup.talent-review-common`
- pillar: `HCM`
- offering: `Talent Review Setup`
- functional_area: `Talent Review Common`
- functional_area_code: `ORA_TALENT_REVIEW_COMMON`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this alias when Talent Review scope includes `Manage Administrator Profile Values`. Read [dependency routing](../../dependent-setup-routing.md) before selecting an operation; taxonomy membership alone does not require this dependency.

## Setup Task Metadata

- Task name: `Manage Administrator Profile Values`
- Task code: `FND_MANAGE_ADMINISTRATOR_PROFILE_VALUES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## Provider Delegation Workflow

Read and invoke the [owning skill](../../../../../core/fusion-api/apps-common/profile-options/SKILL.md) (`core.fusion-api.apps-common.profile-options`) with the unchanged business request, selected project, target environment, requested operation, and supplied artifacts. Follow its entry prerequisites, supported operations, resource rules, and approval contract.

For an existing dependency needed by Talent Review, use only the provider's declared read or lookup workflow. For maintenance, invoke an independent provider route; the provider selects export, REST, HDL, FSM, or review-only behavior. This alias does not construct packages or invoke Data Loader directly. Preserve the provider's task identity and execution context; use the Talent Review task identity only as provenance.

Pass exact profile code, value, level, and scope for target validation. Do not infer site-level values or convert Yes/No without the provider's value contract.

The export/import flags and `dataloader_import_mode` above preserve generated catalog metadata; they do not select an executable route for this alias.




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

Use the parent functional-area skill `hcm.talent-review-setup.talent-review-common` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
