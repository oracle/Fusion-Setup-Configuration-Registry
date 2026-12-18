---
skill_id: "cx.customer-data-management.trading-community-foundation.manage-address-formats"
name: "Manage Address Formats Setup Task Guidance"
description: "Exports the complete Manage Address Formats FSM task through the existing task-level exporter and delegates original whole-task ZIP imports to core.data-loader for validation, approval, upload, initiation and requested status retrieval."
layer: "pillar"
pillar: "CX"
offering: "Customer Data Management"
functional_area: "Trading Community Foundation"
functional_area_code: "ORA_HZ_CDM_FOUNDATION"
task_code: "HZ_MANAGE_ADDRESS_FORMATS"
task_name: "Manage Address Formats"
parent_skill_id: "cx.customer-data-management.trading-community-foundation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "CX customer data management pillar team"
version: "0.15.0"
inputs:
  - "operation"
  - "project_id"
  - "fusion_environment_context"
  - "setup_data_zip_path"
  - "execution_options"
  - "execution_approval"
outputs:
  - "consolidated_approval_preview"
  - "configuration_export"
  - "export_submission_record"
  - "data_load_execution_result"
  - "diagnostics"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "shared.setup-export.task-level-export"
  - "core.data-loader"
uses_core:
  - "core.auth.fusion-oauth-authentication"
  - "core.project-mgmt.project-workspace-initializer"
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
oracle_supplied_guidance_files:
  - purpose: "Validate the fixed whole-task operation and single-approval contract before export or import."
    location: "ora-resource/ora_input_validation.md"
  - purpose: "Find the live task by its fixed name and validate the exact fixed TaskCode without depending on optional hierarchy fields."
    location: "ora-resource/ora_reference_lookups.md"
  - purpose: "Classify failures, preserve ProcessId diagnostics, and prevent unsafe resubmission."
    location: "ora-resource/ora_error_handling.md"
oracle_supplied_guidance_status: "Task-local validation, live lookup, and error-handling rules are compiled and ready."
state_updates:
  - "exports"
  - "reports"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_export"
    default_location: "project/{project_id}/exports/customer-data-management/trading-community-foundation/manage-address-formats/"
    versioning_policy: "append-only"
  - artifact_type: "report"
    default_location: "project/{project_id}/artifacts/pillars/cx/customer-data-management/trading-community-foundation/manage-address-formats/current/"
    versioning_policy: "append-only"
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
  - "After explicit approval, creates and polls one whole-task FSM export process and writes its ZIP or process log to the project workspace."
  - "After Core Data Loader approval, imports the whole-task FSM ZIP through core.data-loader and retains its execution evidence."
  - "Writes redacted preview, execution, diagnostic, run, artifact-registry, state, and token-usage records under the selected project workspace."
required_privileges:
  - "Fusion privileges to discover the setup task and run setup task CSV exports."
  - "Fusion privileges required by Core Data Loader for FSM upload, initiation and requested status retrieval."
---

# Manage Address Formats Setup Task Guidance

## Purpose and Boundary

Export or import the complete FSM setup package for `Manage Address Formats`.
Fix the task identity to `HZ_MANAGE_ADDRESS_FORMATS` under `Trading Community
Foundation`.

Do not use this skill for planning, standalone validation, template generation,
filtered exports, or individual address-style inspection or maintenance.
Validation is permitted only as mandatory preparation for an export or import.

## Supported Operations

Export the complete unfiltered task through `shared.setup-export.task-level-export`.
Import one original whole-task FSM ZIP through `core.data-loader`.
For individual setup questions, provide the task UI guidance. Reject filtered,
record-level, loose CSV and template imports.

## Preparation and Approval

Resolve the implementation project, configured environment, privileges and fixed
task context for `HZ_MANAGE_ADDRESS_FORMATS` before execution. Validate canonical source and output
paths inside the selected project, including symlinks and overwrite conflicts.
Use `ora-resource/ora_reference_lookups.md` for the exact task lookup.
Authentication follows the declared Core workflow and its managed external token
cache. Keep credentials and token contents out of all project artifacts.

Exports require one approval binding source, task, whole-task scope, destination
and execution options immediately before the exporter runs. An export preview
binds the request fields because the output ZIP does not exist yet.
Imports use Core Data Loader's source review, Task Hook preflight and single
approval workflow. Task rules finish before Core renders the immutable preview.
Core owns approval recording, upload, initiation and recovery.

## Whole-Task FSM Export


1. Resolve or create the project, refresh missing local task-context artifacts,
   and select the configured source Fusion environment. Complete authentication,
   environment identity, privilege, destination-path, and overwrite checks as
   read-only preparation without a login approval or `ready` handshake.
2. Use the shared task-name lookup without hierarchy filters:

   ```bash
   python3 shared/setup-export/task-level-export/scripts/find_setup_task_code.py \
     --task-name "Manage Address Formats" \
     --token-cache auto \
     --output project/{project_id}/artifacts/pillars/cx/customer-data-management/trading-community-foundation/manage-address-formats/current/setup-task-search.json \
     --json \
     --print
   ```

   Require exactly one returned row with the exact `TaskName`,
   `TaskCode=HZ_MANAGE_ADDRESS_FORMATS`, `AvailableFlag=Y`, and
   `CSVExportImportSupportedFlag=Y`. Live setup-task responses may omit offering
   and functional-area fields; validate hierarchy from the effective catalog
   and persisted task context. Fail closed on contradictory nonblank hierarchy
   data or zero/multiple exact rows. Never select the first search result merely
   because it appears first.
3. Fix `template_only=false` and `export_criteria=[]`. Refuse every record,
   country, address-style, business-object, attribute, and template filter.
4. Persist the immutable `export-approval-preview.json`, show the single
   execution summary, and ask once for `approve` as defined above. Do not route
   export preview creation through `core.data-loader`, its Task Hook, or any
   archive-verification command. An export has no ZIP or archive SHA-256 before
   Fusion completes it.
5. After approval verification, invoke the shared exporter exactly once:

   ```bash
   python3 -u shared/setup-export/task-level-export/scripts/export_setup_task_csv.py \
     --data \
     --task-code HZ_MANAGE_ADDRESS_FORMATS \
     --offering-name "Customer Data Management" \
     --functional-area-name "Trading Community Foundation" \
     --project-id "{project_id}" \
     --output-dir project/{project_id}/exports/customer-data-management/trading-community-foundation/manage-address-formats/ \
     --token-cache auto \
     --wait-seconds 300 \
     --poll-interval 10
   ```

   Use a persistent execution session with unbuffered output. Empty initial
   output is not failure and must not trigger another export.
6. Persist the returned `ProcessId` immediately, then poll and retrieve results
   only for that process. On `COMPLETED` or `COMPLETED_WARNINGS`, verify the ZIP,
   compute its SHA-256, register it, and update project state. On
   `COMPLETED_ERRORS`, retrieve and persist `ProcessLog` when available.
7. On timeout, preserve the same `ProcessId`, last status, and elapsed time.
   Resume only that process after a later status request; never submit a
   replacement export automatically.

If execution ends after the POST but before the `ProcessId` is observable,
reconcile with a read-only export-process lookup using the environment, task
code, and run-start window. Resume exactly one matching process. Fail closed on
zero, multiple, or unidentifiable candidates; a new POST requires a new preview
and approval.

## Whole-Task FSM Import Through Core Data Loader

1. Require one explicit original task ZIP and the exact target environment.
   Preserve the archive bytes and basename. Reject loose CSVs, multiple archives,
   edited/repacked packages and partial task scope.
2. Run the local package check before Core preflight. The task-specific validator
   uses Core's bounded ZIP/CSV processing and checks completed export metadata,
   task identity and populated data. This operation is local and read-only.

   ```bash
   python3 pillars/cx/customer-data-management/trading-community-foundation/manage-address-formats/scripts/validate_task_package.py "{setup_data_zip_path}"
   ```

3. Invoke `core.data-loader` with `dataloader_import_mode=FSM`, the fixed task
   context, project, target and exact validated ZIP. Follow its manifest for the
   current task-context, Run Book, privilege and metadata prerequisites. Complete
   the Core preflight below to persist the final immutable artifact. Then follow
   Core's Task Hook `data-load` route, evaluate all read-only rules and use
   `build-data-load-preview` for that exact artifact before requesting approval.
   Retain the preview and rule evidence internally. Run from the repository root.

   ```bash
   python3 core/data-loader/scripts/upload_and_initiate.py "{setup_data_zip_path}" \
     --preflight-envelope-output "{internal_preflight_envelope_path}"
   ```

4. Core presents its immutable archive preview and obtains approval. After the
   user's approval, follow Core's Task Hook `approve-data-load-preview` and
   `verify-approved-data-load-archive` steps. Write the returned envelope object
   unchanged to `{internal_task_validation_envelope_path}`. Do not construct or
   modify it manually. If it is missing or invalid, stop and return through Core's
   Task Hook workflow. Resume with both retained envelopes for the same artifact:

   ```bash
   python3 core/data-loader/scripts/upload_and_initiate.py \
     --approved-preflight-envelope "{internal_preflight_envelope_path}" \
     --task-validation-envelope "{internal_task_validation_envelope_path}" \
     --approve-upload
   ```

5. Core owns FSM classification, UCM upload, initiation, approved-artifact reuse
   and any supported retry. Apply only the options that Core exposes. Custom
   source-target revision overrides and task-local revision-mismatch retries are
   unsupported by this route. If the target rejects the Core FSM contract, stop
   with the diagnostic and retain accepted-upload/request evidence for recovery.
6. Persist the exact Core result, archive hash and external identifiers in the
   project. An accepted initiation is followed by Core's user-facing result.
   Retrieve status and FSM ProcessLog through Core when the user requests status,
   progress, results or errors. Reconcile uncertain outcomes before a new load.

## Error and Retry Contract

Follow `ora-resource/ora_error_handling.md` and the delegated service's error
handling. Retain partial successes and external identifiers. Report failure class,
target, task, last status, elapsed wait, diagnostic path and the supported recovery
action. A changed or missing approved artifact requires Core revalidation and
fresh approval. Keep logs redacted and register evidence through project services.

## Result and Evidence Contract

Store exports under `project/{project_id}/exports/customer-data-management/trading-community-foundation/manage-address-formats/`.
Store task checks, Core preflight references, load results and verification under
`project/{project_id}/artifacts/pillars/cx/customer-data-management/trading-community-foundation/manage-address-formats/`.
Register artifacts, update project reports and record durable runs and token usage.
Core owns transient approval-state retention and cleanup after evidence handoff.
Report initiated, pending, failed and verified outcomes accurately. A successful
HTTP response alone does not establish business correctness. On a verification
request, re-export and compare the approved whole-task setup.

## Golden Scenarios

- A matching completed original task export passes local validation and enters
  Core preflight before any upload approval.
- Wrong-task, incomplete, malformed, excessive or empty packages stop locally.
- Missing context, unsafe paths, privileges or Task Hook failures block approval.
- A later approval resumes the exact Core preflight and immutable archive.
- Core reports partial upload/initiation failures with evidence for reconciliation.
- An export timeout resumes the same captured process through the exporter.

## Sources

- `knowledge/setup-task-catalog/effective/setupTasksAll.json`
- `shared/setup-export/task-level-export/SKILL.md`
- `core/data-loader/SKILL.md`
- `https://docs.oracle.com/en/cloud/saas/applications-common/26c/farca/api-setup-task-csv-exports.html`
- `https://docs.oracle.com/en/cloud/saas/applications-common/26c/farca/api-setup-task-csv-imports.html`
