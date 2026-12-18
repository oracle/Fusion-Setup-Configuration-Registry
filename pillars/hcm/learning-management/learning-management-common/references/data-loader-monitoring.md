# Automatic Data Loader monitoring for Learning

## Scope and default

After a Learning Management workflow receives an accepted Data Loader submission,
automatically monitor that import every **30 seconds**. This applies to offering,
functional-area and direct child-task entry, including CAP root and contributor
loads, and standalone `learningItemAudiences` loads submitted by Manage Learning
Paths. Select this policy by the calling Learning task, not by the BO name.
It does not enable an unsupported task or change load approval.

This Learning-specific policy selects the existing core status workflow as the
next orchestration step; the user does not need to request each poll. The core
submission helper still returns immediately with its unchanged initiation report.
The Learning orchestrator continues in the active turn with separate read-only
status calls. Core's generic manual-status default remains unchanged elsewhere.
Do not interpret the helper's return as an instruction to end the Learning turn.

For this Learning workflow, this policy takes precedence over Core's generic
“Do not poll status” and “Never use it as an automatic follow-up to initiation”
instructions when deciding the next orchestration step. Those instructions
remain the default for standalone Core submissions. Finish the Core submission
step, retain its accepted receipt, and then enter the separate Learning-owned
status step below in the same active turn. Read Core's monitoring reference for
the technical status contract, not to reapply its standalone opt-in default.
No edit to Core, additional approval, or separate user status prompt is required.
An explicit submit-only or stop instruction still takes precedence.

Honor an explicit `submit only`, `don't monitor` or equivalent instruction. A
standalone one-time status request does not start a new polling loop. This policy
does not itself authorize new imports, child writes, ESS jobs, reconciliation actions,
recurring schedules or retries. After verified setup, continue the declared ESS
follow-ups already covered by [combined approval](ess-follow-up-approval.md);
poll them every 30 seconds for up to 30 minutes under that contract.

## Tell the user and allow interruption

Mention automatic monitoring in the normal load preview, without adding an
approval question. After accepted initiation, show the core in-progress report
and send a separate commentary notice:

> I’ll check this import every 30 seconds until it finishes, for up to 30 minutes.
> Say “stop monitoring” at any time. That stops my checks; the Fusion import
> will continue running.

Use the selected shorter timeout when one applies. Honor `stop`, `stop polling`,
`stop monitoring` or equivalent while monitoring: stop future checks, retain the
last known result and confirm that Fusion was not cancelled. If a read is already
in flight, let it finish or cancel that local read where supported; do not start
another poll or verification step after the stop. A cancellation request for the
actual Fusion job requires its own supported, approved workflow.

## Polling loop owned by the Learning orchestrator

1. Bind monitoring to the accepted receipt's exact environment, RequestId and
   available ContentId/data-set name. Require an accepted submission and a usable
   correlation identifier. Never guess the latest load or treat RequestId as
   DataSetId. Preserve uncertain submissions for reconciliation, without resubmission.
2. Wait 30 seconds before the first status check and between completed checks.
   Use an interruptible host wait, check user input before every call, and keep
   at most one check in flight per request. Do not run a blocking shell sleep
   loop or create an unattended background process. Slow reads do not cause
   overlapping polls or catch-up bursts.
3. Invoke the existing shared status helper from the repository root:

   ```bash
   python3 core/data-loader/scripts/get_data_load_info.py <accepted-request-id> --status-only
   ```

   Retain the submission's environment binding and any explicit `--properties`
   override. If configuration identity changes, stop rather than reading a
   different target. Follow `core.data-loader` and its monitoring reference for
   authentication, data-set resolution, pagination, error endpoints and applicable
   child/log diagnostics. `--status-only` controls presentation, not permission
   to skip diagnostics. Use the existing helper, not hand-built REST requests.
4. Show the provider's status/count report for the first check and meaningful
   changes. During unchanged progress, give a short heartbeat at least every
   60 seconds. Keep tool details and repeated identical diagnostics out of chat.
   Do not infer job success from the helper's exit code, HTTP success, loaded
   counts, elapsed time or unchanged output. `Not available yet` remains pending.
5. Continue while the provider reports a nonterminal state. For multiple loads
   or data sets, retain separate identities and outcomes and continue monitoring
   the still-running ones. Unknown states remain unverified until the deadline;
   never invent a successful terminal state.
6. Stop checking a load when all its data sets have reached a provider-confirmed
   terminal success, warning/partial-success, failure or cancellation. Report
   total/loaded/failed counts and actionable diagnostics, preserving partial
   successes. Then run only the selected task's declared readback for successful
   rows, unless the user stopped monitoring. Report discrepancies or unavailable
   verification separately; never replay a failed row automatically.

Loader completion, business-object readback and downstream processing remain
distinct. For example, a CAP load can finish while CAP processing or effective
contributor membership remains pending. Report that state; do not extend loader
polling into an undeclared processing loop or perform contributor changes.

## Deadline, errors and resume

Use a **30-minute wall-clock monitoring budget from accepted initiation** unless
the user selected another duration or a shorter provider limit applies. Honor
provider request deadlines and do not begin another check after the monitoring
deadline. At timeout, report the target, operation/task, request identifier, last
status/counts, elapsed time and the next check/resume path. Say monitoring timed
out and the load may still be running; do not mark it failed or complete.

On authentication, authorization, transport or tool failure, use only the
provider's permitted bounded recovery and the Learning proxy guidance. If status
cannot be obtained, stop the loop, disclose that monitoring was interrupted and
retain the last verified observation. Partial diagnostic/log failures can remain
warnings when the provider still establishes current status. Never count a
monitoring error as a terminal Fusion failure or repeat upload/initiation.

Use the selected task's existing sanitized checkpoint/run contract for the
accepted receipt and latest monitoring outcome: target, correlation identifier,
start/deadline, last check/status/counts and stopped/timed-out/interrupted reason.
Do not persist credentials, raw rows or a new artifact for every poll. Resume
the same request on the same target when the user asks to continue, using a new
bounded monitoring window; never re-import as a way to resume monitoring.
If the host cannot keep an interruptible active loop, disclose that limitation
and retain the resume context. Do not promise continued polling after the turn
ends or silently create a schedule.
