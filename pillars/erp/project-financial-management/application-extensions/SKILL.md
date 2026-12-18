---
skill_id: "erp.project-financial-management.application-extensions"
name: "Application Extensions Implementation Guidance"
description: "Provides ERP Project Financial Management implementation guidance for the Application Extensions functional area."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Application Extensions"
functional_area_code: "ORA_ASK_APPLICATION_EXTENSIONS"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project financial management pillar team"
version: "0.1.3"
inputs:
  - "implementation_objective"
  - "project_context"
  - "application_extensions_scope"
  - "application_extensions_requirements"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/application-extensions/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/application-extensions/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/application-extensions/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "PJB_MANAGE_BILLING_EXTENSIONS"
  - "ORA_PJF_MANAGE_PROJECT_PROC_CONFIGURATOR"
  - "ORA_PJF_MANAGE_USER_DEFINED_RULES"
  - "PJB_MANAGE_INVOICE_METHOD_BILLING_EXTENSION_ASSIGNMENTS"
  - "PJB_MANAGE_REVENUE_METHOD_BILLING_EXTENSION_ASSIGNMENTS"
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

# Application Extensions Implementation Guidance

## Purpose

Provides ERP Project Financial Management implementation guidance for the Application Extensions functional area.

## When to Use

Use this functional-area skill after Project Financial Management scope is confirmed and the project needs application extensions setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `ERP`
- Offering: `Project Financial Management` (`PJF_PROJ_MNG`)
- Functional area / Setup Object: `Application Extensions` (`ORA_ASK_APPLICATION_EXTENSIONS`)

## Setup Tasks

1. [Manage Billing Extensions](manage-billing-extensions/SKILL.md) (`PJB_MANAGE_BILLING_EXTENSIONS`)
2. [Manage Project Process Configurator](manage-project-process-configurator/SKILL.md) (`ORA_PJF_MANAGE_PROJECT_PROC_CONFIGURATOR`)
3. [Manage User-Defined Rules for Project Management](manage-user-defined-rules-for-project-management/SKILL.md) (`ORA_PJF_MANAGE_USER_DEFINED_RULES`)
4. [Manage Invoice Methods: Billing Extension Assignments](manage-invoice-methods-billing-extension-assignments/SKILL.md) (`PJB_MANAGE_INVOICE_METHOD_BILLING_EXTENSION_ASSIGNMENTS`)
5. [Manage Revenue Methods: Billing Extension Assignments](manage-revenue-methods-billing-extension-assignments/SKILL.md) (`PJB_MANAGE_REVENUE_METHOD_BILLING_EXTENSION_ASSIGNMENTS`)

## Inputs

- `implementation_objective`
- `project_context`
- `application_extensions_scope`
- `application_extensions_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.

Use the Manage Billing Extensions child's current supported-operation table,
reference contracts and readiness gates when routing its assessment, full-row
preparation, export or Data Loader handoff. The child defines which operations
remain held and owns task-specific qualification and verification. Catalog flags
do not override its boundaries or the owning execution workflow's approvals.
