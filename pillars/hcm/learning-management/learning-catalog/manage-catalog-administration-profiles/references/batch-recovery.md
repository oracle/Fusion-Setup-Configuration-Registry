# Historical file-based dataset approval and recovery

> Historical reconciliation reference only. These executors are retired. Do not
> reuse saved approvals or follow the commands below. Current loads use the
> [same-process session route](../../references/session-import.md). Reconcile any
> prior uncertain attempt before starting a separately approved new session.

Preparation is not permission. The orchestrator retains the actual approving
message/reference alongside its test manifest, then supplies the exact preview
SHA and explicit approval to `cap_create_submission`. Shared same-request
auto-approval applies only to the identified load; a historical plan does not
authorize submission. Never fabricate user consent from a successful test.
Use `--authorization-ref` for the retained sanitized approval message or test
manifest. The audit binds its path and SHA; this reference records actual
authorization, not a replacement for the shared approval or a truth verifier.
Keep that evidence immutable and pass the same reference when resuming.

The shared Task Hook approval binds all rows, environment, Run Book, inputs and
ZIP hash. `cap-retained-approval.json` preserves the verified envelope after the
shared working files retire. It is audit evidence, not an alternate executor.
Before dispatch the original preview, ZIP, project binding, configuration and
shared envelope are checked. Changed context fails closed without rewriting old
artifacts. An existing intact approval envelope with no attempt can be reused;
`approve_upload=True` must still represent actual authorization, not inferred
permission. No additional user question is needed for an unchanged approved load.

An exclusive, fsynced target+ZIP attempt record is created before entering the
shared uploader. A receipt or attempt prevents another submission even if two
sessions race or a preview is copied/reissued. Missing/corrupt receipts and old
attempts are not evidence of no effect. Never remove them to retry.

| Evidence | Permitted next action |
|---|---|
| Prepared and approved, no attempt | Reverify immutable context and shared envelope; submit the still-authorized load. |
| Attempt, no reliable result | Report uncertain; inspect supported read-only evidence. Do not upload or initiate again. |
| Upload error or auth rejection | Stop; preserve available content ID and stage. No automatic retry. |
| Content ID known, initiation not established | Keep uploaded object. This public shared uploader does not expose a resume-from-content-ID interface; report recovery dependency, do not use a private REST call. |
| Request ID retained | Use supported shared results lookup, followed by CAP readback; never resubmit. |
| Terminal partial failure | Preserve successful profiles. Only an explicitly requested corrected subset can get fresh validation/artifact approval. |
| Terminal success | Verify every expected root and processing state; loader success is not processing or access proof. |

The public shared uploader has no supported stage-journal callbacks. CAP records
intent before that call and sanitized results/errors afterward; it cannot
durably distinguish a process crash between upload and initiation. Such crashes
remain uncertain and blocked from retry. This is conservative recovery, not an
exactly-once server guarantee. Do not copy shared transport to add instrumentation.

Existing schemaVersion 1 independent-load manifests/receipts remain unchanged.
New schemaVersion 2 evidence is not valid input to old single-root validators.
Code rollback must preserve all attempts, approvals, immutable artifacts and
receipts; it does not reverse Fusion changes or authorize replay.
