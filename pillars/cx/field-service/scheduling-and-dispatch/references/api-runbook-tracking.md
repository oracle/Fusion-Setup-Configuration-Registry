# Run Book tracking for API setup

This Scheduling and Dispatch contract applies only to Activity Types, Resource Types, Work Skills,
Work Zones, Time Slots, and Shifts and Schedules. Their setup executor is
`ora_rest_execution`, through the shared authenticated Core REST client. No
Data Loader job, dataset, import artifact, Task Hook or loader configuration is
a prerequisite of these six setup runners.

## Local persistence and recovery

Field Service project I/O checks the current project directory and file identity
at read, JSON publication and log-append boundaries. A detected directory/file
replacement fails the operation; an open descriptor alone is not confirmation
that the public project path still identifies the same file. These checks do not
lock out filesystem changes by other processes after the commit check.

JSON publication failures remove only a matching new output or restore the
previous version. If restoration fails, the previous version is retained for
recovery and the operation fails. Log appends use a bounded, unbuffered write
under a file lock. They never truncate an existing log to undo an error; a failed
append may have recorded a partial or complete row. Reconcile the log before
retrying reporting, and do not rerun completed Fusion writes to repair logging.

A proposal is marked failed if its required token-log append is unconfirmed;
already prepared artifacts remain referenced for recovery. Task runners return
nonzero and retain verified completion counts/sequences when reporting fails
after execution. A storage failure does not authorize replay or rollback of setup.

The optional proposal helper saves failure details in `failure-diagnostic.json`
and references that file from a schema-valid failed skill-run record. Only
successfully saved artifacts enter `artifact_refs`. If the diagnostic cannot be
saved, the failed run notes that storage failure where run persistence remains
available; the helper preserves the original exception.

## Compatible planning and execution

Use the existing project planning and Core Run Book creation workflow without
rewriting its canonical plan or requiring a new Core interface. Keep the
Core-generated task type, including `ORA_CHK_DATA_LOADER` when that is what the
current planner produces. The Run Book task type is tracking metadata; it does
not select the execution route for these six pillar skills. Invoke their task
runners with `ora_rest_execution`, never through prepared-task-data, Task Hook,
or a Data Loader job. Do not mark the pillar skill itself as manual or replace
its skill path with `shared/common/manual-tasks`.

An active project-bound Run Book, the selected environment, task preconditions,
read-only baseline checks, exact-preview approval and GET verification remain
required by the owning workflows. Keeping compatible tracking metadata does not
skip those gates. Run Book creation still belongs to Core and follows its normal
prevalidation handoff, permissions and no-retry rules.

## Optional manual-tracking proposal

Only when a tracking-type change is explicitly requested, after the existing
project planning workflow generates its canonical
`artifacts/shared/runbook/current/runbook-plan.json`, prepare these six tasks
to produce a source-bound proposal for the selected project workflow:

```text
python3 pillars/cx/field-service/scheduling-and-dispatch/scripts/prepare_api_runbook_plan.py --project-id <project-id> --dry-run
python3 pillars/cx/field-service/scheduling-and-dispatch/scripts/prepare_api_runbook_plan.py --project-id <project-id> --apply
```

The helper validates exact task identity and pillar ownership. `--apply` now
publishes immutable `before.json`, `prepared-plan.json` and
`proposal-manifest.json` files under a unique proposal directory, followed by a
completion record only after required persistence succeeds. It never replaces
the canonical plan or updates the shared artifact index. Its manifest binds the
proposal to the source checksum; a failed publication records failure where
storage permits and leaves canonical state untouched. Re-run after a planning
refresh; parallel proposals cannot overwrite one another or other writers.

The optional proposed plan uses the native `ORA_CHK_MANUAL` Run Book type to
track externally executed API work, while retaining the pillar skill, execution
mode, sequence, prerequisites and source notes. This tracking type does not
route the setup to `shared.common.manual-tasks`. It creates no remote task and
performs no authentication. `proposal_prepared` means the proposal is available;
it does not mean a canonical plan was activated or globally registered. The
selected project/Core Run Book workflow must explicitly accept the proposal
path and validate its source revision before use. If no supported handoff is
available, leave that optional tracking conversion unapplied and report the
limitation. Continue the ordinary project workflow with its original canonical
plan and tracking types. Do not copy the proposal over the canonical plan,
add a Core dependency, or make optional conversion a prerequisite of setup.

Do not invoke prepared-task-data or Task Hook execution for these six skills,
or select a Data Loader fallback because their tracking task has a loader type.
The existing Core Run Book creation/merge permissions and no-retry policies
still apply.

## Project binding and status

Read the active Run Book reference from the selected project's
`state/project-state.json` → `runbook_control.active_runbook_ref`. Missing or
ambiguous binding blocks tracking; never fall back to Data Loader's `runID`.
Pass that reference explicitly to Core Run Book read commands such as
`get-journey`, `list-tasks` and `summary`. Use their declared service and current
pagination rules. These task workflows do not activate a Run Book through
`dashboard`, or read or write loader configuration.

For a user-requested task status update, select the exact task occurrence from
the bounded Core listing and use `core.runbook`'s existing `update-task` workflow
with explicit task and journey references and its own mutation approval. For
manual tracking tasks, that type avoids Data Loader detail lookups. For a
Core-generated loader tracking task, use explicit task/journey references with
the existing listing/status operations; a loader status is not proof of this
pillar API run. Setup approval alone never approves a task-status PATCH.

Do not automatically mark an entire task Completed because one approved batch
succeeded. Reconcile source requirements, unchanged records, GET-verified
writes, deferred fields, partial failures and manual checks first. Preserve
partial progress and attach only sanitized evidence. A status update failure
must not replay configuration writes.

## Existing Run Books and shared Core boundary

Existing live tasks retain their current type and status. Local plan preparation
does not migrate them. The current Core task-update contract cannot change task
type. Do not invent a type-change endpoint or silently recreate tasks. Record
Data Loader task types as a tracking limitation. A separate supported tracking
change is required only to change that metadata, not to execute an approved
pillar API operation through its existing runner.

The shared Core Run Book creation, merge and dashboard implementations still
maintain their own activation configuration. This pillar change does not alter
that cross-pillar service. Independence here means that these six setup runners
and their project binding do not consume that loader configuration; it does not
claim that every generic Run Book command has been decoupled from Data Loader.
