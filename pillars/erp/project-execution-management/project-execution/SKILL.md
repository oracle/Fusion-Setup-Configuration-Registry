---
skill_id: "erp.project-execution-management.project-execution"
name: "Project Execution Implementation Guidance"
description: "Provides ERP Project Execution Management implementation guidance for the Project Execution functional area."
layer: "pillar"
pillar: "ERP"
offering: "Project Execution Management"
functional_area: "Project Execution"
functional_area_code: "ORA_PJT_PROJECT_EXECUTION_FA"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project execution management pillar team"
version: "0.1.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "project_execution_scope"
  - "project_execution_requirements"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-execution/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-execution/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-execution/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "ORA_PJT_MANAGE_PROJECT_DESCR_FLEX"
  - "ORA_PJT_MANAGE_APPLICATIONS_CORE_ATTACHMENT_CATEGORIES"
  - "ORA_PJT_MANAGE_APPLCORE_MESSAGES"
  - "ORA_PJT_MANAGE_VALUE_SETS"
  - "ORA_PJT_MANAGE_TASK_DESCR_FLEX"
  - "PJE_MANAGE_DELIVERABLE_TYPES"
  - "PJT_MANAGE_SPRINTS"
  - "PJE_MANAGE_ISSUE_TYPES"
  - "PJT_MANAGE_RELEASES"
  - "PJT_MANAGE_MILESTONES"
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

# Project Execution Implementation Guidance

## Purpose

Provides ERP Project Execution Management implementation guidance for the Project Execution functional area.

## When to Use

Use this functional-area skill after Project Execution Management scope is confirmed and the project needs project execution setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `ERP`
- Offering: `Project Execution Management` (`PJT_PROJECT_EXECUTION_MGMT`)
- Functional area / Setup Object: `Project Execution` (`ORA_PJT_PROJECT_EXECUTION_FA`)

## Setup Tasks

1. [Manage Project Descriptive Flexfields](manage-project-descriptive-flexfields/SKILL.md) (`ORA_PJT_MANAGE_PROJECT_DESCR_FLEX`)
2. [Manage Project Management Attachment Categories](manage-project-management-attachment-categories/SKILL.md) (`ORA_PJT_MANAGE_APPLICATIONS_CORE_ATTACHMENT_CATEGORIES`)
3. [Manage Project Management Messages](manage-project-management-messages/SKILL.md) (`ORA_PJT_MANAGE_APPLCORE_MESSAGES`)
4. [Manage Project Management Value Sets](manage-project-management-value-sets/SKILL.md) (`ORA_PJT_MANAGE_VALUE_SETS`)
5. [Manage Project Task Descriptive Flexfields](manage-project-task-descriptive-flexfields/SKILL.md) (`ORA_PJT_MANAGE_TASK_DESCR_FLEX`)
6. [Manage Deliverable Types](manage-deliverable-types/SKILL.md) (`PJE_MANAGE_DELIVERABLE_TYPES`)
7. [Manage Sprints](manage-sprints/SKILL.md) (`PJT_MANAGE_SPRINTS`)
8. [Manage Issue Types](manage-issue-types/SKILL.md) (`PJE_MANAGE_ISSUE_TYPES`)
9. [Manage Releases](manage-releases/SKILL.md) (`PJT_MANAGE_RELEASES`)
10. [Manage Milestones](manage-milestones/SKILL.md) (`PJT_MANAGE_MILESTONES`)

## Inputs

- `implementation_objective`
- `project_context`
- `project_execution_scope`
- `project_execution_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.
