---
skill_id: "erp.financials.general-ledger.manage-journal-reversal-criteria-sets"
name: "Manage Journal Reversal Criteria Sets Setup Task Guidance"
description: "Prepare and validate General Ledger journal reversal criteria set definitions, resolve native category keys and reversal choices, and route native FSM exports/imports through the shared export and Data Loader workflows."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "General Ledger"
functional_area_code: "ORA_FIN_GENERAL_LEDGER"
task_code: "GL_MANAGE_JOURNAL_REVERSAL_CRITERIA_SETS"
task_name: "Manage Journal Reversal Criteria Sets"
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
version: "0.2.0"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/manage-journal-reversal-criteria-sets/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/manage-journal-reversal-criteria-sets/current/"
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
    - "26.10; user-confirmed unchanged through 27.04, subject to current target metadata validation"
side_effects:
  - "Writes project-scoped task plans, validation evidence, previews and run records."
  - "Delegates authorized native FSM exports and explicitly approved definition imports to the owning shared export and core Data Loader workflows."
required_privileges:
  - "Authorized access to the selected FSM task and its export/import operations."
  - "Read access and approved BOSS OAuth scope for the declared category and ERP lookup resources; confirm actual target metadata and authorization."
---

# Manage Journal Reversal Criteria Sets Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Journal Reversal Criteria Sets` under `General Ledger`.

## Setup Task Skill Contract

- task_code: `GL_MANAGE_JOURNAL_REVERSAL_CRITERIA_SETS`
- task_name: `Manage Journal Reversal Criteria Sets`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Journal Reversal Criteria Sets` under `General Ledger`.

## Setup Task Metadata

- Task name: `Manage Journal Reversal Criteria Sets`
- Task code: `GL_MANAGE_JOURNAL_REVERSAL_CRITERIA_SETS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `General Ledger`
- Setup task name: `Manage Journal Reversal Criteria Sets`
- Setup task code: `GL_MANAGE_JOURNAL_REVERSAL_CRITERIA_SETS`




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

## Confirmed Definition Contract

Use the confirmed input, dependency, lookup, defaulting, design and error rules in the task-local resources below. They retain all 54 native FSM attributes, including 32 DFF attributes inventoried without validation. FSM owns audit fields, generated identifiers, internal references, the transient HeaderFlag and native derivations. Do not request those as user inputs or select C/E to force an operation.

The business outcome is a reusable criteria-set definition. Ledger assignment belongs to Specify Ledger Options. Defining a set does not run AutoReverse, generate journals or post them. Rename, deletion, category reassignment, clears outside the qualified native CSV cases and nondefault security changes remain outside the supported preparation envelope. Updates retain the complete saved child baseline; an omitted child is not a deletion instruction.

## Task Resource Read Order

1. [Input validation and full FSM attribute inventory](ora-resource/ora_input_validation.md).
2. [Reference lookup contracts](ora-resource/ora_reference_lookups.md).
3. [Dependency readiness](ora-resource/ora_dependency_readiness.md).
4. [Native defaults and derivations](ora-resource/ora_defaulting_rules.md).
5. [Design enforcement](ora-resource/ora_design_enforcement.md).
6. [Error handling and evidence boundaries](ora-resource/ora_error_handling.md).

Use `core.data-loader.task-hook` to resolve the compiled task-node registry and follow its returned execution guide. Task validation success means the applicable checks passed; it is not an import approval or successful Fusion execution.

## Preparation and Execution

1. Resolve exact project/target, operation, set name and requested category-level business changes. Use the normal implementation router for an implementation request. Keep the author's reference export separate from executable candidates.
2. Acquire the compatible native task package through `shared.setup-export.task-level-export`. For updates, require a fresh complete exact-parent baseline and every linked child. Resolve current identity, categories and codes through the named resource contracts. Preserve exact keys and unrelated baseline content; identical desired state returns `no_change` without an import.
3. Prepare only the requested parent scope in `ORA_GL_AUTO_REVERSE_CRITERIA_DEF.csv` and `GL_AUTO_REVERSE_DEF.csv`, retaining native headers, associations and `ASM_SETUP_CSV_METADATA.xml`. Do not add ID/version columns or replay the populated reference export. The enclosing runbook and native tooling own processing and payload construction; the resource graph owns task-rule validation.
4. Delegate import to `core.data-loader` with the exact catalog task and FSM mode. It owns preflight, Task Hook, immutable preview/archive digest, Run Book binding, approval and adapter invocation. Never invoke a native import service directly or create task-local transport code. This skill does not edit core or loader configuration.
5. After an authorized import, use the owning status workflow, inspect ProcessLog and obtain a fresh complete native export. Compare every requested/retained parent business value and child association/value, keeping managed audit fields out of business differences. Reconcile warnings and partial results before proposing a correction; no automatic mutation replay.

## Qualification and Evidence

The 26.10 authoring target and unchanged behavior through 27.04 are user-confirmed. Source/UI mappings and REST-only native category-key/code resolution were verified. Native create and a same-key update with a complete saved child baseline passed import and independent full export comparison on runtime 11.13.27.04.0. The positive create matrix verified all nine supported period/date combinations, S/C methods, coherent N/R/P option/flag pairs, a 30-character ASCII name, a 150-character ASCII description and short quoted multiline UTF-8 text.

The user confirmed the subsequent native QA findings. A full-baseline update cleared the optional description through a blank CSV cell and changed an ordinary category from NEXT_PERIOD/FIRST_DAY/P/Y/Y to NO_DEFAULT/blank/N/N/N, retaining its method and all children. A separately omitted saved nondefault child was retained unchanged; production preparation still requires every saved child. A deliberately nonexistent category was skipped with a native warning while the new parent and native category defaults persisted, despite Data Loader success counters. Keep the missing-category preflight blocker and reconcile native logs plus saved state before any correction.

Only the described blank-cell representation and transition are qualified. Omitted business columns, alternative null encodings, other explicit-clear transitions, general sparse-create/update behavior and internal derived-field setter order remain gated. Final-state success does not establish internal setter order. Record the actual tested release and exact scope; do not label unrun cases passed or imply atomic rollback.

The first native create pilot failed mandatory validation when both stored automatic-reversal flags were blank despite a supplied AutorevUIFlag. Independent reconciliation confirmed that the parent and native default children persisted despite failed-load counters. Native CSV preparation must carry the consistent required Y/N pair defined in the input/defaulting resources. This is a confirmed transport-requiredness finding, not permission for independent flag choices. Preserve failed evidence and reconcile partial state before any separately approved correction; the observed corrective same-key update succeeded only after that reconciliation and fresh approval.

Keep tenant-specific records, private source provenance, raw responses, exports, test cases/results and spreadsheet review evidence in the active ignored project workspace. Register durable artifacts and update run/state records; the spreadsheet remains the review/test-evidence record. Reusable guidance contains no environment URLs or tenant values. Generated rule readiness is validation readiness, separate from live-import qualification.
