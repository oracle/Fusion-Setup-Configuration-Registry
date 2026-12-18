---
skill_id: "erp.grants-management.grants-management-foundation.manage-project-standard-cost-collection-flexfield-grants-management"
name: "Manage Project Standard Cost Collection Flexfield: Grants Management"
description: "Plans the Grants Management variation of the Project Standard Cost Collection Flexfield through the delivered parent task."
layer: "pillar"
pillar: "ERP"
offering: "Grants Management"
functional_area: "Grants Management Foundation"
functional_area_code: "ORA_GMS_GRANTS_BASE_FA"
task_code: "ORA_GMS_PROJECT_STANDARD_COST_COLLECTION_DESC_FLEXFIELD"
task_name: "Manage Project Standard Cost Collection Flexfield: Grants Management"
parent_skill_id: "erp.grants-management.grants-management-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP grants management pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
outputs:
  - "parent_task_handoff"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "erp.project-financial-management.project-costing-base.manage-project-standard-cost-collection-flexfield"
  - "shared.implementation-planning.offering-task-map-builder"
  - "core.runbook"
uses_core:
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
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
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "Current Oracle Fusion Cloud release"
side_effects:
  - "Delegates the approved completion of this verified variation row to the Run Book skill."
required_privileges: []
---

# Manage Project Standard Cost Collection Flexfield: Grants Management

## Purpose

Resolve the Grants Management request for the Project Costing Details flexfield (`10036`, `PROJECTS_STD_COST_COLLECTION`) and carry its context to the delivered parent.

## When to use

Use when the request concerns Grants attributes such as awards or funding sources within the Project Standard Cost Collection Flexfield. Carry the exact attribute, transaction surface and desired scope to the parent for review. The catalog describes Grants attributes across contexts. It does not establish a dedicated Grants context or prove those attributes are registered on the target. Hold preparation and deployment until current parent evidence establishes the exact registered context, segment and eligibility. Never assume `PJC_All`, a Grants-specific context code or global-segment support from the title.

Grant or award configuration, funding transactions, and Grants-owned flexfields have separate owners.

## Run Book handoff

Use [Manage Project Standard Cost Collection Flexfield](../../../project-financial-management/project-costing-base/manage-project-standard-cost-collection-flexfield/SKILL.md) (`PJC_PROJECT_STANDARD_COST_COLLECTION_DESCRIPTIVE_FLEXFIELD`) under Project Costing Base in Project Financial Management as the parent through the [setup variation handoff](../../../project-financial-management/references/setup-variation-handoff.md). Retain the variation name and code, the exact surface and requested change, and any unresolved context or registration evidence. Keep the originating Grants Management offering and area in the Notes. If the project lacks the parent offering scope, retain the request for review and obtain scope approval before planning a parent entry. The parent owns all supported configuration, deployment approvals and independent readback.

### Complete this variation in the Run Book

1. Keep this variation and its execution parent in the Run Book plan. Before handing off execution, use the selected Fusion profile and Run Book to identify both assigned rows by catalog task code. Retain the Run Book ID, each row's allocation and task IDs, and the requested change so verification can resume the same execution.
2. In the parent preview, include the exact variation row and its proposed update to **Completed at 100%** after successful verification. Request explicit approval for that status update alongside approval for the setup work. Apply auto-approval when the user expressly includes the conditional Run Book update in its scope.
3. After the parent succeeds and independent readback confirms this variation's requested result, reread both rows in the same Run Book. With the parent Completed and the verified variation still Not Started, use the [Run Book skill's existing task update action](../../../../../core/runbook/SKILL.md#updating-tasks) on the exact approved variation row. Supply only `status: completed` and `taskPercentage: 100`. Skip a row already Completed. Leave an ambiguous row, an unexpected status, or a variation without verified evidence pending and report the reason.
4. Read the Run Book again before showing the final preview. If a write has an uncertain outcome, read the row first and follow the Run Book skill's recovery procedure.
