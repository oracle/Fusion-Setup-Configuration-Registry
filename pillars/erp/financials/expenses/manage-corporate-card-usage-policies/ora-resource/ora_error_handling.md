# Corporate Card Usage Policy Error Handling


## Error Situations

| Situation | What Should Happen |
| --- | --- |
| Input, key or package invalid | Stop before preview; identify field and rule without exposing customer data. |
| Business-unit preflight unavailable or unresolved | Stop before preview and resolve lookup access, ambiguity, inactive status, or a missing match. FSM enterprise resolution does not replace the preflight. |
| Expense category lookup context unavailable | Disclose the governed FSM category enabled-status fallback. A known invalid or ambiguous category blocks preview. |
| Authentication or authorization failed | Use central authentication; refresh only as its workflow permits. Do not log tokens or credentials. |
| Import failed, timed out or outcome unknown | Preserve ProcessId and redacted logs; check original attempt status. Do not automatically retry or infer success. |
| Process reports success | Obtain a fresh same-task export and reconcile exact requested values plus unchanged fields before asking for completion disposition. |
| Rollback requested | Update restoration requires exact pre-change values and a separately approved candidate. Create cleanup cannot claim deletion; no delete policy is verified. |
| Run Book synchronization failed after successful import | Report successful Fusion attempt separately; keep task In Progress pending verification and synchronization recovery. |


## Error Classifications

| Result Category | When Used | Next Action |
| --- | --- | --- |
| input validation | Missing, invalid or ambiguous business input | Correct and rebuild candidate |
| catalog mismatch | Task identity or template schema differs | Refresh exact task metadata and source evidence |
| auth/authz | Access unavailable | Use central authentication/privilege workflow |
| transport/environment | Network or endpoint unavailable | Record stage and safe recovery; no automatic mutation retry |
| Fusion API | Request rejected | Inspect safe response and fix cause |
| process timeout | Completion not known | Inspect original process status |
| process failed | Fusion import failed | Read process log and correct through a new approved candidate |
| artifact persistence | Evidence cannot be saved | Stop and restore durable project evidence |
| approval blocker | Exact candidate not approved | Present immutable preview via Data Loader |


## Disclosure Rules

| Gate | What Must Be Shown |
| --- | --- |
| Preview | Environment, task, operation, business keys, before/after values, unresolved reference checks, immutable candidate identity and rollback limitations |
| Completion | Process status, fresh-export reconciliation, unchanged-row protection, Run Book synchronization, human completion/retry decision |


## Execution Boundary

The ready terminal authorizes handoff to core.data-loader only; it is never an import approval.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CC_USAGE_GATE | step | 60 | execution_gate | pass->CC_USAGE_READY;fail->CC_USAGE_ERROR | CC_USAGE_DESIGN | stop | All requests |


| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CC_USAGE_READY | terminal | 70 | terminal | none | CC_USAGE_GATE | stop | All requests |


| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CC_USAGE_ERROR | terminal | 80 | terminal | none | none | stop | All requests |


## Sources

See [source evidence](../references/source-evidence.md) for the exact implementation and package contracts.

## Unresolved import keys

`JBO-25013` with a key such as `[null <category> null]` is consistent with unresolved BU identity; it does not prove duplicate policies. SRC-AMIMPL sets OrgId only after enterprise-scoped BuName resolution succeeds. Check the exact-name BU preflight, caller access and enterprise context before a retry. Do not add OrgId/BusinessUnitId to the exported schema or alter unrelated rows to suppress the error. A changed target name requires an explicit business decision and a fresh validated candidate.
