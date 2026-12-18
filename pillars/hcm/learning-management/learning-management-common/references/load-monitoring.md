# Bounded monitoring after a Learning configuration load

Learning Configurations selects this workflow after Core returns a confirmed
accepted-initiation receipt. Do not activate it on a preview, failed initiation,
uncertain submission, or a task name alone. Reuse the receipt's Request ID and
the same active project/environment. Preserve Core's one immutable load approval.
This caller-owned sequence changes no Core submission behavior and authorizes no
new upload, initiation, ESS job, privilege grant or retry of a write.

Show the accepted-initiation report as progress, then continue automatically:

```text
python3 -B pillars/hcm/learning-management/learning-management-common/scripts/monitor_learning_load.py \
  --request-id <accepted-request-id> --project project/<project-id>
```

The helper imports the existing Core Data Loader status reader, diagnostic log
writers and status renderer. It does not scrape Markdown to determine status.
Defaults are a 10-second interval and 600-second elapsed budget, with no new
status call started after the deadline. An in-flight Core call retains its own
network timeout; that time counts against the budget. Intervals are capped at
60 seconds and an explicitly selected monitoring budget at one hour. Keep the
tool's foreground process handle and allow user interruption; do not detach,
create a background schedule, or hold an uninterruptible long sleep. Report only
meaningful status/count changes and the terminal outcome. Honor submit-only,
stop and pause requests. A subsequent resume checks the original receipt rather
than replaying the load approval.

| Outcome | Required next action |
|---|---|
| Empty data sets, unknown or nonterminal status | Continue checking the same request within the budget; never infer success. |
| All data sets succeeded with no failed rows or reported errors | Mark loaded, then invoke the owning configuration workflow's Core GET readback automatically. Only matching requested values and verified server normalization establish verified completion. |
| Failed, cancelled, aborted, warning/partial completion, failed rows or inconsistent terminal counts | Stop polling, use Core's diagnostic results/log writers, preserve partial counts and errors, and report failure. No automatic resubmission. |
| Deadline expires | Report environment, Request ID, last status/counts and elapsed wait. Offer the same Core status command for a later requested check; do not reset the deadline in a loop. |
| Core status read fails or environment changes | Stop with an actionable read/target blocker. Core owns its declared authentication recovery. No generic automatic retries and no replacement load. |
| Load succeeded but readback fails or values differ | Report loaded but unverified or mismatched. Retain the original receipt; do not claim verified success or send another update. |

Core diagnostics remain in memory except its supported error-log deliverables,
which go to the active project's untracked `exports/load-status-<request-id>/`.
Persist sanitized outcome/counts, request identifiers, elapsed time and readback
result through the owning project workflow. Never persist raw polling snapshots,
credentials, tokens or approval state. `--dry-run` validates local target/options
without polling or logging in; it is not a status result.

Final reporting distinguishes accepted initiation, loaded rows and verified
configuration. Include the original Request ID, total/loaded/failed counts and
readback outcome. Use this command for a later same-request status check:

```text
python3 -B core/data-loader/scripts/get_data_load_info.py <accepted-request-id> --status-only \
  --diagnostic-log-output-dir project/<project-id>/exports/load-status-<request-id>
```
