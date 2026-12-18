# Multiple Course creates, updates or activations with one approval

Use this route automatically when a user requests multiple Course creates, field
updates or activations through chat, a table or a workbook. Collect every required business value before
one combined preview and approval. Keep the existing Draft/Public creation
contract, per-Course access, CAP, references, exact-title/custom-number guards,
field/default checks and eligible SPL/Event checks. Do not silently omit an
unready Course or start one approval session per Course. Keep creates, scalar
updates and activations in separate batches; do not combine creation and activation.
Correct blockers or get an explicit revision of the requested scope before preparing the full batch.
The adapter supports 1–100 Courses per combined load. For larger requests,
disclose this adapter limit and resolve scope; never silently reduce the count
or split the request into additional approvals.

## Prepare all requested creates

Normalize one retained request and current evidence file per Course under the
selected project. Omit numbers for Fusion generation or keep supplied numbers;
all titles, row IDs, supplied numbers and CourseImportKey values must be unique
within the batch. One existing activity cannot be added to two new parents.
A batch supports parent-only creates and currently qualified combined creates
with existing activities. It does not enable unsupported fields, new activity
creation, activation or maintenance in the creation load. Resolve separately
owned prerequisites through their declared workflows before this creation preview.

Each member keeps its own qualified parent/activity mapping and business checks.
The deployed registered sections must agree. With the declared Core live schema,
call `course_workbook.stage_batch(members, live_schema)` where each member is
`{"request": request, "evidence": evidence}`. The private input workbook contains
all parent rows and any activities linked to their own CourseImportKey. Optional
column unions use blank cells as omissions, never explicit clearing. Core owns
execution DAT/ZIP serialization and submission.

Retain one project-local manifest listing every original request/evidence pair:

```json
[
  {"requestPath":"artifacts/.../course-1-request.json","evidencePath":"artifacts/.../course-1-evidence.json"},
  {"requestPath":"artifacts/.../course-2-request.json","evidencePath":"artifacts/.../course-2-evidence.json"}
]
```

Use actual project-relative paths, not these placeholders. The manifest is an
input index, never an approval file. Do not retain populated workbooks, captures,
Core preview IDs, approval commands or execution bytes in project artifacts.
For a local no-write check, call `course_create_batch.layout(members)`; it checks
all row preparations without opening Core or writing a source. Complete final
access, business and captured-input checks still run in the live session.

## Prepare existing Course updates or activations

Use the same manifest, `course_workbook.stage_batch` and runner for 1–100
distinct existing Courses. Each member must be a supported scalar `update` or
`activate`; all members share the same operation, target, principal, task and Run Book.
Require exact Course numbers and independent original snapshots, permission/CAP,
field-impact or activation readiness, mapping and effective-date checks per item.
Repeated target numbers or IDs block. No-change members require an explicit scope
revision; never silently omit them or exit because only the first member is unchanged.
Sparse column unions preserve omissions, and every row retains its own effectiveOf.
Show each existing single-item business summary (including before/after values,
CAP/access effects or activation learner readiness) with the combined summary.
One unchanged Core preview and one approval cover the complete listed batch.
No new child operations or Direct REST exceptions are enabled.

Creation receipts retain batch-context version 1. Updates/activations use version 2,
which binds a homogeneous operation and every request fingerprint to the shared
receipt. Historical receipts never authorize maintenance. The same shared monitor
retains aggregate counts and each member's original baseline for separate readback.
A partial or uncertain batch requires reconciliation; never replay all rows.

## One retained Core session

Follow [the live-session workflow](session-workflow.md), replacing the one-item
`--request` and `--evidence` arguments with `--batch-manifest <manifest>`:

```text
python3 course_session_runner.py --batch-manifest <manifest> --source <private-workbook> --staged-source --task-context <selected-task-context> --properties <configured-properties> --run-config <selected-run-config> --sequence <selected-task-sequence> --checkpoint <project>/state/manage-courses/batches/<new-attempt>.json
```

Omit `--staged-source` for user-supplied input. The runner validates the complete
Core capture first: every section, row, action, value and parent link. It then
projects each exact member into the existing Course final validation and Task
Hook checks. Missing, extra, changed or mislinked rows block the entire preview.
All member findings must pass; aggregate readiness never replaces per-item checks.

Show the complete `course_batch_summary` and Core's **one unchanged validation
Markdown**. Obtain one explicit approval for the entire listed operation.
Send one current-session approval command; never send approval in a per-item loop.
Known changes require cancellation, a fresh combined preview and fresh approval.
Evidence expiry checks do not renew observations or refresh unchanged metadata.
For creation, disclose the [conditional search-index follow-up](search-and-indexing.md)
under the Learning combined-approval policy. All members share one index plan and
receipt-bound authorization. Check every Course independently, skip ingestion if
all are searchable, and submit at most one qualified global ingest for the load.
Maintenance batches retain their existing follow-up scope.

Before the only possible write, reserve the batch journal and every stable row
attempt. A project session lock prevents concurrent batch dispatch. Existing row
attempts block replay even under a new batch checkpoint. Persist one accepted
receipt and **all** per-item submission records in the batch journal before
updating individual row journals. If updating a row journal is interrupted,
`restore_rows` repairs it locally from the retained receipt; it never creates or
resubmits. Unknown acceptance or an incomplete journal requires reconciliation.

## One shared monitor, separate results

Return Core's initiation report immediately. Announce 30-second checks, a
30-minute limit and the stop option, then run:

```text
python3 course_batch_monitor.py --project <project> --batch-manifest <original-manifest> --checkpoint <accepted-batch-checkpoint> --task-context <selected-task-context> --properties <configured-properties> --run-config <selected-run-config> --monitor
```

Honor submit-only. The batch monitor reuses Course timing, stop, diagnostics and
resume rules below, reads the shared Core receipt once per polling cycle, and
retains every member's receipt-bound load observation in `loads`. Never rewrite
aggregate object/line counts as one-object success. `--check-once` performs only
one read; `--resume` opens another bounded read-only window on the same receipt.
Stopping monitoring does not cancel Fusion and triggers no readback or new reads.

After terminal processing use `course_readback.collect/assess` for each member
with its original facts, `accepted.submissions[index]`, matching `loads[index]`
and fresh read authorization. Recover generated IDs/numbers through the existing
parent/child identity route and compare approved fields and complete membership.
A clean aggregate load is not proof that each Course is correct. A diagnosed
terminal partial batch permits independent readback only; it never certifies a
row from aggregate status alone. Retain verified items, unresolved rows and raw
load status separately, with nonzero overall status for unresolved outcomes.
`course_create_batch.summarize` binds individual reports to their submissions.
Never replay the whole batch; missing members need reconciliation before new
intent and approval. Target live acceptance of multi-Course imports is separate
from local mocked validation.

## Existing queues

`course_session_batch` routes pending creates to `join_combined_creation_session`
and field updates/activations to `join_combined_maintenance_session`. Neither may
be dispatched through its individual `attempt` function. Associations retain
separate sessions. Historical accepted/uncertain rows resume their own receipt;
old receipts never authorize a new batch. The retired `course_batch` interface
cannot submit. Do not use either historical interface to split new create, update or activation batches.

## Automatic monitoring

For a single Course or maintenance load, after accepted initiation, show the Core initiation report, announce the
30-second checks, 30-minute limit and stop option, then start `course_monitor`
on that receipt. Honor an explicit submit-only request. A standalone status
request selects one check and does not start a new loop.

Run `scripts/course_monitor.py` with `--project`, `--request`, `--checkpoint`,
`--task-context`, `--properties`, `--run-config`, and exactly one of `--monitor`
(initial automatic loop), `--check-once` (standalone status) or `--resume`
(new bounded window on the same receipt). The accepted
submission must already be in the checkpoint. Unknown acceptance needs
reconciliation, not a guessed request ID.

The adapter calls Core `get_data_load_info` with complete diagnostics, including
read failures and all line/object counts. A status label alone cannot establish
success. It retains bound data-set identity/counts without raw sensitive payloads.
Independent `course_readback` comparisons establish business verification separately.
When Core explicitly returns a null post-processing status, pass `--evidence` with
the original preapproval evidence. Only an exact Course registration, fresh at
validation time, that explicitly declared post processing disabled can establish
that stage as not applicable. A missing field, unknown/enabled registration,
running/error stage, incomplete diagnostics or mismatched counts still blocks.
The adapter records this dependency separately and preserves the null status;
it never refreshes the registration or converts an unknown result to success.

Wait 30 seconds before the first check and between completed checks. The initial
window starts at accepted initiation; each explicit resume opens at most a
30-minute window on the same receipt. An attached lock
prevents competing monitors. SIGINT/SIGTERM or stop ends monitoring and preserves
the checkpoint without cancelling Fusion. No further reads or business readback
follow a stop, including after an in-flight read. Resume cannot initiate a load.

At timeout/interruption report target, operation, row, request/content IDs, last
status/counts, elapsed time and the same-receipt next-check command. Distinguish
missing diagnostics from Fusion processing failure. Persistence failures stop
dispatch. Never retry a write because monitoring or verification failed.
