---
skill_id: "hcm.performance-management.performance-process-flow"
name: "Performance Process Flow Implementation Guidance"
description: "Provides HCM Performance Management implementation guidance for the Performance Process Flow functional area."
layer: "pillar"
pillar: "HCM"
offering: "Performance Management"
functional_area: "Performance Process Flow"
functional_area_code: "ORA_PERFORMANCE_PROCESS_FLOW"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM performance management pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "performance_process_flow_scope"
  - "performance_process_flow_requirements"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/performance-management/performance-process-flow/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/performance-management/performance-process-flow/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/performance-management/performance-process-flow/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "HRA_MANAGE_PROCESS_FLOW_DEFINITIONS"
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

# Performance Process Flow Implementation Guidance

## Purpose

Provides HCM Performance Management implementation guidance for the Performance Process Flow functional area.

## When to Use

Use this functional-area skill after Performance Management scope is confirmed and the project needs performance process flow setup planning, baseline export, import sequencing, or validation checkpoints.

For every process flow response that mentions an attribute, read and use the exact [Performance Process Flow UI labels](performance-process-flows/references/ui-labels.md). This also applies to informational questions and plain-language prompts. Preserve Worker, Manager, and Participant wording and distinguish task-selection controls from displayed task names.

## Catalog Metadata

- Pillar: `HCM`
- Offering: `Performance Management` (`ORA_PERFORMANCE_MANAGEMENT`)
- Functional area / Setup Object: `Performance Process Flow` (`ORA_PERFORMANCE_PROCESS_FLOW`)

## Setup Tasks

1. [Performance Process Flows](performance-process-flows/SKILL.md) (`HRA_MANAGE_PROCESS_FLOW_DEFINITIONS`)

## Related skills — reference only

This reference identifies the lookup owner; it does not invoke that skill or
authorize lookup creation or changes. Task-local readiness, execution routes,
and approval gates remain authoritative.

| Skill ID (reference only) | Repository-local skill |
| --- | --- |
| `core.fusion-api.apps-common.lookups` | [core.fusion-api.apps-common.lookups](../../../../core/fusion-api/apps-common/lookups/SKILL.md) |

## Inputs

- `implementation_objective`
- `project_context`
- `performance_process_flow_scope`
- `performance_process_flow_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.

Apply the [Performance Management](../SKILL.md) Infer First Intake Policy when interpreting a business requirements document. Carry stated process-flow stages, participants, ratings, approvals, notifications, and review-cycle intent into the plan; ask only for unresolved choices that materially change the requested outcome.

## Post-import verification

After Fusion reports an import as successful, include this clickable verification link in the final result: [Open Performance Process Flows]({restBaseUrl}/fscmUI/redwood/performance/performance-process-flow/process-flow-search). Resolve `{restBaseUrl}` from the active target Fusion environment and remove any trailing slash; never hard-code an environment URL. The link lets the user verify the data and must not be opened automatically or used to imply an import succeeded before Fusion reports success.
