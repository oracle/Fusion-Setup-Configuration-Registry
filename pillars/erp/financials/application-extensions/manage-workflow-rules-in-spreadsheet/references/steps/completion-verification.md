# Report the ESS outcome

Part of the [shared SRC skill](../../SKILL.md). This is the completion boundary
for both manual-template and SOP-assisted flows. Follow the
[review and confirmation contract](workbook-review.md).

**Inputs:** Selected environment/workflow, approved ZIP identity, verified upload
and attachment evidence, accepted ESS request ID and full Scheduler status.

**Outputs:** Durable submission/terminal status, a concise user result, and the
same-request monitoring path for a delayed or interrupted job.

## User-facing completion message

Always finish with a self-contained result in chat; a checkpoint link or raw
adapter JSON alone is insufficient. Lead with the actual outcome in plain
language and name the workflow and environment. For terminal ESS success,
include a compact summary covering:

- Workflow display name/code, environment name and sanitized origin.
- Complete replacement scope and the reviewed policy's key routing decisions.
- Verified package/attachment and matching downloaded hash, when performed.
- ESS process name, request ID, final state and completion time with timezone
  when available; retain the upload ID as a useful correlation reference.
- Clickable links to the accepted workbook and final evidence.
- Whether any user action remains. State that ESS processing completes this
  delivery, and distinguish any transaction testing actually performed from
  testing not run. Do not claim runtime approval routing was tested from ESS
  success alone.

Use the final same-request monitoring result when an intermediate snapshot was
later superseded. For submitted, failed, partial or timed-out outcomes, use the
same clear structure with last confirmed stage/state, preserved IDs, the concrete
blocker and next action instead of a success heading. Avoid recounting recovered
attempts or implementation changes unless they affect the user's result.

Example structure (populate only from this run's evidence):

> Invoice Approval processing completed successfully in <environment>.
>
> The reviewed complete rule configuration was uploaded and its attachment
> verified. Create Workflow Rules request <request-id> finished as SUCCEEDED
> at <completion-time and timezone>.
>
> Policy summary: <scope, thresholds, recipients and sequence>.
>
> Reviewed workbook: <link>. Final evidence: <link>.
> No further action is required for this upload-and-ESS delivery.
> Invoice transaction testing: <actual status>.

## Outcome handling

- **Completed successfully:** Scheduler establishes terminal ESS success.
  Report that the ESS job completed successfully for the selected workflow and
  target; include its request ID. This completes the requested flow.
- **Submitted / still running:** the initial short check has no terminal result.
  Tell the user the job is submitted and monitoring continues. Retain its request
  ID and last known state. Never label acceptance alone as terminal success.
- **Failed / cancelled:** retain the request ID and available full status,
  error/log output and diagnostic evidence. Report the outcome and safe next
  action; a corrected submission requires reconciliation and fresh approval.
- **Monitoring timeout / interruption:** preserve the request and last status.
  Continue through the existing read-only status route, never a new submission.

`ess_outcome.py` supplies the common outcome projection. Submission and resumed
monitoring check briefly first (up to ten seconds), emit submitted progress if
delayed and continue bounded monitoring of the same request (up to 300 seconds
by default on submission). Progress is checkpointed and emitted on stderr;
stdout remains the final structured result. The assistant relays the concise
submitted message promptly when that progress event arrives, then continues
monitoring. Do not create a recurring automation implicitly.

On timeout, resume under the active workflow using:

```text
python3 -B pillars/erp/financials/application-extensions/manage-workflow-rules-in-spreadsheet/scripts/ess_status.py --environment <target> --request-id <existing-id> --wait-seconds 300 --properties <selected-profile> --submission-evidence <saved-submission-or-checkpoint.json> --run-directory <project>/state/runs/<fresh-monitor-run>
```

This route reads only and persists fresh monitoring evidence. If the saved submission includes subject context, preserve it with
`--expected-subject <same-subject-context>`; this label is not identity verification.
Use core OAuth with the configured scope; no UserInfo call is required. Verify the request
against the saved submission context, including target, workflow, upload and ZIP.
A bare request number from another run is not a replacement for that context.
Use `--dry-run` to preview without authentication, network or artifact writes.
Full Scheduler status retains available error output; do not invent a log
download endpoint if the selected contract does not expose one. Preserve
redaction and access controls when registering diagnostics.

If a later status read fails, retain the last observed state, full status payload,
elapsed wait and submission context in the returned failure result. A checkpoint
failure is reported separately as `artifact_persistence` with a nonzero exit;
it must not discard a known terminal ESS outcome or trigger a new submission.
An initial checkpoint failure stops before authentication or polling. Preserve
the structured result for local evidence repair without replaying remote work.

Upload-row request/job metadata remains correlation evidence. If its update
failed after ESS acceptance, preserve the accepted ID, report the correlation
issue and monitor that same request. Reconcile the metadata separately without
resubmitting or changing the terminal ESS outcome.

No upload-activation reconciliation, persisted-rule comparison, BPM/FARE
application readback or business transaction testing is a completion gate.
Do not continue into those stages or describe ESS completion as verified business
routing. Rule replacement and persistence remain the existing ESS job's job.

Register the scoped result using [persistence and recovery](persistence-and-recovery.md).
