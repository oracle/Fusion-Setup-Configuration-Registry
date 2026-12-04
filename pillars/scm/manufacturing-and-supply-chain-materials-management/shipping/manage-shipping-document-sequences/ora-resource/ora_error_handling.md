# Shipping Document Sequences Error Handling

## Execution Boundary

This pack prepares FSM task guidance only. No node submits data, calls REST,
starts an export, or authorizes an import. A successful preparation terminal
does not mean that Fusion setup was created or validated. Imports remain owned
by `core.data-loader` and its Run Book preview/approval workflow. Do not add a
second approval for the same Data Loader task action.

## Error Situations

| Situation | What should happen |
| --- | --- |
| Task identity or route differs | Report input validation failure; stop before applying this pack to a different task or mode |
| Input requires an unimplemented friendly-value conversion | Identify the field and missing resolver; stop source preparation without guessing an ID or code |
| ZIP is corrupt, belongs to another task, or has an unsafe member path | Stop before extraction or handoff; retain a redacted diagnostic in the active project; do not overwrite existing artifacts |
| Fusion rejects task data | Preserve Data Loader/Fusion diagnostics; do not invent local required fields, keys, or correction defaults from the rejection |
| Authentication or authorization fails | Delegate to the selected authentication workflow; do not print credentials or token-cache contents; apply its permitted cached-token refresh only when authorized |
| Export or import process times out | Stop polling at the declared timeout; report environment, task code, process/request ID, last status, elapsed wait, and the routed next-check path |
| Process fails or partly succeeds | Retrieve ProcessLog/status through the owning workflow when available; retain partial successes, an errors array, and nonzero failure status |
| Mutation result is uncertain | Stop; do not replay import or loader submission without idempotency evidence or explicit approval under the owning workflow |

## Error Classifications

| Result category | When used | Next action |
| --- | --- | --- |
| input validation | Wrong task/route, missing request input, or unsafe package | Correct the input before another preparation attempt |
| catalog mismatch | Task metadata and selected catalog context disagree | Resolve the exact catalog identity |
| auth/authz | Credentials or Fusion privileges fail | Use the routed authentication/privilege checks |
| transport/environment | Connection or environment identity fails | Verify the selected environment through the owning workflow |
| Fusion API | Fusion rejects a request | Preserve sanitized service diagnostics and correct the cause |
| process timeout | Polling deadline expires | Report the last state and use the declared next-check path |
| process failed | Fusion reports failed or partial processing | Preserve logs and partial results before considering retry |
| artifact persistence | Required project artifact cannot be saved | Stop and repair the approved project destination |
| approval blocker | Current execution approval is unavailable | Stop and use the owning executor's approval workflow |

## Disclosure Rules

| Gate | What must be shown |
| --- | --- |
| Preparation handoff | Exact task identity, preparation result, checks performed, any missing resolver, and one safe next action |
| Live failure, if encountered by the owning executor | Status, stage, failure class, environment, safe artifact references, external process IDs, and one next action; redact secrets and sensitive payloads |
| Preparation success | Report preparation only; require a separate governed Data Loader handoff for any execution |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | ---: | --- | --- | --- | --- | --- |
| DOCSEQ.DIAGNOSE | step | 30 | error_handler | reported->DOCSEQ.RETURN_ISSUES | none | stop | Reached from a failed identity check or input requiring an unimplemented local conversion; classify and disclose the issue without retrying |
| DOCSEQ.PREPARED | terminal | 40 | terminal | none | DOCSEQ.EVIDENCE | stop | Canonical input needs no unimplemented local lookup; return preparation complete only, with no live execution claim |
| DOCSEQ.RETURN_ISSUES | terminal | 50 | terminal | none | DOCSEQ.DIAGNOSE | stop | Return failed for an identity/route mismatch or missing for an unresolved conversion contract; include the safe next action |
