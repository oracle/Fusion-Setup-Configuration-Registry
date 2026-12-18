# Final optional Events indexing

User policy, 2026-10-30. Supersedes the earlier automatic combined-load follow-up.
Finish all requested actions first: Draft creation, any audience association,
and activation if requested. Require terminal success and exact affected-record
readback for every required action. Preserve failed/partial results and reconcile
uncertainty; do not index an incomplete workflow as if it succeeded.

At the very end, ask: **Do you want this item to be visible in the Learning Catalog UI?**
Disclose that Yes runs the entire `fa-hcm-learningitem` index, not just this event.
No/skip means no job. Do not bundle this choice into the Data Loader approval.
Do not verify from the UI. Index success is reported separately from persistence
and does not prove visibility or grant access.

Exact Core ESS request:
```json
{"jobDefinitionId":"JobDefinition://oracle/apps/ess/fnd/applcore/FndOSCSIndexIngestJob","application":"FscmEss","requestParameters":[{"name":"submit.argument1","paramType":"STRING","value":"fa-hcm-learningitem"}]}
```

Use `event_post_import.final_preview` with fresh request-bound verification,
`workflow_complete=true`, the final successful receipt, verified readback and an
evidence reference. These are trusted host observations, never workbook flags.
Show the exact job payload and scope, then bind the user's explicit choice through
`final_choice`. The Core load session no longer prepares or grants ESS consent.

Before dispatch, revalidate environment, principal, active Run Book, ESS permission
and the current job contract. Use Core/Common recent-request lookup to rule out
an overlapping ingest. An applicable job may be tracked instead; an active job
predating the final write must finish before a new job is considered. Unknown
parameters or incomplete lookup blocks submission. An older successful job does
not cover later writes.

Use `handoff` with fresh receipt-correlated terminal/readback and duplicate-check
evidence, then `dispatch` into the project-scoped exclusive ESS journal and
`submit_core_once`. Renew authentication before submission; never automatically
retry a write. Record the request ID and monitor that exact request through Core
ESS, with interruptible 30-second polls and progress at least every 60 seconds.
Uncertain submission retains its reservation for reconciliation. Never recreate
the event or repeatedly ingest to repair visibility.

For bulk, finish the entire requested set before offering indexing; disclose all
records and bind their final receipt/readback evidence to the final preview. If
only individual receipt binding is available, do not claim a coalesced bulk plan;
keep the final job blocked until the host has complete set-level evidence.

The unified-catalog profile remains a separately approved setup action. Indexing
does not enable it, activate a Draft, or establish Private learner access.
Historical configured target jobs 168917 and 168959 succeeded under their earlier approvals;
this revised choice timing is covered offline, not claimed as a new live run.
