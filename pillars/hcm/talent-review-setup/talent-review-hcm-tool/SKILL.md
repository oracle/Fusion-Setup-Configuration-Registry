---
skill_id: "hcm.talent-review-setup.talent-review-hcm-tool"
name: "Talent Review HCM Tool Implementation Guidance"
description: "Routes Talent Review notification inspection and enabled-state changes to the dedicated HRR notification workflow."
layer: "pillar"
pillar: "HCM"
offering: "Talent Review Setup"
functional_area: "Talent Review HCM Tool"
functional_area_code: "ORA_TALENT_REVIEW_HCM_TOOL"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM talent review setup pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "talent_review_hcm_tool_scope"
  - "talent_review_hcm_tool_requirements"
outputs:
  - "functional_area_setup_plan"
  - "configuration_guidance"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.implementation-planning.offering-task-map-builder"
  - "shared.implementation-planning.task-dependency-resolver"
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
  - "design_decisions"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "setup_task_sequence"
    default_location: "project/{project_id}/artifacts/pillars/hcm/talent-review-setup/talent-review-hcm-tool/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/talent-review-setup/talent-review-hcm-tool/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/talent-review-setup/talent-review-hcm-tool/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "HRT_MANAGE_TALENT_NOTIFICATIONS"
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

# Talent Review HCM Tool Implementation Guidance

## Purpose

Routes Talent Review notification inspection and enabled-state changes to the
[dedicated Talent Notifications skill](talent-notifications/SKILL.md).

## When to Use

Use this functional-area skill when the confirmed Talent Review scope requires
notification inspection or enablement/disablement, including meeting-scheduled
and meeting-content submission notifications. The child skill resolves exact
notifications from the validated target export; names here are routing cues.

## Catalog Metadata

- Pillar: `HCM`
- Offering: `Talent Review Setup` (`ORA_TALENT_REVIEW_SETUP`)
- Functional area / Setup Object: `Talent Review HCM Tool` (`ORA_TALENT_REVIEW_HCM_TOOL`)

## Setup Tasks

1. [Talent Notifications](talent-notifications/SKILL.md) (`HRT_MANAGE_TALENT_NOTIFICATIONS`)

Only Talent Notifications is restored in this functional area. Do not select or
restore other deleted setup-task skills through this route.

## Inputs

- `implementation_objective`
- `project_context`
- `talent_review_hcm_tool_scope`
- `talent_review_hcm_tool_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Delegate notification planning, export, selection, import and readback to the
Talent Notifications child skill and its declared core/shared services. This
parent performs no external operations. Track token usage for any generated
project artifact or skill-run record using the manifest policy.

## Dependency Provider Routing

Read [Talent Review dependency routing](../dependent-setup-routing.md). Talent
Notifications owns the local `ProductCode=HRR` FSM workflow; do not delegate to
the Profile Management notification skill. Preserve the child's preflight,
approval, import and independent readback requirements.
