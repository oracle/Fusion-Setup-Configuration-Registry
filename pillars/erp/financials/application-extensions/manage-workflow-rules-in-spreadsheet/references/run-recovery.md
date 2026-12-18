# Reconcile a partial SRC deployment

Use the saved project checkpoint for the same environment, workflow and archive
hash. Preserve the exact approved ZIP and every returned ID. Failure bodies
identify partial work and may report a successful intermediate BOSS status.
An attachment ID alone does not establish verification.

- For preparation, transfer or completion errors, reconcile with the recorded
  workflow, upload, Document, WCC and attachment references. A timeout or
  malformed response can follow an upstream write. The route does not
  automatically repeat preparation, completion or WCC upload.
- If there is an accepted ESS request ID, track it using
  [the ESS monitoring command](steps/ess-submission.md). Do not repeat submission
  to repair a 412, 428 or other recording failure. The current SRC phase contract
  has no read-only ETag refresh or metadata reconciliation endpoint. Preserve the
  original ETag and reconcile the existing upload and request through the owning
  service. An unknown ESS dispatch requires reconciliation before another write.
- If a failed upload is identified and no pending or successful ESS work needs
  preservation, preview the separate `invalidate-upload` phase. Reconcile the
  original dispatch and obtain approval for that exact status change. The service
  checks state and version before marking `ORA_FUN_ERROR`.
- For terminal ESS failure, retain the outcome and authorized diagnostics.
  A corrected package requires fresh complete-rule review, validation and approval.

[Phase contract and commands](src-upload-contract.md)
