---
skill_id: "hcm.goal-management.goal-plan"
name: "Goal Plan Implementation Guidance"
description: "Provides HCM Goal Management implementation guidance for the Goal Plan functional area."
layer: "pillar"
pillar: "HCM"
offering: "Goal Management"
functional_area: "Goal Plan"
functional_area_code: "ORA_GOAL_PLAN"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM goal management pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "goal_plan_scope"
  - "goal_plan_requirements"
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
  - "hcm.goal-management.goal-management-common.manage-reference-data-sets"
  - "hcm.hcm-tool.approval-rules"
  - "hcm.hcm-tool.profile-management-data-load-migration-and-maintenance"
  - "hcm.hcm-tool.profile-management-content-library-configuration"
  - "hcm.hcm-tool.alert-foundation"
  - "hcm.hcm-tool.questionnaire"
  - "hcm.hcm-tool.person-notes-visibility"
uses_core:
  - "core.fusion-api.apps-common.profile-options"
  - "core.fusion-api.apps-common.lookups"
  - "core.fusion-api.apps-common.value-sets"
  - "core.fusion-api.apps-common.descriptive-flexfields"
  - "core.fusion-api.ess-job-submitter"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/goal-management/goal-plan/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/goal-management/goal-plan/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/goal-management/goal-plan/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "HRG_MANAGE_GOAL_PLANS"
  - "HRG_MANAGE_WORKFORCE_GOALS_DESCRIPTIVE_FLEXFIELD"
  - "HRG_MANAGE_WORKER_GOAL_SETTING_PROFILE_OPTIONS"
  - "HRG_MANAGE_GOALS_VALUE_SETS"
  - "HRG_MANAGE_WORKER_GOAL_SETTING_LOOKUPS"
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

# Goal Plan Implementation Guidance

## Purpose

Provides HCM Goal Management implementation guidance for the Goal Plan functional area.

## When to Use

Use this functional-area skill after Goal Management scope is confirmed and the project needs goal plan setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `HCM`
- Offering: `Goal Management` (`ORA_GOAL_MANAGEMENT`)
- Functional area / Setup Object: `Goal Plan` (`ORA_GOAL_PLAN`)

## Setup Tasks

1. [Goal Plans](goal-plans/SKILL.md) (`HRG_MANAGE_GOAL_PLANS`)
2. [Worker Goal Descriptive Flexfields](worker-goal-descriptive-flexfields/SKILL.md) (`HRG_MANAGE_WORKFORCE_GOALS_DESCRIPTIVE_FLEXFIELD`)
3. [Worker Goal Setting Profile Option Values](worker-goal-setting-profile-option-values/SKILL.md) (`HRG_MANAGE_WORKER_GOAL_SETTING_PROFILE_OPTIONS`)
4. [Goals Value Sets](goals-value-sets/SKILL.md) (`HRG_MANAGE_GOALS_VALUE_SETS`)
5. [Worker Goal Setting Lookups](worker-goal-setting-lookups/SKILL.md) (`HRG_MANAGE_WORKER_GOAL_SETTING_LOOKUPS`)

## Conditional dependency handoffs

Use [Dependent Setup Routing](../goal-management-common/dependent-setup-routing.md)
for the providers below. These are conditional capabilities, not prerequisites
for every goal operation. Select a handoff only for an explicit setup request
or a dependency required by the owning task's current metadata and rules.
Existing lookup and association routes remain with the owning Goal Management
task. Preserve the selected provider's preview, approval, execution and
verification contract; a dependency reference grants no execution authority.

| Dependency | Canonical owner | When to hand off |
| --- | --- | --- |
| Profile options | `core.fusion-api.apps-common.profile-options` | An exact profile option or effective value is requested or required by the owning task; preserve the exact code. |
| Lookups | `core.fusion-api.apps-common.lookups` | A supplied code needs validation or lookup maintenance is explicitly requested; use the owning task's effective-date checks. |
| Value sets | `core.fusion-api.apps-common.value-sets` | An exact foundation value set or child value needs inspection or maintenance; a Target Outcome selector alone does not authorize value-set setup. |
| Descriptive flexfields | `core.fusion-api.apps-common.descriptive-flexfields` | DFF setup is explicitly requested; runtime goal DFF values remain subject to the existing task metadata checks. |
| Reference data sets | `hcm.goal-management.goal-management-common.manage-reference-data-sets` | Resolve the exact set through the existing facade only when needed. It is not an executable Common provider; return `PROVIDER_SKILL_UNAVAILABLE` for unsupported maintenance. |
| ESS | `core.fusion-api.ess-job-submitter` ([provider](../../../../core/fusion-api/ess-job-submitter/SKILL.md)) | An explicit scheduled-process request has an authoritative job definition and parameter contract. Do not infer a job from a Library Goal load; Goal Plan assignment retains its existing ESS handoff. |
| Approval rules | `hcm.hcm-tool.approval-rules` | Approval-rule setup is explicitly requested for a resolved supported process; return to this area after the provider verifies the requested rule change. |
| Profile data migration | `hcm.hcm-tool.profile-management-data-load-migration-and-maintenance` | A separate supported Profile Management data load is requested; Goal Library and Goal Plan native HDL stay with their current owning tasks. |
| Content Library setup | `hcm.hcm-tool.profile-management-content-library-configuration` | Required target-outcome content needs creation or maintenance; resolve existing content first and return verified identifiers to the goal task. |
| Alerts | `hcm.hcm-tool.alert-foundation` | Alert or notification configuration is explicitly requested; the provider must verify support for the requested resource/event. |
| Questionnaires | `hcm.hcm-tool.questionnaire` | A questionnaire for a downstream feedback use case is explicitly requested; do not invent a Goal Plan questionnaire field or association. |
| Notes and feedback visibility | `hcm.hcm-tool.person-notes-visibility` | Notes or feedback visibility setup is explicitly requested; this does not grant worker access or change Goal Management permissions. |

If a provider or requested operation is unavailable, return
`PROVIDER_SKILL_UNAVAILABLE` with the requested operation and resume context.
Do not substitute a direct API, browser action, local loader, or another
provider. Resume the goal task only after fresh verification of the required
dependency. Unsupported optional setup does not block unrelated goal work.

## Related skills — reference only

This reference documents the supplied dependency label for audit coverage.
It does not declare a new execution dependency, register an alias, or
authorize configuration changes. Existing routing and capability limitations
remain authoritative.

| Supplied reference label | Repository-local task or unresolved reference |
| --- | --- |
| `core/fusion-api/apps-common/references/reference-data-sets` | No skill exists at the supplied path. Related local task: [Manage Reference Data Sets](../goal-management-common/manage-reference-data-sets/SKILL.md); equivalence is unconfirmed. |

## Inputs

- `implementation_objective`
- `project_context`
- `goal_plan_scope`
- `goal_plan_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.
