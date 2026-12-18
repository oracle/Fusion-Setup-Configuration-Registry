# Submit and monitor SRC ESS

After the WCC download matches the approved ZIP hash, use core ESS with the
standard Fusion OAuth scope. The fixed [job contract](../../examples/ess-contract.json)
selects `FscmEss`, product `FUN`, and `CreateWorkflowRules`. Its three ordered
STRING arguments are upload ID, workflow ID and comments.

1. Checkpoint pending dispatch before submitting. Submit once with
   `POST /ess/rest/scheduler/v1/requests`. Persist the accepted request ID before
   another call. A lost response or absent ID requires reconciliation.
2. Send `record-submission` to the [SRC service](../src-upload-contract.md)
   with the upload ID, accepted request ID and strong ETag from `complete-upload`.
   Preserve the original decoded ETag including its quotes. Require matching
   IDs on HTTP 200. Preserve the ESS ID and failure status on 412, 428, or
   readback failure. Never submit ESS again to repair metadata.
3. Read the same ESS request using `GET /ess/rest/scheduler/v1/requests/{requestId}`.
   On delay, resume with `scripts/ess_status.py --request-id <id>
   --environment <environment> --submission-evidence <checkpoint.json>`.
   Keep the same profile and optional subject context. Use a fresh project
   run directory for durable monitoring. Terminal ESS success completes the
   deployment within the ESS completion scope.

On failure retain structured status, cause, phase, error type and ECID when
available. Saved evidence and console output exclude raw ESS bodies and
free-form errors. See
[recovery guidance](../run-recovery.md) and [completion reporting](completion-verification.md).
