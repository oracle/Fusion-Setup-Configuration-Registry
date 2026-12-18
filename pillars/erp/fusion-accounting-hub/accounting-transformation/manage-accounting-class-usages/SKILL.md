---
skill_id: "erp.fusion-accounting-hub.accounting-transformation.manage-accounting-class-usages"
name: "Manage Accounting Class Usages Setup Task Guidance"
description: "Plan, export, validate and route native FSM changes for Accounting Class Usages, including process ownership, usage definitions, ledger scope and accounting-class assignments."
layer: "pillar"
pillar: "ERP"
offering: "Fusion Accounting Hub"
functional_area: "Accounting Transformation"
functional_area_code: "ORA_FIN_ACCOUNT_TRANSFORM"
task_code: "XLA_MANAGE_ACCOUNTING_CLASS_USAGES"
task_name: "Manage Accounting Class Usages"
parent_skill_id: "erp.fusion-accounting-hub.accounting-transformation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP fusion accounting hub pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "target_fsm_specification"
  - "target_baseline_and_reference_evidence"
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
  - "core.runbook"
uses_core:
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/manage-accounting-class-usages/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/manage-accounting-class-usages/current/"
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
  - "Reads missing application, ledger or accounting-class reference values through the core Fusion REST client when selected."
  - "Delegates authorized task exports to shared setup export and approved imports to core Data Loader; validation itself starts no Fusion operation."
  - "Persists plans, validation evidence and run records in the active project."
required_privileges:
  - "Read access to each selected reference resource in the target environment."
  - "Target privileges for the selected FSM task/export and approved native import; core owns runtime authorization checks."
---

# Manage Accounting Class Usages Setup Task Guidance

## Purpose

Manage the accounting-class groups used by post-accounting processes to select
subledger journal lines. The model has a process, usage definitions optionally
scoped to a ledger, and accounting-class assignments. Support discovery, native
export and validated create/copy/update proposals; a delete requires proven
target-native delete semantics.

## Setup Task Skill Contract

- task_code: `XLA_MANAGE_ACCOUNTING_CLASS_USAGES`
- task_name: `Manage Accounting Class Usages`
- parent_skill_id: `erp.fusion-accounting-hub.accounting-transformation`
- pillar: `ERP`
- offering: `Fusion Accounting Hub`
- functional_area: `Accounting Transformation`
- functional_area_code: `ORA_FIN_ACCOUNT_TRANSFORM`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

On the **Edit Accounting Class Usage** page, the header identifies the
post-accounting process. Each row in **Usages** identifies a usage definition.
The lower **Accounting Class Assignments** table belongs to the selected usage.
Interpret requests in that scope using the [edit-page field map](ora-resource/ora_input_validation.md#edit-page-field-map).

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Accounting Class Usages` under `Accounting Transformation`.

## Setup Task Metadata

- Task name: `Manage Accounting Class Usages`
- Task code: `XLA_MANAGE_ACCOUNTING_CLASS_USAGES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Enter through `router.implementation-router`. Bind the active project, Run Book, target environment and exact
   task through `core.runbook`. Read this skill and all resources below. Skill
   authoring or planning is not authorization to log in, export or import.
2. At the workflow's export step, delegate to
   `shared.setup-export.task-level-export`. Establish native target-supported
   process/owner criteria and scope before dispatch. Save specifications and
   baseline exports beneath the active project's `exports/` directory.
3. Use target-native specification/package evidence for field mapping and current
   target exports for the process, usage and ledger baseline. Resolve
   accounting-class codes and display meanings using the
   [target accounting-class lookup](ora-resource/ora_reference_lookups.md#accounting-class-labels).
4. Validate setup and reference data with
   `shared.validation.setup-data-validator` and
   `shared.validation.reference-data-validator`. Evaluate the compiled task graph
   and its source tables; a structurally ready graph is not runtime preflight.
5. Before Data Loader preflight, apply requested intent to the baseline and prepare
   only the requested exact native rows with required relationships/metadata.
   Author the native input ZIP under the ignored project artifacts before handing
   its path to core. Follow [Native source preparation](ora-resource/ora_input_validation.md#native-source-preparation).
6. Route the native source through `core.data-loader` in FSM mode using the
   active project/task binding. Keep `businessObject` empty for this native task.
   Core retains the final immutable ZIP and verifies its file-based preflight.
   Invoke the `data-load` Task Hook for the bound task and evaluate its rules
   against that ZIP. Build the preview with its `archiveSha256` and ordered
   `ruleResults`. After approval, use `approve-data-load-preview` and
   `verify-approved-data-load-archive`. Pass the returned envelope unchanged
   as `--task-validation-envelope` alongside `--approved-preflight-envelope`
   when core submits the same archive. Follow the
   [Data Loader Task Hook workflow](../../../../../core/data-loader/SKILL.md#task-hook-routing).
7. Initiation, status and verification are separate operations. After initiation,
   return core’s `Data Load In Progress` report and retain the request/content ID.
   On a later explicit status request, report core’s current result for that ID
   and stop. For failed or partial results, report the available diagnostics.
   After terminal success, a verification request uses a fresh scoped FSM export
   to compare requested keys, changed values and unchanged related setup.
8. For a test mutation, capture exact originals and a supported inverse before
   execution. Cleanup/restore follows the same validation, approval, explicit
   status and fresh-export verification gates. Do not overwrite concurrent edits
   or infer deletion from an absent input row. Keep unresolved cleanup visible.

Use this task metadata when invoking those skills:

- Offering: `Fusion Accounting Hub`
- Functional area / Setup Object: `Accounting Transformation`
- Setup task name: `Manage Accounting Class Usages`
- Setup task code: `XLA_MANAGE_ACCOUNTING_CLASS_USAGES`




## Resource Read Order

1. [Input validation](ora-resource/ora_input_validation.md)
2. [Dependency readiness](ora-resource/ora_dependency_readiness.md)
3. [Reference evidence](ora-resource/ora_reference_lookups.md)
4. [Defaulting](ora-resource/ora_defaulting_rules.md)
5. [Design enforcement](ora-resource/ora_design_enforcement.md)
6. [Error handling](ora-resource/ora_error_handling.md)
7. [Compiled rule registry](ora-resource/ora_rule_registry.json)

These resources own task-local rules. Core owns authentication, native artifact
preflight, upload, initiation, status and diagnostics. Runbooks own orchestration;
this pillar does not call internal Java services, SQL or UI fallbacks.

## Product References

Use the [FSM CSV layout](ora-resource/ora_input_validation.md#fsm-csv-layout)
to reconcile native members, translation rows and parent references against the target export.

- [Accounting Class Usages, 26D](https://docs.oracle.com/en/cloud/saas/financials/26d/faisl/accounting-class-usages.html):
  process and usage definitions, ledger scope and copying.
- [Considerations for Migrating Accounting Rules, 26D](https://docs.oracle.com/en/cloud/saas/financials/26d/faisl/considerations-for-migrating-accounting-rules.html):
  full migration includes usages across applications despite application selection.

Consult the documentation for the target release and verify supported operations
and field representations against its current FSM specification.

## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`
- `target_fsm_specification`
- `target_baseline_and_reference_evidence`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Reviewers: the responsible ERP Pillar Lead/SME and an FSCR A-Team/core reviewer.

Use the parent functional-area skill `erp.fusion-accounting-hub.accounting-transformation` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
