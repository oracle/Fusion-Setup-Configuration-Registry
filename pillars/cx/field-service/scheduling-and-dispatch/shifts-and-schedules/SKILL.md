---
skill_id: "cx.field-service.scheduling-and-dispatch.shifts-and-schedules"
name: "Shifts and Schedules Setup Task Guidance"
description: "Provides task-specific setup guidance for Shifts and Schedules under the Scheduling and Dispatch functional area."
layer: "pillar"
pillar: "CX"
offering: "Field Service"
functional_area: "Scheduling and Dispatch"
functional_area_code: "ORA_FFS_FA_SCHEDULING_AND_DISPATCH"
task_code: "ORA_FFS_TS_SHIFTS_AND_SCHEDULES"
task_name: "Shifts and Schedules"
parent_skill_id: "cx.field-service.scheduling-and-dispatch"
available_flag: "Y"
export_import_supported_flag: "UNKNOWN"
csv_export_import_supported_flag: "UNKNOWN"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "hybrid"
owner_team: "CX field service pillar team"
version: "0.2.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "filled_workbook_template"
  - "execution_direction"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
  - "execution_route"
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
    default_location: "project/{project_id}/artifacts/pillars/cx/field-service/scheduling-and-dispatch/shifts-and-schedules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/cx/field-service/scheduling-and-dispatch/shifts-and-schedules/current/"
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
  - "Writes individual Shift Item records only after an immutable preview and explicit approval"
required_privileges:
  - "Field Service configuration read access for baseline and verification GETs"
  - "Field Service configuration write access for explicitly approved Shift Item operations"
---

# Shifts and Schedules Setup Task Guidance

## Purpose

Provides task-specific setup planning, routing, export, import, and validation guidance for `Shifts and Schedules` under `Scheduling and Dispatch`.

## Setup Task Skill Contract

- task_code: `ORA_FFS_TS_SHIFTS_AND_SCHEDULES`
- task_name: `Shifts and Schedules`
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

Use this skill when planning, validating, previewing, or importing `Shifts and Schedules` setup data from a workbook template completed by the end user.

## Filled Workbook Template Intake

The end user supplies one filled XLSX configuration workbook. The `Work Schedules` worksheet is authoritative for this task; the workbook filename is not.

The worksheet contains the `Work Schedules` table and the `Shifts` table. Preserve each workbook value exactly until validation. Do not infer a REST payload from a display name, a workbook row number, or an empty cell.

| Workbook section | Required end-user fields | REST use | Refusal condition |
|---|---|---|---|
| Work Schedules | Name, Label, Active | Creates or resolves the parent work schedule by label before any item request | The label, name, or active state is missing |
| Shifts | Name, Label, Active, Type, Start time, End time; Points and Decoration when applicable | Creates or resolves the parent shift by label before any schedule-item request | The shift label or required shift metadata fields are missing |
| Work-schedule item payload | `work_schedule_label`, `itemId`, `type`, `shiftLabel` or `nonWorkingReasonLabel`, `startDate`, `endDate` when applicable, and repeat fields | Maps the completed workbook row to the documented OFSC item body only after its schedule and shift are planned | Required workbook fields are absent |

The current `Work Schedules` worksheet does not by itself provide every Shift Item payload field. The end user must provide the missing payload fields in the filled template or as a clearly associated workbook table. Do not fabricate `record_type`, dates, recurrence, `shift_id`, `non_working_reason_id`, or internal IDs.

## Preflight Checks

Before any current-state lookup, preview, or write, the runner validates the filled workbook, required REST fields, task design rules, execution direction, and target configuration. It uses each parent-label GET as the current-state baseline; a missing parent is created from the corresponding `Work Schedules` or `Shifts` workbook row through a conditional PUT. It then verifies the requested operation is preview or has an immutable-preview checksum with explicit approval for the target environment. A failed preflight stops the route before any REST call; it does not fall back to Data Loader, PATCH, or inferred payload values.

## REST Parent and Item Contract

Source: Configuration API contract (public source verification pending), Work Schedules and Shifts v1 sections. The REST client uses the documented Configuration API paths below.

Select populated metadata scopes independently; schedule items execute only after their required parent schedule and shift metadata have been resolved. For combined execution, use this dependency order:

| Operation | Method and path | Identity | Result |
|---|---|---|---|
| Create or resolve work schedule | PUT `/api/field-service/configuration/v1/workSchedules/{label}` | Work schedule label | Parent schedule read-back |
| Create or resolve shift | PUT `/api/field-service/configuration/v1/shifts/{label}` | Shift label | Parent shift read-back |
| Read items | GET `/api/field-service/configuration/v1/workSchedules/{label}/items` | Work schedule label | Work-schedule item collection |
| Create item | POST `/api/field-service/configuration/v1/workSchedules/{label}/items` | Work schedule label plus validated payload | Created item |
| Update item | PUT `/api/field-service/configuration/v1/workSchedules/{label}/items/{itemId}` | Work schedule label and positive workbook `itemId` | Updated item |
| Delete item | DELETE `/api/field-service/configuration/v1/workSchedules/{label}/items/{itemId}` | Work schedule label and positive workbook `itemId` | No content |

For a `shift` POST, map the completed workbook row to the OFSC item body using this shape. `shiftLabel`, `repeatType`, and `repeatDays` are workbook fields; they are not emitted unchanged:

```json
{
  "type": "shift",
  "label": "SH_EAST_DAY",
  "shiftType": "regular",
  "startDate": "2024-06-17",
  "endDate": "2024-12-31",
  "recurrence": {
    "type": "weekly",
    "every": 1,
    "startDate": "2024-06-17",
    "endDate": "2024-12-31",
    "weekdays": ["monday", "tuesday", "wednesday", "thursday", "friday"]
  }
}
```

The work schedule and shift PUTs are documented upserts. A new parent uses `If-None-Match: {label}`; an existing parent is read before preview and then explicitly represented in the immutable plan. An on-call shift requires `decoration` with one of `yellow`, `orange`, `red`, `blue`, `green`, or `purple`; decoration is not allowed for a regular shift. A workbook `shiftLabel` maps to OFSC item `label`, with its configured `shiftType`; a workbook `nonWorkingReasonLabel` maps to OFSC item `label`. If `endDate` is supplied, it must not precede `startDate`; weekly workbook repeats require `repeatDays`, which map to full weekday names in `recurrence.weekdays`.

This contract creates or resolves documented parent resources before it handles individual work-schedule items. It does not authorize an undocumented bulk import endpoint or a live mutation. Before a live POST, PUT, or DELETE, create an immutable preview from the exact filled workbook rows and obtain explicit approval for the target environment, operation, path, payload, and identity.

## Execution Direction

`execution_direction` is optional and defaults to `ora_rest_execution`, the only supported route. Validate workbook, design, source fields and selected environment before REST preflight. Use the task-owned adapter and shared Core REST client to resolve parents, prepare the exact ordered preview, obtain explicit approval, execute each mutation once and GET-verify it. Reject other directions before transport. DELETE still requires explicit deletion intent and exact approval; no method substitution is allowed.

## Executable REST Route

The `ora_rest_execution` contract is implemented rather than merely described:

```text
pillars/cx/field-service/scheduling-and-dispatch/scripts/task_orchestration.py
pillars/cx/field-service/scheduling-and-dispatch/shifts-and-schedules/scripts/task_adapter.py
pillars/cx/field-service/scheduling-and-dispatch/shifts-and-schedules/scripts/run_shifts_and_schedules.py
```

The runner accepts the filled workbook, produces an immutable JSON preview, and stops at approval by default. It delegates all HTTP calls to `core/fusion-api/rest-api-client`; task-specific workbook mapping, API paths, payload validation, deletion acknowledgement, and GET verification remain in the Shifts adapter.

```bash
python3 pillars/cx/field-service/scheduling-and-dispatch/shifts-and-schedules/scripts/run_shifts_and_schedules.py \
  --workbook <filled-workbook.xlsx> \
  --execution-direction ora_rest_execution \
  --mode preview \
  --output <preview.json>
```

## Failure Handling and Safety

- Validate the filled workbook and every required REST field before current-state lookup, preview, or write.
- Classify failures as input validation, approval blocker, auth/authz, transport/environment, Fusion API, verification mismatch, or artifact persistence. Return the stage and redacted evidence.
- A cached-token refresh may occur once inside the shared client for a rejected read. Do not retry POST, PUT, DELETE, import, or an uncertain write outcome.
- The immutable preview checksum binds the target environment, GET baselines, paths, methods, and request bodies. Any change requires a fresh preview and approval.
- Stop after the first write failure or failed GET verification. Do not substitute PATCH, roll back, or fall back to Data Loader.
- DELETE needs both approval of the exact checksum and the explicit runner `--allow-delete` acknowledgement.

## Setup Task Metadata

- Task name: `Shifts and Schedules`
- Task code: `ORA_FFS_TS_SHIFTS_AND_SCHEDULES`
- Available: `Y`
- Export/import supported: `UNKNOWN`
- CSV export/import supported: `UNKNOWN`
- CSV export/import routing: `not supported`

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `UNKNOWN`, so this task is not marked as CSV export/import supported in the effective setup-task catalog.

Do not route CSV export or CSV import work to `shared.setup-export.task-level-export` or `shared.setup-import.task-level-import` unless live Fusion metadata or Oracle guidance confirms support. Use `shared.validation.setup-data-validator` only when a setup data artifact is available for review. Use `shared.validation.reference-data-validator` when the task depends on cross-pillar reference data.


## Inputs

- `implementation_objective`
- `project_context`
- `setup_task_scope`
- `filled_workbook_template`
- `execution_direction` — optional; defaults to `ora_rest_execution`; no alternate route is supported

## Outputs

- `setup_task_plan`
- `setup_data_routing`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`
- `execution_route`

## Implementation Notes

Use the parent functional-area skill `cx.field-service.scheduling-and-dispatch` for functional-area sequencing and scope decisions. Track token usage for any generated project artifact or skill-run record using the manifest policy.

A workbook may contain only Work Schedules, only Shifts, or a combination with schedule-item rows. Missing scope sheets mean excluded scope, not fabricated associations. Standalone shift metadata does not require a Work Schedule Label. Schedule-item assignments still require explicit schedule/shift references, dates and recurrence. Narratives produce review warnings; malformed API input blocks. Shift times use HH:MM in 00:00–23:59 and may cross midnight; an existing shift type cannot change. Labels use 1–32 characters and are URL-encoded without renaming. Public shift field constraints: [Oracle shift PUT](https://docs.oracle.com/en/cloud/saas/field-service/cxfsc/op-rest-ofscmetadata-v1-shifts-label-put.html), checked 2026-11-14 (latest portal: 26D). Existing Configuration API route provenance remains as declared; this repair does not substitute routes.

## API Run Book Tracking

Follow [the Field Service API tracking contract](../references/api-runbook-tracking.md) for local plan preparation and project-bound Run Book status. This skill uses no Data Loader execution or configuration. Keep Core-generated Run Book task types unchanged; tracking metadata does not select the setup executor. Manual-tracking conversion is optional and must not block the existing project workflow. Execute through this pillar runner with ora_rest_execution after the normal project and approval gates; never replay setup writes to synchronize status.

Follow the payload preservation and completeness rules in [the REST execution contract](ora-resource/ora_rest_execution.md#configuration-payload-preservation-and-completeness) before creating an approval preview.
