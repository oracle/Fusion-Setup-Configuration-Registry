---
skill_id: "hcm.talent-review-setup.talent-review-potential-assessment"
name: "Talent Review Potential Assessment Implementation Guidance"
description: "Provides HCM Talent Review Setup implementation guidance for the Talent Review Potential Assessment functional area."
layer: "pillar"
pillar: "HCM"
offering: "Talent Review Setup"
functional_area: "Talent Review Potential Assessment"
functional_area_code: "ORA_TALENT_REVIEW_POTENTIAL_ASSESSMENT"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM talent review setup pillar team"
version: "0.3.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "talent_review_potential_assessment_scope"
  - "talent_review_potential_assessment_requirements"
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
  - "hcm.hcm-tool.questionnaire.questionnaires"
  - "core.data-loader"
  - "hcm.hcm-tool.questionnaire"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/talent-review-setup/talent-review-potential-assessment/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/talent-review-setup/talent-review-potential-assessment/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/talent-review-setup/talent-review-potential-assessment/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "ORA_HRR_MANAGE_POTENTIAL_ASSESSMENT"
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

# Talent Review Potential Assessment Implementation Guidance

## Purpose

Provides HCM Talent Review Setup implementation guidance for the Talent Review Potential Assessment functional area.

## When to Use

Use this functional-area skill after Talent Review Setup scope is confirmed and the project needs talent review potential assessment setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `HCM`
- Offering: `Talent Review Setup` (`ORA_TALENT_REVIEW_SETUP`)
- Functional area / Setup Object: `Talent Review Potential Assessment` (`ORA_TALENT_REVIEW_POTENTIAL_ASSESSMENT`)

## Setup Tasks

1. [Potential Assessment](potential-assessment/SKILL.md) (`ORA_HRR_MANAGE_POTENTIAL_ASSESSMENT`)

## Inputs

- `implementation_objective`
- `project_context`
- `talent_review_potential_assessment_scope`
- `talent_review_potential_assessment_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Potential Assessment questionnaire creation resolves the Talent Review subscriber context from code `TR` and the current signed-in user's `PersonNumber` before invoking `hcm.hcm-tool.questionnaire.questionnaires` in the same workflow; the downstream skill returns its `Questionnaire.dat` candidate and immutable Data Loader handoff. Association with a Talent Review template or meeting is separately owned by the Talent Review Template workflow. Track token usage for any generated project artifact or skill-run record using the manifest policy.
