# Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Fixed profile and Site state | Resolve definition, Site capability, and existing Site value or explicit absence through Apps Common |
| 2 | Privilege and approval | Validate preview prerequisites first; require exact preview-bound approval only immediately before delegated execution |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PJCZQ.PROFILE | Fixed profile definition and Site state | Yes | Every view, enable, or disable request | Lookup | Fusion Apps Common Profile Options | resolve_zero_quantity_nonbill_profile | Restricts the task to the intended Site configuration | Supply a configured environment | Current value or absence and Site capability |
| PJCZQ.PRIVILEGE | Profile-value management privilege | Yes | A changed request | Verify | Authorized execution identity | | Provider enforces write privilege; reads do not prove it and no separate privilege-evidence lookup is required | Resolve a known denial; otherwise follow Apps Common authorization handling | Privilege result |
| PJCZQ.APPROVAL | Immutable update or create-repair approval | Yes | Immediately before delegated execution of a changed request; not read-only preview | Verify | User approval bound to the exact preview | | Prevents a stale or broader write | Approve the displayed operation | Approval fingerprint |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required read facts and applicable identity, capability and business prerequisites resolve; approval is not required for preview | Lookup only |
| Blocked | Required read facts, identity, applicable capability or business prerequisites fail; missing approval alone blocks execution only | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCZQ.DEPENDENCY_READINESS | decision | 3 | resolve_dependency | satisfied->PJCZQ.APPLY_DEFAULT;blocked->PJCZQ.ERROR | PJCZQ.READ_PROFILE_OPTION | stop | Evaluate phase-appropriate read, identity, capability and business prerequisites; allow changed-request preview without approval; exact approval is checked only immediately before delegated execution |
