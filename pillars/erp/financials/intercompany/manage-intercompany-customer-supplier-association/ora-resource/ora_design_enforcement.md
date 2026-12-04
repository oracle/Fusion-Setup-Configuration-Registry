# Customer Supplier Association Design Gates

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Identity and intent | Resolve exact scope, party identities and existing-definition decision |
| 2 | Applicability | Verify source-specific business rules and deployed-target support |
| 3 | Preparation | Physical contract and complete baseline must pass before any edit |
| 4 | Core handoff | All blockers clear before unchanged Core preview and its single approval |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Definition | Error | resolve_iccs_scope | Missing explicit scope or conflicting LE/organization | Resolve reference with owner | No automatic reassignment |
| Customer/supplier | Error | resolve_iccs_parties | Ambiguous identity or reliance on native name fallback | Require exact target business identity | No first match |
| Create/update | Error | resolve_iccs_existing | Incomplete baseline, conflicting reuse or differing create collision | Resolve operation and show differences; create is not update permission | Explicit update intent only |
| Org-scoped supplier | Error | resolve_iccs_native_readiness | No applicable selected target/version/package support evidence | Establish the exact operation's target compatibility before preview; unchanged retained shape does not prove new-create support | No guessed restriction or silent acceptance |
| Edited preparation/import | Error | resolve_iccs_package | Physical CSV contract not verified, unsupported null/clear or unknown schema | Task author verifies same-task package before handoff | No guessed headers or trial import |
| DFF changed | Error | resolve_iccs_native_readiness | Missing deployed field/value-set evidence | Obtain supported contract or exclude requested change explicitly; this requirement remains mandatory | No truncation or invented segment |
| Delete, rename or clear | Error | | No declared execution contract | Stop with supported next action | No fallback operation |
| Proven equivalent | Error | resolve_iccs_existing | Incomplete requested-definition comparison | No-op only when coverage is complete; list exclusions | No approximate skip |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_iccs_scope | Definition | Exact LE and explicit organization-scope receipt | ora_reference_lookups.md |
| resolve_iccs_parties | Assigned party | Exact target account/supplier identity and consistency receipt | ora_reference_lookups.md |
| resolve_iccs_existing | Mutation or comparison | Complete target baseline, collision/reuse decision and field differences | ora_reference_lookups.md |
| resolve_iccs_native_readiness | Organization-scoped supplier or supplied/changed DFF | Applicable selected target/version/package support and deployed DFF field/value-set evidence; explicit unchanged-value applicability | ora_reference_lookups.md |
| resolve_iccs_package | Edited preparation/import | Verified Package Contract: two exact members, 33 ordered CSV columns and exact XML name/type mapping; current compatible target evidence; full supported update rows with omitted values preserved, no explicit clear or sparse-row semantics | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICCS_DESIGN | step | 50 | design_enforcement | success->ICCS_HANDOFF;failure->ICCS_ISSUES | ICCS_DEFAULTS | stop | Enforce native identity, scope, target, package, baseline, intent and DFF guards |
