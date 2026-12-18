# Grants Personnel Dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Existing person | FSM resolves supplied or conditionally HCM-resolved business identifiers at import; this task never provisions an HCM person |
| 2 | Existing keyword definitions | Resolve each requested name and screen its effective dates before preparing its dependent group |
| 3 | Parent and keyword references | Retain the native parent/child linkage and full package structure |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| MGP.DEP.KEYWORD | Existing grants keyword | Conditional | Each requested addition | Lookup | Fusion Grants Keywords | find_grants_keyword_by_exact_name | A pair references an existing definition; this task does not create definitions | Choose an existing subject keyword when a business choice is actually missing; implementation owner resolves lookup failures | Exact KeywordName, KeywordId and dates |
| MGP.DEP.BASELINE | Existing personnel baseline | Conditional | Preservation or explicit existing-state restriction requires a stable identity | Lookup | Fusion Grants Personnel | read_grants_personnel_state | Blank native cells can change existing values, and optional restrictions need evidence | If name-only identity is deferred, retain that fact and clarify genuinely missing desired values; do not request another identifier solely to prevalidate Person Name | Verified saved values, identity and complete association state when assessed |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required read/dependency is verified | Continue dependent preparation only |
| Deferred to import | Singleton Person Name with no child linkage need and no explicit identity-resolution request | No mandatory person lookup; perform independent checks and retain native verification requirement |
| HCM identity needed | Bulk blank-key collision, name-only child linkage or explicit request | resolve_hcm_worker_by_exact_name establishes PersonNumber before preparation; this does not prove a Grants subset or authorize HCM writes |
| Not assessed | An upstream read or prerequisite failed | Continue independent checks; hold affected groups |
| Blocked | Established missing/ambiguous/ineligible reference or unmet explicit restriction | Report exact cause; no implicit prerequisite creation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MGP.DEPENDENCIES | decision | 50 | resolve_dependency | ready->MGP.PRESERVE;issues->MGP.ISSUES | MGP.LOOKUP_GATE | stop | Apply Dependency Rules only after the lookup gate passes without retained failures. Import-time person resolution is an explicit deferred dependency, not an unavailable pre-import person API. Require resolved keyword definitions for requested additions; do not invent cross-task creation or prerequisites |
