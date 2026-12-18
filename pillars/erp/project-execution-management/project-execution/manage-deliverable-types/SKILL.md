---
skill_id: "erp.project-execution-management.project-execution.manage-deliverable-types"
name: "Manage Deliverable Types Setup Task Guidance"
description: "Validates new customer project deliverable types with supplied or confirmed-context effective dates and compares existing types, with native FSM Data Loader handoff."
layer: "pillar"
pillar: "ERP"
offering: "Project Execution Management"
functional_area: "Project Execution"
functional_area_code: "ORA_PJT_PROJECT_EXECUTION_FA"
task_code: "PJE_MANAGE_DELIVERABLE_TYPES"
task_name: "Manage Deliverable Types"
parent_skill_id: "erp.project-execution-management.project-execution"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP project execution management pillar team"
version: "0.3.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "operation"
  - "deliverable_types"
  - "execution_date_context"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
  - "task_rule_result"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-execution/manage-deliverable-types/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/project-execution-management/project-execution/manage-deliverable-types/current/"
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
  - "Persists task plans, validation results and run records in the selected project workspace."
  - "Delegates populated FSM export process creation and download to the selected export workflow."
  - "Uses the owning workflows' managed Fusion authentication for the authorized project profile."
  - "Delegates configuration loads only through Data Loader's existing validation and approval workflow."
required_privileges:
  - "Selected target privileges required by the task-level export workflow."
  - "For an authorized load, the privileges required by the selected Data Loader workflow."
---

# Manage Deliverable Types Setup Task Guidance

## Purpose

Prepare new customer document deliverable types in Project Execution Management
and compare existing types for exact requested-field matches. Apply the task
rules to Name, Description, From Date and To Date, preserve existing state, and
route validated FSM artifacts to Data Loader.

## Read Order

1. [Input validation](ora-resource/ora_input_validation.md)
2. [Reference lookups](ora-resource/ora_reference_lookups.md)
3. [Dependency readiness](ora-resource/ora_dependency_readiness.md)
4. [Defaulting](ora-resource/ora_defaulting_rules.md)
5. [Design enforcement](ora-resource/ora_design_enforcement.md)
6. [Error handling](ora-resource/ora_error_handling.md)
7. [Compiled task rules](ora-resource/ora_rule_registry.json)

Use the task plan and its required execution guide supplied by the invoking
framework workflow. A compiled registry is not permission to submit a load.

## Supported Scope and Readiness

Support new customer types with DeliverableTypeClass DOCUMENT and exact-match
comparison of existing types. Existing-row changes return UNSUPPORTED until
their import preservation behavior is verified. Inspect the requested operation
before preparing changes. General and integration-owned types remain unchanged.

Neither native FSM CSV contains a Disabled column. If a create or update would
need to set Disabled to Yes or No, return UNSUPPORTED for that requested change.
For a read-only exact-match comparison, use the existing type's LOV DisabledFlag.
An omitted Disabled value establishes no expected saved state.
Rename, optional-field clearing and translation changes
remain held until their import behavior is established. Do not report an entire
request complete when a requested field is held.

Use deliverableTypesLOV through the standard REST workflow for identity, current
values and independent verification. Retain complete populated task exports for
native schema and EnterpriseId when preparing writes.
For a new type, preserve a valid supplied From Date. After identity establishes
a new absent type, an omitted From Date uses the explicitly supplied local
execution_date_context under the resource lookup and defaulting contracts.
Missing or unconfirmed context returns BLOCKED before package preparation;
request confirmed context or an explicit From Date. Existing comparisons ignore
omitted dates and preserve existing state. Native dates use YYYY/MM/DD.

Task execution uses the declared API/FSM workflows exclusively. There is no
Fusion setup UI navigation, browser lookup or browser fallback in validation,
defaulting, execution or verification. Acceptance/parity testing is separate
from skill execution and is never a runtime prerequisite.

The graph supports preparation and task validation for new-parent FSM creates;
runtime reference failures still block the affected request. Native import and
saved-state verification remain owned by the delegated workflows. No live
creation or cross-release compatibility is certified by a successful plan.

## Task Workflow

1. Receive the project context, target identity, operation, business values and
   original identity for an update. Require exact task code
   PJE_MANAGE_DELIVERABLE_TYPES. Keep original and proposed names separate.
   Resolve project inputs and outputs canonically beneath the selected project's
   approved workspace roots before delegating; reject traversal, escaping
   symlinks and unapproved overwrite destinations. Inspect native ZIP members
   without extracting or executing content; require the exact three expected
   regular-file members, with no links, duplicate names or additional content.
2. Evaluate the complete request's input rules, including duplicate proposed
   create names, before any reference process. Pass the Execution identity and
   Framework handoff gates in the task's error-handling resource before
   credential-bearing operations. Use the authorized project profile and the
   owning workflows' managed authentication for lookups, export, preflight,
   approved submission, status and readback. Recheck the target and profile
   before each handoff. The owning workflows reuse a valid matching Fusion login
   and handle sign-in when required.
   Then evaluate reference lookups, dependency state,
   defaults, preservation and design rules in graph order. Return missing,
   invalid or unsupported facts before preparing an executable change.
3. Invoke `core.fusion-api.rest-api-client` through its documented standard REST
   workflow for the complete deliverableTypesLOV reads in the reference rules.
   Preserve the same approved properties and managed authentication context on
   every page and verification process.
   For an absent create requiring native schema and enterprise evidence, invoke
   `shared.setup-export.task-level-export` with an explicit request for
   populated setup data for PJE_MANAGE_DELIVERABLE_TYPES in the selected target,
   solely for native schema, translation-preservation evidence and EnterpriseId.
   Resolve identity and comparison values through LOV; block conflicting sources. Template-only
   export remains appropriate for schema-only requests. Store exports in the
   selected project's exports directory. Compare native metadata and headers
   with the target; catalog support flags do not prove field parity.
4. For a configuration load, invoke the `core.data-loader` skill with the
   exact task identity, target, supported create intent and immutable FSM ZIP.
   Let its documented workflow own conversion, Task Hook evaluation, source
   review, live metadata checks, preview, approval, submission and diagnostics.
   Do not upload or initiate during planning. A blocked task rule prevents the
   handoff. Follow the owner's existing approval and Run Book requirements.
5. Delegate setup validation to `shared.validation.setup-data-validator` and
   reference validation to `shared.validation.reference-data-validator` for
   their supported checks. They cannot replace an unresolved task reader or
   establish undocumented import semantics.
6. After an authorized load, use fresh deliverableTypesLOV reads through the
   standard REST workflow and the resource Verification Contract to compare
   independently read saved values and
   preserved state with the approved change through the selected verification
   workflow. Report partial or unknown outcomes accurately. An accepted request
   or completed job alone is insufficient evidence of the business result.

## Result Contract

Return a machine-readable task_rule_result containing task_code, task_name,
operation, status, current_rule, completed_path, validated_values,
missing_fields, blockers, held_changes, artifact_refs, verification_status and
next_action. Allowed statuses are VALIDATION_FAILED, BLOCKED, UNSUPPORTED,
READY_FOR_LOADER, ALREADY_MATCHES and VERIFIED. READY_FOR_LOADER means task
validation only. Use ALREADY_MATCHES only after reliable comparison of every
requested value; use VERIFIED only after saved-state verification. No technical
template check establishes either result.

Record durable results through the project state, artifact registry and
versioning workflows named in uses_core. Preserve exact external identities in
their owning workflow's records and return safe references. Keep credentials,
tokens, raw protected payloads and tenant-specific configuration out of reusable
skill content and diagnostics.

## Failure and Recovery

Classify failures as input validation, catalog/metadata mismatch, auth/authz,
transport/environment, Fusion API, timeout, process failure, persistence or
approval blocker. Use the owning workflow for authentication and diagnostics.
Reference failure is unknown state, never evidence that a type is absent.

Do not replay an uncertain load. Retain the owner's returned process identity
and reconcile that same request before any explicitly authorized retry. Use the
selected workflow's polling interval/window; on timeout report target, task,
process identity, last status, elapsed time and the safe next check. Preserve
partial successes and do not promise automatic rollback. Changes to target,
operation or artifact invalidate the affected approval.

## Setup Task Skill Contract

- task_code: `PJE_MANAGE_DELIVERABLE_TYPES`
- task_name: `Manage Deliverable Types`
- parent_skill_id: `erp.project-execution-management.project-execution`
- pillar: `ERP`
- offering: `Project Execution Management`
- functional_area: `Project Execution`
- functional_area_code: `ORA_PJT_PROJECT_EXECUTION_FA`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Deliverable Types` under `Project Execution`.

## Setup Task Metadata

- Task name: `Manage Deliverable Types`
- Task code: `PJE_MANAGE_DELIVERABLE_TYPES`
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

- Offering: `Project Execution Management`
- Functional area / Setup Object: `Project Execution`
- Setup task name: `Manage Deliverable Types`
- Setup task code: `PJE_MANAGE_DELIVERABLE_TYPES`




## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`
- `operation`
- `deliverable_types`
- `execution_date_context` when a new absent type omits From Date

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`
- `task_rule_result`

## Implementation Notes

Use the parent functional-area skill `erp.project-execution-management.project-execution` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
