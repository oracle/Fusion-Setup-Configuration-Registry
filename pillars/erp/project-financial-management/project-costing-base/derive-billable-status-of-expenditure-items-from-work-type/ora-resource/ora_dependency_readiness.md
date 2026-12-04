# Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Billability profile and Site state | Resolve exact profile, Site flags and value/verified absence; require existing writable Site value only for enable/disable |
| 2 | Work-type derivation prerequisite | Read PJC_DERIVE_WORK_TYPE Site value before an enable request |
| 3 | Privilege and approval | Validate preview prerequisites first; require exact preview-bound approval only immediately before delegated execution |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PJCBILL.PROFILE | Fixed billability profile and Site state | Yes | Every view, enable, or disable request | Lookup | Fusion Apps Common Profile Options | resolve_work_type_billability_profiles | Restricts task to one Site value | Supply configured environment | Capability and current value |
| PJCBILL.PREREQUISITE | PJC_DERIVE_WORK_TYPE Site value | Yes | Enable request | Verify | Fusion Apps Common Profile Options | resolve_work_type_billability_profiles | Effective derivation requires work-type derivation enabled | Enable prerequisite separately if desired | Prerequisite value |
| PJCBILL.PRIVILEGE | Profile-value management privilege | Yes | Changed request | Verify | Authorized execution identity | | Provider enforces write privilege; reads do not prove it and no separate privilege-evidence lookup is required | Resolve a known denial; otherwise follow Apps Common authorization handling | Privilege result |
| PJCBILL.APPROVAL | Immutable change approval | Yes | Immediately before delegated execution of a changed request; not read-only preview | Verify | User approval bound to preview | | Prevents stale/broader mutation | Approve displayed operation | Approval fingerprint |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required read facts and applicable identity, capability and business prerequisites resolve; approval is not required for preview | Lookup only |
| Blocked | Required read facts, identity, applicable capability or business prerequisites fail; missing approval alone blocks execution only | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCBILL.DEPENDENCY_READINESS | decision | 3 | resolve_dependency | satisfied->PJCBILL.APPLY_DEFAULT;blocked->PJCBILL.ERROR | PJCBILL.READ_PROFILES | stop | Evaluate phase-appropriate read, identity, capability and business prerequisites; allow changed-request preview without approval; exact approval is checked only immediately before delegated execution |
