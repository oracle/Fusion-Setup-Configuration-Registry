# Reconcile with Fusion

Use this read-only route after an uncertain initial Run Book creation, before
any reset to `pending` or another creation attempt. Keep the original state and
plan intact while gathering evidence. Use Core Run Book commands for REST and
Core OAuth for authentication; use the normal authenticated browser for UI reads.
This route authorizes no import, task completion, merge, or creation POST.

## 1. Retain identity and candidate IDs

Record the configured Fusion target, original authenticated principal, exact
Run Book title, attempted creation time, plan hash, original error and any
returned `workerJourneyId`/`WorkerJourneyId`. Inspect the original result and
audit artifacts even if local `active_runbook_ref` is empty. Do not substitute
`ParentWorkerJourneyId` or `WorkerJourneyTaskId` for the Run Book ID. Do not read
or decode token caches to establish identity. Use retained Core authentication
evidence and the signed-in UI identity; mark an unverified identity as unresolved.

## 2. Retrieve a known ID directly

From `core/runbook`, use the existing CLI, with its exact per-subcommand network
permission and configured target:

```text
python3 scripts/runbook_rest.py get-journey --journey-id <known-id>
python3 scripts/runbook_rest.py list-tasks --journey-id <known-id>
```

Core exhausts task pagination. Retrieve task details through `get-task` using
the returned parent and task IDs when the list lacks the task code or other
fields needed for comparison. Compare the exact title, intended owner/initiator,
creation time when available, complete task count, task codes, names, grouping,
dependencies and business objects where returned against the persisted plan.
Compare task order rather than requiring identical sequence numbers: Fusion can
renumber tasks (for example, plan sequence 1 can become 100). Do not treat a
similar name, task count alone, or read access alone as ownership proof.

A successful direct retrieval proves a candidate exists even when search omits
it. A mismatched or incompletely verified candidate requires investigation,
not automatic binding or another creation. Treat 403/404 and transport failures
as unresolved visibility/access outcomes, not proof the original POST failed.

## 3. Discover without a known ID

Use `list-runbooks --query-stdin` with the exact original title and no status
filter, then an unfiltered `list-runbooks` if no candidate is found. Exhaust
`nextOffset` using the original query and status scope; do not confuse one chat
page with a complete search. Record each query, offset, result count and final
pagination marker. Completeness describes that API's current-user scope only.

If listings find nothing or contradict direct retrieval, inspect the same
environment in the FA UI under the original user. Use the Run Books/Journeys
pages and relevant assignment notifications. Open a candidate and retain its
observed journey/task IDs for Core verification; never construct IDs by guessing.
Do not click Done, Not Applicable, Import File, or other configuration actions.
Normal navigation may mark a notification read. If sign-in is needed, open it
normally and tell the user to complete it. If UI access is unavailable, record
the actual limitation and continue independent diagnostic work.

## 4. Classify the combined evidence

| Evidence | Recovery decision |
| --- | --- |
| Any candidate found by ID, listing, UI or notification | Stop creation; verify identity and the complete plan, then reconcile the existing binding. Positive evidence overrides all empty searches. |
| No positive evidence, and original transport trace proves the request was never sent | Use the parent recovery policy's audited pending-state repair after the required checks. |
| No positive evidence, but the original outcome is uncertain | Keep `unknown`; explain search visibility limits and unavailable checks. Offer wait/investigate or one explicit retry with remaining duplicate risk. |

An all-status, fully paginated empty search is not a statement that no Run Book
exists. UI absence is also inconclusive. Neither grants retry authority.

For a verified match, use the parent policy's `verified_existing` binding mode.
Core `dashboard --journey-id` selects the Data Loader run ID and supplies a fresh
dashboard; the audited local helper then restores project `active` with the
verified ID and target. Preserve the original failure in its recovery audit.
This is reconciliation of the existing request and requires no creation retry.
Do not use this path for a UI-only candidate whose ID, owner or task plan cannot
be verified. Never mark `active` by an unaudited manual edit.

## Evidence and live verification

Persist sanitized receipts under the selected project's Run Book diagnostic
artifacts and register them. Include time, target/principal verification, ID
provenance, task-plan comparison, search scope/pagination, UI outcome, conflicts,
and the next action. Keep tokens, OAuth callback URLs, credentials, session URLs,
and unrelated personal data out of receipts. Bind receipts by hash in the parent
policy's recovery assessment; it rejects any positive candidate evidence.
