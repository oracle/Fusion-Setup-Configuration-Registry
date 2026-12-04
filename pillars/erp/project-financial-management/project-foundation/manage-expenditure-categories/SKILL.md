---
skill_id: "erp.project-financial-management.project-foundation.manage-expenditure-categories"
name: "Manage Expenditure Categories Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Expenditure Categories under the Project Foundation functional area."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Foundation"
functional_area_code: "ORA_PJF_PROJECT_FOUNDATION_FA"
task_code: "PJF_MANAGE_EXPENDITURE_CATEGORIES"
task_name: "Manage Expenditure Categories"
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
version: "0.4.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "business_date_context_when_create_from_date_is_omitted"
  - "optional_dff_business_field_values_and_context"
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
  - "core.fusion-api.apps-common.value-sets"
uses_core:
  - "core.fusion-api.apps-common.value-sets"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-expenditure-categories/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/manage-expenditure-categories/current/"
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
  - "Writes sanitized task planning artifacts, registrations, project-state references, skill-run records and token estimates through the declared core project services."
  - "When DFF values are requested, delegates read-only Foundation DFF/value-set acquisition to existing shared/core services; the local reader only prepares proposed category cells."
required_privileges: []
---

# Manage Expenditure Categories Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Manage Expenditure Categories` under `Project Foundation`.

## Setup Task Skill Contract

- task_code: `PJF_MANAGE_EXPENDITURE_CATEGORIES`
- task_name: `Manage Expenditure Categories`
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

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Expenditure Categories` under `Project Foundation`.

## Setup Task Metadata

- Task name: `Manage Expenditure Categories`
- Task code: `PJF_MANAGE_EXPENDITURE_CATEGORIES`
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
- Setup task name: `Manage Expenditure Categories`
- Setup task code: `PJF_MANAGE_EXPENDITURE_CATEGORIES`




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

## Task Rule Scope

For preparation and Data Loader Task Hook evaluation, use the compiled
[task registry](ora-resource/ora_rule_registry.json) and its source rules.
[Input validation](ora-resource/ora_input_validation.md) defines update intents;
[defaulting](ora-resource/ora_defaulting_rules.md) specifies preservation, and
[design rules](ora-resource/ora_design_enforcement.md) specify execution gates. In particular,
To Date and DFF clear intents can be prepared but require verified native clear
serialization before execution. Do not guess an encoding or drop requested changes.

Create requires an explicit name, a matching native template and an approved
same-target identity snapshot. When From Date is omitted, apply the current
business date with the local [From Date resolver](scripts/resolve_from_date.py)
and [defaulting contract](ora-resource/ora_defaulting_rules.md#from-date-resolution).
The final native `StartDateActive` remains mandatory; invalid supplied dates and
explicit clearing are rejected. DFF input remains optional. When requested,
resolve business names/prompts through the Foundation DFF export and value-set
handoff in [reference lookups](ora-resource/ora_reference_lookups.md), then use
[the offline DFF reader](scripts/resolve_dff.py) to validate and map values.
Version 0.4.0 replaces blanket value-set validation assertions with complete
rule metadata and bound per-constraint evaluations. The reader returns exact
passed, non-applicable or unresolved checks; an unknown constraint is not an
invalid-value rejection. Older DFF evidence must be reacquired under the current
handoff, without guessed defaults. A held category does not block preparation
of independent requests, and cannot be silently removed from an agreed batch.
Version 0.4.1 applies documented character-bound code-suffix and FORMAT security
scope rules locally, retaining the acquired metadata and source references.
It does not guess a range comparator, replace null flags with defaults, or
authorize a category import.
Do not require the customer to know Attribute columns or copy answers from a
manual category export. The shared exporter supports the exact Foundation task
through supplied/catalog task context even without a dedicated pillar skill;
the PJC-only Costing skill is not its substitute. No DFF fields requested means
no new discovery gate and no claim that DFF configuration was validated. Existing
Description preservation/clearing retains its baseline and intent checks. Existing
category Name remains fixed; Description, From Date, To Date and existing DFF
values follow the canonical update rules. Context or DFF configuration changes
are outside this task's value-update route.
For update date resolution, supply the known baseline To Date (including a known
blank) when no replacement or clear is requested; this permits final-interval
validation against a changed From Date.
Registry readiness establishes an evaluable assisted contract, not fresh UI
parity, Fusion acceptance, or bulk atomicity. The owning workflow still supplies
project/Run Book binding, authentication, privileges, approval and readback.

Missing or ambiguous DFF fields block the whole affected request, never silently
drop its extension. Preserve the request and return the declared handoff to the
coordinator/router. This package does not create/configure/deploy DFF metadata;
additional-field configuration requires a supported Foundation owning workflow
and its own concrete approval. Verify any later configuration change, refresh
the mapping and revalidate before the coordinator resumes category preparation.

## Durable Task Outputs

Use [the output contract](ora-resource/ora_input_validation.md#durable-output-contract)
and [the persistence handoff](ora-resource/ora_error_handling.md#durable-output-handoff)
when producing task plans, routing or validation checkpoints. These are this
task's outputs; the parent owns its functional-area summaries and delegated
services own their exports, validation reports and loader receipts. Load the
task-local error rules before preview or live execution.

## Data Loader handoff

Hand the reviewed native package, exact task and target, requested changes,
validation findings and supporting evidence to `core.data-loader`. Use its
documented workflow; Data Loader owns source validation, preview, approval,
artifact integrity, submission, status and execution evidence. This skill owns
only task-specific preparation and rules. Return findings when Data Loader
requests task validation; do not implement or prescribe its execution lifecycle.
Existing domain restrictions and feature-owner gates remain in force.
