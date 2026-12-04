# Corporate card issuer failure handling

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input validation | Missing fields, unsafe ZIP, width/header mismatch or unresolved contract | Correct input or evidence; no candidate |
| catalog mismatch | Wrong task or ambiguous metadata identity | Stop and resolve exact catalog/package match |
| auth/authz | Authorized core client cannot access selected environment | Use active core recovery; never disclose credentials |
| transport/environment | TLS/network/service availability failure | Record sanitized diagnostics; no guessed route |
| Fusion API | Import returns processingError | Retain sanitized exact error and source context |
| process timeout | Core monitoring window expires | Record environment/task/process ID/last status/elapsed wait; do not resubmit |
| process failed | Terminal failed job or partial success | Preserve successful outcomes and errors; reconcile before approved retry |
| artifact persistence | Evidence or immutable candidate cannot be stored safely | Stop before submission |
| approval blocker | Required current approval absent | Present exact candidate through core approval workflow |

## Refusal Rules

Never retry a mutation automatically, treat accepted initiation as persisted success, infer deletion from missing rows, or print credentials/customer payloads. The import hook catches outer exceptions into processingError and contains inner logged exceptions; business-object success counts and a successful HTTP response alone do not prove issuer persistence (SRC-CS-IMPORT).

## Terminal Result

CCI.BLOCKED returns MISSING, exact task identity, requested operation, unresolved contract IDs, completed validation path, no side effects, and the next source/qualification action. It is never ALL_GOOD or import-ready.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CCI.BLOCKED | terminal | 4 | terminal | none | none | stop | Unresolved contract or input failure |
| CCI.READY | terminal | 5 | terminal | none | CCI.DESIGN | stop | Local validation complete; return to Task Hook preview, not Fusion submission |
