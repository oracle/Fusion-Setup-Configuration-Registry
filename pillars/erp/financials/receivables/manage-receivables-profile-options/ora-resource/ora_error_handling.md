# Creation failures and saved-value verification

## Error Situations

| Situation | What Should Happen |
| --- | --- |
| Missing input, membership or scope | Preserve validated answers and ask for the exact missing identifier or evidence. |
| Missing Core OAuth trust or a different signed-in actor | Stop before business requests. Follow independent Core trust enrollment or sign in as the selected actor, then verify the same session and restart preflight. |
| Unavailable duplicate provider | Follow the configured source succession for unresolved rows. Preserve confirmed conflicts from any qualified provider. |
| Existing, conflicting or ambiguous assignment | Stop before mutation. Report the exact affected scope and sanitized reason. |
| Changed environment, actor, scope or proposed value | Revalidate and obtain a new Core preview and approval. |
| Denial or unsupported child create | Record the actual failure and stop. Use the Core recovery path. |
| Unknown result or conflict after submission | Re-read the exact configured child through Core. Retain request evidence and report saved, conflicting, absent or unverified. Require a new preflight and approval for any later attempt. |
| Successful create | Independently verify the exact configured child and saved value through Core. Follow Core guidance for viewing an effective value in a new session. |

Persist only sanitized outcomes and evidence references. Keep authentication
material, raw provider responses and sensitive profile values out of reports.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARPROF.ERROR | step | 90 | error_handler | handled->ARPROF.BLOCKED | none | stop | Record the classified reason and safe resume point |
| ARPROF.BLOCKED | terminal | 100 | terminal | none | none | stop | Halt creation and return the scoped reason |
| ARPROF.READY | terminal | 110 | terminal | none | ARPROF.DESIGN | stop | Hand Core the validated create-only intent and evidence |
