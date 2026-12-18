---
skill_id: "erp.financials.receivables"
name: "Receivables Implementation Guidance"
description: "Provides ERP Financials implementation guidance for the Receivables functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Receivables"
functional_area_code: "FIN_RECEIVABLES_DEPLOYED"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "receivables_scope"
  - "receivables_requirements"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/receivables/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/receivables/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/receivables/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "AR_MANAGE_RECEIVABLES_SYSTEM_OPTIONS"
  - "AR_MANAGE_APPROVAL_LIMITS"
  - "AR_MANAGE_AUTOCASH_RULE_SETS"
  - "AR_MANAGE_LATE_CHARGE_SCHEDULES"
  - "AR_MANAGE_INTEREST_TIERS"
  - "AR_MANAGE_RECEIVABLES_ACTIVITIES"
  - "ORA_AR_MANAGE_RECEIVABLES_DOCUMENT_SEQUENCES"
  - "AR_MANAGE_STATEMENT_CYCLES"
  - "ORA_AR_MANAGE_CREDIT_CASE_FOLDER_TEMPLATES"
  - "ORA_AR_MANAGE_CREDIT_SCORING_MODELS"
  - "AR_MANAGE_RECEIVABLES_DISTRIBUTION_SETS"
  - "AR_MANAGE_STANDARD_MESSAGES"
  - "AR_MANAGE_RECEIVABLES_LOOKUPS"
  - "AR_MANAGE_RECEIVABLES_PROFILE_OPTIONS"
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

# Receivables Implementation Guidance

## Purpose

Provides ERP Financials implementation guidance for the Receivables functional area.

## When to Use

Use this functional-area skill after Financials scope is confirmed and the project needs receivables setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `ERP`
- Offering: `Financials` (`XLE_FINANCIALS_JUR`)
- Functional area / Setup Object: `Receivables` (`FIN_RECEIVABLES_DEPLOYED`)

## Setup Tasks

1. [Manage Receivables System Options](manage-receivables-system-options/SKILL.md) (`AR_MANAGE_RECEIVABLES_SYSTEM_OPTIONS`)
2. [Manage Approval Limits](manage-approval-limits/SKILL.md) (`AR_MANAGE_APPROVAL_LIMITS`)
3. [Manage AutoCash Rule Sets](manage-autocash-rule-sets/SKILL.md) (`AR_MANAGE_AUTOCASH_RULE_SETS`)
4. [Manage Late Charge Schedules](manage-late-charge-schedules/SKILL.md) (`AR_MANAGE_LATE_CHARGE_SCHEDULES`)
5. [Manage Interest Tiers](manage-interest-tiers/SKILL.md) (`AR_MANAGE_INTEREST_TIERS`)
6. [Manage Receivables Activities](manage-receivables-activities/SKILL.md) (`AR_MANAGE_RECEIVABLES_ACTIVITIES`)
7. [Manage Receivables Document Sequences](manage-receivables-document-sequences/SKILL.md) (`ORA_AR_MANAGE_RECEIVABLES_DOCUMENT_SEQUENCES`)
8. [Manage Statement Cycles](manage-statement-cycles/SKILL.md) (`AR_MANAGE_STATEMENT_CYCLES`)
9. [Manage Credit Case Folder Templates](manage-credit-case-folder-templates/SKILL.md) (`ORA_AR_MANAGE_CREDIT_CASE_FOLDER_TEMPLATES`)
10. [Manage Credit Scoring Models](manage-credit-scoring-models/SKILL.md) (`ORA_AR_MANAGE_CREDIT_SCORING_MODELS`)
11. [Manage Receivables Distribution Sets](manage-receivables-distribution-sets/SKILL.md) (`AR_MANAGE_RECEIVABLES_DISTRIBUTION_SETS`)
12. [Manage Standard Messages](manage-standard-messages/SKILL.md) (`AR_MANAGE_STANDARD_MESSAGES`)
13. [Manage Receivables Lookups](manage-receivables-lookups/SKILL.md) (`AR_MANAGE_RECEIVABLES_LOOKUPS`)
14. [Manage Receivables Profile Options](manage-receivables-profile-options/SKILL.md) (`AR_MANAGE_RECEIVABLES_PROFILE_OPTIONS`)

## Inputs

- `implementation_objective`
- `project_context`
- `receivables_scope`
- `receivables_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.
