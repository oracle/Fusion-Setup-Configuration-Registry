# Collections Profile Error Handling

Authority: unchanged Core Profile Options and the task SKILL.md workflow. These task rules constrain the consumer; they do not add product behavior or bypass Core approval.

Classify input validation, catalog mismatch, auth/authz, transport/environment, Fusion API, process timeout/failed, persistence and approval blockers. Report HTTP status/request ID when available, but redact credentials, Authorization and sensitive values. No unsupported cleanup or automatic live retry.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Invalid input, ambiguous scope or unqualified profile/value | Stop before lookup/preparation as appropriate; bounded clarification; no arbitrary fallback |
| Catalog or metadata mismatch | Stop before external operation; preserve sanitized source/provider identity |
| Read auth failure | Only Core may perform its permitted single read refresh; reverify the actor for replacement token |
| Approved write returns 401/403/5xx or transport timeout | Propagate outcome once; no mutation refresh/retry; use selected reads to establish persisted state before any newly approved attempt |
| Export timeout or failed process | Retain safe process ID/status and permitted logs, failure class and next status check; no automatic create-process replay |
| Write succeeds but readback differs/unavailable | Separate write success from unresolved verification; stop without replay |
| Artifact persistence failure | Stop; preserve existing files and report published artifact/process identity if available |
| Unsupported operation or unavailable workflow | Record exact blocker; no browser/direct REST/legacy substitute or fabricated PASS |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICP.HANDOFF | decision | 6 | execution_gate | ready->ICP.READY;blocked->ICP.ERROR | ICP.DESIGN | stop | Use the declared Core route, actor binding and exact prepared request; write approval remains Core-owned |
| ICP.READY | terminal | 7 | terminal | none | ICP.HANDOFF | continue | Validated for Core handoff only; no authorization or saved-state claim |
| ICP.ERROR | step | 8 | error_handler | handled->ICP.FAILED | none | stop | Any task rule, lookup, dependency, design or execution handoff failed |
| ICP.FAILED | terminal | 9 | terminal | none | ICP.ERROR | continue | Return sanitized blocker and required next action |
