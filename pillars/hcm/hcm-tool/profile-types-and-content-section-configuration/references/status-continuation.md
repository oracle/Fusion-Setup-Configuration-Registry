# Interactive Export and Import Status Continuation

Use this reference after an accepted configuration import or data-load
submission by any HCM Tool `profile-*` or `talent-profile-*` skill, including
child tasks. It also covers explicit checks of existing jobs and continuation
of the existing export workflow. It never creates or resubmits a job.

## Automatic monitoring after submission

A normal implementation/import request includes one automatic monitoring window
after the approved submission is accepted. Do not ask the user to say “poll”,
“check results” or approve monitoring separately. Preserve this default across
package approval, while honoring a later explicit “submit only”, “do not wait”
or “stop”. This supersedes older pillar instructions that require a separate
monitoring request or stop the entire workflow at accepted initiation.

Return Core's unchanged initiation receipt, then announce:

> I’ll check this import every 30 seconds for up to 30 minutes. You can say
> “stop” at any time; that stops monitoring while the Fusion job continues.

Use the actual duration/interval if the user chose different finite values or
the approved operation has a stricter bound. Core's upload operation still ends
at accepted initiation. The pillar selects separate, existing Core status
operations for the same recorded request; it does not change Core code, invent
CLI flags, or extend submission approval to another mutation.

- **Default after accepted submission:** start one 1800-second window and check
  every 30 seconds. Take an immediate first snapshot, then wait 30 seconds
  between completed pending snapshots. No overlapping calls or catch-up bursts.
- **Explicit submission only:** return Core's receipt and stop without a status
  query. Accepted means submitted, not successfully imported.
- **Explicit check of an existing job outside an active window:** take one
  snapshot and stop. A one-shot status request does not start a new window.
- **Explicit follow-through or a further bounded window:** retain that instruction
  across approval and use the requested finite bound, otherwise 1800 seconds and
  30 seconds. Do not require the user to restate an existing instruction.

Start one elapsed-time clock before the first status operation. Keep the same
deadline through pending results and Core's permitted authentication recovery.
Use only the existing single-snapshot helper below; it has no polling flag.
Repeat only recognized pending/not-yet-available results for that same request.
Stop on terminal success/failure, a lookup error or ambiguous status, user stop,
or the deadline. Never begin a snapshot at or after the deadline or reset the
clock after authentication. If an in-flight call finishes late, report actual
elapsed time and make no further call.

Use interruptible waits no longer than 30 seconds, shortened to the remaining
window. Check for user stop before each call and after each wait, and report
progress at least every 60 seconds. On stop, finish any in-flight read, make no
further poll and report the last known status; do not cancel the Fusion job.
Do not create a scheduled/background poll, retry an uncertain submission, or
start an export or saved-settings readback without its existing authorization.
For multi-task work, bind each accepted load to its own request and deadline;
never resubmit a completed or pending load while checking another. A stop ends
active local monitoring; clarify subsequent unsubmitted work only if needed.
Monitoring applies only to the accepted request and grants no authority for
additional submissions or a multi-load approval.

## Offer a next step

Report the operation, environment, last observed status, actual wait threshold,
and last-check time. Keep TaskCode and ProcessId in internal export/native-adapter
evidence unless requested; retain Core Data Loader's own identifier and output rules for its
reports. Distinguish measured polling duration from export generation and file
transfer time; do not infer when a job finished between checks.

For a timed-out export, ask in plain language:

> The template download hasn't completed within the five-minute wait. Would you
> like me to check its status now, poll the same process for up to another five
> minutes, or leave it for later? These options check the existing request.

Use the actual operation and configured duration, not this example's wording,
when they differ. Offer these choices through the host's question UI when
available, otherwise ask in chat:

- **Check status now (recommended):** one immediate status/result lookup.
- **Poll for another bounded window:** use the recorded adapter's bounded
  polling or the Core status-operation orchestration above; state the
  duration before the user chooses it.
- **Check later:** stop local monitoring without cancelling the Fusion job,
  creating a reminder, or scheduling background polling. Explain that the user
  can later say "Check the Profile Types export/import status."

Ask once, then wait. A contextual "yes" or "check again" means one immediate
check; it does not authorize another full window. Reuse known identifiers and
earlier answers. Each exhausted window requires another user choice. An absent
answer, "later", or a declined check makes no external call. Stop early on a
terminal result or error; never loop indefinitely or reinterpret "retry" as
permission to recreate the export/import.

For Core Data Loader, preserve each helper's Markdown unchanged as transport
evidence. Separately explain this pillar's business outcome and next step;
never use a raw `Succeeded` heading to imply the section was created before
inspecting the detailed FSM result. The default post-submission window or an
explicit follow-through request needs no separate status approval within its
first window. At its deadline, offer
the three choices above and wait; the original request does not authorize an
implicit extra window. After a standalone one-shot check outside an active
window, offer the same choices if still pending. If no wait occurred, say "still in progress/not available",
not that a threshold expired.

## Resume the recorded route

Before calling an existing monitor, resolve the original project, environment,
operation/mode, adapter and identifier from execution evidence. Revalidate the
configured environment against that binding and ensure any ZIP/log destination
is safe and will not overwrite an existing file. If the environment changed,
the identifier is missing, or several jobs/routes are plausible, ask only for
the missing selection and stop before calling Fusion. Numeric identifiers do
not identify their resource type. A status choice is not upload/import approval.

| Recorded operation | Existing monitor | Immediate / additional window |
| --- | --- | --- |
| Profile Types or Content Subscribers template/data export | `shared/setup-export/task-level-export/scripts/get_setup_task_csv_export_result.py` with recorded `--task-code`, `--process-id`, `--output`, `--log-output`, and the managed token cache; retain `--template-only` only for an original template export | `--wait-seconds 0`; on explicit bounded-poll choice, `--wait-seconds 300 --poll-interval 10` unless the reviewed operation specifies another supported bound |
| Core Data Loader initiation with a returned RequestId or UCM Content ID | Route through `core/data-loader/SKILL.md`; from its folder run `python3 scripts/get_data_load_info.py <recorded-request-id-or-ucm-content-id> --status-only` | Each invocation is one snapshot; an accepted submission selects the default 1800-second/30-second window unless the user opted out; an explicit further window uses its chosen finite bound. The helper resolves data sets, errors and applicable FSM ProcessLogs. |
| Proven prior Core-authorized native task-level import adapter submission | Continue only that recorded adapter through `shared/setup-import/task-level-import/scripts/get_setup_task_csv_import_result.py` with recorded `--task-code`, `--process-id`, safe `--output` and managed token cache | `--wait-seconds 0`; on explicit bounded-poll choice, `--wait-seconds 180 --poll-interval 10` unless the recorded contract specifies another supported bound |

The native-import row is compatibility continuation, not permission to select
a new import route or bypass Core Data Loader. Read the selected shared/core
skill before execution. Do not pass `--project-id` to either result helper;
their destinations are supplied through the supported output arguments.
Never use an export ProcessId as a Data Loader RequestId, pass an import ID to
the export monitor, rerun a creation wrapper, re-upload a ZIP, repeat Task Hook
validation, or use browser/direct REST alternatives to perform this check.

## Interpret and hand off the result

- **Still running or not yet available:** retain the last status. Within the
  active default or explicitly requested window, continue the same request only
  while time remains; otherwise stop and offer the supported choices. Do not label "no
  result yet" as failure or absence. An unrecognized/ambiguous status or a
  status-lookup error is not a pending result: stop and explain the uncertainty.
- **Export complete:** retrieve FileContent through the existing helper,
  validate integrity, task marker and template-only shape where applicable,
  record SHA-256 and link the unchanged ZIP. A completion flag or exit zero
  without a success status must be disclosed as such, not promoted to success.
  The ZIP may be reused only after the existing native-template source gates
  pass, including same-environment provenance and the required package shape;
  reuse does not resolve the unknown process status or authorize an import.
- **Import status:** let the recorded monitoring workflow retrieve its status,
  errors and applicable ProcessLog; keep Core Data Loader Markdown verbatim.
  For FSM loads, read every applicable downloaded FSM log before classifying the requested
  creation, even when aggregate status is `Succeeded`, error count is zero or
  the helper exits zero. Check warnings, skipped rows, missing-parent messages,
  processed-object counts and partial results against the approved nonempty
  section scope. Skipped required rows, a missing parent, or zero objects
  processed for that creation mean the requested creation **failed**, not
  succeeded; preserve any partial successes and give the relevant diagnostic
  with a safe log link. Benign warnings need explanation, not automatic failure.
  If the applicable detailed log cannot be retrieved or read, report the
  aggregate status separately and the business outcome as **unverified**.
  Do not infer successful creation from submission, an aggregate label, or a
  download alone. Diagnostic reading never authorizes repair or resubmission.
- **Failed:** report the returned failure and available log, preserve partial
  progress, and stop. Reading diagnostics does not authorize resubmission.
- **Configuration readback:** even a successful detailed import result does not
  prove the approved section values persisted. Carry forward an earlier
  explicit verification request without asking it again. Use the declared
  GET-only diagnostic only for its supported fields. For saved properties,
  active state, subscriber assignments or synchronization, select
  [FSM saved-settings readback](fsm-saved-settings-readback.md) and obtain its
  separate exact current-data export approval. If verification was not requested,
  state the remaining coverage and finish without an optional follow-up
  question. Do not start a dependent model
  section based on an import status alone.

Preserve safe export/native-adapter continuation evidence under the selected
project's declared run/artifact paths, including the original process binding,
check time, last status, elapsed wait, and next action. Preserve the creation
reservation; never delete or reset it. For Core Data Loader monitoring, retain
its unchanged status receipt and prescribed diagnostics. For post-import item
counts and existing-record outcomes, apply the pillar's
[FSM results policy](fsm-existing-record-policy.md#after-import): inspect native
results reports through its declared read-only route when available. Report
missing action counts as not reported, and never treat already-processed
business objects as ignored duplicate rows. Never retain secrets in reports.

## Local FSM outcome check

After Core downloads the ProcessLog, run the local deterministic inspector;
it performs no network requests and does not edit the log:

```text
python3 scripts/inspect_fsm_import_outcome.py \
  --process-log <downloaded.log> --aggregate-status <reported-status> \
  --expected-sections <approved-section-count>
```

If no log is available, omit `--process-log`; do not supply an empty or invented
success log. Output distinguishes `import_succeeded`, `failed`,
`partial_failure`, `pending` and `unverified`, and keeps saved-state/section
verification false. A positive detailed import result is not an exact-section
readback. Use the inspector's diagnostic outcome before the unchanged Core
report; never suppress a failure because Core exited zero. Nonzero results
stop successful-import provenance and dependent model work. A pending result
may continue only within the already authorized monitoring window.
