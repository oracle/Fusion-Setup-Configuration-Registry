---
skill_id: "erp.financials.general-ledger.manage-accounting-automation"
name: "Manage Accounting Automation Setup Task Guidance"
description: "Adds Accounting Automation notification recipients and source or ledger exclusions through FSCR FSM CSV export/import, preserving existing global settings and using the seeded error-category LoV."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "General Ledger"
functional_area_code: "ORA_FIN_GENERAL_LEDGER"
task_code: "ORA_GL_MANAGE_ACCOUNTING_AUTOMATION"
task_name: "Manage Accounting Automation"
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
version: "0.1.3"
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
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/manage-accounting-automation/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/general-ledger/manage-accounting-automation/current/"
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
  - "Reads declared ledger, source, user and role references through core.fusion-api.rest-api-client."
  - "Delegates populated FSM exports and verification exports to shared.setup-export.task-level-export."
  - "Prepares project-local CSV artifacts and delegates approved FSM imports to core.data-loader."
  - "Adds requested setup details; preserves the existing global automation configuration."
required_privileges:
  - "Read the declared Financials and HCM reference resources in the selected environment."
  - "Export ORA_GL_MANAGE_ACCOUNTING_AUTOMATION CSV setup data and retrieve results."
  - "Upload and initiate the approved FSM package through Fusion Data Loader."
---

# Manage Accounting Automation Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Accounting Automation` under `General Ledger`.

## Setup Task Skill Contract

- task_code: `ORA_GL_MANAGE_ACCOUNTING_AUTOMATION`
- task_name: `Manage Accounting Automation`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Accounting Automation` under `General Ledger`.

## Supported Scope

Create new User-mode notifications with recipient children, Role-mode
notifications without children, journal-source exclusions, and ledger or
ledger-set exclusions. Preserve every cell in the single exported global setup
row. Requested notification mode must already match its current preference.

This skill does not change global enablement, submission time, notification
preference or default recipients; update/delete existing rows; populate nonblank
DFF extensions; or run Submit Automation Now or any accounting business ESS.
Runtime setup uses FSCR services only. Browser UI and DB access used during
research are not execution dependencies or fallbacks.

## Read Order and Plan Gate

1. Load the [task-rule execution guide](../../../../../core/data-loader/references/task-rule-registry-execution.md)
   through `core.data-loader.task-hook` after Data Loader has validated and
   persisted the final immutable upload artifact and preflight.
2. Load [the registry](ora-resource/ora_rule_registry.json), selecting exactly
   `ORA_GL_MANAGE_ACCOUNTING_AUTOMATION` / `Manage Accounting Automation`.
3. Use Task Hook's `data-load` route with the selected task context, exact task
   name and positive sequence. Require the exact task, registry and ordered
   rule resources before running a node. Evaluate the final immutable artifact;
   any change requires fresh Data Loader preflight and task validation.
4. Require `taskValidationStatus: ready`, registry readiness `ready`, no blockers or override, and
   agreement with the current source tables. Read [input validation](ora-resource/ora_input_validation.md),
   [reference lookups](ora-resource/ora_reference_lookups.md),
   [dependency readiness](ora-resource/ora_dependency_readiness.md),
   [defaulting](ora-resource/ora_defaulting_rules.md),
   [design enforcement](ora-resource/ora_design_enforcement.md), and
   [error handling](ora-resource/ora_error_handling.md) for the reached nodes.
5. Start at `MAA.VALIDATE_INPUT`; follow one declared outcome per node and
   require its prerequisites. Report an unsupported outcome or stale source as
   a contract failure. Do not repair the registry or invent lookups at runtime.

`MAA.READY_FOR_IMPORT` returns validated artifact readiness to the invoking
workflow. It does not submit an import or establish setup success.
`RETURN_ISSUES` returns the owning failure, affected rows and safe next action.
After evaluating the rules, use Task Hook's `build-data-load-preview`, then
`approve-data-load-preview` under Data Loader's authorization policy, and
`verify-approved-data-load-archive`. Persist and pass its returned
`taskValidationEnvelope` unchanged to Data Loader. Never manually construct an
approval envelope or call Task Validator directly. After approval, verify the
persisted artifact and envelope; do not reopen the original source or rerun
reference checks to substitute a different artifact.
The reference node evaluates applicable resolvers in their declared order;
inapplicable resolvers make no calls. Error transitions stop work on the change
and enter the issue handler even when the node's failure policy is `stop`.

## Setup Task Metadata

- Task name: `Manage Accounting Automation`
- Task code: `ORA_GL_MANAGE_ACCOUNTING_AUTOMATION`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y`; import mode is `FSM`.

1. Reuse the selected project and active Run Book through the implementation
   router. Honor the environment's recorded readiness choice. Collect the
   operation, row identifiers and business values; complete service identity,
   privilege and catalog checks before external operations.
2. Acquire **one populated task export** through
   `shared.setup-export.task-level-export` with this task code and `--data`.
   Store it under the current project's exports folder. Use this same ZIP as
   baseline and template; do not create a separate template export. This step
   remains owned by the export skill and its approval/polling controls.
3. Supply its five CSVs, exact metadata and normalized request to the task
   plan. Use `core.fusion-api.rest-api-client` only for the GET resolvers in
   `ora_reference_lookups.md`. Categories resolve locally from the approved
   14-value seed LoV; write canonical meanings into the parent and child CSVs.
   The local seed list is versioned, not a live tenant lookup.
4. The invoking preparation workflow authors the ZIP using the defaulting and
   design rules: retain exactly one unchanged global row; include only new
   detail rows; keep unused detail files header-only. Validate all 149 headers,
   parent-child consistency, duplicate absence and original metadata. Use
   `shared.validation.setup-data-validator` and
   `shared.validation.reference-data-validator` for their applicable checks.
5. After the graph returns `MAA.READY_FOR_IMPORT`, hand the immutable ZIP,
   environment, exact task identity and expected delta to `core.data-loader`.
   Its preview-bound approval workflow is authoritative; do not duplicate it,
   override upload ownership, or bypass a denied initiation through the UI.
6. Let `core.data-loader` submit once and return its accepted-initiation result.
   Acceptance is not completed processing. When status/verification is requested,
   use its declared status/error helpers for the accepted process. On timeout
   resume that known process; reconcile uncertain writes before any approved
   retry. Capture failures at their actual stage.
7. After processing success is confirmed in that status/verification flow, use a separate **verification export** through
   the same export skill. Compare every intended new key and user child,
   generated new-row WHO values, all preexisting rows, and all global cells.
   A completed import status can be a no-op and is not proof of success.

Persist the normalized request, source and proposed artifact fingerprints,
validated graph path, sanitized diagnostics, verification comparisons and
token estimate in the project locations below. Report task identity, current
stage, verified effects, remaining issues and a safe resume action. Keep
credentials and tokens outside repository/project artifacts; follow the core
services' redaction and protected process-reference handling.

## Evidence and Limits

The CSV contract and both notification branches were verified by native FSM
imports followed by FSCR re-exports on Fusion 27B (`11.13.27.04.0`). Source
analysis used `11.13.27.01.0`; public task guidance was checked against
[Oracle Financials 26D](https://docs.oracle.com/en/cloud/saas/financials/26d/faigl/accounting-automation.html).
The exact-category passthrough decision was superseded by the user's approval
to use the 14 Code Search seed values as the LoV.

Early research encountered HTTP 403 at FSCR Data Loader initiation. Subsequent
skill execution on 1 December 2026 completed five FSCR imports and verified each
by re-export: a new User notification, category-code mapping, two categories in
one request, Any or No Ledger, and explicit All category/source values. The
suite added six notifications and six recipient rows while preserving all
original rows and global values. New WHO fields were populated and DFF fields
remained blank. The earlier initiation error did not recur in this run; require
the selected environment's service privileges at execution time.

Thirteen assisted preflight exercises produced the expected rejection or
clarification. These were evaluated in the execution chat, not independent
fresh-chat tests. Role-positive creation and new source/ledger exclusions were
not exercised through FSCR in this suite; their earlier native-FSM evidence
remains distinct. The current User-mode configuration correctly blocked Role
notifications without switching global preference.
Null internal default-user export is source-analyzed only; the exactly-one-row
gate protects that boundary. Blank default-role text did not clear a saved
role, so global-reference clearing is outside this skill.

Review ownership: ERP Financials pillar SME and FSCR core reviewer. Registry
validation alone never establishes a live import pass; retain the execution
and re-export evidence for each claimed result.

Version 0.1.3 aligns the runtime guidance with the release branch's Task Hook
preview, approval and final-archive verification contract. The live
results above belong to the earlier suite; local compatibility checks do not
constitute an additional Fusion test run.

Use this task metadata when invoking those skills:

- Offering: `Financials`
- Functional area / Setup Object: `General Ledger`
- Setup task name: `Manage Accounting Automation`
- Setup task code: `ORA_GL_MANAGE_ACCOUNTING_AUTOMATION`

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
