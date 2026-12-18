# Design rules for clearing accounts reconciliation

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Identity and scope | Reconcile intended operation, original identity, target scope and name collisions |
| 2 | Field comparison | Compute the differences against the complete applicable baseline. Display the filter and matching rule separately |
| 3 | Outcome | Return a scoped inspection, no change, a reviewed candidate for the shared loader, or named issues |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Inspect | Error | find_reconciliation_type | The requester needs a unique type but its identity is ambiguous | Return candidates and coverage. An explicitly scoped list may report multiple types with its scope | Clarify selectors |
| Create | Error | find_reconciliation_type | Name exists with different scope or values across active or inactive types, or global uniqueness coverage is unknown | Show the differences or the missing scope. With full coverage and an identical complete definition, return no_change. Otherwise a new name requires a new request | Before candidate creation |
| Update, rename or inactivate | Error | find_reconciliation_type | Original is missing or ambiguous, comparison is incomplete, or a new name is already used by another type | Address one original. A rename requires confirmed stable identity, collision check on the new name and verified native support. Compare the proposed state after preserving omitted values | Correct selectors or intent |
| Change a create-only field | Error | find_reconciliation_type | Proposed scope, chart, matching rule or filter differs from its stored value | Explain the restriction and preview a separately requested, distinctly named type if the user chooses to create one | Separate create only |
| Scope and eligibility | Error | find_reconciliation_ledger | A proposed ledger-specific type resolves to a ledger set, a different chart or an ineligible ledger category | Keep the requested scope and identify the failed ledger criterion | Correct ledger |
| Filter and matching | Error | verify_reconcilable_accounts | Empty criteria, unknown segment, invalid range or unverified natural account eligibility on create | Resolve the target chart and affected accounts. Filtering an extra segment restricts eligible lines. Only the selected matching rule controls grouping | Correct the criteria |
| Native candidate | Error | inspect_reconciliation_package | Missing mapping, uncertain clear or rename semantics, wrong task or target, unintended rows, or a changed archive | Prepare only the intended changes. Pass the validated immutable archive to core.data-loader in FSM mode under its existing preview and authorization flow | Rebuild and revalidate |
| Post-import readback | Error | find_reconciliation_type | Process identity or terminal outcome is unknown, or an independent fresh read disagrees with the intended definition | Report the exact unresolved state. Match by verified identity and compare chart, ledger, rule, filter, editable fields and status | Reconcile existing process first |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_reconciliation_type | Identity, idempotency, preservation, collision checks or verification | Original identity, comparable values, coverage and scope | ora_reference_lookups.md |
| find_reconciliation_ledger | Ledger-specific create or explicit ledger check | Ledger identity, chart and category | ora_reference_lookups.md |
| verify_reconcilable_accounts | Account filter preparation or eligibility review | Chart segment roles, value sets, qualifiers and inheritance evidence | ora_reference_lookups.md |
| inspect_reconciliation_package | Package preparation and loader handoff | Verified native operation, member/field mapping, intended rows, target and digest | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CAR.COMPARE | decision | 50 | design_enforcement | inspect->CAR.REVIEWED;no_change->CAR.NO_CHANGE;changed->CAR.EXECUTION_GATE;blocked->CAR.HANDLE_ERROR | CAR.PRESERVE_VALUES | stop | Classify an inspected inventory, exact no-change or proposed change. A conflict or insufficient evidence returns issues |
