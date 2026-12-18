---
skill_id: "erp.project-financial-management.project-costing-base.manage-project-transaction-sources-third-party-sources-and-documents"
name: "Manage Project Transaction Sources: Third-Party Sources and Documents"
description: "Routes third-party sources and documents for Project Transaction Sources to Manage Project Transaction Sources."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Costing Base"
functional_area_code: "ORA_PJC_PROJ_COSTING_BASE_FA"
task_code: "PJF_MANAGE_TRANSACTION_SOURCES_AND_DOCUMENTS"
task_name: "Manage Project Transaction Sources: Third-Party Sources and Documents"
parent_skill_id: "erp.project-financial-management.project-costing-base"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project financial management pillar team"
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
  - "erp.project-financial-management.project-costing-base.manage-project-transaction-sources"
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

# Manage Project Transaction Sources: Third-Party Sources and Documents

## Purpose

Carry this specific setup request to Manage Project Transaction Sources for planning and any operation supported by that parent.

## When to use

Use for a new user-defined third-party transaction source and its explicitly named documents and document entries. Carry the exact new source and subordinate names, processing intent, dates and supplied settings. The parent owns its bounded native create scope, current references, and existing-state protections.

Imported cost transactions, source definitions in other offerings and updates to seeded sources are separate requests.

## Run Book handoff

Use [Manage Project Transaction Sources](../../project-costing-base/manage-project-transaction-sources/SKILL.md) (`PJF_MANAGE_PREDEFINED_SOURCES_AND_DOCUMENTS`) under Project Costing Base as the parent through the [PFM setup variation handoff](../../references/setup-variation-handoff.md). Carry this variation's task name and code and the requested business context. Follow the parent skill's supported operations, preparation and verification gates.

### Complete this variation in the Run Book

1. Keep this variation and its execution parent in the Run Book plan. Before handing off execution, use the selected Fusion profile and Run Book to identify both assigned rows by catalog task code. Retain the Run Book ID, each row's allocation and task IDs, and the requested change so verification can resume the same execution.
2. In the parent preview, include the exact variation row and its proposed update to **Completed at 100%** after successful verification. Request explicit approval for that status update alongside approval for the setup work. Apply auto-approval when the user expressly includes the conditional Run Book update in its scope.
3. After the parent succeeds and independent readback confirms this variation's requested result, reread both rows in the same Run Book. With the parent Completed and the verified variation still Not Started, use the [Run Book skill's existing task update action](../../../../../core/runbook/SKILL.md#updating-tasks) on the exact approved variation row. Supply only `status: completed` and `taskPercentage: 100`. Skip a row already Completed. Leave an ambiguous row, an unexpected status, or a variation without verified evidence pending and report the reason.
4. Read the Run Book again before showing the final preview. If a write has an uncertain outcome, read the row first and follow the Run Book skill's recovery procedure.
