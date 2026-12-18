---
skill_id: "erp.project-execution-management.project-management"
name: "Project Management Setup Guidance"
description: "Coordinates the Manage Products and Manage Product Families setup tasks stored in this folder. Their catalog functional area remains Project Execution."
layer: "pillar"
pillar: "ERP"
offering: "Project Execution Management"
functional_area: "Project Execution"
functional_area_code: "ORA_PJT_PROJECT_EXECUTION_FA"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project execution management pillar team"
version: "0.1.0"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-management/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-management/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-management/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "PJT_MANAGE_PRODUCTS"
  - "PJT_MANAGE_PRODUCT_FAMILIES"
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

# Project Management Setup Guidance

## Purpose

Provides ERP Project Execution Management implementation guidance for the Project Execution functional area.

## When to Use

Use this functional-area skill after Project Execution Management scope is confirmed and the project needs project execution setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `ERP`
- Offering: `Project Execution Management` (`PJT_PROJECT_EXECUTION_MGMT`)
- Functional area / Setup Object: `Project Execution` (`ORA_PJT_PROJECT_EXECUTION_FA`)

## Setup Tasks

1. [Manage Products](manage-products/SKILL.md) (`PJT_MANAGE_PRODUCTS`)
2. [Manage Product Families](manage-product-families/SKILL.md) (`PJT_MANAGE_PRODUCT_FAMILIES`)

## Shared Task Boundaries

Use the two task skills above for FSM source preparation and validation, with
imports delegated to core.data-loader and its current Task Hook/approval workflow.
The project-management directory is the requested organizational name; preserve
the exact catalog identities in each manifest.

Products here are PJT requirement-owning products with their applicable product
family; they are not SCM item-master products.

Reuse common PFM reference lookup contracts only where the authority and task
scope match. Keep missing business input, known invalidity, ambiguous identity
and unavailable verification distinct. Unresolved reference coverage remains
visible as pending with dependent checks Not assessed; it does not by itself
stop independent preparation or become invalid customer data.

Product Families setup uses family code and family name. Compare proposed rows
with a fresh populated export for this exact task before preparing the import
candidate. Follow the task skill for duplicate handling and core workflow handoff.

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
