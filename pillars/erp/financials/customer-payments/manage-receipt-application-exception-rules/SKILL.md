---
skill_id: "erp.financials.customer-payments.manage-receipt-application-exception-rules"
name: "Manage Receipt Application Exception Rules Setup Task Guidance"
description: "Guides business intake, duplicate checking and approved creation of receipt application exception rules through shared FSM export, task validation and Data Loader."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Customer Payments"
functional_area_code: "ORA_FIN_CUSTOMER_PAYMENTS"
task_code: "AR_MANAGE_RECEIPT_APPLICATION_EXCEPTION_RULES"
task_name: "Manage Receipt Application Exception Rules"
parent_skill_id: "erp.financials.customer-payments"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.4.3"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "project_id"
  - "fusion_environment_context"
  - "receipt_application_exception_rules"
  - "processing_intent"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
  - "normalized_rule_design"
  - "fsm_package_contract"
  - "task_validation_evidence"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customer-payments/manage-receipt-application-exception-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/customer-payments/manage-receipt-application-exception-rules/current/"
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
  - "Checks duplicates through read-only BOSS GET first; automatically delegates a preauthorized exact-name FSM backup export only when the REST stage fails."
  - "Writes project design and validation evidence; delegated export creates FSM export jobs and project ZIP artifacts."
  - "Delegates approved new-rule creation to core.data-loader in FSM mode; the resource rules themselves never submit a load."
required_privileges:
  - "Set Up Receivables Receipt Application Exception Rule and appropriate reference-data-set data access"
  - "Export Import Functional Setups User (ORA_ASM_FUNCTIONAL_SETUPS_USER_ABSTRACT) for FSM CSV operations"
  - "Privileges required by the selected shared FSM export and core Data Loader workflows"
---

# Manage Receipt Application Exception Rules

## Purpose and supported scope

Guide creation of new receipt application exception rules, individually or in batches, from
business input in the selected project and environment. Use the catalog identity
in this manifest and the parent functional-area skill for task sequencing.
The supported write route is `core.data-loader` in FSM mode. Existing-record
updates, deletes and downstream configuration require a separately supported
task contract; never silently merge a CREATE request into an existing record.

## Customer interaction contract

Collect Set and Name, then Description, Active, Start Date and End Date. For each exception collect Condition, Amount, Percentage, Action and User Review Required. Reuse supplied answers; ask for missing business choices together.

Explain that both amount and percentage limits must be met. Show the supported condition/action labels from the input resource, effective dates and every omission-only default. Preserve the requested detail order. Saving setup and making a receipt-processing scenario operational are distinct scopes.

Ask for business names and choices, not internal IDs, column encodings, audit
values or child links. Resolve those from the declared lookup contracts.
For batches, validate every group and disclose invalid groups before execution;
never silently skip or combine them with existing configuration.

## Project selection and resumable intake

Complete this local intake before starting the task graph. Read the input and
default resources to distinguish required choices from eligible defaults.

1. Enter through the Implementation Router and honor an explicitly selected
   project or new-project request. Discover existing state even though project
   workspaces are ignored by Git: enumerate `project/*/state/project-state.json`
   directly, or use `rg --files --hidden --no-ignore project -g project-state.json`.
   Read candidate states and their referenced scope/task records; a directory
   name or an empty ignore-respecting search does not establish project state.
2. Reuse a project only when the user selects it or persisted context
   unambiguously identifies it. Verify its target, task mapping and Run Book
   binding. A shared environment, matching task name, newest directory or
   completed project status alone does not select a project. If several remain
   plausible, ask once with their IDs and scope; preserve the answer. With no
   suitable project, delegate initialization to the routed project workflow.
3. Determine the applicable readiness gate after project resolution. For a new
   or pending unbound project needing initial Run Book creation, use the owning
   prevalidation workflow and honor an explicit applicable run-or-skip choice.
   For an existing active Run Book, verify the selected task scope and existing
   readiness decisions; a new chat alone does not require another pre-Run Book
   choice. Preserve outstanding blockers. Changed scope or target requires the
   owning workflow's scope/readiness checks, never reuse of mismatched evidence.
   Do not reset an active Run Book or edit its status to make this task proceed.
4. Ask one consolidated question for all currently knowable missing context and
   business choices. Preserve relative dates such as today as pending until
   resolved under the date defaulting rule. Include a prevalidation choice only
   when the selected route requires it; when project selection is pending,
   first resolve it rather than assuming a new-project route.
5. Retain supplied values and pending questions while awaiting answers. Once a
   project is selected, persist the normalized request, context, current stage
   and evidence references through the existing project services. Merge replies
   into that request and resume at the first unresolved stage without asking
   answered questions again. Recheck evidence affected by changed inputs. When
   prerequisites pass, continue automatically to duplicate checking and package
   preparation. Intake answers authorize neither import nor creation; Data
   Loader still owns the immutable preview and explicit creation approval.

## Resource contract and read order

Read Data Loader's
[Task Rule Registry Execution](../../../../../core/data-loader/references/task-rule-registry-execution.md),
then the task's standard resources:

1. [Input shape, labels and code mappings](ora-resource/ora_input_validation.md).
2. [Omission-only defaults](ora-resource/ora_defaulting_rules.md).
3. [Reference lookups and FSM package contract](ora-resource/ora_reference_lookups.md).
4. [Dependency readiness](ora-resource/ora_dependency_readiness.md).
5. [Business design gates](ora-resource/ora_design_enforcement.md).
6. [Errors and execution handoff](ora-resource/ora_error_handling.md).
7. [Compiled task graph](ora-resource/ora_rule_registry.json).

These resources own task-specific behavior. Runbooks supply inputs and construct
candidates. Data Loader's Task Hook resolves and evaluates the task rules through
its standard runtime route. Require ready task validation and consistent source
anchors before execution. A compiled graph alone proves neither target readiness
nor approval. Runtime execution requires no developer tooling.

Initial input validation accepts business set selections and defers
lookup-derived evidence to its owning stages. Before preview and handoff,
require the selected-source duplicate decision, resolved references and exact
package validation. Pending intake values never waive those final gates.

## Routed workflow

1. Complete [project selection and resumable intake](#project-selection-and-resumable-intake)
   through `router.implementation-router`. Preflight the selected target, task
   identity, catalog support, access, source paths and output paths before
   external operations. Pending intake is not a completed duplicate check.
2. Check duplicates through the declared read-only BOSS route in
   `core.fusion-api.rest-api-client` first. The duplicate identity is
   **Name plus resolved SetCode**. Follow the lookup resource's target
   qualification, reference-set resolution, escaping and pagination contracts.
   Before any BOSS read, apply the task's
   [query parameter wire contract](ora-resource/ora_reference_lookups.md#boss-query-parameter-wire-contract).
   Use its raw core-client arguments at runtime; reserve its encoded cURL
   examples for manual requests and API-client imports.
   A valid match stops CREATE; a valid complete zero means empty and needs no
   FSM duplicate export.
3. Only if the primary REST stage fails, automatically delegate the verified
   exact-name **data** export to `shared.setup-export.task-level-export`.
   This read-only backup, its necessary qualification controls, bounded status
   reads and project download are preauthorized by the task policy. Do not ask
   the user for explicit approval or confirmation of that export. Record
   `authorization_mode: auto_approved`, the REST failure and export evidence.
   A qualified fallback match stops CREATE; qualified zero means empty.
   Failed, stale, template-only, partial or unqualified fallback evidence stays
   unknown and blocks CREATE. Do not bypass identity, access or path checks.
4. Obtain a fresh target template and required reference-set evidence through
   the declared shared workflow. Templates and historical attachments supply
   format evidence only. Resolve references and apply the resource defaults,
   validation and design rules. Construct only the requested new header/child
   rows, preserving member names, hierarchy and ASM metadata and applying the
   verified five-WHO-column CREATE omission. Never copy configuration rows or
   business defaults from an attached full export. Template/reference reads
   are separate from the conditional duplicate data export.
5. Validate the candidate with `shared.validation.setup-data-validator` and
   `shared.validation.reference-data-validator`. Hand the final candidate ZIP,
   exact task identity, normalized design and evidence to `core.data-loader`
   in FSM mode. Use its data-load route, immutable archive, Task Hook, preview
   and approval contract. Do not invoke Task Validator separately or introduce
   another approval gate.
6. Present the exact environment, effective configuration, defaults, child
   rows, duplicate evidence, warnings and immutable artifact for approval.
   Data Loader owns submission and monitoring under its current workflow.
   Report initiation as initiation. Claim creation only after terminal success
   and fresh target reconciliation of the intended header and child values.

## Persistence and recovery

Use this manifest's project artifact locations for normalized designs, versioned
candidate packages, lookup/validation receipts, fingerprints, diagnostics and
run records. Keep source exports under
`project/{project_id}/exports/financials/customer-payments/manage-receipt-application-exception-rules/`.
Save REST responses with the existing client's `--output` option under the
selected project's artifacts directory. Check the destination before invoking
the client and choose a fresh version path instead of replacing existing files.
Record environment/build/principal qualification and refresh changed or stale
evidence. Never put credentials or customer exports in reusable skill files.

Use the owning services for auth, transport, artifact registration and project
state. Follow the error resource's failure classes, timeouts, redaction and retry
rules. After an uncertain import, reconcile safely before any resubmission.
A read followed by FSM import is not atomic create-only protection; a concurrent
change requires refreshed evidence and a new preview when material.

## Completion and limitations

Return task identity, status, validated design, missing facts, evidence locations,
verified side effects and one safe next action. Distinguish graph readiness,
candidate validation, import initiation, verified creation and operational
receipt processing. Stop with the precise blocker when a contract, deployment,
permission or evidence requirement cannot be satisfied.

Authoring observations support the resource contract; they do not certify an
import in every environment. Qualify the current target and exact candidate
through the routed workflow on each run. Browser research is not a runtime
execution path.
