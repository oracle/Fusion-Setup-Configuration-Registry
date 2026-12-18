---
skill_id: "hcm.workforce-time-management.wfm-processes"
name: "WFM Processes Implementation Guidance"
description: "Provides HCM Workforce Time Management implementation guidance for the WFM Processes functional area."
layer: "pillar"
pillar: "HCM"
offering: "Workforce Time Management"
functional_area: "WFM Processes"
functional_area_code: "ORA_WFM_PROCESSES"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM workforce time management pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "wfm_processes_scope"
  - "wfm_processes_requirements"
outputs:
  - "functional_area_setup_plan"
  - "configuration_guidance"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.implementation-planning.offering-task-map-builder"
  - "shared.implementation-planning.task-dependency-resolver"
  - "shared.setup-export.functional-area-export"
uses_core:
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
  - "core.diagnostics.role-access-check"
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
  - "design_decisions"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "setup_task_sequence"
    default_location: "project/{project_id}/artifacts/pillars/hcm/workforce-time-management/wfm-processes/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/workforce-time-management/wfm-processes/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/workforce-time-management/wfm-processes/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "ORA_HWM_GENERATE_DATA_DICTIONARY_TIME_ATTRIBUTES"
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

# WFM Processes Implementation Guidance

## Mandatory Restriction Routing Gate

Before routing an update, field clear or deletion, load the selected task's Mandatory Restriction Gate and design-enforcement resource at `{child}/ora-resource/ora_design_enforcement.md#mandatory-restrictions`, using the selected task folder in place of {child}. Preserve that task's operation and field restrictions through preparation, provider handoff and resume. A user waiver, Data Loader waiver or readiness override cannot enlarge its permissions. If the applicable restriction or permission cannot be established, report the specific blocker and supported next action; do not substitute another task or route. Keep all requested changes visible and retain existing provider approval ownership.

## Purpose

Provides HCM Time and Labor implementation guidance for the WFM Processes functional area.

## When to Use

Use this functional-area skill after Time and Labor scope is confirmed and the project needs wfm processes setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `HCM`
- Offering: `Workforce Time Management` (`ORA_WORKFORCE_TIME_MANAGEMENT`)
- Functional area / Setup Object: `WFM Processes` (`ORA_WFM_PROCESSES`)

## Setup Tasks

1. [Generate Data Dictionary Time Attributes](generate-data-dictionary-time-attributes/SKILL.md) (`ORA_HWM_GENERATE_DATA_DICTIONARY_TIME_ATTRIBUTES`)

## Inputs

- `implementation_objective`
- `project_context`
- `wfm_processes_scope`
- `wfm_processes_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.
