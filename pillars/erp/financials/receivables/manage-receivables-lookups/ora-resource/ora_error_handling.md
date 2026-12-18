# Errors and readback

## Error Situations

| Situation | What Should Happen |
| --- | --- |
| Invalid or missing input | Report the affected row and field, preserve accepted answers and correct before submission. |
| Unavailable duplicate provider | Record its scope and failure. Use the documented source succession for unresolved rows. Stop when remaining visibility cannot be established. |
| Existing key, disallowed parent or mismatched comparison | Stop before preview. Preserve the offending key and evidence class. |
| Wrong template, package or selected target | Obtain compatible exact-task evidence and rebuild a new preview. |
| Accepted upload or unknown terminal state | Keep request and process IDs, owner, last status and elapsed time. Monitor the same request through Data Loader before considering another create. |
| Partial import or warning | Obtain the available process log and reconcile every candidate row. Report confirmed inserts, conflicts and unresolved rows. Start a new approved request only for rows confirmed absent. |
| Terminal successful import | Start an independent qualified readback after completion and compare exact code identity, Meaning, Enabled, optional dates, sequence, description and tag. Use a fresh task export when a qualified API cannot verify the required values. |

Retain sanitized lookup evidence, approval fingerprint, input and output
digests, and post-import outcomes. Scope and account must agree from preview
through import status and readback. Never persist credentials or raw protected
responses in the skill.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARLOOK.GATE | decision | 90 | execution_gate | ready->ARLOOK.READY;blocked->ARLOOK.ERROR | ARLOOK.PACKAGE | stop | Bind successful rule and comparison outcomes to the exact Data Loader preview |
| ARLOOK.ERROR | step | 100 | error_handler | handled->ARLOOK.BLOCKED | none | stop | Persist a classified failure and safe resume point |
| ARLOOK.BLOCKED | terminal | 110 | terminal | none | none | stop | Return the blocker without submitting |
| ARLOOK.READY | terminal | 120 | terminal | none | ARLOOK.GATE | stop | Return the validated archive to Core Data Loader for approval |
