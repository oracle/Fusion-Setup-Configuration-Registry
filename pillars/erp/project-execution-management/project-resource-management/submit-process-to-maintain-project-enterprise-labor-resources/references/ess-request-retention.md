# Submit once and retain the accepted ESS request

Mandatory execution mapping for Submit Process to Maintain Project Enterprise Labor Resources.
The Core owner validates the version-1.0 `approved_submission` envelope, target,
exact payload digest and explicit execution approval before this mapping.

Call the owning area's `scripts/ess_submission.py::submit_approved_once` with
that unchanged envelope, Core-selected properties and the opaque Core access
token in memory. The mapping validates this task's shipping
[submission contract](submission-contract.json) and invokes the supported public
Core `submit_job_request` Python service exactly once. Core explicitly documents
direct Python calls in its module contract; no private Core function is used.
The mapping implements no authentication, HTTP, polling or retry framework.

Never invoke the Core submission CLI, including `--submit-only`: its outer
authentication handler can repeat a POST after a 401/403. A submission exception,
missing positive request ID, or ambiguous outcome is a reconciliation hold with
`retry_permitted=False`. Refreshing credentials does not authorize another POST.
Reconcile the selected target before a separately approved new attempt.

Persist the sanitized accepted receipt and selected target through the project
artifact owner before any status read. A receipt persistence failure is a hold,
not permission to resubmit. Only then use Core's public existing-ID interface:

```text
python3 core/fusion-api/ess-job-submitter/scripts/ess_job_submitter.py --properties PROPERTIES --request-id ACCEPTED_REQUEST_ID --wait-seconds WAIT_SECONDS --poll-interval POLL_INTERVAL
```

All values come from the validated envelope and retained receipt. Tracking must
contain no payload, payload file, job-definition submission arguments or other
submission route. A polling 401/403 may refresh and read the same ID once, never
submit again. Preserve the receipt after refresh failure, timeout or lost output.
Offline regressions exercise the real Core submission and tracking control flow
with synthetic authentication/configuration and external HTTP. They do not
establish live Fusion execution, live approval or tenant readback.
