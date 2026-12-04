---
skill_id: "erp.project-financial-management.project-costing-base.manage-project-costing-messages"
name: "Manage Project Costing Messages Setup Task Guidance"
description: "Guides approved manual changes to Project Costing messages in Oracle Fusion Setup and Maintenance."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Costing Base"
functional_area_code: "ORA_PJC_PROJ_COSTING_BASE_FA"
task_code: "ORA_PJC_MANAGE_MESSAGES"
task_name: "Manage Project Costing Messages"
parent_skill_id: "erp.project-financial-management.project-costing-base"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "N"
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
  - "setup_data_artifacts"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.common.manual-tasks"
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
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-costing-base/manage-project-costing-messages/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-costing-base/manage-project-costing-messages/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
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
side_effects: []
required_privileges: []
---

# Manage Project Costing Messages Setup Task Guidance

## Purpose

Guide approved manual changes to Project Costing messages and capture validation evidence.

Use this skill for an approved change to `Manage Project Costing Messages` (`ORA_PJC_MANAGE_MESSAGES`). Pass the exact task name, approved change, target environment, and these task-specific instructions to `shared.common.manual-tasks`. The implementer makes the change in Fusion Setup and Maintenance using that shared skill's manual workflow.

The setup catalog marks export/import supported but CSV export/import unsupported. No automated import route is established here. Do not use REST, Data Loader, FSM, UCM, ESS, or a file-based import for this task.

Before guiding a create, have the implementer search for an existing message with the same name and confirm the Project Costing application and module in the target environment. For an update, identify the exact existing message. Change only approved fields; preserve seeded message numbers and predefined tokens unless the approved design explicitly calls for a supported change. A new message will appear in a business flow only if that flow invokes its message code.

After the implementer saves, have them reopen the message to verify its fields and tokens. Where a calling flow exists, validate the rendered message with safe test data. Capture the target environment, message name, approved fields, change reference, implementer, and readback/runtime result. Keep manual verification pending until the implementer confirms the result.

Use the parent Project Costing Base skill for functional-area sequencing and scope decisions. Track token usage for generated project artifacts and skill-run records using the manifest policy.
