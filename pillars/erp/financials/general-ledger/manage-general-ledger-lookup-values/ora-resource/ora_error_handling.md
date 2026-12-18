# Error Handling

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| GLLOOKUP.STOP | terminal | 4 | terminal | none | none | stop | Invalid input or unresolved evidence |
| GLLOOKUP.REVIEWED | terminal | 5 | terminal | none | GLLOOKUP.DESIGN | stop | Static review only |

## Error Situations

| Situation | What Should Happen |
| --- | --- |
| Task identity, column or row-width mismatch | Report the package member and observed mismatch. Require an exact-task export or corrected package. |
| Set code resolves to no row | Preserve the FSM row warning and affected lookup identity. Check the target reference set and reconcile for skipped rows. |
| The code or linked US translation is missing `ChangeSinceLastRefresh` | Use that row's exact nonblank value from the current task export. Verify the corrected candidate and get new approval before submitting it. |
| Enabled code or date range fails validation | Identify the business field and rejected condition and request a corrected value. |
| Process succeeds with warnings | Retrieve diagnostics and reconcile the affected keys against a fresh export. A process status alone is insufficient. |
| Outcome unknown or application rejects a candidate | Preserve the attempt ID and response. Retry requires a human decision and fresh candidate approval where applicable. |
