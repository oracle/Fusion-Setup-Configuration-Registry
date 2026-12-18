---
skill_id: "erp.financials.receivables.manage-receivables-activities"
name: "Manage Receivables Activities Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Receivables Activities under the Receivables functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Receivables"
functional_area_code: "FIN_RECEIVABLES_DEPLOYED"
task_code: "AR_MANAGE_RECEIVABLES_ACTIVITIES"
task_name: "Manage Receivables Activities"
parent_skill_id: "erp.financials.receivables"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.1.0"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/receivables/manage-receivables-activities/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/receivables/manage-receivables-activities/current/"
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

# Manage Receivables Activities

## Purpose and scope

Use this skill to create or update Receivables Activities through the existing
project Run Book and Data Loader in FSM mode.

- Task: `AR_MANAGE_RECEIVABLES_ACTIVITIES`
- Offering: `Financials`
- Functional area: `Receivables` (`FIN_RECEIVABLES_DEPLOYED`)
- Parent skill: `erp.financials.receivables`
- CSV export/import supported: `Y`
- FSM businessObject: empty

An activity defines how a Receivables activity is accounted for. The task
package contains activity definitions and nested legal-entity details. The
nested details are not a separate import root. Keep field rules in the linked
resources. Data Loader owns package processing, import approval and Fusion writes.

## Collect the business inputs

1. Resume the selected project and active Run Book through
   `router.implementation-router`. Confirm the environment and requested
   operation before preparing setup changes.
2. Collect the activity name and business unit. For a create, collect the
   activity type and other applicable required values. For an update, collect
   the exact fields to change and retain the existing identity and ledger
   context. Ask only for missing business choices.
3. Collect accounting, tax, distribution-set, legal-entity or flexfield values
   only when applicable to the request. Use the input and reference resources
   to determine their requirements. Do not ask the user to supply internal IDs
   or audit columns, infer flexfield meaning from a storage column, or invent
   defaults.

## Standard setup workflow

1. Obtain the exact task template and fresh current setup data through
   `shared.setup-export.task-level-export`. Store exports under
   `project/{project_id}/exports/financials/receivables/manage-receivables-activities/`.
2. Identify the requested activity by name and business-unit context. Require
   a unique match for an update and established absence for a create. Stop on
   ambiguity; do not select the first match or add invented key components.
3. Apply the task resources below through the current rule planner and shared
   setup-data/reference-data validators. Preserve existing values and unrelated
   rows. Missing evidence blocks the affected change; do not assume blank or
   omitted child content means preserve or delete.
4. Hand the task identity, business design and validation evidence to
   `core.data-loader` in FSM mode. The active Run Book and loader own package
   construction, the final Task Hook, immutable preview, approval, submission
   and monitoring. Follow
   `core/data-loader/references/task-rule-registry-execution.md`.
5. Show the exact changes, effective defaults, warnings and any induced effects
   in the loader's preview. Activity approval does not authorize creation of
   prerequisite records or GL account combinations. Use the existing approval
   workflow without adding a task-specific approval step.
6. Report success only after the loader's terminal result and fresh
   reconciliation confirm the requested changes and preservation requirements.
   Return row-level errors and partial results. Reconcile an uncertain outcome
   before retrying; never resubmit automatically.

Physical deletion, renaming, business-unit/ledger reassignment and unqualified
child changes are outside the reviewed contract. Return the affected limitation
and safe next step without bypassing the normal workflow.

## Task resources

| Resource | Use |
|---|---|
| [Input validation](ora-resource/ora_input_validation.md) | Required inputs and field contracts |
| [Defaulting rules](ora-resource/ora_defaulting_rules.md) | Documented defaults and omission behavior |
| [Reference lookups](ora-resource/ora_reference_lookups.md) | Matching, references and unresolved lookup contracts |
| [Dependency readiness](ora-resource/ora_dependency_readiness.md) | Applicable prerequisites and blockers |
| [Design enforcement](ora-resource/ora_design_enforcement.md) | Business rules, identity and preservation |
| [Error handling](ora-resource/ora_error_handling.md) | Diagnostics, disclosure and retry boundaries |
| [Rule registry](ora-resource/ora_rule_registry.json) | Compiled task validation graph |

Read the owning resource when its rule applies. Retain unresolved contracts as
blocking for the affected action; a valid rule graph alone does not prove
environment readiness or a successful import. Source IDs refer to authoring
evidence, not runtime permission.

## Results and persistence

Return the task, operation, status, validated changes, missing inputs or blockers,
evidence references and the next safe step. Use the manifest's project services
for versioned artifacts, run records and token usage. Keep credentials and
customer evidence out of the reusable skill.

## Review examples

| Synthetic request | Expected handling |
|---|---|
| Update the description of Activity A in Business Unit A | Resolve one existing activity; change only the requested field through the governed loader route |
| Update Activity A without its business unit | Ask for the missing business-unit context; do not guess |
| Two current rows match the requested name and business unit | Stop for identity resolution; do not select the first row |
| Delete an activity or remove children by omitting them | Return the unsupported/unqualified operation boundary; do not construct a destructive candidate |
