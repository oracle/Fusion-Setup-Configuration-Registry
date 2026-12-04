# SIC Error Handling

Evidence: SRC-REPO-GOVERNANCE in ../references/source-notes.md. Product-specific error messages remain unqualified.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Unresolved SIC contract | Return evidence_unresolved and the affected fields or operation; stop before payload generation or submission |
| Fusion rejects a future approved job or response is uncertain | Use the active Run Book/Data Loader failure/status route; retain sanitized diagnostics and partial results; do not resubmit automatically |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input validation | Malformed input or package | Correct inputs and repeat nonmutating validation |
| catalog mismatch | Wrong task or package identity | Resolve exact catalog match |
| auth/authz | Missing identity or privileges | Use selected authentication workflow |
| transport/environment | Unavailable service or UI | Restore declared route; no fallback bypass |
| Fusion API | Application rejection | Preserve redacted job diagnostics |
| process timeout | Polling wait expires | Report task, process, status and elapsed wait; request authorized status continuation |
| process failed | Job ends unsuccessfully | Preserve ProcessLog when available and partial errors |
| artifact persistence | Cannot write required evidence | Stop before dependent side effects |
| approval blocker | Required approval absent or stale | Present exact candidate through active approval workflow |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Blocked draft | Exact task, status, unresolved contract, confirmed facts and next safe action |
| Future live failure | Environment, operation, process/request ID when permitted, last status, elapsed wait and sanitized artifact refs; never credentials or token contents |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Unknown mutation outcome | No automatic retry or success claim |
| Evidence gap | No invented values, endpoint, supported operation or hidden readiness override |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SIC.ERROR | step | 60 | error_handler | reported->SIC.ISSUES | none | stop | Any preceding failure |
| SIC.ISSUES | terminal | 70 | terminal | none | none | stop | Unresolved or failed task |
| SIC.DONE | terminal | 80 | terminal | none | SIC.DESIGN | stop | All authored checks qualified; return validation result only |
