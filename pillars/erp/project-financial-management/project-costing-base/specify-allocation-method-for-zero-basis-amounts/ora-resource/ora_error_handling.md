# Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing choice on explicit set/update | Return input_validation and ask for the choice; do not downgrade to view, default ERROR or infer clear |
| Blank create default / explicit clear | Show null stored value separately from runtime ERROR fallback; require exact preview and approval for a changed effect |
| Unsupported scope/operation or ambiguous identity/state | Stop before payload submission; preserve observed facts and do not switch routes |
| View of inactive/disabled/blank/absent/unrecognized state | Report actual state and findings without demanding write approval or write capability |
| Auth failure on safe reads | Core may refresh cached credentials once; persistent access failure stops. GET success never proves mutation privilege |
| Facts change after approval | Invalidate approval; do not switch POST/PATCH or create/update silently; prepare a new exact preview |
| POST/PATCH rejected, timed out or response lost | Stop; retain sanitized HTTP status/ECID when present; reconcile via GET before a newly approved retry; never replay automatically |
| Successful response but readback mismatches | Report failed/unknown outcome, not success. Clear must leave an existing SITE row with null; create must leave exactly one expected SITE row |
| Artifact persistence fails after verified change | Report verified side effect separately; repair persistence without replaying the change |
| Restore requested | Preview/approve another PATCH to the previously recorded value, including null if appropriate. No automatic compensation and no restoration to absence |
| Empty FSM export | Report observed zero rows; do not equate it with absent Site state or a usable restoration package |
| Metadata GET rejected before dispatch | Record GET and /profileOptions/describe as the actual failed request and mutation_dispatched=false; omit onlyData on the corrected metadata read. Never label a preflight GET error as a PATCH rejection |
| Approved body bytes changed | Return input_validation before authentication or network. Use the exact approved file, including its final newline; never regenerate JSON while retaining an old hash |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Missing, malformed, conflicting or unsupported input | Correct exact input |
| catalog_or_metadata_mismatch | Wrong identity, ambiguous state or changed contract | Resolve before preview |
| auth_expired_or_invalid | Cached token rejected | Core refresh once for safe reads |
| authorization_or_privilege | Access rejected after refresh or required write access missing | Resolve access; do not change security |
| transport_or_environment | Connection/timeout/wrong target | Read-only reconciliation; no write retry |
| fusion_api_error | Request rejection or failed verification | Preserve sanitized evidence and stop |
| approval_blocker | Exact current preview or active execution context missing | Complete gate after preflight |
| artifact_persistence | Runtime evidence cannot be registered | Repair persistence without repeating mutation |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Change preview | Environment, exact task/profile/application/SITE, row presence, raw current value and interpretation, desired code/null, POST/PATCH path and exact body, privilege and concurrency limitation |
| Blank value | Null is stored blank, not a removed row. Allocation runtime falls back to ERROR; do not claim stored ERROR |
| Completion | Exact task code/name, status, terminal/action, completed path/outcomes, validated facts, findings, verified side effects, no-op and safe resume/next action |
| Uncertain mutation | Operation, target, desired effect, last known stage, elapsed time and safe read-only reconciliation; no invented process id |
| Failed request attribution | Actual method/path, stage, HTTP status or local validation error, mutation_dispatched flag, and any verified side effect; use separate core request diagnostics rather than one catch-all stage |
| Sanitization | No credentials, token caches, bearer tokens, Authorization headers, raw customer exports, opaque URLs or protected runtime payloads in durable records |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Row deletion/removal requested | Never issue DELETE or remove any row; no destructive compensation |
| Create requested while Site exists | No overwrite/upsert; report existing state |
| Update/clear requested while Site absent | No implicit POST or inference that ERROR is stored |
| Incomplete set/update | No silent default, clear or downgrade to view |
| Uncertain previous write | No automatic retry, reversal, import or browser fallback |
| Catalog CSV flags say Y | No uncertified FSM/CSV import; eligibility does not establish safe matching/preservation |
| HTTP response says success | No success claim without matching independent readback; no claim of downstream allocation testing |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCZB.VALIDATED | terminal | 10 | terminal | none | PJCZB.DESIGN | stop | Change preflight complete; preview can be prepared. Does not imply approval or successful mutation |
| PJCZB.ASSESSED | terminal | 12 | terminal | none | PJCZB.ASSESS_READINESS | stop | Return read-only state/findings or verified no-op after valid presence classification; no write |
| PJCZB.ERROR | step | 13 | error_handler | handled->PJCZB.ISSUES | none | stop | Any failed applicable gate; classify safely |
| PJCZB.ISSUES | terminal | 14 | terminal | none | PJCZB.ERROR | stop | Return issues and safe resume stage; no mutation |
