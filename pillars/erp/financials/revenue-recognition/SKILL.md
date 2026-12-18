---
skill_id: "erp.financials.revenue-recognition"
name: "Revenue Recognition Implementation Guidance"
description: "Provides ERP Financials implementation guidance for the Revenue Recognition functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Revenue Recognition"
functional_area_code: "ORA_FIN_REV_REC"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "revenue_recognition_scope"
  - "revenue_recognition_requirements"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-recognition/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-recognition/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-recognition/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "AR_MANAGE_REVENUE_CONTINGENCIES"
  - "AR_MANAGE_REVENUE_CONTINGENCY_ASSIGNMENT_RULES"
  - "AR_MANAGE_REVENUE_POLICIES"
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

# Revenue Recognition Implementation Guidance

## Purpose

Provides ERP Financials implementation guidance for the Revenue Recognition functional area.

## When to Use

Use this functional-area skill after Financials scope is confirmed and the project needs revenue recognition setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `ERP`
- Offering: `Financials` (`XLE_FINANCIALS_JUR`)
- Functional area / Setup Object: `Revenue Recognition` (`ORA_FIN_REV_REC`)

## Setup Tasks

1. [Manage Revenue Contingencies](manage-revenue-contingencies/SKILL.md) (`AR_MANAGE_REVENUE_CONTINGENCIES`)
2. [Manage Revenue Contingency Assignment Rules](manage-revenue-contingency-assignment-rules/SKILL.md) (`AR_MANAGE_REVENUE_CONTINGENCY_ASSIGNMENT_RULES`)
3. [Manage Revenue Policies](manage-revenue-policies/SKILL.md) (`AR_MANAGE_REVENUE_POLICIES`)

Use Manage Revenue Contingencies to define a contingency and its removal event. Use Manage Revenue Contingency Assignment Rules when the request changes the conditions that assign a contingency to a transaction. For changes to a business unit's credit classifications, refund period or payment threshold, use Manage Revenue Policies.

## Inputs

- `implementation_objective`
- `project_context`
- `revenue_recognition_scope`
- `revenue_recognition_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.
