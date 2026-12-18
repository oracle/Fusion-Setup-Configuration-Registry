---
skill_id: "erp.financials.general-ledger.manage-autopost-criteria-sets"
name: "Manage AutoPost Criteria Sets Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage AutoPost Criteria Sets under the General Ledger functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "General Ledger"
functional_area_code: "ORA_FIN_GENERAL_LEDGER"
task_code: "GL_MANAGE_AUTOMATIC_POSTING_CRITERIA_SETS"
task_name: "Manage AutoPost Criteria Sets"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/manage-autopost-criteria-sets/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/manage-autopost-criteria-sets/current/"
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
  - "Writes project-scoped previews, validation evidence, decisions and run records through the framework."
required_privileges:
  - "Authorized access to the selected FSM setup task and its import/export operations."
  - "Public ADF reference GET access; applicable resources document FUN_GET_ENTERPRISE_STRUCTURES_REST_SERVICE_PRIV. Confirm actual target authorization without inferring roles from HTTP status."
---

# Manage AutoPost Criteria Sets Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage AutoPost Criteria Sets` under `General Ledger`.

## Setup Task Skill Contract

- task_code: `GL_MANAGE_AUTOMATIC_POSTING_CRITERIA_SETS`
- task_name: `Manage AutoPost Criteria Sets`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage AutoPost Criteria Sets` under `General Ledger`.

## Setup Task Metadata

- Task name: `Manage AutoPost Criteria Sets`
- Task code: `GL_MANAGE_AUTOMATIC_POSTING_CRITERIA_SETS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Resolve retained template-only export context as defined in ora-resource/ora_input_validation.md. A run without valid context acquires a fresh template through shared.setup-export.task-level-export; subsequent cases may reuse that validated source. Use REST for current-state checks and full task-data export only as the declared comparison fallback.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `General Ledger`
- Setup task name: `Manage AutoPost Criteria Sets`
- Setup task code: `GL_MANAGE_AUTOMATIC_POSTING_CRITERIA_SETS`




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

This task defines AutoPost criteria sets; it does not execute AutoPost Journals. Catalog hierarchy: ERP / Financials / General Ledger. Financials is the catalog offering and General Ledger the functional area.

1. Collect a new set name, optional description, explicit selection criteria and priorities, enabled/approval choices, all-versus-limited processing and optional date offsets. Do not copy a similar set, infer All scope, require an existing AutoPost set, or create dependency records implicitly.
2. Resolve explicit context for a successfully validated pristine header-only FSM template for this task and target. A run without such context acquires a fresh template-only export through shared.setup-export.task-level-export. Later batches, runs or requests may reuse the selected source after provenance, target/task, release/schema, header/type and ZIP/XML checksum checks. Missing, invalid, ambiguous or incompatible context, or an explicit fresh instruction, requires fresh acquisition. Reject metadata-only COMPLETED_ERRORS results and do not select an arbitrary older package. Record an append-only template-receipt.json under the acquiring task/run artifact directory and link it from every consuming run. Preserve metadata bytes unchanged. Full data exports are comparison/authoring evidence, not execution templates; reuse never carries forward current references, duplicates or import approval.
3. Resolve required references through public ADF GETs first. Use the verified BOSS GET resolvers in ora_reference_lookups.md for definition identity, duplicates and supported-field comparisons. Use full task-data export only when the required REST read is unavailable or lacks required data, and the separately authorized shared export fallback passes its prerequisites. Record why REST was insufficient and the exact comparison scope. If neither route yields complete evidence, stop the dependent decision. Do not mine another definition for input defaults.
4. Generate GL_AUTO_POST_SET_DEF.csv (parent) and ORA_GL_AUTO_POST_SET_OPTION_DEF.csv (children), preserving template header order and compatible metadata XML. Parent XML path /AutomaticPostingSetVO/AutomaticPostingSetVORow has NodeSequence 1. Child /AutomaticPostingSetVO/AutomaticPostingSetVORow/AutomaticPostingOption/AutomaticPostingOptionVORow has NodeSequence 2. The child parent-name column is not listed in XmlAttributeList; preserve it from the CSV baseline. CSV order and XML attribute order differ. Preserve each confirmed baseline order by default; never sort attribute names independently of their types. Keep ASM_SETUP_CSV_METADATA.xml unchanged. Earlier isolated ordering diagnostics did not resolve the failure; do not carry them into the reusable execution contract. A source-supported backend correction must be deployed and pass a bounded pilot with complete independent read-back before lifting the affected target gate. Blank audit and optional DFF fields; never import unrelated export rows.
5. Hand the native FSM ZIP to core.data-loader with exact task context and FSM mode. Data Loader owns package validation, the Task Hook, immutable preview, required project Run Book binding, approval, shared FSM import adapter and submission. Do not invoke the adapter directly after a chat permission.
6. After acceptance, use the separate requested Data Loader status workflow, inspect ProcessLog, and compare current BOSS reads of the parent and every linked criterion for all supported business fields. Use an authorized complete alternate source for requested fields the views omit. Development tests may reopen the authorized FSM task UI. Saving a set, enabling it, importing it or reaching the rule READY terminal does not execute posting. Never click Generate as a definition-verification shortcut.

UI/export-verified scope includes Actual and All balance selections, explicit All-valued selection, both submission modes and date offsets. Encumbrance is a documented/UI choice whose E mapping still requires same-task import verification. Successful live import round-trip coverage is a separate gate from UI/export mapping evidence. A specific ledger, ledger set or period adds only its required reference checks. Update requests need explicit field-level scope and a complete exact current baseline; renames and destructive child changes are outside the verified create envelope. Keep all run names, environment settings, OAuth configuration, IDs and test evidence in the ignored project workspace.

The prepared create contract must be verified by successful import and independent read-back in the selected target before it is reported as live-verified. UI/export mapping evidence alone is insufficient; failed or blocked imports retain that limitation.

## Updates and staged requests

A request to create the parent now and provide conditions later remains a project draft until at least one criterion is supplied. Native FSM testing rejected a disabled parent-only set with GL-781527; exact current-state reconciliation found no saved parent. Retain provided inputs and collect the first criterion, then create the complete set. Never invent All selections or claim the rejected parent exists. When the user returns, distinguish the draft from an existing exact-key definition. Complete a draft through create; route changes to a saved definition through update.

For an explicit update or add-criteria request, obtain a fresh complete exact current baseline through the declared REST reads and only the necessary authorized export fallback. Merge requested changes into that baseline, retain unrelated fields and existing criteria, and validate the complete desired state. Do not apply create defaults to retained values. Preview the field changes and added/retained children; submit through the normal Data Loader lifecycle and verify all retained and new values afterward. A bounded same-key description update plus one additive child was verified through native import and independent read-back; the input resource records its precise coverage. An identical requested addition is a no-op; ambiguity, missing current state or an unsupported merge contract blocks mutation. Renames, key changes and destructive child edits require separate verified support. See the owning input, lookup, defaulting and design resources for gates and evidence limits.

## Guided reference input

When a basic LOV value is missing, uncertain or has no exact match, use Guided LOV choices in ora-resource/ora_reference_lookups.md: show candidates, collect an explicit selection, then run the exact resolver again before normal import validation. This read-only intake needs no FSM export or complete payload. It does not supply business defaults or authorize an import. Account combinations and account-filter values remain user-provided; never offer or automatically select account combinations.

## Task Resource Read Order

Read ora-resource/ora_input_validation.md, ora_reference_lookups.md, ora_dependency_readiness.md, ora_defaulting_rules.md, ora_design_enforcement.md and ora_error_handling.md. Use core.data-loader.task-hook to resolve and evaluate the task-node registry and its returned execution guide. The registry controls task-rule validation; core.data-loader owns writes.

## Runtime Evidence and Recovery

Persist normalized business inputs, source provenance, resolver receipts, per-node outcomes, preview and authorized execution results in the active project. Register downstream artifacts, update validation and skill-run state, and append token usage through the declared project services. Keep user choices separate from defaults and label untested import combinations explicitly. Delegate authentication, bounded reads, submission, polling intervals, timeouts and redaction to the owning core/shared skills; never implement parallel transport or retry logic in this task. On import/export failure, inspect the existing process log, reconcile uncertain side effects, and stop automatic mutation replay. A server HelperContext initialization error is not evidence of an invalid user field and must not trigger invented payload corrections or a success claim.
