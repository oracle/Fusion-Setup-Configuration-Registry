# Customer Supplier Association Dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Legal entity and organization | Resolve legal entity through declared live LOV, then organization when explicitly selected; verify LE linkage and explicit scope |
| 2 | Customer and supplier masters | Resolve exact identities through owning workflows |
| 3 | Current associations | Resolve collisions, reuse and operation intent |
| 4 | Native readiness | Verify applicable organization-supplier compatibility and changed DFF contracts for the selected target |
| 5 | Physical migration contract | Verify same-task artifact before editing or Core handoff |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| ICCS_SCOPE | Legal entity and optional organization | Yes | Every definition | Verify | Same-run declared scope LOV results | resolve_iccs_scope | Scope controls identity | Supply business name or identifier and scope; declared LOVs resolve exact identity without prerequisite maintenance | Verified scope receipt |
| ICCS_PARTIES | Customer or supplier | Yes | Assigned party present | Verify | Same-run declared customer-account and supplier LOV results | resolve_iccs_parties | At least one party and exact identity needed | Resolve through documented 26D LOVs; if customer site LOV cannot establish identity, obtain supported owner evidence | Verified party receipt and lookup coverage |
| ICCS_EXISTING | Current target associations | Yes | Mutation or comparison | Verify | Complete populated target export | resolve_iccs_existing | Prevent unintended upsert and cross-LE reuse | Obtain authorized baseline | Collision and difference receipt |
| ICCS_NATIVE_READINESS | Target support and changed DFF | Conditional | Organization-scoped supplier or supplied/changed DFF | Verify | Selected target/version/package and applicable deployed field evidence | resolve_iccs_native_readiness | Native compatibility and DFF safeguards remain mandatory | Resolve the applicable target contract before assignment preparation | Native readiness receipt and explicit applicability |
| ICCS_PACKAGE | Native CSV contract | Yes | Import or edited preparation | Verify | Same-task package and author-reviewed mapping | resolve_iccs_package | Native XML alone is insufficient | Task author must verify physical mapping | Package contract receipt or blocker |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Applicable evidence passed and is current | Only declared selected reads; no create |
| Missing | Required evidence absent | Owning workflow may resolve; no fabricated payload |
| Blocked | Ambiguous, conflicting, unsupported or failed check | Stop affected operation; no silent subset |
| Not applicable | Operation does not require this dependency | Record specific reason and excluded claim |

All six ordered Core task resources require evaluation. A known native failure,
unresolved reference, package/baseline defect, DFF failure or Core approval
blocker remains blocking. This task does not create or repair prerequisite
masters.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICCS_DEPENDENCIES | step | 30 | resolve_dependency | success->ICCS_DEFAULTS;failure->ICCS_ISSUES | ICCS_REFERENCES | stop | Require applicable dependency receipts; no dependency creation within this task |
