# Item Groups Error handling

## Error Situations

| Situation | What Should Happen |
| --- | --- |
| Ambiguous target or conflicting rows | Identify the conflicting identity and stop the batch before preview |
| Rejected import or uncertain outcome | Retain the request ID, retrieve the available log, and reconcile a fresh exact-task export before any new attempt |
| Post-import mismatch | Report each changed or missing value and retain the baseline. Leave the operation pending review. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| IG.HANDOFF | terminal | 50 | terminal | none | IG.DESIGN | stop | All applicable checks pass for the governed Data Loader preview |
| RETURN_ISSUES | terminal | 60 | terminal | none | none | stop | A required check failed. Return the specific issue and hold the candidate. |
