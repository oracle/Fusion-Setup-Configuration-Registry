---
skill_id: "hcm.global-payroll.payroll-events-and-retroactivity"
name: "Payroll Events and Retroactivity Implementation Guidance"
description: "Provides HCM Global Payroll implementation guidance for the Payroll Events and Retroactivity functional area."
layer: "pillar"
pillar: "HCM"
offering: "Global Payroll"
functional_area: "Payroll Events and Retroactivity"
functional_area_code: "ORA_PAYROLL_EVENTS_AND_RETROACTIVITY"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM global payroll pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "payroll_events_and_retroactivity_scope"
  - "payroll_events_and_retroactivity_requirements"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-events-and-retroactivity/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-events-and-retroactivity/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-events-and-retroactivity/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "CUSTOM_EVENT_GROUP"
  - "CUSTOM_EVENT_ACTION"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "11.13.27.01.0 or later"
side_effects: []
required_privileges: []
---

# Payroll Events and Retroactivity Implementation Guidance

## Purpose

Provides HCM Payroll implementation guidance for the Payroll Events and Retroactivity functional area.

## When to Use

Use this functional-area skill after Payroll scope is confirmed and the project needs payroll events and retroactivity setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `HCM`
- Offering: `Global Payroll` (`ORA_GLOBAL_PAYROLL`)
- Functional area / Setup Object: `Payroll Events and Retroactivity` (`ORA_PAYROLL_EVENTS_AND_RETROACTIVITY`)

## Minimum Release Availability

Every task in this functional area requires the exact target environment's
current release to be **11.13.27.01.0 or later**, inclusive. Before any task-specific
operation, route through the selected nested task's Minimum Release Availability
gate and compiled release lookup/check nodes. This applies to both tasks
listed below, including functional-area requests, event and reference reads,
metadata, sample generation, export, validation, preparation, preview, and import.

A verified lower release makes the tasks unavailable. Missing, invalid, or failed
release verification blocks execution. Do not bypass a task's gate through
functional-area export, another route, or a registry-readiness override.
Only release-discovery preflight may run before eligibility passes.
Informational help may explain availability without executing the tasks.
This controls FSCR availability and does not change Fusion server-side API permissions.

## Setup Tasks

1. [Event Group](event-group/SKILL.md) (`CUSTOM_EVENT_GROUP`)
2. [Event Action](event-action/SKILL.md) (`CUSTOM_EVENT_ACTION`)

## Inputs

- `implementation_objective`
- `project_context`
- `payroll_events_and_retroactivity_scope`
- `payroll_events_and_retroactivity_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.
