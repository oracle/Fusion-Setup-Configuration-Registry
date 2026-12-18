---
skill_id: "erp.financials.collections"
name: "Collections Implementation Guidance"
description: "Provides ERP Financials implementation guidance for the Collections functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Collections"
functional_area_code: "FIN_COLLECTIONS_DEPLOYED"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "collections_scope"
  - "collections_requirements"
outputs:
  - "functional_area_setup_plan"
  - "configuration_guidance"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.implementation-planning.offering-task-map-builder"
  - "shared.implementation-planning.task-dependency-resolver"
  - "shared.setup-export.task-level-export"
uses_core:
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.rest-api-client"
  - "core.data-loader"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/collections/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "IEX_MANAGE_COLLECTORS"
  - "ORA_IEX_MANAGE_COLLECTIONS_STRATEGY_TASKS"
  - "ORA_IEX_MANAGE_COLLECTIONS_STRATEGIES"
  - "ORA_IEX_MANAGE_COLLECTIONS_METHODS"
  - "ORA_IEX_MANAGE_COLLECTIONS_SCORING_DATA_POINTS"
  - "ORA_IEX_MANAGE_COLLECTIONS_SCORING"
  - "IEX_MANAGE_AGING_METHODS"
  - "ORA_IEX_MANAGE_COLLECTIONS_SCORING_AND_STRATEGIES_ASSIGNMENTS"
  - "IEX_MANAGE_DUNNING_CONFIGURATIONS"
  - "IEX_MANAGE_COLLECTIONS_PREFERENCES"
  - "IEX_MANAGE_COLLECTIONS_TASK_DEFAULT_PROFILE_OPTION"
  - "IEX_MANAGE_COLLECTIONS_LOOKUPS"
  - "IEX_MANAGE_COLLECTIONS_TASK_STANDARD_LOOKUPS"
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

# Collections Implementation Guidance

## Purpose

Provides ERP Financials implementation guidance for the Collections functional area.

## When to Use

Use this functional-area skill after Financials scope is confirmed and the project needs collections setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `ERP`
- Offering: `Financials` (`XLE_FINANCIALS_JUR`)
- Functional area / Setup Object: `Collections` (`FIN_COLLECTIONS_DEPLOYED`)

## Setup Tasks

1. [Manage Collections Strategy Tasks](manage-collections-strategy-tasks/SKILL.md) (`ORA_IEX_MANAGE_COLLECTIONS_STRATEGY_TASKS`)
2. [Manage Collections Strategies](manage-collections-strategies/SKILL.md) (`ORA_IEX_MANAGE_COLLECTIONS_STRATEGIES`)
3. [Manage Collections Methods](manage-collections-methods/SKILL.md) (`ORA_IEX_MANAGE_COLLECTIONS_METHODS`)
4. [Manage Collections Scoring Data Points](manage-collections-scoring-data-points/SKILL.md) (`ORA_IEX_MANAGE_COLLECTIONS_SCORING_DATA_POINTS`)
5. [Manage Collections Scoring](manage-collections-scoring/SKILL.md) (`ORA_IEX_MANAGE_COLLECTIONS_SCORING`)
6. [Manage Aging Methods](manage-aging-methods/SKILL.md) (`IEX_MANAGE_AGING_METHODS`)
7. [Manage Collectors](manage-collectors/SKILL.md) (`IEX_MANAGE_COLLECTORS`)
8. [Manage Collections Scoring and Strategy Assignments](manage-collections-scoring-and-strategy-assignments/SKILL.md) (`ORA_IEX_MANAGE_COLLECTIONS_SCORING_AND_STRATEGIES_ASSIGNMENTS`)
9. [Manage Dunning Configurations](manage-dunning-configurations/SKILL.md) (`IEX_MANAGE_DUNNING_CONFIGURATIONS`)
10. [Manage Collections Preferences](manage-collections-preferences/SKILL.md) (`IEX_MANAGE_COLLECTIONS_PREFERENCES`)
11. [Manage Collections Task Default Profile Option](manage-collections-task-default-profile-option/SKILL.md) (`IEX_MANAGE_COLLECTIONS_TASK_DEFAULT_PROFILE_OPTION`)
12. [Manage Collections Lookups](manage-collections-lookups/SKILL.md) (`IEX_MANAGE_COLLECTIONS_LOOKUPS`)
13. [Manage Collections Task Standard Lookups](manage-collections-task-standard-lookups/SKILL.md) (`IEX_MANAGE_COLLECTIONS_TASK_STANDARD_LOOKUPS`)


## Inputs

- `implementation_objective`
- `project_context`
- `collections_scope`
- `collections_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Required task-bound consumer execution

Read [the Collections consumer security contract](references/consumer-security.md).
Decompose a Collections request into the exact registered task routes and their
normal scope/approval gates. Use each task's guarded entry points; do not substitute
an unrestricted functional-area export or generic loader. The parent ships
`scripts/consumer_security.py` and `scripts/consumer_security_support/` for its
explicit task dependencies. Missing support or an unsupported safe-directory
platform stops execution. The guards add no business capabilities or write
approval and do not close Core's ten effective-user token-cache dependency holds.
