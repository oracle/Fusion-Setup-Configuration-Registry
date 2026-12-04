# Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Fix task boundary | Use only PJC_ALLOW_ACCOUNT_OVERRIDE at SITE or exact resolved USER |
| 2 | Validate scope and identity | Resolve level flags and exact UserGuid for USER; require writable level only for Set or deletion of an existing override |
| 3 | Protect precedence | Show Site fallback and existing/removed User override effect |
| 4 | Protect configuration | Preserve definition, level metadata, Site during User removal, and unrelated User rows |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every request | Error | resolve_account_override_profile | Fixed profile/scope identity conflicts, identity is ambiguous, or required reads are incomplete | Stop on identity/read failures; view reports verified configured-value absence and capability flags without requiring a writable row | Yes, by correcting request or evidence |
| USER operation | Error | resolve_target_profile_user | Exact target UserName/UserGuid is missing, ambiguous, or mismatched | Resolve the registered UserName in the selected environment | Yes, by correcting identity |
| Immediately before delegated execution: Changed Set | Error | resolve_account_override_profile | Approval lacks exact scope, identity, before state, and proposed Y/N | Obtain fresh explicit approval | Yes, by renewing approval |
| Removal of an existing User override | Error | resolve_account_override_profile | Preview omits User-row deletion and resulting Site fallback | Display both effects and obtain exact approval | Yes, by correcting preview |
| Every mutation | Error |  | Request clears/deletes Site, changes definition/level metadata, or retries automatically | Restrict to allowed Site/User value operation | Yes, by narrowing scope |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_account_override_profile | Every operation | Definition, capability, current Site/User state | ora_reference_lookups.md |
| resolve_target_profile_user | USER operation | Exact UserName and UserGuid | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCAO.DESIGN_GATE | decision | 6 | design_enforcement | pass->PJCAO.VALIDATED;fail->PJCAO.ERROR | PJCAO.APPLY_DEFAULT | stop | Evaluate pre-preview scope, identity, value and business policy now; approval rules apply only immediately before delegated execution, never to preparing preview |
