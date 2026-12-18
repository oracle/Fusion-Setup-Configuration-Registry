# Learner processing, incremental ingestion and search visibility

This is the post-load/explicit-process continuation of Learning Assignment
Profiles, not a new mutation route or readiness waiver. Use
[automatic load monitoring](../../learning-management-common/references/data-loader-monitoring.md)
and [ESS follow-up approval](../../learning-management-common/references/ess-follow-up-approval.md).
No learner-record full-index refresh, recurring schedule, duplicate processing
invocation or automatic retry is selected by this branch. The separate
[profile search index continuation](profile-search-indexing.md) is included in
create previews and runs after successful creation/readback. Its index-wide
ESS request uses `fa-hcm-learningassignmentprofile` and does not depend on the
processing ID or batch program required below. Do not skip that branch when this
learner-record branch cannot establish correlation.

## Source-qualified distinction

Read-only inspection on 28 October 2026 found:

- `EventEOImpl.afterCommit` submits Process Learning Records for asynchronous
  profile processing. Source, lines 2495–2541 and 2688–2711 (`EventEOImpl.java:2495`).
- `ReconcileWorker.onWorkDone` commits processed profile state, then can submit
  ingestion with program name `ESSHelper.getCurrentJobKey()+"AR_BULK_INGEST"`.
  It is conditional on root-job context, eligible event type and enabled search
  options. A null submission result invokes the direct ingestion API instead.
  Source, lines 316–340 (`ReconcileWorker.java:316`).
- `LearnModelEssJob` identifies `FndOSCSBulkIngestJob` in
  `/oracle/apps/ess/fnd/applcore`, passing the **program name** as argument 1.
  Source, lines 30–85 (`LearnModelEssJob.java:30`).
- The Redwood course tab uses the assignment search fragment, whose fetch chain
  calls `learningRecordSearches` with elastic transforms. Course tab (`course-details-page.html:36`),
  fetch chain (`fetchLearningRecordChain.js:22`).

ADE series: FUSIONAPPS_PT.V2MIBHCMBRONZE_LINUX.X64, index 26 October 2026
12:26:40 UTC; exact dated label unknown. VBS: Main-HCM-Learning,
learning-administration-ui main, index 28 October 2026 13:06:20 UTC; course
revision 27752ac9cfa3d2a7942b537ae1a9d4a9ba9ae54e, fetch-chain revision
f1128cc455f6d9b89bbc15d8f5f77f10cc22e15b. Target deployment equivalence and live
bulk-submission acceptance remain unverified. Current target job definition,
application, parameter types, privileges, batch provenance and search contract
must be qualified before their respective external step. Never copy SPL's
`FndOSCSIndexIngestJob` payload: that is a different, broader operation.

## Active host sequence

Use [assignment_followup.py](../scripts/assignment_followup.py) and
[assignment_monitor.py](../scripts/assignment_monitor.py), with
[assignment_core.py](../scripts/assignment_core.py) for the concrete Core ESS
submit-only/single-read adapter. These are imported
host helpers, not a CLI accepting user-supplied evidence or approval JSON.
Their observations must come from the selected task's trusted Core reads and
independent business verifier. All existing input/readiness/approval gates apply.

1. Load: return the accepted Core receipt, announce automatic monitoring and the
   stop option, then monitor the same receipt through the common load policy.
   Preserve the complete Core diagnostics and partial results. Submit-only stops
   here; setup-only monitors the load but defers processing/ingestion follow-ups.
2. Correlate processing: creation already queues application processing after
   commit; do not invoke the separate Process action to obtain a receipt. Its
   `processId` getter reads a transaction-local property, so a later profile GET
   is not a qualified durable job lookup. For separately approved explicit
   processing, validate its action signature and parse the Core response with
   `assignment_policy.process_request_id`. Otherwise use authoritative
   application evidence linking the profile, catalog item and processing occurrence.
   Call `bind_processing(context, setup_receipt, ...)`. Its context is exactly
   Learning Common's task/project/principal/Run Book/target/operation/capture
   context. `setup_receipt` contains only `RequestId` and optional `ContentId`,
   not the full Core response or source. Keep process and loader IDs distinct. No ID means `LAP-CORRELATION`,
   not permission to call process again. When no request ID is returned, a successful Core load plus a current profile
   last-processed timestamp and complete terminal captured-baseline assignment
   outcomes can establish business completion using `bind_readback_completion`.
   Supply `load_accepted_at`, `load_completed_at`, `load_status=SUCCEEDED`,
   `observed_at`, `profile_last_processed_at`, active profile state and the reconciled
   outcome. Observation must follow load completion and the processed timestamp
   must lie within this accepted load/readback window. Pending, missing, mismatched
   or stale evidence blocks this completion path. This does not assert synchronous
   processing, ESS success or ingestion. Its `mode=record_readback` binding is
   rejected by this learner-record ESS/ingestion binding validator; never fabricate
   a job receipt. It does not block independent profile indexing after verified creation.

   For a supported manager-hierarchy create with no process ID and no independent
   pre-load roster, retain the business result from `direct_reports.reconcile`
   with the selected `criteria_type`: [Direct reports](direct-reports-contract.md#business-readback-and-evidence-limits)
   or the [full organization hierarchy](organization-hierarchy-contract.md).
   Do not invent expected_people from returned records to satisfy the captured-roster
   binder above. The exact criterion, server audience count and complete assignment
   collection can verify the observed business outcome; they do not establish an ESS
   receipt, ingestion eligibility or independent hierarchy membership. No additional
   process action is selected merely because no job ID was returned.

3. Processing: monitor that ID through Core ESS, checking exact target, request
   and ProcessLearningRecordsJob definition with `ess_observation`. Obtain the
   profile/criteria/assignment readback using the existing profile contract.
   `processing_ready` requires terminal success or warning plus complete,
   post-completion readback with at least one verified assignment. Preserve
   per-assignment errors in memory and sanitized error counts/codes durably.
   The readback carries `setup_outcome=verified` or `server_verified_warning`,
   `verified_assignment_count`, `assignment_error_count` and sanitized `error_codes`;
   it must not relabel failed/unknown load outcomes as verified.
   Failed/unverified processing stops new follow-ups. Zero changed records
   requires a no-work determination; do not submit an empty guessed batch.
4. Qualify ingestion: obtain the actual batch program name from attributable
   logs/application request parameters, and the deployed job definition,
   application, STRING parameter contract and privilege evidence. Call `preview`
   with `processing_sha256`, `job_definition`, `index`, `program_name`,
   `application`, `parameter_name`, `parameter_type` and the three evidence refs
   required by the helper. The index is `fa-hcm-learningrecord`; the payload is
   exactly the qualified application, bulk job and `submit.argument1=program_name`.
   The source expression is explanatory, not an instruction to concatenate the
   load ID. The batch can contain other queued documents; do not promise a
   full-index refresh or strict course-only scope.
5. Duplicate check: select Learning Common's `learning_ess_recent.recent_requests`
   with Core, a bounded window covering processing acceptance, and fields
   `requestId,jobDefinitionId,application,state,requestParameters,submissionTime,completedTime`.
   The active workflow explicitly selects this read before ingestion. Retain
   actual query start/observation times and complete-pagination evidence in the
   host's `lookup` envelope, bound by context and processing hashes. A truncated
   window, missing parameters, active unknown request or multiple matches blocks
   submission. A matching request is tracked even if the application submitted
   it; failed requests are reported, never replaced. If logs establish the direct
   API fallback ran, absence of an ESS request is not absence of ingestion:
   verify its effect independently or stop for reconciliation instead of
   submitting another job. Before a new submission the lookup requires
   `fallback_status=not_observed` plus an attributable `fallback_evidence_ref`.
6. Approval/dispatch: `next_step` returns deferred, blocked, track_ingestion,
   approval_required or submit_ingestion. Use fresh prerequisite/duplicate reads
   immediately before dispatch. Show the exact plan using Common `preview_markdown`,
   obtain consent only if missing, then Common `approve` and `bind` to the actual
   setup receipt. When all parameters are already known, include this in the
   combined load preview. Otherwise ask once after the program name is resolved.
   Do not treat the old load receipt as approval. `submit_once` validates the
   Core envelope, reserves the common exclusive journal inside the selected
   project, invokes the host's Core **submit-only** adapter once and saves the ID
   immediately. An existing reservation or unknown response blocks replay.
7. Ingestion: monitor the matching/returned ID through Core. Use full status with
   `ingestion_observation` to verify application, batch and occurrence as well
   as status; if status omits parameters, enrich only from the same exact request
   in the complete Core recent lookup. Never assume two same-definition jobs
   are interchangeable. Terminal failure/warning/unverified status is reported
   separately; do not claim successful search ingestion from those states.
8. Search readback: the previously observed UI contract below is course-specific.
   A path or self-paced item requires its own current qualified search request;
   retain visibility unverified if absent, without blocking independent assignment
   creation/readback or substituting the course request. After ingestion success, use a current Core-qualified
   `learningRecordSearches` request equivalent to the course tab, with the
   course learning-item ID, intended administrator, effective date and current
   filters. Keep expected/returned assignment IDs only in memory. The search
   evidence binds to the processing hash and post-ingestion time. `visibility`
   compares IDs and returns counts, missing count and an independent visibility
   result; assignment errors keep the overall exit code nonzero. Missing search
   access/contract or incomplete pagination means unverified, not invisible or
   successful. Do not invent a search payload from the UI endpoint name alone.

## Monitoring callback contract

`start(context, stage, request_id, accepted_at_epoch)` sets a separate 1,800-second
deadline for load, processing or ingestion. For an adopted existing request use
its actual acceptance time; an explicit `resume` opens a new bounded window on
that same ID. `run` accepts asynchronous `read_status`, interruptible `wait`,
immediate `emit`, `stopped` and atomic `save` callbacks. The host holds an exclusive
checkpoint owner lock for the same receipt while running it. No two monitors may
dispatch reads for that receipt. The helper does not launch an unattended process.

The concrete ESS wiring in the active host is:

```python
adapter = CoreESSAdapter(context, properties_path, processing, plan)  # plan=None until ingestion qualified
with checkpoint_owner(project_path, monitor_path, context) as (saved, save):
    checkpoint = saved or start(context, stage, request_id, accepted_epoch)
    # Explicit resume: checkpoint = resume(context, checkpoint)
    result = await run(context, checkpoint, adapter.status, save, emit_to_user,
                       stopped=user_requested_stop, wait=interruptible_host_wait)
```

Use a distinct monitor artifact per stage/request. `checkpoint_owner` provides
atomic writes and a nonblocking exclusive lock on macOS/Linux. An unsupported
host must provide an equivalent qualified owner, not run concurrent monitors.
Pass `adapter.submit` to `submit_once` only after `next_step` returns the approved
submit action. The submission `save` callback atomically retains the small returned
receipt record in the task's existing private recovery artifact; failure preserves
the exclusive common reservation. Neither adapter launches background monitoring.

- Use Core's request-ID read with `--wait-seconds 0 --full-status`, or the same
  Core single-read adapter. For loads, use the existing complete Core load-status
  workflow and its normalized terminal/count result. Do not use Core's internal
  thirty-minute blocking sleep loop. Cap read timeouts to the remaining budget.
- The first check and checks after completed reads wait 30 seconds. One read is
  in flight at a time. The host delivers status changes and a heartbeat at least
  every 60 seconds, even while a read is pending. `emit` must not buffer updates
  until the monitor returns. A tool host must yield control for pending reads.
- A user stop, SIGINT or host interruption prevents additional reads, business
  readback and unsubmitted follow-ups. Only the local read may be cancelled;
  the Fusion request continues. No server cancellation is selected.
- Timeout stops at the deadline even if a read is pending. Report environment,
  task/stage, request ID, last state/counts, elapsed time and same-ID resume path.
  Core read errors may use only Core's permitted bounded recovery; otherwise
  stop as interrupted, not Fusion failure. Preserve ProcessLog/diagnostic refs
  where available, with sensitive content redacted.
- `save` writes one sanitized checkpoint atomically, not one artifact per poll:
  binding hashes, stage/request IDs, window/deadline, last dispatch/check/status,
  elapsed time and stop reason. Keep the separate common ESS consent/reservation
  and submission receipt for recovery. Never persist rosters, source bytes,
  tokens, raw responses or replayable Core load approvals.

Report independent outcomes for load, processing, assignment readback,
learner-record ingestion/search and profile indexing/search. Local mocked tests qualify orchestration only;
an approved target acceptance run is still required for deployment qualification.


Continuous creation uses the same initial load monitoring; it does not start an
indefinite monitor or authorize repeated processing/ESS submissions. Its initial
business outcome and future audience reevaluation are separate. Keep
future_processing_verified=false until a separately selected later occurrence
has attributable current evidence. The create's one-time profile-index job does
not schedule future indexing or guarantee future learner processing/search.
