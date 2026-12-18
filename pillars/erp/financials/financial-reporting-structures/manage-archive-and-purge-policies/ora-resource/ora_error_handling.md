# Policy Errors and Verification

Execution and diagnostics remain owned by the selected shared/core workflow
and governance/error-handling-guidelines.md.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AP.SUCCESS | terminal | 30 | terminal | none | AP.DESIGN | stop | All applicable validation checks passed |
| AP.ERROR | step | 40 | error_handler | reported->AP.ISSUES | none | stop | A reached input, ledger lookup, defaulting or design node reports an issue |
| AP.ISSUES | terminal | 50 | terminal | none | AP.ERROR | stop | Issues have been reported and the load must stop |

AP.SUCCESS returns validation evidence, not an initiated load. AP.ERROR records
node, file, row, business scope, expected/observed values, failure class and
correction, then follows reported to AP.ISSUES without upload or retry.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Invalid range, parent match, duplicate scope or retention comparison | Classify as input validation; block the complete package and identify every violating record. Do not adjust durations or remove failed rows automatically. |
| Export/CSV contract disagrees with evidence | Classify as catalog mismatch; stop preparation. |
| Operation outside supported parent updates and ledger/BSV override additions, updates or explicit deletions | Report the unsupported operation before load. Supported nonempty-retained-set deletions use the existing native FSM route; do not classify them as planning-only. |
| Deletion would leave no valid incoming detail for an affected BO | Stop before import and report that this reviewed CSV cleanup path cannot represent the last override set's deletion. A retained row for a different BO does not activate cleanup for the empty BO. |
| Ledger resolver fails or defaults are ambiguous | Report AP.LEDGER or AP.DEFAULT evidence through AP.ERROR; do not submit a partial package. |
| Proposed detail omission | Report every missing target tuple by BusinessObjectCode, LedgerName, BalancingSegmentValue and LegalEntityIdentifier, including other ledgers under the same included BO. Retain complete target rows unless removal is explicitly requested; block unrequested removal. |
| Current target export unavailable for deletion comparison | Report deletion impact as unverified, identify the missing current-target evidence and stop before import. Do not assume that omitted rows are absent from the target. |
| Export or import fails | Preserve process and row/object diagnostics; reconcile the existing request before any retry. |
| Detail processing or deletion fails | Parent changes may already have committed; cleanup precedes detail loading and individual removal errors can be collected while other rows proceed. Read back actual parent and complete detail state, preserve partial additions/updates/deletions and prepare a reviewed recovery plan. Do not assume rollback or automatically resubmit. |
| Purge validation reports the old archive duration despite a lower archive value in the package | Inspect the BO and detail errors and export actual target state. Apply the design resource's staged retention import rules: requested archive reduction first, requested override additions, updates and explicit deletions next, requested BO purge last, verifying each completed stage. Keep all changes within the original request and obtain the owning loader's approval for each new candidate; do not automatically retry the failed combined package. |
| Process says success | Still inspect object-level and row-level errors and compare actual parent values plus the complete override set against the approved candidate and preservation requirements. |
| Verification is missing or differs | Report partial or unverified outcomes explicitly with differences and an errors array; do not claim success or automatically restore previous values. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Durable failure | Status, stage, failure class, message, correction, environment, artifact references and available external IDs, persisted under the selected project with secrets redacted. |
| Process timeout | Task/operation, process or request ID, last status, elapsed wait and next-check path; stop at the owning workflow's limit. |
| Recovery | No automatic import retry or rollback. Preserve the owning workflow's approved recovery procedure; authentication retains its permitted single cached-token recovery. |
| Persistence | Never expose credentials, tokens, private keys or sensitive payloads. |
