---
skill_id: "erp.project-financial-management.project-foundation.manage-organization-costing-rules"
name: "Manage Organization Costing Rules Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Organization Costing Rules under the Project Foundation functional area."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Foundation"
functional_area_code: "ORA_PJF_PROJECT_FOUNDATION_FA"
task_code: "PJF_MANAGE_LABOR_ORGANIZATION_COSTING_RULES"
task_name: "Manage Organization Costing Rules"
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
version: "0.1.8"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-organization-costing-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-organization-costing-rules/current/"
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
  - "Creates project-local proposals, validation results and previews."
  - "Exports setup data through the declared read-only route when authorized."
  - "Imports a new rule only after readiness, exact preview approval and the Data Loader execution gate pass."
required_privileges:
  - "Task-specific setup export and organization costing rule maintenance privileges"
---

# Manage Organization Costing Rules Setup Task Guidance

## Purpose

Prepare and verify new organization costing rules using the task's native FSM CSV package. A business unit, an expenditure organization, or both are required, along with an explicit end date and Common-set schedules where a schedule is supplied. A compiled registry is not source or execution readiness; stop while the authoring handoff has unresolved source findings.

## Read Order and Scope

Read ora-resource/ora_input_validation.md, ora_defaulting_rules.md, ora_reference_lookups.md, ora_dependency_readiness.md, ora_design_enforcement.md, ora_error_handling.md and the shipped ora_rule_registry.json. Apply Runtime Rule Execution below and require ready source/graph consistency without an override before execution.

Create and independent verification are the selected scope. Hold update, delete, end-date, reactivation, scope/key changes, branch switching and clearing. Verification of an existing row is read-only; creation never resubmits an existing key. Hold overtime project/task inputs until their reference and default contracts are ready. Do not create prerequisite objects, submit burden compilation, or edit rate schedules in this task.

For a standalone verification request, follow the verification branch from
`PJFOCR.INPUT` to `PJFOCR.VERIFY` and `PJFOCR.VERIFIED`. Identify the requested
row by its supplied scope, schedule type and rule start date; clarify missing
or ambiguous identity instead of choosing a row. Use a complete, current,
target-bound task data export and the declared scope lookup where needed to
establish unique identities. Return the matching saved values or an explicit
not-found result only when the complete evidence supports it. An incomplete
export or ambiguous identity is a blocker, not evidence of absence. This path
does not apply create defaults, require a proposed end date or new references,
prepare a package, enter an execution gate, or mutate Fusion.

For an explicit no-write request to preview multiple new rules, follow
`PJFOCR.INPUT` → `PJFOCR.MULTI_PREVIEW` → `PJFOCR.MULTI_REVIEW`. Independently
apply the same input, default, reference, dependency, baseline, overlap and
mapping rules to each item, retain separate identities and show every item and
its issues in one consolidated review. Check proposed items against each other
as well as the current baseline. An invalid, ambiguous or unresolved item is
held and must not be reported ready; do not silently omit it or substitute
values. This branch prepares one-row proposals only, without submitting,
entering an execution gate or authorizing a mutation. A later create request
must independently refresh applicable checks and follow the normal one-row
workflow and its approval; this preview does not establish a multirow import
contract or approve a later submission.

Where a schedule is required, accept only an independently verified ProjectRatesSetCode=COMMON schedule. Non-Common schedules and omitted end dates remain held in this first version. Follow the complete native new-row field mapping; empty optional cells do not authorize changes to existing rows.

Per the user's confirmation that the native importer keeps an omitted scope blank, accept either or both scopes. Independently resolve every supplied scope and preserve an omitted scope as blank; never fill it from an arbitrary returned record. For a single-scope request, cross-scope overlap behavior is not established. Conservatively check same-type intervals for the exact supplied scope and potentially intersecting scopes supported by current identity and membership evidence; hold if a relevant intersection is ambiguous. This is a precaution, not a claim about Fusion overlap semantics. Verify the omitted scope and all saved fields independently after import.

## Native Output Contract

Use PJF_MANAGE_LABOR_ORGANIZATION_COSTING_RULES and business object PJF_ORG_SCH_RULE. Preserve the current task's original ASM metadata and one PJF_ORG_SCH_RULE.csv member. Use all 13 columns in their original order, quoted headers and UTF-8 encoding; calendar dates serialize as YYYY/MM/DD. Do not add generated IDs, an action/delete column, forecast schedules or flexfield attributes.

```csv
"Name","Name1","ScheduleType","CompRuleSetName","RateScheduleName","StartDateActive","EndDateActive","EffectiveStartDate1","EffectiveEndDate1","ClassificationCode","Name2","Name3","ElementNumber"
```

Name is business unit; Name1 is expenditure organization; Name2 is overtime project; Name3 is overtime task display name; ElementNumber is financial task number. The rule interval is StartDateActive/EndDateActive. EffectiveStartDate1/EffectiveEndDate1 describe the joined organization record and cannot be substituted for rule dates. The alternate identity is schedule type, rule start date and resolved business-unit/organization identities.

FSM is the task execution route; CSV is its package format. Supporting FSM process submission uses REST transport. Direct organization-rule REST CRUD, standalone ESS, FBDI and HDL writes are not selected. Reference GET endpoints never authorize a rule write.

## Preview, Approval and Completion

Resolve the target, complete baseline and every applicable reference before packaging. Check absence of the exact alternate key and inclusive interval overlap for the same scope/type. Generate one straightforward new-rule proposal, preserving all unrelated setup rows. Show scope, branch, references, dates, defaults and final immutable ZIP checksum.

Use core.runbook and core.data-loader's existing approval flow; authoring or design approval does not approve an import. Submit once using the exact approved target/task/ZIP. Keep its process ID, terminal outcome, row errors and log references. Do not switch routes or resubmit an uncertain outcome.

After import, obtain a separate complete task data export through shared.setup-export.task-level-export. Require exactly one new alternate-key match with every requested value/default and all unrelated baseline rows preserved. A terminal process success without matching business-state readback is not completion. A mixed batch may partially succeed; reconcile every row before any recovery.

## Happy-Path Handoff

Prepare one disposable alternate key in the configured sandbox using existing eligible references and mandatory inputs. Verify its absence and nonoverlap first. Use documented defaults only; when the start is omitted, use the current calendar date of the computer running the skill without timezone conversion and disclose it. Require one successful create plus independent readback before reporting passed. Registry readiness is planning readiness only; never report a live test passed from graph checks. Stop any operation whose current applicable source contract, target prerequisites or approval remains unresolved.

Public functional guidance: [Organization Costing Rule Components](https://docs.oracle.com/en/cloud/saas/project-management/26d/oapfm/organization-costing-rule-components.html).

## Setup Task Skill Contract

- task_code: `PJF_MANAGE_LABOR_ORGANIZATION_COSTING_RULES`
- task_name: `Manage Organization Costing Rules`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Organization Costing Rules` under `Project Foundation`.

## Setup Task Metadata

- Task name: `Manage Organization Costing Rules`
- Task code: `PJF_MANAGE_LABOR_ORGANIZATION_COSTING_RULES`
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
- Setup task name: `Manage Organization Costing Rules`
- Setup task code: `PJF_MANAGE_LABOR_ORGANIZATION_COSTING_RULES`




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

## Error, Retry and Diagnostic Policy

Apply the standard failure taxonomy in `governance/error-handling-guidelines.md` with the task-local error guidance. Separate input/catalog, authentication, authorization, transport, Fusion API, process failure/timeout, artifact-persistence and approval failures. A generic HTTP 403 does not prove a particular missing privilege. The owning client may refresh cache-managed authentication once for an authorized read; never replace an explicit token or add task-level Data Loader retries. Reconcile uncertain writes before any separately approved recovery; do not roll back automatically.

Data Loader returns after accepted initiation. Later status checks belong to a separately selected owning workflow with finite wait/poll limits. On timeout, stop with target, task, operation, process/request ID, last status, elapsed wait and safe next action. Persist sanitized status, stage, failure class, message, recommended action, environment, skill ID, artifact references, external IDs and available log/ECID references in the declared project artifacts. Preserve partial successes with an errors array. Never print or persist credentials, authorization headers, tokens, token-cache contents, private keys, wallet files, full Base64 payloads or sensitive customer details.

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
