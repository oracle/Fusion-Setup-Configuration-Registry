---
skill_id: "hcm.workforce-absence-management.absence-management-common.manage-value-sets"
name: "Manage Value Sets Setup Task Guidance"
description: "Provides Absence value-set scope and acceptance guidance, delegating supported definition reads and child-value changes to the Apps Common Value Sets provider."
layer: "pillar"
pillar: "HCM"
offering: "Workforce Absence Management"
functional_area: "Absence Management Common"
functional_area_code: "ORA_ABSENCE_MANAGEMENT_COMMON"
task_code: "FND_MANAGE_VALUE_SETS"
task_name: "Manage Value Sets"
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
version: "1.1.2"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "fusion_environment_context"
  - "value_set_request"
  - "execution_options"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
  - "execution_result"
  - "diagnostics"
  - "audit_summary"
depends_on:
  - "core.fusion-api.apps-common"
  - "core.fusion-api.apps-common.value-sets"
uses_core:
  - "core.fusion-api.apps-common"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/workforce-absence-management/absence-management-common/manage-value-sets/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/workforce-absence-management/absence-management-common/manage-value-sets/current/"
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
  - "Delegates supported child-value creation, update, or deletion to the core Value Sets provider after exact approval."
required_privileges:
  - "Access to read the selected value-set definition and the provider privileges required for the requested child-value operation."
---

# Manage Value Sets Setup Task Guidance

## Purpose

Provides Absence value-set planning, provider routing, and acceptance guidance
for `Manage Value Sets` under `Absence Management Common`. The pillar retains
the Absence requirement and task context; the core provider owns technical
execution and supported operations.

## Product Guidance Consumption

**Use when:** analyzing explicit value-set definition inspection, supported
value management or an Absence flexfield's value-set dependency.

Read **Absence Management Setup Document** in the
[reference catalog](../../../../../knowledge/product-guidance/pillars/hcm/absence-management/reference.md#absence-management-setup-document)
and apply the offering's [consumption contract](../../SKILL.md#product-guidance-consumption).
Use the flexfield/value-set topic listed in Oracle's
[setup-task guidance](https://docs.oracle.com/en/cloud/saas/human-resources/faiam/setup-tasks-for-implementing-absence-management.html)
to explain the requested segment validation and identify the consuming Absence
definition. Distinguish definition inspection from child-value changes and
segment assignment. Retain the current provider's unsupported-definition-write
boundary and delegate segment assignment to Manage Descriptive Flexfields.
Common setup is conditional on the requirement; ordinary LOV selection does
not authorize a value-set change.

## Setup Task Skill Contract

- task_code: `FND_MANAGE_VALUE_SETS`
- task_name: `Manage Value Sets`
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

Use this skill for an explicit Absence value-set definition lookup or a request
to read, add, update, or delete valid values in an existing value set. Clarify
whether the request concerns the definition, a child value, or a DFF segment's
value-set assignment before selecting an operation.

## Setup Task Metadata

- Task name: `Manage Value Sets`
- Task code: `FND_MANAGE_VALUE_SETS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- Catalog CSV export/import eligibility: `Y`; not an execution route or approval
- Data Loader import mode: `FSM`
- Business Object: ``

## Core Value Sets Workflow

Read [Apps Common](../../../../../core/fusion-api/apps-common/SKILL.md) and its
[Value Sets provider](../../../../../core/fusion-api/apps-common/value-sets/SKILL.md),
including the provider's reference, before execution. Route through
`core.fusion-api.apps-common` → `core.fusion-api.apps-common.value-sets`.
Do not select another offering's Manage Value Sets skill or implement a
separate client, payload builder, or lookup resolver in this pillar.

The catalog FSM mode and export/import flags remain task metadata. They do not
authorize a Data Loader or FSM submission for this workflow. Do not substitute
a browser, direct REST call, export/import utility, or loader when the selected
provider does not support an operation.

Invoke the declared Apps Common Value Sets route directly for these operations,
following the Global Human Resources pattern. This core provider does not
declare a Run Book, task-context planner, or Task Hook prerequisite. Retain the
Absence task metadata for project traceability; do not run the shared setup-task
matcher to choose another pillar before this REST provider workflow. DFF setup
imports retain their own provider's task-context and Run Book requirements.

| Request | Provider responsibility |
| --- | --- |
| Read a value-set definition or table-validation metadata | Resolve the existing set and return its supported definition metadata |
| Read, create, update, or delete a value-set child value | Apply the provider's supported value operation and exact write approval |
| Create, update, or delete a value-set definition | Unsupported by the current provider; record the requirement and workflow gap for A-Team/core |
| Assign an existing compatible value set to an Absence DFF segment | Route to [Manage Descriptive Flexfields](../manage-descriptive-flexfields/SKILL.md); the core DFF provider owns assignment and compatibility checks |

Oracle's current [definition endpoints](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-value-sets.html)
document reads, while [child-value endpoints](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-value-sets-values.html)
document value operations. Re-read the selected provider's current capability
contract before claiming support for a new definition operation; do not infer
it from the task name, CSV flags, or child-value support.

1. Confirm project context, target environment, explicit operation, value-set
   code or returned identity, and requested business changes. Preserve the
   Absence metadata below in the project record and select the declared core
   Value Sets provider. No setup-task planning or FSM submission is needed for
   its supported definition reads and child-value operations.
2. Invoke the provider for authoritative reads. Resolve a unique existing set
   and, for update/delete, the exact child value. Use identifiers returned by
   Fusion; do not derive them from a display name or reuse an identifier from
   another environment. Missing, ambiguous, or inaccessible definitions are
   unresolved dependencies, not permission to create them.
3. For supported child-value changes, let the provider validate its current
   fields, reference identities, privileges, and request body. Preserve omitted
   update fields and scope changes to the selected set and requested values.
   Unsupported validation types or fields remain blockers.
4. Present the provider's exact target environment, operation, returned resource
   identities, and payload or immutable payload artifact. Obtain explicit
   approval immediately before its declared write step, invoke that step once,
   and do not retry an uncertain mutation automatically. Approval for a DFF
   design or another setup task does not approve a value-set value change.
5. Re-read through the same provider and reconcile requested changes, retaining
   any partial or uncertain outcome. Persist the selected route, safe identity
   evidence, request/result references, validation outcome, diagnostics, and
   next action in this skill's project workspace. Redact sensitive values and
   authentication material. Do not report functional acceptance from a local
   plan or HTTP success alone.

Creating the value-set definition or changing its validation type is a separate
operation from adding values to an existing definition. When unsupported,
prepare the Absence requirement and record the provider gap without making a
live call. A-Team/core owns the missing execution capability.

## Absence Integration Boundary

Use this task only for explicit value-set work. The six Absence setup skills'
ordinary LOV selections, lookup codes, and resolved parent payload values keep
their declared business-object workflows; they do not require a value-set
write or a new unconditional prerequisite. A plan's "normalized value set"
means its prepared field values and is not an Apps Common value-set definition.

DFF segment assignment stays with the Absence DFF task and its core provider.
Populate already deployed flexfield record values through the owning object's
declared value workflow. If a DFF design requires a new set or new child values,
record and resolve that explicit dependency through this task before resuming
the DFF workflow; do not silently change values during segment configuration.

Use this task metadata when invoking those skills:

- Offering: `Workforce Absence Management`
- Functional area / Setup Object: `Absence Management Common`
- Setup task name: `Manage Value Sets`
- Setup task code: `FND_MANAGE_VALUE_SETS`




## Failure and Recovery

Classify missing inputs or unsupported fields as input validation; conflicting
task context as catalog mismatch; and missing exact write approval as an
approval blocker. Record an unsupported definition operation as an input
validation/workflow gap with its requested operation and owning core provider.
Delegate authentication, privilege, transport, and Fusion API handling to that
provider. Preserve partial results and stop after an uncertain write; reconcile
the current resource before any separately approved retry. Do not add polling
or a background job unless the selected provider declares one.

## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`
- `fusion_environment_context`
- `value_set_request`
- `execution_options`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`
- `execution_result`
- `diagnostics`
- `audit_summary`

## Implementation Notes

Use the parent functional-area skill `hcm.workforce-absence-management.absence-management-common` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
