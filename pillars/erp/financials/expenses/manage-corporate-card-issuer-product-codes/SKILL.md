---
skill_id: "erp.financials.expenses.manage-corporate-card-issuer-product-codes"
name: "Manage Corporate Card Issuer Product Codes Setup Task Guidance"
description: "Provide an environment-populated Excel intake, validate product-code lookups and reference sets, process completed workbooks, and prepare verified FSM candidates for codes within existing corporate card issuer product-code lookup types."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Expenses"
functional_area_code: "FIN_EXPENSES_DEPLOYED"
task_code: "EXM_MANAGE_DETAIL_TRANSACTION_CODES"
task_name: "Manage Corporate Card Issuer Product Codes"
parent_skill_id: "erp.financials.expenses"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "ERP financials pillar team"
version: "0.2.6"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "completed_input_workbook"
  - "fresh_destination_reference_snapshot"
  - "confirmed_custom_product_code_types"
  - "source_language_for_text_updates"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "environment_input_workbook"
  - "normalized_workbook_and_issues"
  - "lookup_preflight_result"
  - "verified_offline_fsm_candidate"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.fusion-api.rest-api-client"
  - "core.auth.fusion-oauth-authentication"
  - "core.data-loader.task-hook"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-corporate-card-issuer-product-codes/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-corporate-card-issuer-product-codes/current/"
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
  - "Reads the selected environment through declared shared export and core REST clients."
  - "Creates local workbook, preflight and offline candidate artifacts."
  - "Delegates separately approved live submission exclusively to core.data-loader."
required_privileges:
  - "Permission to read exact-task FSM exports, product-code lookup metadata, reference sets and installed languages through the selected core services."
  - "Appropriate task setup and core Data Loader privileges for separately approved execution."
---

# Manage Corporate Card Issuer Product Codes Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Corporate Card Issuer Product Codes` under `Expenses`.

## Setup Task Skill Contract

- task_code: `EXM_MANAGE_DETAIL_TRANSACTION_CODES`
- task_name: `Manage Corporate Card Issuer Product Codes`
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

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: FUN_APP_GENERIC_LOOKUP::ChangeSinceLastRefresh, FUN_APP_GENERIC_LOOKUP::Description, FUN_APP_GENERIC_LOOKUP::DisplaySequence, FUN_APP_GENERIC_LOOKUP::EnabledFlag, FUN_APP_GENERIC_LOOKUP::EndDateActive, FUN_APP_GENERIC_LOOKUP::LookupCode, FUN_APP_GENERIC_LOOKUP::LookupType, FUN_APP_GENERIC_LOOKUP::Meaning, FUN_APP_GENERIC_LOOKUP::ModuleKey, FUN_APP_GENERIC_LOOKUP::ModuleType, FUN_APP_GENERIC_LOOKUP::SetCode, FUN_APP_GENERIC_LOOKUP::StartDateActive, FUN_APP_GENERIC_LOOKUP::Tag, FUN_APP_GENERIC_LOOKUP::ViewApplicationId -->
<!-- fscr-update-fields: FUN_APP_GENERIC_LOOKUP::Description, FUN_APP_GENERIC_LOOKUP::DisplaySequence, FUN_APP_GENERIC_LOOKUP::EnabledFlag, FUN_APP_GENERIC_LOOKUP::EndDateActive, FUN_APP_GENERIC_LOOKUP::Meaning, FUN_APP_GENERIC_LOOKUP::StartDateActive, FUN_APP_GENERIC_LOOKUP::Tag -->

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Corporate Card Issuer Product Codes` under `Expenses`.

## Source-Backed Task Behavior

- Scope the task to explicitly selected product-code lookup types in the Expenses module. The seeded anchor is `EXM_MC_PRODUCT_CODE`; module membership alone does not authorize another lookup.
- Generate the input workbook from complete current environment lookup and reference-set populations. Refresh and validate those references again before building a candidate; hidden workbook choices are not authority.
- Create and update codes using the full lookup type, view, code and reference-set identity. Respect customization-level ownership, required fields, source defaults, field lengths, date order and resulting meaning uniqueness.
- Preserve existing fields and independent translations. Blank update cells retain values; omitted seeded export rows cannot be synthesized as updates, and text updates require an explicit matching source-language group.
- Build and independently verify deterministic exact-task CSV packages locally. Route any separately approved live import through the active Run Book and core Data Loader; no physical deletion or automatic cleanup is declared.

See [reviewed evidence](references/evidence.md), the task resources and
[verification boundaries](references/verification.md) for the source contracts
and remaining live qualification requirements.

Lookup-type creation and label edits are outside this workflow. Reject legacy
Lookup Types sheets and nonempty or malformed normalized `type_rows`; never
silently omit them. Both lookup-type CSV members remain header-only. There is
no direct PATCH fallback. Read-only type and set validation remains mandatory.

## Workbook-first workflow

Read the task-local resources in this order: input validation, dependency
readiness, reference lookups, defaulting, design enforcement and error handling.
Compile and plan the exact task registry through the repository's resource
authoring services before the live handoff; all reached nodes must be ready.

1. Resolve the active project, selected environment and user scope. The seeded
   product-code type is `EXM_MC_PRODUCT_CODE`. Confirm product-code intent for
   every existing custom type; module-wide membership is not permission to change an
   unrelated lookup. Card issuers, mapping rules and program assignments are
   separately routed tasks.
2. Obtain fresh template and current-data exports through
   `shared.setup-export.task-level-export` using this exact task code. Keep
   exports under `project/{project_id}/exports/`. A seeded record omitted from
   the export is not a new record.
3. Run `scripts/refresh_references.py` with the selected `--repo`,
   `--project-root`, `--properties`, `--environment`, exact `--template` and
   `--baseline`, and a new `--output-dir` under project exports. Supply repeated
   `--product-code-type` only for explicitly scoped custom existing or types that already exist. It performs the declared core GETs, checks complete pagination and
   returned same-origin links, requires each requested type to exist, and binds the
   snapshot to both exports and raw read evidence. The collector also reads
   the complete installed-language population through the core BOSS GET client
   and binds its raw evidence to the reviewed translation policy. No language
   list is hardcoded or copied from another environment.
4. Generate and provide the implementor workbook with
   `scripts/create_workbook.mjs --snapshot <snapshot.json> --environment <name>
   --output <new-workbook.xlsx> --preview-dir <preview-folder>`. Use Node and
   the Expenses offline workbook runtime. Set `FSCR_WORKBOOK_PYTHON`
   to the Python environment provisioned with the runtime's pinned dependencies.
   Use `--dry-run` to preflight generation. Keep destination choices tied to
   the selected environment.
5. Give the generated XLSX to the user to fill in. The single `Product Codes` sheet uses row 4 headers and row 5 onward for input, matching the
   Expense Report Templates intake style. The portable
   [starter workbook](assets/ManageCorporateCardIssuerProductCodes_Input.xlsx)
   contains no destination choices; regenerate an environment workbook before
   requesting entries. See [the workbook contract](references/workbook-contract.md).
6. Parse the returned workbook with `scripts/intake_workbook.py <workbook>
   --output <new-normalized.json>`. Return sheet/row/field issues for correction.
   Reuse known answers. Hidden dropdown helpers are guidance, never reference
   authority. Refresh references for all requested types before preflight,
   using only existing destination types.
7. Validate completed records with `preflight()` or the parser's `--snapshot`
   and `--environment` options. Lookups are mandatory preflight checks, not a
   deferred import-time check. Validate type/view/module scope, complete code
   populations, set existence/compatibility, configuration and seed ownership,
   field limits, retained date order and resulting meaning uniqueness.
8. Prepare the offline candidate with `scripts/build_import_candidate.py`
   using `--input`, `--snapshot`, `--template`, `--baseline`, `--environment`,
   `--project-root` and a new project `--output`. `--dry-run` writes no ZIP.
   The builder invokes independent package/preservation verification before
   reporting PASS. For an independent recheck, add `--verify <candidate.zip>`.
   Generic `fsm_task_adapter.py` commands provide mechanical offline package
   operations; they do not replace this workbook preflight/semantic extension.
   Follow [the native business handoff](references/business-protocol.md) for
   `scripts/product_codes_protocol.py`. It uses this same serializer and independent
   verifier, binding the confirmed design and exact source/candidate hashes.
   A generic mechanical PASS cannot qualify a live candidate.
   For a separately reviewed restoration from sealed forward evidence, use
   [reverse-origin preparation](references/reverse-origin-contract.md).
   It emits design JSON before confirmation and never generates a candidate ZIP.
9. Present the concrete business changes and gaps. Import only through the
   active Run Book and `core.data-loader`, following that core's current
   immutable preview, contextual approval, capture/Task Hook and retention
   rules. Task Hook evaluates captured data and rules in memory: no recursive
   intake, export, reference refresh, source reread or submission. Return
   accepted initiation immediately and use the original accepted identity for
   later authorized status checks. Offline files do not authorize a load.
10. Verify actual state with fresh exact-task exports and complete reference
    readback, following [verification](references/verification.md). Process
    completion alone does not establish success; missing-set rows can be
    skipped with warnings. Preserve partial successes and do not resubmit.

## Supported operations and preservation

Create codes within existing, explicitly scoped product-code lookup types in
the reviewed standard view. Lookup-type creation and type-label edits are
unsupported in this workflow; both parent CSV members remain header-only.
Update export-backed existing code Meaning, Description, Enabled, dates,
Display Sequence and Tag, subject to source-backed customization restrictions.
End-date retirement is an update;
physical deletion is excluded. Blank updates keep the current value. Do not
silently clear fields, change identities, author independent translations/DFFs,
or change existing security/module/configuration settings.

For text updates, resolve the requested source language explicitly and pass
`--source-language <code>` during reference capture. Require an exported source
row matching the current business text. Update its inherited source-language
group and preserve independently translated groups. Missing/ambiguous language
ownership blocks that text edit; it does not remove other update capability.
Never reconstruct an export-omitted existing record. Source and export schema
evidence do not establish a successful live import or generated translation set.

For new codes, [the generated-translation policy](references/generated-translations.json)
defines a source-reviewed expectation, subject to fresh deployed verification.
Use complete, fresh installed-language evidence to disclose anticipated owned
translation identities before confirmation. Do not put automatic rows into the
submitted CSV merely to meet that expectation. After import, require the exact
owned identity set, requested text and refresh flag, preserving raw SourceLang
and requiring one shared installed source language per new parent. Missing,
extra or conflicting translations fail verification. No equality to an
unobserved import-session language is asserted. Archived framework and older
endpoint documentation gaps remain explicit; this policy alone proves no live
result. Existing rows and independent translations retain their preservation
rules.

Keep customer data, captured sources, internal links and hostnames outside this
distributable task. Retain operational evidence only in the untracked project.
Use [public references and source boundaries](references/evidence.md).

## Setup Task Metadata

- Task name: `Manage Corporate Card Issuer Product Codes`
- Task code: `EXM_MANAGE_DETAIL_TRANSACTION_CODES`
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
- Setup task name: `Manage Corporate Card Issuer Product Codes`
- Setup task code: `EXM_MANAGE_DETAIL_TRANSACTION_CODES`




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

Redact credentials, bearer tokens, private keys and sensitive response values from diagnostics and reports. Keep raw environment evidence only in the untracked project workspace; publish only sanitized source references and public documentation links.

Use the parent functional-area skill `erp.financials.expenses` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
