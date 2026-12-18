---
skill_id: "erp.grants-management.grants-management-foundation"
name: "Grants Management Foundation Implementation Guidance"
description: "Provides ERP Grants Management implementation guidance for the Grants Management Foundation functional area."
layer: "pillar"
pillar: "ERP"
offering: "Grants Management"
functional_area: "Grants Management Foundation"
functional_area_code: "ORA_GMS_GRANTS_BASE_FA"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP grants management pillar team"
version: "0.1.3"
inputs:
  - "implementation_objective"
  - "project_context"
  - "grants_management_foundation_scope"
  - "grants_management_foundation_requirements"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/grants-management/grants-management-foundation/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/grants-management/grants-management-foundation/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/grants-management/grants-management-foundation/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "ORA_GMS_MANAGE_ATTACHMENT_CATEGORIES"
  - "ORA_GMS_MANAGE_PROJECT_FOUNDATION_DESCRIPTIVE_FLEXFIELDS"
  - "ORA_GMS_MANAGE_MESSAGES"
  - "ORA_GMS_MANAGE_VALUE_SETS"
  - "ORA_GMS_MANAGE_KEYWORDS"
  - "ORA_GMS_MANAGE_CERTIFICATIONS"
  - "ORA_GMS_MANAGE_GRANTS_PERSONNEL"
  - "ORA_GMS_PROJECT_STANDARD_COST_COLLECTION_DESC_FLEXFIELD"
  - "ORA_GMS_MANAGE_CATALOG_OF_FEDERAL_ASSISTANCE_PROGRAMS"
  - "ORA_GMS_MANAGE_REFERENCES"
  - "ORA_GMS_MANAGE_TERMS_AND_CONDITIONS"
  - "ORA_GMS_MANAGE_AUDIT_TYPES"
  - "ORA_GMS_MANAGE_AWARD_PURPOSE_CODES"
  - "ORA_GMS_MANAGE_AWARD_TYPES"
  - "ORA_GMS_MANAGE_INSTITUTION_CONTACT_OFFICIAL_TYPES"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "Current Oracle Fusion Cloud release"
side_effects:
  - "Writes versioned project plans, guidance, validation results and run/token records through the declared project services; approved task operations are delegated to the selected child and its owning Core services."
required_privileges: []
---

# Grants Management Foundation Implementation Guidance

## Purpose

Provides ERP Grants Management implementation guidance for the Grants Management Foundation functional area.

## When to Use

Use this functional-area skill after Grants Management scope is confirmed and the project needs grants management foundation setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `ERP`
- Offering: `Grants Management` (`ORA_GMS_GRANTS_MANAGEMENT`)
- Functional area / Setup Object: `Grants Management Foundation` (`ORA_GMS_GRANTS_BASE_FA`)

## Setup Tasks

1. [Manage Grants Management Attachment Categories](manage-grants-management-attachment-categories/SKILL.md) (`ORA_GMS_MANAGE_ATTACHMENT_CATEGORIES`)
2. [Manage Grants Management Descriptive Flexfields](manage-grants-management-descriptive-flexfields/SKILL.md) (`ORA_GMS_MANAGE_PROJECT_FOUNDATION_DESCRIPTIVE_FLEXFIELDS`)
3. [Manage Grants Management Messages](manage-grants-management-messages/SKILL.md) (`ORA_GMS_MANAGE_MESSAGES`)
4. [Manage Grants Management Value Sets](manage-grants-management-value-sets/SKILL.md) (`ORA_GMS_MANAGE_VALUE_SETS`)
5. [Manage Keywords](manage-keywords/SKILL.md) (`ORA_GMS_MANAGE_KEYWORDS`)
6. [Manage Certifications](manage-certifications/SKILL.md) (`ORA_GMS_MANAGE_CERTIFICATIONS`)
7. [Manage Grants Personnel](manage-grants-personnel/SKILL.md) (`ORA_GMS_MANAGE_GRANTS_PERSONNEL`)
8. [Manage Project Standard Cost Collection Flexfield: Grants Management](manage-project-standard-cost-collection-flexfield-grants-management/SKILL.md) (`ORA_GMS_PROJECT_STANDARD_COST_COLLECTION_DESC_FLEXFIELD`)
9. [Manage Assistance Listing Numbers](manage-assistance-listing-numbers/SKILL.md) (`ORA_GMS_MANAGE_CATALOG_OF_FEDERAL_ASSISTANCE_PROGRAMS`)
10. [Manage Grants Reference Types](manage-grants-reference-types/SKILL.md) (`ORA_GMS_MANAGE_REFERENCES`)
11. [Manage Terms and Conditions](manage-terms-and-conditions/SKILL.md) (`ORA_GMS_MANAGE_TERMS_AND_CONDITIONS`)
12. [Manage Audit Types](manage-audit-types/SKILL.md) (`ORA_GMS_MANAGE_AUDIT_TYPES`)
13. [Manage Award Purpose Codes](manage-award-purpose-codes/SKILL.md) (`ORA_GMS_MANAGE_AWARD_PURPOSE_CODES`)
14. [Manage Award Types](manage-award-types/SKILL.md) (`ORA_GMS_MANAGE_AWARD_TYPES`)
15. [Manage Institution Contact Official Types](manage-institution-contact-official-types/SKILL.md) (`ORA_GMS_MANAGE_INSTITUTION_CONTACT_OFFICIAL_TYPES`)

## Inputs

- `implementation_objective`
- `project_context`
- `grants_management_foundation_scope`
- `grants_management_foundation_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.
