---
skill_id: "erp.project-execution-management.project-resource-management"
name: "Project Resource Management Implementation Guidance"
description: "Provides ERP Project Execution Management implementation guidance for the Project Resource Management functional area."
layer: "pillar"
pillar: "ERP"
offering: "Project Execution Management"
functional_area: "Project Resource Management"
functional_area_code: "PJT_PJR_DEPOLYED"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project execution management pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "project_resource_management_scope"
  - "project_resource_management_requirements"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-resource-management/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-resource-management/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-resource-management/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "ORA_PJR_MANAGE_APPLICATIONS_CORE_ATTACHMENT_CATEGORIES"
  - "ORA_PJR_MANAGE_DESCRIPTIVE_FLEXFIELDS"
  - "ORA_PJR_MANAGE_APPLCORE_MESSAGES"
  - "ORA_PJR_MANAGE_VALUE_SETS"
  - "PJR_MANAGE_PROJECT_ENTERPRISE_LABOR_RESOURCE_MAINTENANCE_CONDITIONS"
  - "PJR_MANAGE_PROJECT_RESOURCE_MANAGEMENT_IMPLEMENTATION_OPTIONS"
  - "ORA_MANAGE_PROJECT_RESOURCE_STAFFING_STATUSES"
  - "PJR_MANAGE_TARGET_UTILIZATION_PERCENTAGES"
  - "PJR_SUBMIT_PROCESS_TO_MAINTAIN_PROJECT_ENTERPRISE_LABOR_RESOURCES"
  - "PJR_SUBMIT_PROCESS_TO_MAINTAIN_PROJECT_RESOURCE_SEARCH_INDEX"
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

# Project Resource Management Implementation Guidance

## Purpose

Provides ERP Project Execution Management guidance for the Project Resource Management functional area and routes each setup task to its declared FSM or ESS workflow.

## When to Use

Use this functional-area skill after Project Execution Management scope is confirmed and the project needs resource-management setup, maintenance-process planning, or validation guidance.

## Catalog Metadata

- Pillar: `ERP`
- Offering: `Project Execution Management` (`PJT_PROJECT_EXECUTION_MGMT`)
- Functional area / Setup Object: `Project Resource Management` (`PJT_PJR_DEPOLYED`)

## Setup Tasks



1. [Manage Project Resource Management Attachment Categories](manage-project-resource-management-attachment-categories/SKILL.md) (`ORA_PJR_MANAGE_APPLICATIONS_CORE_ATTACHMENT_CATEGORIES`)
2. [Manage Project Resource Management Descriptive Flexfields](manage-project-resource-management-descriptive-flexfields/SKILL.md) (`ORA_PJR_MANAGE_DESCRIPTIVE_FLEXFIELDS`)
3. [Manage Project Resource Management Messages](manage-project-resource-management-messages/SKILL.md) (`ORA_PJR_MANAGE_APPLCORE_MESSAGES`)
4. [Manage Project Resource Management Value Sets](manage-project-resource-management-value-sets/SKILL.md) (`ORA_PJR_MANAGE_VALUE_SETS`)
5. [Manage Project Enterprise Labor Resource Maintenance Conditions](manage-project-enterprise-labor-resource-maintenance-conditions/SKILL.md) (`PJR_MANAGE_PROJECT_ENTERPRISE_LABOR_RESOURCE_MAINTENANCE_CONDITIONS`)
6. [Manage Project Resource Management Implementation Options](manage-project-resource-management-implementation-options/SKILL.md) (`PJR_MANAGE_PROJECT_RESOURCE_MANAGEMENT_IMPLEMENTATION_OPTIONS`)
7. [Manage Project Resource Staffing Statuses](manage-project-resource-staffing-statuses/SKILL.md) (`ORA_MANAGE_PROJECT_RESOURCE_STAFFING_STATUSES`)
8. [Manage Target Utilization Percentages](manage-target-utilization-percentages/SKILL.md) (`PJR_MANAGE_TARGET_UTILIZATION_PERCENTAGES`)
9. [Submit Process to Maintain Project Enterprise Labor Resources](submit-process-to-maintain-project-enterprise-labor-resources/SKILL.md) (`PJR_SUBMIT_PROCESS_TO_MAINTAIN_PROJECT_ENTERPRISE_LABOR_RESOURCES`)
10. [Submit Process to Maintain Project Resource Search Index](submit-process-to-maintain-project-resource-search-index/SKILL.md) (`PJR_SUBMIT_PROCESS_TO_MAINTAIN_PROJECT_RESOURCE_SEARCH_INDEX`)


## Execution Routes and Shared Facts

| Task scope | Selected route | Owning execution workflow |
|---|---|---|
| Maintenance conditions, resource-management implementation options, staffing statuses, target utilization percentages | FSM | Task rules and native packages through core.data-loader |
| Both Submit Process tasks | ESS | Their documented core ESS/runbook workflows; no invented CSV input |

Use common currency, worker, job, role, business-unit and other reference lookup
contracts only where the selected task actually requires them. A common endpoint
does not transfer another task's eligibility rules or defaults. Run only the
implemented checks declared by the selected task. Checks without an executable
definition are excluded: do not stop submission, display notices, or request a
waiver for them. Do not report an excluded check as passed. Native Fusion still
validates its business rules; normal data, target, artifact and approval checks
remain in force.

The enterprise utilization value and job overrides are distinct native contracts;
follow the relevant task's declared ownership rather than inventing an enterprise
row in a job-override file. Labor maintenance can launch index maintenance itself.
Do not assume a second standalone index submission is required. Exact payload
approval, supported route and result verification remain with their declared
owners; local schema checks do not establish saved-state business success.



## Inputs

- `implementation_objective`
- `project_context`
- `project_resource_management_scope`
- `project_resource_management_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.
