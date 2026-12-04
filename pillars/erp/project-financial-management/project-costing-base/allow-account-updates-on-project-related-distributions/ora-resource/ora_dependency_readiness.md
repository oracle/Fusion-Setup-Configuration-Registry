# Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|
| 1 | Profile and level state | Resolve fixed profile, exact requested level capability, Site fallback, and current configured identity |
| 2 | User identity | Resolve exact target-environment UserName/UserGuid for every USER operation |
| 3 | Privilege and approval | Validate preview prerequisites first; require exact preview-bound approval only immediately before delegated execution |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PJCAO.PROFILE | Fixed profile, level, and current configured values | Yes | Every view or mutation | Lookup | Fusion Apps Common Profile Options | resolve_account_override_profile | Restricts the task to supported identity and scope | Supply configured environment and requested scope | Capability and current values |
| PJCAO.USER | Exact target User identity | Yes | USER operation | Lookup | Fusion Apps Common Profile Users | resolve_target_profile_user | Prevents a value being written to an approximate user | Supply registered UserName | Exact UserName and UserGuid |
| PJCAO.PRIVILEGE | Profile-value management privilege | Yes | Changed Set or removal of an existing User override | Verify | Authorized execution identity | | Provider enforces write privilege; reads do not prove it and no separate privilege-evidence lookup is required | Resolve a known denial; otherwise follow Apps Common authorization handling | Privilege result |
| PJCAO.APPROVAL | Immutable mutation approval | Yes | Immediately before delegated execution of a changed request; not read-only preview | Verify | User approval bound to preview | | Prevents stale or broader mutation | Approve displayed operation | Approval fingerprint |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required read facts and applicable identity, capability and business prerequisites resolve; approval is not required for preview | Lookup only |
| Blocked | Required read facts, identity, applicable capability or business prerequisites fail; missing approval alone blocks execution only | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCAO.DEPENDENCY_READINESS | decision | 4 | resolve_dependency | satisfied->PJCAO.APPLY_DEFAULT;blocked->PJCAO.ERROR | PJCAO.READ_USER | stop | Evaluate phase-appropriate read, identity, capability and business prerequisites; allow changed-request preview without approval; exact approval is checked only immediately before delegated execution |
