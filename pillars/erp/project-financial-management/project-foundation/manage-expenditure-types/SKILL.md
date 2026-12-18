---
skill_id: "erp.project-financial-management.project-foundation.manage-expenditure-types"
name: "Manage Expenditure Types Setup Task Guidance"
description: "Prepares expenditure type creates and supported updates for approved native FSM import; validates target identities, native mappings and readback."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Foundation"
functional_area_code: "ORA_PJF_PROJECT_FOUNDATION_FA"
task_code: "PJF_MANAGE_EXPENDITURE_TYPES"
task_name: "Manage Expenditure Types"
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
version: "0.1.2"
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
  - "core.runbook"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-expenditure-types/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-expenditure-types/current/"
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
    - "26.10 maintenance"
side_effects:
  - "Delegates approved status updates for verified routed variation rows to the Run Book skill."
  - "Writes versioned project preparation and validation artifacts."
  - "An independently approved core.data-loader FSM submission can create one or more expenditure types and their requested class, set and optional tax children."
required_privileges:
  - "Authorized target read access for task metadata, native setup exports, expenditure type and standard lookup resources."
  - "Privileges required by core.data-loader for the exact approved FSM import."
---

# Manage Expenditure Types Setup Task Guidance

## Purpose

Prepare native FSM creates for one or more new expenditure types, each with one or more expenditure classes, one or more reference-data-set assignments and optional business-unit/tax-code rows. For an explicit update to one existing type, accept parent Description, From Date, To Date and Proceeds of Sale, class From Date and To Date, and tax classification code for an existing business unit. Fusion validates tax pair eligibility during import. Hold set-code replacement, rename, physical deletion, no-class creation, supplied translations and DFF values. An FSM import uses the set as part of assignment identity and leaves existing assignments in place when their rows are omitted.

## Run Book completion for routed variations

Check the current request and task handoff for the originating variation before preparing the execution preview. A direct parent request follows the regular parent workflow and preview. A variation row already in a Run Book is eligible only if the current request and handoff include its catalog task code.

- `PJF_MANAGE_PROCEEDS_OF_SALE_INDICATOR_ON_EXPENDITURE_TYPES`

1. Keep the parent and each requested variation in the plan. Before presenting the parent execution for approval, use the selected Fusion profile and Run Book to resolve their assigned rows by catalog task code. Record the Run Book ID, the parent and variation `ParentWorkerJourneyId` and `WorkerJourneyTaskId` values, and the exact requested change for each variation in the project execution context. If a row is missing or ambiguous, report its unresolved tracking and leave it pending.
2. Add the exact variation row and proposed **Completed at 100% after successful readback** update to the same preview as the parent execution. Present the setup and Run Book updates for approval together. An explicit end-to-end auto-approval for the current request covers the exact conditional Run Book updates disclosed in this preview. An approval scoped to import covers that import alone.
3. After the approved parent execution reaches terminal success, independently verify the saved setup for each requested variation through this skill's supported readback. Resume this step from the saved execution context when verification happens in a later turn. Reread the recorded parent and variation rows in the same Run Book.
4. When the parent is Completed and the exact approved variation is verified and still Not Started, call the [existing Run Book task update](../../../../../core/runbook/SKILL.md#update-the-current-task) with that variation's allocation and task IDs and the payload `{"status":"completed","taskPercentage":100}`. Skip a row already Completed. Leave rows with missing evidence, unexpected status, or a missing approval pending and explain the reason. For an uncertain write, read the row and follow the Run Book recovery procedure before any further action.
5. Refresh the live Run Book after reconciliation and show its actual statuses. Keep the preview, readback, update result and final Run Book read with the execution evidence.

## Setup Task Skill Contract

- task_code: `PJF_MANAGE_EXPENDITURE_TYPES`
- task_name: `Manage Expenditure Types`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Expenditure Types` under `Project Foundation`.

## Setup Task Metadata

- Task name: `Manage Expenditure Types`
- Task code: `PJF_MANAGE_EXPENDITURE_TYPES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Apply Runtime Rule Execution below to the shipped task registry and follow only the reached task nodes. Markdown remains the behavioral authority; missing or inconsistent guidance blocks execution. Use the steps below for `create`; for `update`, follow the existing-type workflow.
2. The invoking Run Book obtains current native template and setup baseline evidence through `shared.setup-export.task-level-export`. Validate exact target/task, completion, package checksums, all five CSV members, headers, child keys and unchanged ASM metadata. A template does not prove absence of an existing name.
3. Resolve current references through `core.fusion-api.rest-api-client` and the named owning validators. Use the header-level `expenditureTypesLOV` for visible identity. The class-specific `expenditureTypes` resource can return several rows for one type and omit types outside its class/set visibility; it cannot prove global name absence.
4. Normalize documented defaults and native UOM mapping, enforce the approved scope, validate the package with `shared.validation.setup-data-validator` and `shared.validation.reference-data-validator`, and return a handoff. The task-local draft preparation helper described below performs local assembly only; it is not an execution route or a substitute for the owning validators and Data Loader.
   Before starting Loader validation, check the prepared ZIP with `scripts/check_native_units.py` against a name-to-unit-meaning JSON derived from the independently verified current target receipts. This local check rejects mismatched meanings, non-Y Projects indicators, missing or duplicate parent names, and is not evidence that the supplied meanings are authentic or current. Before preview, re-evaluate the exact final native artifact and independent receipt evidence through the installed Loader Task Hook. Let that owner persist and verify its protected artifact/envelopes and single artifact-specific approval; no retained process is required. After approval, follow its saved-artifact verification without rereading original sources or rerunning task rules.
5. Preview the exact target, create action, every parent/class/set/tax row, normalized values, unchanged-state expectations and immutable ZIP digest. Disclose that tax pair eligibility is deferred to Fusion business validation. Use the existing `core.data-loader` approval workflow once for that exact action. Local design approval does not approve a Fusion import.
6. Submit the approved artifact once through `core.data-loader` in FSM mode. Preserve returned data-set/migration/request IDs and status/log evidence. On timeout, lost response, partial result or error, reconcile the same operation and current state before proposing a new artifact; never auto-retry or change routes.
7. Require terminal success and fresh independent readback of every new parent, its requested classes, sets and tax rows, all supplied values/defaults and preservation of unrelated setup. LOV responses do not expose all flags or assignments; use the owning native task export for remaining fields. A prepared handoff, accepted request or successful local check is not a passed create test.

### Update an existing type

1. Use the same native template and current-data export workflow for the exact target and task. Require complete current evidence covering the selected expenditure type and its children. The exact type name and the class codes or business unit names select existing rows. The tax request must also identify the old code. Apply only explicit field changes and validate the resulting parent and class dates when dates change.
2. After `ETYPE.UPDATE_NATIVE` passes, use the task-local [native update helper](references/native-input-preparation.md#update-an-existing-type) during `ETYPE.UPDATE_DESIGN`. Retain the parent key, full exported parent values and existing set rows as context. Include only changed class and tax rows. If the desired state already matches, follow `ETYPE.UPDATE_NOOP`. Hold any requested set replacement before package assembly.
3. Validate the exact package with the existing shared validators and installed Loader Task Hook. Preview the target, update action, selected identities, before/after values and immutable package with the owning `core.data-loader` approval workflow. Submit once in FSM mode after approval. Apply the same error, status and uncertain-outcome handling as for creates.
4. After terminal success, obtain a new data export for the same target, task and coverage through `shared.setup-export.task-level-export`. Compare requested values and preserved records against the original export with the update helper's `--readback` mode. Retain any discrepancy and reconcile before another attempt.

Use this task metadata when invoking those skills:

- Offering: `Project Financial Management`
- Functional area / Setup Object: `Project Foundation`
- Setup task name: `Manage Expenditure Types`
- Setup task code: `PJF_MANAGE_EXPENDITURE_TYPES`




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

Use the parent functional-area skill for project sequencing. Execute only this task's graph; prerequisite creation belongs to its owning task. Track generated project artifacts and run records under the manifest's project workspace policy.

Read `ora-resource/ora_input_validation.md`, `ora_reference_lookups.md`, `ora_defaulting_rules.md`, `ora_dependency_readiness.md`, `ora_design_enforcement.md` and `ora_error_handling.md` with the shipped registry after the source/graph consistency checks below.

The native package contains `PJF_PROJECT_EXPENDITURE_TYPE.csv`, `PJF_EXPENDITURE_TYPE_LINKAGE.csv`, `PJF_PROJECT_EXPENDITURE_TYPE_ST.csv`, `PJF_EXPENDITURE_TYPE_BU.csv`, `PJF_PROJECT_EXPENDITURE_TYPE_TRANSLATION.csv` and `ASM_SETUP_CSV_METADATA.xml`. Discover and preserve physical headers from the selected target template. In particular, `UnitOfMeasure1` carries the target meaning, `PjfUomIndicator=Y` selects Projects HOURS/DOLLARS, and `EState` is read-only entity state rather than a user operation. Header-only tax/translation members add no customer-supplied child records; never fabricate optional rows or IDs.

### Draft local preparation helper

`scripts/prepare_native_input.py` assembles one parent, one class and one set; `scripts/prepare_batch_native_input.py` assembles multiple parents and their class, set and tax rows. Both use normalized handoffs and current original template/baseline ZIPs; see [native-input-preparation.md](references/native-input-preparation.md). Run only after actual `ETYPE.NATIVE`, `ETYPE.IDENTITY`, `ETYPE.REFERENCES`, `ETYPE.DEFAULTS` and `ETYPE.DEPENDENCIES` have passed for every parent and the business checks within `ETYPE.DESIGN` have passed. Then perform the native package checks within `ETYPE.DESIGN`; do not record its pass outcome until both phases pass. This includes completed export status and coverage, current reference receipts and target-bound identity. A JSON flag or a matching file hash does not prove any of those facts. The helpers do not verify reference eligibility, export terminal status, coverage or receipt authenticity and cannot authorize Data Loader. They write supplied dates in the fixed native `YYYY/MM/DD` format, including for a successful, authoritative header-only baseline. Rate Required configures expenditure-item costing. It does not require a cost-rate schedule, rate reference-data set or project/job/organization context to create the type. Preserve Y for a compatible UOM; do not ask a rate-schedule follow-up question. Legacy optional rate evidence is checked only when explicitly supplied. Tax pair eligibility is deferred to Fusion business validation, not asserted by the helper. Do not claim a successful execution or parity from local preparation.

For the straightforward sandbox test, ask to create one uniquely named labor-hours type with an explicit start date, existing Labor category/revenue code, one Straight Time class and one existing set. Omitted flags become N; the class start inherits the supplied parent date. Resolve the actual sandbox values again during test preflight. Status remains not-run until submission and matching independent readback complete.

## Error, Retry and Diagnostic Policy

Apply `governance/error-handling-guidelines.md` and load the task-local error guidance before preview. Classify failures using its standard taxonomy; distinguish invalid or expired authentication, authorization/access rejection, transport failure, Fusion API error, process failure, timeout, artifact persistence and approval blockers. A generic HTTP 403 does not prove a particular missing privilege.

Delegate authentication to the declared core client: allow at most one cached-token refresh for a rejected read, never replace an explicitly supplied token, and stop after a second rejection. Do not add task-level retries around Data Loader; the owning core workflow controls its documented protocol handling. Never replay an uncertain import or perform an automatic rollback.

Data Loader returns after accepted initiation. Report the request as in progress and leave later status retrieval to the owning workflow; do not start a polling loop from this task. Any separately selected export/status workflow must supply finite wait and polling limits before it starts. On timeout, stop with target, operation, task code, process/request ID, last status, elapsed wait and the safe next-check action.

Retain sanitized diagnostics in the declared project validation/run artifacts with status, stage, failure class, message, recommended action, environment, skill ID, artifact references and returned process/request IDs. Include endpoint path, HTTP status, safe response summary and ECID when available. Retrieve available failure logs through the owning core service. Preserve partial successes and an errors array; incomplete verification cannot produce a successful completion record.

Never print or persist credentials, authorization headers, access or refresh tokens, token-cache contents, client secrets, private keys, wallet files, full Base64 payloads or sensitive customer details. Keep raw protected responses out of reusable skill files and audit reports.

Public guidance: [Create Expenditure Types](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapfm/create-expenditure-types.html), [Expenditure type lookup](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapap/op-expendituretypeslov-get.html), and [Expenditure class lookup](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapap/op-expendituretypeslov-expendituretypeid-child-expendituretypeclasseslov-get.html).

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
