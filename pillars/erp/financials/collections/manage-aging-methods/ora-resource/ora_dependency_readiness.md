# Dependency Readiness

Task: IEX_MANAGE_AGING_METHODS / Manage Aging Methods. Business outcome: group receivables into agreed aging periods. Keep header, ordered lines and their translations associated. Run Book owns orchestration and Data Loader owns candidate assembly, preview, approval and writes.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Reference-data ownership | Establish exact set and privileges before designing scoped records |
| 2 | Aging header and ordered children | Resolve exact parent and line identities from fresh same-task export |
| 3 | Dependent report | Verify the intended report method through its separately routed workflow |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| reference_set | Reference-data set | Yes | create or update | Verify | Fresh same-target scoped baseline plus workflow-selected reference/privilege evidence; stop before preview if exact set or required authority remains unverified | resolve_aging_reference_set | Scope participates in header identity | Provide exact set code and intended ownership | Validated portable set scope |
| translation_language | Installed translation languages | Conditional | translation requested | Verify | Requested translation requires target-installed Language and SourceLang evidence; otherwise hold only the translation request | resolve_aging_translation_language | Language is translation identity | Provide intended language/source language | Validated language selection |
| dff_configuration | Header or line DFF deployment | Conditional | DFF supplied | Verify | Requested DFF requires deployed entity-specific context, segment and value-set evidence; otherwise hold only the DFF request | resolve_aging_dff_configuration | Contexts differ by entity | Provide business context/segment values | Validated DFF values |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| IEX.DEPENDENCIES | decision | 20 | resolve_dependency | pass->IEX.LOOKUPS;invalid->IEX.RETURN_ISSUES | none | stop | create or update |
