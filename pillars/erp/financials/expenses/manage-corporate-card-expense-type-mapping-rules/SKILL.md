---
skill_id: "erp.financials.expenses.manage-corporate-card-expense-type-mapping-rules"
name: "Manage Corporate Card Expense Type Mapping Rules Setup Task Guidance"
description: "Generate an environment-populated Excel input workbook, validate corporate card feed-code mapping rules and prepare exact-task FSM Create/Edit candidates through governed Run Book and Data Loader workflows."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Expenses"
functional_area_code: "FIN_EXPENSES_DEPLOYED"
task_code: "EXM_MANAGE_CORPORATE_CARD_EXPENSE_TYPE_MAPPING_RULES"
task_name: "Manage Corporate Card Expense Type Mapping Rules"
parent_skill_id: "erp.financials.expenses"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.3.1"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-corporate-card-expense-type-mapping-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-corporate-card-expense-type-mapping-rules/current/"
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
  - "Writes project-local lookup snapshots, input/correction workbooks and candidate artifacts."
  - "Selects shared task exports and core read-only lookup requests at declared workflow steps."
  - "Delegates separately approved Fusion imports to core.data-loader."
required_privileges:
  - "Read Expenses lookup types/codes and export the selected FSM task."
  - "Manage Corporate Card Expense Type Mapping Rule for separately approved execution."
---

# Manage Corporate Card Expense Type Mapping Rules Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Corporate Card Expense Type Mapping Rules` under `Expenses`.

## Setup Task Skill Contract

- task_code: `EXM_MANAGE_CORPORATE_CARD_EXPENSE_TYPE_MAPPING_RULES`
- task_name: `Manage Corporate Card Expense Type Mapping Rules`
- parent_skill_id: `erp.financials.expenses`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Expenses`
- functional_area_code: `FIN_EXPENSES_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Corporate Card Expense Type Mapping Rules` under `Expenses`.

## Workbook-first workflow

The workbook supports governed Create and forward Update for any source lookup
type verified in the selected environment and eligible for this task. A forward
Update can change one existing rule's default or existing mapping targets while
preserving the complete translation state. A separate Description update can
change text in one existing language when the derived state preserves every
other language. Root-only candidates, Clear and mixed requests remain blocked.
See [Create](references/create-workbook.md), [ordinary updates](references/ordinary-workbook.md)
and [Description updates](references/description-workbook.md).

A narrowly qualified complete-translation restoration
path is described in [translation restoration](references/translation-restoration.md).
It explicitly restores every selected-parent Description and SourceLang after
the root, without assuming worker language. Keep an earlier preservation failure
as a failure; restoration requires a new confirmed design and native
candidate-specific approval. Source qualification is not live acceptance.

Always generate and offer the implementor a fresh input Excel workbook before
asking for setup values. Follow [workbook intake](references/workbook-intake.md).
Do not send a static list of lookup values or ask the user to construct the form.
The generated greyscale workbook has Mapping Rules and Code Mappings input
sheets plus current lookup and per-rule language reference sheets. Its source-code dropdown depends
on the selected source type. A Description request requires an explicit
language. Existing rules use their own translation keys. New rules use
installed-language choices captured from the selected environment. No environment URL or internal source link is
included in the workbook or portable skill.

1. Resolve the project, exact task, environment, approved scope and durable state
   through the implementation router. Check catalog CSV support and export
   privilege. Use the declared shared export skill for fresh task data and
   template packages under the selected project's exports directory.
2. At reference refresh, select the core OAuth/REST client through
   scripts/refresh_references.py. Validate environment identity and output paths
   before network access. Pass --source-lookup-type for governed Create or
   Update. Verify all returned pages and compare the physical
   source code population to the all-rows finder. Use separate default and
   mapping-target card type choices. Authentication, transport or schema
   failure stops dependent generation with a classified diagnostic.
   For Create, select the independently verified installed-language capture
   described in [Create qualification](references/create-workbook.md).
3. Generate the workbook using scripts/intake_workbook.mjs and the installed
   spreadsheet runtime. Pass --python with the Python executable used for the
   observed export when supplying a Create capture. The local language helper
   independently reads the exact baseline and verifies that capture.
   Render it and give the actual XLSX link to the user.
   All lookup dropdowns come from current environment evidence. This skill does
   not embed a customer-populated workbook as a reusable asset.
4. Parse the returned workbook using scripts/workbook_intake.py. Refresh baseline
   and lookup evidence before candidate preparation. **Lookup validation is a
   required preflight check**, including supplied source types, source codes,
   mapped card types and every default in the exact candidate ZIP, including
   unchanged values. Never trust editable
   workbook reference tabs as evidence. Present cell-specific corrections.
5. Use scripts/prepare_candidate.py to repeat intake preflight and derive existing
   default or code-target edits and their complete translation dependencies, or
   route one supported existing-parent explicit-language Description request to
   the Description compiler. It invokes the portable FSM adapter's
   normalize/build/verify steps; standard validation includes the source-bound
   Description proof. Create preparation requires the bound language capture
   and performs exact ZIP preflight after deriving the complete translation
   population. Route Create and forward Update results marked
   `ready_for_governed_preflight` to the active Run Book and Data Loader
   preflight. Keep Description candidates that also change another language
   offline.
   Stop on Clear or mixed requests. Preserve unrelated rows and translations.
   `needs_input` and `no_change`
   stop without a package.
6. Follow the current core.runbook and core.data-loader contracts for the active
   task, immutable preview, candidate-specific approval and single submission.
   No direct REST/SOAP writes or browser saves are selected by this skill.
   Task Hook runs scripts/preflight_candidate.py against the exact candidate ZIP,
   current baseline and complete captured references, as well as structural
   adapter validation. For the forward Create/Update route pass
   `--require-governed-forward` with `--blueprint` and require
   `governedForwardEligible: true`. It evaluates these inputs locally; it never
   refreshes references, exports or submits recursively.
   For Create, complete-translation restoration or ordinary preservation, additionally
   pass the exact normalized --blueprint. The ordinary branch recomputes the
   requested changes and full derived closure from the bound baseline. A mode
   label alone is insufficient. No replacement locale or override is accepted.
7. Separate initiation, process result, fresh-export verification and Run Book
   synchronization. Apply the core retention policy. Require human task
   disposition; no automatic retry, completion or cleanup.

Nonproduction live evidence covers Create for `EXM_FUEL_TYPE` and
`EXM_MC_PRODUCT_CODE`. Create uses the user-selected Description languages and
supports omitted Description languages and blank new mapping targets. Verified
`EXM_MC_PRODUCT_CODE` round trips cover the default, an existing mapping
target and an explicit-language Description within the bounded inverse scope.
Determine eligible source types and values from the selected environment.
Verify each approved execution against a fresh exact-task export.
No deletion, end-date, rename, reparenting, direct translation-row editing, program assignment
or expense-template assignment is exposed by the workbook. Route other tasks
separately without discarding already valid input.

## Source-Backed Task Behavior

- A forward Description input proof reparses its exact same-project workbook and complete captured lookup snapshot. Normalize requires that canonical workbook path and SHA; normalized blueprint and preview request hashes must match it. General offline designs without input binding remain unadmitted.
- Input-bound Description standard candidate validation repeats exact-ZIP lookup preflight, including unchanged transmitted defaults. Only that candidate check emits a hash-bound exactZipLookupProof; the baseline/blueprint helper alone cannot establish candidate lookup success.
- The distinct bounded Description inverse requires every original affected physical translation to be already SourceLang=L with one uniform supported Description D0. A new inverse workbook requests L,D0 through seven-role descriptionReverse lineage and strict complete physical-state/identity checks. Only selected-root view text permits same-parent final-TL membership. This offline proof grants no generic rollback, persisted restoration claim, live admission or native approval.

- A rule has a required unique name and source lookup type, each at most 30 characters; name uniqueness is case insensitive. Description is optional and at most 240 characters. Existing rule names and source types cannot be changed through this workbook.
- Existing-rule Description edits require a language from that exact rule. Blank Description and language preserve translations. For a new rule, repeat the same name, source type and default on separate rows for distinct installed languages. Apply each Description only to its selected language.
- Source lookup types must belong to Expenses. A source code must uniquely resolve in its type, be enabled, and satisfy the Fusion database effective-date predicate. The scoped reader requires open source date bounds and uses the active Fusion finder for default eligibility. Mapping targets require enabled status. Exact ZIP preflight includes unchanged defaults. Workbook generation stops when the scoped reader cannot establish complete choices.
- A new rule uses the source-backed MISCELLANEOUS default only after validating that code in the environment. Blank edits preserve existing optional values; explicit Clear removes only a supported optional value. Existing target-domain literals are preserved.
- Child identity is the complete parent identity plus source code. Duplicate or orphan mappings are rejected. The workbook may prepare Create/Edit operations; it does not expose deletion, rename, reparenting or direct translation-row editing. Application ownership is derived and must be preserved.
- Current-data and template packages must match the exact task. Preserve unrelated setup and translations, validate the exact candidate ZIP and delegate separately approved execution to the active Run Book and Data Loader contracts. Offline validation does not prove live persistence.

## Rule read order and execution

Read [source boundaries](references/source-notes.md), then
[input validation](ora-resource/ora_input_validation.md),
[reference lookups](ora-resource/ora_reference_lookups.md),
[dependencies](ora-resource/ora_dependency_readiness.md),
[defaults](ora-resource/ora_defaulting_rules.md),
[design enforcement](ora-resource/ora_design_enforcement.md), and
[errors](ora-resource/ora_error_handling.md). Require a current compiled
ora_rule_registry.json and a planned graph with ready reachable nodes before
Task Hook validation. This task contributes validation/reference/default rules;
Run Book owns project orchestration and Data Loader owns payload execution.

Classify failures as input validation, catalog mismatch, auth/authz,
transport/environment, Fusion API, process timeout/failed, artifact persistence
or approval blocker. Persist safe diagnostics and run/token records only in the
selected project. Keep credentials outside the repository and apply the current
core memory-only/retention requirements. Never publish raw exports, environment
identifiers, internal URLs or source-series locators.

## Setup Task Metadata

- Task name: `Manage Corporate Card Expense Type Mapping Rules`
- Task code: `EXM_MANAGE_CORPORATE_CARD_EXPENSE_TYPE_MAPPING_RULES`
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
- Functional area / Setup Object: `Expenses`
- Setup task name: `Manage Corporate Card Expense Type Mapping Rules`
- Setup task code: `EXM_MANAGE_CORPORATE_CARD_EXPENSE_TYPE_MAPPING_RULES`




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

Use the parent functional-area skill `erp.financials.expenses` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
