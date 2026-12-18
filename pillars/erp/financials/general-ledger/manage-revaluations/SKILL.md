---
skill_id: "erp.financials.general-ledger.manage-revaluations"
name: "Manage Revaluations Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Revaluations under the General Ledger functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "General Ledger"
functional_area_code: "ORA_FIN_GENERAL_LEDGER"
task_code: "GL_CREATE_REVALUATION_DEFINITION"
task_name: "Manage Revaluations"
parent_skill_id: "erp.financials.general-ledger"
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
  - "requested_definition_and_child_options"
  - "explicit_business_scope_and_reference_choices"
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
  - "core.data-loader.task-hook"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/manage-revaluations/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/manage-revaluations/current/"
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
  - "Delegates authorized FSM task exports and definition imports to shared export and core Data Loader; may create or update the explicitly approved setup records."
  - "Fusion may dynamically insert complete user-supplied account combinations inside the approved Revaluation import when enabled and valid; this skill never invokes a separate account-creation skill."
  - "Writes project-scoped previews, validation evidence, decisions and run records through the framework."
required_privileges:
  - "Authorized access to the selected FSM setup task and its import/export operations."
  - "Public ADF reference GET access; applicable resources document FUN_GET_ENTERPRISE_STRUCTURES_REST_SERVICE_PRIV. Confirm actual target authorization without inferring roles from HTTP status."
---

# Manage Revaluations Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Revaluations` under `General Ledger`.

## Setup Task Skill Contract

- task_code: `GL_CREATE_REVALUATION_DEFINITION`
- task_name: `Manage Revaluations`
- parent_skill_id: `erp.financials.general-ledger`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `General Ledger`
- functional_area_code: `ORA_FIN_GENERAL_LEDGER`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Revaluations` under `General Ledger`.

## Setup Task Metadata

- Task name: `Manage Revaluations`
- Task code: `GL_CREATE_REVALUATION_DEFINITION`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Resolve retained template-only export context under ora-resource/ora_input_validation.md. A run with no validated context acquires a fresh export through shared.setup-export.task-level-export. Subsequent batches, runs or requests may reuse the selected pristine export when its context and compatibility checks pass. Use REST for current-state checks and full task-data export only as the declared comparison fallback.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `General Ledger`
- Setup task name: `Manage Revaluations`
- Setup task code: `GL_CREATE_REVALUATION_DEFINITION`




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

Use the parent functional-area skill `erp.financials.general-ledger` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Verified Authoring and Execution Contract

This task owns General Ledger currency-revaluation definitions, not asset revaluation or Foreign Exchange FX Revaluation Setups. The catalog hierarchy is ERP / Financials / General Ledger (Financials is the offering and General Ledger the functional area). Preserve this catalog-backed hierarchy even when a request reverses the labels.

1. Collect a new name, chart, currency scope, explicit daily or User conversion type and conditional rate, selected gain/loss accounts, explicit account filters or a supported explicit parent-only/defer-ranges request, optional description, roll-forward days, PTD/YTD basis and automatic-post choice. A missing reference must be requested or resolved; another revaluation is never a configuration template. Gain/loss combinations are user-provided. Complete segment arrays go directly into the approved FSM payload for native validation and supported dynamic insertion; never dispatch a separate account-combination creation flow. ID inputs still require segment resolution.
2. Before generating data, resolve explicit context for a successfully validated pristine template-only export for this task and target. If a run has no such context, acquire a fresh template-only export through shared.setup-export.task-level-export. Once acquired, later batches, runs or requests may reuse it while provenance, task/target identity, release/schema, headers/types and ZIP/XML checksums validate. Do not select arbitrary historical packages because a file exists. Missing/invalid/incompatible context or an explicit fresh-export request requires fresh acquisition. Populate working CSV copies and preserve ASM_SETUP_CSV_METADATA.xml byte-for-byte. Record the selected receipt and reuse checks in each consuming run; template reuse never carries forward current reference/duplicate results or import approval. Full data exports remain authoring/comparison evidence.
3. Resolve required references through public ADF GETs first. Use the verified BOSS GET resolvers in ora_reference_lookups.md for definition identity, duplicates and supported-field comparisons. Use full task-data export only when the required REST read is unavailable or lacks required data, and the separately authorized shared export fallback passes its prerequisites. Record why REST was insufficient and the exact comparison scope. If neither route yields complete evidence, stop the dependent decision. Do not mine another definition for input defaults.
4. Generate GL_CURR_REVALUATION_DEF.csv followed by ORA_GL_REVALUATION_RANGE.csv and compatible ASM_SETUP_CSV_METADATA.xml. Parent XML path is /CurrencyRevaluationVO/CurrencyRevaluationVORow (NodeSequence 1); child path is /CurrencyRevaluationVO/CurrencyRevaluationVORow/RevalRanges/RevalRangesVORow (NodeSequence 2). XML attribute order is not necessarily CSV header order. Use the actual baseline order for each representation, generate only requested rows, and preserve quoted multiline segment/XML cells.
5. Route native FSM ZIP validation and submission through core.data-loader with the exact task context, dataloader_import_mode FSM and Task Hook rule plan. The shared FSM import adapter is Data Loader-owned; never call it directly to bypass the immutable preview, project Run Book or approval checks. Keep technical payload generation outside ora-resource rule processors.
6. After acceptance, use a separate core.data-loader status operation when requested, read ProcessLog and compare current definition evidence to the intended parent and every child. BOSS verifies identity and range linkage/flags but omits account-range expressions; complete range verification still requires an authorized source covering those fields. Development verification may also reopen the authorized FSM UI. A rule READY terminal means preflight only. Never click Generate or schedule/post journals merely to verify saved setup.

Supported create envelope: daily-rate definitions and User-rate definitions with explicit rate and disabled roll-forward mapping, explicit all/specific currency, PTD/YTD and simple verified account filters. Requested updates require an exact current baseline and explicit field-level approval; no silent rename, child deletion or legacy-rate conversion. Keep runtime environment, OAuth details, record names, IDs, exports and test evidence in the ignored project workspace.

The prepared create contract must be verified by successful import and independent read-back in the selected target before it is reported as live-verified. UI/export mapping evidence alone is insufficient; failed or blocked imports retain that limitation.

## Updates and staged requests

An explicit parent-first request within the verified compatible daily-rate/all-currencies FSM envelope may save a complete valid parent with a header-only ranges CSV. Verify one saved parent and zero ranges, and report parent saved with range setup pending. Omitted ranges alone do not select this mode; incomplete parent inputs or an unverified mode remain a project draft. Do not invent an All-account condition or execute revaluation. When the user returns with ranges, resolve the exact saved parent and its fresh preservation baseline, then add supported ranges in a separate same-key FSM update with normal validation and approval. A bounded zero-range create followed by a separate first-Equals-range import passed native status and complete parent/range read-back with the same parent identity. Distinguish an unsaved draft from an existing target; never silently create another parent.

For an explicit update or add-ranges request, obtain a fresh complete exact current baseline through the declared REST reads and only the necessary authorized export fallback. Merge requested changes into that baseline, retain unrelated fields and existing ranges, and validate the complete desired state. Do not apply create defaults to retained values. Preview the field changes and added/retained children; submit through the normal Data Loader lifecycle and verify all retained and new values afterward. A bounded same-key description update plus one additive child was verified through native import and independent read-back; the input resource records its precise coverage. An identical requested addition is a no-op; ambiguity, missing current state or an unsupported merge contract blocks mutation. Renames, key changes and destructive child edits require separate verified support. See the owning input, lookup, defaulting and design resources for gates and evidence limits.

## Guided reference input

When a basic LOV value is missing, uncertain or has no exact match, use Guided LOV choices in ora-resource/ora_reference_lookups.md: show candidates, collect an explicit selection, then run the exact resolver again before normal import validation. This read-only intake needs no FSM export or complete payload. It does not supply business defaults or authorize an import. Account combinations and account-filter values remain user-provided; never offer or automatically select account combinations.

## Task Resource Read Order

Read ora-resource/ora_input_validation.md, ora_reference_lookups.md, ora_dependency_readiness.md, ora_defaulting_rules.md, ora_design_enforcement.md and ora_error_handling.md. Use core.data-loader.task-hook to resolve and evaluate the task-node registry and its returned execution guide. The registry controls task-rule validation; core.data-loader owns writes.

## Template Export Procedure

Resolve the selected project, target and run context first. A run with no validated template context acquires a fresh template-only export. With retained context, resolve its template-receipt.json through an explicit consuming-run link or the artifact index, then apply the Input Validation provenance and compatibility checks before reuse. A new request alone does not invalidate retained validated context; a context-free run must not search for an arbitrary older package to avoid fresh acquisition. Do not use a populated export or an import ZIP as the execution template.

After the owning workflow's export prerequisites and approval pass, run the task-level orchestrator from the repository root, substituting the selected project ID:

```text
python -X utf8 shared/setup-export/task-level-export/scripts/export_setup_task_csv.py --task-code GL_CREATE_REVALUATION_DEFINITION --offering-name Financials --functional-area-name "General Ledger" --project-id {project_id} --template-only --token-cache auto --wait-seconds 60 --poll-interval 10
```

The orchestrator creates the default project export directory. If selecting a custom `--output-dir`, create and validate that project export directory before submission. Retain the returned ProcessId immediately. To resume polling or recover a download, use `get_setup_task_csv_export_result.py` for that same ProcessId with `--template-only`, `--output` and `--log-output` set to explicit project export paths. That result helper does not accept `--project-id`. Retrieve `ProcessLog` with its `--download-log` option; inspect the content rather than inferring its format from a filename. A local save failure after submission requires recovery of the existing process, not another export POST.

Before using the new template, require metadata ProcessStatus COMPLETED, both task CSV members, valid nonduplicate headers, no business rows, and compatible parent/child mappings and types. Check the process log for object failures even if the CLI exits zero or reports an unknown outer StatusCode. Register the pristine ZIP and an append-only `template-receipt.json` under `project/{project_id}/artifacts/pillars/erp/financials/general-ledger/manage-revaluations/{request_id}/`; record the fields required by Input Validation and link the receipt in the consuming run. Retain explicit context and record compatibility/integrity checks for each later consuming run; no current-data or approval reuse is implied. A failed fresh export cannot become a valid template. Native serializer failure must be reported separately from local command or file-persistence errors; neither proves invalid revaluation business inputs.

## Runtime Evidence and Recovery

Persist normalized business inputs, source provenance, resolver receipts, per-node outcomes, preview and authorized execution results in the active project. Register downstream artifacts, update validation and skill-run state, and append token usage through the declared project services. Keep user choices separate from defaults and label untested import combinations explicitly. Delegate authentication, bounded reads, submission, polling intervals, timeouts and redaction to the owning core/shared skills; never implement parallel transport or retry logic in this task. On import/export failure, inspect the existing process log, reconcile uncertain side effects, and stop automatic mutation replay. A server HelperContext initialization error is not evidence of an invalid user field and must not trigger invented payload corrections or a success claim.
