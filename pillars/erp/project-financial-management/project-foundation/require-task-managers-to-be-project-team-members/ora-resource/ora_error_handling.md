# Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Input or exact target missing | Return MISSING with the exact field and one correction; no write |
| Unsupported operation/scope | Return UNSUPPORTED; no alternate method, clear, removal or UI fallback |
| Failed/ambiguous lookup | Return FAILED or MISSING according to observed evidence; distinguish failed read from absence |
| Site current value already equals intent | Return NOOP_READY from validation and a verified no-op from the owning skill; no PATCH |
| Differing valid desired value | Return UPDATE_READY only after the preview-handoff gate; this is not write approval or successful execution |
| PATCH rejected or outcome uncertain | Stop; preserve safe evidence and reconcile exact current state; no automatic retry |
| Receipt or independent readback fails | Return unknown/unverified; recover original evidence, not another write |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Missing/invalid intent, contradictory operation or unsupported fields | Correct only the requested input |
| Catalog/identity | Profile, level or Site identity disagrees | Stop and resolve exact target/task mapping |
| Auth/authz | Read access or required profile-management authorization fails | Resolve access through its owning workflow; no mutation replay |
| Transport/environment | Connectivity or bounded request timeout | Reconcile; a timed-out PATCH can have an unknown result |
| Fusion API | Target rejects the request | Return sanitized HTTP/business finding and stop |
| Approval blocker | Exact approval absent, stale or invalidated | Present the current exact preview |
| Artifact persistence | Durable receipt cannot be saved | Hold further writes and recover the original operation record |
| Verification | Exact post-write state or preservation checks fail | Report unverified outcome and reconcile |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before preview | Fixed task/profile, target alias, Site baseline, normalized intent and validated capabilities |
| Before mutation | Exact before/after, environment-wide effect, method, fixed resource, payload checksum and current approval binding |
| After execution | Configured-persistence result and safe correlation/evidence references; consumer effects are separate |
| Failure | Exact stage, failure class, safe known status and one next action; never credentials or protected raw payloads |
| Preview handoff | UPDATE_READY means validation passed and exact runtime preview/approval is next; no external write occurred |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Unsupported lifecycle action | No create, clear, delete, removal or arbitrary mutation is dispatched |
| Rejected or unknown PATCH | No automatic authentication/transport replay, blind retry, compensation or restoration |
| Incomplete API route | No browser Save, direct HTTP reimplementation, Data Loader switch or native import fallback |
| Raw credentials or token | Never place secrets in shell/process arguments, environment variables, logs or project/reusable files |
| Concurrency | Never claim an atomic lock from an ordinary read-before-write check |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFTM.PREVIEW_GATE | step | 11 | execution_gate | ready->PJFTM.UPDATE_READY;blocked->PJFTM.HANDLE_ERROR | PJFTM.CLASSIFY_REQUEST | stop | Validate handoff prerequisites and no prior uncertain write; authorize only the next exact preview, never a mutation |
| PJFTM.VIEW_READY | terminal | 12 | terminal | none | PJFTM.CLASSIFY_REQUEST | stop | Return fresh stored value; no write |
| PJFTM.NOOP_READY | terminal | 13 | terminal | none | PJFTM.CLASSIFY_REQUEST | stop | Return equal desired/current state; no write |
| PJFTM.UPDATE_READY | terminal | 14 | terminal | none | PJFTM.PREVIEW_GATE | stop | Return validated delta to the owning skill for exact runtime approval and single provider PATCH |
| PJFTM.HANDLE_ERROR | step | 20 | error_handler | handled->PJFTM.RETURN_ISSUES | none | stop | Classify missing, unsupported or failed validation and hold side effects |
| PJFTM.RETURN_ISSUES | terminal | 21 | terminal | none | PJFTM.HANDLE_ERROR | stop | Return actionable issues; no successful execution claim |
