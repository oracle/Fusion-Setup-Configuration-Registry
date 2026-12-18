---
skill_id: "hcm.goal-management.review-period"
name: "Review Period Implementation Guidance"
description: "Provides HCM Goal Management implementation guidance for the Review Period functional area."
layer: "pillar"
pillar: "HCM"
offering: "Goal Management"
functional_area: "Review Period"
functional_area_code: "ORA_REVIEW_PERIOD"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM goal management pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "review_period_scope"
  - "review_period_requirements"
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
uses_core:
  - "core.fusion-api.apps-common.profile-options"
  - "core.fusion-api.apps-common.lookups"
  - "core.fusion-api.apps-common.value-sets"
  - "core.fusion-api.apps-common.descriptive-flexfields"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/goal-management/review-period/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/goal-management/review-period/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/goal-management/review-period/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "ORA_HRG_MANAGE_REVIEW_PERIODS"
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

# Review Period Implementation Guidance

## Purpose

Provides HCM Goal Management implementation guidance for the Review Period functional area.

## When to Use

Use this functional-area skill after Goal Management scope is confirmed and the project needs review period setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `HCM`
- Offering: `Goal Management` (`ORA_GOAL_MANAGEMENT`)
- Functional area / Setup Object: `Review Period` (`ORA_REVIEW_PERIOD`)

## Setup Tasks

1. [Review Periods](review-periods/SKILL.md) (`ORA_HRG_MANAGE_REVIEW_PERIODS`)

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
- `review_period_scope`
- `review_period_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.
