---
skill_id: "erp.project-financial-management.internal-project-billing"
name: "Internal Project Billing Implementation Guidance"
description: "Provides ERP Project Financial Management implementation guidance for the Internal Project Billing functional area."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Internal Project Billing"
functional_area_code: "PJB_INTERCOMPANY_BILLING"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project financial management pillar team"
version: "0.1.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "internal_project_billing_scope"
  - "internal_project_billing_requirements"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/internal-project-billing/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/internal-project-billing/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/internal-project-billing/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "PJB_MANAGE_INVOICE_FORMATS_FOR_INTERCOMPANY_BILLING"
  - "PJB_MANAGE_INVOICE_FORMATS_FOR_INTERPROJECT_BILLING"
  - "PJB_MANAGE_INTERCOMPANY_BILLING_INDICATOR_ON_INVOICE_METHODS"
  - "PJB_MANAGE_INTERCOMPANY_BILLING_INDICATOR_ON_REVENUE_METHODS"
  - "PJF_INTERCOMPANY_INDICATOR_BILLING_RESOURCE_BREAKDOWN_STRUCT"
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

# Internal Project Billing Implementation Guidance

## Purpose

Provides ERP Project Financial Management implementation guidance for the Internal Project Billing functional area.

## When to Use

Use this functional-area skill after Project Financial Management scope is confirmed and the project needs internal project billing setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `ERP`
- Offering: `Project Financial Management` (`PJF_PROJ_MNG`)
- Functional area / Setup Object: `Internal Project Billing` (`PJB_INTERCOMPANY_BILLING`)

## Setup Tasks

1. [Manage Invoice Formats: Intercompany Billing Formats](manage-invoice-formats-intercompany-billing-formats/SKILL.md) (`PJB_MANAGE_INVOICE_FORMATS_FOR_INTERCOMPANY_BILLING`)
2. [Manage Invoice Formats: Interproject Billing Formats](manage-invoice-formats-interproject-billing-formats/SKILL.md) (`PJB_MANAGE_INVOICE_FORMATS_FOR_INTERPROJECT_BILLING`)
3. [Manage Invoice Methods: Intercompany Billing Indicator](manage-invoice-methods-intercompany-billing-indicator/SKILL.md) (`PJB_MANAGE_INTERCOMPANY_BILLING_INDICATOR_ON_INVOICE_METHODS`)
4. [Manage Revenue Methods: Intercompany Billing Indicator](manage-revenue-methods-intercompany-billing-indicator/SKILL.md) (`PJB_MANAGE_INTERCOMPANY_BILLING_INDICATOR_ON_REVENUE_METHODS`)
5. [Manage Billing Resource Breakdown Structures: Intercompany Indicator](manage-billing-resource-breakdown-structures-intercompany-indicator/SKILL.md) (`PJF_INTERCOMPANY_INDICATOR_BILLING_RESOURCE_BREAKDOWN_STRUCT`)

## Related setup

Use the canonical [Manage Project Transaction Sources: Cross-Charge Indicator](../project-costing-base/manage-project-transaction-sources-cross-charge-indicator/SKILL.md) (`PJF_CROSS_CHARGE_INDICATOR_ON_TRANSACTION_DOCUMENT_ENTRIES`) when this functional area requires a cross-charge flag on a transaction document entry.

## Inputs

- `implementation_objective`
- `project_context`
- `internal_project_billing_scope`
- `internal_project_billing_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.
