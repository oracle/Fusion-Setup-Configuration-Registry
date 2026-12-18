---
skill_id: "hcm.succession-management-and-talent-pool.succession-management-and-talent-pool-common"
name: "Succession Management and Talent Pool Common Implementation Guidance"
description: "Provides HCM Succession Management and Talent Pool implementation guidance for the Succession Management and Talent Pool Common functional area."
layer: "pillar"
pillar: "HCM"
offering: "Succession Management and Talent Pool"
functional_area: "Succession Management and Talent Pool Common"
functional_area_code: "ORA_SUCCESSION_MANAGEMENT_COMMON"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM succession management and talent pool pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "succession_management_and_talent_pool_common_scope"
  - "succession_management_and_talent_pool_common_requirements"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/succession-management-and-talent-pool/succession-management-and-talent-pool-common/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/hcm/succession-management-and-talent-pool/succession-management-and-talent-pool-common/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/succession-management-and-talent-pool/succession-management-and-talent-pool-common/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "FND_MANAGE_PROFILE_OPTIONS"
  - "FND_MANAGE_ADMINISTRATOR_PROFILE_VALUES"
  - "FND_MANAGE_COMMON_LOOKUPS"
  - "FND_MANAGE_STANDARD_LOOKUPS"
  - "FND_MANAGE_VALUE_SETS"
  - "FND_MANAGE_DESCRIPTIVE_FLEXFIELDS"
  - "FND_MANAGE_REFERENCE_DATA_SETS"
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

# Succession Management and Talent Pool Common Implementation Guidance

## Purpose

Provides HCM Succession Management and Talent Pool implementation guidance for the Succession Management and Talent Pool Common functional area.

## When to Use

Use this functional-area skill after Succession Management and Talent Pool scope is confirmed and the project needs succession management and talent pool common setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `HCM`
- Offering: `Succession Management and Talent Pool` (`ORA_SUCCESSION_MANAGEMENT`)
- Functional area / Setup Object: `Succession Management and Talent Pool Common` (`ORA_SUCCESSION_MANAGEMENT_COMMON`)

## Setup Tasks

1. [Manage Profile Options](manage-profile-options/SKILL.md) (`FND_MANAGE_PROFILE_OPTIONS`)
2. [Manage Administrator Profile Values](manage-administrator-profile-values/SKILL.md) (`FND_MANAGE_ADMINISTRATOR_PROFILE_VALUES`)
3. [Manage Common Lookups](manage-common-lookups/SKILL.md) (`FND_MANAGE_COMMON_LOOKUPS`)
4. [Manage Standard Lookups](manage-standard-lookups/SKILL.md) (`FND_MANAGE_STANDARD_LOOKUPS`)
5. [Manage Value Sets](manage-value-sets/SKILL.md) (`FND_MANAGE_VALUE_SETS`)
6. [Manage Descriptive Flexfields](manage-descriptive-flexfields/SKILL.md) (`FND_MANAGE_DESCRIPTIVE_FLEXFIELDS`)
7. [Manage Reference Data Sets](manage-reference-data-sets/SKILL.md) (`FND_MANAGE_REFERENCE_DATA_SETS`)
8. [Manage Audit Policies](manage-audit-policies/SKILL.md) (`FND_MANAGE_AUDIT_POLICIES`)
9. [Manage Audit Types](manage-audit-types/SKILL.md) (`ORA_GMS_MANAGE_AUDIT_TYPES`)

## Redwood Succession Management Guide

Use Oracle's [Redwood Succession Management setup guide](https://docs.oracle.com/en/cloud/saas/talent-management/fahsm/index.html) when the implementation includes Redwood succession plans. Its [overview](https://docs.oracle.com/en/cloud/saas/talent-management/fahsm/overview-of-setting-up-redwood-succession-management.html) calls for application implementation consultant privileges and identifies the setup areas that need coordination.

The guide directly supports these Common-area task skills:

- [Manage Administrator Profile Values](manage-administrator-profile-values/SKILL.md): enable the succession organization chart profile value and, when AI-suggested successors are in scope, configure the candidate recommendation profile values.
- [Manage Common Lookups](manage-common-lookups/SKILL.md): fulfill requests described as **Succession Management Lookups**, including readiness levels in `HRM_READINESS_CATEGORY`.
- [Manage Descriptive Flexfields](manage-descriptive-flexfields/SKILL.md): define attributes for succession plans and candidates using `HRM_PLANS` and `HRM_PLAN_CANDIDATES`.

Treat **Succession Management Lookups** as a request name for the `Manage Common Lookups` task (`FND_MANAGE_COMMON_LOOKUPS`) in this offering. Keep the catalog task name and code when planning, exporting, importing, or validating its setup data. Oracle's guide uses the former name; this routing equivalence is an implementation decision for these skills.

Track the guide's other setup steps as dependencies or separate work: alerts, the Succession Plan Incumbents scheduled process, organization-chart access, succession-plan security, AI app activation and synchronization, and Visual Builder Studio page extensions. The guide does not give task-specific procedures for the other Common-area catalog tasks; use their catalog routing and obtain relevant Oracle guidance before adding product-specific steps.

## Inputs

- `implementation_objective`
- `project_context`
- `succession_management_and_talent_pool_common_scope`
- `succession_management_and_talent_pool_common_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.
