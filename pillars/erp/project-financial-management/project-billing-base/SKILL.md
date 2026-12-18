---
skill_id: "erp.project-financial-management.project-billing-base"
name: "Project Billing Base Implementation Guidance"
description: "Provides ERP Project Financial Management implementation guidance for the Project Billing Base functional area."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Billing Base"
functional_area_code: "ORA_PJB_PROJ_BILLING_BASE_FA"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project financial management pillar team"
version: "0.1.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "project_billing_base_scope"
  - "project_billing_base_requirements"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-billing-base/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-billing-base/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-billing-base/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "PJB_MANAGE_PROJECT_BILLING_DESCRIPTIVE_FLEXFIELDS"
  - "ORA_PJB_MANAGE_ATTACHMENT_CATEGORIES"
  - "ORA_PJB_MANAGE_MESSAGES"
  - "ORA_PJB_MANAGE_VALUE_SETS"
  - "PJB_MANAGE_BILLING_CYCLES"
  - "PJB_MANAGE_INVOICE_FORMATS"
  - "PJB_UOM_USE_PJT_INVOICE_LINES_RECEIVABLES_PROFILE_OPT"
  - "PJF_MANAGE_EVENT_TYPES"
  - "PJB_MANAGE_INVOICE_METHODS"
  - "PJB_MANAGE_DISCOUNT_REASONS"
  - "PJB_MANAGE_REVENUE_METHODS"
  - "PJF_MANAGE_BILLING_INDICATOR_ON_PROJECT_TYPES"
  - "PJF_MANAGE_BILLING_INDICATOR_ON_WORK_TYPES"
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

# Project Billing Base Implementation Guidance

## Purpose

Provides ERP Project Financial Management implementation guidance for the Project Billing Base functional area.

## When to Use

Use this functional-area skill after Project Financial Management scope is confirmed and the project needs project billing base setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `ERP`
- Offering: `Project Financial Management` (`PJF_PROJ_MNG`)
- Functional area / Setup Object: `Project Billing Base` (`ORA_PJB_PROJ_BILLING_BASE_FA`)

## Setup Tasks

1. [Manage Project Billing Descriptive Flexfields](manage-project-billing-descriptive-flexfields/SKILL.md) (`PJB_MANAGE_PROJECT_BILLING_DESCRIPTIVE_FLEXFIELDS`)
2. [Manage Project Billing Attachment Categories](manage-project-billing-attachment-categories/SKILL.md) (`ORA_PJB_MANAGE_ATTACHMENT_CATEGORIES`)
3. [Manage Project Billing Messages](manage-project-billing-messages/SKILL.md) (`ORA_PJB_MANAGE_MESSAGES`)
4. [Manage Project Billing Value Sets](manage-project-billing-value-sets/SKILL.md) (`ORA_PJB_MANAGE_VALUE_SETS`)
5. [Manage Billing Cycles](manage-billing-cycles/SKILL.md) (`PJB_MANAGE_BILLING_CYCLES`)
6. [Manage Invoice Formats](manage-invoice-formats/SKILL.md) (`PJB_MANAGE_INVOICE_FORMATS`)
7. [Specify Unit of Measure for Invoice Lines Sent to Oracle Fusion Receivables](specify-unit-of-measure-for-invoice-lines-sent-to-oracle-fusion-receivables/SKILL.md) (`PJB_UOM_USE_PJT_INVOICE_LINES_RECEIVABLES_PROFILE_OPT`)
8. [Manage Event Types](manage-event-types/SKILL.md) (`PJF_MANAGE_EVENT_TYPES`)
9. [Manage Invoice Methods](manage-invoice-methods/SKILL.md) (`PJB_MANAGE_INVOICE_METHODS`)
10. [Manage Rate Change Reasons](manage-rate-change-reasons/SKILL.md) (`PJB_MANAGE_DISCOUNT_REASONS`)
11. [Manage Revenue Methods](manage-revenue-methods/SKILL.md) (`PJB_MANAGE_REVENUE_METHODS`)
12. [Manage Project Types: Billing Indicator](manage-project-types-billing-indicator/SKILL.md) (`PJF_MANAGE_BILLING_INDICATOR_ON_PROJECT_TYPES`)
13. [Manage Work Types: Billing Indicator](manage-work-types-billing-indicator/SKILL.md) (`PJF_MANAGE_BILLING_INDICATOR_ON_WORK_TYPES`)

## Inputs

- `implementation_objective`
- `project_context`
- `project_billing_base_scope`
- `project_billing_base_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.
