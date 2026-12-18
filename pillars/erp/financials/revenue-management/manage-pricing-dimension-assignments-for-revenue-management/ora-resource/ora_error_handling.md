# Pricing dimension assignments - Error handling

## Error Situations

| Situation | What Should Happen |
| --- | --- |
| Inconsistent scope, duplicate target or unresolved attribute | Stop the entire batch and report the ambiguous or missing reference |
| Process failed or outcome unknown | Retain its ID and diagnostics, reconcile from a fresh export and obtain authorization for a new candidate |
| Unrequested values changed | Report affected identities and keep the run open until reconciliation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PDA.HANDOFF | terminal | 50 | terminal | none | PDA.DESIGN | stop | All applicable checks pass for the governed Data Loader preview |
| RETURN_ISSUES | terminal | 60 | terminal | none | none | stop | A required check failed. Return the specific issue and hold the candidate. |
