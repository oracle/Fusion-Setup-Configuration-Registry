---
skill_id: "erp.project-financial-management.burdening"
name: "Burdening Implementation Guidance"
description: "Provides ERP Project Financial Management implementation guidance for the Burdening functional area."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Burdening"
functional_area_code: "PJF_BURDENING"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project financial management pillar team"
version: "0.1.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "burdening_scope"
  - "burdening_requirements"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/burdening/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/burdening/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/burdening/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "PJF_MANAGE_BURDEN_STRUCTURES"
  - "PJF_SUBMIT_PROCESS_TO_BUILD_NEW_ORGANIZATION_BURDEN_MULTIPLIERS"
  - "PJF_MANAGE_BURDEN_TRANSACTION_PROJECT_STATUS_CONTROLS"
  - "PJF_MANAGE_BURDEN_OPTIONS_ON_PROJECT_TYPES"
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

# Burdening Implementation Guidance

## Purpose

Provides ERP Project Financial Management implementation guidance for the Burdening functional area.

## When to Use

Use this functional-area skill after Project Financial Management scope is confirmed and the project needs burdening setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `ERP`
- Offering: `Project Financial Management` (`PJF_PROJ_MNG`)
- Functional area / Setup Object: `Burdening` (`PJF_BURDENING`)

## Setup Tasks

1. [Submit Process to Build New Organization Burden Multipliers](submit-process-to-build-new-organization-burden-multipliers/SKILL.md) (`PJF_SUBMIT_PROCESS_TO_BUILD_NEW_ORGANIZATION_BURDEN_MULTIPLIERS`)

2. [Manage Burden Structures](manage-burden-structures/SKILL.md) (`PJF_MANAGE_BURDEN_STRUCTURES`)
3. [Manage Burden Cost Base Types](manage-burden-cost-base-types/SKILL.md) (`PJF_MANAGE_BURDEN_COST_BASE_TYPES`)
4. [Manage Burden Cost Bases](manage-burden-cost-bases/SKILL.md) (`PJF_MANAGE_BURDEN_COST_BASES`)
5. [Manage Burden Cost Codes](manage-burden-cost-codes/SKILL.md) (`PJF_MANAGE_BURDEN_COST_CODES`)
6. [Manage Burden Schedules](manage-burden-schedules/SKILL.md) (`PJF_MANAGE_BURDEN_SCHEDULES`)
7. [Manage Project Statuses: Burden Transaction Creation Status Control](manage-project-statuses-burden-transaction-creation-status-control/SKILL.md) (`PJF_MANAGE_BURDEN_TRANSACTION_PROJECT_STATUS_CONTROLS`)
8. [Manage Project Types: Burdening Options](manage-project-types-burdening-options/SKILL.md) (`PJF_MANAGE_BURDEN_OPTIONS_ON_PROJECT_TYPES`)

## Inputs

- `implementation_objective`
- `project_context`
- `burdening_scope`
- `burdening_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.
