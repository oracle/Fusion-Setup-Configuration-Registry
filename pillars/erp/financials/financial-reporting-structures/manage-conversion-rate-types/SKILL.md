---
skill_id: "erp.financials.financial-reporting-structures.manage-conversion-rate-types"
name: "Manage Conversion Rate Types Setup Task Guidance"
description: "Create and validate conversion rate types and cross-rate contra memberships through FSCR FSM CSV export/import; resolve currencies, preserve selected existing setup during explicit updates, and verify imported results."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Financial Reporting Structures"
functional_area_code: "ORA_ASK_FIN_REPORTING_STRUCT"
task_code: "GL_MANAGE_CONVERSION_RATE_TYPES"
task_name: "Manage Conversion Rate Types"
parent_skill_id: "erp.financials.financial-reporting-structures"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "import"
execution_mode: "hybrid"
owner_team: "ERP financials pillar team"
version: "0.1.2"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "conversion_type_requests"
  - "active_project_runbook_binding"
  - "execution_approval"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
  - "fsm_import_artifact"
  - "verified_setup_result"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.rest-api-client"
  - "core.runbook"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/financial-reporting-structures/manage-conversion-rate-types/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/financial-reporting-structures/manage-conversion-rate-types/current/"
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
  - "Exports current task setup through shared FSCR services."
  - "Uploads and imports approved task CSV ZIPs through core.data-loader."
  - "Reads currency REST data, load status and verification exports."
required_privileges:
  - "Manage Conversion Rate Types task access and FSM CSV export/import privileges."
  - "Read currenciesLOV, including enabled, monetary and active-date fields."
  - "Use the active Run Book, upload to the FSM import UCM account and initiate/read Data Loader jobs."
---

# Manage Conversion Rate Types Setup Task Guidance

Reviewers: ERP financials pillar leads, FSCR A-Team/core reviewer and FSCR QA.

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Conversion Rate Types` under `Financial Reporting Structures`.

## Setup Task Skill Contract

- task_code: `GL_MANAGE_CONVERSION_RATE_TYPES`
- task_name: `Manage Conversion Rate Types`
- parent_skill_id: `erp.financials.financial-reporting-structures`
- pillar: `ERP`
- offering: `Financials`
- functional_area: `Financial Reporting Structures`
- functional_area_code: `ORA_ASK_FIN_REPORTING_STRUCT`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Conversion Rate Types` under `Financial Reporting Structures`.

## Setup Task Metadata

- Task name: `Manage Conversion Rate Types`
- Task code: `GL_MANAGE_CONVERSION_RATE_TYPES`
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
- Functional area / Setup Object: `Financial Reporting Structures`
- Setup task name: `Manage Conversion Rate Types`
- Setup task code: `GL_MANAGE_CONVERSION_RATE_TYPES`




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

Use the parent functional-area skill `erp.financials.financial-reporting-structures` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Executable Setup Contract

Use [the FSM field and packaging contract](references/fsm-contract.md) and the six
task-local `ora-resource/ora_*.md` files. Before evaluating the task registry,
read `core/data-loader/references/task-rule-registry-execution.md` and resolve
the task through the Data Loader Task Hook using the generated task context,
exact task name and sequence. Require the selected registry/task readiness to
be `ready`; missing or incomplete guidance blocks execution. Follow its start
node, prerequisites and declared outcome transitions. Do not infer execution
order from Markdown headings or numeric sequence alone.

Accept a simple prompt or structured records containing the conversion type name,
optional description, inverse enforcement, cross-rate enablement, override flag,
pivot currency and contra currencies. Translate explicit natural-language intent
without inventing business values. Apply create defaults only to new records.
Support explicit scalar updates and additive contra membership for existing
custom types; preserve other fields and memberships. An identical existing
request is a no-op. Do not rename, delete, remove contra membership, configure
DFF/FEM/security, set the global default type or create daily rates in this task.

### Workflow

1. Enter through the implementation router. Resolve the selected project,
   target identity, task catalog flags and canonical task sequence. Complete
   the new-project readiness choice and bind its Run Book before import.
2. Use core authentication. The user may need OAuth sign-in; runtime does not
   require navigation to the Fusion setup UI, Code Search or database access.
3. Obtain **one populated task export** with
   `shared/setup-export/task-level-export/scripts/export_setup_task_csv.py`
   using task code `GL_MANAGE_CONVERSION_RATE_TYPES`, offering `Financials`,
   functional area `Financial Reporting Structures`, selected project and
   `--data`. Use a unique run/purpose subfolder beneath that project's `exports/`
   via the supported --output-dir option. Record the export request and returned
   ProcessId in the project; reconcile any incomplete prior request instead of
   resubmitting it. A verification export is permitted after the prior export and import
   are confirmed complete. Do not also export a
   blank template. Reuse its original members, headers and metadata.
4. Normalize input and evaluate the task graph in declared transition order.
   Resolve existing names from that export and currencies through the declared
   standard Fusion REST client. Record direct, defaulted, preserved and derived
   values. Stop on unresolved inputs, mismatches or unsupported requests.
5. Build a separate scoped import ZIP. For new creation, remove all exported
   data rows and write only requested new parents and their self-currency
   child memberships. Keep header-only child CSV when no children are needed.
   For an explicitly requested update, include only selected parent groups,
   preserving their existing child memberships and adding requested members.
   Keep `ASM_SETUP_CSV_METADATA.xml` byte-for-byte. Do not add generated pairs.
6. Route setup/reference checks through the declared shared validators and
   `core.data-loader`. Follow this checkout's retained-preflight FSM workflow:
   prepare the immutable artifact and preflight envelope, then invoke Task Hook
   `data-load` with the exact generated task context, task name and sequence.
   Evaluate its task registry against the prepared artifact and lookup receipts;
   build and retain `build-data-load-preview` before approval. Follow the loader's
   approval protocol, then use `approve-data-load-preview` and
   `verify-approved-data-load-archive`. Submit once with the unchanged verified
   task envelope and approved preflight through the documented loader CLI.
   Do not rebuild the artifact or rerun lookups after approval. This checkout
   does not use an interactive-session option. There is no direct REST mutation
   or UI/SQL fallback.
7. Return the loader's accepted-initiation report. When the request includes
   testing or verification, use the Data Loader status workflow to inspect the
   same request, error records and FSM ProcessLog. Default bounded observation:
   15-second intervals, 300 seconds; stop on timeout and retain the next-check
   path. Never resubmit on a timeout or uncertain result.
8. After successful completion, obtain a post-import populated export and
   compare requested parent values and child membership by portable names.
   This verification export is not a second template acquisition. Verify
   unrelated baseline records remain unchanged in business fields. Report
   created/updated/already-existing/failed outcomes per requested type.
9. Register the sanitized input, validation, import artifact, status, comparison,
   diagnostic and run evidence in the project. Keep exports untracked and log
   token usage. Do not use DB/UI evidence as a runtime prerequisite.

### Failure and Recovery

`ora_error_handling.md` owns failure classification and disclosure. Preflight
input, catalog, identity, privileges, paths, ZIP shape, active binding and approval.
Resolve source and destination paths within the selected project before reading
or writing; reject traversal, symlink escapes and unapproved overwrites. Run only
the declared repository helpers from the trusted checkout; reject a mismatched
FDOS_ROOT override. Keep the selected environment and signed-in identity through
every handoff; stop on a mismatch instead of using another profile or cache.
Only core authentication's single cached-token recovery may retry safe reads.
Never automatically retry uploads, imports, POST/PATCH/DELETE or ESS requests.
On process failure retrieve ProcessLog; on timeout report elapsed wait, last
status and same-process resume path. On partial success preserve every affected
record and an errors array. There is no automatic rollback or deletion of test
types. Redact tokens, secrets, private keys and authentication material.

The research workbook and live experiment results remain in the authoring project;
the runtime contract and [synthetic test prompts](references/test-prompts.md) ship
with this skill. A compiled ready graph proves contract completeness, not that a
particular target import has succeeded.
