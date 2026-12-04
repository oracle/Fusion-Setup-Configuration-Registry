# Shipping Legal Entity Document Sequences Error Handling

## Execution Boundary

This pack prepares canonical FSM task input. PREPARED means that task-local preparation completed, not that Fusion accepted or created a sequence or assignment. Route import to core.data-loader with the active project's task context and its immutable preview/approval session. Do not introduce another approval for the same governed Data Loader action. No Task Node submits data or performs a REST write.

## Error Situations

| Situation | What Should Happen |
|---|---|
| Wrong task or non-FSM route | Report the exact scope mismatch and stop; do not substitute another task or direct REST execution |
| Friendly name/code requires a missing resolver | Identify the field and requested conversion; stop source preparation until the full read-only contract is verified, approved, authored, and compiled; do not ask users to guess IDs |
| Native LegalEntityIdentifier supplied | Leave identifier-to-determinant resolution to the assignment loader; do not add a local ID lookup |
| Missing, malformed, conflicting, or unsafe FSM package metadata | Let Data Loader's package validation report the failure; preserve parent/child CSV context and do not invent replacement metadata or silently flatten members |
| Fusion rejects a sequence or assignment | Preserve the exact sanitized loader/Fusion message; identify the affected object and parent relationship when available; do not infer defaults or replay writes |
| Partial sequence/assignment processing | Preserve accepted parents and children separately with errors and nonzero failure status; inspect owning workflow diagnostics before any retry |
| Polling timeout | Stop at the declared timeout; report environment, task, process/request, last status, elapsed wait, and the supported next-check path |
| Cached-token authentication failure | Delegate to core authentication; use only the owning workflow's permitted read retry; do not replay import or load initiation after an uncertain write |
| Transport failure or uncertain mutation | Record the known state and stop; reconcile through the owning workflow before an explicitly approved retry |
| Artifact persistence or approval failure | Stop before submission; retain the current source identity and safe resume stage in the active project |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input validation | Unsupported source input or package shape | Correct source input through the governed preparation path |
| catalog mismatch | Task name/code, functional area, or loader mode differs | Resolve the task context before continuing |
| auth/authz | Authentication, scope, or privileges fail | Use the routed authentication/privilege workflow |
| transport/environment | Target identity or network operation fails | Verify the selected target and known dispatch state |
| Fusion API | Fusion rejects a request | Preserve the sanitized server message and correct its cause |
| process timeout | Declared polling budget expires | Stop and provide the supported next-check path |
| process failed | Sequence or assignment processing fails or partially succeeds | Retrieve available ProcessLog/status through the owning workflow; preserve partial successes |
| artifact persistence | Required project output cannot be saved | Repair the approved project destination before further side effects |
| approval blocker | Required execution approval is absent or stale | Request the owning executor's current immutable preview approval |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preparation result | Exact task identity, canonical-input scope, completed checks, missing resolver if any, and one safe next action |
| Execution result | Confirmed sequence/assignment outcomes separately from preparation; never claim success from registry readiness alone |
| Failure record | Status, stage, failure class, environment, safe artifact references, external IDs, and recommended action; redact secrets and sensitive payloads |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|---|
| SHIPLEGAL.DIAGNOSE | step | 30 | error_handler | reported->SHIPLEGAL.RETURN_ISSUES | none | stop | Reached after a scope/input failure or blocked local-lookup applicability check; disclose and stop without retry |
| SHIPLEGAL.PREPARED | terminal | 40 | terminal | none | SHIPLEGAL.LOOKUP_READINESS | stop | Return task-local preparation complete only; proceed to the separate governed Data Loader workflow for execution |
| SHIPLEGAL.RETURN_ISSUES | terminal | 50 | terminal | none | SHIPLEGAL.DIAGNOSE | stop | Return UNSUPPORTED for task/route mismatch, MISSING for an unresolved conversion contract, or FAILED for an identified preparation failure |
