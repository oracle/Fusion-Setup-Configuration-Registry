---
skill_id: "hcm.global-payroll.payroll-common"
name: "Payroll Common Implementation Guidance"
description: "Provides HCM Global Payroll implementation guidance for the Payroll Common functional area."
layer: "pillar"
pillar: "HCM"
offering: "Global Payroll"
functional_area: "Payroll Common"
functional_area_code: "ORA_PAYROLL_COMMON"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM global payroll pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "payroll_common_scope"
  - "payroll_common_requirements"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-common/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-common/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/global-payroll/payroll-common/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "FND_MANAGE_ADMINISTRATOR_PROFILE_VALUES"
  - "FND_MANAGE_COMMON_LOOKUPS"
  - "FND_MANAGE_VALUE_SETS"
  - "FND_MANAGE_DESCRIPTIVE_FLEXFIELDS"
  - "FND_MANAGE_EXTENSIBLE_FLEXFIELDS"
  - "FND_MANAGE_KEY_FLEXFIELDS"
  - "PAY_MANAGE_PAYROLL_EMPLOYMENT_HIERARCHY_PROFILE_OPTIONS"
  - "HRX_MANAGE_UK_PAYROLL_LOOKUPS"
  - "PAY_MANAGE_PAYROLL_LOOKUPS"
  - "PER_MANAGE_EXTENDED_LOOKUP_CODE"
  - "PAY_MANAGE_PAYROLL_VALUE_SETS"
  - "FND_MANAGE_AUDIT_POLICIES"
  - "ORA_GMS_MANAGE_AUDIT_TYPES"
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

# Payroll Common Implementation Guidance

## Purpose

Provides HCM Payroll implementation guidance for the Payroll Common functional area.

## When to Use

Use this functional-area skill after Payroll scope is confirmed and the project needs payroll common setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `HCM`
- Offering: `Global Payroll` (`ORA_GLOBAL_PAYROLL`)
- Functional area / Setup Object: `Payroll Common` (`ORA_PAYROLL_COMMON`)

## Setup Tasks

1. [Manage Administrator Profile Values](manage-administrator-profile-values/SKILL.md) (`FND_MANAGE_ADMINISTRATOR_PROFILE_VALUES`)
2. [Manage Common Lookups](manage-common-lookups/SKILL.md) (`FND_MANAGE_COMMON_LOOKUPS`)
3. [Manage Value Sets](manage-value-sets/SKILL.md) (`FND_MANAGE_VALUE_SETS`)
4. [Manage Descriptive Flexfields](manage-descriptive-flexfields/SKILL.md) (`FND_MANAGE_DESCRIPTIVE_FLEXFIELDS`)
5. [Manage Extensible Flexfields](manage-extensible-flexfields/SKILL.md) (`FND_MANAGE_EXTENSIBLE_FLEXFIELDS`)
6. [Manage Key Flexfields](manage-key-flexfields/SKILL.md) (`FND_MANAGE_KEY_FLEXFIELDS`)
7. [Payroll Employment Hierarchy Profile Option Values](payroll-employment-hierarchy-profile-option-values/SKILL.md) (`PAY_MANAGE_PAYROLL_EMPLOYMENT_HIERARCHY_PROFILE_OPTIONS`)
8. [Manage Payroll Lookups for UK](manage-payroll-lookups-for-uk/SKILL.md) (`HRX_MANAGE_UK_PAYROLL_LOOKUPS`)
9. [Payroll Lookups](payroll-lookups/SKILL.md) (`PAY_MANAGE_PAYROLL_LOOKUPS`)
10. [Manage Extended Lookup Codes](manage-extended-lookup-codes/SKILL.md) (`PER_MANAGE_EXTENDED_LOOKUP_CODE`)
11. [Payroll Value Sets](payroll-value-sets/SKILL.md) (`PAY_MANAGE_PAYROLL_VALUE_SETS`)
12. [Manage Audit Policies](manage-audit-policies/SKILL.md) (`FND_MANAGE_AUDIT_POLICIES`)
13. [Manage Audit Types](manage-audit-types/SKILL.md) (`ORA_GMS_MANAGE_AUDIT_TYPES`)

## Inputs

- `implementation_objective`
- `project_context`
- `payroll_common_scope`
- `payroll_common_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.
