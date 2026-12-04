# Receivables document sequence handoff and errors

## Execution Gate

Prepare and review the exact request through the normal task graph. A planned graph or valid ZIP is not field qualification, permission or a successful import. Keep remaining field/blank/default uncertainties visible and obtain their actual scoped disposition; never label them resolved merely to pass a gate.

Use the active project's standalone design confirmation before a candidate is built. The helper accepts that actual decision as a file containing reply=confirm, the canonical planSha256, source=actual-user-input and its genuine messageReference. This records the existing confirmation gate; it is not another import-approval mechanism. Never fabricate that record. A changed plan or bound source invalidates it.

After independent candidate validation use only the active Run Book and core Data Loader preview/approval/submission contract. The helper has no live client, authentication, submit, upload, sequence-allocation or retry operation. Its local success cannot approve a mutation.

## Failure Handling

| Failure Class | What Should Happen | Next Action | What Must Be Shown | What Must Not Happen |
|---|---|---|---|---|
| Input or catalog mismatch | Stop local preparation | Correct the exact field, task or source | Sanitized reason and safe resume point | No guessed IDs, dropped keys or changed metadata |
| Incomplete or stale evidence | Stop the affected check | Refresh through the selected read-only workflow | Missing scope/property or changed file digest | No first-match or absence claim from partial pages |
| Approval blocker | Keep proposal separate from authority | Obtain the active workflow's actual exact decision | Plan/candidate fingerprint and missing decision | No inherited or fabricated acceptance |
| Authentication/transport failure | Return to the selected core/shared owner | Follow its documented recovery rules | Redacted class and process identity if one exists | No alternative direct client |
| Unknown or failed import | Preserve actual process identity and diagnostics | Reconcile before considering a new approved attempt | Terminal state or last known status, errors and safe next action | No automatic replay |
| Persistence mismatch | Keep the run incomplete | Inspect exact CSV and complete REST evidence | Failed requested/preservation check | No expectation rewritten to match the result |

Finish only after terminal import success, no unresolved loader errors/warnings, fresh exact-task CSV and complete REST verification. This includes requested values, original parent identity/creation metadata, exact new-child cardinality when applicable and every unrelated baseline row. Observe actual blank/audit defaults; an absent REST property remains unknown. Keep project artifacts in the ignored implementation workspace and credentials in approved authentication storage.

Verification requires the exact full per-entity key-set delta: one added root for root creation, one added child for assignment creation, and no added/removed entity keys for update. An unexpected concurrent addition is not silently accepted; stop, attribute it and re-review the relevant evidence.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DOCSEQ.GATE | decision | 60 | execution_gate | qualified->DOCSEQ.RETURN_REVIEWED;blocked->DOCSEQ.ERROR | DOCSEQ.DESIGN | stop | Before returning design-review or handoff readiness |
| DOCSEQ.ERROR | step | 80 | error_handler | reported->DOCSEQ.RETURN_ISSUES | none | stop | An input, dependency, reference, default, design or gate fails |
| DOCSEQ.RETURN_ISSUES | terminal | 90 | terminal | none | none | stop | Return precise issues and a safe resume point |
| DOCSEQ.RETURN_REVIEWED | terminal | 100 | terminal | none | DOCSEQ.GATE | stop | Return reviewed preparation without external submission |
