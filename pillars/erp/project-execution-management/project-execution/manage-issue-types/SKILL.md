---
skill_id: "erp.project-execution-management.project-execution.manage-issue-types"
name: "Manage Issue Types"
description: "Prepares and checks a native FSM package to create or edit one project issue type. Delegates task export and import to the FSCR workflows."
layer: "pillar"
pillar: "ERP"
offering: "Project Execution Management"
functional_area: "Project Execution"
functional_area_code: "ORA_PJT_PROJECT_EXECUTION_FA"
task_code: "PJE_MANAGE_ISSUE_TYPES"
task_name: "Manage Issue Types"
parent_skill_id: "erp.project-execution-management.project-execution"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project execution management pillar team"
version: "0.4.0"
inputs:
  - "project_context"
  - "operation"
  - "issue_type_values"
  - "fsm_template_package"
  - "target_baseline"
  - "fsm_import_package"
outputs:
  - "task_rule_result"
  - "template_package"
  - "validated_import_package"
  - "import_readback_result"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "core.data-loader"
uses_core:
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
persists_project_state: true
state_updates:
  - "exports"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_export"
    default_location: "project/{project_id}/exports/project-execution-management/project-execution/manage-issue-types/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-execution/manage-issue-types/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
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
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "Oracle Fusion Cloud releases with the verified task-level FSM template schema"
side_effects:
  - "Delegates template and authorized populated FSM exports to the task-level export workflow."
  - "Prepares native FSM create and supported update packages locally and delegates approved task imports to Data Loader."
  - "Records task validation and run results when operating in a project workspace."
required_privileges:
  - "For template, baseline and readback exports, the privileges required by the Task Level Export workflow."
  - "For live task imports, the privileges required by the Data Loader workflow."
---

# Manage Issue Types

## Purpose

Use this skill to create one project issue type or change one field on an
existing type. You can change From Date and change or clear Description or To Date.
Bulk import is unsupported because FSM
does not reliably filter duplicate issue types in a batch. Project issues and
their additional attributes are managed by separate tasks.

## Preflight

Confirm the exact task and requested operation before reading any artifact.
For template and package commands, pass the active project directory from the
project workflow as `--project-root`. Keep every input and output ZIP inside
that project. Inspect native ZIP members without extraction. Resolve the authorized
target, catalog and privileges through the owning workflows. For live import,
require the active project and applicable Run Book evidence before Data Loader
preflight.

If the Run Book binding is unavailable, report the package check separately
from the blocked import and say that saved-state verification was not run.
Retain any prepared ZIP and route an indeterminate Run Book creation to the
Run Book workflow for reconciliation.

## Task workflow

1. Resolve ERP → Project Execution Management (`PJT_PROJECT_EXECUTION_MGMT`)
   → Project Execution (`ORA_PJT_PROJECT_EXECUTION_FA`) → Manage Issue Types
   (`PJE_MANAGE_ISSUE_TYPES`). Read the [operation rules](ora-resource/ora_design_enforcement.md)
   before choosing an action. Catalog flags describe FSM availability. This
   skill's supported operations are listed below.
2. Follow the [compiled task plan](ora-resource/ora_rule_registry.json) and
   read the node's source before applying it. Use the
   [input contract](ora-resource/ora_input_validation.md),
   [dependency checks](ora-resource/ora_dependency_readiness.md),
   [omission rules](ora-resource/ora_defaulting_rules.md), and
   [error handling](ora-resource/ora_error_handling.md).
   For a create with no From Date, ask what date to use and suggest today's date.
   Include the calendar date when the user's timezone is known. Wait for the
   user's date or acceptance of the suggestion before preparing a ZIP.
3. Use the project's authorized Fusion profile and the owning workflows'
   managed authentication for export, import, and verification. Stop if the
   project or target profile cannot be confirmed. Pass the active project ID
   explicitly to [Task Level Export](../../../../../shared/setup-export/task-level-export/SKILL.md).
   Use template-only mode for a template request and explicit setup-data scope
   for an import baseline or readback. Require the matching completed export
   receipt and validate the task ZIP before using it. Reconcile an incomplete
   or ambiguous export through its existing process ID.
   The populated export supplies the enterprise, display language, and
   existing issue type values and identities required for preparation.
4. Prepare a ZIP using the [task-local FSM tool](scripts/prepare_fsm_import.py)
   or check an existing native task ZIP against that baseline. Check the native
   file and mapping for exactly one type. For an update, use `--operation update`
   for preparation, package check, and readback. Match the exact existing name
   and carry forward the saved values for all omitted fields. An explicit empty
   Description or To Date clears that field. Retain the digest and baseline
   receipt. Fusion FSM determines business-rule
   acceptance, including field limits, date ordering and localized uniqueness.
5. For live import, hand the exact project, task, target, immutable native ZIP
   and baseline evidence to [Data Loader](../../../../../core/data-loader/SKILL.md).
   When its Task Hook evaluates the finalized file, run the task's `check`
   command with the active project root against those exact bytes and the same
   baseline. Confirm the digest
   against the owning workflow's preflight. Data Loader owns preview, approval,
   upload, initiation and status. Follow its same-request authorization rules
   and approval-bound artifact checks. Reconcile an uncertain response using
   its returned load identity before any replay.
6. After terminal status, compare an independently completed populated task
   export from the same target using `readback`. Confirm the requested base
   fields and supplied translations per record. For an update, verify the
   other records and the edited record's remaining fields and translations,
   accounting for Fusion's refresh of source-language fallback descriptions.
   A row processing count or a
   successful ESS wrapper status cannot establish saved state.
7. Return the requested operation, outcome, field-specific findings
   and any checks that could not be assessed. For exports, report the target,
   known process ID, terminal status and artifact reference. For imports,
   retain separate receipt, terminal and readback evidence. Record applicable
   outputs and token usage using the selected project's state and artifact
   registry workflows.

| Operation | Accepted scope | Completion evidence |
| --- | --- | --- |
| Check create inputs for packaging | One custom issue type with a Name, explicit From Date, and optional Description and To Date | Required values and native input formats pass. Fusion business-rule acceptance remains unassessed. |
| Validate a task template | One header-only native FSM ZIP for the exact task | Metadata identity, CSV inventory and headers match the task contract. |
| Export a task template | One explicitly requested template-only export in the selected target | The export workflow completes and the downloaded ZIP passes local inspection. |
| Prepare or import a new issue type | One absent name per task-level ZIP within one verified enterprise | The exact ZIP passes task and Data Loader checks. A live success also requires terminal status and matching independent readback. |
| Change or clear Description | One existing type, matched by exact name, using its source language | Verify the requested Description, including a blank value after clearing, and the remaining saved fields. |
| Change From Date | One existing type, matched by exact name, with a new date | Verify the requested From Date and preserved values. |
| Change or clear To Date | One existing type, matched by exact name, with a new date or an explicit clear | Verify the requested To Date, including a blank value after clearing, and the remaining saved fields. |
| Create multiple issue types in one import | Unsupported | Say “Creating multiple issue types in one import is not supported.” Ask which single type to process. |
| Enable or disable an issue type | Unsupported | Say “Enabling or disabling an issue type is not supported.” |
| Edit a Korean or other additional translation | Unsupported | Say “Editing a Korean translation is not supported” for a Korean edit. Name the requested language for other translation edits. |
| Rename an issue type | Unsupported | FSM matches by the incoming name. The CSV has no original-name field or issue type ID. Stop without preparing a create for the new name. |
| Change seeded General or delete | Unsupported | Report the requested operation as unsupported. |

The create ZIP carries the required display-language row. State that any
requested additional translation edit is unsupported before proceeding with
a supported base operation. If the translation edit is the only request, stop.
Fusion may refresh translations that copy the source-language description
when the source description changes. A verified FSM capability limitation is a product gap. For a
specific data rejection or unresolved import error, report the actual Fusion
diagnostic and saved-state evidence.

## Result contract

`VALIDATED` means the selected local input or package checks passed.
`VALIDATION_FAILED` reports an invalid input, package, or record identity.
`BLOCKED` reports a held operation, unresolved
scope or incomplete delegated evidence. The readback tool returns
`MATCHED` or `RECONCILE` for the requested values. Report a
completed live import after checking both the owning loader's terminal result
and independent saved-state evidence. Keep batch-level errors visible even
when some requested rows are present.

Redact credentials, tokens, and setup values from diagnostics. Report process
identifiers, error categories and safe artifact references.

## Product references

- [Project Management configuration in Oracle Fusion Cloud 26D](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapex/overview-of-project-management-configuration.html)
- [Functional Setup Manager CSV packages in Oracle Fusion Cloud 26D](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html)
- [Import setup data for a task in Oracle Fusion Cloud 26D](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/Task_CSV_Import.html)
