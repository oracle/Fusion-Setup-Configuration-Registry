---
skill_id: "erp.project-financial-management.project-foundation.manage-project-class-categories"
name: "Manage Project Class Categories Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Project Class Categories under the Project Foundation functional area."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Foundation"
functional_area_code: "ORA_PJF_PROJECT_FOUNDATION_FA"
task_code: "PJF_MANAGE_CLASS_CATEGORIES"
task_name: "Manage Project Class Categories"
parent_skill_id: "erp.project-financial-management.project-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "ERP project financial management pillar team"
version: "0.1.1"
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
  - "core.runbook"
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-project-class-categories/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-project-class-categories/current/"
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
  - "Obtains task template/data exports and read-only reference-data-set membership through owning capabilities."
  - "Creates one new category with requested new codes/set assignments only after normal runbook/Data Loader approval."
  - "Persists redacted project artifacts and independent verification results."
required_privileges:
  - "Target-specific access to Manage Project Class Categories and FSM CSV export/import"
  - "Read access to reference-data-set LOV; verified by the owning target preflight"
---

# Manage Project Class Categories Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Project Class Categories` under `Project Foundation`.

## Setup Task Skill Contract

- task_code: `PJF_MANAGE_CLASS_CATEGORIES`
- task_name: `Manage Project Class Categories`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Project Class Categories` under `Project Foundation`.

## Setup Task Metadata

- Task name: `Manage Project Class Categories`
- Task code: `PJF_MANAGE_CLASS_CATEGORIES`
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

- Offering: `Project Financial Management`
- Functional area / Setup Object: `Project Foundation`
- Setup task name: `Manage Project Class Categories`
- Setup task code: `PJF_MANAGE_CLASS_CATEGORIES`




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

## Supported Scope

Create one previously absent project class category with its requested new class codes and existing reference-data-set assignments; read/export for comparison and verification. Start dates are explicit inputs. Existing-key writes, rename, retire/reactivate, explicit-null clear, physical deletion, set removal/replacement, project-type associations, translations and DFF values are held. Never convert create into an upsert. This skill does not classify an individual project or template or configure project types. An exact existing state may be reported without mutation; it does not authorize an update.

## Read Order and Rule Execution

Read Runtime Rule Execution below, then the shipped registry and all six Markdown sources under ora-resource. Require source/graph consistency and ready guidance without an override. The rule graph returns validation to the owning runbook, not business success. External reads belong to the declared core/shared capabilities; import belongs to core.data-loader.

Compare all reachable graph nodes with the current owning source rows before execution. Compilation and generated-plan checks remain development validation; runtime does not invoke authoring tools. Missing, changed or inconsistent guidance blocks execution pending a maintained package. A registry ready flag alone does not prove source consistency.

## Create Workflow

1. Bind the exact task, implementation project and target in core.runbook. Verify target identity, executing privileges, task availability and CSV support before live reads.
2. Obtain fresh native template and populated PJF_MANAGE_CLASS_CATEGORIES exports through shared.setup-export.task-level-export. Resolve every requested SetCode through the complete setIdSetsLOV collection via core.fusion-api.rest-api-client. A failed read never proves absence; a migration export may omit seeded sets.
3. Execute the task rules: validate shape, prove exact category absence across all object types, resolve unique sets, apply explicit create defaults and enforce compatible flags/unique parent-child keys. Accounting-source ranges must not overlap another accounting-source category. Preserve all baseline rows for verification.
4. Prepare a native UTF-8 CSV ZIP with the five members below and unchanged ASM_SETUP_CSV_METADATA.xml. Preserve exact headers and native date representation; include only requested new category/code/set rows. Retain header-only translation members and blank base-row flexfield columns. Do not invent internal IDs or lifecycle commands.
5. Use core.runbook's normal Task Hook and task-routed core.data-loader preflight. Preview target/task, all supplied/defaulted values, exact references, preservation expectations, native package bytes and SHA-256. Obtain the owning workflow's explicit approval bound to that immutable artifact. Any state, reference, operation, target or byte change invalidates approval.
6. Submit once through core.data-loader. The owning runbook retains its operation identity and returned request/process/content IDs using the core capability's receipt contract. When the user requests status/results or creation with verification, use the owning status/log capability to terminal completion; do not add unsolicited polling after initiation. Category work may commit before class-code processing; failed, partial or unknown outcomes require independent object reconciliation before any approved corrective attempt. No blind retry or route switch.
7. Independently export the task again. Verify category/options/dates/ObjectType, all intended code names/dates/descriptions and exact set memberships; compare all pre-existing business rows, translations and flexfield values unchanged. Ignore lifecycle EState in business-value comparison because it is system-derived; report it separately. Only terminal success plus matching readback and preservation marks create passed.

## Native FSM Contract

The selected route is FSM plus CSV via core.data-loader. REST provides transport and reference reads; no direct category/code CRUD route is selected. No task-specific FBDI, HDL or standalone ESS import/export contract is established; refuse these routes. All five CSV members and ASM_SETUP_CSV_METADATA.xml remain at ZIP root with unchanged task ownership and header order.

| Member | Exact ordered columns |
|---|---|
| PJF_PROJECT_CLASS_CATEGORY.csv | ClassCategory,MandatoryFlag,AutoaccountingFlag,PickOneCodeOnlyFlag,Description,StartDateActive,EndDateActive,ObjectType,AllowPercentFlag,Total100PercentFlag,AllTypesValidFlag,AttributeCategory,Attribute1,Attribute10,Attribute11,Attribute12,Attribute13,Attribute14,Attribute15,Attribute2,Attribute3,Attribute4,Attribute5,Attribute6,Attribute7,Attribute8,Attribute9 |
| PJF_PROJECT_CLASS_CODE.csv | ClassCode,ClassCategory,StartDateActive,EndDateActive,Description,AttributeCategory,Attribute1,Attribute10,Attribute11,Attribute12,Attribute13,Attribute14,Attribute15,Attribute2,Attribute3,Attribute4,Attribute5,Attribute6,Attribute7,Attribute8,Attribute9 |
| PJF_CLASS_CODE_ST.csv | PJF_PROJECT_CLASS_CODE.ClassCode,PJF_PROJECT_CLASS_CODE.ClassCategory,SetCode,SetName,Description,EState |
| PJF_PROJECT_CLASS_CATEGORY_TRANSLATION.csv | PJF_PROJECT_CLASS_CATEGORY.ClassCategory,ClassCategory,Language,SourceLang,Description |
| PJF_PROJECT_CLASS_CODE_TRANSLATION.csv | PJF_PROJECT_CLASS_CODE.ClassCode,PJF_PROJECT_CLASS_CODE.ClassCategory,ClassCode,Language,SourceLang,Description |

Category identity is ClassCategory; code identity adds ClassCode; set identity adds SetCode. The importer resolves portable category/set keys to internal IDs. Dates use YYYY/MM/DD. New open ends are blank. ObjectType is PA_PROJECTS for this scope; never copy a different exported object type as a default. SetName comes from the verified set, while set-row Description/EState remain blank because they are read-only or system-managed, not customer instructions.

All six optional flags default N on create. Accounting-source Y requires explicitly compatible MandatoryFlag and PickOneCodeOnlyFlag Y. AllTypesValidFlag Y is a best-practice choice, not a product requirement; the UI can retain N. However, the tested FSM import changed an accounting-source category's submitted AllTypesValidFlag N to Y while reporting success. Until this route is verified to preserve N, hold an accounting-source create whose final AllTypesValidFlag is N and explain the import limitation. Do not silently change the user's value or substitute another route. Total100PercentFlag Y requires AllowPercentFlag Y. Reject contradictory supplied values; never silently normalize them into a different approved intent. Do not reapply create defaults to an existing category.

## Diagnostics and Recovery

Read ora-resource/ora_error_handling.md before preview/live execution. Classify input, catalog/metadata, authentication, authorization, transport, Fusion API, process failure, timeout, persistence and approval failures under governance/error-handling-guidelines.md. Persist redacted task/target/operation, external IDs, last status, elapsed wait, log/artifact references and actionable next step under the implementation project. Never expose credentials, tokens/cache contents, private keys or full base64 packages.

Record the owning execution capability's wait_seconds and polling interval before submission. Timeout stops with the same operation identity and a later status/reconciliation path; no automatic resubmission. Report successful category work and rejected code/set rows separately. Do not assume rollback or mark an accepted request completed.

After preview approval, the Data Loader checks the retained artifact and Task Hook envelope integrity and target/runbook context; it does not rebuild the source or repeat live reference checks. A changed/missing approval-bound artifact or context requires fresh preflight and approval. Persist project-level evidence through the owning runbook; do not add auxiliary loader reports contrary to its contract.

## Required Reviewers

The responsible Project Foundation Pillar Lead or SME and an FSCR A-Team/core reviewer review this task. QA reviews behavioral test evidence. This review requirement does not replace normal runtime approval.

## Test Preparation

Offline regression checks and the assisted business-case matrix are maintained under pillars/erp/project-financial-management/noship/tests. Run the task-specific registry tests and the resource-authoring framework tests before handoff. They test compiler/planner integrity and failure routing; they do not prove execution of the business-rule text or Fusion importer acceptance. Behavioral cases require separately retained, sanitized execution and independent readback evidence. Do not publish a runnable suite from unproven seed/JUnit fixtures or infer a deletion cleanup route for this create-only scope.

## Simple Happy Path

Create a unique disposable category with one new code, explicit start dates and one currently verified existing set. Omit optional flags/descriptions/end dates to exercise documented N/blank defaults. Use the normal preview/approval/import/readback flow. A prepared ZIP or successful registry/framework check is not a passed sandbox create. Keep exhaustive edge/update/delete tests separate.

## Product Guidance

[Oracle: Considerations for Setting Up Class Categories](https://docs.oracle.com/en/cloud/saas/project-management/26b/oapfm/considerations-for-setting-up-class-categories.html) describes category options, accounting-source exclusivity, percentage protections and set/project-type relationships. Project-type assignment remains outside this bounded import release.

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
