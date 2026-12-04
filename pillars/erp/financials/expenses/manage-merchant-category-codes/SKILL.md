---
skill_id: "erp.financials.expenses.manage-merchant-category-codes"
name: "Manage Merchant Category Codes Setup Task Guidance"
description: "Generate destination-populated Excel intake, validate merchant codes and reference sets, and prepare code-only FSM candidates for governed Data Loader execution."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Expenses"
functional_area_code: "FIN_EXPENSES_DEPLOYED"
task_code: "EXM_MANAGE_MERCHANT_CATEGORY_CODES"
task_name: "Manage Merchant Category Codes"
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
version: "0.5.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "intake_workbook"
  - "target_environment"
  - "destination_reference_snapshot"
  - "import_approval"
outputs:
  - "input_workbook"
  - "parsed_intake_and_issues"
  - "reference_preflight"
  - "native_fsm_candidate"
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
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-merchant-category-codes/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-merchant-category-codes/current/"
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
  - "Reads destination lookup types, codes, reference sets and installed languages through core GETs."
  - "Creates shared FSM export processes and local candidate artifacts."
  - "After exact-artifact approval, routes code creation/updates through core Data Loader."
required_privileges:
  - "Task access to Manage Merchant Category Codes"
  - "Read access to generic lookups and reference data sets"
  - "Export Import Functional Setups User"
  - "Data Loader and UCM privileges for approved submission"
---

# Manage Merchant Category Codes

## Purpose

Use this skill when planning, sequencing, exporting, importing, or validating
setup data for `Manage Merchant Category Codes` under `Expenses`.

FSM metadata `NodeSequence` values are export-local ordering. Use the exact
source-qualified XML-file groups in the descriptor and
[metadata sequence evidence](references/metadata-sequence-evidence.md).
Require positive integers and reject collisions within the same XML file and
hierarchy level; retain exact entity, path, type, header, task and environment
checks. Build and validation preserve the selected baseline metadata bytes.
This policy grants no import or restoration authority and does not rebind a
frozen campaign. A changed verifier needs a supported, independently reviewed
read-only continuation; an unsupported historical proof remains a blocker.

This task manages **EXM_MERCHANT_CATEGORY_CODE**. Its task flow opens that exact
lookup in edit mode. **ORA_EXM_MCC_CODES** is the separate preconfigured lookup
described by current Help. Never substitute it or broaden the task to unrelated
lookup types. See [reviewed evidence](references/evidence.md).

Support new codes and supported edits to existing codes: Meaning, Description,
Enabled, Start Date, End Date, Display Sequence and Tag. The workbook also
captures literal Lookup Code and Reference Data Set Code. Lookup-type label updates,
lookup type creation, key renames, DFFs, independent translation authoring, physical deletion
and explicit clearing are outside this intake. End dating is an update, not
physical deletion. An unresolved field/preservation contract is a specific route
gap, not proof that Oracle cannot perform that operation.

Read all six ora-resource Markdown files, the compiled registry and
[the Expenses task-rule execution guide](../references/task-rule-execution.md).
Plan the exact task with the Expenses helper:

```bash
python3 pillars/erp/financials/expenses/scripts/plan_task_rules.py --skill-path pillars/erp/financials/expenses/manage-merchant-category-codes --task-name "Manage Merchant Category Codes" --task-code EXM_MANAGE_MERCHANT_CATEGORY_CODES
```

Require planned/ready status. At Task Hook evaluate captured source records,
candidate and already gathered reference evidence. Never recursively start
intake, exports, reference reads, construction, approval or submission.

## Source-Backed Task Behavior

- For export-backed code Meaning/Description updates, require fresh complete installed-language evidence and complete retained translations. Resolve exactly one self-source matching both original projected labels and consistent inherited rows; update only requested text in that group, preserving independent translations and SourceLang. Missing or ambiguous ownership blocks. See references/export-backed-text-updates.md. Native owned-translation support is source reviewed; live inherited-text qualification remains pending.

- Untouched seeded codes omitted from the exact current FSM export cannot be updated by this skill. Preserve the existing-row guard and stop with the missing-export-row issue. Do not synthesize a CSV row, treat an existing row as new, or execute a direct PATCH. Customer-modified, export-backed rows remain eligible under their normal field and preservation gates.

- Manage codes only under the existing `EXM_MERCHANT_CATEGORY_CODE` lookup. `ORA_EXM_MCC_CODES` is separate. Lookup-type creation and Meaning/Description updates are unsupported; reject parent-label requests rather than silently omitting them. Parent package members remain header-only.
- Accept literal code and destination reference-set identity plus supported code values: Meaning, Description, Enabled, Start Date, End Date, Display Sequence and Tag. Preserve leading zeros. Code, Meaning, Description and Tag limits are 30, 80, 240 and 150 characters respectively. See `references/intake-fields.json` and `ora-resource/ora_input_validation.md`.
- Generate one grayscale Merchant Category Codes input sheet, with row 4 headers and row 5 records. Populate lookup-dependent dropdowns from fresh destination evidence, including every available reference set. Enabled Yes/No is a fixed enumeration. Same-sheet hidden helper columns replace a Reference Lists sheet. See `scripts/create_workbook.mjs` and `ora-resource/ora_reference_lookups.md`.
- Before candidate preparation, require complete fresh environment-bound lookup-type, view, set and code evidence. Resolve exact identities, uniqueness, dates and UI permissions; never infer COMMON or treat an unavailable lookup as an invalid business value. See `ora-resource/ora_reference_lookups.md` and `ora-resource/ora_design_enforcement.md`.
- New codes require Meaning. Default omitted new Enabled to Y and serialize new ChangeSinceLastRefresh as N; infer no dates or reference-set IDs. Blank update values preserve the baseline. Explicit clearing, key renames, DFF edits, independent translations and physical deletion are outside this workbook. See `ora-resource/ora_defaulting_rules.md` and `ora-resource/ora_input_validation.md`.
- Require a complete retained export row for an existing-code update. Untouched seeded-code imports are outside this FSM skill's supported scope; REST reads or synthesized rows do not make them eligible. Customer-modified, export-backed rows remain subject to complete preservation evidence, translation-aware text gates and ordinary seeded-field permissions. See `references/evidence.md`, `ora-resource/ora_design_enforcement.md` and `references/offline-runtime.md`.
- Build from exact native task exports, preserve unspecified business values and related rows, omit caller-supplied audit/transient fields and replay no unrelated rows. Validate candidate structure and semantics independently. NodeSequence may vary between exports only under the source-qualified export-local XML-file/level policy: require positive integers, reject same-file/same-level collisions and retain exact entity/path/type/header/task/environment checks. Preserve baseline metadata bytes during build/validation; do not change an existing campaign's source bindings or manufacture historical proof. Tag update and reverse-update readback are qualified by retained project evidence; they do not establish live coverage for every supported field or formal verification of a later blocked campaign. See `references/metadata-sequence-evidence.md`, `references/verification-contract.md` and `references/offline-runtime.md`.
- Qualify generated translations using complete source-bound installed-language evidence and the reviewed policy. Preserve observed raw SourceLang; never infer the import-session language. Missing, extra or conflicting translation rows block verification. See `references/generated-translations.json`.
- Delegate every import to core Data Loader under the active Run Book. Keep design confirmation separate from exact-artifact contextual import approval; after approval verify retained integrity/context without rebuilding or refreshing original inputs. Never retry a mutation automatically. Process success and fresh persisted-state reconciliation are separate requirements. See `ora-resource/ora_error_handling.md` and the [core Data Loader FSM guide](../../../../../core/data-loader/references/fusion-zip-rest.md).

## 1. Give the implementor a fresh workbook

When no filled workbook is supplied, **generate and provide a destination
workbook first**. Do not ask the implementor to assemble CSVs.
The [portable input form](assets/ManageMerchantCategoryCodes_Input.xlsx) uses
the Manage Expense Report Templates convention: title/instructions on rows 1–3,
headers on row 4, input from row 5 and no Operation column. It ships without
customer lookup options. The normal user-facing workbook must be generated
from the selected destination.

Select project/environment through the implementation router and existing
project context. Preflight the task's catalog support flags, configured HTTPS
environment, privileges, trust/OAuth prerequisites, safe paths and overwrite
conflicts. Obtain fresh template and current-data packages through
shared.setup-export.task-level-export, using --template-only and --data.
Store all exports under the selected project's exports directory. Core owns
authentication; no token or secret belongs in the repository.

This step explicitly selects the read-only calls in ora_reference_lookups.md.
Run scripts/refresh_references.py with --repo, --project-root, --properties,
--environment, --template, --baseline and a new --output-dir beneath project
exports. It reads the exact task type, all reference sets and all code pages,
including expanded DFF identity. It also reads the complete installed-language
view through the public providers used by the core BOSS client and records
fresh I/B language membership for new-code translation verification. It binds
all reads to one in-memory properties snapshot and stops if the source profile
changes. Standard references use `scope`; installed languages use `boss_scope`,
with separately scoped tokens. Public `fusion_auth.read_properties` and
`get_access_token`, plus `rest_client_common.props_with_scope_property`,
`build_url` and `request_bytes`, own authentication and transport. Core enforces
HTTPS origin, redirects and private token-cache isolation. Only a single
401/403 token refresh is retried, using that same snapshot. Response files are
created exclusively; failures record a sanitized diagnostic. It changes no
configuration.

Use Node and the Expenses offline workbook runtime. Set
`FSCR_WORKBOOK_PYTHON` to the provisioned workbook Python environment.

```text
node <task>/scripts/create_workbook.mjs --snapshot <fresh-snapshot.json> --environment <selected-name> --output <project-artifacts>/merchant-codes-input-v1.xlsx --preview <project-artifacts>/previews-v1
```

Generate a single grey-scale Merchant Category Codes sheet: Arial 11 body,
Arial 16 white title on #595959, #D9D9D9 headers and white input cells.
Inspect the rendered sheet and give the XLSX link to the user. All
lookup-dependent options come from fresh destination data: the exact task type
and **every available reference data set**, including sets unused by merchant
codes. Enabled Yes/No is a fixed EO enumeration. Record environment/capture time
in hidden helper columns L:N on the input sheet. Those columns hold literal
reference values for the bounded dropdown ranges; do not create a Reference
Lists sheet. The XLSX finalizer supplies column hiding after artifact export.
Never reuse shipped seeds or export usage as the allowed domain. Helper edits
are not authoritative validation evidence and are not normalized as input rows.

## 2. Read, correct and validate

```text
python3 <task>/scripts/intake_workbook.py read --input <filled.xlsx> --output <new-intake.json>
```

Require the Merchant Category Codes sheet, exact
headers and literal cells. Ignore blank formatted rows. Reject formulas,
macros, external links, unknown/duplicate headers, extra sheets and numeric
identifiers. Older one-sheet workbooks and legacy Reference Lists remain readable;
new workbooks contain only Merchant Category Codes, with same-sheet hidden
dropdown helpers and no Reference Lists. Reject the withdrawn Lookup Types sheet,
even when blank, and reject any normalized parent-label request. Reject formulas/errors in hidden
helpers, and ignore their literal values during intake. Preserve leading zeros.
Each row needs the exact lookup type,
code and destination SetCode. New codes also require Meaning.

Blank optional values mean no supplied value on creates and unchanged on
edits. Resolve create/update from complete destination type/view/set/code
evidence, never from export absence. Report source cell/row and the correction.
Offer an updated workbook or one unresolved chat question at a time; reuse
accepted values and revalidate the complete corrected model. Initial intake
requires the workbook; returning it or answering questions is not approval.

## 3. Preflight references and build the candidate

Refresh destination evidence before preflight if older than one hour or the
target changes. Run intake_workbook.py preflight with --input, --snapshot,
--environment and a new --output. Checks include exact type/view and set
resolution, full type/view/set/code identity, complete pagination, duplicates,
resulting meaning uniqueness, configuration-level permissions and resulting
date ranges. Enabled defaults to Y only for an omitted create value. Never
assume a set, ID, date or meaning.

Before FSM normalization, classify workbook rows using fresh complete lookup
evidence. Only code creation and supported export-backed code edits are routed.
Lookup-type labels and existing codes missing from the current export are
unsupported. Report the exact scope issue without submitting partial work or
selecting a direct REST write, browser edit or synthetic parent/seeded CSV row.

FSM exports are **customer-modified only**. Untouched seeded-code CSV imports are
outside this skill's supported FSM scope, consistent with current Oracle guidance.
A code found through GET remains existing even when absent from the export;
do not synthesize its native row, reinterpret it as a create, or use a REST read
as import authority. Customer-modified, export-backed edits still require a
complete retained row and preservation checks. Preserve ordinary UI
restrictions on System/seeded Extension codes despite service validation bypass.

```text
python3 <task>/scripts/build_import_candidate.py --input <normalized.json> --snapshot <fresh-snapshot.json> --template <fresh-template.zip> --baseline <fresh-current.zip> --environment <selected-name> --output <new-candidate.zip> --dry-run
```

Then build without --dry-run to a new path. Verify exact task/environment,
release, ordered headers, structural XML metadata and bound template/baseline
hashes. Overlay only supplied supported fields on selected retained rows,
retain all four CSV members plus metadata, and leave unused members header-only.
Preserve metadata bytes from the current-data baseline, not the template export.
No unrelated rows are replayed. New codes serialize ChangeSinceLastRefresh=N.
WHO/transient fields are not user inputs. For export-backed Meaning/Description
edits, resolve the uniquely observed source-language group from complete retained
translations and fresh installed-language evidence. Update only requested text
in that source and its inherited rows; preserve independent translations and
SourceLang. Missing, inconsistent or ambiguous ownership blocks packaging. See
[export-backed text updates](references/export-backed-text-updates.md).

Run the independent offline semantic validator before handing off a candidate.
Preflight its new project artifact destination through the core artifact
registry path validator. Use `scripts/verify_package.py validate` with the same
`--input`, `--snapshot`, `--template`, `--baseline`, `--candidate`,
`--environment` and a new `--output` report path. It never rebuilds the candidate
to validate it. Require PASS with no errors; retain the input/source hashes and
field-level requirements. Unresolved warnings prevent a clean live handoff.
See [verification contract](references/verification-contract.md).
This report is evidence, never a Data Loader approval record.

Extract the exact candidate CSV bytes for user review. A review workbook may
be produced through the supported artifact authoring workflow; it must never
be inside the FSM ZIP or edited directly back into an import. Validate through
shared.validation.setup-data-validator and shared.validation.reference-data-validator.

## 4. Review and use core Data Loader

Read the **co-shipped** [core Data Loader skill](../../../../../core/data-loader/SKILL.md) and its [FSM guide](../../../../../core/data-loader/references/fusion-zip-rest.md).
This maintenance base uses retained immutable artifacts, preflight envelopes
and Task Hook previews. It has no interactive load-session API: do not invent
one or copy a newer core contract into this task.

Complete core preflight, evaluate ordered read-only task rules against its
exact immutable source, and let core retain its task preview. Present candidate
and exact CSV review links and the business delta, then core's approval-required
Markdown verbatim. Obtain one contextual approval of that exact artifact.
Core owns private preflight/envelope storage. Project artifacts must not become
approval records. No task-local REST upload or shared importer bypass is allowed.

After approval, core verifies retained artifact integrity and task/environment/
Run Book context only. Do not reopen original input, rebuild, refresh metadata
or references, or rerun Task Hook. Changed source/target requires new validation
and approval. Submit once through core's native FSM source path. Return accepted
initiation as core's complete Data Load In Progress report; do not auto-poll.

On a later explicit status/results/errors request, use core's
scripts/get_data_load_info.py with the original Request ID or UCM Content ID;
return its report unchanged. Following confirmed successful completion, use
fresh shared export plus the same declared reference GETs to verify requested
identities/fields and protected values. Seeded export absence is not readback
proof. Compare the fresh native export with `scripts/verify_package.py reconcile`
using the original source files and validation report. A comparison PASS is not
proof of process success or fresh acquisition. The governing workflow must
establish those separately. For new codes, a fresh source-bound installed-language
profile and reviewed framework policy qualify the anticipated translation rows.
Require every installed language, exact parent identity and text, refresh flag N
and one nonblank installed SourceLang shared by that parent's generated rows.
The report retains raw SourceLang and explicitly does not assert equality to an
unobserved import-session language. Missing profile, extra/missing translations
or conflicting values block verification. See [translation policy](references/generated-translations.json).
Report verification separately. Preserve partial successes and errors;
corrections require reconciliation, a new candidate and approval.

## Failure handling, persistence and recovery

Reference capture creates private files relative to directory handles opened
without following symlinks, including page, language, snapshot and diagnostic
outputs. It refuses persistence on platforms without directory-relative,
no-follow file operations. Use a supported host for reference capture.

Store workbook versions, normalized intake, preflight, review links and redacted
run diagnostics under the selected project; raw reads and exports under exports.
Register durable artifacts and skill runs and record token usage in the manifest's
prescribed log. Never commit destination snapshots, customer dropdowns,
screenshots or payloads in reusable assets.

Classify input validation, catalog mismatch, auth/authz, transport/environment,
Fusion API, process timeout/failed, persistence and approval blockers.
Core owns bounded auth recovery. Never retry a mutation or uncertain import
automatically. On timeout report task/environment/process identity, last status,
elapsed wait and next-check path. Preserve available ProcessLog and partial
outcomes. There is no automatic rollback or physical-delete recovery route.

Reviewer groups: ERP Expenses SME/pillar lead and FSCR core reviewer.

The internal `scripts/fsm_contract_runtime.py` module is import-only. Its legacy primitive CLI is disabled because it bypasses the guarded output checks; use `scripts/fsm_task_adapter.py` for the supported offline workflow. Importable runtime helpers and the supported workflow remain available.
