---
skill_id: "erp.project-financial-management.project-billing-base.manage-event-types"
name: "Manage Event Types Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Event Types under the Project Billing Base functional area."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Billing Base"
functional_area_code: "ORA_PJB_PROJ_BILLING_BASE_FA"
task_code: "PJF_MANAGE_EVENT_TYPES"
task_name: "Manage Event Types"
parent_skill_id: "erp.project-financial-management.project-billing-base"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-billing-base/manage-event-types/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-billing-base/manage-event-types/current/"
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
side_effects: []
required_privileges: []
---

# Manage Event Types Setup Task Guidance

For native FSM execution follow this task's [public Core import handoff](references/core-import-handoff.md), including retained preflight, final-archive rule evaluation, preview, approval and archive verification. This handoff uses the current installed public Core contracts; local validation does not authorize submission.

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Event Types` under `Project Billing Base`.

## Setup Task Skill Contract

- task_code: `PJF_MANAGE_EVENT_TYPES`
- task_name: `Manage Event Types`
- parent_skill_id: `erp.project-financial-management.project-billing-base`
- pillar: `ERP`
- offering: `Project Financial Management`
- functional_area: `Project Billing Base`
- functional_area_code: `ORA_PJB_PROJ_BILLING_BASE_FA`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Event Types` under `Project Billing Base`.

## Setup Task Metadata

- Task name: `Manage Event Types`
- Task code: `PJF_MANAGE_EVENT_TYPES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y`. This is catalog capability, not qualification of native creation or maintenance. The Readiness and Scope gate below controls every handoff. When that gate passes, route task work through the relevant skills:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Project Financial Management`
- Functional area / Setup Object: `Project Billing Base`
- Setup task name: `Manage Event Types`
- Setup task code: `PJF_MANAGE_EVENT_TYPES`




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

Use the parent functional-area skill `erp.project-financial-management.project-billing-base` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.


## Release Compatibility

Supported Fusion releases: 26.10 and all later releases.
There is no upper release limit or exact-build allowlist.
Do not reject, require requalification, request SME approval or fetch new SD
source solely because the target release/build is newer than the reviewed labels.

Use the target's current task catalog, acquired FSM metadata and complete state
through the existing workflows. Compatible added optional columns, changed
column order or a newer build do not by themselves block execution. Preserve
current headers and all unchanged values; never drop new fields to reproduce
a fixed column count. Only an observed incompatibility affecting the
requested operation, such as a missing required field, changed field meaning,
unavailable declared route or unsafe preservation, stops that affected operation
with the exact issue. Do not turn that issue into a blanket release blocker or
additional customer research/SME gate. All existing business, scope, identity,
seed-protection, owner-approval and independent-readback requirements still apply.

## Readiness and Scope

Use [design enforcement](ora-resource/ora_design_enforcement.md) as the authority
for supported operations, restrictions and preservation profiles. Apply the input,
reference, defaulting, dependency and error rules in the read order below before
returning a request as ready for the owning workflow.

Every applicable rule must succeed. A declared `native_enforced` outcome covers
only its named restriction; retain unknown reader coverage and reject known
conflicts. Registry readiness is not request approval or verified saved state.
The selected owner controls preview, approval, submission and independent readback.

## Resource Read Order

1. [Input validation](ora-resource/ora_input_validation.md)
2. [Reference lookups](ora-resource/ora_reference_lookups.md)
3. [Defaulting](ora-resource/ora_defaulting_rules.md)
4. [Dependencies](ora-resource/ora_dependency_readiness.md)
5. [Design enforcement](ora-resource/ora_design_enforcement.md)
6. [Error handling and execution gate](ora-resource/ora_error_handling.md)

Load the current task-node execution guide supplied by the invoking validator
or Data Loader workflow before evaluating this task's compiled registry. Require
a fresh ready plan and unchanged source anchors. This package returns task rules;
it owns no payload construction, transport or configuration write.

## Execution Ownership and Preconditions

Use the named shared/core skills through their defined workflows or documented
execution directives. Do not call their Python functions, import their modules or wrap
their private helpers. The generated export/import routes identify owners;
they do not waive any source, readiness, target, privilege or approval check.

Template/spec acquisition belongs to shared.setup-export.task-level-export;
populated data requires its own explicit scope. Keep native ZIPs and logs under
the selected project's exports directory. Authentication stays with the export
owner and core authentication, with private caches outside the repository.

For an eligible import, use core.data-loader's public persisted-preflight and
Task Hook preview lifecycle with the exact active project/Run Book/task context.
Complete normal immutable-source validation, task-rule evaluation and preview;
after contextual approval use Task Hook approval and archive verification, then
submit the saved preflight with its unchanged tool-returned validation envelope.
A later approval reuses the intact saved artifact and preview without repeating
source conversion or live rule evaluation. Do not reconstruct saved
approval files, bypass the active Run Book guard or implement an alternative
adapter. Core's approval workflow is authoritative; do not ask twice for the
same loader action. Unresolved selected-operation rules continue to block the general submission
handoff; task-rule readiness grants no execution approval or scope waiver.

Before any selected external step, verify environment, exact task, privilege,
catalog support, payload/artifact shape, destination and applicable approval.
Read-only discovery must also be selected by the active workflow. Do not invent
a manual runtime fallback when a non-UI contract is incomplete.

## Completion and Recovery

Report prepared, previewed, accepted, terminal and independently verified states
separately. A no-op requires a complete exact comparison and sends no submission.
Independent verification must cover all intended parent fields and preserved tax
and language records. The base list resource alone cannot establish completion.

Use the task error classifications and owning-service retry/timeout rules.
Refresh a rejected managed token only once; never automatically replay a live
load, import or uncertain submission. Preserve partial results and available
ProcessLog/status evidence; on timeout stop with environment, task, process or
request identifier, elapsed wait, last status and the owner's next-check path.
Persist sanitized diagnostics, run and token estimate through project services.

Repository merge reviewers: PFM Pillar Lead or SME, FSCR A-Team/core reviewer
and QA. These reviews apply to source publication and merge; they are not an
additional SME execution gate for the supported qualified operations. Execution
still follows the owning workflow's preflight, preview, approval and verification
requirements. No task-rule or audit result grants commit, push or merge authorization.

## Product Reference

[Oracle Project Management 26D — Create Event Types](https://docs.oracle.com/en/cloud/saas/project-management/26d/fapfm/create-event-types.html)
describes the basic task and optional tax associations. Operation-specific scope and preservation rules are defined in
design enforcement; this product link does not widen them.
