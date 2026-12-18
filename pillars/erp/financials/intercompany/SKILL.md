---
skill_id: "erp.financials.intercompany"
name: "Intercompany Implementation Guidance"
description: "Provides ERP Financials implementation guidance for the Intercompany functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Intercompany"
functional_area_code: "FIN_INTERCOMPANY_DEPLOYED"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "intercompany_scope"
  - "intercompany_requirements"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/intercompany/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/intercompany/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/intercompany/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "FUN_MANAGE_INTERCOMPANY_SYSTEM_OPTIONS"
  - "FUN_MANAGE_INTERCOMPANY_ORGANIZATIONS"
  - "FUN_MANAGE_INTERCOMPANY_TRANSACTION_TYPES"
  - "FUN_MANAGE_INTERCOMPANY_RECEIVABLES_ASSIGNMENT"
  - "FUN_MANAGE_INTERCOMPANY_CUSTOMER_SUPPLIER_ASSOCIATION"
  - "FUN_MANAGE_INTERCOMPANY_PERIOD_STATUS"
  - "FUN_MANAGE_INTERCOMPANY_BALANCING_RULES"
  - "FUN_MANAGE_LEDGER_BALANCING_OPTIONS"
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

# Intercompany Implementation Guidance

## Purpose

Provides ERP Financials implementation guidance for the Intercompany functional area.

## When to Use

Use this functional-area skill after Financials scope is confirmed and the project needs intercompany setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `ERP`
- Offering: `Financials` (`XLE_FINANCIALS_JUR`)
- Functional area / Setup Object: `Intercompany` (`FIN_INTERCOMPANY_DEPLOYED`)

## Setup Tasks

1. [Manage Intercompany System Options](manage-intercompany-system-options/SKILL.md) (`FUN_MANAGE_INTERCOMPANY_SYSTEM_OPTIONS`)
2. [Manage Intercompany Organizations](manage-intercompany-organizations/SKILL.md) (`FUN_MANAGE_INTERCOMPANY_ORGANIZATIONS`)
3. [Manage Intercompany Transaction Types](manage-intercompany-transaction-types/SKILL.md) (`FUN_MANAGE_INTERCOMPANY_TRANSACTION_TYPES`)
4. [Manage Intercompany Receivables Assignment](manage-intercompany-receivables-assignment/SKILL.md) (`FUN_MANAGE_INTERCOMPANY_RECEIVABLES_ASSIGNMENT`)
5. [Manage Intercompany Customer Supplier Association](manage-intercompany-customer-supplier-association/SKILL.md) (`FUN_MANAGE_INTERCOMPANY_CUSTOMER_SUPPLIER_ASSOCIATION`)
6. [Manage Intercompany Period Status](manage-intercompany-period-status/SKILL.md) (`FUN_MANAGE_INTERCOMPANY_PERIOD_STATUS`)
6. [Manage Intercompany Balancing Rules](manage-intercompany-balancing-rules/SKILL.md) (`FUN_MANAGE_INTERCOMPANY_BALANCING_RULES`)
7. [Manage Additional Intercompany Balancing and Clearing Options](manage-additional-intercompany-balancing-and-clearing-options/SKILL.md) (`FUN_MANAGE_LEDGER_BALANCING_OPTIONS`)

## Inputs

- `implementation_objective`
- `project_context`
- `intercompany_scope`
- `intercompany_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.
