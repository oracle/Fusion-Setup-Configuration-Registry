---
skill_id: "erp.project-financial-management.project-foundation"
name: "Project Foundation Implementation Guidance"
description: "Provides ERP Project Financial Management implementation guidance for the Project Foundation functional area."
layer: "pillar"
pillar: "ERP"
offering: "Project Financial Management"
functional_area: "Project Foundation"
functional_area_code: "ORA_PJF_PROJECT_FOUNDATION_FA"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project financial management pillar team"
version: "0.1.6"
inputs:
  - "implementation_objective"
  - "project_context"
  - "project_foundation_scope"
  - "project_foundation_requirements"
outputs:
  - "functional_area_setup_plan"
  - "configuration_guidance"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.implementation-planning.offering-task-map-builder"
  - "shared.implementation-planning.task-dependency-resolver"
  - "shared.setup-export.functional-area-export"
uses_core:
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
  - "core.diagnostics.role-access-check"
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
  - "design_decisions"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "setup_task_sequence"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "PJF_MANAGE_REVENUE_CATEGORIES"
  - "PJF_MANAGE_EXPENDITURE_TYPES"
  - "PJF_MANAGE_LABOR_ORGANIZATION_COSTING_RULES"
  - "PJF_MANAGE_CLASS_CATEGORIES"
  - "PJF_MANAGE_RESOURCE_CLASS_ATTRIBUTES"
  - "PJF_MANAGE_PROJECT_TYPES"
  - "PJF_MANAGE_PROJECT_STATUSES"
  - "PJF_MANAGE_PROJECT_ROLES"
  - "PJF_MANAGE_PLANNING_BILLING_RESOURCE_BREAKDOWN_STRUCTURES"
  - "PJF_MANAGE_LABOR_RATE_SCHEDULES"
  - "PJF_MANAGE_WORK_TYPES"
  - "PJF_MANAGE_PROJECT_TEMPLATES"
  - "PJF_MANAGE_LABOR_COSTING_RULES"
  - "PJF_SUBMIT_PROCESS_TO_REFRESH_RESOURCE_ELEMENTS"
  - "PJF_TASK_MANAGERS_MUST_BE_PROJECT_MEMBERS_PROFILE_OPTION"
  - "ORA_PJF_MANAGE_ATTACHMENT_CATEGORIES"
  - "PJF_MANAGE_PROJECT_FOUNDATION_DESCRIPTIVE_FLEXFIELDS"
  - "ORA_PJF_MANAGE_MESSAGES"
  - "ORA_PJF_MANAGE_VALUE_SETS"
  - "PJF_MANAGE_ACTION_CONTROLS"
  - "PJF_MANAGE_PROJECT_NOTE_DESCRIPTIVE_FLEXFIELDS"
  - "PJF_MANAGE_PROJECT_NOTE_TYPE"
  - "PJF_MANAGE_JOB_MAPPINGS"
  - "ORA_PJF_CONFIGURE_PROJECT_NUMBERING"
  - "PJF_ENABLE_OVERTIME_CALCULATION_ON_BU_IMPLEMENTATION_OPT"
  - "PJF_ALLOW_FUTUREDATED_PEOPLE_PROJECT_MEMBERS_PROFILE_OPT"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "Current Oracle Fusion Cloud release"
side_effects:
  - "Writes declared functional-area project artifacts, artifact registrations, state updates, skill-run records and token-usage records through the declared core project services."
required_privileges: []
---

# Project Foundation Implementation Guidance

## Purpose

Provides ERP Project Financial Management implementation guidance for the Project Foundation functional area.

## When to Use

Use this functional-area skill after Project Financial Management scope is confirmed and the project needs project foundation setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `ERP`
- Offering: `Project Financial Management` (`PJF_PROJ_MNG`)
- Functional area / Setup Object: `Project Foundation` (`ORA_PJF_PROJECT_FOUNDATION_FA`)

## Setup Tasks

- [Manage Revenue Categories](manage-revenue-categories/SKILL.md) (`PJF_MANAGE_REVENUE_CATEGORIES`)

1. [Manage Project Types](manage-project-types/SKILL.md) (`PJF_MANAGE_PROJECT_TYPES`)
2. [Manage Project Statuses](manage-project-statuses/SKILL.md) (`PJF_MANAGE_PROJECT_STATUSES`)
3. [Manage Project Roles](manage-project-roles/SKILL.md) (`PJF_MANAGE_PROJECT_ROLES`)
4. [Manage Planning and Billing Resource Breakdown Structures](manage-planning-and-billing-resource-breakdown-structures/SKILL.md) (`PJF_MANAGE_PLANNING_BILLING_RESOURCE_BREAKDOWN_STRUCTURES`)
5. [Manage Rate Schedules](manage-rate-schedules/SKILL.md) (`PJF_MANAGE_LABOR_RATE_SCHEDULES`)
6. [Manage Work Types](manage-work-types/SKILL.md) (`PJF_MANAGE_WORK_TYPES`)
7. [Manage Project Templates](manage-project-templates/SKILL.md) (`PJF_MANAGE_PROJECT_TEMPLATES`)
8. [Manage Labor Costing Rules](manage-labor-costing-rules/SKILL.md) (`PJF_MANAGE_LABOR_COSTING_RULES`)
9. [Submit Process to Refresh Resource Breakdown Structure Element Names](submit-process-to-refresh-resource-breakdown-structure-element-names/SKILL.md) (`PJF_SUBMIT_PROCESS_TO_REFRESH_RESOURCE_ELEMENTS`)
10. [Require Task Managers to be Project Team Members](require-task-managers-to-be-project-team-members/SKILL.md) (`PJF_TASK_MANAGERS_MUST_BE_PROJECT_MEMBERS_PROFILE_OPTION`)

11. [Manage Expenditure Types](manage-expenditure-types/SKILL.md) (`PJF_MANAGE_EXPENDITURE_TYPES`)
12. [Manage Organization Costing Rules](manage-organization-costing-rules/SKILL.md) (`PJF_MANAGE_LABOR_ORGANIZATION_COSTING_RULES`)
13. [Manage Project Class Categories](manage-project-class-categories/SKILL.md) (`PJF_MANAGE_CLASS_CATEGORIES`)
14. [Manage Resource Classes](manage-resource-classes/SKILL.md) (`PJF_MANAGE_RESOURCE_CLASS_ATTRIBUTES`)
15. [Manage Labor Costing Overrides](manage-labor-costing-overrides/SKILL.md) (`PJF_MANAGE_LABOR_COSTING_OVERRIDES`)
16. [Manage Service Types](manage-service-types/SKILL.md) (`PJF_MANAGE_SERVICE_TYPES`)
17. [Manage Project Priority Values](manage-project-priority-values/SKILL.md) (`PJF_MANAGE_PROJECT_PRIORITY_VALUES`)
18. [Manage Nonlabor Resources](manage-nonlabor-resources/SKILL.md) (`PJF_MANAGE_NONLABOR_RESOURCES`)
19. [Manage Source Applications](manage-source-applications/SKILL.md) (`PJF_MANAGE_SOURCE_PRODUCTS`)
20. [Manage Reporting Resource Breakdown Structures](manage-reporting-resource-breakdown-structures/SKILL.md) (`PJF_MANAGE_REPORTING_RESOURCE_BREAKDOWN_STRUCTURES`)
21. [Manage Expenditure Categories](manage-expenditure-categories/SKILL.md) (`PJF_MANAGE_EXPENDITURE_CATEGORIES`)
22. [Specify Number of Days to Display People with Terminated Assignments](specify-number-of-days-to-display-people-with-terminated-assignments/SKILL.md) (`PJF_NUMBER_DAYS_AFTER_TERMINATION_DISP_EMP_PJTS_PROFILE_OPT`)
23. [Manage Project Foundation Attachment Categories](manage-project-foundation-attachment-categories/SKILL.md) (`ORA_PJF_MANAGE_ATTACHMENT_CATEGORIES`)
24. [Manage Project Foundation Descriptive Flexfields](manage-project-foundation-descriptive-flexfields/SKILL.md) (`PJF_MANAGE_PROJECT_FOUNDATION_DESCRIPTIVE_FLEXFIELDS`)
25. [Manage Project Foundation Messages](manage-project-foundation-messages/SKILL.md) (`ORA_PJF_MANAGE_MESSAGES`)
26. [Manage Project Foundation Value Sets](manage-project-foundation-value-sets/SKILL.md) (`ORA_PJF_MANAGE_VALUE_SETS`)
27. [Manage Action Controls](manage-action-controls/SKILL.md) (`PJF_MANAGE_ACTION_CONTROLS`)
28. [Manage Project Note Descriptive Flexfields](manage-project-note-descriptive-flexfields/SKILL.md) (`PJF_MANAGE_PROJECT_NOTE_DESCRIPTIVE_FLEXFIELDS`)
29. [Manage Job Mappings](manage-job-mappings/SKILL.md) (`PJF_MANAGE_JOB_MAPPINGS`)
30. [Configure Project Numbering](configure-project-numbering/SKILL.md) (`ORA_PJF_CONFIGURE_PROJECT_NUMBERING`)
31. [Configure Project Accounting Business Function: Overtime Calculation Indicator](configure-project-accounting-business-function-overtime-calculation-indicator/SKILL.md) (`PJF_ENABLE_OVERTIME_CALCULATION_ON_BU_IMPLEMENTATION_OPT`)
32. [Manage Project Note Type](manage-project-note-type/SKILL.md) (`PJF_MANAGE_PROJECT_NOTE_TYPE`)
33. [Allow People with Future Effective Start Dates as Project Members](allow-people-with-future-effective-start-dates-as-project-members/SKILL.md) (`PJF_ALLOW_FUTUREDATED_PEOPLE_PROJECT_MEMBERS_PROFILE_OPT`)

## Inputs

- `implementation_objective`
- `project_context`
- `project_foundation_scope`
- `project_foundation_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.

For Manage Project Templates, use its reviewed operation contracts and task
rules for root, nested and direct-child requests. Do not inherit generic
functional-area import support or infer a template write field from a UI label.
The task owns documented defaults, lookup resolution and operation-specific
validation; its active workflow still owns approval, execution and readback.

## Parent-Owned Durable Outputs

Persist this parent's `functional_area_setup_plan`, `configuration_guidance` and
`validation_checkpoints` when they are produced or changed, before returning them
as a durable handoff. Project Foundation outputs summarize the in-scope types,
statuses, roles, resource structures, rates, work types and templates, referencing
their mapped child skills and evidence. A parent checkpoint records the observed
readiness or gap; it does not certify unperformed child validation or execution.

1. Resolve one selected `project_id` from `project_context` and the active
   workflow, and reuse existing project artifacts. If no project exists, follow
   the repository project-initialization policy before writing. An ambiguous or
   conflicting project identity is an `input_validation` blocker; do not infer a
   different project or require the caller to repeat known context.
2. Preflight the candidate outputs, catalog/task identity, artifact metadata and
   destinations. Use the manifest's Project Foundation artifact directory under
   `project/{project_id}/artifacts/pillars/erp/project-financial-management/project-foundation/current/`,
   its decisions directory, run directory and shared token log as applicable.
   Resolve paths and reject traversal or symlinks escaping the selected project.
   Check existing versions and write conflicts before side effects. A missing or
   inconsistent task mapping is `catalog_or_metadata_mismatch`; an unconfirmed
   replacement is `approval_blocker`. Stop the affected handoff in either case.
3. Use `core.project-mgmt.artifact-version-manager` to compare existing and
   candidate artifacts. Create a new version for major changes; update an
   existing artifact for a minor change only after explicit confirmation. Keep
   append-only decisions and history intact. A no-change revisit reuses existing
   artifacts and registrations without replacing them.
4. Save changed parent outputs at their declared locations and register them
   through `core.project-mgmt.artifact-registry-manager` using
   `schemas/project-artifact.schema.json`: retain producing skill, location,
   version, actual review status, timestamps and checksum when available. Never
   mark an artifact approved merely because it was saved. Link child-owned
   evidence instead of copying or overwriting child artifacts or executor receipts.
5. Use `core.project-mgmt.project-state-manager` for deterministic updates
   supported by the existing state schema and limited to this parent's declared
   output categories. Record which run and artifact references caused a change.
   The `setup_task_sequence` category represents a saved planning proposal; it
   does not authorize changing the active workflow's sequence, route, current
   step or approvals. Return proposed changes to that workflow for adoption under
   its own gates; do not add state fields or maintain a parallel workflow state.
6. Record `skill_run_record` under `project/{project_id}/state/runs/` using
   `schemas/skill-run.schema.json`, with this parent's skill ID, input/output and
   artifact references, timestamps and actual status. Append a completed run for
   a successful no-change revisit as well. Record token usage at the manifest's
   shared token-log location through the declared project service's token-usage
   guidance; include the same estimate and log reference in the run's supported
   `token_usage` fields. Return the saved output and run references to the caller.

## Persistence Failure and Recovery

If an artifact write, registration, state update, run record or token-log write
fails, stop the affected parent handoff with `artifact_persistence`; do not claim
a completed durable result or continue child execution from it. Preserve safely
written artifacts and existing state. Record a failed run when writable, using
schema-supported `notes` and `artifact_refs` for the failed stage, failure class,
redacted cause, intended paths, completed writes and recommended recovery action.
If that record also cannot be written, report those details to the caller without
claiming that diagnostics were persisted or switching to another project.

Writes across these services are not assumed atomic. Do not retry blindly, delete
partial artifacts or replay child operations. On recovery, inspect existing files,
versions, checksums, registrations and state references; reconcile completed
steps and resume only the missing local persistence work, retaining the existing
versioning and confirmation gates. If a required service or supported contract
is unavailable, report the workflow gap instead of substituting another writer.
Never print or persist credentials, tokens, token-cache contents, private keys
or sensitive payloads. This procedure grants no external-operation authority.
