---
skill_id: "erp.financials.revenue-management"
name: "Revenue Management Implementation Guidance"
description: "Provides ERP Financials implementation guidance for the Revenue Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Revenue Management"
functional_area_code: "ORA_VRM_REVENUE_MANAGEMENT"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "revenue_management_scope"
  - "revenue_management_requirements"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-management/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-management/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/revenue-management/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "ORA_VRM_MANAGE_REVENUE_PRICE_EFFECTIVE_PERIODS"
  - "ORA_VRM_MANAGE_SOURCE_DOCUMENT_TYPES"
  - "ORA_VRM_MANAGE_REVENUE_ITEM_GROUPS"
  - "ORA_VRM_MANAGE_PERFORMANCE_OBLIGATION_TEMPLATES"
  - "ORA_VRM_MANAGE_CONTRACT_IDENTIFICATION_RULES"
  - "ORA_VRM_MANAGE_REVENUE_SYSTEM_OPTIONS"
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

# Revenue Management Implementation Guidance

## Purpose

Provides ERP Financials implementation guidance for the Revenue Management functional area.

## When to Use

Use this functional-area skill after Financials scope is confirmed and the project needs revenue management setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `ERP`
- Offering: `Financials` (`XLE_FINANCIALS_JUR`)
- Functional area / Setup Object: `Revenue Management` (`ORA_VRM_REVENUE_MANAGEMENT`)

## Setup Tasks

1. [Manage Standalone Selling Price Effective Periods](manage-standalone-selling-price-effective-periods/SKILL.md) (`ORA_VRM_MANAGE_REVENUE_PRICE_EFFECTIVE_PERIODS`)
2. [Manage Source Document Types](manage-source-document-types/SKILL.md) (`ORA_VRM_MANAGE_SOURCE_DOCUMENT_TYPES`)
3. [Manage Item Groups for Revenue Management](manage-item-groups-for-revenue-management/SKILL.md) (`ORA_VRM_MANAGE_REVENUE_ITEM_GROUPS`)
4. [Manage Performance Obligation Templates](manage-performance-obligation-templates/SKILL.md) (`ORA_VRM_MANAGE_PERFORMANCE_OBLIGATION_TEMPLATES`)
5. [Manage Contract Identification Rules](manage-contract-identification-rules/SKILL.md) (`ORA_VRM_MANAGE_CONTRACT_IDENTIFICATION_RULES`)
6. [Manage System Options for Revenue Management](manage-system-options-for-revenue-management/SKILL.md) (`ORA_VRM_MANAGE_REVENUE_SYSTEM_OPTIONS`)

## Inputs

- `implementation_objective`
- `project_context`
- `revenue_management_scope`
- `revenue_management_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.
