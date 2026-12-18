---
skill_id: "hcm.hcm-tool.pulse-survey-foundation"
name: "Pulse Survey Foundation Implementation Guidance"
description: "Provides HCM HCM Tool implementation guidance for the Pulse Survey Foundation functional area."
layer: "pillar"
pillar: "HCM"
offering: "HCM Tool"
functional_area: "Pulse Survey Foundation"
functional_area_code: "CUSTOM_PULSE_SURVEY_FOUNDATION"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM hcm tool pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "pulse_survey_foundation_scope"
  - "pulse_survey_foundation_requirements"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-tool/pulse-survey-foundation/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-tool/pulse-survey-foundation/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-tool/pulse-survey-foundation/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "CUSTOM_PULSE_SURVEY_CONFIGURATION"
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

# Pulse Survey Foundation Implementation Guidance

## Purpose

Provides HCM HCM Tool implementation guidance for the Pulse Survey Foundation functional area.

## When to Use

Use this functional-area skill after HCM Tool scope is confirmed and the project needs pulse survey foundation setup planning, HDL import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `HCM`
- Offering: `HCM Tool` (`CUSTOM_HCM_TOOL`)
- Functional area / Setup Object: `Pulse Survey Foundation` (`CUSTOM_PULSE_SURVEY_FOUNDATION`)

## Setup Tasks

1. [Pulse Survey Configuration](pulse-survey-configuration/SKILL.md) (`CUSTOM_PULSE_SURVEY_CONFIGURATION`)

The task catalog does not declare FSM export/import or CSV support for this custom task. The nested skill selects HDL for setup-data import and requires confirmation of a supported target HDL business object before an import artifact is prepared. Keep any REST business-object assessment as a checklist until a separately approved route is established.

## Inputs

- `implementation_objective`
- `project_context`
- `pulse_survey_foundation_scope`
- `pulse_survey_foundation_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.
