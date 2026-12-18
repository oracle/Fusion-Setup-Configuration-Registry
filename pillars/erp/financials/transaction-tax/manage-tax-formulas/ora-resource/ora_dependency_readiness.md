# Formula dependency readiness

This node checks upstream evidence supplied by the active project workflow.
It does not invent another endpoint or acquire data from an arbitrary file.
The parent Transaction Tax identity policy owns owner, regime, subscription,
tax and compounding eligibility checks. For an existing same-target GCO provenance-only update, the verified original
export receipt and exact unchanged owner/linkage tuple are the owner evidence;
no new owner or cross-environment encoding is inferred. Other missing receipts are unresolved inputs,
not permission to bypass that workflow. A same-target formula export may support
record identification only when its completion, task, scope and artifact identity
are verified; a template-only package is never an absence/duplicate check.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| owner | Exact configuration-owner identity and importer encoding | Yes | Every candidate | Verify | Same-run parent Transaction Tax identity workflow receipt; or the narrowly scoped unchanged same-target GCO update evidence defined in references/import-contract.md | | Owner labels and source IDs are not portable identity | Resolve through the parent declared clients; stop on missing or ambiguous receipt | Verified owner carriers |
| regime | Regime and applicable owner subscription | Conditional | Regime supplied or required | Verify | Same-target parent regime/subscription workflow evidence | | Formula scope must refer to an eligible regime and owner | Stop when required regime or owner eligibility is unverified | Regime identity and interval |
| tax | Exact tax within owner/regime | Conditional | Tax supplied | Verify | Parent exact-tax verification receipt | | A tax code alone does not establish owner/regime identity | Resolve the exact tax through the parent workflow | Tax identity and precedence evidence |
| compound | Compounded taxes and applicable precedence | Conditional | Compounding requested or any TAX_CALCULATION header imported | Verify | Parent exact-tax and compounding-readiness evidence | | A child must reference applicable taxes; cross-regime order matters | Verify each referenced tax and applicable precedence/feature rules | Compounding reference evidence |
| baseline | Current formula identity disposition or complete update selection | Yes | Update; duplicate/create disposition | Verify | Create: same-target API receipt under references/api-duplicate-check.md; update: complete baseline under references/import-contract.md | | Six parent keys transport linkage; API create checks must cover the exact regime and all pages, while updates preserve the complete selected record | Do not use UI or an export for create duplicate checks. A failed/incomplete API result is not absence; a same-code row with unprojected owner blocks resolution | API-justified absent disposition for create, or exact matched baseline header and children for update |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MTF.DEPENDENCIES | step | 6 | resolve_dependency | valid->MTF.DEFAULTS;missing->MTF.ERROR;mismatch->MTF.ERROR | MTF.RECORD_CODES | stop | Check applicable owner/regime/tax evidence; require the declared API absence receipt for create or complete selected baseline for update. No UI/export duplicate fallback; preserve the narrowly scoped same-target GCO provenance-only update evidence |
