---
skill_id: "erp.project-financial-management.project-control.manage-project-control-value-sets"
name: "Manage Project Control Value Sets Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Project Control Value Sets under the Project Control functional area."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Control"
functional_area_code: "PJF_PJO_DEPLOYED"
task_code: "ORA_PJO_MANAGE_VALUE_SETS"
task_name: "Manage Project Control Value Sets"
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
  - "core.fusion-api.rest-api-client"
  - "core.fusion-api.apps-common.value-sets"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-control/manage-project-control-value-sets/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-control/manage-project-control-value-sets/current/"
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
  - "Prepares task-local artifacts; approved Fusion changes are delegated to the owning common/core capability."
required_privileges:
  - "Selected common/core capability privileges must pass its preflight before any live operation."
---

# Manage Project Control Value Sets Setup Task Guidance

For native FSM execution follow this task's [public Core import handoff](references/core-import-handoff.md), including retained preflight, final-archive rule evaluation, preview, approval and archive verification. This handoff uses the current installed public Core contracts; local validation does not authorize submission.

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Project Control Value Sets` under `Project Control`.

## Setup Task Skill Contract

- task_code: `ORA_PJO_MANAGE_VALUE_SETS`
- task_name: `Manage Project Control Value Sets`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Project Control Value Sets` under `Project Control`.

## Setup Task Metadata

- Task name: `Manage Project Control Value Sets`
- Task code: `ORA_PJO_MANAGE_VALUE_SETS`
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
- Functional area / Setup Object: `Project Control`
- Setup task name: `Manage Project Control Value Sets`
- Setup task code: `ORA_PJO_MANAGE_VALUE_SETS`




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

## PJO Common Value Set Contract

Use this task for Project Control Value Sets under its own generated identity,
APPLICATION/PJO context and exactly the 6 reviewed module associations in
[reference lookups](ora-resource/ora_reference_lookups.md). Resolve target module
identities live through the declared core BOSS client; the historical map limits
allowed key/type associations and never supplies an automatic target ID.
Current definition ownership must agree. Never infer ownership from a code prefix.

The six task-local resources define the supported create, update, clear,
same-package relationship, Subset inheritance, TABLE and existing-choice contracts,
including their evidence boundaries and unresolved variants. Test fixture settings
are not business defaults. Foundation is the maintenance reference for subsequent
common-rule changes; each task retains its own resources, graph and ownership.
No runtime delegation to another Projects value-set task is required or permitted.

Load the [core task-rule execution guide](../../../../../core/data-loader/references/task-rule-registry-execution.md),
then this task's [registry](ora-resource/ora_rule_registry.json) and all referenced
tables. Require a current successful plan without a readiness override. The
compiled graph evaluates rules and prepares handoff information; it performs no
Fusion mutations. A ready plan is not live acceptance or publication clearance.

| Request | Owner and required result |
|---|---|
| Read a definition or maintain supported existing choices | core.fusion-api.apps-common.value-sets; retain exact returned identities and reviewed delta |
| Prepare a new definition or supported change/clear | This task's canonical rules; use a current same-task blank template or suitable baseline export, then core.data-loader in FSM mode |
| Export setup or obtain a blank template | shared.setup-export.task-level-export with this exact task and selected target |
| Validate/import a supplied native package | Hand the reviewed package, exact Project Control task, target and findings to core.data-loader in FSM mode |
| Data Loader Task Hook | Evaluate this task's rules against the final immutable archive from verified Data Loader preflight and return ordered findings |

Follow the [Data Loader workflow](../../../../../core/data-loader/SKILL.md#task-hook-routing)
and [Task Hook contract](../../../../../core/data-loader/task-hook/SKILL.md).
Data Loader verifies the persisted preflight before invoking `data-load` with
the selected Project Control task context, exact task name and sequence. Evaluate
the applicable rules against the exact prepared archive as untrusted data and
return ordered results for `build-data-load-preview`, bound to
`finalData.archiveSha256`. Core owns preview, approval, archive verification
and submission. Keep the archive unchanged and use only that archive during
Task Hook evaluation. Task rules report findings without initiating another
load or performing Fusion writes.

For preparation, normalize every source requirement into a per-set/per-choice
record. Resolve exact identities, current ownership, ProtectedFlag, complete
applicable baselines, controlling members and supported field-presence semantics.
Unknown protection blocks changes; protected sets may still serve as read-only
references where allowed. Keep omitted, empty, quoted-empty, whitespace and literal
null distinct. Show all create/change/no-change/blocked outcomes and resolve
whole-batch blockers before an import-ready package. Do not coerce requirements
into fixed smoke-test lengths, flags, precision/scale or SQL sources.

Accept field-by-field attributes, prose, document tables, bounded full SELECT
requirements and complementary mixed forms under Flexible Requirement
Interpretation in ora_input_validation.md. Keep supplied, extracted, proposed,
resolved and preserved values source-traceable, with conflicts still unresolved.
SQL extraction does not prove source validity or determine missing business
settings; do not execute queries, guess projection roles or silently discard
unmodeled SQL constructs. Apply the existing clarification/design gates before
native preparation. Apply the native package rules to supplied archives and
preserve the prepared bytes throughout Task Hook evaluation.

Preserve this task's native metadata, application scope, object NodeSequence,
sections, applicable headers and parent links. Matching common field schemas do
not authorize copying another task's metadata, identity or approval. Customers
need not supply internal IDs, audit values or native CSV syntax. A blank template
is a valid greenfield starting point; a populated export is not required.

Return exact task/target, completed rule path, per-set ownership and outcomes,
requested counts/deltas, value sources, preserved fields, evidence references,
unresolved decisions versus contract gaps, artifact/hash when present and selected
capability. Load that capability's contract before handoff. It owns privileges,
preview, approval, execution and status handling. Submission is not verified
configuration; no automatic polling, write replay or rollback assumption.
Reconciliation and corrections follow the owning workflow and need fresh evidence
and approval for the corrected immutable artifact.

This task does not assign value sets to consuming fields, deploy flexfields,
configure transaction defaults/security policies, delete root definitions or
perform automatic consumer scans. COA qualifier writes and custom DFF writes on
value records remain outside the adopted native contract; preserve unchanged
SummaryFlag/FlexValueAttribute1–6 fields and retain unsupported requested deltas
in findings. DFF/EFF consumption of a value set is a separate concept.

## Customer Examples

These names are illustrative customer-owned lists, not seeded Oracle names.
They request value-set configuration, not changes to budgets or forecasts.

- “Create a Forecast Adjustment Reason value set with Scope Change, Schedule
  Change and Estimate Revision for Project Control.”
- “Add Funding Change to our existing Forecast Adjustment Reason value set.”
- “Change the description of our Budget Review Category value set to
  ‘Categories used for budget review’.”
- “Prepare the Project Control value sets described in this document and show
  me any missing decisions before import.”
- “Export the Project Control value-set template; we have not configured any
  value sets yet.”
- “Validate this Project Control value-set package and show the proposed import.”

Select the owning module from the approved module list using the customer's
business purpose; a prompt's wording is not proof of ownership. Ask only when
the intended area remains ambiguous.


## Evidence and Acceptance

The 2026-10-29 local export/template inspection found matching common CSV
headers and XML field/type/path definitions for PJC, PJF, PJB and PJO, with
task-specific identity/scope and object sequences retained. The generic export
contained PJO-owned definitions across all reviewed modules. Historical own-task
imports/readbacks cover bounded creates and relationships; the later
PJC-source campaigns are adopted evidence, not new PJO live tests. Latest
adopted update/clear variants still require own-task target verification before
claiming full production acceptance. The [offline suite](../noship/tests/value_sets/README.md)
checks the documented 26.10 Task Hook commands with synthetic Project Control
context and archive bytes.

Required reviewers: Project Control SME/pillar lead, FSCR A-Team/core reviewer and QA.

Public framework reference: Oracle Fusion 26D
[Overview of Value Sets](https://docs.oracle.com/en/cloud/saas/financials/26d/fafcf/overview-of-value-sets.html).
It describes the common validation framework and protected-data rules; it does
not prove every task-specific native omission or clear behavior.
