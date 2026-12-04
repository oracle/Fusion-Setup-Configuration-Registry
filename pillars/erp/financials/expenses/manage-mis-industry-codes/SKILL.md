---
skill_id: "erp.financials.expenses.manage-mis-industry-codes"
name: "Manage MIS Industry Codes Setup Task Guidance"
description: "Provide an environment-populated Excel form, validate MIS industry codes and reference sets, and prepare verified native FSM candidates for governed Data Loader execution."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Expenses"
functional_area_code: "FIN_EXPENSES_DEPLOYED"
task_code: "EXM_MANAGE_MIS_INDUSTRY_CODES"
task_name: "Manage MIS Industry Codes"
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
version: "0.1.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "completed_input_workbook"
  - "fresh_destination_reference_snapshot"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "environment_input_workbook"
  - "normalized_intake"
  - "candidate_package"
  - "independent_validation_result"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.runbook"
uses_core:
  - "core.fusion-api.rest-api-client"
  - "core.auth.fusion-oauth-authentication"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-mis-industry-codes/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/expenses/manage-mis-industry-codes/current/"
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
  - "Creates local workbook, preflight and offline candidate artifacts."
  - "Reads the selected environment through declared shared export and REST clients."
  - "Delegates approved submission exclusively to core.data-loader."
required_privileges:
  - "Permission to read task lookups, reference sets, installed languages and exact-task FSM exports."
  - "Appropriate task setup and Data Loader privileges for separately approved execution."
---

# Manage MIS Industry Codes Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage MIS Industry Codes` under `Expenses`.

## Setup Task Skill Contract

- task_code: `EXM_MANAGE_MIS_INDUSTRY_CODES`
- task_name: `Manage MIS Industry Codes`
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


## Scope and routing

Provide a fresh environment-populated Excel workbook, validate completed rows,
and prepare native FSM packages for **Manage MIS Industry Codes**. This task
maintains codes under **EXM_MIS_INDUSTRY_CODE**. Card-program assignment and
expense-type mapping use their separately routed skills.

Read the six resources under `ora-resource/` in this order: input validation,
dependency readiness, reference lookups, defaulting, design enforcement, error
handling. Compile and plan the exact task registry before a live handoff.
Use [evidence boundaries](references/evidence.md) to distinguish public
documentation, reviewed implementation and unqualified live behavior.

Supported workbook operations are new codes, and export-backed edits to Meaning,
Description, Enabled, dates, Display Sequence and Tag. Blank update fields retain
their values. Code/type/view/set identity changes, parent lookup-type changes,
physical delete, explicit clearing, independent translation authoring and DFF
authoring are outside this serializer. Report each unsupported request explicitly.
Never silently omit it or switch to browser/REST writes.

## Provide the implementor workbook first

Resolve the selected project and destination environment through the active
implementation workflow. Reuse known environment context. Obtain fresh template
and current-data packages through `shared.setup-export.task-level-export`, with
the exact task code. Persist exports under that project's `exports/` directory.
An empty current export does not prove that a code is new.

Refresh references using `scripts/refresh_references.py` with `--repo`,
`--project-root`, `--properties`, `--environment`, `--template`, `--baseline`
and a new `--output-dir` beneath the project's exports. It selects the shared
OAuth REST client, completes all pagination for the fixed lookup, codes and
reference sets, and validates returned same-origin child links. Add
`--include-languages` for translated text updates or generated-language verification;
that selects the declared core BOSS client. Language evidence is not a prerequisite
for generating lookup dropdowns. Do not infer authentication scopes or substitute
an endpoint when a selected read fails.

The collector freezes the selected properties in memory for the entire run.
Public core authentication and REST providers use that same profile, with
separate standard and BOSS scopes and tokens. A changed properties file blocks
the next read, response acceptance, authentication retry, and final snapshot.
Restart collection after a profile change; never reuse partial evidence across
environments. Only one cached-token 401/403 recovery is permitted per GET.
Reference captures must remain beneath the selected project's canonical exports
directory. Linked capture paths and ancestors are rejected before collection
and checked again before response, snapshot, or diagnostic writes. Existing
evidence is never overwritten; correct unsafe paths before restarting.

Run `scripts/create_workbook.mjs` using Node and the Expenses offline
workbook runtime. Set `FSCR_WORKBOOK_PYTHON` to the provisioned workbook Python
environment. Pass `--snapshot <fresh-snapshot.json>`,
`--environment <selected-name>`, `--output <new-project-workbook.xlsx>` and
`--preview-dir <project-preview-folder>`. Use `--dry-run` to preflight without
writing. Runtime/library paths come from `load_workspace_dependencies`; never
install a repository-local dependency. Render and verify the workbook before
providing its download link to the implementor.

The form has one MIS Industry Codes sheet, row 4 headings and rows 5 onward for
entry. It preserves text identifiers and leading zeros. Lookup Type and Reference
Data Set Code dropdowns are generated from the selected environment on each run,
including sets that have no MIS codes yet. Enabled Yes/No is a source-defined
enumeration. Hidden literal helpers are guidance, never destination authority.
The portable [starter workbook](assets/ManageMISIndustryCodes_Input.xlsx) contains
no environment lookup options. Use `--offline-starter` only when explicitly
preparing offline; disclose that it still needs destination refresh before use.
Do not provide the starter as an environment-validated workbook.

Ask the user to fill the generated workbook and return it. The initial workbook
is required; subsequent clarification may be supplied in chat, preserving the
accepted inputs and revalidating the complete corrected model. Returning a
workbook does not approve an import.

## Parse and preflight the completed workbook

Run `scripts/intake_workbook.py read --input <workbook.xlsx> --output <new-intake.json>`.
The parser accepts the task sheet and optional legacy Reference Lists. It rejects
macros, external relationships, formulas/errors, unexpected sheets/columns,
numeric identifiers, duplicate identity rows and malformed field values.
Report cell/row-specific corrections; do not truncate, invent values or drop rows.

Refresh references if the environment changes or the snapshot is older than one
hour. Run `scripts/intake_workbook.py preflight --input <intake.json> --snapshot
<snapshot.json> --environment <selected-name> --output <new-preflight.json>`.
Lookup checks are mandatory: exact task type/view, one reference set, complete
code population and four-part identities, pagination, duplicate/resulting meaning
uniqueness, configuration-level permissions, and resulting date ranges. Missing
and ambiguous matches block; an unavailable read is not an invalid business value.
No set, view ID, date, meaning or code existence is guessed.

## Prepare and independently verify the candidate

Use `scripts/build_import_candidate.py` with `--input`, `--snapshot`, `--template`,
`--baseline`, `--environment` and a new `--output`. Run `--dry-run` first, then
build to a new project export path after design review. The exact input ZIPs own
headers and metadata. Reject wrong task/environment/release, structural metadata,
row widths, extra members, duplicate rows and changed source hashes.

The candidate overlays only supplied changes on selected rows, keeps all four
native CSV members and the baseline metadata, leaves unused parent members
header-only, and preserves other fields, DFFs and owned translations. New codes
serialize Enabled=Y when omitted and ChangeSinceLastRefresh=N. Audit/transient
values are system-owned. Existing codes missing from the current export cannot
be reconstructed safely; never reinterpret them as new or synthesize seeded rows.

Meaning/Description updates require complete retained translation ownership and
fresh installed-language evidence. Read [text-update rules](references/export-backed-text-updates.md).
Only requested source/inherited text changes; independent translations and
SourceLang remain intact. Missing or ambiguous ownership blocks the candidate.

Run the independent `scripts/verify_package.py validate` with the same sources,
`--candidate <prepared.zip>` and a new `--output` report. It derives requirements
independently rather than comparing the candidate with another build. Require
PASS without unresolved warnings for a clean handoff. Run the shared setup-data
and reference-data validators. Expose the exact CSV review and business changes.

The optional [functional runtime descriptor](e2e-adapter.json) and
`scripts/fsm_task_adapter.py` expose normalize/build/validate/determinism/reconcile/
rollback with explicit environment and snapshot. Resolve exact required arguments
from the descriptor. They are offline helpers and never submit. The lower-level
`fsm_contract_runtime.py` is an internal scalar/archive primitive, not the
business processing route. Direct execution is disabled; use
`scripts/fsm_task_adapter.py` for the guarded offline workflow. Test scaffolds
and campaign policies are not customer prerequisites or product rules.

## Governed execution and verification

The active Run Book and co-shipped [Data Loader](../../../../../core/data-loader/SKILL.md)
own preview, approval, submission and status. Read their current contracts at the
handoff. Use native FSM task identity from ASM_SETUP_CSV_METADATA.xml; keep
businessObject empty. Task rules evaluate the core-captured immutable source;
they must not refresh, export, regenerate intake or import recursively.

Present the core approval report unchanged and obtain its contextual approval
for the exact destination and immutable source. Submit once using the selected
core route. Changed inputs or target require new validation/approval. Return the
core initiation report immediately; acceptance is not business completion. Later
status requests use the original accepted request identity. No task-local upload,
direct REST mutation, browser-save fallback or automatic resubmission is allowed.

After confirmed process success, reacquire fresh exact-task exports and reference
reads through their declared workflows. Run `verify_package.py reconcile` with
the original source files/validation receipt and fresh export. Compare every
requested and preserved value, installed-language rows and source relationships.
An offline comparison does not prove freshness or process success; verify those
separately. A reverse update needs its own reviewed candidate and approval;
physical deletion or automatic rollback is not provided.

## Failures, persistence and review

Reference capture creates private files relative to directory handles opened
without following symlinks, including page, language, snapshot and diagnostic
outputs. It refuses persistence on platforms without directory-relative,
no-follow file operations. Use a supported host for reference capture.

Classify input validation, catalog mismatch, auth/authz, transport/environment,
Fusion API, process timeout/failed, artifact persistence and approval blockers.
Redact credentials, tokens, authorization headers, private keys and sensitive
payload values from every diagnostic, exception and user-facing report.
Core owns permitted bounded token recovery. Stop on timeout with task/environment,
ProcessId/requestId, last status, elapsed wait and the same-process next-check
path. Preserve available ProcessLog, partial results and an errors array.
Never replay an uncertain mutation.

Persist workbook versions, normalized intake, safe diagnostics, validation results
and skill runs under the selected project; raw reads/ZIPs remain under exports.
Register artifacts and record token estimates in the manifest's shared log.
Never store tokens or credentials in the repository/project. Keep environment
values, screenshots, internal source links and source excerpts out of reusable
assets. Public references and opaque source IDs provide runtime traceability.

Owner: ERP financials pillar team. Reviewers: Expenses SME/pillar lead and FSCR
core reviewer. Static tests and packaging do not qualify a live import or approve
a merge. Retain the separate live campaign and semantic-review dispositions.
