# Manage Description Rules Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Zero, many or partial lookup | Distinguish complete absence from ambiguity, 401/403, invalid filter and incomplete pages; never choose first |
| Duplicate create | Preserve exact existing identity and ask for an explicit update decision; do not turn POST into PATCH |
| Generated naming collision | Advance only generated Name/code candidates and recheck exact absence; an explicit collision remains a duplicate-create blocker |
| Validation or parser error | Show actual server code, field, priority/detail and correction; do not strip conditions or fields to force acceptance |
| Seeded, assigned or locked target | Report ownership, assignment or JERS impact; do not force unlock or edit seed |
| Condition clear or replacement failure | Preserve previous condition state and exact intended whole-expression change; re-read before retry |
| Timeout after write | Completion unknown; reconcile exact parent and affected children before another request |
| Partial staged create | Retain returned parent/priority/detail IDs and partial successes; do not assume rollback or auto-delete |
| Delete cascade | Report verified removed scope and any surviving references; never claim success from a request ID alone |
| Unregistered Data Loader object | Return a contract blocker; do not substitute direct REST, browser or SQL |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Missing/invalid field or unsupported expression | Correct named input |
| Catalog mismatch | Task/BO or operation differs from selected route | Resolve exact identity |
| Auth/authz | 401/403 or insufficient operation grant | Use selected auth/privilege workflow |
| Transport/environment | Unreachable target or uncertain response | Persist sanitized context and reconcile |
| Fusion API | Server rejects field, lock, parser or write | Preserve server code and item-level result |
| Process timeout | Job exceeds declared polling window | Report target, operation, request ID, status and next check |
| Process failed | Loader or follow-on process fails | Fetch allowed status/log and retain partial results |
| Artifact persistence | Preview or audit cannot be stored | Stop before submission |
| Approval blocker | Exact preview approval absent or changed | Follow core.data-loader approval workflow |
| Operation contract | Target lookup, registration, key or privilege unresolved | Complete missing contract fields and recompile |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DR.HANDOFF_GATE | step | 60 | execution_gate | passed->DR.RETURN_VALIDATED;blocked->DR.HANDLE_ERROR | DR.ENFORCE_DESIGN | stop | Return validation and preview inputs only to selected workflow |
| DR.RETURN_VALIDATED | terminal | 70 | terminal | none | DR.HANDOFF_GATE | continue | Preparation passed; submit, compile and verification remain separate |
| DR.HANDLE_ERROR | step | 90 | error_handler | reported->RETURN_ISSUES | none | stop | Any blocked or failed check |
| RETURN_ISSUES | terminal | 100 | terminal | none | none | stop | Return classified blockers |
