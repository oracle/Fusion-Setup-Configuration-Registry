---
skill_id: "erp.project-financial-management.project-foundation.configure-project-numbering"
name: "Configure Project Numbering Setup Task Guidance"
description: "Validates project-numbering defaults and mixed-dimension determinant overrides, preserves Configure By and unrequested values, and delegates qualified FSM CSV create/update requests to Data Loader."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Foundation"
functional_area_code: "ORA_PJF_PROJECT_FOUNDATION_FA"
task_code: "ORA_PJF_CONFIGURE_PROJECT_NUMBERING"
task_name: "Configure Project Numbering"
parent_skill_id: "erp.project-financial-management.project-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "import"
execution_mode: "hybrid"
owner_team: "ERP project financial management pillar team"
version: "0.5.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "numbering_request"
  - "target_environment"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/configure-project-numbering/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/configure-project-numbering/current/"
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
  - "Reads numbering configuration and reference evidence through the selected owning workflows."
  - "Qualified, approved FSM imports can create or update numbering setup through core.data-loader."
  - "Persists declared project artifacts, run records and token usage through project services."
required_privileges:
  - "Access to Configure Project Numbering and its requested reference data in the selected environment."
  - "Task setup-data export and import privileges for the selected owning workflows."
---

# Configure Project Numbering Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Configure Project Numbering` under `Project Foundation`.

## Setup Task Skill Contract

- task_code: `ORA_PJF_CONFIGURE_PROJECT_NUMBERING`
- task_name: `Configure Project Numbering`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Configure Project Numbering` under `Project Foundation`.

## Setup Task Metadata

- Task name: `Configure Project Numbering`
- Task code: `ORA_PJF_CONFIGURE_PROJECT_NUMBERING`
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
- Setup task name: `Configure Project Numbering`
- Setup task code: `ORA_PJF_CONFIGURE_PROJECT_NUMBERING`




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

## Numbering Request

Accept business names and explicit changes in prose, a table, or the active
Run Book's task inputs. Normalize to `operation`, `configure_by`,
`determinant_name`, `method`, `number_type`, `prefix` and `next_number` without
discarding whether a field was omitted, empty or null. Operations are
`create_override`, `update_override`, `update_default` and
`change_configure_by`. Resolve system identifiers through the reference rules.
Only include fields requested by the user or required by the chosen method.

For an override, `configure_by` identifies that row's dimension; it does not
request a change to the saved page-level Configure By. A request may combine
Project Type, Business Unit and Project Unit rows in one detail-only package.
Preserve the saved Configure By, retain all requested rows in their original
order and apply the native detail contract in the reference resource. A valid
inactive dimension alone needs no waiver. Normalize an explicit page-level
instruction such as "Change Configure By to Business Unit" to
`change_configure_by`; accept only the supported values in input validation.
One such change may accompany override changes in the same package. Several
conflicting parent targets are invalid input; never infer a parent change from
the dimensions of requested detail rows.

The task configures future project numbering. Project creation and changes to
existing project numbers belong to their own workflows. Configure By changes
and default changes have broader effects than one determinant override; preserve
that distinction in the proposal.

## Default Configuration Updates

For `update_default`, use the existing default configuration independently of
the saved Configure By. Accept valid changes to Method, manual Type, Prefix
and Next Number, including both Method transitions and same-method edits.
Preserve omitted fields except the method-dependent resets defined in the
defaulting resource. Manual requires Numeric or Alphanumeric; Automatic
requires a supplied Next Number when switching from Manual. Do not infer a
number, a Type or a different numbering basis.

The native default-update contract reuses the exact existing default detail
key and a complete native row. It preserves Configure By and every unrequested
override; ORA_PJF_NONE on the default detail is not a request to change the
parent basis to None. Show all before/after values, dependent clears and future
fallback effects in the normal Loader proposal. These default updates need no
operation-scope waiver; all ordinary validation and exact-upload approval
remain required. Explicit null/special-null encodings and omitted native columns
remain outside the qualified empty-cell contract.

## Override Updates

Existing Project Unit, Business Unit and Project Type overrides support both
Method transitions, Manual Numeric/Alphanumeric Type changes, and Automatic
Prefix/Next Number edits. Changing to Manual requires the requested Type and
clears Prefix/Next Number; changing to Automatic requires the requested Next
Number and clears Type. Apply the owning input/defaulting rules to the complete
final row. An explicitly empty Automatic Prefix clears it in every supported
dimension; omission preserves it.

These operations may share one package across active and inactive dimensions
without an operation-scope waiver. Preserve Configure By with a header-only
parent unless a separate explicit parent change passes its impact-confirmation
gate. Next Number remains exact integer text with at most 18 digits and scale
zero, including zero, negative and precision-boundary values; never round or
truncate it. Normal references, conflicts, baseline, Task Hook, exact-upload
approval and independent saved-state verification remain mandatory.

## Rule Read Order

Follow `core.data-loader`'s Task Hook and
`core/data-loader/references/task-rule-registry-execution.md`. Load this
manifest, the selected task registry, the returned execution guide and plan,
and the current source anchors:

1. [Input validation](ora-resource/ora_input_validation.md)
2. [Reference lookups](ora-resource/ora_reference_lookups.md)
3. [Dependency readiness](ora-resource/ora_dependency_readiness.md)
4. [Defaults and preservation](ora-resource/ora_defaulting_rules.md)
5. [Design enforcement](ora-resource/ora_design_enforcement.md)
6. [Errors and completion gates](ora-resource/ora_error_handling.md)

The resources define current native baseline authority and metadata-first
reference reads. The registry's readiness describes the rule contract; each
execution still needs actual complete target evidence and the owning workflow's
checks. The native operation table defines general existing-default updates,
mixed-dimension override changes, explicitly confirmed parent changes and held operations. Supplemental candidate deferral is limited
to PJN-POL-001; required identity and preservation checks remain blocking.

## Task Workflow

1. Reuse the selected implementation project, target and task context. Preflight
   the exact task identity and the project's declared artifact destinations.
   Ask for a business value only when it is missing from the available context.
2. Acquire the current native schema and whole-task populated baseline through
   `shared.setup-export.task-level-export`, using the native-evidence contract
   in the reference resource. A verified populated baseline can supply both
   schema and preservation state. For a Business Unit override, also acquire
   the declared Project Accounting membership evidence. Retain these artifacts
   in the selected project and pass their original receipts to task validation.
3. Use the owning Loader task-rule workflow to select this exact task's current
   registry and source rules. Require consistent generation evidence, the
   returned execution guide and ready plan. If required source contracts are
   unresolved or source/registry consistency cannot be established, report the
   implementation-owned gap and stop. A saved readiness label alone is insufficient.
4. Evaluate the planned nodes and their canonical tables. Required determinant
   resolution must establish complete scope, identity and eligibility. Collect
   independent blockers together; mark dependent checks Not assessed when evidence
   is missing. Record any PJN-POL-001 supplemental candidate deferral separately.
5. For an actual Configure By change, prepare the complete impact proposal and
   obtain the customer's explicit confirmation under the design resource before
   the task-rule approval handoff. Show the selected target, old/new basis,
   existing and requested overrides becoming applicable or inactive, and default
   fallback. A request to change the setting alone is not that confirmation.
   Reuse an explicit confirmation already bound to these unchanged effects;
   changed effects require renewed confirmation. Pending, declined or held
   confirmation stops the entire combined proposal before submission. If the
   saved basis already matches, preserve it without a parent row or a redundant
   impact question; process any remaining detail changes normally.
6. Hand the normalized create/update intent, confirmed parent change when any,
   task identity, selected environment,
   native schema, preservation baseline and task-rule results to
   `core.data-loader` through its defined workflow. It owns conversion, immutable
   artifact preparation, Task Hook evaluation, approval and submission. A
   proposal-ready task terminal grants no submission authority.
7. Return the owning Loader workflow's prescribed result. An accepted initiation
   remains in progress. Perform subsequent status or diagnostic work only when
   selected by that workflow; retain its actual identifiers and outcome.
8. For a completed operation, independently read saved configuration through the
   qualified reference contracts. Compare every requested field, the default,
   Configure By and unrelated overrides against the preserved baseline. A process
   completion without matching saved state is verification incomplete. Reconcile
   uncertain outcomes before considering another change.

## Blocker and Result Handoff

Use the task-specific codes in the error resource. Report
**Problem | Affected fields/cases | Owner | Next action | User action**.
Deduplicate an evidenced shared cause and retain independent causes. An unavailable
or incomplete lookup establishes neither absence nor ineligibility. Implementation
gaps belong to the implementation owner; retain the supplied business intent.

Persist the setup-task plan, proposal and validation checkpoints under this
manifest's project artifact directory. Use the declared artifact-version,
artifact-registry and project-state workflows for versioning, registration,
run records and token usage. Record actual approval status and safe resume stage.
On persistence failure, stop the affected handoff, preserve confirmed outcomes
and report artifact_persistence; repeating an import cannot repair its evidence.

Return preparation, approval, initiation, process outcome and saved-state
verification separately. A complete fresh baseline matching the requested state
returns ALREADY_MATCHES without creating an import proposal. Include exact task,
target, operation, before/after comparison, affected rows, observed preservation
and the safe next action. Keep sensitive runtime material in its owning workflow.

## Preflight, Recovery and Diagnostics

Before side effects, require consistent project/task/target identity, applicable
privileges, complete mandatory reference and baseline evidence, explicit bounded
supplemental dispositions, a ready current rule plan,
the qualified native operation, explicit downstream-impact confirmation for an
actual parent change and the Loader's exact artifact approval. Impact confirmation
is a business gate; it does not waive normal Loader validation or upload approval. The
Loader and export/reference owners retain their current authentication, retry,
polling-window, interval and timeout policies. This task introduces no separate
mutation retry or polling loop. On timeout retain the actual request/process ID,
last status, elapsed time and the owner's supported next-check action.

Persist a machine-readable validation result containing task, target, operation,
status, current node, completed outcomes, proposed or observed field comparison,
blockers, evidence references, side effects and resume stage. Use the error
resource's failure classes and the declared project services. Redact credentials,
tokens, private keys and sensitive payloads from diagnostics. Partial success
and verification failure require reconciliation; there is no promised atomic
rollback or automatic counter recovery. Reviewer groups are the Project
Financial Management SME/Pillar Lead and the FSCR core reviewer.
