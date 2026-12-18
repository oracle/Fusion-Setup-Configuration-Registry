---
skill_id: erp.project-execution-management.project-resource-management.manage-project-resource-management-messages
name: Manage Project Resource Management Messages Setup Task Guidance
description: Guides approved manual changes to Project Resource Management messages in Oracle Fusion Setup and Maintenance.
layer: pillar
pillar: ERP
offering: Project Execution Management
functional_area: Project Resource Management
functional_area_code: PJT_PJR_DEPOLYED
task_code: ORA_PJR_MANAGE_APPLCORE_MESSAGES
task_name: Manage Project Resource Management Messages
parent_skill_id: erp.project-execution-management.project-resource-management
available_flag: Y
export_import_supported_flag: Y
csv_export_import_supported_flag: N
businessObject: ''
source_catalog: knowledge/setup-task-catalog/effective/setupTasksAll.json
type: planning
execution_mode: assisted
owner_team: ERP project execution management pillar team
version: 0.1.0
inputs:
  - implementation_objective
  - project_context
  - setup_task_scope
  - setup_data_artifacts
outputs:
  - setup_task_plan
  - setup_data_routing
  - validation_checkpoints
  - skill_run_record
  - token_usage_record
depends_on:
  - shared.common.manual-tasks
uses_core:
  - core.project-mgmt.artifact-version-manager
  - core.project-mgmt.artifact-registry-manager
  - core.project-mgmt.project-state-manager
persists_project_state: true
token_usage_tracking:
  enabled: true
  granularity: per_skill_run
  artifact_type: token_usage_record
  default_location: project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md
  estimation_method: chars/4 estimate unless exact tokenizer or API accounting is available
  required_fields:
    - activity_start_time
    - skill_id
    - task
    - trigger
    - artifacts_written
    - files_read
    - estimated_input_tokens
    - estimated_output_tokens
    - estimated_total_tokens
    - estimation_method
    - notes
state_updates:
  - setup_task_sequence
  - configuration_blueprints
  - validation_results
  - token_usage_records
workspace_outputs:
  - artifact_type: configuration_blueprint
    default_location: project/{project_id}/artifacts/pillars/erp/project-execution-management/project-resource-management/manage-project-resource-management-messages/current/
    versioning_policy: major-new-version-minor-confirm-update
  - artifact_type: validation_result
    default_location: project/{project_id}/artifacts/pillars/erp/project-execution-management/project-resource-management/manage-project-resource-management-messages/current/
    versioning_policy: major-new-version-minor-confirm-update
  - artifact_type: skill_run
    default_location: project/{project_id}/state/runs/
    versioning_policy: append-only
  - artifact_type: token_usage_record
    default_location: project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md
    versioning_policy: append-only
applicability:
  industries:
    - All
  countries:
    - All
  fusion_releases:
    - Current Oracle Fusion Cloud release
side_effects: []
required_privileges: []
---

# Manage Project Resource Management Messages Setup Task Guidance

## Purpose

Guide approved manual changes to Project Resource Management messages and capture validation evidence.

Use this skill for an approved change to `Manage Project Resource Management Messages` (`ORA_PJR_MANAGE_APPLCORE_MESSAGES`). Pass the exact task name, approved change, target environment, and these task-specific instructions to `shared.common.manual-tasks`. The implementer makes the change in Fusion Setup and Maintenance using that shared skill's manual workflow.

The setup catalog marks export/import supported but CSV export/import unsupported. No automated import route is established here. Do not use REST, Data Loader, FSM, UCM, ESS, or a file-based import for this task.

This task's source launch context is APPLICATION/PJR. Confirm that current
Project Resource Management owner in the selected environment; do not substitute the
PJF Foundation owner used by the separate Project Management Value Sets task; this PJR Value Sets task also uses PJR.

Before guiding a create, have the implementer search for an existing message with the same name and confirm the Project Resource Management application and module in the target environment. For an update, identify the exact existing message. Change only approved fields; preserve seeded message numbers and predefined tokens unless the approved design explicitly calls for a supported change. A new message will appear in a business flow only if that flow invokes its message code.

After the implementer saves, have them reopen the message to verify its fields and tokens. Where a calling flow exists, validate the rendered message with safe test data. Capture the target environment, message name, approved fields, change reference, implementer, and readback/runtime result. Keep manual verification pending until the implementer confirms the result.

## Manual change checks

Collect the business purpose, exact owner/name, create or update intent, requested
text/type, token changes and selected translation language. Resolve missing
choices through the implementer; do not invent target identities, numbers,
enabled languages or field defaults. Apply the following before human saving.

| Check | Required guidance |
|---|---|
| Exact owner and duplicate | Search under the confirmed Project Resource Management application/module. A matching name under another owner is not the requested record. Compare an existing exact match before proposing creation or a narrow update |
| Customer message number | Have the implementer check an available unique number in the documented customer UI range 10000000 through 10999999. Do not allocate a sample number automatically or change a predefined message number |
| Message type and details | Confirm the appropriate enabled type, category and severity. Cause applies to Error/Warning; a supplied Cause needs User Action. Ask for missing action wording rather than invent it |
| Tokens | Keep placeholders and their definitions consistent with the intended runtime values. Verify each custom token's supported type through the current UI; preserve predefined tokens and do not silently rename or remove them |
| Length | Treat 160 expanded American-English characters as translation guidance. Suggest moving detail when exceeded; do not present it as a universal storage limit or save rejection. Check actual selected-target field limits independently |
| Translation | Confirm the requested language is enabled and preserve identity, number, token placeholders, English text and unrequested language rows. An unavailable language stays pending; Translation Notes do not constitute a saved translation |
| Narrow update | Preserve every unrequested field, including logging, severity, details, owner and existing tokens. Review translation effects before saving; dictionary creation does not connect a new calling flow |
| Completion | Record awaiting_implementer or manual_verification_pending until actual human save/reopen confirmation and requested-field comparison. Report calling-flow rendering separately; a Run Book status or prepared instructions are not saved-state evidence |

These checks refine the existing manual route. A proposed flat-file/ESS design
or another product's loader result does not select an automated execution path
for this skill. Manual confirmation, any future automation qualification and
downstream runtime evidence remain separate stages.

Sources: [Oracle 26D Create and Edit Messages](https://docs.oracle.com/en/cloud/saas/applications-common/26d/facia/create-and-edit-messages.html)
and the retained [Oracle 26C token guidance](https://docs.oracle.com/en/cloud/saas/applications-common/26c/facia/use-of-tokens-in-messages.html).
The 27A message topics and 26D token topic were unavailable during this review;
26D is the verified creation/edit reference and 26C is the older token fallback.
Verify the selected target before execution; no target UI or save was tested here.

Use the parent Project Resource Management skill for functional-area sequencing and scope decisions. Track token usage for generated project artifacts and skill-run records using the manifest policy.
