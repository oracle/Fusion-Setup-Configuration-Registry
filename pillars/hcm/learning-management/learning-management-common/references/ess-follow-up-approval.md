# One approval for Learning setup and ESS follow-ups

## Scope

All Learning Management skills use this policy, including direct child-task entry.
The Learning Management `AGENTS.md` delegates the additional ESS approval gate
here. This changes when consent is collected, not which jobs a task supports.
Unsupported operations, recurring schedules, configuration changes and unrelated
jobs retain their own workflows.

## Final preview and approval

Before the final setup/load approval, resolve the task's exact one-time follow-up
jobs. Show the target, each job's purpose, complete JSON payload, global or limited
scope, execution order and conditional trigger alongside the setup preview.
For example, an SPL file upload includes its media class job and then one Learning
index ingest. User-group reconciliation and membership Expansion retain their own
criteria and pending-access conditions. Do not add jobs to basic resource creates.

Keep Core Data Loader's validation Markdown unchanged. Present the ESS context
immediately before it and state: **Approval covers this load and the listed
conditional ESS jobs.** Offer setup/load only as an opt-out in the same review;
no separate processing-choice question is required. A bare approval of an earlier
load preview that omitted the jobs does not authorize them.

Use `scripts/learning_ess_followup.py` to prepare a plan bound to the task, project,
principal, Run Book, target, operation reference and immutable setup/capture hash.
Keep the plan in the live host, show `preview_markdown`, and call `approve` only
after the user's explicit response to that preview. This helper cannot authenticate
assent; the trusted host owns that responsibility. Task-owned adapters such as
User Groups may retain their equivalent exact proposal-hash approval.

On accepted setup, bind the ESS approval to the actual setup receipt. Persist
only the sanitized ESS authorization and its receipt binding; never persist Core
preview IDs, source bytes, credentials or a replayable Core load approval. Lost
unbound consent requires a concrete new ESS preview; retained bound consent can
resume unchanged follow-ups without asking again.

## Automatic continuation

1. Verify the same operation's successful setup and required item/attachment/role
   readback. A Warning qualifies only when the task's declared reconciliation
   establishes server-verified upload success. Failed, unknown, absent or ambiguous
   results do not trigger follow-ups. A diagnostic run after failed setup is a
   different purpose and requires explicit approval.
2. Recheck target, principal, Run Book, immutable setup binding, payload hashes,
   current prerequisites and active/completed duplicate jobs. Skip a job whose
   business condition is already satisfied. Track an existing applicable receipt;
   do not submit another job. For chained jobs, verify earlier jobs and required
   item-level results before advancing. No new permission question is needed.
3. Obtain the Core `approved_submission` envelope from the retained consent (the
   helper's `handoff`), validate it against `schemas/ess-delegation-contract.schema.json`,
   and reserve the job in an exclusive durable journal before calling Core once.
   Use Core's submit-only mode, retain its request ID immediately, then track by ID.
   A lost/uncertain submission remains reserved; never automatically replay it.
4. Poll each submitted job every **30 seconds for up to 30 minutes**, unless the
   user chose a shorter limit. Announce this and the stop option. Use interruptible
   active-turn waits, at most one status call per job, and progress updates at least
   every 60 seconds. Stop at terminal status or timeout. Resume the same ID when
   requested; do not promise polling after the turn ends.
5. Honor “stop” by stopping local checks and withholding any unsubmitted follow-ups.
   Do not cancel server jobs automatically. A later explicit resume may continue
   the same still-valid approved plan after reconciliation. Report setup, processing
   and business readback separately; ESS success alone is not business success.

Changed job, target, operation, setup artifact, scope or execution parameters
requires a new preview. A retry or additional invocation requires fresh explicit
approval. Setup-only approval leaves processing deferred. Missing consent requires
one concrete approval for the remaining exact jobs, not repeated approval per job.

Execution review is separate from this business consent. If the runtime rejects
an approved action, report an approval blocker and preserve the user's actual
decision and accepted receipts. Do not label it setup-only, user refusal or
deferral unless that was the user's choice. Do not retry the rejected action,
change clients or alter policy to bypass the review. Community's host implements
a receipt-bound denial record and recovery protocol in
[Resume an interrupted accepted load](../../learning-catalog/references/community-membership-workflow.md#resume-an-interrupted-accepted-load).
The trusted host must report the real execution-control outcome; a local consent
flag or another chat approval cannot supply execution permission.

## Compact status responses

Learning's `scripts/learning_ess_status.py` recognizes an explicit `SUCCEEDED`
response without a cause or error diagnostics when Core's compact summary reports
failure. The Learning assessment preserves the raw Core flags and payload; it
does not invent completion timestamps, change Core's CLI result, or promote
other states. Contradictory identity, timeout or status evidence remains blocked.
Course and Learning Path monitoring, Community processing, and assignment
observations use this interpretation. Required business readback and completion
evidence still govern whether a workflow may advance.

## Implementation owners

- The Learning host owns plan display, consent, conditional sequencing, durable
  reservation and business verification. The common helper has no HTTP/auth code.
- Core Data Loader retains its existing session and single load approval.
- Core ESS retains its existing approved-envelope, submission and polling contract.
- SPL's live session includes and binds media/index consent automatically for
  file creates; `self_paced_post_import.followup_handoff` consumes that consent.
- User Groups retains its proposal-bound `reconciliation_handoff`; include its
  proposal in the one final approval and journal its single submission.
- Membership uses its live `community_membership_session_runner` and exact
  conditional proposal consent bound to its accepted receipt in the private recovery
  manifest. Missing or changed consent requires a new processing approval. Other assisted workflows use the common helper with their qualified
  payloads and task-owned verification. Availability of this helper
  never qualifies an undeclared live route.
