---
skill_id: "erp.project-financial-management.capital-projects"
name: "Capital Projects Implementation Guidance"
description: "Provides ERP Project Financial Management implementation guidance for the Capital Projects functional area."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Capital Projects"
functional_area_code: "PJC_CAPITAL_PROJECTS"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project financial management pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "capital_projects_scope"
  - "capital_projects_requirements"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/capital-projects/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/capital-projects/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/capital-projects/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "PJF_MANAGE_ASSET_CAPITALIZATION_PROJECT_STATUS_CONTROLS"
  - "PJF_MANAGE_CAPITALIZED_INTEREST_PROJECT_STATUS_CONTROLS"
  - "PJF_MANAGE_CAPITALIZATION_OPTIONS_ON_PROJECT_TYPES"
  - "PJF_MANAGE_DEFAULT_INTEREST_RATE_SCHEDULE_ON_PROJECT_TYPES"
  - "PJF_ENABLE_RETIREMENT_PROCESSING_BU_IMPLEMENTATION_OPT"
  - "PJF_MANAGE_PROCEEDS_OF_SALE_INDICATOR_ON_EXPENDITURE_TYPES"
  - "PJC_MANAGE_CAPITALIZED_INTEREST_RATE_SCHEDULES"
  - "PJC_MANAGE_CAPITALIZED_INTEREST_RATES"
  - "PJC_MANAGE_STANDARD_UNIT_COSTS"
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

# Capital Projects Implementation Guidance

## Purpose

Provides ERP Project Financial Management implementation guidance for the Capital Projects functional area.

## When to Use

Use this functional-area skill after Project Financial Management scope is confirmed and the project needs to plan capitalization, capitalized interest, retirement processing, or proceeds-of-sale setup.

## Catalog Metadata

- Pillar: `ERP`
- Offering: `Project Financial Management` (`PJF_PROJ_MNG`)
- Functional area / Setup Object: `Capital Projects` (`PJC_CAPITAL_PROJECTS`)

## Setup Tasks

1. [Manage Project Statuses: Asset Capitalization Status Control](manage-project-statuses-asset-capitalization-status-control/SKILL.md) (`PJF_MANAGE_ASSET_CAPITALIZATION_PROJECT_STATUS_CONTROLS`)
2. [Manage Project Statuses: Capitalized Interest Generation Status Control](manage-project-statuses-capitalized-interest-generation-status-control/SKILL.md) (`PJF_MANAGE_CAPITALIZED_INTEREST_PROJECT_STATUS_CONTROLS`)
3. [Manage Project Types: Capitalization Options](manage-project-types-capitalization-options/SKILL.md) (`PJF_MANAGE_CAPITALIZATION_OPTIONS_ON_PROJECT_TYPES`)
4. [Manage Project Types: Default Interest Rate Schedule](manage-project-types-default-interest-rate-schedule/SKILL.md) (`PJF_MANAGE_DEFAULT_INTEREST_RATE_SCHEDULE_ON_PROJECT_TYPES`)
5. [Configure Project Accounting Business Function: Retirement Processing Indicator](configure-project-accounting-business-function-retirement-processing-indicator/SKILL.md) (`PJF_ENABLE_RETIREMENT_PROCESSING_BU_IMPLEMENTATION_OPT`)
6. [Manage Expenditure Types: Proceeds of Sale Indicator](manage-expenditure-types-proceeds-of-sale-indicator/SKILL.md) (`PJF_MANAGE_PROCEEDS_OF_SALE_INDICATOR_ON_EXPENDITURE_TYPES`)
7. [Manage Capitalized Interest Rate Schedules](manage-capitalized-interest-rate-schedules/SKILL.md) (`PJC_MANAGE_CAPITALIZED_INTEREST_RATE_SCHEDULES`)
8. [Manage Capitalized Interest Rates](manage-capitalized-interest-rates/SKILL.md) (`PJC_MANAGE_CAPITALIZED_INTEREST_RATES`)
9. [Manage Standard Unit Costs](manage-standard-unit-costs/SKILL.md) (`PJC_MANAGE_STANDARD_UNIT_COSTS`)

## Inputs

- `implementation_objective`
- `project_context`
- `capital_projects_scope`
- `capital_projects_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the nested variations to identify the requested setting and resolve its delivered parent. Each parent owns validation, supported setup changes, and any required approvals. Retain held changes in the project plan with their reason. Track token usage for any generated project artifact or skill-run record using the manifest policy.
