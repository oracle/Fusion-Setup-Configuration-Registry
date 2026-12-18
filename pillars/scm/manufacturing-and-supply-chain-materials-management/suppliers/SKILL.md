---
skill_id: "scm.manufacturing-and-supply-chain-materials-management.suppliers"
name: "Suppliers Implementation Guidance"
description: "Lists and routes manual setup tasks for Suppliers in Manufacturing and Supply Chain Materials Management."
layer: "pillar"
pillar: "SCM"
offering: "Manufacturing and Supply Chain Materials Management"
functional_area: "Suppliers"
functional_area_code: "ORA_EGP_SUPPLIERS"
type: "planning"
execution_mode: "assisted"
owner_team: "SCM manufacturing and supply chain materials management pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "suppliers_scope"
  - "suppliers_requirements"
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
    default_location: "project/{project_id}/artifacts/pillars/scm/manufacturing-and-supply-chain-materials-management/suppliers/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/scm/manufacturing-and-supply-chain-materials-management/suppliers/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/scm/manufacturing-and-supply-chain-materials-management/suppliers/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "ORA_RCS_MANAGE_SUPPLIER"
  - "INV_MANAGE_TASK_CONFIGURATIONS"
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

# Suppliers Implementation Guidance

## Purpose

Lists and routes manual setup tasks for Suppliers in Manufacturing and Supply Chain Materials Management.

## When to Use

Use this functional-area skill to scope manual supplier setup and SCM workflow configuration in Manufacturing and Supply Chain Materials Management.

## Catalog Metadata

- Pillar: `SCM`
- Offering: `Manufacturing and Supply Chain Materials Management` (`ORA_MANUFACTURING_AND_SUPPLY_C`)
- Functional area / Setup Object: `Suppliers` (`ORA_EGP_SUPPLIERS`)

## Setup Tasks

Both tasks are manual. Select the task that matches the approved scope. The
numbering follows the offering catalog.

1. [Manage Intercompany and Contract Manufacturing Suppliers](manage-intercompany-and-contract-manufacturing-suppliers/SKILL.md) (`ORA_RCS_MANAGE_SUPPLIER`)
2. [Manage Task Configurations for Supply Chain Management](manage-task-configurations-for-supply-chain-management/SKILL.md) (`INV_MANAGE_TASK_CONFIGURATIONS`)

## Inputs

- `implementation_objective`
- `project_context`
- `suppliers_scope`
- `suppliers_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the linked task skill for implementation steps and validation evidence.
Track token usage for any project artifact or skill-run record using the
manifest policy. The SCM pillar development leads review changes to this
functional-area skill and its task guidance.
