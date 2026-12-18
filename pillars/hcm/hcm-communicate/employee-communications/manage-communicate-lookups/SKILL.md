---
skill_id: "hcm.hcm-communicate.employee-communications.manage-communicate-lookups"
name: "Manage Communicate Lookups Setup Task Guidance"
description: "Reviews and safely manages approved HCM Communicate Common Lookup types and codes through the shared Common Lookups capability."
layer: "pillar"
pillar: "HCM"
offering: "HCM Communicate"
functional_area: "Employee Communications"
functional_area_code: "ORA_IRC_EMPLOYEE_CAMPAIGNS"
task_code: "ORA_IRC_COMMUNICATE_LOOKUPS"
task_name: "Manage Communicate Lookups"
parent_skill_id: "hcm.hcm-communicate.employee-communications"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "HCM hcm communicate pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "requested_business_change"
  - "target_environment"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "communicate_common_lookup_review"
  - "immutable_lookup_change_preview"
  - "post_change_verification"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.fusion-api.apps-common.lookups"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.fusion-api.apps-common.lookups"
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
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-communicate/employee-communications/manage-communicate-lookups/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/hcm/hcm-communicate/employee-communications/manage-communicate-lookups/current/"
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
  - "Delegates one explicitly approved supported Common Lookup type or lookup-code create, update, or delete."
  - "Delegates an explicitly requested, validated, and approved FSM CSV import to core.data-loader."
required_privileges:
  - "Read and applicable lookup mutation access required by core.fusion-api.apps-common.lookups in the selected Fusion environment."
  - "FSM import privileges are required only for an explicitly requested CSV import package."
---

# Manage Communicate Lookups Setup Task Guidance

## Purpose

Provides a business-first hybrid wrapper for reviewing and managing approved HCM Communicate Common Lookup types and codes, with read-only translation access. The shared Common Lookups skill owns all live transport; this wrapper owns HCM Communicate prefix scope, business intake, field protection, approval, verification, and project audit rules.

## Setup Task Skill Contract

- task_code: `ORA_IRC_COMMUNICATE_LOOKUPS`
- task_name: `Manage Communicate Lookups`
- parent_skill_id: `hcm.hcm-communicate.employee-communications`
- pillar: `HCM`
- offering: `HCM Communicate`
- functional_area: `Employee Communications`
- functional_area_code: `ORA_IRC_EMPLOYEE_CAMPAIGNS`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `FSM`
- businessObject: ``
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Manage Communicate Lookups` under `Employee Communications`.

## Hybrid Wrapper Contract

- Accept business-language HCM Communicate outcome, experience, policy, and terminology requests; resolve the technical operation internally.
- Treat a Common Lookup type as task-owned only when its exact LookupType starts with `ORA_IRC` or `ORA_HCO`.
- Use only the Common Lookup view of `core.fusion-api.apps-common.lookups` for type/code reads and supported CRUD and for read-only translations.
- Never construct REST URLs, call curl, manage OAuth, use browser automation, or duplicate Common Lookups transport.
- Read the exact current parent and code as applicable; prove create absence; preserve identity, ownership evidence, seed identity when returned, protected fields, and every unrequested value.
- Permit only field deltas established by current documented response metadata. Never infer ModuleId filters, API ownership discovery, module details, protection attributes, or translation mutation.
- Require the task-local immutable preview and exact approval immediately before one delegated mutation, then freshly verify the affected resource and persist only sanitized evidence.
- Use CSV export or FSM CSV import only when explicitly requested; neither is a fallback for review or CRUD.

## Task-Local Resource Read Order

1. `ora-resource/ora_input_validation.md`
2. `ora-resource/ora_reference_lookups.md`
3. `ora-resource/ora_design_enforcement.md`
4. `ora-resource/ora_error_handling.md`
5. `ora-resource/ora_rule_registry.json`

The compiled registry is an execution handoff, not authorization. Apply its task-specific approval gate immediately before delegating one Common Lookup mutation.

## Preflight Checks

Follow `governance/error-handling-guidelines.md` and the task-local resource read order before preview or execution.

- Validate the business outcome, operation, target environment, required privileges, and provider-managed session state.
- Resolve one exact owned parent and code when applicable. Require case-sensitive `ORA_IRC` or `ORA_HCO` prefixes.
- Freshly read required current resources and establish exact absence for creates through the Common Lookup provider.
- Validate requested fields against documented metadata. Preserve identity, ownership evidence, seed identity, protected fields, and unrequested values.
- Validate payload shape, source file existence and type, and destination paths within the selected project workspace.
- For explicit CSV requests, confirm current catalog flags, task identity, package validity, and required validation results.
- Use supported preview or dry-run behavior. Present the immutable preview before requesting approval for one delegated lookup mutation.
- Keep `core.data-loader` approval authoritative for FSM imports. Do not add a duplicate approval gate.
- Stop before side effects for ambiguous matches, unsupported fields or CSV flags, missing guidance, unsafe paths, or overwrite conflicts.
- Block destructive actions until the applicable exact-action approval exists. Never substitute another execution route.

## Failure Handling and Diagnostics

Apply the governance failure classes to every durable failure:

- `input_validation`, `catalog_or_metadata_mismatch`: report invalid fields or unsupported scope and stop before execution.
- `auth_expired_or_invalid`, `authorization_or_privilege`: follow the delegate's authentication policy; never treat 401/403 as resource absence.
- `transport_or_environment`, `fusion_api_error`: preserve sanitized environment, HTTP status, endpoint, response summary, and ECID when available.
- `process_timeout`, `process_failed`: apply the selected CSV delegate's polling and failure contract when asynchronous jobs exist.
- `artifact_persistence`, `approval_blocker`: stop completion or execution until persistence or the applicable approval gate is resolved.

The selected core or shared delegate owns transport, authentication, retry limits, and polling intervals.
Permit one cache-managed token refresh after 401/403 only when its contract allows it; never replace explicit tokens silently.
Allow read-only transport retries only with documented bounded attempts and backoff; otherwise stop.
Never automatically retry lookup mutations, imports, loaders, or ESS submissions, including uncertain outcomes.
Any live retry requires explicit approval or established idempotency under the selected delegate's contract.
Do not retry invalid inputs, unsupported metadata, missing privileges, conflicts, or missing approval.

On polling timeout, stop at the delegate's declared limit and record elapsed wait, last status, and next-check guidance.
Include environment, operation, TaskCode or job identity, and ProcessId/requestId when available.
Obtain approval before retrying or resubmitting the operation through its declared route.
For failed jobs, retrieve available ProcessLog or status evidence through that delegate.
If verification fails or differs, preserve the discrepancy and stop without corrective mutation.

Persist sanitized diagnostics under `project/{project_id}` alongside required run and token records.
Include `status`, `stage`, `failure_class`, `message`, `recommended_action`, `environment`, `skill_id`, `artifact_refs`, and available external identifiers.
Preserve safe partial results with an `errors` array containing stage, entity ID, message, failure class, and recommended action.
Record failure or partial status and retain the delegate's nonzero exit status; never report partial output as success.
If project persistence fails, retain sanitized diagnostics in a safe temporary location when possible and report both destinations.
Do not claim durable completion until required records exist.
Report checks performed and skipped during handoff.

## Redaction Rules

Never print or persist credentials, tokens, token caches, private keys, secrets, wallet files, headers, or full base64 payloads.
Redact sensitive customer details and lookup values from previews, diagnostics, process logs, verification evidence, and project artifacts.
Retain only safe identifiers, response summaries, approved non-sensitive deltas, and artifact references needed for review.
Apply these rules before any project or temporary write and before displaying delegated results.

## Setup Task Metadata

- Task name: `Manage Communicate Lookups`
- Task code: `ORA_IRC_COMMUNICATE_LOOKUPS`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task. Use these routes only when the user explicitly requests task-level CSV export or an FSM CSV import package; they are not the default route for Common Lookup review or CRUD:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.
4. Import only an explicitly requested, validated, and approved FSM CSV package with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `HCM Communicate`
- Functional area / Setup Object: `Employee Communications`
- Setup task name: `Manage Communicate Lookups`
- Setup task code: `ORA_IRC_COMMUNICATE_LOOKUPS`




## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`
- `requested_business_change`
- `target_environment`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `communicate_common_lookup_review`
- `immutable_lookup_change_preview`
- `post_change_verification`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `hcm.hcm-communicate.employee-communications` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
