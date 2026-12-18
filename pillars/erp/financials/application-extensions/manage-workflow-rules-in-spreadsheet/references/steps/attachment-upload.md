# Transfer and verify the rule ZIP

Use the [approved SRC deployment](../src-upload-contract.md). ERP Data Insights
returns signed WCC parameters and FSCR sends the ZIP directly to WCC with the
standard Fusion OAuth bearer.

1. Send `POST /documents/files/data` on the approved WCC origin. Use multipart
   `primaryFile` with the exact approved bytes, the returned filename and
   `application/zip`. Send `dSecurityGroup=Attachments`, returned
   `dDocTitle`, empty `dDocAccount`, `dDocType=Document`, and every returned
   signed field unchanged. Check URL binding and archive hash before dispatch.
2. Require HTTP 201, WCC application code `0`, and `dDocName` and `dID`.
   Save those IDs before calling `complete-upload` with upload and Document IDs
   and the WCC identifiers. The service verifies the `FUN_WF_ZIP` association and
   returns the attachment ID, signed download parameters and strong BOSS ETag.
3. With standard Fusion OAuth, GET
   `/documents/files/{encoded-dDocName}/data` using the returned signed query
   fields encoded once. Require HTTP 200 and matching SHA-256 of the approved
   ZIP before [submitting ESS](ess-submission.md).

Keep signed fields out of logs, output, and checkpoints. Preserve partial IDs
and reconcile a lost response before deciding whether a stage can be retried.
