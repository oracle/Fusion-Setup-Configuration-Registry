---
skill_id: "erp.project-financial-management.project-foundation.manage-labor-costing-multipliers"
name: "Manage Labor Costing Multipliers Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Labor Costing Multipliers under the Project Foundation functional area."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Foundation"
functional_area_code: "ORA_PJF_PROJECT_FOUNDATION_FA"
task_code: "PJF_MANAGE_LABOR_COSTING_MULTIPLIERS"
task_name: "Manage Labor Costing Multipliers"
parent_skill_id: "erp.project-financial-management.project-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project financial management pillar team"
version: "0.3.0"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-labor-costing-multipliers/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-labor-costing-multipliers/current/"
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
  - "Prepares local one-row FSM archives and validation artifacts; multiple new-name creates are processed individually through the owning core/shared workflows."
required_privileges:
  - "Target task-specific setup export/import privileges through the declared FSCR executor."
---

# Manage Labor Costing Multipliers Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Labor Costing Multipliers` under `Project Foundation`.

## Setup Task Skill Contract

- task_code: `PJF_MANAGE_LABOR_COSTING_MULTIPLIERS`
- task_name: `Manage Labor Costing Multipliers`
- parent_skill_id: `erp.project-financial-management.project-foundation`
- pillar: `ERP`
- offering: `Project Financial Management`
- functional_area: `Project Foundation`
- functional_area_code: `ORA_PJF_PROJECT_FOUNDATION_FA`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Labor Costing Multipliers` under `Project Foundation`.

## Setup Task Metadata

- Task name: `Manage Labor Costing Multipliers`
- Task code: `PJF_MANAGE_LABOR_COSTING_MULTIPLIERS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

The execution boundary below takes precedence over this routing list. Catalog support establishes eligibility, not accepted row operations or runtime readiness.

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Project Financial Management`
- Functional area / Setup Object: `Project Foundation`
- Setup task name: `Manage Labor Costing Multipliers`
- Setup task code: `PJF_MANAGE_LABOR_COSTING_MULTIPLIERS`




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

Use the parent functional-area skill `erp.project-financial-management.project-foundation` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

Review ownership: ERP PPM functional SME and FSCR QA review controlled test results and any extension beyond the one-row new-name sandbox create branch.

## Execution Boundary

This assisted skill supports new-name multiplier creates in a non-production sandbox through native FSM/CSV and core.data-loader. A request containing several distinct new names is planned together and executed as separate one-row operations in the requested order, not as an atomic multirow import. A ready registry or preview does not claim completed creation. Production and multirow package execution remain held. No direct REST, standalone ESS, FBDI, HDL or browser fallback is selected.

Require Multiplier Name, Multiplier and explicit From Date, with optional To Date. Name plus From Date identifies a row; the generated internal ID is not an input. Require the exact name to be absent across every date in a fresh complete populated task export. Do not support updates, renames, end-date changes, clears, deletes, or repeats of submitted packages; hold those operations until their native matching/null/warning and reference-read contracts are established. Preserve existing rows while referenced-edit policy is undecided. No broad importer parity or atomicity is claimed.

## Required Read Order

Apply Runtime Rule Execution below before consuming the shipped registry and source anchors. Verify source/graph consistency without a readiness override.

1. ora-resource/ora_input_validation.md
2. ora-resource/ora_defaulting_rules.md
3. ora-resource/ora_dependency_readiness.md
4. ora-resource/ora_reference_lookups.md
5. ora-resource/ora_design_enforcement.md
6. ora-resource/ora_error_handling.md

## Native Package and Field Mapping

The known release 11.13.27.01.0 template has one business member, PJF_LABOR_COST_MULTIPLIER.csv, and ASM_SETUP_CSV_METADATA.xml, with one row type at sequence 1. No child, batch or scope member is declared. Acquire a fresh same-task template through shared.setup-export.task-level-export in the selected runtime workflow. Preserve target metadata, quoting and header order; map by header name because metadata attribute order differs.

```csv
"MultiplierName","StartDateActive","MultiplierNum","EndDateActive"
```

| Native field | Business input | Contract |
|---|---|---|
| MultiplierName | Multiplier Name | Exact supplied name, required, at most 20 characters |
| StartDateActive | From Date | Explicit calendar date serialized YYYY/MM/DD, preserving the day |
| MultiplierNum | Multiplier | Required decimal, precision 22 and scale 4; no inferred import rounding |
| EndDateActive | To Date | Optional create end serialized YYYY/MM/DD; omitted end is an empty native field, not a null token. Existing-row clearing is held |

## Workflow and Durable Controls

Begin runtime work with router.implementation-router and the active task-bound project workflow. Validate the one-row create, obtain a fresh complete same-task populated export, verify target/task ownership and terminal export status, inspect all same-name periods, and require wholly unused name. Failed or incomplete reads hold the operation; they are never evidence of absence. Existing-name requests cannot reach create preparation even if their proposed period is disjoint.

For a request with multiple new names, validate every input and reject duplicate proposed names before preparing any operation. Obtain a complete target-bound export and establish that every requested name is unused across all dates. Prepare a template-preserving one-row original input archive for each requested record and validate its target, members, counts, values and checksum. Present the complete checksum-ready business proposal with every identity, value, date, default, target, archive checksum and the ordered non-atomic execution plan; identify it as planning, not a Data Loader approval or a claim that a native multirow package is supported. An invalid or occupied row holds the entire request before the first submission. For a preview-only request, delegate each one-row validation and preview to the documented core.data-loader workflow, report its actual findings, and stop before approval or submission. Do not assume that a prepared business proposal is an executor preview. For execution, delegate each row separately through that same workflow with its exact task context, target and immutable input archive. Refresh current state and the template before starting validation of each new row. Once the executor has bound its preview, follow its documented integrity and approval lifecycle; do not independently reread, rebuild or replace its retained input. If the executor rejects a changed target, artifact or binding, restart its documented validation and approval workflow. Complete terminal status verification and independent readback for one row before starting the next. Submission acceptance alone leaves that row pending; stop the sequence until the active workflow permits status verification and supplies sufficient evidence. If a row fails, times out, has uncertain outcome or cannot be verified, preserve and disclose completed, uncertain and pending rows and reconcile before any retry. Never replay successful rows or claim atomicity.

Preserve the exact current metadata and four-column header, format dates as YYYY/MM/DD and decimal without grouping or exponent notation, and emit an empty To Date field when omitted. Do not round excess fractional digits. Build exactly one business row with no child/scope/batch additions. Instruct Codex to invoke the installed core.data-loader skill's documented workflow for this exact task and archive. Data Loader owns source validation, Task Hook dispatch, the applicable task-rule handoff, preview, approval and once-only submission. Evaluate this task's declared rules only through that workflow's documented handoff and return its required findings; graph readiness is not evaluated validation. Keep the exact target, create action, name-absence evidence, values, defaults, native members/counts and checksum in the task's business proposal. Return the executor's user-facing output as its workflow requires. Let that workflow own its internal preview representation, approval binding, retention and recovery. Do not import framework Python modules, invoke internal functions, prescribe a session protocol, construct approval artifacts, or call Task Validator, Task Hook or an import adapter independently. Do not add a second approval gate. Changes to target, operation or bytes must be handled through the executor's documented revalidation and approval rules. Design approval alone does not authorize import. A missing documented capability is a blocker, not permission to backport or bypass the framework.

Retain the executor's returned request/content identity, actual status and available log references in the task's sanitized run record through the declared project services. Do not assume that the executor writes a task-specific receipt or change its output contract. Use the documented core.data-loader status workflow only when the active workflow and user request authorize that status operation. If submission is terminal for the current executor request, return its required submission report and retain a pending verification stage; do not poll automatically or start another row. Once terminal status is verified through the permitted workflow, obtain an independent populated task export through shared.setup-export.task-level-export. Read the business row by Name plus From Date, compare exact value and both dates, and exclude unintended same-name rows. Compare the full pre-import business-row baseline with that export: every pre-existing row must remain unchanged and the sole addition must be the intended row. Reconcile uncertain outcomes or partial successes before a retry. Completion requires terminal acceptance and matching independent readback; an accepted process alone is insufficient. Persist validation results and diagnostics through the declared project/core services, with secrets redacted.

## Channel Assessment

| Channel | Import | Export | Runtime boundary |
|---|---|---|---|
| FSM | New-name sandbox creates use one-row previews and imports; multiple requested rows are sequenced individually | Native template and complete populated task export verified for current-state/readback | shared.setup-export.task-level-export; core.data-loader owns Task Hook dispatch and import |
| CSV | Same controlled FSM create branch | Verified four-column native format and populated rows | Format inside FSM; no separate execution route |
| ESS | Standalone multiplier job unresolved | Supporting FSM export request | Use only within its owning FSM workflow |
| REST | Unresolved | Unresolved | No verified task-specific endpoint or method selected |
| FBDI | Unresolved | Unresolved | No task-specific workbook or loader selected |
| HDL | Unresolved | Unresolved | No task-specific business object selected |

## Simple Sandbox Happy Path

Status: maintenance-branch business execution has not been run for this port. This example is illustrative; obtain current target evidence and verify each authorized execution independently. Registry and offline test results do not establish Fusion acceptance, atomic multirow imports or production support.

> Create labor costing multiplier FSCR LCM 261006 A in my sandbox, with multiplier 1.5000 and From Date 2026-10-06. Leave To Date open-ended and use documented defaults for optional fields.

This synthetic name is within 20 characters. Resolve exact-name absence across all dates through the declared fresh read before use; select another unique disposable name if necessary. No costing-rule assignment or optional prerequisite creation is requested. Expected success is exactly one row with the supplied name, decimal 1.5000, 2026-10-06 and blank To Date after terminal acceptance and independent populated task export readback. Compare decimals by value, allowing trailing-zero display differences. Keep the fixture, approval and results private. Broader repeat/update/null/delete tests are separate controlled contract tests and require their own established scope.

## Public Guidance

- [Labor Costing Multipliers and Rules, 26D guide, pages 80–82](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapfm/implementing-project-financial-management-and-grants-management.pdf#page=92)
- [Setup Task CSV Exports, 26D](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-setup-task-csv-exports.html)
- [Import Setup Data for a Task, 26D](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/Task_CSV_Import.html)

## Runtime Rule Execution

Use this task's shipped `ora-resource/ora_rule_registry.json` and its owning
Markdown sources for assisted execution. Development compilation and generated
plan checks do not run during setup execution. A ready flag alone is not proof
of source consistency or permission to act.

1. Select exactly one schema-version 3.0 task matching this manifest's task
   code and name. Require task and node readiness `ready` with no blocking
   reasons. Incomplete contracts, TBDs and unresolved source findings hold the
   affected operation; do not use a readiness override or repair rules at runtime.
2. Before external calls, verify unique node IDs, a valid start node, supported
   action types (validate_input, resolve_dependency, reference_lookup,
   apply_default, design_enforcement, evaluate_result, execution_gate,
   error_handler and terminal), existing prerequisites and transition targets, terminal nodes
   with no outgoing transitions, and a graph with no cycles or unreachable rules.
3. Read every reachable source file and heading under this task's ora-resource.
   Compare its Rule ID, sequence, action type, execution route, applicability,
   prerequisites, failure policy and outcomes with the owning Task Nodes row.
   Require each named resolver's unique definition in ora_reference_lookups.md.
   A missing source, stale anchor, undefined resolver or mismatch stops execution.
4. Start at start_node. Require each prerequisite to have passed in this run;
   comma-separated prerequisites are an AND join, never alternatives. Then
   evaluate applicability, and apply only the owning source rule. Reference
   lookups use only their declared read through the selected Core capability,
   including pagination, matching and output mapping. Defaults require their
   documented condition and override policy. Never infer another lookup or write.
5. Record the observed declared outcome and follow exactly transitions[outcome].
   Unknown outcomes stop. End at the selected terminal. A validation terminal or
   execution gate does not grant approval, submit a mutation or prove persistence.
   The task-specific execution contract in this manifest remains the only permitted handoff.
6. Retain a sanitized task-local run record with exact task code/name, status,
   current/terminal node and action type, completed path and outcomes, request
   fingerprint, resolver/default evidence references, blockers, preview/approval
   fingerprints, verified effects and one safe next action plus resume context.
   Exclude credentials, tokens, raw payloads, protected responses, opaque links
   and ETags. On resume, compare request/target/baseline bindings, refresh
   time-sensitive evidence and reconcile uncertain mutations through reads.

Preserve all task-specific scope holds, preparation checks, exact preview and
approval gates, once-only execution and independent verification. This guidance
selects no new execution route and cannot turn an incomplete contract or an
unrun live case into supported production behavior.
