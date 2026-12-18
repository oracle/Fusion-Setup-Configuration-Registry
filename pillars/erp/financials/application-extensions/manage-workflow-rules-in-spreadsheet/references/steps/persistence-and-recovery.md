# Persistence, failures and recovery

Part of the [shared SRC skill](../../SKILL.md). Load this step only when selected
by that flow. Script paths beginning with `scripts/` are relative to the skill;
full `pillars/...` commands run from the repository root.
Follow [the review and confirmation contract](workbook-review.md) for user interaction.

**Inputs:** Current stage, hashes, partial external IDs, diagnostics and selected project context.

**Outputs / exit evidence:** Versioned artifacts, run/token records and an explicit safe next action without replaying uncertain mutations.

## Local artifacts and resume

Retain the complete-rule-set review and exact candidate/ZIP hash in redacted run
evidence. If inputs or the target change, review the complete supplied
configuration again before resuming. Recovery
uploads must also contain the complete intended configuration; never submit a
delta of apparently missing or failed rules to compensate for a partial result.

Register durable artifacts and append runs/token usage through project services.
For local `intake` and `prepare`, pass `--project-root` with the initialized
workspace. These commands delegate destination preflight to core and create the
new version directory only; their `projectRegistrationRequired` result is a
handoff to the artifact-registry and project-state skills, not completed bookkeeping.
Register the emitted files under `schemas/project-artifact.schema.json`, preserve
existing state/index entries, append `state/runs/<run-id>.json`, and use
`core/project-mgmt/scripts/token_usage_logger.py` for the token estimate. Record
`authoring_checked` separately from native validation. Do not set business approval,
Run Book activation or deployment readiness during local conversion.
Track hashes and status separately for interpretation, JSON, manual Excel import,
workbook readback, ZIP, upload association and ESS. Resume only
from verified evidence for unchanged inputs; never replay an Excel or external
mutation merely because a previous wait timed out. Prior draft/run evidence is
immutable; write a fresh version for changed inputs.

ESS submission now reserves its own fresh run directory and reuses the shared
`deployment_journal.Journal` for atomic checkpoints. Record a pending submission
before dispatch; after acceptance, persist the request ID and upload identity
before the SRC record-submission phase. Keep metadata verification separate from
ESS status. A failure to record the request ID does not authorize another ESS
submission. Preserve the known request and follow the
[metadata-only reconciliation path](../run-recovery.md).

Classify input/capability issues as `input_validation` or `catalog_or_metadata_mismatch`,
native failure as `process_failed`, wait expiry as `process_timeout`, denied
execution as `approval_blocker`, failed save as `artifact_persistence`; delegate
auth/transport/Fusion failures to the upload skill's existing diagnostics.
Persist stage, hashes, external IDs when present, last status and recommended
recovery. Exclude policy contents, credentials, tokens and recipient data from
generic logs. No automatic mutation retries. Native waits default to 180 seconds;
upload/ESS timeouts and recovery follow the owning skill.

SRC and WCC HTTP dispatch use a bounded request timeout. A timed-out write
has an uncertain outcome. Retain its pending checkpoint and reconcile it before
any separately approved retry.

## External failures and persistence

Preflight paths, environment identity, privileges, catalog flags, ZIP evidence,
public payload contracts, core adapter support and approval before side effects.
For the normal SRC flow, carry the recorded [workbook deployment confirmation](workbook-review.md)
through the exact target and payload/immutable file checks at every stage. Do not
add per-operation prompts within that scope. A plan hash binds approval; it does
not replace actual user confirmation. Standalone operations require explicit
authorization. Reuse recorded approval only within its confirmed target,
operation and payload or immutable artifact scope.

| Failure class | Required response |
| --- | --- |
| Input validation | Stop on unsafe ZIP/path, byte changes, missing inputs or mismatched evidence. |
| Catalog mismatch | Stop on unsupported create fields, missing adapter, unknown route/category or job binding. |
| Auth/authz | Core may refresh cached OAuth once for a read; stop on persistent denial. WCC credentials and certificates require their own resolution. |
| Transport/environment or Fusion API | Preserve partial IDs; reconcile uncertain writes before a separately approved retry. Check WCC application errors. |
| Process timeout | Preserve environment, job, requestId, last status, elapsed wait and next monitoring command. |
| Process failed | Preserve status and available redacted ProcessLog; report partial success and errors. |
| Artifact persistence | Repair local evidence without replaying remote mutations. |
| Approval blocker | Report the pending operation and exact nonsecret target/payload. |

Never automatically retry POST/PATCH/DELETE, WCC upload or ESS submission without
verified idempotency or explicit retry approval. Expired signatures require fresh
parameters; renew authorization and obtain retry approval before another upload.
Keep the same title and approved operation scope. Recovery may use authorized
service principals appropriate to each stage; preserve any existing optional
subject label as correlation context, not proof of user identity. No automatic
rollback/deletion is declared. Retain
completed upload/Document/attachment IDs for recovery from the failed substep.

Through core project services, register redacted results at the declared artifact
location, append `state/runs` records and token-usage records, and retain status,
stage, failure class, message, recommended action, environment, artifact references
and external IDs. Persist partial successes with an errors array and nonzero
execution status. For project-impacting work without a project, initialize
`draft_impl_project_<date>` from `project/_template`, inform the user and offer a
rename. Local skill authoring alone does not create an implementation project.

Persist customer ZIPs, native workbooks and scratch outputs only under the selected
untracked project's `exports/`; keep other authorized customer inputs in that
untracked project. Never commit customer content. Never persist credentials,
authorization headers, signed upload/download parameters, tokens or private keys
in the repository or project, even in ignored files.

## Continue

Resume the interrupted step only after reconciling its evidence and required approval. See [run-specific recovery guidance](../run-recovery.md).
