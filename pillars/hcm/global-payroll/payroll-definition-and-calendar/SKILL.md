---
skill_id: "hcm.global-payroll.payroll-definition-and-calendar"
name: "Payroll Definition and Calendar Implementation Guidance"
description: "Provides HCM Global Payroll implementation guidance for the Payroll Definition and Calendar functional area."
layer: "pillar"
pillar: "HCM"
offering: "Global Payroll"
functional_area: "Payroll Definition and Calendar"
functional_area_code: "ORA_PAYROLL_DEFINITION_AND_CALENDAR"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM global payroll pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "payroll_definition_and_calendar_scope"
  - "payroll_definition_and_calendar_requirements"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-definition-and-calendar/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-definition-and-calendar/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-definition-and-calendar/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "PAY_MANAGE_CONSOLIDATION_SETS"
  - "PAY_MANAGE_PAYROLL_DEFINITIONS"
  - "PAY_MANAGE_TIME_DEFINITIONS"
  - "ORA_PAYROLL_RUN_TYPES"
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

# Payroll Definition and Calendar Implementation Guidance

## Purpose

Provides HCM Payroll implementation guidance for the Payroll Definition and Calendar functional area.

## When to Use

Use this functional-area skill after Payroll scope is confirmed and the project needs payroll definition and calendar setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `HCM`
- Offering: `Global Payroll` (`ORA_GLOBAL_PAYROLL`)
- Functional area / Setup Object: `Payroll Definition and Calendar` (`ORA_PAYROLL_DEFINITION_AND_CALENDAR`)

## Setup Tasks

1. [Consolidation Groups](consolidation-groups/SKILL.md) (`PAY_MANAGE_CONSOLIDATION_SETS`)
2. [Payroll Definitions](payroll-definitions/SKILL.md) (`PAY_MANAGE_PAYROLL_DEFINITIONS`)
3. [Time Definitions](time-definitions/SKILL.md) (`PAY_MANAGE_TIME_DEFINITIONS`)
4. [Run Types](run-types/SKILL.md) (`ORA_PAYROLL_RUN_TYPES`)

## Inputs

- `implementation_objective`
- `project_context`
- `payroll_definition_and_calendar_scope`
- `payroll_definition_and_calendar_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.
