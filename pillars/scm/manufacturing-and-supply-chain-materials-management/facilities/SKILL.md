---
skill_id: "scm.manufacturing-and-supply-chain-materials-management.facilities"
name: "Facilities Implementation Guidance"
description: "Provides SCM Manufacturing and Supply Chain Materials Management implementation guidance for the Facilities functional area."
layer: "pillar"
pillar: "SCM"
offering: "Manufacturing and Supply Chain Materials Management"
functional_area: "Facilities"
functional_area_code: "ORA_RCS_FACILITIES"
type: "planning"
execution_mode: "assisted"
owner_team: "SCM manufacturing and supply chain materials management pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "facilities_scope"
  - "facilities_requirements"
outputs:
  - "functional_area_setup_plan"
  - "configuration_guidance"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "erp.financials.users-and-security.manage-data-access-for-users"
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
    default_location: "project/{project_id}/artifacts/pillars/scm/manufacturing-and-supply-chain-materials-management/facilities/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/scm/manufacturing-and-supply-chain-materials-management/facilities/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/scm/manufacturing-and-supply-chain-materials-management/facilities/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "EGP_MANAGE_ITEM_ORGANIZATIONS"
  - "INV_MANAGE_INVENTORY_ORGANIZATIONS"
  - "RCS_MANAGE_FACILITY_SCHEDULE_EXCEPTIONS"
  - "RCS_MANAGE_FACILITY_SCHEDULES"
  - "RCS_MANAGE_FACILITY_SHIFTS"
  - "RCS_MANAGE_FACILITY_WORKDAY_PATTERNS"
  - "ORA_RCS_MANAGE_ITEM_ORG_VALUE_SETS"
  - "ORA_RCS_MANAGE_INV_ORG_VALUE_SETS"
  - "ORA_RCS_MANAGE_MFG_PLANT_PROFILE"
  - "ORA_RCS_MANAGE_CALENDAR_PROFILE_OPTION"
  - "ORA_EDR_ELECTRONIC_SIGN_PREF"
  - "ORA_FUN_MANAGE_INVENTORY_ORGANIZATION_DATA_ACCESS_FOR_USERS"
  - "ORA_RCS_MANAGE_SCM_COMMON_LOOKUPS"
  - "ORA_RCS_MANAGE_DEFAULT_EXPENDITURE_TYPES_LOOKUPS"
  - "ORA_RCS_COPY_INVENTORY_ORGANIZATIONS"
  - "ORA_RCS_ASSOCIATE_FABOOK_WITH_INVENTORY_ORGANIZATION"
  - "ORA_RCS_ASSOCIATE_SUPPLIER_W_MFG_ORG"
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

# Facilities Implementation Guidance

## Purpose

Provides SCM Manufacturing and Supply Chain Materials Management implementation guidance for the Facilities functional area.

## When to Use

Use this functional-area skill after Manufacturing and Supply Chain Materials Management scope is confirmed and the project needs facilities setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `SCM`
- Offering: `Manufacturing and Supply Chain Materials Management` (`ORA_MANUFACTURING_AND_SUPPLY_C`)
- Functional area / Setup Object: `Facilities` (`ORA_RCS_FACILITIES`)

## Setup Tasks

1. [Manage Item Organizations](manage-item-organizations/SKILL.md) (`EGP_MANAGE_ITEM_ORGANIZATIONS`)
2. [Manage Inventory Organizations](manage-inventory-organizations/SKILL.md) (`INV_MANAGE_INVENTORY_ORGANIZATIONS`)
3. [Manage Facility Schedule Exceptions](manage-facility-schedule-exceptions/SKILL.md) (`RCS_MANAGE_FACILITY_SCHEDULE_EXCEPTIONS`)
4. [Manage Facility Schedules](manage-facility-schedules/SKILL.md) (`RCS_MANAGE_FACILITY_SCHEDULES`)
5. [Manage Facility Shifts](manage-facility-shifts/SKILL.md) (`RCS_MANAGE_FACILITY_SHIFTS`)
6. [Manage Facility Workday Patterns](manage-facility-workday-patterns/SKILL.md) (`RCS_MANAGE_FACILITY_WORKDAY_PATTERNS`)
7. [Manage Item Organizations Value Sets](manage-item-organizations-value-sets.md) (`ORA_RCS_MANAGE_ITEM_ORG_VALUE_SETS`)
8. [Manage Inventory Organizations Value Sets](manage-inventory-organizations-value-sets.md) (`ORA_RCS_MANAGE_INV_ORG_VALUE_SETS`)
9. [Manage Plant Profiles](manage-plant-profiles.md) (`ORA_RCS_MANAGE_MFG_PLANT_PROFILE`)
10. [Manage SCM Enterprise Calendar Profile Option](manage-scm-enterprise-calendar-profile-option.md) (`ORA_RCS_MANAGE_CALENDAR_PROFILE_OPTION`)
11. [Configure Electronic Signature Preferences](configure-electronic-signature-preferences/SKILL.md) (`ORA_EDR_ELECTRONIC_SIGN_PREF`)
12. [Manage Inventory Organization Data Access for Users](manage-inventory-organization-data-access-for-users.md) (`ORA_FUN_MANAGE_INVENTORY_ORGANIZATION_DATA_ACCESS_FOR_USERS`)
13. [Manage SCM Common Lookups](manage-scm-common-lookups.md) (`ORA_RCS_MANAGE_SCM_COMMON_LOOKUPS`)
14. [Manage Default Expenditure Types Lookups](manage-default-expenditure-types-lookups.md) (`ORA_RCS_MANAGE_DEFAULT_EXPENDITURE_TYPES_LOOKUPS`)
15. [Copy Inventory Organizations](copy-inventory-organizations/SKILL.md) (`ORA_RCS_COPY_INVENTORY_ORGANIZATIONS`)

16. [Associate Fixed Asset Books with Inventory Organizations](associate-fixed-asset-books-with-inventory-organizations.md) (`ORA_RCS_ASSOCIATE_FABOOK_WITH_INVENTORY_ORGANIZATION`)
17. [Associate Supplier with Contract Manufacturing Plant](associate-supplier-with-contract-manufacturing-plant.md) (`ORA_RCS_ASSOCIATE_SUPPLIER_W_MFG_ORG`)

The two association task files above route association requests and explicit
inventory-organization creation requests to the
existing [Manage Inventory Organizations skill](manage-inventory-organizations/SKILL.md).
Preserve each original FSM task name, code, and Facilities context when
delegating. Creation requests use its registered `inventoryOrganizations` business
object, creation rules, duplicate and reference checks, design validation, and
Data Loader approval workflow. The [shared task-scoped registry](ora-resource/ora_rule_registry.json)
provides validation under each originating task's exact code and name; select
only that task's rows. Confirm support for the requested association before preparation;
if support is absent, stop with a capability gap. Generic organization checks
do not establish association-specific validation.

## Inputs

- `implementation_objective`
- `project_context`
- `facilities_scope`
- `facilities_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.
