---
skill_id: "hcm.hcm-tool.approval-task.configure-task"
name: "Configure task Setup Task Guidance"
description: "Provides task-specific setup guidance for Configure task under the Approval Task functional area."
layer: "pillar"
pillar: "HCM"
offering: "HCM Tool"
functional_area: "Approval Task"
functional_area_code: "CUSTOM_APPROVAL_TASK"
task_code: "CUSTOM_CONFIGURE_TASK"
task_name: "Configure task"
parent_skill_id: "hcm.hcm-tool.approval-task"
available_flag: "Y"
export_import_supported_flag: "N"
csv_export_import_supported_flag: "N"
dataloader_import_mode: "REST"
businessObject: "businessProcessApprovalRulesTasks"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM hcm tool pillar team"
version: "0.1.2"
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
uses_core:
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-tool/approval-task/configure-task/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-tool/approval-task/configure-task/current/"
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
side_effects:
  - "May execute one explicitly approved direct writeTaskConfiguration REST action through the shared Fusion client and verify by readback."
required_privileges:
  - "Fusion privileges sufficient to read and update HCM approval task configuration."
---

# Configure task Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Configure task` under `Approval Task`.

## Setup Task Skill Contract

- task_code: `CUSTOM_CONFIGURE_TASK`
- task_name: `Configure task`
- parent_skill_id: `hcm.hcm-tool.approval-task`
- pillar: `HCM`
- offering: `HCM Tool`
- functional_area: `Approval Task`
- functional_area_code: `CUSTOM_APPROVAL_TASK`
- available_flag: `Y`
- export_import_supported_flag: `N`
- csv_export_import_supported_flag: `N`
- dataloader_import_mode: `REST`
- businessObject: `businessProcessApprovalRulesTasks`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Configure task` under `Approval Task`.

## Setup Task Metadata

- Task name: `Configure task`
- Task code: `CUSTOM_CONFIGURE_TASK`
- Available: `Y`
- Export/import supported: `N`
- CSV export/import supported: `N`
- CSV export/import routing: `not supported`
- Data Loader import mode: `REST`
- Business Object: `businessProcessApprovalRulesTasks`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `N`, so this task is not marked as CSV export/import supported in the effective setup-task catalog.

Do not route CSV export work to `shared.setup-export.task-level-export` or CSV import work to `core.data-loader` unless live Fusion metadata or Oracle guidance confirms support. Use `shared.validation.setup-data-validator` only when a setup data artifact is available for review. Use `shared.validation.reference-data-validator` when the task depends on cross-pillar reference data.

## Direct Task-Configuration REST Write Contract

`businessProcessApprovalRulesTasks` is the registered business object for the
task-configuration action. This nested skill selects a direct REST execution
route through `core.fusion-api.rest-api-client` for `writeTaskConfiguration`.
Data Loader upload, Task Hook, CSV, and ZIP routes do not apply to this action.

The documented action contract is:

| Field | Required value |
|---|---|
| Method and path | POST `/hcmRestApi/resources/11.13.18.05/businessProcessApprovalRulesTasks/action/writeTaskConfiguration` |
| Content type | `application/vnd.oracle.adf.action+json` |
| REST framework version | `9` |
| processId | The one exact ProcessId resolved by the approval-process finder |
| Json | The complete reviewed task configuration serialized as a JSON string |
| commitNeededFlag | `true` or `false`; default to `true` only when the requester leaves it unset |

Run the `ora_rule_registry.json` task plan and its input, lookup, defaulting,
and design gates first. Resolve one exact process name and processId, then
read `readTaskConfiguration` for that processId. Confirm the current target
environment, privileges, task identity, and request shape. Preserve all
unchanged root sections and fields, including `notificationActions`; apply
only the requested changes. Validate that `Json` is a JSON string containing
the complete configuration, `processId` is numeric, and `commitNeededFlag`
is a JSON boolean.

Create an immutable preview with the exact environment, POST path, headers,
complete request body, body SHA-256, field-level diff, expected result, and
verification read. Keep the complete body in protected local temporary
storage; persist only a redacted summary and digest in the project workspace.
Obtain explicit approval bound to that preview immediately before the POST.
If the current configuration or candidate changes, rebuild the preview and
obtain new approval.

After approval, invoke the shared client once with the previewed body file,
`--method POST`, `Content-Type=application/vnd.oracle.adf.action+json`,
`REST-Framework-Version=9`, and `--no-auth-retry`. The approved executor is
the Codex skill invoker or a runbook following this exact contract. Do not
invoke a browser, raw HTTP client, or Data Loader as a substitute. Capture
the HTTP result and sanitized diagnostics. Never retry an uncertain write.
If authentication fails, refresh it separately and require a new approval
before another write attempt.

Verify with the declared `readTaskConfiguration` action for the same
processId. Compare the complete returned configuration with the candidate,
including unchanged fields. A successful POST alone is not verification.
If readback is stale, use bounded read-only checks; stop and report an
unverified outcome without another POST. Persist the verified result or
failure under the active project workspace with token usage recorded.

The supplied internal HCM Config Task export is the contract source for the
action's endpoint, field names, serialization shape, and example sections
(`accessList`, `notificationActions`, and `taskLevelConfigMap`). Preserve every
section returned by the target; `accessList` is optional when the target read
does not return it. Use its example
as a structural contract only: do not copy its values over a target process.
Build `Json` from the target process's complete current configuration plus only
the approved changes.


## Download Fusion Data Loader Sample

Use this optional metadata-sample workflow when `dataloader_import_mode: "REST"` and a Fusion Data Loader sample is needed for the task's business object. It does not execute or approve writeTaskConfiguration.

1. Confirm that `businessProcessApprovalRulesTasks` is the exact registered Data Loader business object.
2. Generate the default editable XLSX sample through `core.data-loader`:

   ```bash
   python3 core/data-loader/scripts/generate_sample_dat.py \
     "businessProcessApprovalRulesTasks" \
     --output-dir "<project-artifact-directory>"
   ```

3. Keep the generated workbooks together:
   - editable sample
   - attribute-details workbook
   - key-fields workbook
4. Review the generated headers and key fields before preparing source data. The operation uses read-only Fusion metadata and does not upload or import data.
5. Use the generated editable workbook as the starting point for the later Data Loader preparation and approval workflow.



## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `hcm.hcm-tool.approval-task` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
