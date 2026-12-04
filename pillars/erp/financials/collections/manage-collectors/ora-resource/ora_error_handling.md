# Manage Collectors — error handling

Source basis: reviewed CollectorEO, CollectorServiceAMImpl, CollectorService CollectorVO, actual UI CollectorVO and row implementation, shared setup seeds and user-supplied MigratorHelper. Source IDs below identify the bounded reviewed evidence; FSCORE_MAIN_GENERIC helper equivalence to a deployed release is unverified.

## Error Situations

| Situation | What Should Happen |
|---|---|
| IEX_ATTR_NOT_EXISTS_TARGET_INS | Native import reference failure: identify exact row, business key and resolver. Preserve logs and obtain a fresh export to detect partial persistence. |
| Duplicate key or IEXDUPLICATE_PARTY_ID | Report identity or employee/resource uniqueness issue; do not change key or reference automatically. |
| Disable referenced collector | Report native customer profile/class validation; resolve business dependency before a new approved attempt. |
| Failed, timed out or unknown outcome | Classify failure, retain approved evidence permitted by active core, check original process through status workflow, and never resubmit automatically. |
| Terminal import success | Require zero failed rows and no unresolved warnings; obtain fresh exact-task export, reconcile requested values and preserve unrelated rows. Upload confirmation alone is insufficient. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before import | Exact environment, normalized design, immutable candidate and validation result under active Data Loader approval contract. |
| After import | Terminal process outcome, row diagnostics, requested-value reconciliation, preservation and cleanup or retained-state limitations. |
| Unresolved runtime contract | Explain the exact missing contract; do not bypass with browser or direct service calls. |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| COL.EXECUTION_GATE | step | 60 | execution_gate | success->COL.DONE;failure->COL.ISSUES | COL.DESIGN | stop | All requests |


| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| COL.ISSUES | terminal | 80 | terminal | none | none | stop | Validation or execution issue |
| COL.DONE | terminal | 70 | terminal | none | COL.EXECUTION_GATE | stop | Task-rule validation success only; not import success |
