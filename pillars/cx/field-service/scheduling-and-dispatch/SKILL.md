---
skill_id: "cx.field-service.scheduling-and-dispatch"
name: "Scheduling and Dispatch Implementation Guidance"
description: "Provides CX Field Service implementation guidance for the Scheduling and Dispatch functional area."
layer: "pillar"
pillar: "CX"
offering: "Field Service"
functional_area: "Scheduling and Dispatch"
functional_area_code: "ORA_FFS_FA_SCHEDULING_AND_DISPATCH"
type: "orchestration"
execution_mode: "hybrid"
owner_team: "CX field service pillar team"
version: "0.1.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "scheduling_and_dispatch_scope"
  - "scheduling_and_dispatch_requirements"
  - "task_skill_id"
  - "execution_direction"
outputs:
  - "api_runbook_proposal"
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
  - "core.auth.fusion-oauth-authentication"
  - "core.fusion-api.rest-api-client"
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
  - artifact_type: "other"
    default_location: "project/{project_id}/artifacts/pillars/cx/field-service/scheduling-and-dispatch/runbook/{proposal_id}/"
    versioning_policy: "append-only"
  - artifact_type: "setup_task_sequence"
    default_location: "project/{project_id}/artifacts/pillars/cx/field-service/scheduling-and-dispatch/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/cx/field-service/scheduling-and-dispatch/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "design_decision"
    default_location: "project/{project_id}/decisions/"
    versioning_policy: "append-only"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/cx/field-service/scheduling-and-dispatch/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
required_setup_tasks:
  - "ORA_FFS_TS_RESOURCE_TYPES"
  - "ORA_FFS_TS_WORK_SKILLS"
  - "ORA_FFS_TS_WORK_ZONES"
  - "ORA_FFS_TS_TIME_SLOTS"
  - "ORA_FFS_TS_ACTIVITY_TYPES"
  - "ORA_FFS_TS_SHIFTS_AND_SCHEDULES"
  - "ORA_FFS_TS_LINK_TEMPLATES"
  - "ORA_FFS_TS_ORGANIZATIONS"
  - "ORA_FFS_FIELD_RESOURCES"
  - "ORA_FFS_TS_FILTERS"
  - "ORA_RCL_FIELD_SERVICE_TECHNICIANS"
  - "ORA_RCL_RESOURCE_TO_ITEM_MAPPING"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "Current Oracle Fusion Cloud release"
side_effects:
  - "When optional API tracking proposal apply is selected, writes immutable local proposal/run/token artifacts; does not activate canonical or remote Run Books."
required_privileges: []
---

# Scheduling and Dispatch Implementation Guidance

## Purpose

Provides CX Field Service implementation guidance for the Scheduling and Dispatch functional area.

## When to Use

Use this functional-area skill after Field Service scope is confirmed and the project needs scheduling and dispatch setup planning, baseline export, import sequencing, or validation checkpoints.

## Catalog Metadata

- Pillar: `CX`
- Offering: `Field Service` (`ORA_FIELD_SERVICE`)
- Functional area / Setup Object: `Scheduling and Dispatch` (`ORA_FFS_FA_SCHEDULING_AND_DISPATCH`)

## Setup Tasks

1. [Resource Types](resource-types/SKILL.md) (`ORA_FFS_TS_RESOURCE_TYPES`)
2. [Work Skills](work-skills/SKILL.md) (`ORA_FFS_TS_WORK_SKILLS`)
3. [Work Zones](work-zones/SKILL.md) (`ORA_FFS_TS_WORK_ZONES`)
4. [Time Slots](time-slots/SKILL.md) (`ORA_FFS_TS_TIME_SLOTS`)
5. [Activity Types](activity-types/SKILL.md) (`ORA_FFS_TS_ACTIVITY_TYPES`)
6. [Shifts and Schedules](shifts-and-schedules/SKILL.md) (`ORA_FFS_TS_SHIFTS_AND_SCHEDULES`)
7. Link Templates (`ORA_FFS_TS_LINK_TEMPLATES`) — catalog entry; no packaged task skill.
8. Organizations (`ORA_FFS_TS_ORGANIZATIONS`) — catalog entry; no packaged task skill.
9. Field Resources (`ORA_FFS_FIELD_RESOURCES`) — catalog entry; no packaged task skill.
10. Filters (`ORA_FFS_TS_FILTERS`) — catalog entry; no packaged task skill.
11. Field Service Technicians (`ORA_RCL_FIELD_SERVICE_TECHNICIANS`) — catalog entry; no packaged task skill.
12. Resource to Item Mapping (`ORA_RCL_RESOURCE_TO_ITEM_MAPPING`) — catalog entry; no packaged task skill.

Catalog presence alone is not an execution route. Keep unpackaged tasks as
explicit planning gaps or separately selected manual work; do not invent a
nested skill, automatic configuration path or completion status.

## Shared Task Orchestration

Scheduling and Dispatch's [`scripts/task_orchestration.py`](scripts/task_orchestration.py)
owns the common task workflow: validation, direction handoff, immutable preview,
checksum-bound approval, ordered write, verification, and safe failure handling.
A task-local `scripts/task_adapter.py` owns only its workbook mapping, reference
lookups, payload construction, and business-field verification. Do not add task
rules to the shared runner.

These six runners require independent private service-origin enrollment before
target fingerprinting and every REST call. Follow the
[temporary service-origin guard](references/service-origin-guard.md) prerequisite
and Core ownership limits; a profile URL or preview checksum is not enrollment.

## Inputs

- `implementation_objective`
- `project_context`
- `scheduling_and_dispatch_scope`
- `scheduling_and_dispatch_requirements`

## Outputs

- `functional_area_setup_plan`
- `configuration_guidance`
- `validation_checkpoints`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the generated nested setup-task skills for task-level planning, sequencing, setup-data routing, and validation. Track token usage for any generated project artifact or skill-run record using the manifest policy.

## API Setup Planning Handoff

For the six packaged Scheduling and Dispatch API skills, follow [API Run Book tracking](references/api-runbook-tracking.md). Preserve the Core-generated canonical plan and task types; tracking metadata does not select their setup executor. Run each pillar task through `ora_rest_execution` after the normal project and approval gates. The pillar-owned `prepare_api_runbook_plan.py` is optional and produces an immutable manual-tracking proposal only when conversion is requested. An unavailable conversion handoff leaves that proposal unapplied and does not block the ordinary workflow. Other catalog tasks keep their existing workflow.

## Preflight, failure and redaction

Before delegating execution, verify the selected project and environment,
catalog task identity, supported task-local route, input validation, reference
readiness, privileges and current immutable preview. Read each task's error
guidance and enforce its exact approval and no-retry policies. An accepted
readiness override does not waive those task preflight checks.

Delegate live operations only through the selected task skill and declared
Core service. On missing routes, ambiguous inputs or unsupported behavior,
stop with the failure class, owning task and next action. Preserve partial
successes and diagnostics without replaying completed or uncertain writes.
Redact credentials, tokens, private keys, customer payloads and raw response
bodies; retain sanitized evidence references in the existing project.

## Direct Spectra API Scope

The local scripts and execution controls below apply only to Activity Types,
Resource Types, Work Skills, Work Zones, Time Slots, and Shifts and Schedules.
They do not define execution for other Scheduling and Dispatch catalog tasks,
Users and Security, or another functional area. Those tasks retain their own
selected workflow or an explicit unsupported-route blocker. Authentication and
HTTP transport remain delegated to the declared public Core services.

### Scheduling and Dispatch guarded workbook intake

`scripts/guarded_xlsx.py` provides the Field Service `GuardedWorkbook`,
`column_index`, and `shared_string` Python interfaces for local XLSX intake.
It bounds ZIP inflation, XML structure, worksheet allocation, string sizes,
and elapsed parsing time before callers construct task-specific Field Service records.
Callers use a context manager and handle `ValueError` as an input-validation
failure. Limits are cumulative for one open workbook. Field mappings and
business validation remain with the caller. The primitive reads local files
only and performs no network requests, archive extraction, or writes. Using
this primitive does not initiate a load or grant approval for execution.

These intake helpers and their six consumers belong to this functional area.
They do not select routes or supply execution authority to other areas.

### Scheduling and Dispatch project evidence

`scripts/project_workspace_paths.py` provides contained local project I/O for
Field Service task evidence. `scripts/token_usage_logger.py` uses the same
boundary for these six tasks' token estimates. Both are owned by this functional area;
they do not change the shared Core project-state service or token logger.

Require an existing initialized project. Refuse traversal, symlinks, unsafe
destinations, unapproved overwrites and unsupported secure-directory operations.
Recheck paths during atomic writes and log appends. Keep already completed
external progress when evidence persistence fails; never replay a Fusion write
to recover local storage. These helpers authorize no external operations.
Authentication, REST transport and existing project workflow contracts remain
owned by their declared Core services.

### Typed REST read failures

`scripts/rest_client_status.py` wraps public Core parsing, authentication and
HTTP functions with Field Service recipient validation. Approved independently
enrolled profiles can execute with the current Core client. The temporary
client/retry loop is covered by the bounded `FS-ORIGIN-ARCH-001` exception in
[service-origin-guard.md](references/service-origin-guard.md#temporary-architecture-exception-fs-origin-arch-001).
It rechecks trust before token acquisition, renewal and each dispatch. It returns a small JSON error envelope
based on Core's typed HTTP exception. The
shared task runner treats only an authoritative numeric HTTP 404 as absence.
Response-body text and authentication diagnostics cannot establish a creation
baseline. Authentication and HTTP transport remain in Core. Origin-authorization
errors stop the batch; approved read retries retain Core's one-renewal policy,
and writes are never automatically retried.

### Immutable preview evidence

Standalone payload and execution-preview builders use
`validate_private_preview_destination` and `write_private_preview_json` from
`scripts/preview_storage.py`. Their output contains configuration data, must use
a fresh path in OS temporary storage, and cannot replace even an identical file.
They reject linked/nonregular destinations and unsafe parents, publish private
files atomically, and return a controlled failure on conflicts or storage errors.
These local builders perform no Fusion operations and do not grant write approval.

`scripts/preview_storage.py` publishes redacted previews through directory
file descriptors without following caller-controlled links. Output belongs in
OS temporary storage or the selected project workspace. New files are private;
existing differing content is an overwrite conflict. An identical immutable
preview can be reused for its approved execution, but a fresh proposal or rerun
uses a fresh output name. Safe failure summaries use the same publication
boundary. This changes no authentication, payload, checksum or approval rule.

The guarded workbook input opens without blocking and validates the same file
descriptor as a bounded regular file before ZIP parsing. Named pipes, devices,
directories and final-component symlinks are rejected before content reads.
Project token-log appends use exclusive first creation and a bounded cooperative
file lock for the header and complete row; a busy log fails before appending.
These local safeguards do not claim coordination with writers that ignore them.

### Local proposal preflight and failure

Manual-tracking proposals are optional. Use the existing Core-generated Run Book
plan unchanged for ordinary setup, even when its tracking task type is
`ORA_CHK_DATA_LOADER`; these six pillar executors remain API-only. An unavailable
proposal activation interface blocks only tracking conversion, not the existing
project workflow. Follow [API Run Book tracking](references/api-runbook-tracking.md).

Before proposal apply, preflight the initialized project identity, canonical
source revision, task ownership, supported tracking type and safe destinations.
Classify invalid source or identity as input validation and persistence problems
as artifact persistence. Record a failed run where storage permits; never claim
completion before all required proposal artifacts and token evidence exist.
Keep source data in its authorized project artifacts and redact credentials,
tokens, customer values and raw errors from run summaries and diagnostics.
