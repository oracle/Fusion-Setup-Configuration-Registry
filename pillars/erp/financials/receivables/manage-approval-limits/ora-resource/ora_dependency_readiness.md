# Approval Limit Dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Project and target | Routed project/Run Book state, catalog task, authenticated operator and privileges qualify |
| 2 | Recipient and currency | Resolve existing active recipient and selected currency; never create references implicitly |
| 3 | Duplicate evidence | REST-first feasibility decision followed by complete selected-source evidence |
| 4 | Target template | Caller prepares exact task package and validates shape |
| 5 | Design and operational scope | Enforce supported authority and disclose related system-option limits |
| 6 | Data Loader | Final immutable package passes Task Hook before approval and submission |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| apl_user | Active recipient | Yes | Each row | Lookup | Qualified selected-target user read | resolve_approval_limit_user | FSM resolves Username to target UserGuid | Provide exact username; user creation is separate | Canonical Username and reference receipt |
| apl_currency | Selected currency | Yes | Each row | Lookup | Qualified selected-target currency read | resolve_approval_limit_currency | Currency is part of identity | Choose an enabled effective currency; do not substitute another | CurrencyCode and reference receipt |
| apl_duplicate | New identity | Yes | CREATE | Verify | Selected primary or fallback evidence | select_approval_limit_duplicate_source | Import merges by alternate key | Existing triple stops CREATE even when the range differs | Selected source and absence receipt |
| apl_package | Compatible task package | Yes | CREATE | Verify | Fresh target template and candidate | verify_approval_limit_package | CSV support alone does not validate columns or request scope | Resolve metadata drift before preview | Package fingerprint and format receipt |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Exact current target/candidate evidence verified | Continue to design gates |
| Lookup | Declared reference contract can resolve the requested value | Read through core client only |
| Verify | Current candidate or selected-source evidence must be evaluated | Evaluate declared receipts; caller delegates missing export |
| Blocked | Missing/ambiguous reference, self-maintenance, existing key or unknown absence | No CREATE or guessed alternate path |

Receipt write-offs also depend operationally on Receivables system-option
write-off limits. A user approval limit does not override that ceiling. Do not
modify system options in this task or claim that creation alone certifies an
operational write-off. Credit Memo Refund limits do not configure credit-memo
request approval workflow. Adjustment limits do not approve pending adjustments.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APL.CHECK_DEPENDENCIES | decision | 70 | resolve_dependency | ready->APL.ENFORCE_DESIGN;blocked->APL.HANDLE_ERROR | APL.CHECK_PACKAGE | stop | Require references, selected duplicate source and compatible target package; retain scope limitations |
