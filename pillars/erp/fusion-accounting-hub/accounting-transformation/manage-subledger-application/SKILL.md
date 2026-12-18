---
skill_id: "erp.fusion-accounting-hub.accounting-transformation.manage-subledger-application"
name: "Manage Subledger Application Setup Task Guidance"
description: "Resolve, validate, create, update, and verify Accounting Hub applications and their process categories, event classes, and event types through the registered REST Data Loader business object."
layer: "pillar"
pillar: "ERP"
offering: "Fusion Accounting Hub"
functional_area: "Accounting Transformation"
functional_area_code: "ORA_FIN_ACCOUNT_TRANSFORM"
task_code: "XLA_MANAGE_SUBLEDGER_APPLICATION"
task_name: "Manage Subledger Application"
parent_skill_id: "erp.fusion-accounting-hub.accounting-transformation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "REST"
businessObject: "accountingHubApplications"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "import"
execution_mode: "hybrid"
owner_team: "ERP fusion accounting hub pillar team"
version: "0.1.4"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "requested_operation"
  - "application_and_event_model_definitions"
  - "target_fusion_environment"
  - "data_loader_request_id_or_ucm_content_id"
  - "execution_approval"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "application_and_event_model_search_results"
  - "validated_event_model_definition"
  - "data_loader_artifact_or_preview"
  - "operation_result"
  - "verification_result"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.data-loader"
  - "core.auth.fusion-oauth-authentication"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/manage-subledger-application/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/manage-subledger-application/current/"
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
  - "Reads supported Fusion application, process-category, event-class, event-type, journal-category, and Data Loader metadata through shared core clients."
  - "May create or update Accounting Hub applications and their process categories, event classes, and event types through the approved core.data-loader workflow."
  - "Prepares setup data and explicitly requested samples; approved mutations are submitted only through the live core.data-loader workflow."
required_privileges:
  - "Read access to the selected subledger application, event-model, journal-category, and required reference resources."
  - "Access to the registered accountingHubApplications Data Loader business object and its requested operation and hierarchy components."
  - "Application and event-model maintenance privileges for the requested create or update operation."
---

# Manage Subledger Application Setup Task Guidance

## Purpose

Manage Accounting Hub applications, process categories, event classes, and event
types under Accounting Transformation. Follow the same execution boundary as
Manage Sources and Manage Accounting Attributes: read-only resolution, current
loader metadata, archive-record validation, artifact-bound approval, submission,
and later verification. This task's resources own its event-model business rules.

## Preflight checks

Before external reads, confirm the active workflow selected this task, the target
environment and authenticated identity match that workflow, and the caller has
the required read privileges. Resolve only the identities and current state
needed by the selected intent; browsing does not require mutation-only inputs,
loader samples, or mutation approval.

Before preparing a mutation preview, validate the task/catalog identity,
operation-specific privileges, current accountingHubApplications registration,
writable fields, keys and hierarchy mappings, and all applicable task-local
input, reference, dependency, defaulting, design, and error-handling rules.
Preserve existing-object omissions and require the complete hierarchy/capacity
and advanced-feature prerequisite evidence when the design gate applies.
Missing, ambiguous, incomplete, or conflicting required evidence blocks the
affected route.

For every PATCH, resolve the existing object and its parent identities before
preparing changes. Read the current component attributes' `UserKeyAttrNames`
and supported surrogate-key alternatives for each required local and parent
identity. Supply a complete supported identity using freshly verified values;
business lookup codes alone may not satisfy the loader's registered resolver.
An unchanged field can still be required as an identity key, regardless of its
create-only mandatory status. Do not hardcode key combinations, omit required
keys to minimize columns, or substitute guessed surrogate IDs.

Evaluate the requested business changes separately from identity requirements.
Include the verified identity/linkage fields and only the explicitly requested
supported changes; preserve all other existing values without applying creation
defaults. If a requested change affects an identity key, first establish the
supported contract for identifying the current object and expressing the new
value without ambiguity. Block preview until the captured PATCH rows satisfy
both the complete current identity contract and the requested change scope.

For application and process-category identity, reconcile every supplied alternate
key independently before create, reuse, update, or descendant preparation. A
single free key cannot establish create candidacy when another key collides.
The task also retains an independent application-wide event-type code check,
including for new category/class branches under an existing application.

Delegate source capture, validation, preview, approval, and submission to
`core.data-loader`. Its current preflight and approval contract is authoritative;
task validation does not grant mutation approval. A changed source, target,
mapping, or task context requires a fresh preflight and Task Hook validation and approval.

## Error redaction

Redact diagnostics and task evidence before displaying or persisting them.
Never print or persist credentials, access or refresh tokens, token-cache
contents, private keys, authorization headers or URLs, full encoded payloads,
or customer-sensitive response bodies. Report only the failure class, stage,
sanitized message, operation, safe environment reference, and external request
identifier when available. Keep protected execution state within the owning
core service's approved storage or validated load workflow; do not copy it into task-node
records, reusable skill files, or project diagnostics. Follow
`ora-resource/ora_error_handling.md` for task-specific disclosure and recovery.

## Setup Task Skill Contract

- task_code: `XLA_MANAGE_SUBLEDGER_APPLICATION`
- task_name: `Manage Subledger Application`
- parent_skill_id: `erp.fusion-accounting-hub.accounting-transformation`
- pillar: `ERP`
- offering: `Fusion Accounting Hub`
- functional_area: `Accounting Transformation`
- functional_area_code: `ORA_FIN_ACCOUNT_TRANSFORM`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `REST`
- businessObject: `accountingHubApplications`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Download Fusion Data Loader Sample

Use this workflow when `dataloader_import_mode: "REST"` and a Fusion Data Loader sample is needed for the task’s business object.

1. Confirm that `accountingHubApplications` is the exact registered Data Loader business object.
2. Generate the default editable XLSX sample through `core.data-loader`:

   ```bash
   python3 core/data-loader/scripts/generate_sample_dat.py \
     "accountingHubApplications" \
     --output-dir "<project-artifact-directory>"
   ```

3. Keep the generated workbooks together:
   - editable sample
   - attribute-details workbook
   - key-fields workbook
4. Review the generated headers and key fields before preparing source data. The operation uses read-only Fusion metadata and does not upload or import data.
5. Use the generated editable workbook as the starting point for the later Data Loader preparation and approval workflow.

## Usage

Use this skill for application/event-model search, setup preparation, create,
update, no-op comparison, and later load status or verification. Resolve the
environment through `core.auth.fusion-oauth-authentication` using the configured
properties or the explicitly selected override. Route declared read-only lookups
through `core.fusion-api.rest-api-client` under the Task Rule Registry Execution
guide's Fusion GET Routing contract. Source files, samples, mutation preparation,
submission, and status use `core.data-loader`.

Inputs are operation-specific: read-only queries need only their selected scope;
create/update needs the applicable definitions or source data; later status uses
the exact accepted request receipt. `execution_approval` means approval under
the verified core preflight's contract, not a saved affirmative or an additional
task-level approval. An exact requested-state match is a no-op without a load.

## Task-Local Resource Controls

Use the task-local `ora-resource/` package as the executable source for input
validation, reference resolution, dependency readiness, defaults, design
enforcement, and error handling.

1. Read `core/data-loader/references/task-rule-registry-execution.md` in full.
2. Read `ora-resource/ora_rule_registry.json` and select task code `XLA_MANAGE_SUBLEDGER_APPLICATION`.
3. For a task-routed load, use the validation plan supplied by Data Loader's Task Hook and require ready registry metadata before evaluating task rules. For a read-only request, use the declared read rules under that guide's Fusion GET Routing section. Missing, incomplete, or known stale registry metadata blocks the affected route until maintainers supply a corrected task package.

4. Read the owning resource file for every reachable planned node, in this order:
   1. `ora-resource/ora_input_validation.md`
   2. `ora-resource/ora_reference_lookups.md`
   3. `ora-resource/ora_dependency_readiness.md`
   4. `ora-resource/ora_defaulting_rules.md`
   5. `ora-resource/ora_design_enforcement.md`
   6. `ora-resource/ora_error_handling.md`

The resource package does not authorize a direct Fusion write. Follow its
execution-contract gate and use `core.data-loader` only through the approved
Data Loader workflow.

## Setup Task Metadata

- Task name: `Manage Subledger Application`
- Task code: `XLA_MANAGE_SUBLEDGER_APPLICATION`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `REST`
- Business Object: `accountingHubApplications`

## Export, REST Data Loader Import, and Validation Workflow

CSV export/import support is catalog capability metadata, not the selected route.
Use core.data-loader with accountingHubApplications for mutations. Shared export
and validation skills apply to an explicitly requested export workflow; they are
not prerequisites for a REST create or update. For that export workflow:

1. Export setup task data with `shared.setup-export.task-level-export`.
2. Validate setup task data with `shared.validation.setup-data-validator`.
3. Validate reference data with `shared.validation.reference-data-validator`.

For REST mutation preparation and import, use `core.data-loader` with the
task-local resource controls and Data Loader session handoff declared above.

Use this task metadata when invoking those skills:

- Offering: `Fusion Accounting Hub`
- Functional area / Setup Object: `Accounting Transformation`
- Setup task name: `Manage Subledger Application`
- Setup task code: `XLA_MANAGE_SUBLEDGER_APPLICATION`




## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`
- `requested_operation`
- `application_and_event_model_definitions`
- `target_fusion_environment`
- `data_loader_request_id_or_ucm_content_id`
- `execution_approval`

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `application_and_event_model_search_results`
- `validated_event_model_definition`
- `data_loader_artifact_or_preview`
- `operation_result`
- `verification_result`
- `skill_run_record`
- `token_usage_record`

## Execution and recovery

Follow `ora-resource/ora_design_enforcement.md` for the archive-record handoff
and `ora-resource/ora_error_handling.md` for failure classification and recovery.
Return core's complete accepted-initiation report and matching Request ID
immediately; acceptance is not completion. On a later explicit status or
verification request, use core.data-loader for that same receipt. Only matching
terminal success permits fresh, complete semantic readback of the reviewed
application hierarchy. Report loader status and semantic verification separately.

Core owns the pending-session timeout and later status/polling limits. On timeout,
report the safe environment reference, operation, TaskCode, request ID, last
status, elapsed wait, and supported next-check path. Retrieve failed-job status
and process logs through core when available. Preserve partial successes and
redacted diagnostics under the active project's permitted evidence/run paths;
keep required source/archive/preflight/preview/approval artifacts only in
core-authorized project locations, unchanged and redacted from public reports.
Follow core retention and cleanup, preserving evidence after uncertain outcomes. Never blindly retry a live mutation or compensate for an
uncertain result. Authentication refresh and bounded read retries follow the
selected core service's policy. Missing registration or unsupported operations
stop the affected route under the existing task rules.

## Implementation Notes

Use the parent functional-area skill `erp.fusion-accounting-hub.accounting-transformation` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.
