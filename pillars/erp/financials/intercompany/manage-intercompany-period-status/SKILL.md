---
skill_id: "erp.financials.intercompany.manage-intercompany-period-status"
name: "Manage Intercompany Period Status Setup Task Guidance"
description: "Validates Manage Intercompany Period Status setup data against its FSM CSV contract and routes eligible packages through existing FSM workflows."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Intercompany"
functional_area_code: "FIN_INTERCOMPANY_DEPLOYED"
task_code: "FUN_MANAGE_INTERCOMPANY_PERIOD_STATUS"
task_name: "Manage Intercompany Period Status"
parent_skill_id: "erp.financials.intercompany"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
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
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/intercompany/manage-intercompany-period-status/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/intercompany/manage-intercompany-period-status/current/"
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

# Manage Intercompany Period Status Setup Task Guidance

## Purpose

Prepare and review Functional Setup Manager (FSM) CSV setup data for Manage
Intercompany Period Status. Use the [FSM CSV contract](references/fsm-csv-contract.md)
to identify the package, validate its structure, and decide whether it is
ready for the existing FSM import workflow.

## Resolve scope

Use the parent Intercompany skill to resolve project scope. Select the
Financials offering, Intercompany functional area, and Manage Intercompany
Period Status task. Match task code `FUN_MANAGE_INTERCOMPANY_PERIOD_STATUS`.
For a task-scoped package, verify the task and business-object identity in
`ASM_SETUP_CSV_METADATA.xml` before checking `FUN_INTERCO_PERIOD_STATUS.csv`.

## Validate setup data

1. Use `shared.setup-export.task-level-export` when the project needs a fresh
   task export or schema template. Keep exports in the selected project.
2. Use `shared.validation.setup-data-validator` to review package identity,
   CSV headers, row widths, and data-row count. Record a header-only file as
   schema evidence and stop the import route when it contains no data rows.
3. For populated data, compare the calendar, period type, transaction type,
   and period references with the project baseline and target evidence via
   `shared.validation.reference-data-validator`. Check the data types and
   report conflicting rows. Confirm required fields, accepted status values,
   and update behavior from applicable target evidence before relying on them.
4. Record package identity, row count, expected setup scope, validation
   findings, and import readiness. Save redacted results and run evidence
   through the declared project artifact and state services.

## Import and verify setup data

For a populated package that passes validation, use `core.data-loader` in
`FSM` mode. Pass the complete approved task ZIP to the existing workflow.
That workflow owns target selection, approval, upload, and import diagnostics.
Preserve the companion metadata and original CSV layout through the handoff.

After import, review the terminal process result. Compare a verified task
export or other reviewed target evidence with the approved setup records.
Record discrepancies, partial results, and request or process IDs. Follow
Data Loader recovery guidance before retrying an uncertain or failed load.

This workflow covers setup records. Treat a request to invoke Copy GL Periods,
Open Period, Close Period, or Sweep Transactions as a capability gap and stop
that request at routing. The FSM upload supplies setup data only.

## Inputs and outputs

Use the implementation objective, project context, task scope, and setup-data
artifact to produce the task plan, setup-data route, validation checkpoints,
skill-run record, and token-usage record declared in the manifest.
