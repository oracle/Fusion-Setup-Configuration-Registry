# User Group choices, title validation and post-save processing

Scope: Manage User Groups. Preserve supplied visibility and first-successful
manager identifier fallback. The 4 November 2026 PM correction supersedes the
earlier deferred creator policy: include the verified logged-in creator alongside all explicit
creation managers following ../ora-resource/ora_defaulting_rules.md.

## Corrected people and environment changes

A user-supplied correction replaces the earlier reference for that explicitly
identified member. Require its identifier type; never infer Person ID versus
Person Number from its length. Use `replace_member_reference` on the parsed
in-memory intake proposal, then discard any retained resolution evidence for
that member and resolve the corrected reference in the active environment.
Never fall back to a superseded name or username. Preserve the member's role,
parent association, and all other rows. If several rows could be intended, ask
which member to correct.

An environment change invalidates identity, lookup, title-check and schema
evidence from the earlier target. Require a Run Book bound to the selected
environment and resolve all people again. A verified Person Number maps to the
returned PersonId in sourceId; the input number is not a loader PersonId.

If a live loader session already exists, cancel it before changing a person,
target or prepared source. Prepare and validate a fresh session and obtain its
new final approval. A correction or readiness waiver never approves a load.

## Participant choice before creation

The intake reader returns participant_choices per root. Preserve the partial
proposal and show the question and choices for decision_required: Add
participants, Create without participants, Cancel. An explicit request for an
empty group counts as create_without_participants; do not repeat the question.
Store the decision against the current root row reference in private proposal
state, not in a Fusion column. Pass participant_decisions={root_ref: decision}
to prepare_groups and prepare_group_workbooks. A changed source checksum gives
new row references: rebind decisions only after the workflow verifies unchanged
intent for that group. Do not transfer choices by row position alone.

add_participants leaves preparation pending until rows are supplied. cancel
stops that proposal; excluding one group requires an explicitly revised batch.
Unresolved supplied rules still count as supplied input. Invalid people or
files must be corrected or explicitly excluded; never drop them to obtain an
empty group. A valid dynamic rule returning zero people is still a supplied
rule and needs its own zero-population warning. PATCH with no participant rows
preserves existing participants. No new spreadsheet columns are required.

## Automatic group-title duplicate check

Before final workbook publication, `prepare_group_workbooks` automatically calls
`user_group_title_lookup.check_titles` through `SharedTitleReads` when no retained
lookup receipt exists. The adapter uses the unchanged core REST client and selected
environment. It reads the documented learningOrganizations collection with only
ID, number and title, without an active-only filter. No guessed title finder or `q`
expression is used. Maximum two pages of 100 rows and 20 seconds overall; incomplete,
denied, malformed or timed-out reads block preparation, never produce zero matches.
A larger accessible collection needs a verified server-side title filter before
this bounded implementation can establish absence. Do not silently increase limits.

Compare trimmed, case-insensitive exact names as a conservative task duplicate policy,
not a claim about Oracle database collation. Preserve the supplied title in the payload.
Check proposed titles against each other and all returned accessible titles. For a
rename, resolve the supplied ID/number and exclude only that group; deduplicate
returned effective versions by stable ID. A PATCH without title needs no name check.
A conflict asks for another name, never silently changes POST to PATCH.

The adapter generates the target/proposal-bound receipt consumed by the existing
`title_uniqueness` guard. The receipt records the comparison policy and accessible
scope: it does not prove absence of inaccessible records or prevent concurrent
creation. Report server-side duplicate errors without retrying the mutation. Retained
receipts must come from the selected workflow and match the current proposal. Run
checks before artifact approval under core.data-loader's immutable approval contract.
Use `title_reader` only to inject the routed GET adapter;
ordinary preparation creates `SharedTitleReads` automatically.

## Automatic Reconcile User Groups after successful create/update/criteria removal

Automatically submit one immediate, one-time ESS request after successful user-group
POST/PATCH with any associated managerCriteria OR participantCriteria. Manager-only,
participant-only and both-role groups qualify, regardless of criteria source type.
Include child criteria additions, updates and removals under an existing group.
For removal loads, use the task operation `CRITERIA_DELETE` in the reconciliation
preview and handoff; the captured child rows retain `RestAction=DELETE`. This
operation never authorizes deletion of the parent group.
Use complete post-save readback of both roles, including unchanged existing criteria:
a title-only update still qualifies when criteria remain associated. A manager-only
creation explicitly approved without participants also qualifies. No criteria means
skip the job; missing/incomplete readback is not zero. Failed, partially failed,
unknown or no-op saves do not trigger submission. This is not a recurring schedule.

### Approval preview before setup

For every User Group creation, update or criterion-removal load, include the exact conditional Reconcile User
Groups job in the final combined load preview by default. State that approval
covers both setup and this follow-up, and that the user may choose load only or
cancel. Do not add a separate processing-choice question. Explicit setup-only
consent never authorizes reconciliation. See the [common policy](../../learning-management-common/references/ess-follow-up-approval.md).

Before displaying the final Data Loader approval preview, present the conditional
ESS processing proposal below and its default scope. Explicitly state whether
the requested approval covers both the data load and this exact conditional
follow-up. Retain the user's affirmative as two separate in-memory approvals:
the exact pending Data Loader preview ID and the reconciliation proposal hash.
Do not infer ESS approval from a bare submit request, a task-readiness waiver,
an identity correction, or an earlier load's approval.

Keep the core Data Loader Markdown unchanged. Present the processing proposal as
separate Learning Management context immediately before that preview; do not add
ESS fields or payloads to the core validation table. If the user approves setup
only or declines processing, submit the approved load and report processing as
deferred. If the processing proposal was omitted, request its separate approval
after verified save; do not silently submit the ESS job or stop with an unexplained
processing omission.

Retain the prepared source's immutable hash and stable operation reference in
host memory before starting the live loader session. Carry them through approval,
accepted initiation and complete readback. Do not recover a lost binding by
hashing a changed file, persisting a source snapshot, or reusing another load's
approval. After a lost binding, processing remains deferred until a fresh,
concrete processing proposal can be reviewed.

After the immutable setup artifact is prepared, call
`reconciliation_preview(target, operation_ref, setup_artifact_sha256, operation)`.
Keep operation_ref stable across that operation's preparation, execution and polling.
Present the target, setup change and conditional ESS follow-up together. The exact
follow-up payload is:

```json
{
  "jobDefinitionId": "JobDefinition://oracle/apps/ess/hcm/engagement/videoshare/ReconcileLearningOrgJob",
  "application": "EarHcmEss",
  "requestParameters": [],
  "retries": 0
}
```

Use the active project environment; never hardcode a host. Explain that the job uses
its default scope and may process multiple eligible groups: the originating group's
ID is audit context, not a request parameter or a restriction on job execution.
Retain explicit approval of both setup and this exact conditional follow-up with
`approval={decision: "approve", proposal_sha256: preview_hash}`. A setup-only approval
does not authorize ESS. When this follow-up is already approved, continue automatically
without a redundant permission question. A changed target, payload or setup artifact
requires a new preview. An explicit processing opt-out leaves setup saved and
processing deferred. Respect any additional gate imposed by the active project route.

### Post-save execution

After accepted initiation, continue in the same active turn under
[Learning monitoring](../../learning-management-common/references/data-loader-monitoring.md).
Core's immediate initiation report is a handoff, not completion of this task.
Poll status/errors every 30 seconds for up to 30 minutes, honor stop/submit-only,
and do not wait for another user request. After terminal success, verify all
requested additions are present, requested removals are absent, and unaffected
criteria remain unchanged using complete reads of both roles. Verify the surviving
parent and last-manager invariant. For `CRITERIA_DELETE`, set
`removed_criteria_verified=true` only after these comparisons pass; call
`verify_manager_update` when managers were removed. Missing or mismatched readback
blocks ESS. A mixed manager/participant removal load receives one follow-up per
approved operation, not one per row. Keep successful rows distinct on partial failure.


1. Complete normal setup verification through the selected route. Resolve the saved
   group and completely read both criteria roles using the existing declared GETs.
   Bind the readback to the same target and setup operation. Record `status=succeeded`,
   `readback_verified=true`, `operation` (POST/PATCH/CRITERIA_DELETE), `operation_ref`, `target`,
   `setup_artifact_sha256`, returned `learningOrganizationId`,
   `criteria_readback_complete=true`, and `criteria_counts` with nonnegative integer
   counts for `managerCriteria` and `participantCriteria`.
2. Call `reconciliation_handoff(saved, approval=retained_approval, ...)`. Pass any
   retained request ID for this target/operation as `existing_request_id`; this returns
   resume_tracking rather than a new submission. Pass persisted `submission_state`
    when an intent or uncertain outcome exists without an ID; that blocks replay.
   Pass `stopped=true` when the user stops; withhold new jobs and local tracking.
3. For ready_for_core_submission, validate its envelope against
   `schemas/ess-delegation-contract.schema.json`, then delegate to
   `core.fusion-api.ess-job-submitter`. Verify approved payload hash and target before
   mapping to the existing core CLI. Persist submission intent exclusively per
   operation before calling core. Use `--submit-only --payload-file ... --output ...`
   first and retain requestId immediately, then use `--request-id ...` for polling.
   Do not combine submission and polling in a retry that could replay POST after a
   polling error. No pillar HTTP/authentication implementation or core edits are needed.
4. Poll the same request with bounded waits (default 30 minutes, interval 30 seconds).
   Never submit once per criterion or on a later status request. For a multi-group
   load, finish the approved load and verification first and make one default-scope
   request for that approved operation if it succeeded and any group qualifies.
   Retain all triggering group IDs in the audit. Separate approved loads have separate
   operation references. A partial batch failure requires resolving the failed setup
   before the automatic follow-up; do not silently process a selected subset.
5. Report setup and ESS outcomes separately with the request ID. PAUSED with
   ExecutePausedWaitForSubreq means non-terminal, waiting for child requests. On a
   bounded polling timeout report target, job, request ID, last state and wait duration;
   resume by ID later. Failure or an uncertain response never causes automatic
   resubmission. Even terminal ESS success is not proof of correct membership:
   verify through the declared group/participant readback or state that business
   verification is still pending.

When Core ESS returns a warning that defers to an already running job, pass its
compact status to `user_group_followup.reconciliation_tracking`. It validates
the exact reconciliation job and extracts the referenced request ID. Track that
existing request through Core ESS, first confirming its job definition and target.
Retain both IDs in the operation receipt; never submit another job to bypass the
deferral. A repeated/cyclic deferral or mismatched job identity requires diagnosis,
not another submission. Apply the original bounded monitoring window across the
whole chain, without resetting it on each deferral. `pending`, including PAUSED
waiting for subrequests, is not completion. `verify_membership` requires complete
participant readback matching the requested resolved people before reporting
membership success. On timeout, retain the active request and report the saved
group, processing state and expected/actual participant counts for later tracking.

### Reconciliation scope and verification

Use the declared definition/package and `SYS_effectiveApplication=EarHcmEss`
with the parameter-free payload above. Submission acceptance does not establish
successful reconciliation or individual-group scope. Do not invent a group-ID
parameter. Monitor the current request and its subrequests through the declared
ESS workflow; retain request IDs only in the active project run record.
