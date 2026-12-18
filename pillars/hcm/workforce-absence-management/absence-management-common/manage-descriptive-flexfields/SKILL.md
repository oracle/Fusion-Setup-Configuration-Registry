---
skill_id: "hcm.workforce-absence-management.absence-management-common.manage-descriptive-flexfields"
name: "Manage Descriptive Flexfields Setup Task Guidance"
description: "Provides Absence descriptive flexfield design and task context, routing all technical execution through the shared Apps Common DFF provider."
layer: "pillar"
pillar: "HCM"
offering: "Workforce Absence Management"
functional_area: "Absence Management Common"
functional_area_code: "ORA_ABSENCE_MANAGEMENT_COMMON"
task_code: "FND_MANAGE_DESCRIPTIVE_FLEXFIELDS"
task_name: "Manage Descriptive Flexfields"
parent_skill_id: "hcm.workforce-absence-management.absence-management-common"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "HCM workforce absence management pillar team"
version: "1.3.1"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "dff_design"
  - "fusion_environment_context"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "hcm.workforce-absence-management.absence-management-common.manage-value-sets"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.fusion-api.apps-common"
  - "core.fusion-api.apps-common.descriptive-flexfields"
  - "core.fusion-api.apps-common.value-sets"
uses_core:
  - "core.fusion-api.apps-common"
  - "core.fusion-api.apps-common.descriptive-flexfields"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/workforce-absence-management/absence-management-common/manage-descriptive-flexfields/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/workforce-absence-management/absence-management-common/manage-descriptive-flexfields/current/"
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
  - "Delegates task export, approved FSM configuration import, and separately approved DFF deployment to the selected core/shared provider."
required_privileges:
  - "Access to the selected Absence DFF setup task and the privileges required by the provider's export, import, and deployment workflows."
---

# Manage Descriptive Flexfields Setup Task Guidance

## Purpose

Provides Absence DFF design, task routing, and acceptance guidance under
`Absence Management Common`. Execution is delegated to the existing
`core.fusion-api.apps-common.descriptive-flexfields` provider.

## Product Guidance Consumption

**Use when:** analyzing, designing, changing, deploying or validating an Absence
descriptive flexfield definition or its value-set assignment.

Read **Absence Management Setup Document** in the
[reference catalog](../../../../../knowledge/product-guidance/pillars/hcm/absence-management/reference.md#absence-management-setup-document)
and apply the offering's [consumption contract](../../SKILL.md#product-guidance-consumption).
Use the flexfield and value-set topics listed in Oracle's
[setup-task guidance](https://docs.oracle.com/en/cloud/saas/human-resources/faiam/setup-tasks-for-implementing-absence-management.html)
to explain the additional Absence attribute and its validation/display needs.
Identify the owning setup or worker-record DFF, applicable contexts and
compatible value set through the existing design workflow. Resolve an explicit
missing value-set dependency through its owning task; do not invent storage
columns or create values during assignment. Keep definition/deployment work
with the core DFF provider and record-value population with the owning object.

## Setup Task Skill Contract

- task_code: `FND_MANAGE_DESCRIPTIVE_FLEXFIELDS`
- task_name: `Manage Descriptive Flexfields`
- parent_skill_id: `hcm.workforce-absence-management.absence-management-common`
- pillar: `HCM`
- offering: `Workforce Absence Management`
- functional_area: `Absence Management Common`
- functional_area_code: `ORA_ABSENCE_MANAGEMENT_COMMON`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, configuring, exporting, importing, deploying, or
validating Absence DFFs under `Absence Management Common`.

## Setup Task Metadata

- Task name: `Manage Descriptive Flexfields`
- Task code: `FND_MANAGE_DESCRIPTIVE_FLEXFIELDS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## Absence DFF Design

Apply this route to each Absence DFF supported by the selected core provider.
Resolve its identity and configuration independently; an approved artifact for
one DFF must not be reused for a different DFF.

### Delivered Absence DFF Scope

Use the following domain identities to distinguish configuration requests.
All seven were present as application-seeded definitions in an Absence
Management task export for Fusion release `11.13.27.01.0`. This list is a
starting point for discovery, not a substitute for the selected environment's
current definition or proof that a segment can be created or deployed there.

| Requested object | DFF code | Domain entry point |
| --- | --- | --- |
| Absence category setup | `ANC_ABSENCE_CATEGORIES_DFF` | Absence Categories |
| Absence plan setup | `ANC_ABSENCE_PLANS_DFF` | Absence Plans |
| Absence reason setup | `ANC_ABSENCE_REASONS_DFF` | Absence Reasons |
| Absence type setup | `ANC_ABSENCE_TYPES_DFF` | Absence Types |
| Absence certification setup | `ANC_ABS_CERTIFICATIONS_DFF` | Absence Certifications |
| Reason association on an absence type | `ANC_ABS_TYPE_REASONS_DFF` | Absence Types |
| Employee absence record / recording | `ANC_PER_ABS_ENTRIES_DFF` | Workforce Absence Management → Absence Management Common |

Every row uses this task and the same Apps Common DFF provider. Keep the task
context `Workforce Absence Management` → `Absence Management Common` →
`FND_MANAGE_DESCRIPTIVE_FLEXFIELDS`, even when the business object belongs to
`Absence` or `Absences Additional`. Resolve the application ID from the target
definition; do not hard-code the ID observed in a prior export. If a requested
object or code is absent from this table, discover its exact delivered
definition through the selected provider before claiming support. Do not
invent a Leave Agreements DFF from its setup-task name.

Creating or changing a segment definition, context, value-set assignment, or
deployment belongs to this configuration route. Reading or populating an
already deployed segment on a business record belongs to that object's
declared value workflow. For absence recordings, Oracle's
[absence DFF REST resource](https://docs.oracle.com/en/cloud/saas/human-resources/farws/api-absences-absence-descriptive-flexfields.html)
describes record values; it does not create segment definitions. Developer
descriptive flexfield (DDF) values also retain their object's value workflow.
Clarify the operation when a request such as "update the DFF" does not identify
whether the definition or a record value should change.

Confirm which Absence setup object needs the additional attribute and reuse a
delivered attribute when it meets the requirement. Oracle's current
[HCM DFF reference](https://docs.oracle.com/en/cloud/saas/human-resources/fahca/human-capital-management-descriptive-flexfields-for-oracle.html)
identifies `ANC_ABSENCE_TYPES_DFF` (Absence Type Attributes) for Manage Absence
Types. Do not use an employee absence-entry DFF for an Absence Type setup
request.

Capture the DFF code, verified application ID, global or context-specific
applicability, context code, segment code, prompt, type, length, requiredness,
default, and compatible value set. Verify the existing definition and available
segment column through the selected provider's supported task artifact. Do
not infer context codes, storage columns, application IDs, or import CSV shapes.
For an optional text field such as `Additional Details`, prepare the design
without inventing the unresolved technical identifiers.

Confirm intended personas and surfaces, existing-data impact, translations,
reporting/integration needs, and the recovery baseline. A new segment does not
automatically establish visibility or reporting acceptance.

## Core DFF Workflow

Route every Absence DFF definition read, create, update, and deployment request through
`core.fusion-api.apps-common`, which selects
`core.fusion-api.apps-common.descriptive-flexfields`. The pillar owns Absence
design and acceptance; the core provider owns the supported execution route.
Do not select another offering's DFF skill or construct a separate REST,
browser, export, or import implementation in this pillar. Catalog FSM flags
remain task metadata; follow the selected core provider's current workflow for
their use.

Read [Apps Common](../../../../../core/fusion-api/apps-common/SKILL.md) and its
[DFF provider](../../../../../core/fusion-api/apps-common/descriptive-flexfields/SKILL.md),
including the provider reference, before execution. Route this task through
Apps Common's DFF route with the exact metadata below,
positive task sequence, project context, confirmed target, and selected DFF.
Catalog flags identify eligibility; they are not execution approval.

Before execution, compare the project's persisted offering, functional area,
task code, name, and positive sequence with this task contract. The task
planner's `skill_path` identifies pillar guidance; it does not replace the
Apps Common execution provider. If stale planning artifacts point to another
offering, regenerate them through the current owning core planning workflow
and verify the resulting Absence context before continuing. Do not manually
replace the selected path or copy the selector into this pillar. Record a
catalog mismatch and stop only if that workflow cannot resolve the context.

For segment or context creation and updates, load and apply the core DFF
provider's current defaulting rules and mandatory validations when declared.
Preserve explicitly supplied identities and existing values omitted from an
update. Resolve application IDs, context codes, value-set codes, available
columns, display types, and package fields from authoritative evidence. Return
the resolved blueprint, pending fields, and failed checks to the project;
do not duplicate provider defaults or validations here.

If the selected core version does not declare a required design, validation,
or execution step, record the workflow gap and stop that step. Request the
current provider through its owning workflow rather than implementing the
missing behavior in this pillar.

1. Require the project's active Run Book before a task-routed submission.
   Resolve exact task identity and the catalog export/import flags with the DFF
   provider; stop mismatched or ambiguous offering/functional-area context.
2. Let the provider delegate the selected task export to
   `shared.setup-export.task-level-export`. Follow that workflow's process,
   approval, persistence, and diagnostic requirements.
3. Let the DFF provider resolve and validate compatible existing definitions
   through `core.fusion-api.apps-common.value-sets`, following its current
   mandatory value-set checks, and prepare the requested contexts/segments
   through the supported task artifact. An existing value-set assignment is
   part of this DFF workflow. Requests to add/change child values or create a
   missing definition go to [Manage Value Sets](../manage-value-sets/SKILL.md)
   as an explicit dependency with its own capability and approval checks;
   do not silently mutate the value set or infer support for definition creation.
   Stop if the current provider does not declare the required check. Validate
   setup and reference data with
   the declared shared validators. Require the provider's valid immutable FSM
   ZIP, metadata member, task CSVs, and exact identifiers before import.
4. Let the provider delegate import to `core.data-loader`, preserving its
   Task Hook validation, immutable archive, and exact approval lifecycle.
   This is the task-scoped **FSM CSV Import** of the validated DFF setup ZIP;
   it is not a REST-mode Absence business-object load or an ApplCore API call.
   Never pass a deployment endpoint or JSON deployment body to Data Loader.
   Do not submit a separate import through direct REST or a second loader.
5. After successful configuration/import, enter the provider's separate DFF
   deployment workflow with verified application ID and flexfield code. Obtain
   its exact deployment approval immediately before execution. Do not deploy
   after an incomplete or failed import.
6. Validate the saved optional/required/default behavior and requested persona
   visibility using synthetic setup records in a nonproduction environment.
   Use a supported validation workflow selected by the project router; record
   an unresolved acceptance gap when no such workflow is declared.
   Confirm reports and integrations separately; deployment success alone does
   not establish functional acceptance.

Use this task metadata when invoking those skills:

- Offering: `Workforce Absence Management`
- Functional area / Setup Object: `Absence Management Common`
- Setup task name: `Manage Descriptive Flexfields`
- Setup task code: `FND_MANAGE_DESCRIPTIVE_FLEXFIELDS`

## Failure and Recovery

Classify incomplete design or missing identifiers as input validation;
conflicting task/catalog context as catalog mismatch; and missing exact
execution approval as an approval blocker. Stop before provider execution
when these checks fail. Delegate authentication, transport, Fusion process,
timeout, and retry handling to the selected provider; never retry an uncertain
mutation automatically. Preserve the prior configuration and partial results,
and record safe diagnostics, process/job IDs, artifact references, failure
stage, and next action in the project. Redact credentials and sensitive data.




## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`
- `dff_design`
- `fusion_environment_context`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `hcm.workforce-absence-management.absence-management-common` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
