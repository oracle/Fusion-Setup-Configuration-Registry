# Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Profile definition and Site value | Resolve the fixed profile, Site level capability, and current Site value through Apps Common |
| 2 | Authorization and approval | Validate preview prerequisites first; require exact preview-bound approval only immediately before delegated execution |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PJCWT.PROFILE | Fixed profile definition and Site value | Yes | Every view, enable, or disable request | Lookup | Fusion Apps Common Profile Options | resolve_pjc_work_type_profile | Ensures the task changes only its fixed Site value | Supply a configured environment | Current value and Site capability |
| PJCWT.PRIVILEGE | Profile-value management privilege | Yes | A changed enable or disable request | Verify | Authorized execution identity | | Provider enforces write privilege; reads do not prove it and no separate privilege-evidence lookup is required | Resolve a known denial; otherwise follow Apps Common authorization handling | Privilege result |
| PJCWT.APPROVAL | Immutable change approval | Yes | Immediately before delegated execution of a changed request; not read-only preview | Verify | User approval bound to current preview | | Prevents stale or broader writes | Approve the displayed exact change | Approval fingerprint |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required read facts and applicable identity, capability and business prerequisites resolve; approval is not required for preview | Lookup only |
| Blocked | Required read facts, identity, applicable capability or business prerequisites fail; missing approval alone blocks execution only | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCWT.DEPENDENCY_READINESS | decision | 3 | resolve_dependency | satisfied->PJCWT.APPLY_DEFAULT;blocked->PJCWT.ERROR | PJCWT.READ_PROFILE_OPTION | stop | Evaluate phase-appropriate read, identity, capability and business prerequisites; allow changed-request preview without approval; exact approval is checked only immediately before delegated execution |
