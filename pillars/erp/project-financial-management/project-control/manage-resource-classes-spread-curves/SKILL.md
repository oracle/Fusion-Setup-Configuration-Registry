---
skill_id: "erp.project-financial-management.project-control.manage-resource-classes-spread-curves"
name: "Manage Resource Classes: Spread Curves Setup Task Guidance"
description: "Routes resource-class spread-curve assignments to the delivered Manage Resource Classes skill and adds or reuses its owning task in the Run Book with spread-only context."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Control"
functional_area_code: "PJF_PJO_DEPLOYED"
task_code: "PJF_MANAGE_SPREAD_CURVE_ON_RESOURCE_CLASSES"
task_name: "Manage Resource Classes: Spread Curves"
parent_skill_id: "erp.project-financial-management.project-control"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project financial management pillar team"
version: "0.2.0"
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
  - "erp.project-financial-management.project-foundation.manage-resource-classes"
uses_core:
  - "core.runbook"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-control/manage-resource-classes-spread-curves/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-control/manage-resource-classes-spread-curves/current/"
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
  - "Prepares and persists a spread-only handoff to the owning Manage Resource Classes task."
  - "May add or update the owning Run Book task only through core.runbook and its operation-specific approval workflow."
required_privileges:
  - "Run Book task read and merge/update privileges when changing an existing Run Book."
  - "Target export/import privileges are checked by the owning Manage Resource Classes workflow before its operations."
---

# Manage Resource Classes: Spread Curves Setup Task Guidance

## Purpose

Provide the Project Control entry point for assigning an existing spread curve to
one or more existing resource classes. Delegate execution to the delivered
[Manage Resource Classes](../../project-foundation/manage-resource-classes/SKILL.md)
skill in Project Foundation. This subskill selects that workflow and carries its
scope; it has no independent import, lookup adapter or rule registry.

## Setup Task Skill Contract

- task_code: `PJF_MANAGE_SPREAD_CURVE_ON_RESOURCE_CLASSES`
- task_name: `Manage Resource Classes: Spread Curves`
- parent_skill_id: `erp.project-financial-management.project-control`
- pillar: `ERP`
- offering: `Project Financial Management`
- functional_area: `Project Control`
- functional_area_code: `PJF_PJO_DEPLOYED`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill for a resource-class default spread-curve request raised under
Project Control. Keep the catalog parent as Project Control; the execution owner
is Manage Resource Classes, not the functional-area parent.

## Setup Task Metadata

- Task name: `Manage Resource Classes: Spread Curves`
- Task code: `PJF_MANAGE_SPREAD_CURVE_ON_RESOURCE_CLASSES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

The catalog flags describe this entry's metadata. They do not authorize a second
CSV route. Select the owning Manage Resource Classes workflow with task code
`PJF_MANAGE_RESOURCE_CLASS_ATTRIBUTES`, Project Financial Management / Project
Foundation. Its exports, native-package preservation, validation, Data Loader
preview/approval, submission and independent readback remain authoritative.
Never relabel the subtask's export receipt or ZIP as a parent-task artifact.

## Run Book Handoff

1. Resolve the current project, target and every requested class/curve from supplied
   inputs and existing project artifacts. Retain the initiating task code
   `PJF_MANAGE_SPREAD_CURVE_ON_RESOURCE_CLASSES` in the handoff for traceability.
2. In the implementation task plan, include **Manage Resource Classes**
   (`PJF_MANAGE_RESOURCE_CLASS_ATTRIBUTES`) as the execution owner. Reuse an
   unambiguous existing owner entry for the same target and requested class scope; match its
   task action code and recorded scope, not its display name alone. Preserve
   its unrelated scope. Multiple candidate entries or unclear class scope hold
   the handoff for resolution.
   Do not schedule two imports for the alias and its owner. Conflicting requested
   curves for the same class require resolution before execution.
3. Carry the exact target/release, all class business identities and requested curve names,
   spread-only intent, supplied artifact references and unresolved inputs into
   that task's handoff/notes. Missing values remain unresolved; do not choose a
   default curve. A proposal is not target-verified reference evidence. The
   parent's canonical spread request is `{"updates": [{"resource_class": "Labor", "spread_curve": "Exact Curve A"}, {"resource_class": "Equipment", "spread_curve": "Exact Curve B"}]}`.
   Forward the complete envelope unchanged into one owning task's context; do not
   truncate the list, fan out into per-class tasks/imports or silently combine
   overlapping requests. Reject duplicate class entries even when curves agree.
   The legacy single-class object remains accepted. In either format,
   pass target, qualified application date, receipts and routing trace as workflow
   context, not extra request fields. Keep its separate expenditure-association
   capability outside this subtask; never mix request shapes.
4. For a new implementation, return the plan to the invoking planning workflow;
   it owns initialization and Run Book creation. For an existing selected Run
   Book, use `core.runbook` to inspect and, only on the user's explicit merge
   request, merge the owning catalog task through its supported plan-merge
   contract. Pass its required envelope with `plan` and `taskNotes`; do not send
   a raw plan. Set the owning plan entry's `task_id` to
   `PJF_MANAGE_RESOURCE_CLASS_ATTRIBUTES`, name to `Manage Resource Classes`,
   offering to `Project Financial Management` and functional area to
   `Project Foundation`, with a valid sequence and context in its corresponding
   text `taskNotes` entry. For initial creation retain the same context in
   `task_description`, from which Core creates Notes. Do not replace the owner
   action code with the initiating alias. Preserve existing tasks. Reuse is a
   planning choice; do not add duplicate-name filtering to Core's merge payload.
   Use its update workflow only on the
   user's explicit update request to carry context on an existing task. Otherwise
   return the prepared plan and notes as pending. Follow its exact-operation
   preview and approval requirements before any external write. Do not create
   an ad hoc manual task as a substitute for the executable catalog task.
5. Return the selected owner and context to the invoking workflow. Invoke it only
   when that workflow reaches the owning task and releases its prerequisites;
   a prepared plan or pending Run Book change does not advance execution. Link this
   subtask's result to the owning task and its evidence. Adding the parent to a
   plan or Run Book is a routed/pending result, never configuration completion.

If project/Run Book identity, task selection, merge support or owner readiness
cannot be resolved, retain a blocked handoff with one next action. Do not create
a separate Run Book, silently omit context or fall back to direct Fusion calls.

## Spread Curve Context

The owner supports one to four nonblank spread-curve assignments, each for a
different existing seeded class, including verified no-ops. The fixed classes are Labor (1), Equipment (2),
Material Items (3) and Financial Resources (4); creation, renaming and deletion
of resource classes are outside this scope.

Use the owner's current spread-curve resolver and complete target-bound
`Manage Spread Curves` export evidence. Resolve a unique exact curve identity
and valid start/end date shape; a blank end is open. Retain and check any supplied
qualified application database date. Without one, follow the parent helper's
`currentEligibility: deferred_to_fusion` and
`locally_prepared_pending_native_validation` result: current eligibility remains
with the native FSM resolver. Do not substitute the workstation clock or call
eligibility verified. The UI and native import can differ at an end-date boundary;
do not promise parity. The selected class's already assigned inactive curve may
be preserved as a no-op after the parent's current-evidence checks. Blank requests,
explicit-null clearing and malformed supplied dates are unsupported. Omitted
other defaults preserve their current exported values.

A batch is preflighted in full before any artifact is prepared. One invalid
assignment blocks preparation. Only changed groups and all their unchanged children
enter the single native ZIP; no-op groups stay out, including inactive current
assignments. All-no-op requests submit nothing. Native execution is per group,
so local preflight does not promise atomic import. Retain each class result;
partial success or mismatched readback holds completion without automatic retry.

A spread-only change does not require new expenditure defaults, material
references or planning-usage lookups. Preserve all other defaults and classes,
including every existing selected-class expenditure-default row. Follow the
owner's native-package contract; business independence does not permit dropping
child rows or submitting a reduced package with invented headers.

Obtain the current native template and data export through the parent. If the
completed, unfiltered data export omits a requested class, use the parent's
seeded-default FSM update contract. The four classes already exist even when
their unchanged seed rows are excluded. Validate the requested curve and require
independent readback for the omitted group. Use the exported state for no-ops.

The separate catalog task `Manage Spread Curves` (`PJO_MANAGE_SPREAD_CURVES`)
owns curve definitions and distribution values. Its export is obtained through
the parent's declared shared export route; this does not depend on a separate
curve-maintenance task skill being shipped in this release. Creating or editing
a curve is separate work: route it through the invoking workflow only if a
supported maintained skill is available, otherwise return that scope as blocked.
Do not create a curve implicitly to satisfy an assignment request.
This subskill does not reschedule existing plans or assert
that existing budgets, forecasts or planning resources have changed.

## Completion and Recovery

Return the initiating and owning task identities, target, every requested class/
curve mapping, per-class result, Run Book handoff reference, status, blockers and owning evidence refs in
the setup task plan and run record. Distinguish pending routing, blocked,
verified no-op, in-progress, partial/unknown and verified completion. Only the
owner's terminal process evidence and independent preserving readback establish
a completed update; submission acceptance and Run Book status alone do not.

Use the owner's task-local resources and error handling without copying or
overriding them. If the owner is missing, inconsistent or not ready, stop the
dependent action. Core Run Book owns its bounded reads, diagnostics and
no-write-retry policy; the parent owns export/import recovery. Reconcile unknown
outcomes through those workflows before another write. Persist sanitized
diagnostics and links in the declared project artifacts; exclude credentials,
tokens, protected responses and customer data from reusable skill content.

## Durable Handoff

Resolve the selected project before writing; missing or ambiguous identity holds
the handoff. Persist the setup plan, routing context and validation checkpoints
as blueprint/validation artifacts at this manifest's declared project locations.
Use the declared artifact version manager for new versions and confirmed minor
updates; register saved artifacts through the artifact registry manager using
`schemas/project-artifact.schema.json`. Reuse unchanged artifacts and preserve
existing registrations. Update only the declared project-state categories through
the project-state manager; proposed sequencing never advances the active workflow.

Record a run using `schemas/skill-run.schema.json` under the project's run
directory and append the declared token-usage log. Keep routing/business outcome
in supported run notes and artifact references; use the schema's actual run-status
values. Link parent execution evidence without copying or replacing its receipts.
Preflight paths and reject traversal or symlinks escaping the selected project.
On write, registration, state or log failure, return `artifact_persistence`, retain
partial artifacts and stop the affected handoff. Reconcile existing checksums and
registrations before resuming only missing persistence; never replay a Fusion
operation to repair a local record.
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

Use the parent functional-area skill `erp.project-financial-management.project-control` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
