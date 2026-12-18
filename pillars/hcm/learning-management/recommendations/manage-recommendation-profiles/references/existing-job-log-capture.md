# Existing recommendation processing: read-only log capture

Select this procedure through Manage Recommendation Profiles when the user
explicitly requests deeper diagnostics, including UI/log-evidence recovery, for an already
accepted profile load. Routine creation, reconciliation and REST verification
follow the [common execution flow](../SKILL.md#common-execution-and-completion)
without selecting this UI procedure. Missing internal lineage or access-check
proof alone does not require log capture for routine completion. This is an
assisted application procedure, not an alternative API client. The implementer
or explicitly authorized computer-use client operates the existing administrator
session. Core ESS remains the provider for API request-status reads; Core auth
owns any separately selected OAuth operation.

## Explicit diagnostic selection gate

Before browser navigation or attachment acquisition, call the task's
`recommendation_verification.require_operation('processing_logs',
deeper_diagnostics=True)` only when that boolean represents the current user's
explicit deeper-diagnostics/log-inspection request. Record the exact request in
`authorizationRef`. This procedure does not infer authorization from missing
recommendation IDs, empty outcomes, a failed process, a generic verification or
recipient-visibility request, prior creation approval, or an Evidence chat title.
Without that selection, remain on normal Core REST status/error and supported
result reads and report unavailable assertions as unverified. Do not open the UI
merely to see whether a log exists. Do not start recipient sign-in as a log-capture
step. An explicit diagnostic request permits only the supported procedure and
scope; all target, principal, access, timeout and artifact checks below remain.

## Preflight and scope

Record the project, active Run Book, environment origin, expected administrator,
accepted load receipt, exact profile ID, recorded root request ID, selected
learner/item/result identities, original observation window and authorization.
Reuse existing exact readback and receipt evidence, retaining its observation
date. Do not call historical evidence a current tenant check.

Before live navigation, create a unique capture run and private destination under
`project/{project_id}/exports/recommendations/{run_id}/` (directory `0700`,
files `0600`). Record the chosen client/performer and procedure version. Verify
the browser origin and administrator identity from visible application evidence;
stop on mismatch or uncertainty. Do not sign out, switch users, grant access or
start a competing login. Route an authentication problem through onboarding.
Confirm that the selected request and its attachments are accessible before
claiming privilege checks passed. No payload or new job catalog match is needed:
the operation reads existing requests only. Job IDs must come from the profile,
captured hierarchy or parent log; never guess adjacent request IDs.

## Declared external read step

1. Open **Navigator > Tools > Scheduled Processes** in the verified session.
   Search for the exact retained root request. Adjust the UI search date filter
   to include its recorded submission date; this does not change the evidence
   observation window.
2. Select **Hierarchy** where available. Capture the root and relevant descendant
   identities, parent relationships, process names and displayed states. Follow
   explicit child IDs in parent logs if the hierarchy omits nested workers.
   Record every discovered child and whether its branch was inspected. A partial
   view or a list of successful IDs is not a complete job tree.
3. Select each relevant request and download its existing log attachment from
   **Process Details / Log and Output**, following the actual UI. Never click
   Schedule New Process, Resubmit, Cancel, Hold or other job-control actions.
   Use UI downloads, not copied signed URLs, browser internals or direct requests.
   For a long hierarchy, search the already discovered child ID in **Flat List**.
   Confirm the selected details heading and attachment both show that exact ID
   before downloading; a highlighted row alone is insufficient.
4. Preserve complete attachment bytes with their request ID, original filename,
   SHA-256, capture time, performer, host, root and parent relationship. If the
   browser first saves to Downloads, copy that exact newly observed download to
   the preselected project exports destination; verify the hash and retain its
   origin in the capture record. A final durable copy must be in project exports.
5. Inspect destination/generation workers for the exact profile, learner, item,
   action and generated recommendation ID. Preserve original event time and
   timezone, source line references and counts with their actual meaning.
   Creation time must fall in the original before/after observation window.
   Do not infer an unprinted recommendation ID from a count or temporal match.

## Assessment and persistence

Persist a machine-readable capture record under the run's private artifacts:
`environmentHost`, `expectedPrincipal`, `observedPrincipal`, `method`
(`application-ui-agent` or `manual-evidence`), `performer`, `observedAt`,
`rootRequestId`, `profileId`, `authorizationRef`, `procedureRef`, `requests`
(ID, parent, state, source refs), `attachments` (path, bytes, SHA-256),
`completeChildTreeVerified`, `errors`, and `nextAction`.

Keep UI states as UI evidence; do not fabricate Core ESS envelopes from them.
If the offline processing assessor is used, obtain required exact-request Core
envelopes separately through the declared Core ESS tracking route. Review
complete logs and retained provenance before preparing any creation trace.
The assessor validates consistency, not source authenticity. A partial trace,
missing exact generated ID, stale event, conflicting identity, inaccessible log
or unknown branch remains incomplete. Manual evidence and user attestation are
distinct; an attestation alone cannot satisfy exact lineage.

Preserve the earlier run and fixture reservations. Append this run, artifact
records and the standard token estimate through project services. Retain raw
logs only in ignored private project storage. Exclude credentials, cookies,
tokens and signed download links from all capture records and diagnostics.

## Failure and recovery

Classify scope errors as input validation, mismatched host/principal or denied
access as auth/authz, missing attachment or unsupported UI as transport/environment
with an evidence-retrieval limitation, failed jobs as process failed, and local
write failures as artifact persistence. Record stage, request ID, last observed
state, elapsed wait, sources obtained, missing evidence and minimum next action.
Retry a transient read once; do not repeatedly poll a completed job. For a UI
operation that has not completed within 60 seconds, capture its state and stop
that operation. No submission, resubmission, data reload, settings change or
cleanup mutation is part of this procedure.

## Product references and review

Owner/reviewer: Learning Management pillar owners. Procedure version: 1.0.
Oracle 26D was the latest accessible Common Features guide verified on
2026-11-10; the 27A guide was not available. Recheck the latest release when
maintaining these steps. Oracle documents the hierarchy and log UI, not the
Recommendation worker's exact log fields or retention on a particular tenant.

- [View Status and Other Details for Scheduled Processes](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oacpr/view-status-and-other-details-for-scheduled-processes.html)
- [View Output from Scheduled Processes](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oacpr/view-output-from-scheduled-processes.html)
- [Processing evidence assertions](processing-evidence.md)
