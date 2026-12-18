# SRC ZIP deployment contract

The selected skill executes SRC through the ERP Data Insights Workflow Rule
Deployment resource, WCC and ESS.
FSCR owns the approved ZIP, local Run Book task validation, deployment approval,
WCC bytes, ESS dispatch and monitoring, and project recovery evidence.
ERP Data Insights performs BOSS operations with a delegated token for the
authenticated caller. BOSS applies that caller’s operation and data permissions.

## Route and authorization

The Fusion gateway path is `POST /api/erp/erpdatainsightssignal/v1/workflows/ruleDeployments`.
Use the enrolled Fusion HTTPS origin and JSON. The service requires an OAuth
token with user context and uses the Fusion ERP service scope in `erp_scope`.
WCC and ESS use the profile's standard OAuth scope. Use the WCC identity compatible
with the signed attachment transfer. Preserve the optional `--expected-subject`
correlation value across the run and reconcile any change. Check service availability
and the accepted audience and scope for the target deployment before selecting it.
Verify that ingress authorizes the caller for the selected SRC operation and
that the service handles upstream write failures without replaying writes
unless the operation is idempotent or a retry is explicitly authorized.
No alternate runtime route is declared. See [access requirements](manage-workflow-rules-security.md).

The service builds upstream paths. IDs in the table refer to one approved run.
Workflow, upload and request IDs are positive int64. Document and attachment
IDs are opaque. Carry the decoded BOSS version token unchanged, including any
quotes already present. The gateway currently returns an unquoted
`$context.etag` token. Keep signed WCC parameter
maps in memory and exclude them from output and persisted diagnostics.

| Phase | JSON fields alongside `phase` | Result on HTTP 200 |
| --- | --- | --- |
| `prepare-upload` | `workflowCode`, `fileName`, `size` | `workflowId`, `uploadId`, `documentId`, sanitized `fileName` and `title`, `uploadParameters`, optional `contentEndpoint` |
| `complete-upload` | `uploadId`, `documentId`, `name` (WCC dDocName), `version` (WCC dID) | Same workflow, upload and Document IDs, verified `attachmentId`, `downloadParameters` and strong `etag` |
| `record-submission` | `uploadId`, accepted ESS `requestIdentifier`, exact `etag` | Matching `uploadId` and `requestIdentifier` |
| `invalidate-upload` | `uploadId` | Matching upload ID and `uploadStatus.lookupCode` of `ORA_FUN_ERROR` |

Prepare resolves the approved workflow code and creates the inactive upload
and Document in one service call. If an independently verified workflow ID
was included in approval, FSCR compares it with the returned ID before
proceeding. A mismatch can leave partial records because the service creates
them before returning. Preserve the IDs and reconcile.
Complete requires an inactive, unsubmitted upload and verifies the
`FUN_WF_ZIP` attachment. FSCR uploads and downloads through the configured WCC
Documents API between these phases. It verifies the downloaded SHA-256 before
submitting ESS and persists the accepted request ID before recording it.

HTTP status controls phase success. Failure bodies may include partial IDs and
`bossStatus` or `documentStatus`, including successful earlier operations.
Keep validated IDs and safe status codes even on failure. Never treat a returned
attachment ID alone as verification. Never replay an uncertain write. A write
or readback failure after ESS submission requires reconciliation and read-only
polling of the accepted request. The service does no automatic cleanup.

## Preview and execute

Generate the handoff through the selected [entry route](steps/rule-upload-entry.md).
Use `workflow_rule_upload.py plan-rules --task-context <file> --task-name <name>
--sequence <number>` to resolve the originating task's ordered local sources.
Evaluate the applicable rules and save the ordered results with each source
filename, status, and the `issues` and `changes` arrays. Run the preview locally.

```text
python3 -B pillars/erp/financials/application-extensions/manage-workflow-rules-in-spreadsheet/scripts/workflow_rule_upload.py deploy \
  --local-zip <project-export.zip> --handoff <upload-handoff.json> \
  --template-contract <template-contract.json> --zip-validation <zip-validation.json> \
  --task-context <project-task-context.json> --task-name "<originating task>" \
  --sequence <sequence> --rule-results <ordered-results.json> \
  --workflow-code <code> --environment <environment>
```

Present the exact ZIP link and hash, target, workflow, full-replacement effect,
and the operator's [functional access requirements](manage-workflow-rules-security.md).
Include `--workflow-id <id>` at preview when the ID is already verified.
In one approval prompt, ask the user to approve that exact deployment and
confirm that the selected operator has the listed role or configuration privileges
and the required BOSS policies in the target environment. Stop before dispatch
if either confirmation is missing. Once both are confirmed, execute the same command with
`--approved-plan-sha256 <plan_sha256> --confirm-required-access`.
The deployment's `approval.json` records the access confirmation with its plan hash.
The digest binds scope and does not replace approval. A fresh checkpoint is
reserved before dispatch. Repeated or concurrent attempts for the same
project, target, workflow and ZIP require reconciliation of that checkpoint.

Use the separate `invalidate-upload` command with `--checkpoint` and
`--task-context` to preview an error-status update for a known failed upload.
Confirm the original dispatch is resolved and no pending or successful ESS
submission needs preservation. After explicit approval, repeat with the
returned `--approved-plan-sha256`. UTC checkpoints remain in project state.
Do not invalidate automatically. Use [recovery guidance](run-recovery.md) for
partial or uncertain dispatch outcomes.
