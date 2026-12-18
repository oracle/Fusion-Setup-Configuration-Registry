# Resumable Classroom + Location creation

Use `scripts/classroom_workflow.py` for an ordinary classroom whose user-selected
dependency is a new reusable HCM Location. It orchestrates existing services;
Data Loader and Task Hook remain the only mutation and approval route. Use the
general task workflow for bulk roots or advanced child/EFF changes.

## Entry and retained input

Complete the existing early prerequisite and actual template-delivery checks.
Retain the guided answers; do not request them again. The private request JSON
has `classroom` and `location` objects using resolved loader attribute names.
`classroom` contains the supplied `classroomTitle`, `classroomDescription`, optional
`classroomCapacity`, `contactPersonId` and `trainingSupplierId`. Do not invent
identity, Owner or Status. `location` carries resolved Location attributes,
including name, code, reference-data Set, effective start date, country and the
country-specific required address values. Put the selected contact person number
in `references.contactPersonNumber` for fresh visibility checks; it is not a loader
column. Reference choices and date/Set decisions remain owned by existing intake.

Initialize once, using the actual working Python interpreter. All paths below are
placeholders for the selected project and environment, never default to another pod:

```text
<python> scripts/classroom_workflow.py --run-dir <project>/artifacts/<run> init
  --project <project> --properties <selected-properties> --token-cache <local-cache>
  --environment <environment-name> --target <verified-server-url> --timezone <session-IANA-zone>
  --request <retained-request.json> --context <foundation-context.json>
  --assessment <foundation-assessment.json> --delivery <actual-template-delivery.json>
  --evidence-root <sanitized-provider-evidence>
```

The runner pins environment, runtime, verified principal and active Run Book.
It copies only hash-verified referenced evidence into its shared evidence directory.
It never copies authentication properties or token content. Resume with the same
interpreter and cache path after login renewal; changing the target or Run Book
requires reconciliation rather than replay.

The October 6 DFF and template-delivery behavior is retained. New DFF-aware
receipt reuse and automatic DFF/value-set refresh are deferred. Expired DFF
evidence returns `refresh_existing_dff_evidence` for the existing provider workflow.
When the original assessment binding changes, `redeliver_existing_template` asks
the controller to present the existing populated workbook again, then run
`record-delivery --context <context> --assessment <assessment> --workbook <xlsx>
--message-ref <actual-delivery-reference>`. Do not ask for the business fields again,
fabricate delivery, or use the receipt as permission to skip required DFF checks.

## Prepare and approve the Location

Use Manage Locations' declared country-layout, Set, identity and address resolvers.
Evaluate its ordered task rules; supply their actual `ruleResults` JSON array:

```text
<python> scripts/classroom_workflow.py --run-dir <run> prepare --kind location --rules <location-rule-results.json>
```

This plans the conditional `PER_MANAGE_LOCATIONS` dependency through the existing
exact-name validator and canonical generator, before Task Hook. It preserves the
active server Run Book binding and original classroom. The source helper removes
only all-blank columns and empty children, preserves zero/false, and checks every
DAT line against 4,000 characters. Populated children/EFF data requires its owning
workflow, never silent deletion. An explicit `--source` is also supported.

Show the exact prepared ZIP, values, defaults and native validation report. Only
after the user's later exact-artifact approval invoke:

```text
<python> scripts/classroom_workflow.py --run-dir <run> submit --kind location --approve-sha256 <approved-digest>
```

`--approve-sha256` is an internal execution flag, not consent by itself. Submission
uses only the frozen preflight, ZIP and Task Hook preview. It never reopens the
source or repeats provider/task validation after approval. A new source requires
new preparation and approval. `--submit-only` returns after the accepted initiation.

## Monitor, verify and continue

For end-to-end creation, submission automatically invokes the existing Core status
helper every 30 seconds for up to 30 minutes. Emit its initiation report unchanged
before separate status reports. `resume --once` checks once; `resume --interval 30
--timeout 1800` continues the same recorded request. A timeout preserves progress
and request IDs. Stopping monitoring never cancels or resubmits a Fusion job.

Successful processing is followed by provider identity/MAIN-address readback and
independent Learning `locationsLov` verification. If either read API has not exposed
the new Location yet, retry only those read-only checks at the selected interval
until the existing bounded timeout; then retain the succeeded load and resume from
readback without querying Data Loader status again. Do not submit Classroom until
the Location, MAIN address, and Learning LOV identity are verified. Failed, warning
or uncertain Location outcomes prevent Classroom submission. No automatic retries
of POST occur.

After Location verification the runner builds the preserved Classroom source with
that exact Location ID and continues its current foundation and reference checks.
It refreshes only expired/affected observations. Unsupported configuration or a
new selection returns a named next action; use existing provider CLIs, not a
project-local executable script. Actual user choices and template delivery remain
required. The ordinary checked path prepares the classroom's immutable ZIP and
Task Hook preview, then stops for its separate exact-artifact approval. Submit it
with `--kind classroom`; terminal success still requires Classroom readback.

## Durable state and recovery

Keep one `checkpoint.json`, append-only `events.jsonl`, shared sanitized `evidence/`,
and immutable artifacts/approvals/status/results under `artifacts/location` and
`artifacts/classroom`. Do not create a new run or provider evidence copy merely for
login renewal or polling. Keep these private artifacts out of source control.

An OS lock excludes concurrent submissions. `submitting` is persisted before the
network call, so a crash or ambiguous response requires reconciliation. A known
Content ID can be queried through Core's supported status lookup. Without an
identity, reconcile the original submission through the owning workflow; never
clear the checkpoint and replay. Preserve partial success and native diagnostics.
