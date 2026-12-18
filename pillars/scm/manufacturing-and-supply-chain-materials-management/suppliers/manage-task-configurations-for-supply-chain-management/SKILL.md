---
skill_id: "scm.manufacturing-and-supply-chain-materials-management.suppliers.manage-task-configurations-for-supply-chain-management"
name: "Manage Task Configurations for Supply Chain Management Setup Task Guidance"
description: "Guides implementers through manual SCM approval rule changes and verification in BPM Worklist."
layer: "pillar"
pillar: "SCM"
offering: "Manufacturing and Supply Chain Materials Management"
functional_area: "Suppliers"
functional_area_code: "ORA_EGP_SUPPLIERS"
task_code: "INV_MANAGE_TASK_CONFIGURATIONS"
task_name: "Manage Task Configurations for Supply Chain Management"
parent_skill_id: "scm.manufacturing-and-supply-chain-materials-management.suppliers"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "advisory"
execution_mode: "advisory"
owner_team: "SCM manufacturing and supply chain materials management pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "setup_task_plan"
  - "manual_execution_guidance"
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
    default_location: "project/{project_id}/artifacts/pillars/scm/manufacturing-and-supply-chain-materials-management/suppliers/manage-task-configurations-for-supply-chain-management/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/scm/manufacturing-and-supply-chain-materials-management/suppliers/manage-task-configurations-for-supply-chain-management/current/"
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
required_privileges:
  - "Access to the named Setup and Maintenance task and permission to edit and commit the approved BPM human task"
---

# Manage Task Configurations for Supply Chain Management

## Purpose

Use this task to review and maintain approval routing for a specific SCM
human task in BPM Worklist.


The implementer performs the approved changes in Fusion. Use
`shared.common.manual-tasks` with the target environment, approved change, and
the procedure below as task-specific guidance. The catalog flags describe
Oracle setup-data capabilities. This advisory skill uses the manual workflow
exclusively.

## Before starting

Confirm the business transaction, exact BPM human task, intended participant
or rule set, approved rule conditions, and expected approver or approval
group. Verify any notification or deadline changes separately against the
approved design. The setup task opens a worklist containing multiple human
tasks. Resolve the human task from documentation for the intended transaction
or with the workflow administrator before editing.

## Manual task list

1. Open **Setup and Maintenance** > **Manufacturing and Supply Chain Materials
   Management** > **Suppliers**. Show **All Tasks** and open **Manage Task
   Configurations for Supply Chain Management**. You can also search for the
   exact setup task name. Ask the setup administrator to check offering and task
   access if you cannot find it.
2. In the BPM Worklist **Task Configuration** tab, find the confirmed human
   task. Review its existing participants and rules and capture the current
   behavior for comparison. Open the task for editing.
3. In **Assignees**, select the relevant stage and participant. Add or edit the
   approved rule, specifying the condition and the approver or group. Check
   overlapping conditions and what happens when the new condition does not
   match. Preserve predefined rule sets and review any in-scope deadline or
   notification settings on the appropriate tab.
4. Use **Validate** where available and resolve validation errors before
   committing. Save the change and select **Commit Task** to activate it
   where required by the documented workflow.
5. In an approved test environment, submit a transaction that matches the changed
   rule and one that should follow an existing route. Verify the approver,
   task outcome, and any in-scope notifications. Record the environment, change
   reference, human task, rule or participant, test identifiers, and actual
   routing. Record deferred validation and its reason if no authorized test is
   available.

Use the project artifact and token-usage policies when recording evidence.

## Oracle Fusion Cloud 26D references

These examples document different human tasks and illustrate how to identify
the task and configure the relevant Worklist controls for each transaction.

- [Configure New Item Request Workflow](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/faipr/configure-new-item-request-workflow.html)
- [Guidelines for Setting Up Your Approval Task in Order Management](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/faiom/guidelines-for-setting-up-your-approval-task.html)
- [Configure Workflow Approvals and Notifications in Channel Revenue Management](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/facri/configure-workflow-approvals-and-notifications.html)
