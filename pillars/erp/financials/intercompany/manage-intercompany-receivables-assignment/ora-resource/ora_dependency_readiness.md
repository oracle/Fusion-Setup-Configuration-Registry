# Receivables Assignment Dependency Readiness

The task consumes related setup; it does not create that setup as a side effect.
Do not interpret supplied names as proof of authoritative target values.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Exact task and package | Establish source/target applicability and supported operation |
| 2 | Existing assignment | Resolve identity, explicit intent and comparison coverage |
| 3 | Referenced setup | Verify required target references without creating them |
| 4 | Submission | Require active project/Run Book and completed Core validation/approval |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| assignment_contract | Same-task physical source contract | Yes | Import | Verify | Immutable Core-preflight native ZIP and selected environment/release evidence | resolve_icra_package_contract | Avoid wrong-task or incompatible package | Verify observed members, headers and XML mappings | Member/header/type/provenance verification |
| existing_assignment | Target assignment | Yes | Create/update/comparison | Lookup | Complete current same-task populated target export with verified scope, provenance and freshness | resolve_icra_assignment | Prevent accidental upsert or false equivalence | Match exact resolved type/BU pair; establish full current definition and changed fields | Absent/existing decision, retained values, differences and coverage |
| intercompany_type | Intercompany transaction type | Yes | Assignment input | Lookup | Declared intercompanyTransactionTypesLOV exact-code contract | resolve_icra_transaction_type | Validate referenced setup | Resolve enabled identity and applicable invoicing flag; no automatic setup change | Verified TrxTypeCode/TrxTypeId and flag evidence |
| receivables_setup | Receivables references | Yes | Assignment input | Lookup | Declared BU, setIdSets, BU set-assignment, invoice/credit-memo type and memo-line contracts through Core | resolve_icra_receivables_references | Validate exact references without overstating eligibility | Resolve names and sets; negative type is a name in BU-assigned/Common scope. Disclose remaining native predicates under the explicit 2026-11-17 delegation | Verified identities/mappings and applicable pending native checks |
| native_operation | Supported package and native validation coverage | Yes | Create or update | Verify | Source-verified native key/mappings and Supported Preparation Contract; explicit 2026-11-17 native-eligibility delegation | resolve_icra_package_contract | Distinguish retained preflight from native acceptance | Require supported shape, explicit intent and retained update values; refuse clears/key changes; disclose native operation/concurrency eligibility before approval | Package/operation check results, retained values and pending-validation warnings |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Incomplete | Contract or authoritative source unresolved | No execution; complete source evidence first |
| Verified | Applicable checks completed using established contracts | Continue task validation; no write approval implied |
| Pending native validation | Remaining native eligibility is delegated by the explicit 2026-11-17 developer decision | No extra preflight adapter or receipt; disclose pending checks before normal Core approval; native import must still succeed |
| Missing related setup | Reference absent | Stop and route a separately requested setup action to its owner |
| Unknown target state | Failed lookup, incomplete pages, stale or conflicting evidence | Stop; do not infer absence, create dependencies or select a replacement environment |
| Authoring gap | Same-task field, identity or eligibility contract missing | Task author obtains source evidence; do not repeatedly ask the implementor for unavailable technical metadata |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICRA_DEPENDENCIES | step | 30 | resolve_dependency | success->ICRA_DEFAULTS;failure->ICRA_ISSUES | ICRA_REFERENCES | stop | Require source-backed dependency evidence; no inferred local authority |
