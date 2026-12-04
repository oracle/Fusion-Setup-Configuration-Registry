---
skill_id: "cx.field-service.scheduling-and-dispatch.time-slots"
name: "Time Slots Setup Task Guidance"
description: "Provides task-specific setup guidance for Time Slots under the Scheduling and Dispatch functional area."
layer: "pillar"
pillar: "CX"
offering: "Field Service"
functional_area: "Scheduling and Dispatch"
functional_area_code: "ORA_FFS_FA_SCHEDULING_AND_DISPATCH"
task_code: "ORA_FFS_TS_TIME_SLOTS"
task_name: "Time Slots"
parent_skill_id: "cx.field-service.scheduling-and-dispatch"
available_flag: "Y"
export_import_supported_flag: "UNKNOWN"
csv_export_import_supported_flag: "UNKNOWN"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "CX field service pillar team"
version: "0.2.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
  - "execution_direction"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
uses_core:
  - "core.runbook"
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
    default_location: "project/{project_id}/artifacts/pillars/cx/field-service/scheduling-and-dispatch/time-slots/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/cx/field-service/scheduling-and-dispatch/time-slots/current/"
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
  - "When execution_direction=ora_rest_execution is explicitly selected, performs Time Slots PUT operations only after read-only preflight, a describe-backed immutable preview, and explicit approval."
required_privileges:
  - "Environment-approved Field Service Time Slots collection and item read access for preview and verification"
  - "Environment-approved Field Service Time Slots create/update permission for the exact approved PUT operation"
---

# Time Slots Setup Task Guidance

## Purpose

The standalone payload builder requires a fresh `--output` under OS temporary
storage. It uses the Field Service private publication helper, rejects existing
files and links, and creates mode-0600 JSON without overwriting. Payload files
must not be written into the repository or project workspace.

Provides task-specific setup planning, routing, export, import, and validation guidance for `Time Slots` under `Scheduling and Dispatch`.

## Setup Task Skill Contract

- task_code: `ORA_FFS_TS_TIME_SLOTS`
- task_name: `Time Slots`
- parent_skill_id: `cx.field-service.scheduling-and-dispatch`
- pillar: `CX`
- offering: `Field Service`
- functional_area: `Scheduling and Dispatch`
- functional_area_code: `ORA_FFS_FA_SCHEDULING_AND_DISPATCH`
- available_flag: `Y`
- export_import_supported_flag: `UNKNOWN`
- csv_export_import_supported_flag: `UNKNOWN`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage

Use this skill when planning, sequencing, exporting, importing, or validating setup data for `Time Slots` under `Scheduling and Dispatch`.

## Execution Direction

`execution_direction` is optional and defaults to `ora_rest_execution`, the only supported route. Use the pillar-owned workflow for read-only preflight, describe-backed mapping, immutable preview, exact-checksum approval and GET verification. Unsupported directions block before transport. The contract in `ora-resource/ora_rest_execution.md` owns endpoint, payload and no-retry behavior; it does not authorize a live call by itself.

The direct workflow uses the implementation API: search with
`GET /api/field-service/configuration/v1/timeSlots/`, read with
`GET /api/field-service/configuration/v1/timeSlots/{itemId}`, and create or
update with `PUT /api/field-service/configuration/v1/timeSlots/{itemId}`. The
public `GET /rest/ofscMetadata/v1/timeSlots` endpoint is discovery-only.
A `404` item read is a create candidate and a `200` item read is an update
candidate; both use the same implementation item PUT. Reject POST, PATCH,
DELETE, metadata-item write paths, and endpoint substitution. Every PUT uses
`FS-IDENTIFY-BY: label` always. Send `If-None-Match: {label}` only for a 404
create candidate; omit it for a 200 update candidate, otherwise the API
returns a create-only `409 Conflict`.

The writable body maps Label, Name, Status, Start Time, and End Time to
`label`, `name`, `active`, `timeStart`, and `timeEnd`. `isAllDay` appears only
in the documented response and is not written; all-day rows are therefore
rejected as unsupported by this direct contract. Activity Types and Capacity
Categories are not execution payload fields. The association APIs are never called.
Warehouse Visits has no mapped writable field and is rejected.

For an executable direct operation:

1. Validate the workbook and construct candidate payloads locally before any
   Fusion request. Confirm environment identity and Time Slots read access,
   then list/read the current state. For execution, require environment-owner
   evidence that the selected principal has Time Slots create/update permission;
   successful GET access alone does not establish write permission. Stop if
   authorization is missing or uncertain. No role or privilege-code name is
   assumed by this contract.
2. Resolve a 404 only as a create candidate; treat a 200 as an update, enable,
   or disable candidate. Stop on any other read result.
3. Produce an immutable preview containing environment identity, method, path,
   current-state summary, mapped body, field-level diff, and SHA-256 digest.
4. Obtain explicit approval bound to that exact digest immediately before PUT.
   Do not retry, roll back, or substitute a write method. If an independent
   slot write fails, retain its diagnostic and continue the remaining approved
   independent slots; return `partial_failed`, never `completed`.
5. Read the same item with GET after a successful PUT and compare saved fields
   with the approved request. Persist only redacted diagnostics and artifact
   references.

## Error Handling

Apply the task-local failure contract in
`ora-resource/ora_error_handling.md` before preview and execution. Preflight,
workbook validation, design-enforcement, dependency, lookup, and payload
mapping failures block the preview and no write is attempted. Do not retry a
PUT automatically, substitute an endpoint or execution route, or make a write
without approval bound to the immutable preview. Persist only sanitized,
redacted diagnostics. When an approved independent slot PUT fails, retain its
failure diagnostic, continue only the remaining approved independent slots,
and return `partial_failed`; verify each successful PUT with a same-item GET.

## Setup Task Metadata

- Task name: `Time Slots`
- Task code: `ORA_FFS_TS_TIME_SLOTS`
- Available: `Y`
- Export/import supported: `UNKNOWN`
- CSV export/import supported: `UNKNOWN`
- CSV export/import routing: `not supported`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `UNKNOWN`, so this task is not marked as CSV export/import supported in the effective setup-task catalog.

CSV package export/import is outside this skill. Do not select a loader or import/export fallback. Use `shared.validation.setup-data-validator` only when a setup data artifact is available for review. Use `shared.validation.reference-data-validator` when the task depends on cross-pillar reference data.


## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `setup_data_artifacts`
- `execution_direction` — optional; defaults to `ora_rest_execution`.
  Set to `ora_rest_execution` only with an explicit task-owned REST selection.

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `cx.field-service.scheduling-and-dispatch` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## Caller-Only Exact Preview

Use the task runner with `--mode preview --include-exact-preview` to return
`exactPreview` (including the exact requests and checksum) to the active caller
for approval. The option is rejected in execute mode before workflow calls.
Default output and durable evidence remain redacted. Keep captured caller output
in private OS-temporary storage; never copy request bodies or current-state
baselines into project evidence. Review the exact target, methods, paths, headers
and bodies before granting checksum-bound execution approval.

## Stable identifiers and minute-level windows

Preserve unique supplied labels of 1–40 characters and names up to 40 characters.
The `HH-HH` label format is an optional convention; it is not a payload rule.
Half-hour and other minute-level windows use their exact supplied times.
Control characters, surrounding label whitespace and dot-segment identifiers
are rejected before preview. Existing all-day, overnight, unsupported-field,
technical input and approval boundaries remain in force; missing design evidence is reported as a review warning. See
[design enforcement](ora-resource/ora_design_enforcement.md) for the validation
policy and the source boundary below.

Narrative purpose, booking-model and change-impact gaps produce `review_required` warnings. They do not block metadata preview. All-day intent remains explicit and blocked until a verified writable representation is available; do not infer full-day time bounds from the read-only `isAllDay` response field.

## API Run Book Tracking

Follow [the Field Service API tracking contract](../references/api-runbook-tracking.md) for local plan preparation and project-bound Run Book status. This skill uses no Data Loader execution or configuration. Keep Core-generated Run Book task types unchanged; tracking metadata does not select the setup executor. Manual-tracking conversion is optional and must not block the existing project workflow. Execute through this pillar runner with ora_rest_execution after the normal project and approval gates; never replay setup writes to synchronize status.

Follow the payload preservation and completeness rules in [the REST execution contract](ora-resource/ora_rest_execution.md#configuration-payload-preservation-and-completeness) before creating an approval preview.
