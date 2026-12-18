# Formula execution gate and error handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing required input, current baseline, or parent identity receipt | Classify input_validation; list the exact missing fact and stop before preview |
| Incomplete lookup, absent/inactive code, ambiguous identity, or schema drift | Classify catalog_or_metadata_mismatch or authorization_or_privilege as supported by evidence; do not substitute a guessed value |
| Auth or transport failure | Let the selected core service own one permitted safe-read auth refresh and bounded transport handling; preserve environment and scope |
| Export timeout | Stop at the declared limit; record target, task, process, last status and elapsed wait; ask before resuming the same process |
| ZX_FORMULA_COMPND_DET | A calculation formula lacked required compounding details. Preserve any partial successes, verify target state, request intended compounding regime/tax/rule, then prepare a separate fresh preview; never retry the complete prior package |
| ZX_FORMULA_TAX_REGIME_REQUIRED | Child compounding regime does not replace header TaxRegimeCode. Preserve the submitted candidate and partial evidence, verify saved state, and stop for a separately supported and approved scope correction; no automatic key change or retry |
| Failed or uncertain write | Preserve confirmed successes and an errors array; no automatic resubmission or rollback |
| Artifact failure | Classify artifact_persistence; preserve diagnostics under the selected project and do not claim success |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Ready for preview | Exact task identity, selected operation, completed checks, remaining candidate-specific inputs, and no claim that a write occurred |
| Data Loader approval | Display the selected core.data-loader session's preview verbatim and follow its immutable approval contract; no duplicate pillar approval |
| Failure | Stage, failure class, concise message, sanitized evidence references and one next action; exclude credentials, tokens and sensitive raw records |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MTF.GATE | step | 9 | execution_gate | ready->MTF.READY;blocked->MTF.ERROR | MTF.DESIGN | stop | Require resolved current-target checks, valid native candidate, active project binding and selected FSM Data Loader session; this gate permits handoff to preview only |
| MTF.READY | terminal | 10 | terminal | none | MTF.GATE | stop | Return ready_for_core_preview, not imported; Data Loader preview, approval, submission and result verification remain authoritative |
| MTF.ERROR | step | 90 | error_handler | reported->MTF.BLOCKED | none | stop | Classify failure, persist redacted evidence and return its exact next action |
| MTF.BLOCKED | terminal | 99 | terminal | none | MTF.ERROR | stop | Return blocked without executing an import or bypassing an unresolved check |
